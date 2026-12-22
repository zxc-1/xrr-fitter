"""Console entry point for unattended XRR workflows."""

from __future__ import annotations

import argparse
import os
import sys
from collections.abc import Sequence
from multiprocessing import freeze_support

# The CLI owns only non-GUI rendering; select the non-Qt Matplotlib backend before
# importing the command facade, which transitively loads export serializers.
os.environ.setdefault("MPLBACKEND", "Agg")

from xrr_fitter.cli import commands, exit_codes

HANDLERS = {
    "fit": commands.run_fit,
    "mcmc": commands.run_mcmc,
    "export": commands.run_export,
    "validate": commands.run_validate,
}


def _configure_stdio() -> None:
    """Keep frozen Windows console output able to represent CLI messages."""
    if os.name != "nt":
        return
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            reconfigure(encoding="utf-8", errors="backslashreplace")


def _add_progress_flag(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--json-progress",
        action="store_true",
        help="把进度写成 stdout 的 JSON Lines，而不是 stderr 的文本行",
    )


def build_parser() -> argparse.ArgumentParser:
    """Build the complete subcommand parser."""
    parser = argparse.ArgumentParser(
        prog="xrr-fitter-cli",
        description="X 射线反射率拟合的无头命令行入口",
    )
    subparsers = parser.add_subparsers(dest="command")

    fit = subparsers.add_parser("fit", help="运行拟合流水线")
    fit.add_argument("project")
    fit.add_argument("--auto", action="store_true", help="走自动批次拟合路径")
    fit.add_argument("--no-history-read", action="store_true", help="本次不使用历史初值")
    fit.add_argument("--no-history-write", action="store_true", help="本次不保存历史记录")
    fit.add_argument(
        "--experimental-resolution-screen",
        action=argparse.BooleanOptionalAction,
        default=None,
        help="启用或关闭实验性分辨率筛选，仅限单片全局搜索。默认沿用工程，使用 --output 可保存设置",
    )
    fit.add_argument("--strategy", choices=("local", "smart", "global"), help="手动精修、智能分级或深度全局")
    fit.add_argument(
        "--batch-fit",
        choices=("independent", "auto-joint", "custom-joint"),
        help="逐条独立、自动联合或按显式共享规则联合",
    )
    fit.add_argument(
        "--noise-model",
        choices=("robust_log", "gaussian", "poisson"),
        help="覆盖工程噪声模式；Gaussian 需要已知标准差，Poisson 声明输入为原始非负整数计数",
    )
    fit.add_argument(
        "--skip-profiles",
        action="store_true",
        help="跳过耗时的似然剖面扫描与盆地恢复（快速预览模式）",
    )
    fit.add_argument("--output", help="把更新后的工程写到该路径")
    _add_progress_flag(fit)

    mcmc = subparsers.add_parser("mcmc", help="对选定候选运行 MCMC 采样")
    mcmc.add_argument("project")
    mcmc.add_argument("--dataset", required=True)
    mcmc.add_argument("--candidate", required=True)
    mcmc.add_argument("--walkers", type=int, required=True)
    mcmc.add_argument("--burn-in", type=int, required=True, dest="burn_in")
    mcmc.add_argument("--steps", type=int, required=True)
    mcmc.add_argument("--output")
    _add_progress_flag(mcmc)

    export = subparsers.add_parser("export", help="发布已有结果")
    export.add_argument("project")
    export.add_argument("output_dir")
    export.add_argument("--ort", action="store_true", help="额外产出 ORSO .ort 文件")

    validate = subparsers.add_parser("validate", help="只读校验工程与源文件")
    validate.add_argument("project")
    return parser


def _dispatch(arguments: argparse.Namespace) -> int:
    return HANDLERS[arguments.command](arguments)


def main(argv: Sequence[str] | None = None) -> int:
    """Enable frozen workers, parse arguments, and run one subcommand."""
    freeze_support()
    _configure_stdio()
    parser = build_parser()
    arguments = parser.parse_args(list(sys.argv[1:] if argv is None else argv))
    if arguments.command is None:
        parser.print_usage(sys.stderr)
        return exit_codes.INVALID_INPUT
    try:
        return _dispatch(arguments)
    except commands.CommandError as error:
        print(str(error), file=sys.stderr)
        return error.code


if __name__ == "__main__":
    raise SystemExit(main())
