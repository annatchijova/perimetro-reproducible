import json, math, unittest
from pathlib import Path
from perimetro import distance, evaluate, R

class Tests(unittest.TestCase):
    def config(self, point_m=500, m=0):
        return {"modo":"privado","radio_m":500,"margen_modelo_m":m,
            "centro":{"lat":0,"lon":0,"incertidumbre_m":0,"fuente":"sintético"},
            "puntos":[{"nombre":"p","lat":0,"lon":math.degrees(point_m/R),
                       "incertidumbre_m":0,"fuente":"sintético"}]}
    def label(self, cfg):
        return evaluate(cfg)["resultados"][0]["relacion_geometrica"]
    def test_equator(self):
        self.assertAlmostEqual(distance(0,0,0,1),111195.0802,places=3)
    def test_demo(self):
        cfg=json.loads(Path("demo.json").read_text())
        self.assertEqual([x["relacion_geometrica"] for x in evaluate(cfg)["resultados"]],
                         ["INTERIOR HIPOTÉTICO","ABSTAIN","EXTERIOR HIPOTÉTICO"])
    def test_touch(self):
        self.assertEqual(self.label(self.config(500,0)), "ABSTAIN")
        self.assertEqual(self.label(self.config(498,3)), "ABSTAIN")
        self.assertEqual(self.label(self.config(502,3)), "ABSTAIN")
    def test_no_margin(self):
        self.assertEqual(self.label(self.config(450,None)), "ABSTAIN")
    def test_missing_center(self):
        self.assertEqual(evaluate({"modo":"pedido","radio_m":500})["resultados"],[])
    def test_invalid(self):
        c=self.config()
        c["centro"]["lat"]=True
        with self.assertRaises(ValueError):
            evaluate(c)
    def test_no_legal_verdict(self):
        self.assertEqual(evaluate(self.config(100))["estado"],"ABSTAIN")
