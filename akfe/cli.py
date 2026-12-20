import argparse,json,sys
from .engine import FusionEngine
def main(argv=None):
    p=argparse.ArgumentParser(prog="akfe"); p.add_argument("query"); p.add_argument("-k","--top-k",type=int,default=10)
    p.add_argument("--api",action="store_true"); p.add_argument("--host",default="http://localhost:8000")
    a=p.parse_args(argv)
    if not 1<=a.top_k<=100: p.error("--top-k must be 1..100")
    if a.api:
        import requests
        r=requests.post(a.host.rstrip("/")+"/query",json={"query":a.query,"top_k":a.top_k},timeout=30); r.raise_for_status(); results=r.json()
    else:
        results=[r.to_dict() for r in FusionEngine().query(a.query,top_k=a.top_k)]
    print(json.dumps(results,indent=2,ensure_ascii=False)); return 0
if __name__=="__main__": sys.exit(main())
