"""Optional local Prefect orchestration; install prefect before running."""
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from prefect import flow, task
from aether_incremental import connect, generate, ingest

@task(retries=2,retry_delay_seconds=5)
def process(path, batch_id):
    config=json.loads((Path(__file__).resolve().parents[1]/"configs/orders.json").read_text())
    db=connect(path)
    try:
        return ingest(db,batch_id,generate(batch_id,config))
    finally:
        db.close()

@flow(name="aether-incremental")
def pipeline(batch_id:int, path:str="aether.db"):
    return process(path,batch_id)

if __name__=="__main__":
    pipeline(int(sys.argv[1]))
