import sys
import unittest
from pathlib import Path
import numpy as np
import SimpleITK as sitk
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from extract_geometry import measure

class GeometryTests(unittest.TestCase):
    def test_physical_units(self):
        a=np.zeros((30,20,20),dtype=np.uint16)
        a[:,10:15,5:9]=100
        a[12:16,2:6,3:8]=201
        img=sitk.GetImageFromArray(a)
        img.SetSpacing((2.,1.,1.))
        m=measure(img)[1]
        self.assertAlmostEqual(m['disc_volume_mm3'],160.)
        self.assertAlmostEqual(m['disc_si_extent_mm'],4.)
        self.assertAlmostEqual(m['canal_si_slab_area_proxy_mm2'],40.)
    def test_empty_canal(self):
        img=sitk.GetImageFromArray(np.zeros((10,10,10),dtype=np.uint16))
        self.assertEqual(measure(img),{})

if __name__=='__main__':
    unittest.main()
