from __future__ import annotations

import importlib.metadata
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import sysconfig
import tarfile
import time
import tomllib
import zipfile
from email import policy
from email.parser import BytesParser
from pathlib import Path, PurePosixPath

import pytest
from packaging.markers import Marker
from packaging.requirements import Requirement
from tools import build_release_spec
from tools.verify_distribution import canonicalize_sdist

ROOT = Path(__file__).resolve().parents[2]
RELEASE_SPEC = ROOT / "verification" / "release-spec.json"
BUILD_VERSIONS = {"setuptools": "84.2.1", "wheel": "0.46.2"}
PINNED_VCS_URL = re.compile(r"@[0-9a-f]{40}$")


def _release_spec() -> dict[str, object]:
    return json.loads(RELEASE_SPEC.read_text(encoding="utf-8"))


def test_gui_entrypoint_and_shell_modules_are_explicit() -> None:
    payload = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert payload["project"]["gui-scripts"] == {"xrr-fitter": "xrr_fitter.__main__:main"}
    assert payload["project"]["scripts"] == {
        "xrr-fitter-cli": "xrr_fitter.cli.main:main",
    }
    required = {
        ROOT / "src/xrr_fitter/__main__.py",
        ROOT / "src/xrr_fitter/gui/__init__.py",
        ROOT / "src/xrr_fitter/gui/application.py",
        ROOT / "src/xrr_fitter/gui/document.py",
        ROOT / "src/xrr_fitter/gui/main_window.py",
        ROOT / "src/xrr_fitter/cli/__init__.py",
        ROOT / "src/xrr_fitter/cli/main.py",
    }
    assert all(path.is_file() and not path.is_symlink() for path in required)


def test_all_declared_package_dependencies_are_exactly_pinned() -> None:
    payload = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    groups = {
        "build-system.requires": payload["build-system"]["requires"],
        "project.dependencies": payload["project"]["dependencies"],
        "project.optional-dependencies.test": payload["project"]["optional-dependencies"]["test"],
        "tool.xrr.windows-packaging.requires": payload["tool"]["xrr"]["windows-packaging"]["requires"],
    }
    unpinned = []
    for group, values in groups.items():
        for value in values:
            requirement = Requirement(value)
            specifiers = tuple(requirement.specifier)
            exact_version = len(specifiers) == 1 and specifiers[0].operator == "==" and "*" not in specifiers[0].version
            exact_vcs_commit = requirement.url is not None and PINNED_VCS_URL.search(requirement.url)
            if not exact_version and not exact_vcs_commit:
                unpinned.append(f"{group}: {value}")

    assert unpinned == []


def test_release_spec_renders_both_script_tables() -> None:
    rendered = build_release_spec._fixture_toml(  # noqa: SLF001
        {
            "project": {
                "name": "x",
                "version": "0",
                "requires-python": ">=3.12",
                "dependencies": [],
                "optional-dependencies": {"test": []},
                "gui-scripts": {"xrr-fitter": "xrr_fitter.__main__:main"},
                "scripts": {"xrr-fitter-cli": "xrr_fitter.cli.main:main"},
            }
        }
    )

    assert "[project.gui-scripts]" in rendered
    assert "[project.scripts]" in rendered
    assert '"xrr_fitter.cli.main:main"' in rendered


def _repository_inputs(policy: dict[str, object]) -> tuple[PurePosixPath, ...]:
    result = subprocess.run(
        ("git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"),
        cwd=ROOT,
        check=True,
        capture_output=True,
    )
    directories = set(policy["input_directories"])
    files = set(policy["input_files"])
    paths = tuple(PurePosixPath(value.decode("utf-8")) for value in result.stdout.split(b"\0") if value)
    selected = tuple(path for path in paths if path.as_posix() in files or path.parts[0] in directories)
    assert {path.as_posix() for path in selected if len(path.parts) == 1} == files
    assert {path.parts[0] for path in selected if len(path.parts) > 1} == directories
    return selected


def _copy_inputs(
    staging: Path,
    paths: tuple[PurePosixPath, ...],
    epoch: int,
) -> None:
    for relative in paths:
        source = ROOT.joinpath(*relative.parts)
        assert source.is_file() and not source.is_symlink(), relative
        target = staging.joinpath(*relative.parts)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        os.utime(target, (epoch, epoch))


