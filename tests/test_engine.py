import json,unittest
from akfe.cli import main as cli_main
from akfe.engine import FusionEngine
from akfe.fusion.bandit_weighting import ThompsonBandit
DOCS=[{"doc_id":"1","title":"alpha search","snippet":"fusion ranking"},{"doc_id":"2","title":"beta","snippet":"unrelated cooking"}]
class TestEngine(unittest.TestCase):
    def test_query(self):
        r=FusionEngine(documents=DOCS,seed=1).query("alpha fusion",top_k=5)
        self.assertTrue(r); self.assertEqual(r[0].doc_id,"1"); json.dumps([x.to_dict() for x in r])
    def test_empty_no_fabrication(self): self.assertEqual(FusionEngine(seed=1).query("x"),[])
    def test_invalid(self):
        with self.assertRaises(ValueError): FusionEngine(documents=DOCS).query(" ",top_k=5)
        with self.assertRaises(ValueError): FusionEngine(documents=DOCS).query("x",top_k=0)
    def test_bandit(self):
        b=ThompsonBandit(["bm25","faiss"],seed=2); w=b.sample_weights(); self.assertAlmostEqual(sum(w.values()),1)
        b.update("bm25",True); self.assertEqual(b.get_params()["bm25"]["alpha"],2)
        with self.assertRaises(KeyError): b.update("nope",True)
    def test_cli_json(self): self.assertEqual(cli_main(["alpha","-k","1"]),0)
if __name__=="__main__": unittest.main()
