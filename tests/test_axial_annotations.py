import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from axial_annotations import parse,aggregate

SCHEMA={'objects':'object','level':'level','region':'region','grade':'grade','diameter_mm':'diameter'}
def fixture(grade='Stenosis',diameter='8.4'):
    return f'<annotation><object><level>L4-L5</level><region>CCS</region><grade>{grade}</grade><diameter>{diameter}</diameter></object></annotation>'

class AxialTests(unittest.TestCase):
    def test_valid(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'a.xml';p.write_text(fixture())
            rows=list(parse(p,'p1',SCHEMA))
            self.assertEqual(rows[0]['grade'],1)
            self.assertEqual(rows[0]['ap_mm'],8.4)
            self.assertEqual(aggregate(rows)['n_patients'],1)
    def test_unknown_grade(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'a.xml';p.write_text(fixture('unknown'))
            with self.assertRaises(ValueError): list(parse(p,'p1',SCHEMA))
    def test_bad_diameter(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'a.xml';p.write_text(fixture(diameter='NaN'))
            with self.assertRaises(ValueError): list(parse(p,'p1',SCHEMA))
    def test_repeated_slice_objects_not_patients(self):
        r={'patient':'p1','level':'L4-L5','region':'CCS','grade':1,'ap_mm':8.4}
        a=aggregate([r,r])
        self.assertEqual(a['n_annotation_objects'],2)
        self.assertEqual(a['n_patient_level_region_keys'],1)
        self.assertEqual(a['n_patients'],1)

if __name__=='__main__': unittest.main()
