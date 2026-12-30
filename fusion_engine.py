#!/usr/bin/env python3
"""Write a structural sync snapshot (counts + manifest hash). No settlement claim."""
import hashlib,json,pathlib
ROOT=pathlib.Path(__file__).resolve().parent
def snapshot(root=ROOT):
    manifests=sorted(p.relative_to(root).as_posix() for p in root.rglob("*.json") if ".git" not in p.parts and p.name!="TRUST_ENGINE_SYNC.json")
    digest=hashlib.sha256()
    for rel in manifests: digest.update(rel.encode()); digest.update((root/rel).read_bytes())
    return {"status":"STRUCTURAL_SNAPSHOT","manifest_count":len(manifests),"manifests":manifests,"sha256":digest.hexdigest(),"settlement_verified":False}
def main():
    out=ROOT/"TRUST_ENGINE_SYNC.json"; out.write_text(json.dumps(snapshot(),indent=2,sort_keys=True)+"\n"); print(out); return 0
if __name__=="__main__": raise SystemExit(main())
