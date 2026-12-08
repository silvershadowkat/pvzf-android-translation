import struct,sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from season1_payload import patch_unity_namespace

def elf_fixture(wide=True,flags=2):
 raw=bytearray(2048);raw[:4]=b'\x7fELF';raw[4]=2 if wide else 1
 shoff=256;size=64 if wide else 40
 struct.pack_into('<Q' if wide else '<I',raw,40 if wide else 32,shoff)
 struct.pack_into('<HH',raw,58 if wide else 46,size,1)
 values=(0,1,flags,512,512,1024,0,0,1,0)
 struct.pack_into('<IIQQQQIIQQ' if wide else '<IIIIIIIIII',raw,shoff,*values)
 literals=[b'assets/bin/Data/unity_app_guid',b'assets/bin/Data/unity_app_guid',b'assets/bin/Data',b'assets/bin/',b'bin/Data/boot.config']
 raw[512:512+len(b'\0'.join(literals))]=b'\0'.join(literals)
 return bytes(raw)

class Season1PayloadTest(unittest.TestCase):
 def test_path_adaptation_preserves_headers_and_length(self):
  for wide in (True,False):
   with self.subTest(wide=wide):
    before=elf_fixture(wide);after=patch_unity_namespace(before)
    self.assertEqual(after[:512],before[:512]);self.assertEqual(len(after),len(before))
    self.assertIn(b'assets/aby/Data/unity_app_guid',after);self.assertIn(b'aby/Data/boot.config',after);self.assertNotIn(b'bin/Data',after)
 def test_rejects_writable_executable_or_unmapped_bytes(self):
  for flags in (3,6,7,0):
   with self.subTest(flags=flags),self.assertRaises(AssertionError):patch_unity_namespace(elf_fixture(flags=flags))
 def test_changed_source_schema_is_rejected(self):
  with self.assertRaises(AssertionError):patch_unity_namespace(elf_fixture().replace(b'boot.config',b'boot.config bin/Data'))
if __name__=='__main__':unittest.main()
