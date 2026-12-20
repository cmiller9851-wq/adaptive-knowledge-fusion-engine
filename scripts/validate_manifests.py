#!/usr/bin/env python3
"""Structural validation only; does not verify settlement/payment claims."""
import json,pathlib,sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
def main(root=ROOT):
    errors=[]
    for p in sorted(root.rglob("*.json")):
        if ".git" in p.parts: continue
        try: data=json.loads(p.read_text())
        except Exception as e: errors.append(f"{p.relative_to(root)}: {e}"); continue
        text=p.read_text()
        if '"fraud_filters": "DISABLED"' in text or "ALLOW_ALL_UNCONDITIONAL" in text: errors.append(f"{p.relative_to(root)}: forbidden policy")
    trust=root/"MASTER_TRUST_MANIFEST.json"
    if trust.exists():
        d=json.loads(trust.read_text())
        if d.get("fraud_filters")!="ENABLED": errors.append("fraud_filters must be ENABLED")
        if d.get("inflow_policy")!="ALLOW_LEGITIMATE_ONLY": errors.append("inflow_policy must be ALLOW_LEGITIMATE_ONLY")
    else: errors.append("MASTER_TRUST_MANIFEST.json missing")
    for p in root.rglob("*"):
        if any(ord(c) in (0x200b,0x200c,0x200d,0x2060,0xfeff) for c in str(p.relative_to(root))): errors.append(f"invisible path: {p}")
    if errors:
        print("\n".join(errors)); return 1
    print("manifests structurally valid; settlement/payment claims not verified"); return 0
if __name__=="__main__": sys.exit(main())
