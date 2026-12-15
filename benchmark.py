"""Reproducible local benchmark; timings depend on machine and workload."""
import argparse
import json
import tempfile
from pathlib import Path
from time import perf_counter
from aether_incremental import connect, generate, ingest

def benchmark(size,batches):
    config={"batch_size":size,"invalid_every":101,"duplicate_every":97,"markets":["India","UK","US"]}
    with tempfile.TemporaryDirectory() as tmp:
        db=connect(Path(tmp)/"bench.db")
        start=perf_counter()
        for batch in range(batches):
            ingest(db,batch,generate(batch,config))
        elapsed=perf_counter()-start
        raw,accepted,rejected,duplicates=db.execute("SELECT sum(accepted+rejected+duplicates),sum(accepted),sum(rejected),sum(duplicates) FROM batches").fetchone()
        start=perf_counter()
        assert ingest(db,batches-1,generate(batches-1,config))=="replayed"
        replay=perf_counter()-start
        db.close()
        return dict(raw_rows=raw,accepted=accepted,rejected=rejected,duplicates=duplicates,elapsed_seconds=elapsed,rows_per_second=raw/max(elapsed,1e-9),replay_seconds=replay)
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--size",type=int,default=10000)
    p.add_argument("--batches",type=int,default=3)
    a=p.parse_args()
    if not 1<=a.size<=100000 or not 1<=a.batches<=100:
        p.error("size 1..100000, batches 1..100")
    print(json.dumps(benchmark(a.size,a.batches),indent=2))
