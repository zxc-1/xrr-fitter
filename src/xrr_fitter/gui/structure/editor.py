"""Concrete structure value editor and deterministic tree renderer."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace

from PySide6.QtCore import QPoint, QSize, Qt, Signal
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import (
    QHeaderView,
    QLabel,
    QMenu,
    QPushButton,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

import xrr_fitter.api as api
from xrr_fitter.gui import theme
from xrr_fitter.gui.canvas_top import canvas_top
from xrr_fitter.gui.structure import naming, rows
from xrr_fitter.gui.structure.dialogs import BackingDialog, GradientDialog, LayerDialog
from xrr_fitter.gui.structure.errors import structure_error_text
from xrr_fitter.gui.structure.periodic_dialog import PeriodicDialog
from xrr_fitter.gui.structure.reorder import ReorderableTree
from xrr_fitter.gui.structure.stack import StackView
from xrr_fitter.gui.structure.tree_formatting import (
    build_component_tree_item,
    build_medium_tree_item,
    dress_tree_items,
    install_studio_structure_card,
    structure_diagram_caption,
)
from xrr_fitter.gui.studio_icons import studio_icon

# 一行画成什么样，在建项时就随项存下来（颜色 / 名字 / 副行 / 读数）。项建完整棵树才挂
# 得上行控件——``setItemWidget`` 要求项已经在树里——所以两步之间得有个地方放这份配方。
ROW_SPEC = Qt.ItemDataRole.UserRole + 1
ROW_EXTRA_ROLE = Qt.ItemDataRole.UserRole + 2
SUBLAYER_ROLE = Qt.ItemDataRole.UserRole + 3

CommitStructure = Callable[[api.StructureSpec], object]
OxideAction = Callable[[], object]

# 设计稿这张卡是一列 ``.lyr``，不是表格：厚度、粗糙度、密度收进每行的副行，周期数收进
# 周期块自己那一行。六列摊在 264px 的画布列里每列只剩四十来像素，数字全被截断，而列头
# 还要先吃掉一整行高度。
STRUCTURE_TREE_COLUMNS = 1

# 设计稿 ``.lyr .nm small`` 的数字都是两位小数（``48.70``、``0.51``、``2.19``）。定点比
# ``:g`` 更适合一列上下相邻的读数：小数点对得齐，长短不一的有效数字不会让一列看起来像
# 在跳。
NM_DECIMALS = 2

# 一层喂给拟合的三个量：厚度、粗糙度、密度。周期块按它的子层数乘。
PARAMETERS_PER_LAYER = 3

# The tree annotates a drifting block in its tooltip rather than adding a
# column, so these mirror the dialog's Chinese labels for kind and target.
DRIFT_KIND_LABELS = {"linear": "线性", "sine": "正弦", "random": "随机"}
DRIFT_TARGET_LABELS = {"thickness": "厚度", "roughness": "粗糙度"}

# The diagram and the tree state the same structure in two registers, so the
# diagram needs a title to say which one it is and a subtitle to say that it is
# interactive; unlabelled, a proportional section reads as an ornament.
# 列表按行数要高度，到这个行数为止；再深的堆叠由列表自己滚，因为到那时面板已经是列表
# 的天下，让整块面板跟着长高只会把下面的绘图区挤没。
TREE_ROWS_BEFORE_SCROLL = 8

# 设计稿帧③ 的样品结构卡片抬头、副标题及操作按钮文案。
# 右侧两枚操作按钮分别对应「添加周期块」（线框）与「添加膜层」（强调色浅底）；
# 「建议氧化层」仅在存在尚未决定的氧化层建议时显式露面。
STACK_CARD_TITLE = "样品结构"
STACK_CARD_SUBTITLE = "从入射介质到基底"

CANVAS_VIEWS = (
    ("structure", "样品结构"),
    ("sld", "SLD 深度剖面"),
    ("parameters", "参数总览"),
)

ADD_LAYER_TEXT = "添加膜层"
OXIDE_TEXT = "建议氧化层"
PERIODIC_TEXT = "添加周期块"

# 右栏那张卡只改普通层；这两类要整块改，入口在行的右键菜单与双击上。
EDITABLE_COMPONENTS = (api.PeriodicBlock, api.GradientLayerSpec)
EDIT_COMPONENT_TEXT = "编辑周期块 / 梯度层…"
COPY_SUFFIX = " 副本"
DELETED_TEMPLATE = "已删除「{name}」。可在「编辑 ▸ 撤销」恢复。"


def _first_plain_layer(structure: api.StructureSpec) -> int | None:
    """载入后默认选中的那一层：第一层普通膜，没有就是第一个组件。"""
    for index, component in enumerate(structure.components):
        if isinstance(component, api.LayerSpec):
            return index
    return 0 if structure.components else None


def _oxide_identity(value: object) -> tuple[object, ...]:
    material = value.oxide_material
    formula = material.formula if isinstance(material, api.MaterialSpec) else material
    return (
        value.base_material,
        formula,
        value.location,
        value.oxide_table_version,
    )


class StructureEditor(QWidget):
    """Edit a detached structure while a panel owns API publication."""

    # 帧③ 把「选哪一层」和「这一层是什么」分给画布和右栏两处，这个信号是它们之间
    # 唯一的接线：载荷是 ``(index, component)``，没有选中普通层时是 ``(None, None)``。
    component_selected = Signal(object, object)
    studio_item_selected = Signal(object, object, object)

    # 层数变了，卡片要的高度也就变了。摆在画布里的容器只在建栈时问过一次高度，靠这个
    # 信号才知道该重新问；与 ``StructurePanel.structure_changed`` 不同，它不管有没有提
    # 交到 API，``load`` 也算——重绘过就发。
    contents_resized = Signal()

    # 画布列的目录换了一页。载荷是 ``CANVAS_VIEWS`` 的键；哪一页对应挪动哪块面板由窗口
    # 决定，编辑器只报「读者点到了哪一页」。
    canvas_view_changed = Signal(str)

    def __init__(
        self,
        commit_structure: CommitStructure,
        accept_oxide: OxideAction,
        refuse_oxide: OxideAction,
        parent: QWidget | None = None,
        *,
        master_seed_source: Callable[[], int] | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("structureEditor")
        self.setAccessibleName("结构编辑")
        self._commit_structure = commit_structure
        self._accept_oxide = accept_oxide
        self._refuse_oxide = refuse_oxide
        self._master_seed_source = master_seed_source
        self._structure: api.StructureSpec | None = None
        self._decisions: tuple[api.OxideDecision, ...] = ()
        self._suggestion: api.OxideSuggestion | None = None
        self._build_widgets()
        self.clear()

    def _build_widgets(self) -> None:
        self.tree = ReorderableTree()
        self.tree.setObjectName("structureTree")
        self.tree.setItemDelegate(rows.LayerRowDelegate(self.tree))
        # 设计稿 ``.stack`` 是一列 ``.lyr``：一行一层，没有列头。每行的内容由
        # ``LayerRow`` 画，树只剩「按顺序排、点一行选中、拖一行换位」这三件事。
        self.tree.setColumnCount(STRUCTURE_TREE_COLUMNS)
        self.tree.setHeaderHidden(True)
        header = self.tree.header()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        # 隔行底色是给多列表格分行用的；这里分行靠 ``.lyr`` 自己的下边框，隔行色反而会
        # 和半无限那两行的 ``.semi`` 底色打架，读成四档深浅。
        self.tree.setAlternatingRowColors(False)
        # 行高不再一致：带副行的层比只有一行字的介质行高一截，统一行高会按最矮的那行裁。
        self.tree.setUniformRowHeights(False)
        self.tree.setRootIsDecorated(False)
        self.tree.setIndentation(0)
        self.stack = StackView()
        self.tree.currentItemChanged.connect(self._refresh_action_state)
        self.tree.currentItemChanged.connect(self._sync_stack_selection)
        self.tree.currentItemChanged.connect(self._sync_row_selection)
        # 拖放和上移/下移走同一条提交路径，所以拖出来的层序受同一套校验，被拒时也说同一句话。
        self.tree.component_moved.connect(self._drop_component)
        self.stack.component_selected.connect(self._select_component)
        self.add_layer_button = self._button(ADD_LAYER_TEXT, "addLayerButton")
        self.oxide_button = self._button(OXIDE_TEXT, "oxideSuggestionButton")
        self.oxide_button.setProperty("silentToolbarAlias", True)
        self.oxide_button.setFixedSize(2, 2)
        self.add_periodic_button = self._button(PERIODIC_TEXT, "addPeriodicBlockButton")
        self._build_row_menu()
        self.error_label = QLabel()
        self.error_label.setObjectName("structureValidationError")
        self.error_label.setProperty("statusKind", "error")
        self.error_label.setWordWrap(True)
        self.error_label.hide()
        # 删除不弹确认框（Delete 本来就该快），但要说一声删了什么、去哪儿撤销。
        self.status_label = QLabel()
        self.status_label.setObjectName("structureEditStatus")
        self.status_label.setProperty("mutedText", True)
        self.status_label.setWordWrap(True)
        self.status_label.hide()
        self._connect_actions()
        # 设计稿 ``.canvas-top``：三个 tab，紧跟着这一页的三个动作，留白落在行尾。此前是
        # 六个按钮排成两行、外加一条随建议进出的氧化层条——三行行头压在层列表上面，而画布
        # 列一共只有三段高度。氧化层建议改成常驻但按有无建议启用：一个按钮时隐时现，会让
        # 它旁边那两个每次都换位置。
        self.canvas_row, self.canvas_tabs, _actions = canvas_top(
            self,
            name="structureCanvasTop",
            tabs_name="structureCanvasTabs",
            titles=[title for _key, title in CANVAS_VIEWS],
        )
        self.canvas_tabs.currentChanged.connect(self._announce_view)
        self.canvas_tabs.setProperty("silentCanvasTab", True)
        self.canvas_tabs.setFixedHeight(2)
        self.canvas_row.layout().setContentsMargins(0, 0, 0, 0)
        self.canvas_row.setFixedHeight(2)

        self.add_periodic_button.setIcon(studio_icon("stack", role="body", size=16))
        self.add_periodic_button.setIconSize(QSize(16, 16))
        self.add_periodic_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.add_layer_button.setIcon(studio_icon("plus", role="accent", size=16))
        self.add_layer_button.setIconSize(QSize(16, 16))
        self.add_layer_button.setCursor(Qt.CursorShape.PointingHandCursor)

        self.stack_card, stack_body = theme.titled_card(
            self,
            "structureStackCard",
            STACK_CARD_TITLE,
            STACK_CARD_SUBTITLE,
        )
        self.film = install_studio_structure_card(self, stack_body)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(theme.SPACE_SM)
        layout.addWidget(self.canvas_row)
        layout.addWidget(self.stack_card, 1)
        layout.addWidget(self.error_label)
        layout.addWidget(self.status_label)

    def _build_row_menu(self) -> None:
        """设计稿行头只画三个按钮，其余命令回到它们作用的那一行上。

        编辑基底 / 删除 / 上移 / 下移 / 忽略氧化层建议此前都是行头的按钮，而它们全都是
        「对着某一行做」——按钮在行头，作用点在列表里，读者得自己把两处对齐。挂到行的右键
        菜单上之后，点哪一行、命令作用在哪一行是同一个动作；快捷键让它们不必先找到菜单。
        上移 / 下移在设计稿里另有一条路：行首的 ⋮⋮ 拖拽柄。
        """
        self.row_menu = QMenu(self)
        self.row_menu.setObjectName("structureRowMenu")
        self.edit_backing_action = self._action(
            "编辑基底",
            "editBackingAction",
            "编辑半无限基底的材料与粗糙度",
            self._choose_backing,
        )
        self.remove_action = self._action(
            "删除",
            "removeComponentAction",
            "删除当前选中的结构组件",
            self._remove_selected,
            QKeySequence.StandardKey.Delete,
        )
        self.up_action = self._action(
            "上移",
            "moveComponentUpAction",
            "将当前结构组件上移（也可拖动行首的 ⋮⋮）",
            lambda: self._move_selected(-1),
            QKeySequence("Ctrl+Up"),
        )
        self.down_action = self._action(
            "下移",
            "moveComponentDownAction",
            "将当前结构组件下移（也可拖动行首的 ⋮⋮）",
            lambda: self._move_selected(1),
            QKeySequence("Ctrl+Down"),
        )
        self.accept_oxide_action = self._action(
            "添加建议氧化层",
            "oxideSuggestionAcceptAction",
            "采纳当前表面或基底自动氧化层建议",
            self._accept_oxide,
        )
        self.refuse_action = self._action(
            "忽略氧化层建议",
            "oxideSuggestionRefuseAction",
            "记录并隐藏当前氧化层建议",
            self._refuse_oxide,
        )
        # 周期块与梯度层没有右栏那张卡可改，以前加进去之后只能删了重加——层序和设定一起丢。
        self.edit_component_action = self._action(
            EDIT_COMPONENT_TEXT,
            "editComponentAction",
            "打开预填的对话框编辑当前周期块或梯度层（也可双击该行）",
            self._edit_selected,
        )
        self.duplicate_action = self._action(
            "复制",
            "duplicateComponentAction",
            "在当前组件下方插入一份副本",
            self._duplicate_selected,
            QKeySequence("Ctrl+D"),
        )
        self.add_gradient_action = self._action(
            "添加梯度层…",
            "addGradientLayerAction",
            "在选中行下方插入一层 SLD 线性渐变的梯度层",
            self._choose_gradient,
        )
        for action in (
            self.edit_backing_action,
            self.remove_action,
            self.up_action,
            self.down_action,
            self.refuse_action,
            self.edit_component_action,
            self.duplicate_action,
            self.add_gradient_action,
        ):
            self.row_menu.addAction(action)
        self.tree.itemDoubleClicked.connect(self._edit_double_clicked)
        self.tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.tree.customContextMenuRequested.connect(self._show_row_menu)

    def _action(
        self,
        text: str,
        name: str,
        hint: str,
        slot: Callable[[], object],
        shortcut: QKeySequence | QKeySequence.StandardKey | None = None,
    ) -> QAction:
        action = QAction(text, self)
        action.setObjectName(name)
        action.setToolTip(hint)
        action.triggered.connect(slot)
        if shortcut is not None:
            action.setShortcut(shortcut)
            # 快捷键的作用域是列表本身：这些命令都吃「当前行」，焦点不在列表上时按下
            # Delete，读者心里的目标行未必还是列表里高亮的那一行。
            action.setShortcutContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
        # 加到树上不是为了它自带的菜单（策略是 CustomContextMenu），而是为了让快捷键有
        # 一个宿主控件——没有宿主的 QAction 的 shortcut 永远不会触发。
        self.tree.addAction(action)
        return action

    def _show_row_menu(self, position: QPoint) -> None:
        item = self.tree.itemAt(position)
        if item is not None:
            self.tree.setCurrentItem(item)
        self.row_menu.exec(self.tree.viewport().mapToGlobal(position))

    def _announce_view(self, index: int) -> None:
        if 0 <= index < len(CANVAS_VIEWS):
            self.canvas_view_changed.emit(CANVAS_VIEWS[index][0])

    def _button(self, text: str, name: str) -> QPushButton:
        button = QPushButton(text)
        button.setObjectName(name)
        button.setAccessibleName(text)
        button.setProperty("commandBar", True)
        return button

    def _connect_actions(self) -> None:
        self.add_layer_button.clicked.connect(self._choose_layer)
        self.add_periodic_button.clicked.connect(self._choose_periodic)
        self.oxide_button.clicked.connect(self._accept_oxide)

    @property
    def structure(self) -> api.StructureSpec | None:
        return self._structure

    def load(
        self,
        structure: api.StructureSpec,
        decisions: tuple[api.OxideDecision, ...] = (),
        *,
        keep_selection: bool = False,
    ) -> None:
        """Show ``structure``, optionally landing back on the row that was selected.

        重建整棵树会把选中一起清掉。改一层的厚度走的正是这条路——``replace_component``
        保住了那一层在堆叠里的位置，选中却没保住，右栏那张卡因为自己那次编辑而变成
        「未选择」，接着改第二个数还得回堆叠里再点一次。

        只有调用方确认这是「同一份结构被自己的编辑刷新了」时才恢复：换数据集时第 1 行是
        另一层，落回去等于选错了层还不作声。
        """
        previous = self._selection_after_reload(structure) if keep_selection else None
        prev_sub = self._selected_sublayer_index() if keep_selection else None
        self._structure = structure
        self._decisions = tuple(decisions)
        self.error_label.hide()
        self.status_label.hide()
        self._render()
        self.stack.load(structure)
        if previous is not None:
            self._select_component(previous, sub_index=prev_sub)
        elif self.isVisible():
            self._select_default()
        self._refresh_oxide()
        # 树和示意图都摆好了才报高度：在 ``_render`` 里发会赶在示意图长高之前，报的是
        # 上一版的数。
        self.contents_resized.emit()

    def showEvent(self, event) -> None:  # noqa: N802 - Qt override
        super().showEvent(event)
        self._select_default()

    def _select_default(self) -> None:
        """没有选中时停在第一层普通膜上：右栏那张卡空着，读者得先猜到要回堆叠里点一层。

        只在层堆叠上屏时做（``showEvent``，或上屏期间的重载）。构造期间右栏的卡片还没接上线，
        那时选中没人听得见；而读者再点那一行也不会重发选中——高亮着、卡片却空着。
        """
        if self._structure is None or self.tree.currentItem() is not None:
            return
        target = _first_plain_layer(self._structure)
        if target is not None:
            sub = 0 if isinstance(self._structure.components[target], api.PeriodicBlock) else None
            self._select_component(target, sub_index=sub)

    def _selection_after_reload(self, structure: api.StructureSpec) -> int | None:
        index = self._owning_index()
        if index is None or self._structure is None or not structure.components:
            return None
        selected = self._structure.components[index]
        # 移动和插入保留组件对象，索引却会变；重名或值相等的层也不能当成同一层。
        # 编辑替换或删除了旧对象时，留在该位置；删掉末层则回到前一层。
        return next(
            (position for position, component in enumerate(structure.components) if component is selected),
            min(index, len(structure.components) - 1),
        )

    def clear(self) -> None:
        self.film.hide()
        self._structure = None
        self._decisions = ()
        self._suggestion = None
        self.tree.clear()
        self.stack.clear()
        for button in (
            self.add_layer_button,
            self.add_periodic_button,
        ):
            button.setEnabled(False)
        self.edit_backing_action.setEnabled(False)
        self.add_gradient_action.setEnabled(False)
        self.oxide_button.setEnabled(False)
        self.accept_oxide_action.setEnabled(False)
        self.refuse_action.setEnabled(False)
        self._refresh_action_state()
        self.error_label.hide()
        self.status_label.hide()
        self.contents_resized.emit()

    def current_oxide_suggestion(self) -> api.OxideSuggestion | None:
        return self._suggestion

    def add_layer(self, layer: api.LayerSpec) -> None:
        self._insert(layer)

    def add_periodic_block(self, block: api.PeriodicBlock) -> None:
        self._insert(block)

    def add_gradient_layer(self, gradient: api.GradientLayerSpec) -> None:
        self._insert(gradient)

    def _insert(self, component: object) -> None:
        """Insert below the selected row and select the new component.

        以前新组件只能追加到基底上面，五层的结构里在第二层下面加一层，得先加到底再拖四次。
        选中空气行插到最上面，选中基底或没有选中时追加到底。
        """
        structure = self._require_structure()
        position = self._insertion_index()
        components = (*structure.components[:position], component, *structure.components[position:])
        self._commit_structure(replace(structure, components=components))
        self._select_component(position)

    def _insertion_index(self) -> int:
        count = 0 if self._structure is None else len(self._structure.components)
        if self.tree.currentItem() is self.tree.topLevelItem(0):
            return 0
        index = self._owning_index()
        return count if index is None else index + 1

    def set_backing(self, backing: api.MaterialSpec, roughness_a: float) -> None:
        structure = self._require_structure()
        self._commit_structure(
            replace(
                structure,
                backing=backing,
                backing_roughness_a=roughness_a,
            )
        )

    def replace_sublayer(self, block_index: int, sub_index: int, edited: api.LayerSpec) -> None:
        """Replace one sublayer inside a `PeriodicBlock` without losing sublayer selection."""
        structure = self._require_structure()
        self._require_index(block_index, len(structure.components))
        block = structure.components[block_index]
        if not isinstance(block, api.PeriodicBlock):
            raise TypeError("target component is not a PeriodicBlock")
        self._require_index(sub_index, len(block.layers))
        layers = list(block.layers)
        layers[sub_index] = edited
        self.replace_component(block_index, replace(block, layers=tuple(layers)))

    def replace_component(self, index: int, component: object) -> None:
        """Swap one component for an edited copy, leaving the stack's order alone.

        Editing an existing layer used to mean removing it and adding a new one,
        which appended it to the bottom of the stack and lost the selection with
        it.  A replacement keeps the position, so a typed thickness change reads
        as the same layer with a different number.
        """
        structure = self._require_structure()
        self._require_index(index, len(structure.components))
        components = list(structure.components)
        components[index] = component
        self._commit_structure(replace(structure, components=tuple(components)))

    def remove_component(self, index: int) -> None:
        self._commit_structure(self._without(index))

    def move_component(self, source: int, destination: int) -> bool:
        candidate = self._moved(source, destination)
        if candidate is None:
            return False
        self._commit_structure(candidate)
        return True

    def _without(self, index: int) -> api.StructureSpec:
        structure = self._require_structure()
        self._require_index(index, len(structure.components))
        components = (*structure.components[:index], *structure.components[index + 1 :])
        return replace(structure, components=components)

    def _moved(self, source: int, destination: int) -> api.StructureSpec | None:
        structure = self._require_structure()
        count = len(structure.components)
        self._require_index(source, count)
        self._require_index(destination, count)
        if source == destination:
            return None
        components = list(structure.components)
        components.insert(destination, components.pop(source))
        return replace(structure, components=tuple(components))

    def _attempt(self, action: str, candidate: api.StructureSpec | None) -> bool:
        """Commit a row command, or say on screen why the stack did not change.

        删除、移动、拖放都可能让某一层的粗糙度超出相邻层厚度给的上限；被拒时层堆叠一动
        不动，不写一句话的话读者只会以为点击没生效。提交成功会重载结构，``load`` 自己收起
        这句话。
        """
        if candidate is None:
            return False
        try:
            self._commit_structure(candidate)
        except (TypeError, ValueError) as error:
            self.error_label.setText(f"{action}失败：{structure_error_text(error, candidate)}项目未改动。")
            self.error_label.show()
            return False
        return True

    def _require_structure(self) -> api.StructureSpec:
        if self._structure is None:
            raise ValueError("active dataset has no structure")
        return self._structure

    def _require_index(self, index: int, count: int) -> None:
        if not isinstance(index, int) or isinstance(index, bool) or not 0 <= index < count:
            raise IndexError("component index out of range")

    def _render(self) -> None:
        structure = self._require_structure()
        self.tree.clear()
        front_name = structure.fronting.name.strip() or "Air"
        self.tree.addTopLevelItem(self._medium_item(front_name, structure.fronting, None))
        for index, component in enumerate(structure.components):
            comp_item = self._component_item(component, index)
            self.tree.addTopLevelItem(comp_item)
            if comp_item.childCount() > 0:
                comp_item.setExpanded(True)
        backing_name = structure.backing.name.strip() or "基底"
        self.tree.addTopLevelItem(self._medium_item(backing_name, structure.backing, structure.backing_roughness_a))
        self.film.count = sum(
            len(c.layers) * c.repeats if isinstance(c, api.PeriodicBlock) else 1 for c in structure.components
        )
        self.film.set_summary(structure_diagram_caption(structure))
        self.film.setVisible(True)
        self.film.update()
        self._dress_rows()
        self._fit_tree_to_rows()
        self.add_layer_button.setEnabled(True)
        self.add_periodic_button.setEnabled(True)
        self.edit_backing_action.setEnabled(True)
        self.add_gradient_action.setEnabled(True)
        self._refresh_action_state()

    def _dress_rows(self) -> None:
        """Hang a `LayerRow` on every item, then let the tree size to them.

        行控件要先挂上去才量得出高度，而 ``setItemWidget`` 又要项已经在树里；所以整棵树
        先建完，这里再统一装配顶层行与周期块子层行。
        """
        dress_tree_items(self.tree, ROW_SPEC, ROW_EXTRA_ROLE)

    def _sync_row_selection(self) -> None:
        """设计稿 ``.lyr.sel`` 的左缘强调条：树的高亮被行底色盖住，行得自己再戴一次。"""
        current = self.tree.currentItem()
        for item in self._all_items():
            widget = self.tree.itemWidget(item, 0)
            if widget is not None:
                widget.set_selected(item is current)

    def _all_items(self) -> list[QTreeWidgetItem]:
        found: list[QTreeWidgetItem] = []
        for index in range(self.tree.topLevelItemCount()):
            item = self.tree.topLevelItem(index)
            found.append(item)
            found.extend(item.child(child) for child in range(item.childCount()))
        return found

    def _fit_tree_to_rows(self) -> None:
        """Ask for the height this many rows need, up to `TREE_ROWS_BEFORE_SCROLL`.

        Left at the default the list reports a minimum of about three rows however
        many it holds, so a four-row stack scrolls inside a list that is itself
        inside a scrolling panel -- two bars for one overflow, and the row the
        second bar hides is the one the first bar suggested was all there was.
        """
        visible_rows = sum(1 for item in self._all_items() if item.parent() is None or item.parent().isExpanded())
        rows_shown = min(visible_rows, TREE_ROWS_BEFORE_SCROLL)
        row_height = max(self.tree.sizeHintForRow(0), 50)
        chrome = 2 * self.tree.frameWidth()
        self.tree.setMinimumHeight(rows_shown * row_height + chrome)

    def _medium_item(
        self,
        name: str,
        material: api.MaterialSpec,
        roughness_a: float | None,
    ) -> QTreeWidgetItem:
        """构建半无限入射介质或半无限基底的顶层树节点。"""
        return build_medium_tree_item(
            name,
            material,
            roughness_a,
            spec_role=ROW_SPEC,
            extra_role=ROW_EXTRA_ROLE,
        )

    def _component_item(self, component: object, index: int) -> QTreeWidgetItem:
        """构建普通膜层、梯度层或周期多层块的顶层树节点（含展开子层）。"""
        return build_component_tree_item(
            component,
            index,
            spec_role=ROW_SPEC,
            extra_role=ROW_EXTRA_ROLE,
            sublayer_role=SUBLAYER_ROLE,
        )

    def _refresh_oxide(self) -> None:
        structure = self._require_structure()
        decided = {_oxide_identity(value) for value in self._decisions}
        self._suggestion = next(
            (value for value in api.suggest_oxide_layers(structure) if _oxide_identity(value) not in decided),
            None,
        )
        visible = self._suggestion is not None
        self.oxide_button.setEnabled(visible)
        self.oxide_button.setVisible(visible)
        self.accept_oxide_action.setEnabled(visible)
        self.refuse_action.setEnabled(visible)

    def _selected_index(self) -> int | None:
        item = self.tree.currentItem()
        if item is None or item.parent() is not None:
            return None
        value = item.data(0, Qt.ItemDataRole.UserRole)
        return value if isinstance(value, int) else None

    def _owning_index(self) -> int | None:
        """当前行所属的那个顶层组件；周期块的子层报它所在的块。"""
        item = self.tree.currentItem()
        if item is not None and item.parent() is not None:
            item = item.parent()
        value = None if item is None else item.data(0, Qt.ItemDataRole.UserRole)
        return value if isinstance(value, int) else None

    def _editable_component(self) -> tuple[int, object] | None:
        index = self._owning_index()
        if index is None or self._structure is None:
            return None
        component = self._structure.components[index]
        return (index, component) if isinstance(component, EDITABLE_COMPONENTS) else None

    def _selected_sublayer_index(self) -> int | None:
        """返回当前选中的周期块子层在块内的下标；若选中的是顶层项则返回 ``None``。"""
        item = self.tree.currentItem()
        if item is None or item.parent() is None:
            return None
        val = item.data(0, SUBLAYER_ROLE)
        return val if isinstance(val, int) else None

    def _sync_stack_selection(self, *_args) -> None:
        """同步树当前行到结构示意图与右侧膜层检视器。

        顶层信号 ``component_selected`` 保持原有契约（周期块子层仍归属其父周期块），
        同时 ``studio_item_selected`` 额外携带子层下标，供右侧『膜层属性』直接绑定并编辑
        周期块内的具体子层。
        """
        index = self._owning_index()
        sub_index = self._selected_sublayer_index()
        self.stack.set_selected_index(index)
        component = None
        if index is not None and self._structure is not None:
            components = self._structure.components
            component = components[index] if index < len(components) else None
        resolved_idx = index if component is not None else None
        self.component_selected.emit(resolved_idx, component)
        self.studio_item_selected.emit(resolved_idx, component, sub_index)

    def _select_component(self, index: int, *, sub_index: int | None = None) -> None:
        """将第 ``index`` 个组件（或其下第 ``sub_index`` 个子层）设为树的当前选中行。"""
        for position in range(self.tree.topLevelItemCount()):
            item = self.tree.topLevelItem(position)
            if item.data(0, Qt.ItemDataRole.UserRole) == index:
                if sub_index is not None and 0 <= sub_index < item.childCount():
                    item.setExpanded(True)
                    self.tree.setCurrentItem(item.child(sub_index))
                else:
                    self.tree.setCurrentItem(item)
                return

    def _refresh_action_state(self, *_args) -> None:
        index = self._selected_index()
        count = 0 if self._structure is None else len(self._structure.components)
        self.remove_action.setEnabled(index is not None)
        self.up_action.setEnabled(index is not None and index > 0)
        self.down_action.setEnabled(index is not None and index + 1 < count)
        self.duplicate_action.setEnabled(index is not None)
        self.edit_component_action.setEnabled(self._editable_component() is not None)

    def _remove_selected(self) -> None:
        index = self._selected_index()
        if index is None or self._structure is None:
            return
        name = naming.inline_name(self._structure.components[index].name)
        if self._attempt("删除", self._without(index)):
            # 提交会重载，重载会把这一行收起来；所以在提交之后再写。
            self.status_label.setText(DELETED_TEMPLATE.format(name=name))
            self.status_label.show()

    def _duplicate_selected(self) -> None:
        index = self._selected_index()
        if index is None or self._structure is None:
            return
        components = self._structure.components
        copy = replace(components[index], name=f"{components[index].name}{COPY_SUFFIX}")
        candidate = replace(self._structure, components=(*components[: index + 1], copy, *components[index + 1 :]))
        if self._attempt("复制", candidate):
            self._select_component(index + 1)

    def _edit_double_clicked(self, *_args) -> None:
        if self._editable_component() is not None:
            self._edit_selected()

    def _edit_selected(self) -> None:
        editable = self._editable_component()
        if editable is None:
            return
        index, component = editable

        def commit(edited: object) -> None:
            self.replace_component(index, edited)

        if isinstance(component, api.PeriodicBlock):
            dialog = PeriodicDialog(
                self, commit_block=commit, master_seed=self._master_seed(), block_offset=index, block=component
            )
        else:
            dialog = GradientDialog(self, commit_gradient=commit, gradient=component)
        dialog.exec()

    def _choose_gradient(self) -> None:
        GradientDialog(self, commit_gradient=self.add_gradient_layer).exec()

    def _move_selected(self, offset: int) -> None:
        index = self._selected_index()
        if index is not None:
            self._attempt("移动", self._moved(index, index + offset))

    def _drop_component(self, source: int, destination: int) -> None:
        self._attempt("移动", self._moved(source, destination))

    def _choose_layer(self) -> None:
        LayerDialog(self, commit_layer=self.add_layer).exec()

    def _choose_periodic(self) -> None:
        self._require_structure()
        PeriodicDialog(
            self,
            commit_block=self.add_periodic_block,
            master_seed=self._master_seed(),
            # 块偏移是它在堆叠里的位置；插到选中行下面时，那个位置就不是末尾。
            block_offset=self._insertion_index(),
        ).exec()

    def _master_seed(self) -> int:
        if self._master_seed_source is None:
            return 0
        return self._master_seed_source()

    def _choose_backing(self) -> None:
        structure = self._require_structure()
        BackingDialog(
            structure.backing,
            structure.backing_roughness_a,
            self,
            commit_backing=self.set_backing,
        ).exec()
