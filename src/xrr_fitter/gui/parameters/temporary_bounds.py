"""Temporary parameter windows and their panel-lifetime restoration state."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, replace

from PySide6.QtWidgets import QDialog, QHBoxLayout, QPushButton, QWidget

import xrr_fitter.api as api
from xrr_fitter.gui.document import ProjectDocument
from xrr_fitter.gui.parameters.initials import current_setting

PreviewRow = tuple[str, str, float, float, float, bool]


@dataclass(frozen=True)
class _BoundsSnapshot:
    original: tuple[float, float]
    temporary: tuple[float, float]
    component: object


class TemporaryBoundsController:
    """Apply clipped search windows and restore their original bounds."""

    def __init__(
        self,
        document: ProjectDocument,
        definitions: Callable[[], tuple[api.ParameterDefinition, ...]],
        dataset: Callable[[str], api.DatasetProject],
        commit_settings: Callable[[str, tuple[api.ParameterSetting, ...]], bool],
        set_status: Callable[[str], None],
    ) -> None:
        self._document = document
        self._definitions = definitions
        self._dataset = dataset
        self._commit_settings = commit_settings
        self._set_status = set_status
        self._original: dict[str, dict[str, _BoundsSnapshot]] = {}
        self._restore_button: QPushButton | None = None
        document.project_changed.connect(self._sync_action)

    def create_actions(
        self, parent: QWidget, open_dialog: Callable[[], None], restore: Callable[[], bool]
    ) -> QHBoxLayout:
        actions = QHBoxLayout()
        narrow = QPushButton("临时窄窗…", parent)
        narrow.setObjectName("temporaryBoundsAction")
        narrow.clicked.connect(open_dialog)
        self._restore_button = QPushButton("还原原边界", parent)
        self._restore_button.setObjectName("restoreTemporaryBoundsAction")
        self._restore_button.clicked.connect(restore)
        actions.addWidget(narrow)
        actions.addWidget(self._restore_button)
        actions.addStretch(1)
        self._sync_action()
        return actions

    def open_dialog(self, parent: QWidget) -> None:
        from xrr_fitter.gui.parameters.dialogs import TemporaryBoundsDialog

        dialog = TemporaryBoundsDialog(self.preview, parent)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.apply(dialog.percent_spin.value())

    def preview(self, percent: float) -> tuple[PreviewRow, ...]:
        dataset_id = self._document.active_dataset_id
        if dataset_id is None or not 0 < percent <= 100:
            return ()
        dataset = self._dataset(dataset_id)
        rows = []
        for definition in self._definitions():
            setting = current_setting(dataset, definition)
            row = self._preview_row(definition, setting, percent)
            if row is not None:
                rows.append(row)
        return tuple(rows)

    @staticmethod
    def _preview_row(
        definition: api.ParameterDefinition,
        setting: api.ParameterSetting,
        percent: float,
    ) -> PreviewRow | None:
        if not definition.name.startswith("component.") or definition.locked or definition.constrained:
            return None
        if setting.freedom is not api.ParameterFreedom.FREE:
            return None
        lower = max(definition.lower, setting.lower)
        upper = min(definition.upper, setting.upper)
        half_width = max(abs(setting.initial), upper - lower) * percent / 100.0
        window = max(lower, setting.initial - half_width), min(upper, setting.initial + half_width)
        valid = lower < upper and window[0] < window[1] and window[0] <= setting.initial <= window[1]
        unit = f" ({definition.unit})" if definition.unit else ""
        return definition.name, f"{definition.display_name}{unit}", setting.initial, *window, valid

    def apply(self, percent: float, preview: Callable[[float], tuple[PreviewRow, ...]] | None = None) -> bool:
        dataset_id = self._document.active_dataset_id
        if dataset_id is None:
            return False
        rows = (preview or self.preview)(percent)
        if not rows or any(not row[5] for row in rows):
            self._set_status("没有可应用的有效窄窗交集")
            return False
        dataset = self._dataset(dataset_id)
        settings, original = self._narrowed_settings(dataset_id, dataset, rows)
        try:
            changed = self._commit_settings(dataset_id, settings)
        except (KeyError, ValueError) as error:
            self._set_status(str(error))
            return False
        if changed:
            self._original[dataset_id] = original
        self._sync_action()
        return changed

    def _narrowed_settings(
        self, dataset_id: str, dataset: api.DatasetProject, rows: tuple[PreviewRow, ...]
    ) -> tuple[tuple[api.ParameterSetting, ...], dict[str, _BoundsSnapshot]]:
        definitions = {item.name: item for item in self._definitions()}
        settings = {item.name: item for item in dataset.parameter_settings}
        original = dict(self._original.get(dataset_id, {}))
        for name, _label, _initial, lower, upper, _valid in rows:
            setting = current_setting(dataset, definitions[name])
            current = setting.lower, setting.upper
            previous = original.get(name)
            component = self._component_for(dataset, name)
            if previous is None or previous.component is not component or current != previous.temporary:
                previous = _BoundsSnapshot(current, (lower, upper), component)
            else:
                previous = replace(previous, temporary=(lower, upper))
            original[name] = previous
            settings[name] = replace(setting, lower=lower, upper=upper)
        return tuple(settings.values()), original

    def has_changes(self) -> bool:
        dataset_id = self._document.active_dataset_id
        if dataset_id is None:
            return False
        original = self._original.get(dataset_id)
        if not original:
            return False
        dataset = self._dataset(dataset_id)
        definitions = {item.name: item for item in self._definitions()}
        return any(
            name in definitions
            and self._component_for(dataset, name) is snapshot.component
            and self._bounds(current_setting(dataset, definitions[name])) == snapshot.temporary
            for name, snapshot in original.items()
        )

    def restore(self) -> bool:
        dataset_id = self._document.active_dataset_id
        if dataset_id is None:
            return False
        original = self._original.get(dataset_id)
        if not original or not self.has_changes():
            return False
        dataset = self._dataset(dataset_id)
        definitions = {item.name: item for item in self._definitions()}
        settings = self._restored_settings(dataset, definitions, original)
        try:
            changed = self._commit_settings(dataset_id, settings)
        except (KeyError, ValueError) as error:
            self._set_status(str(error))
            return False
        self._sync_action()
        if changed:
            self._set_status("临时窄窗已还原为原边界")
        return changed

    def _restored_settings(
        self,
        dataset: api.DatasetProject,
        definitions: dict[str, api.ParameterDefinition],
        snapshots: dict[str, _BoundsSnapshot],
    ) -> tuple[api.ParameterSetting, ...]:
        settings = {item.name: item for item in dataset.parameter_settings}
        for name, snapshot in snapshots.items():
            definition = definitions.get(name)
            if definition is None or not self._same_component(dataset, name, snapshot):
                continue
            setting = current_setting(dataset, definition)
            if self._bounds(setting) == snapshot.temporary:
                settings[name] = replace(setting, lower=snapshot.original[0], upper=snapshot.original[1])
        return tuple(settings.values())

    def _same_component(self, dataset: api.DatasetProject, name: str, snapshot: _BoundsSnapshot) -> bool:
        return self._component_for(dataset, name) is snapshot.component

    @staticmethod
    def _bounds(setting: api.ParameterSetting) -> tuple[float, float]:
        return setting.lower, setting.upper

    @staticmethod
    def _component_for(dataset: api.DatasetProject, name: str) -> object | None:
        parts = name.split(".", 2)
        if len(parts) != 3 or parts[0] != "component":
            return None
        try:
            return dataset.structure.components[int(parts[1])]
        except (AttributeError, IndexError, ValueError):
            return None

    def clear(self) -> None:
        self._original.clear()
        self._sync_action()

    def _sync_action(self) -> None:
        if self._restore_button is not None:
            self._restore_button.setEnabled(self.has_changes())
