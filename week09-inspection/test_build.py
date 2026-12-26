import unittest, tempfile
from build import ROOT, judge, check, order, run, json, Path

base=json.loads((ROOT/'raw/R02.json').read_text(encoding='utf-8'))
def sample(**kw):
    return dict(base,**kw)
class Cases(unittest.TestCase):
    def test_upper(self):
        self.assertEqual(judge(base)['jobs'],['複判外觀'])
    def test_lower(self):
        self.assertEqual(judge(sample(length='19.90'))['verdict'],'符合規格')
    def test_both(self):
        self.assertEqual(judge(sample(length='20.11'))['jobs'],['覆核尺寸','複判外觀'])
    def test_below(self):
        self.assertIn('0.01 mm',judge(sample(length='19.89'))['gap'])
    def test_missing(self):
        r=judge(sample(unit=None,time=None,model=None))
        self.assertEqual(r['verdict'],'暫不判定')
        self.assertEqual(r['jobs'],['確認單位','複判外觀','補登時間','補登型號'])
    def test_visual(self):
        self.assertEqual(judge(sample(visual='未提供'))['jobs'],[])
    def test_aoi(self):
        self.assertEqual(judge(sample(length='20.14',aoi='未警示',visual='未提供'))['jobs'],['覆核尺寸'])
    def test_sort(self):
        self.assertLess(order(base),order(sample(time=None)))
        self.assertLess(order(base),order(sample(model=None)))
        self.assertLess(order(base),order(sample(id='R10')))
    def test_invalid(self):
        for k,v in [('unit','cm'),('id','R12'),('length','20.100'),('date','2026-02-29'),('model','B01'),('visual','已放行'),('time','24:01'),('extra','x')]:
            with self.subTest(k=k),self.assertRaises(ValueError):
                check(sample(**{k:v}),'R02')
    def test_edit(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            (p/'raw').mkdir()
            f=p/'raw/R02.json'
            f.write_text(json.dumps(base))
            run(p)
            self.assertEqual(run(p,True),(1,[]))
            f.write_text(json.dumps(sample(length='20.11')))
            with self.assertRaises(ValueError): run(p,True)
            self.assertEqual(run(p),(1,['assets/catalog.js']))
            self.assertIn('覆核尺寸',(p/'assets/catalog.js').read_text(encoding='utf-8'))
    def test_current(self):
        self.assertEqual(run(verify=True)[1],[])
if __name__=='__main__': unittest.main(verbosity=2)
