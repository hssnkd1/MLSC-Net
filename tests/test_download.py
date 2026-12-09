import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from download_data import md5, download

class DownloadTests(unittest.TestCase):
    def test_download_and_reuse(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            source = root / 'src'; source.mkdir()
            dest = root / 'dst'; dest.mkdir()
            file = source / 'example.csv'; file.write_bytes(b'abc')
            expected = '900150983cd24fb0d6963f7d28e17f72'
            self.assertEqual(md5(file), expected)
            download(file.name, expected, source.as_uri() + '/', dest)
            self.assertEqual((dest / file.name).read_bytes(), b'abc')
            download(file.name, expected, source.as_uri() + '/', dest)
    def test_reject_bad_checksum(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            source = root / 'src'; source.mkdir()
            dest = root / 'dst'; dest.mkdir()
            (source / 'example.csv').write_bytes(b'abc')
            with self.assertRaises(ValueError):
                download('example.csv', '0'*32, source.as_uri() + '/', dest)
            self.assertFalse((dest / 'example.csv').exists())
            self.assertFalse((dest / 'example.csv.part').exists())

if __name__ == '__main__':
    unittest.main()
