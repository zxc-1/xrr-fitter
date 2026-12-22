"""Offline checks. Set PROBE_SMOKE_SOURCE only via the macOS smoke subcommand."""
import os
from pathlib import Path
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def smoke_entry():
    # A non-frozen macOS child re-imports the entry point under __mp_main__.
    sys.path.insert(0, str(Path(os.environ["PROBE_SMOKE_SOURCE"]) / "src"))
    from frozen_observer import arm
    if __name__ == "__mp_main__":
        arm("worker")
    else:
        arm("gui")
        from xrr_fitter.__main__ import main
        raise SystemExit(main([]))


class FrozenChecks(unittest.TestCase):
    def setUp(self):
        for name in ("frozen_probe", "rth_frozen", "frozen_observer"):
            self.assertTrue((HERE / (name + ".py")).is_file(), name)

    def test_only_direct_gui_launch(self):
        from rth_frozen import role
        self.assertEqual(role([]), "gui")
        self.assertEqual(role(["--multiprocessing-fork", "parent_pid=12", "pipe_handle=32"]), "worker")
        for argv in (["-c", "resource_tracker"], ["-B", "-c", "forkserver"], ["--help"]):
            self.assertIsNone(role(argv))

    def test_spec_preserves_production(self):
        from frozen_probe import render
        text = 'pathex=[str(source_root / "src")],\nruntime_hooks=[],\nname="xrr-fitter",'
        text += '\nhiddenimports=["xlsxwriter", "xrr_fitter.physics._kernel"],'
        probe = render(text)
        self.assertIn('"frozen_observer"', probe)
        self.assertIn('"PySide6.QtTest"', probe)
        self.assertIn("rth_frozen.py", probe)
        self.assertIn('name="xrr-fitter-probe"', probe)
        self.assertIn("source_root", probe)
        for wrong in (text.replace("runtime_hooks=[]", "runtime_hooks=[other]"), text+text):
            with self.assertRaises(ValueError):
                render(wrong)

    def test_gui_and_worker_are_never_both_armed(self):
        from rth_frozen import role
        import multiprocessing.spawn
        # Inspect how this local CPython spells a helper launch. No Windows impersonation.
        helper = multiprocessing.spawn.get_command_line(pipe_handle=15)[1:]
        self.assertIsNone(role(helper))
        self.assertIsNone(role(["--multiprocessing-fork"]))
        self.assertIsNone(role(["--multiprocessing-fork", "parent_pid=bad", "pipe_handle=10"]))

    def test_refuse_changed_input(self):
        from frozen_probe import copy_inputs
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "bounded.xrrproj.json").write_bytes(b"changed")
            (root / "bounded.xy").write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "input"):
                copy_inputs(root, root)

    def test_require_matching_processes_and_results(self):
        from frozen_probe import verify
        first = dict(pid=10, worker_pid=20, kernel_sha256="a", result={"objective": 1},
                     saved_sha256="b", qt="windows", closed=True)
        second = dict(first, pid=30)
        del second["worker_pid"]
        child = dict(pid=20, ppid=10, phase="fit", start_method="spawn", kernel_sha256="a",
                     result=first["result"], native_calls=12)
        verify(first, child, second, "windows")
        for bad in (dict(phase="restart"), dict(pid=22), dict(ppid=11), dict(start_method="fork"), dict(native_calls=0),
                    dict(kernel_sha256="x"), dict(result={})):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                verify(first, dict(child, **bad), second, "windows")
        for bad in (dict(pid=10), dict(worker_pid=99), dict(result={}), dict(qt="offscreen"), dict(closed=False),
                    dict(saved_sha256="x"), dict(kernel_sha256="x")):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                verify(first, child, dict(second, **bad), "windows")


if sys.platform == "darwin" and os.getenv("PROBE_SMOKE_SOURCE") and os.getenv("PROBE_PHASE"):
    smoke_entry()
elif __name__ == "__main__":
    unittest.main()
