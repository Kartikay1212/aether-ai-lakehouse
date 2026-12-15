"""Local reference pipeline: transactional batch ledger and SCD2.
SQLite is a portable reference implementation, not a distributed lakehouse.
"""
import sqlite3
import json
import hashlib
from pathlib import Path

DDL = """
CREATE TABLE IF NOT EXISTS batches(batch_id INTEGER PRIMARY KEY, digest TEXT NOT NULL, accepted INTEGER, rejected INTEGER, duplicates INTEGER);
CREATE TABLE IF NOT EXISTS bronze(batch_id INTEGER, seq INTEGER, payload TEXT, PRIMARY KEY(batch_id,seq));
CREATE TABLE IF NOT EXISTS quarantine(batch_id INTEGER, seq INTEGER, reason TEXT, PRIMARY KEY(batch_id,seq));
CREATE TABLE IF NOT EXISTS orders(order_id INTEGER PRIMARY KEY, customer_id INTEGER, amount_cents INTEGER, market TEXT, batch_id INTEGER);
CREATE TABLE IF NOT EXISTS customer_history(customer_id INTEGER, market TEXT, valid_from INTEGER, valid_to INTEGER, PRIMARY KEY(customer_id,valid_from));
CREATE UNIQUE INDEX IF NOT EXISTS one_current ON customer_history(customer_id) WHERE valid_to IS NULL;
CREATE VIEW IF NOT EXISTS gold_market AS SELECT market, count(*) AS orders, sum(amount_cents) AS revenue_cents FROM orders GROUP BY market;
"""
def connect(path):
    db=sqlite3.connect(path)
    db.executescript(DDL)
    return db

def generate(batch_id, config):
    n=config["batch_size"]
    for i in range(n):
        row={"order_id":batch_id*n+i,"customer_id":i+1,"amount_cents":-1 if i%config["invalid_every"]==0 else 100+i,"market":config["markets"][(i+batch_id)%len(config["markets"])]}
        yield row
        if i%config["duplicate_every"]==0:
            yield dict(row)

def ingest(db, batch_id, rows, fail=False):
    if type(batch_id) is not int or batch_id<0:
        raise ValueError("batch_id must be a nonnegative integer")
    rows=list(rows)
    payloads=[json.dumps(row,sort_keys=True,separators=(",",":")) for row in rows]
    digest=hashlib.sha256(json.dumps(payloads).encode()).hexdigest()
    with db:
        db.execute("BEGIN IMMEDIATE")
        existing=db.execute("SELECT digest FROM batches WHERE batch_id=?",(batch_id,)).fetchone()
        if existing:
            if existing[0]!=digest:
                raise ValueError("batch ID reused with different content")
            return "replayed"
        last=db.execute("SELECT max(batch_id) FROM batches").fetchone()[0]
        if last is not None and batch_id<=last:
            raise ValueError("out-of-order batch; historical rebuild required")
        accepted=rejected=duplicates=0
        seen={}
        customers={}
        for seq,(row,payload) in enumerate(zip(rows,payloads)):
            db.execute("INSERT INTO bronze VALUES(?,?,?)",(batch_id,seq,payload))
            valid=isinstance(row,dict) and all(type(row.get(k)) is int and row[k]>=(0 if k=="order_id" else 1) for k in ("order_id","customer_id","amount_cents")) and isinstance(row.get("market"),str) and bool(row["market"].strip())
            if not valid:
                db.execute("INSERT INTO quarantine VALUES(?,?,?)",(batch_id,seq,"invalid fields"))
                rejected+=1
                continue
            key=row["order_id"]
            if key in seen:
                if seen[key]==payload:
                    duplicates+=1
                else:
                    db.execute("INSERT INTO quarantine VALUES(?,?,?)",(batch_id,seq,"conflicting duplicate"))
                    rejected+=1
                continue
            cid,market=row["customer_id"],row["market"]
            if cid in customers and customers[cid]!=market:
                db.execute("INSERT INTO quarantine VALUES(?,?,?)",(batch_id,seq,"conflicting customer market"))
                rejected+=1
                continue
            seen[key]=payload
            customers[cid]=market
            db.execute("INSERT INTO orders VALUES(?,?,?,?,?) ON CONFLICT(order_id) DO UPDATE SET customer_id=excluded.customer_id, amount_cents=excluded.amount_cents, market=excluded.market, batch_id=excluded.batch_id",(key,cid,row["amount_cents"],market,batch_id))
            accepted+=1
        for cid,market in customers.items():
            current=db.execute("SELECT market FROM customer_history WHERE customer_id=? AND valid_to IS NULL",(cid,)).fetchone()
            if current and current[0]==market:
                continue
            db.execute("UPDATE customer_history SET valid_to=? WHERE customer_id=? AND valid_to IS NULL",(batch_id,cid))
            db.execute("INSERT INTO customer_history VALUES(?,?,?,NULL)",(cid,market,batch_id))
        assert len(rows)==accepted+rejected+duplicates
        if fail:
            raise RuntimeError("injected failure before commit")
        db.execute("INSERT INTO batches VALUES(?,?,?,?,?)",(batch_id,digest,accepted,rejected,duplicates))
    return "committed"

if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--db",default="aether.db")
    parser.add_argument("--batch",type=int,required=True)
    args=parser.parse_args()
    config=json.loads((Path(__file__).parent/"configs/orders.json").read_text())
    db=connect(args.db)
    try:
        print(ingest(db,args.batch,generate(args.batch,config)))
        print(db.execute("SELECT * FROM gold_market").fetchall())
    finally:
        db.close()
