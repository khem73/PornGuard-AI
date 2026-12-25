import hashlib, json, tempfile, unittest
from pathlib import Path
from .manifest import load_and_validate, ManifestError

class ManifestTests(unittest.TestCase):
    def make_data(self, root):
        records=[]
        for i, split in enumerate(("train","train","validation","validation","test","test")):
            p=root/f"images/{i}.bin"; p.parent.mkdir(parents=True,exist_ok=True); p.write_bytes(f"fixture-{i}".encode())
            records.append({"id":str(i),"file":f"images/{i}.bin","sha256":hashlib.sha256(p.read_bytes()).hexdigest(),
              "label":"allowed" if i%2==0 else "blocked","source_group":f"group-{i}","split":split,
              "rights_status":"cleared","rights_evidence":f"test-evidence-{i}"})
        (root/"manifest.json").write_text(json.dumps({"schema_version":1,"dataset_id":"test","version":"1",
          "rights_review_status":"cleared","rights_review_evidence":["test-only"],"records":records}))
    def test_valid_manifest(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); self.make_data(root)
            manifest, rows=load_and_validate(root)
            self.assertEqual(len(rows),6); self.assertEqual(manifest["dataset_id"],"test")
    def test_unreviewed_dataset_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); self.make_data(root)
            p=root/"manifest.json"; data=json.loads(p.read_text()); data["rights_review_status"]="pending"; p.write_text(json.dumps(data))
            with self.assertRaises(ManifestError): load_and_validate(root)
    def test_source_group_leakage_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); self.make_data(root)
            p=root/"manifest.json"; data=json.loads(p.read_text()); data["records"][0]["source_group"]=data["records"][2]["source_group"]; p.write_text(json.dumps(data))
            with self.assertRaises(ManifestError): load_and_validate(root)
    def test_hash_mismatch_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); self.make_data(root)
            p=root/"manifest.json"; data=json.loads(p.read_text()); data["records"][0]["sha256"]="0"*64; p.write_text(json.dumps(data))
            with self.assertRaises(ManifestError): load_and_validate(root)

if __name__ == "__main__": unittest.main()
