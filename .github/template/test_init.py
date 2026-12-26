"""Exercise the initializer in a disposable checkout without GitHub credentials."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
INITIALIZER = Path(".github/template/init.py")
METADATA = Path(".github/template/metadata.json")
WORKFLOWS = Path(".github/workflows")
INIT_WORKFLOW = WORKFLOWS / "init.yaml"
RELEASE_CONFIG = Path("release-please-config.json")
PACKAGE = Path("package.json")
LOCKFILE = Path("package-lock.json")
CHART = Path("charts/__APP_NAME__")


class InitializerTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / INITIALIZER.parent).mkdir(parents=True)
        for path in (INITIALIZER, METADATA, Path("README.md"), RELEASE_CONFIG, PACKAGE, LOCKFILE):
            shutil.copyfile(ROOT / path, self.root / path)
        shutil.copytree(ROOT / CHART, self.root / CHART)
        shutil.copytree(ROOT / WORKFLOWS, self.root / WORKFLOWS)
        # Current workflows may have no placeholders, so seed one at each depth.
        ci = self.root / WORKFLOWS / "ci.yaml"
        ci.write_bytes(ci.read_bytes() + b"\n# __REPOSITORY__\n")
        nested = self.root / WORKFLOWS / "fixtures" / "unchanged.yaml"
        nested.parent.mkdir()
        nested.write_bytes(b"# __APP_NAME__\r\n# __MODULE_PATH__")
        self.run_cli("git", "init", "--quiet")
        self.run_cli("git", "add", "--force", ".")

    def run_cli(self, *args):
        subprocess.run(args, cwd=self.root, check=True, capture_output=True)

    def initialize(self, repository):
        self.run_cli(sys.executable, str(INITIALIZER), "--repository", repository)

    def snapshot(self, directory):
        return {
            path.relative_to(self.root): path.read_bytes()
            for path in (self.root / directory).rglob("*")
            if path.is_file() and path.relative_to(self.root).parts[0] != ".git"
        }

    def test_source_repository_is_unchanged(self):
        source = json.loads((self.root / METADATA).read_text())["source"]
        before = self.snapshot(".")
        self.initialize(source)
        self.assertEqual(self.snapshot("."), before)

    def test_generated_repository_preserves_workflow_bytes(self):
        workflows = self.snapshot(WORKFLOWS)
        del workflows[INIT_WORKFLOW]
        self.initialize("template-check/Example-Project")
        readme = (self.root / "README.md").read_text()
        self.assertTrue(readme.startswith("# example-project\n"))
        self.assertIn("`template-check/Example-Project`", readme)
        release_config = json.loads((self.root / RELEASE_CONFIG).read_text())
        self.assertEqual(release_config["packages"]["."]["package-name"], "example-project")
        self.assertEqual(json.loads((self.root / PACKAGE).read_text())["name"], "example-project")
        lockfile = json.loads((self.root / LOCKFILE).read_text())
        self.assertEqual(lockfile["name"], "example-project")
        self.assertEqual(lockfile["packages"][""]["name"], "example-project")
        self.assertFalse((self.root / CHART).exists())
        chart = self.root / "charts/example-project/Chart.yaml"
        self.assertIn("name: example-project", chart.read_text().splitlines())
        self.assertFalse((self.root / INITIALIZER.parent).exists())
        self.assertFalse((self.root / INIT_WORKFLOW).exists())
        self.assertEqual(self.snapshot(WORKFLOWS).keys(), workflows.keys())
        for path, content in workflows.items():
            with self.subTest(path=path):
                self.assertEqual((self.root / path).read_bytes(), content)


if __name__ == "__main__":
    unittest.main(verbosity=2)
