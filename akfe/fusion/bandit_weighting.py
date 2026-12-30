import random
from typing import Dict,List,Optional
class ThompsonBandit:
    def __init__(self,sources:List[str],seed:Optional[int]=None):
        if not sources or len(set(sources))!=len(sources): raise ValueError("unique sources required")
        self.stats={s:{"alpha":1,"beta":1} for s in sources}; self._rng=random.Random(seed)
    def sample_weights(self)->Dict[str,float]:
        s={k:self._rng.betavariate(v["alpha"],v["beta"]) for k,v in self.stats.items()}; t=sum(s.values())
        return {k:v/t for k,v in s.items()} if t>0 else {k:1/len(s) for k in s}
    def update(self,source:str,reward:bool):
        if source not in self.stats: raise KeyError(source)
        self.stats[source]["alpha" if reward else "beta"]+=1
    def get_params(self): return {k:dict(v) for k,v in self.stats.items()}
