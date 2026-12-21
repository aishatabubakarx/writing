import json, unittest
from study import cases, accepts
from ledger import reconcile, DEMO
from growth import rank, SAMPLE

class Tests(unittest.TestCase):
    def test_matrix(self):
        for tag,raw in cases():
            self.assertEqual(accepts(raw,2),tag=="valid")
    def test_order(self):
        rows=DEMO.splitlines()
        for stream in (rows, reversed(rows)):
            result=reconcile(stream)
            self.assertEqual(result["net_cents"],3750)
            self.assertEqual(result["conflicts"],["b"])
    def test_equal_sales(self):
        self.assertEqual(reconcile(DEMO.splitlines()[:3])["net_cents"],10000)
    def test_invalid_values(self):
        for x in [None,True,0,-1,1.5,"50",[]]:
            self.assertFalse(accepts(json.dumps(dict(id="a",type="sale",cents=x)),2))
    def test_ranking(self):
        rows=json.loads(SAMPLE)
        self.assertEqual(rank(rows)[0][0],"Phoenix")
        self.assertEqual(rank(rows,True)[0][0],"Austin")
        with self.assertRaises(ValueError):
            rank(rows+rows)
if __name__=="__main__":
    unittest.main()
