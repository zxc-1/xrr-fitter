"""Resolve explicitly named source columns without guessing numeric meanings."""

from __future__ import annotations

import csv
import re

from xrr_fitter.model.data import AngleConvention, DataColumnMapping


def _unit_suffix(units: str) -> str:
    return rf"(?:{units}|/{units}|\({units}\)|\[{units}\])?"


ANGLE_UNIT = _unit_suffix(r"(?:deg|degrees?|°)")
INTENSITY_UNIT = _unit_suffix(r"(?:counts?|counts?/s|cps|s|a\.?u\.?)")
COLUMN_PATTERNS = (
    ("two_theta", re.compile(r"(?:2theta|2θ|twotheta|2th|tth)" + ANGLE_UNIT)),
    ("theta", re.compile(r"(?:theta|θ|omega|ω|incidentangle|grazingangle|alphai)" + ANGLE_UNIT)),
    ("intensity", re.compile(r"(?:intensity|counts?|cps|reflectivity|i|r)" + INTENSITY_UNIT)),
)


def _header_fields(row: str) -> tuple[str, ...]:
    text = row.lstrip().removeprefix("#").strip().split(";", 1)[0]
    if not text or text.startswith("*") or "=" in text or ":" in text:
        return ()
    for delimiter in (",", "\t"):
        if delimiter in text:
            return tuple(next(csv.reader((text,), delimiter=delimiter)))
    # A unit annotation belongs to its label even in whitespace-delimited exports.
    text = re.sub(r"\s*([\[(][^\])]+[\])])", lambda match: re.sub(r"\s+", "", match[1]), text)
    text = re.sub(r"\b(two|2)\s+theta\b", r"\1theta", text, flags=re.IGNORECASE)
    text = re.sub(r"\b(incident|grazing)\s+angle\b", r"\1angle", text, flags=re.IGNORECASE)
    return tuple(text.split())


def _column_role(field: str) -> str | None:
    normalized = re.sub(r"[\s_-]", "", field.casefold())
    return next((role for role, pattern in COLUMN_PATTERNS if pattern.fullmatch(normalized)), None)


def _unique_column(roles: tuple[str | None, ...], role: str, row: str) -> int:
    indices = tuple(index for index, value in enumerate(roles) if value == role)
    if len(indices) != 1:
        label = "强度列" if role == "intensity" else f"angle_convention={role}"
        raise ValueError(f"column header 不能唯一选择 {label}；请核对角度约定或显式 column mapping：{row}")
    return indices[0]


def _declared_mapping(row: str, convention: AngleConvention, width: int | None) -> DataColumnMapping | None:
    fields = _header_fields(row)
    roles = tuple(_column_role(field) for field in fields)
    if not any(roles):
        return None
    if width is not None and len(fields) != width:
        raise ValueError(f"column header 与数据列数不一致，请显式设置 column mapping：{row}")
    return DataColumnMapping(
        two_theta=_unique_column(roles, convention, row),
        intensity=_unique_column(roles, "intensity", row),
    )


def infer_column_mapping(rows: tuple[str, ...], convention: AngleConvention, width: int | None) -> DataColumnMapping:
    """Honor unique column declarations; unnamed files retain positional parsing."""
    mappings = tuple(mapping for row in rows if (mapping := _declared_mapping(row, convention, width)) is not None)
    if not mappings:
        return DataColumnMapping()
    if any(mapping != mappings[0] for mapping in mappings):
        raise ValueError("column header 声明相互冲突，请显式设置 column mapping")
    return mappings[0]
