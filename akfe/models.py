from dataclasses import asdict, dataclass, field
from typing import Any, Dict

@dataclass
class DocumentResult:
    doc_id: str
    title: str = ""
    snippet: str = ""
    source: str = ""
    score: float = 0.0
    combined_score: float = 0.0
    provenance: Dict[str, Any] = field(default_factory=dict)
    def __post_init__(self):
        if not isinstance(self.doc_id,str) or not self.doc_id: raise ValueError("doc_id required")
        for n in ("score","combined_score"):
            v=getattr(self,n)
            if not isinstance(v,(int,float)) or v!=v or v in (float("inf"),float("-inf")): raise ValueError(n+" must be finite")
            setattr(self,n,float(v))
        if not isinstance(self.provenance,dict): raise ValueError("provenance must be object")
    def to_dict(self): return asdict(self)
