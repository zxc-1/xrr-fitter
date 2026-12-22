"""Opt-in PyInstaller test hook. Leave freeze_support and Qt startup to the real entry."""
import os
import sys


def role(args):
    if not args:
        return "gui"
    if len(args) == 3 and args[0] == "--multiprocessing-fork":
        params = [s.partition("=") for s in args[1:]]
        if {k for k, _, _ in params} == {"parent_pid", "pipe_handle"} and all(v.isdecimal() for _, _, v in params):
            return "worker"
    return None


if getattr(sys, "frozen", False) and os.getenv("PROBE_PHASE") in ("fit", "restart"):
    _role = role(sys.argv[1:])
    if _role:
        from frozen_observer import arm
        arm(_role)
