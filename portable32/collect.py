"""Publish selected synthetic reports. Never walk a runner's home or TEMP."""
from pathlib import Path
import shutil
import sys


def files():
    yield from ("host.json", "closure.json", "q/report.json", "q/B1 Mo.xy",
                "simd/toolchain.json", "simd/loops.json", "simd/report.json")
    for name in ("summary.json", "manifest.json", "install.requirements", "install.command.json",
                 "install.stdout", "install.stderr", "pip-check.command.json", "pip-check.stdout",
                 "pip-check.stderr"):
        yield "install/" + name
    for label in ("A", "B"):
        yield f"simd/{label}/build.json"
        yield f"simd/{label}/_kernel.asm"
        for action in ("compile", "link"):
            for suffix in (".log", ".json", "-result.json"):
                yield f"simd/{label}/{action}{suffix}"
    for label in ("A1", "B1", "B2", "A2"):
        for name in ("worker.json", "worker.log", "worker-result.json", "loaded.json",
                     "bench/report.json", "bench/B1 Mo.xy"):
            yield f"simd/{label}/{name}"


def collect(source, output):
    source = source.resolve(strict=True)
    output.mkdir()
    for item in files():
        src = source / item
        if not src.is_file() or src.is_symlink() or src.resolve() != source / item:
            continue
        dst = output / item
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        print(item, dst.stat().st_size, flush=True)


if __name__ == "__main__":
    collect(Path(sys.argv[1]), Path(sys.argv[2]))
