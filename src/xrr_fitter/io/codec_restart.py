"""Strict, optional restart record for interrupted local refinement."""

from xrr_fitter.io.codec_common import ProjectSchemaError, _mapping, _sequence
from xrr_fitter.model.refinement_restart import FrozenJointStart, FrozenStart, RefinementBoundary, RefinementRestart


def _starts(rows):
    return [
        {
            "dataset_id": row.dataset_id,
            "seed": row.seed,
            "recipes": [{"id": key, "initials": dict(values)} for key, values in row.recipes],
        }
        for row in rows
    ]


def restart_to_dict(value):
    return {
        "version": 1,
        "automatic": value.automatic,
        "import_batch_id": value.import_batch_id,
        "multistart_once": value.multistart_once,
        "starts": _starts(value.starts),
        "joint_starts": [
            {"layout": s.layout, "starts": _starts(s.starts), "vector": list(s.vector)} for s in value.joint_starts
        ],
        "completed": [
            {"members": list(b.members), "stage": b.stage, "nfev": b.nfev, "best_objective": b.best_objective}
            for b in value.completed
        ],
        "owner_sha256": value.owner_sha256,
    }


def _recipes(values):
    for raw in _sequence(values, "restart recipes"):
        item = _mapping(raw, {"id", "initials"}, "restart recipe")
        if not isinstance(item["initials"], dict):
            raise ProjectSchemaError("invalid restart initials")
        yield item["id"], tuple(item["initials"].items())


def _read_starts(values):
    for raw in _sequence(values, "restart starts"):
        item = _mapping(raw, {"dataset_id", "seed", "recipes"}, "restart start")
        yield FrozenStart(item["dataset_id"], item["seed"], tuple(_recipes(item["recipes"])))


def _joint(raw):
    item = _mapping(raw, {"layout", "starts", "vector"}, "restart group")
    return FrozenJointStart(
        item["layout"], tuple(_read_starts(item["starts"])), tuple(_sequence(item["vector"], "vector"))
    )


def _boundary(raw):
    item = _mapping(raw, {"members", "stage", "nfev", "best_objective"}, "restart boundary")
    members = tuple(_sequence(item["members"], "restart members"))
    return RefinementBoundary(members, item["stage"], item["nfev"], item["best_objective"])


def restart_from_dict(raw):
    if raw is None:
        return None
    fields = {
        "version",
        "automatic",
        "import_batch_id",
        "multistart_once",
        "starts",
        "joint_starts",
        "completed",
        "owner_sha256",
    }
    item = _mapping(raw, fields, "refinement restart")
    if type(item["version"]) is not int or item["version"] != 1:
        raise ProjectSchemaError("unsupported refinement restart version")
    return RefinementRestart(
        item["automatic"],
        item["import_batch_id"],
        item["multistart_once"],
        tuple(_read_starts(item["starts"])),
        tuple(_joint(v) for v in _sequence(item["joint_starts"], "restart groups")),
        tuple(_boundary(v) for v in _sequence(item["completed"], "restart boundaries")),
        item["owner_sha256"],
    )