def _assert_pinned_builder(spec: dict[str, object]) -> None:
    build_system = spec["build_system"]
    assert build_system == {
        "build_backend": "setuptools.build_meta",
        "requires": ["setuptools==84.2.1", "wheel==0.46.2"],
    }
    observed = {name: importlib.metadata.version(name) for name in BUILD_VERSIONS}
    assert observed == BUILD_VERSIONS


def _build_distributions(
    root: Path,
    inputs: tuple[PurePosixPath, ...],
    epoch: int,
) -> tuple[Path, Path]:
    staging = root / "staging"
    output = root / "artifacts"
    root.mkdir()
    staging.mkdir()
    output.mkdir()
    _copy_inputs(staging, inputs, epoch)
    environment = os.environ.copy()
    environment.pop("PYTHONPATH", None)
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    environment["SOURCE_DATE_EPOCH"] = str(epoch)
    subprocess.run(
        (
            sys.executable,
            "-m",
            "build",
            "--sdist",
            "--wheel",
            "--no-isolation",
            "--outdir",
            str(output),
            str(staging),
        ),
        check=True,
        capture_output=True,
        text=True,
        env=environment,
    )
    wheels = tuple(output.glob("*.whl"))
    sdists = tuple(output.glob("*.tar.gz"))
    assert len(wheels) == len(sdists) == 1
    canonicalize_sdist(sdists[0], epoch)
    return wheels[0], sdists[0]


@pytest.fixture(scope="session")
def built_distributions(tmp_path_factory: pytest.TempPathFactory):
    spec = _release_spec()
    _assert_pinned_builder(spec)
    policy = spec["sdist_content_policy"]
    inputs = _repository_inputs(policy)
    epoch = int(
        subprocess.check_output(
            ("git", "show", "-s", "--format=%ct", "HEAD"),
            cwd=ROOT,
            text=True,
        ).strip()
    )
    root = tmp_path_factory.mktemp("distribution")
    first_wheel, first_sdist = _build_distributions(root / "first", inputs, epoch)
    time.sleep(1.1)
    second_wheel, second_sdist = _build_distributions(root / "second", inputs, epoch)
    return spec, inputs, first_wheel, first_sdist, second_wheel, second_sdist


def _project_identity() -> tuple[str, str]:
    payload = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    project = payload["project"]
    normalized = project["name"].replace("-", "_").replace(".", "_")
    from xrr_fitter.version import __version__

    return normalized, __version__


def test_project_version_is_sourced_from_package_metadata_attribute() -> None:
    payload = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    project = payload["project"]
    dynamic = project.get("dynamic")

    assert "version" not in project
    assert dynamic == ["version"]
    assert payload["tool"]["setuptools"]["dynamic"]["version"] == {
        "attr": "xrr_fitter.version.__version__",
    }


def _wheel_metadata() -> set[str]:
    name, version = _project_identity()
    root = f"{name}-{version}.dist-info"
    members = {f"{root}/{name}" for name in ("METADATA", "RECORD", "WHEEL", "top_level.txt", "licenses/LICENSE")}
    payload = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    if any(payload["project"].get(table) for table in build_release_spec.SCRIPT_TABLES):
        members.add(f"{root}/entry_points.txt")
    return members


def _wheel_files(archive: Path) -> set[str]:
    with zipfile.ZipFile(archive) as handle:
        members = tuple(handle.infolist())
    assert all(not member.is_dir() for member in members)
    assert all(stat.S_IFMT(member.external_attr >> 16) != stat.S_IFLNK for member in members)
    return {member.filename for member in members}


def _project_requirements(project: dict[str, object]) -> tuple[Requirement, ...]:
    expected = [Requirement(value) for value in project["dependencies"]]
    for extra, requirements in project["optional-dependencies"].items():
        for value in requirements:
            requirement = Requirement(value)
            extra_marker = Marker(f'extra == "{extra}"')
            requirement.marker = (
                extra_marker if requirement.marker is None else Marker(f"({requirement.marker}) and ({extra_marker})")
            )
            expected.append(requirement)
    return tuple(expected)


