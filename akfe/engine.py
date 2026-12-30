from typing import List,Optional
from .retrievers import BM25Retriever,FaissRetriever
from .fusion.bandit_weighting import ThompsonBandit
from .models import DocumentResult
class FusionEngine:
    def __init__(self,documents=None,bm25=None,faiss=None,bandit=None,seed=None):
        self.bm25=bm25 or BM25Retriever(documents); self.faiss=faiss or FaissRetriever(documents)
        self.bandit=bandit or ThompsonBandit(sources=["bm25","faiss"],seed=seed)
    def query(self,query:str,top_k:int=10)->List[DocumentResult]:
        if not isinstance(query,str) or not query.strip(): raise ValueError("query required")
        if not isinstance(top_k,int) or not 1<=top_k<=100: raise ValueError("top_k must be 1..100")
        candidates=[]
        for source,retriever in (("bm25",self.bm25),("faiss",self.faiss)):
            for r in retriever.search(query,k=50): r.source=source; candidates.append(r)
        weights=self.bandit.sample_weights()
        for d in candidates: d.combined_score=d.score*weights.get(d.source,0.0)
        return sorted(candidates,key=lambda d:d.combined_score,reverse=True)[:top_k]
