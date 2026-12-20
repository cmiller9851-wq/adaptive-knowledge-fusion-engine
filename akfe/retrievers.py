"""Dependency-free retrievers.

Documents are injected or loaded from AKFE_DOCUMENTS_JSON (a JSON array of
objects with doc_id/title/snippet). No corpus means no results -- never
fabricated hits. BM25Retriever implements Okapi BM25 over tokens.
FaissRetriever keeps the historical name/API but uses deterministic token
cosine when no FAISS index is configured; it does not claim FAISS execution.
"""
import json, math, os, re
from collections import Counter
from .models import DocumentResult
TOKEN=re.compile(r"[a-z0-9]+")
def tokens(s): return TOKEN.findall((s or "").lower())
def load_documents(documents=None):
    if documents is None:
        raw=os.environ.get("AKFE_DOCUMENTS_JSON","").strip()
        documents=json.loads(raw) if raw else []
    if not isinstance(documents,list): raise ValueError("documents must be a list")
    out=[]
    for d in documents:
        if not isinstance(d,dict) or not d.get("doc_id"): raise ValueError("each document needs doc_id")
        out.append({"doc_id":str(d["doc_id"]),"title":str(d.get("title","")),"snippet":str(d.get("snippet",d.get("text",""))),"provenance":d.get("provenance",{}) if isinstance(d.get("provenance",{}),dict) else {}})
    return out
class _Base:
    def __init__(self,documents=None): self.documents=load_documents(documents)
    def _result(self,d,score): return DocumentResult(doc_id=d["doc_id"],title=d["title"],snippet=d["snippet"],score=float(score),provenance=dict(d["provenance"]))
    @staticmethod
    def _check(query,k):
        if not isinstance(query,str) or not query.strip(): raise ValueError("query required")
        if not isinstance(k,int) or k<1: raise ValueError("k must be positive int")
class BM25Retriever(_Base):
    def search(self,query,k=50):
        self._check(query,k); q=tokens(query)
        if not q or not self.documents: return []
        docs=[tokens(d["title"]+" "+d["snippet"]) for d in self.documents]
        avg=sum(len(d) for d in docs)/len(docs) or 1
        df=Counter(t for d in docs for t in set(d)); out=[]
        for d,dt in zip(self.documents,docs):
            tf=Counter(dt); score=0.0
            for t in q:
                if t not in tf: continue
                idf=math.log(1+(len(docs)-df[t]+.5)/(df[t]+.5))
                score+=idf*(tf[t]*2.5)/(tf[t]+1.5*(.25+.75*len(dt)/avg))
            if score>0: out.append(self._result(d,score))
        return sorted(out,key=lambda r:r.score,reverse=True)[:k]
class FaissRetriever(_Base):
    """Token-cosine fallback; no FAISS index configured in this repo."""
    def search(self,query,k=50):
        self._check(query,k); q=Counter(tokens(query))
        if not q or not self.documents: return []
        qn=math.sqrt(sum(v*v for v in q.values())); out=[]
        for d in self.documents:
            dt=Counter(tokens(d["title"]+" "+d["snippet"]))
            if not dt: continue
            score=sum(q[t]*dt[t] for t in q)/(qn*math.sqrt(sum(v*v for v in dt.values())))
            if score>0: out.append(self._result(d,score))
        return sorted(out,key=lambda r:r.score,reverse=True)[:k]