def _declared_extensions() -> set[str]:
    payload = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    ext_modules = payload.get("tool", {}).get("setuptools", {}).get("ext-modules", ())
    suffix = sysconfig.get_config_var("EXT_SUFFIX") or ".so"
    return {f"{item['name'].replace('.', '/')}{suffix}" for item in ext_modules}


def test_wheel_contains_only_package_and_exact_distribution_metadata(
    built_distributions,
) -> None:
    spec, inputs, wheel, _sdist, _second_wheel, _second_sdist = built_distributions
    expected_package = {
        path.as_posix().removeprefix("src/") for path in inputs if path.parts[:2] == ("src", "xrr_fitter")
    } | _declared_extensions()
    observed = _wheel_files(wheel)
    assert observed == expected_package | _wheel_metadata()
    policy = spec["wheel_content_policy"]
    assert policy["package_root"] == "xrr_fitter"
    assert policy["include_distribution_metadata"] is True
    assert {PurePosixPath(path).parts[0] for path in observed}.isdisjoint(policy["forbidden_roots"])


def test_wheel_license_matches_repository_bytes(built_distributions) -> None:
    _spec, _inputs, wheel, _sdist, _second_wheel, _second_sdist = built_distributions
    name, version = _project_identity()
    with zipfile.ZipFile(wheel) as archive:
        assert archive.read(f"{name}-{version}.dist-info/licenses/LICENSE") == (ROOT / "LICENSE").read_bytes()


def test_wheel_contains_the_package_version_source_module(built_distributions) -> None:
    _spec, _inputs, wheel, _sdist, _second_wheel, _second_sdist = built_distributions
    observed = _wheel_files(wheel)

    assert "xrr_fitter/version.py" in observed


def test_wheel_requires_dist_exactly_matches_pyproject(
    built_distributions,
) -> None:
    spec, _inputs, wheel, _sdist, _second_wheel, _second_sdist = built_distributions
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    with zipfile.ZipFile(wheel) as archive:
        metadata = tuple(name for name in archive.namelist() if name.endswith(".dist-info/METADATA"))
        assert len(metadata) == 1
        message = BytesParser(policy=policy.default).parsebytes(archive.read(metadata[0]))
    observed = tuple(Requirement(value) for value in message.get_all("Requires-Dist", ()))
    assert observed == _project_requirements(project)
    assert tuple(spec["runtime_dependencies"]) == tuple(project["dependencies"])


def _sdist_files(archive: Path) -> tuple[str, set[str]]:
    with tarfile.open(archive, "r:gz") as handle:
        members = tuple(handle.getmembers())
    assert all(member.isfile() or member.isdir() for member in members)
    files = tuple(PurePosixPath(member.name) for member in members if member.isfile())
    roots = {path.parts[0] for path in files}
    assert len(roots) == 1
    root = roots.pop()
    return root, {PurePosixPath(*path.parts[1:]).as_posix() for path in files}


def test_sdist_matches_release_spec_inputs_and_generated_metadata(
    built_distributions,
) -> None:
    spec, inputs, _wheel, sdist, _second_wheel, _second_sdist = built_distributions
    root, observed = _sdist_files(sdist)
    name, version = _project_identity()
    assert root == f"{name}-{version}"
    generated = set(spec["sdist_content_policy"]["generated_metadata"])
    assert observed == {path.as_posix() for path in inputs} | generated


def test_repeated_builds_are_byte_for_byte_reproducible(
    built_distributions,
) -> None:
    _spec, _inputs, wheel, sdist, second_wheel, second_sdist = built_distributions
    assert second_wheel.name == wheel.name
    assert second_sdist.name == sdist.name
    assert second_wheel.read_bytes() == wheel.read_bytes()
    assert second_sdist.read_bytes() == sdist.read_bytes()


def test_distribution_build_leaves_repository_without_build_outputs(
    built_distributions,
) -> None:
    assert built_distributions
    assert not (ROOT / "build").exists()
    assert not (ROOT / "dist").exists()
    assert not tuple((ROOT / "src").glob("*.egg-info"))
