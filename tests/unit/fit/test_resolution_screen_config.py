"""The experimental screen is a versioned, optional fit declaration."""

from dataclasses import replace

import pytest
from tests.support.model_cases import project
from tests.unit.fit.test_local_solver import _problem

from xrr_fitter.fit.checkpoint import checkpoint_identity
from xrr_fitter.io.project_codec import ProjectSchemaError, project_from_dict, project_to_dict
from xrr_fitter.model.fitting import FitConfig
from xrr_fitter.model.provenance import _identity_sha256


def test_resolution_screen_is_absent_from_legacy_projects_and_new_defaults():
    assert FitConfig.standard(136).resolution_screen is None
    assert FitConfig.fast(136).resolution_screen is None
    payload = project_to_dict(project())
    assert "resolution_screen" not in payload["fit_config"]
    restored = project_from_dict(payload)
    assert restored.fit_config.resolution_screen is None
    assert project_to_dict(restored) == payload


@pytest.mark.parametrize("invalid", [True, "grid-gh-v2", ""])
def test_resolution_screen_rejects_unversioned_or_unknown_choices(invalid):
    with pytest.raises(ValueError, match="resolution_screen"):
        replace(FitConfig.fast(136), resolution_screen=invalid)


@pytest.mark.parametrize("invalid", [None, False, "grid-gh-v2"])
def test_saved_resolution_screen_rejects_null_or_invalid_choices(invalid):
    payload = project_to_dict(project())
    payload["fit_config"]["resolution_screen"] = invalid
    with pytest.raises(ProjectSchemaError, match="resolution_screen"):
        project_from_dict(payload)


def test_explicit_resolution_screen_changes_checkpoint_and_provenance():
    original = _problem()
    enabled = replace(original, config=replace(original.config, resolution_screen="grid-gh-v1"))
    assert checkpoint_identity(enabled).config_fingerprint != checkpoint_identity(original).config_fingerprint
    assert _identity_sha256(enabled.config) != _identity_sha256(original.config)
