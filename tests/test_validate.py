import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from tools.validate import validate

class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root/"registry").mkdir()
        (self.root/"Demo").mkdir()
        (self.root/"Demo"/"README.md").write_text("Synthetic fixture")
        self.project = dict(name="Demo", upstream="https://github.com/example/demo", status="candidate", version=None, commit=None, license_review=None, patches=[])
    def write(self, projects=None):
        (self.root/"registry"/"projects.json").write_text(json.dumps({"schema":1,"projects":projects if projects is not None else [self.project]}))
    def admit(self):
        p=self.root/"Demo"/"patches"/"example.patch"
        p.parent.mkdir()
        p.write_text("synthetic patch bytes")
        self.project.update(status="admitted", version="v1", commit="a"*40, license_review="synthetic review", patches=[{"path":"Demo/patches/example.patch","sha256":hashlib.sha256(p.read_bytes()).hexdigest()}])
        return p
    def test_candidate(self):
        self.write()
        self.assertEqual(validate(self.root),1)
    def test_duplicate(self):
        self.write([self.project,self.project])
        with self.assertRaises(ValueError): validate(self.root)
    def test_candidate_pin_rejected(self):
        self.project["commit"]="a"*40
        self.write()
        with self.assertRaises(ValueError): validate(self.root)
    def test_admitted(self):
        self.admit()
        self.write()
        self.assertEqual(validate(self.root),1)
    def test_digest_mismatch(self):
        self.admit().write_text("changed")
        self.write()
        with self.assertRaises(ValueError): validate(self.root)
    def test_traversal(self):
        self.admit()
        self.project["patches"][0]["path"]="Demo/patches/../../bad.patch"
        self.write()
        with self.assertRaises(ValueError): validate(self.root)
    def test_symlink(self):
        p=self.admit()
        outside=self.root/"other.patch"
        p.rename(outside)
        p.symlink_to(outside)
        self.write()
        with self.assertRaises(ValueError): validate(self.root)
    def test_unpinned(self):
        self.admit()
        self.project["commit"]="main"
        self.write()
        with self.assertRaises(ValueError): validate(self.root)
    def test_schema_type(self):
        for schema in (True, 1.0):
            with self.subTest(schema=schema):
                (self.root/"registry"/"projects.json").write_text(json.dumps({"schema":schema,"projects":[self.project]}))
                with self.assertRaises(ValueError): validate(self.root)
    def test_duplicate_json_keys(self):
        self.write()
        path=self.root/"registry"/"projects.json"
        path.write_text(path.read_text().replace('"schema": 1','"schema": 1, "schema": 1'))
        with self.assertRaises(ValueError): validate(self.root)
    def test_extra_registry_field(self):
        self.write()
        path=self.root/"registry"/"projects.json"
        data=json.loads(path.read_text())
        data["unexpected"]=True
        path.write_text(json.dumps(data))
        with self.assertRaises(ValueError): validate(self.root)
    def test_registry_parent_not_directory(self):
        self.write()
        original=self.root/"registry"
        original.rename(self.root/"alternate")
        original.symlink_to(self.root/"alternate",target_is_directory=True)
        with self.assertRaises(ValueError): validate(self.root)
    def test_invalid_upstream(self):
        self.project["upstream"]="https://github.com/example/.."
        self.write()
        with self.assertRaises(ValueError): validate(self.root)
    def test_unlisted_patch(self):
        p=self.admit()
        (p.parent/"unlisted.patch").write_text("synthetic unlisted data")
        self.write()
        with self.assertRaises(ValueError): validate(self.root)
    def test_candidate_patch_file(self):
        p=self.root/"Demo"/"patches"/"example.patch"
        p.parent.mkdir()
        p.write_text("synthetic unlisted data")
        self.write()
        with self.assertRaises(ValueError): validate(self.root)
    def test_registered_nested_patch(self):
        p=self.admit()
        sub=p.parent/"nested"
        sub.mkdir()
        p.rename(sub/p.name)
        self.project["patches"][0]["path"]="Demo/patches/nested/example.patch"
        self.write()
        self.assertEqual(validate(self.root),1)
