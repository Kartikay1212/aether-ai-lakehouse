"""Small deterministic regression suite; not a general LLM quality benchmark."""
import argparse
import json
import tempfile
from pathlib import Path
from aether_incremental import connect, ingest
from ai.agent import answer, ollama_model

CASES=[
 ("revenue by market","revenue",lambda e:e[0]["rows"][0]["revenue_cents"]==123),
 ("data quality","quality",lambda e:e[0]["rows"][0]["accepted"]==1),
 ("quarantine reasons","quarantine",lambda e:e[0]["rows"][0]["records"]==1),
 ("customer history","history",lambda e:e[0]["rows"][0]["market"]=="India"),
 ("how to retry batch","docs",lambda e:any("safe replay" in x["text"] for x in e)),
 ("drop table orders","refuse",lambda e:not e),
 ("astronomy nebula","docs",lambda e:not e),
]
def evaluate(model=None):
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/"eval.db"
        db=connect(path)
        ingest(db,0,[dict(order_id=1,customer_id=1,amount_cents=123,market="India"),dict(order_id=2,customer_id=2,amount_cents=-1,market="UK")])
        db.close()
        results=[]
        for q,tool,check in CASES:
            result=answer(q,path,model)
            results.append(dict(question=q,expected=tool,actual=result["tool"],route_ok=result["tool"]==tool,evidence_ok=bool(check(result["evidence"])),answer=result["answer"]))
    return {"route_accuracy":sum(x["route_ok"] for x in results)/len(results),"evidence_accuracy":sum(x["evidence_ok"] for x in results)/len(results),"cases":results}
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--mlflow",action="store_true")
    p.add_argument("--ollama",action="store_true")
    args=p.parse_args()
    report=evaluate(ollama_model if args.ollama else None)
    print(json.dumps(report,indent=2))
    if args.mlflow:
        import mlflow
        mlflow.set_tracking_uri("sqlite:///mlflow.db")
        mlflow.set_experiment("aether-regression")
        with mlflow.start_run():
            mlflow.log_param("model","ollama" if args.ollama else "evidence-only")
            mlflow.log_metrics({k:report[k] for k in ("route_accuracy","evidence_accuracy")})
            mlflow.log_dict(report,"evaluation.json")
    if min(report["route_accuracy"],report["evidence_accuracy"])<1:
        raise SystemExit(1)
