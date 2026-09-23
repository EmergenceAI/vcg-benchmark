import importlib.util
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from vcg_benchmark.runtime import configure_local_runtime

spec = importlib.util.spec_from_file_location("bootstrap", Path(__file__).resolve().parents[1] / "scripts/bootstrap_external_tools.py")
bootstrap = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bootstrap)


class BootstrapTests(unittest.TestCase):
    def test_selects_native_installer_assets(self):
        self.assertEqual(bootstrap.elan_asset("Windows", "AMD64"), "elan-x86_64-pc-windows-msvc.zip")
        self.assertEqual(bootstrap.elan_asset("Linux", "x86_64"), "elan-x86_64-unknown-linux-gnu.tar.gz")
        with self.assertRaises(ValueError):
            bootstrap.elan_asset("Windows", "arm64")

    def test_runtime_discovery_is_idempotent_and_preserves_explicit_environment(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {"PATH": "original"}, clear=True):
            root = Path(tmp)
            binary = root / ".runtime/elan/bin"
            binary.mkdir(parents=True)
            (binary / ("lake.exe" if os.name == "nt" else "lake")).touch()
            configure_local_runtime(root)
            configure_local_runtime(root)
            self.assertEqual(os.environ["PATH"].split(os.pathsep).count(str(binary)), 1)
            self.assertEqual(os.environ["ELAN_HOME"], str(binary.parent))
            os.environ["VCG_GTED_LEAN_WORKSPACE"] = "custom"
            workspace = root / ".external-tools/mathlib-v4.20.0"
            workspace.mkdir(parents=True)
            (workspace / "lakefile.lean").touch()
            configure_local_runtime(root)
            self.assertEqual(os.environ["VCG_GTED_LEAN_WORKSPACE"], "custom")

    def test_setup_refuses_to_replace_dirty_tool_checkout(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(bootstrap, "ROOT", Path(tmp)):
            repo = Path(tmp) / "tool"
            repo.mkdir()
            tool = {"path": "tool", "repository": "https://example.org/tool", "commit": "new"}
            answers = iter([tool["repository"], "tracked.py", " M tracked.py"])
            with patch.object(bootstrap, "git_output", side_effect=lambda *args: next(answers)), patch.object(bootstrap, "run"), patch.object(bootstrap.subprocess, "run") as run:
                run.return_value.stdout = "old"
                with self.assertRaisesRegex(RuntimeError, "uncommitted changes"):
                    bootstrap.sync_tools({"tools": {"tool": tool}})
