import hashlib, json, tempfile, unittest
from pathlib import Path
from PIL import Image
from .manifest import load_and_validate, ManifestError

class ManifestTests(unittest.TestCase):
    def make_data(self, root):
        records=[]
        evidence=root/"rights"; evidence.mkdir(parents=True,exist_ok=True)
        (evidence/"dataset-review.md").write_text("test fixture only")
        for i, split in enumerate(("train","train","validation","validation","test","test")):
            p=root/f"images/{i}.png"; p.parent.mkdir(parents=True,exist_ok=True); Image.new("RGB",(12,12),(i*20, i*20, i*20)).save(p)
            records.append({"id":str(i),"file":f"images/{i}.png","sha256":hashlib.sha256(p.read_bytes()).hexdigest(),
              "label":"allowed" if i%2==0 else "blocked","source_group":f"group-{i}","split":split,
              "rights_status":"cleared","rights_evidence":f"rights/record-{i}.md"})
            (evidence/f"record-{i}.md").write_text("test fixture only")
        (root/"manifest.json").write_text(json.dumps({"schema_version":1,"dataset_id":"test","version":"1",
          "rights_review_status":"cleared","rights_review_evidence":["rights/dataset-review.md"],"records":records}))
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
    def test_duplicate_image_content_across_splits_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); self.make_data(root)
            source=root/"images/0.png"; duplicate=root/"images/2.png"
            duplicate.write_bytes(source.read_bytes())
            p=root/"manifest.json"; data=json.loads(p.read_text())
            data["records"][2]["sha256"]=hashlib.sha256(duplicate.read_bytes()).hexdigest()
            p.write_text(json.dumps(data))
            with self.assertRaisesRegex(ManifestError,"duplicate image content"):
                load_and_validate(root)
    def test_missing_record_rights_evidence_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); self.make_data(root)
            p=root/"manifest.json"; data=json.loads(p.read_text())
            data["records"][0]["rights_evidence"]="rights/not-present.md"; p.write_text(json.dumps(data))
            with self.assertRaises(ManifestError): load_and_validate(root)
    def test_missing_dataset_rights_evidence_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); self.make_data(root)
            p=root/"manifest.json"; data=json.loads(p.read_text())
            data["rights_review_evidence"]=["rights/missing.md"]; p.write_text(json.dumps(data))
            with self.assertRaises(ManifestError): load_and_validate(root)
    def test_hash_mismatch_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); self.make_data(root)
            p=root/"manifest.json"; data=json.loads(p.read_text()); data["records"][0]["sha256"]="0"*64; p.write_text(json.dumps(data))
            with self.assertRaises(ManifestError): load_and_validate(root)
    def test_non_image_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); self.make_data(root)
            image=root/"images/0.bin"; image.write_bytes(b"not an image")
            p=root/"manifest.json"; data=json.loads(p.read_text())
            data["records"][0]["sha256"]=hashlib.sha256(image.read_bytes()).hexdigest()
            data["records"][0]["file"]="images/0.bin"
            p.write_text(json.dumps(data))
            with self.assertRaises(ManifestError): load_and_validate(root)
    def test_animated_image_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); self.make_data(root)
            image=root/"images/0.gif"
            frames=[Image.new("RGB",(12,12),(1,2,3)),Image.new("RGB",(12,12),(4,5,6))]
            frames[0].save(image,save_all=True,append_images=frames[1:],duration=100,loop=0)
            p=root/"manifest.json"; data=json.loads(p.read_text())
            data["records"][0]["file"]="images/0.gif"
            data["records"][0]["sha256"]=hashlib.sha256(image.read_bytes()).hexdigest()
            p.write_text(json.dumps(data))
            with self.assertRaisesRegex(ManifestError,"multi-frame"):
                load_and_validate(root)
    def test_symlinked_manifest_outside_dataset_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/"dataset"; root.mkdir(); self.make_data(root)
            external=Path(d)/"external.json"; external.write_text((root/"manifest.json").read_text())
            (root/"manifest.json").unlink()
            (root/"manifest.json").symlink_to(external)
            with self.assertRaisesRegex(ManifestError,"escapes"):
                load_and_validate(root)

if __name__ == "__main__": unittest.main()
