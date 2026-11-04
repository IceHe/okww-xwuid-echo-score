import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("verify_plugin_package", ROOT / "scripts/verify_plugin_package.py")
verifier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(verifier)


class TestPluginPackage(unittest.TestCase):
    def test_distribution_package_is_ready_for_both_install_methods(self):
        result = verifier.verify_package(ROOT)
        manifest = json.loads((ROOT / "echo-score/manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(f"v{manifest['version']}", result["tag"])

    def test_stale_zip_is_rejected_before_publishing(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            shutil.copytree(ROOT / "echo-score", root / "echo-score", ignore=shutil.ignore_patterns("__pycache__"))
            shutil.copy2(ROOT / "echo-score.zip", root / "echo-score.zip")
            (root / "echo-score/echo_score_page.py").write_text("# changed page\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "ZIP content differs"):
                verifier.verify_package(root)

    def test_github_source_archive_cannot_replace_the_plugin_zip(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            shutil.copytree(ROOT / "echo-score", root / "echo-score", ignore=shutil.ignore_patterns("__pycache__"))
            with zipfile.ZipFile(ROOT / "echo-score.zip") as source, \
                    zipfile.ZipFile(root / "echo-score.zip", "w") as target:
                for name in source.namelist():
                    target.writestr("okww-xwuid-echo-score-main/" + name, source.read(name))
                target.writestr("okww-xwuid-echo-score-main/README.md", "Repository README")
            with self.assertRaisesRegex(ValueError, "exactly the plugin files"):
                verifier.verify_package(root)


if __name__ == "__main__":
    unittest.main()
