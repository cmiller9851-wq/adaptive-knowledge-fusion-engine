from fastapi import FastAPI,HTTPException
from pydantic import BaseModel,Field
from typing import List,Dict,Any
from .engine import FusionEngine
app=FastAPI(title="Adaptive Knowledge Fusion Engine API",version="0.2.0")
engine=FusionEngine()
class QueryRequest(BaseModel):
    query:str=Field(min_length=1); top_k:int=Field(default=10,ge=1,le=100); stream:bool=False
class DocumentResponse(BaseModel):
    doc_id:str; title:str; snippet:str; source:str; score:float; combined_score:float=0.0; provenance:Dict[str,Any]
@app.get("/healthz")
def healthz(): return {"status":"ok"}
@app.post("/query",response_model=List[DocumentResponse])
async def query(req:QueryRequest):
    try: return [DocumentResponse(**r.to_dict()) for r in engine.query(req.query,top_k=req.top_k)]
    except ValueError as e: raise HTTPException(status_code=422,detail=str(e))
