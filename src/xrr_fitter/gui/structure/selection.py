"""帧③ 的选中层检查器：就地编辑一层的材料与几何。

设计稿把结构编辑分成两半——画布里的层堆叠负责「选哪一层」，右栏这张卡负责
「这一层是什么」。在此之前已有层只能整层删掉重加，层序和堆叠里的选中位置都会跟着
丢；这里给的是替换，索引不动。

写回走 :class:`~xrr_fitter.gui.structure.editor.StructureEditor` 的同一条提交路径，
所以手改一个数字和从对话框新建一层受同一套校验，卡片自己不判定合法性。
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import replace
from math import ceil
from typing import NamedTuple

from PySide6.QtCore import Qt
from PySide6.QtGui import QFontMetricsF
from PySide6.QtWidgets import (
    QAbstractSpinBox,
    QDoubleSpinBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMenu,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

import xrr_fitter.api as api
from xrr_fitter.gui import theme
from xrr_fitter.gui.railbar import RailBar
from xrr_fitter.gui.structure.errors import structure_error_text

CommitLayer = Callable[[int, api.LayerSpec], object]

# 第 ``index`` 层每个可见数字的显示单位界限。卡片自己不生成它——界限的唯一来源是参数
# 声明，卡片和参数表因此不可能各说各的。
LayerBounds = Mapping[str, tuple[float, float]]
BoundsLookup = Callable[[int], LayerBounds]

# 同一层每个可见数字「此刻是不是被按住的」。来源同样是参数声明：一枚永远写「未锁定」的
# 方框，在这个参数真被锁住时说的就是反话。
LayerLocks = Mapping[str, bool]
LocksLookup = Callable[[int], LayerLocks]

# 设计稿的 ``.inp{width:96px}``：数字框只装得下一个长度，不跟着表单一起拉宽——省下的
# 宽度归它右边那根条。这 96px 是按设计稿自己的 12.5px 字号量的（那只框里恰好写下
# ``48.70000000``），而屏上的字号由系统给；所以它是下限，不是定值，见 :func:`_field_width`。
FIELD_WIDTH_PX = 96

# 一只框里的取值：两位整数、一个小数点、``NUMBER_DECIMALS`` 位小数。
FIELD_INTEGER_DIGITS = 2

# 框自己占掉的那一圈：样式表给的左右各 ``SPACE_SM`` 内缩，加两道 1px 的边。
FIELD_CHROME_PX = 2 * theme.SPACE_SM + 2

# 设计稿 ``.field{gap:3px}`` 配 ``margin-bottom:10px``：标签紧贴自己下面那个框，格与格之间
# 松一档。两个间距一样大时，四格十行字读起来是均匀的一片，哪个标签管哪个框只能靠对齐去
# 猜；3 比 10 的落差让「标签跟着它下面那个框」在扫视时自己成组。
FIELD_GAP_PX = 3
FIELD_MARGIN_PX = 10

# 四位小数：nm 下 10–99 的厚度正好六位有效数字，和参数表 ``DISPLAY_SIGNIFICANT`` 读出同一个数。
# 设计稿原写八位（``48.70000000``），审计发现那串零只是噪声，读者数不清位。没碰过的框不会把
# 截掉的位写回去：提交时没动的字段逐位照抄原层（见 :meth:`SelectedLayerCard._commit`）。
NUMBER_DECIMALS = 4

# 周期块、梯度层没有单一的厚度或密度，一组填进去的数字只会是假的；卡片整体禁用并
# 说明去哪里改，而不是给一个提交出去就会被拒的表单。
UNSUPPORTED_HINT = "该组件不是普通层，没有单一的厚度与密度可在这里改。"
EMPTY_HINT = "在层堆叠里选一层即可就地编辑它的材料与几何。"
PERIODIC_HINT = (
    "「{name}」是周期块（{layers} 层 × {repeats} 个周期），块内各层随块一起编辑。"
    "双击该块或右键选「编辑周期块 / 梯度层…」。"
)
GRADIENT_HINT = "「{name}」是梯度层（SLD 线性渐变）。双击该行或右键选「编辑周期块 / 梯度层…」。"

# 模型对层厚的下限是 2 Å（``model.structure._thickness``）。框的下限写成 0.02 nm 时，读者能
# 键入一个注定被拒的数。
MIN_THICKNESS_NM = 0.2

# 设计稿在化学式框下摆了一行 ``.help``。它说的两件事——这个框会拿化学式去算 SLD、
# 密度也可以另给——是这个框唯一的用法说明；只挂 tooltip 等于要求使用者先猜到该悬停，
# 而不知道填什么的人恰好不会悬停。同一份文案也给 tooltip，两处不会说得不一样。
FORMULA_HELP_TEXT = "输入化学式（如 SiO2、Al2O3）由 periodictable 自动计算 SLD；也可直接给定密度。"

# 设计稿写的是「材料 / 化学式」。``MaterialSpec`` 带着名字、化学式和密度三样东西，而
# 下面那行 ``.help`` 明说了「也可直接给定密度」——只写「化学式」和它自己的说明对不上。
FORMULA_LABEL = "材料 / 化学式"

# 设计稿这三格的标签：量的符号和单位都写在标签里，框里只剩数字。
THICKNESS_LABEL = "厚度 d（nm）"
ROUGHNESS_LABEL = "粗糙度 σ（nm）"
DENSITY_LABEL = "密度 ρ（g·cm⁻³）"

# 设计稿这一格写的是 ``a-Si（自定义密度）``——名字，加上它的 SLD 是怎么来的。只印化学式，
# 这一格就答不出那行字：一层名叫 a-Si、化学式是 Si 的层，框里写 ``Si``，而堆叠里、抬头里
# 它都叫 a-Si。``MaterialSpec`` 恰好禁止「没有化学式却给了密度」，所以「自定义密度」这四个
# 字唯一能指的就是「名字与化学式不是同一个」；直接给定 SLD 的层连化学式都没有，那一格得
# 说出来，不能装作有。
CUSTOM_DENSITY_SUFFIX = "（自定义密度）"
DIRECT_SLD_SUFFIX = "（直接给定 SLD）"

# 设计稿这一格右端是一枚 ``▾``：常见材料点一下就有，不用记怎么拼。这几个是初始密度表里的
# 化学式——填表以外的化学式一样能算，但只有这几个是应用能立刻给出体密度的。名字和密度从
# ``api`` 的同一张表读，选中一项时带入的密度因此不可能和菜单列出的名字对不上。
KNOWN_FORMULAS = tuple(api.INITIAL_DENSITIES_G_CM3)
MENU_GLYPH = "▾"
MENU_TOOLTIP = "常见材料"

# 设计稿 ``密度 ρ（g·cm⁻³）`` 的标签后面跟着一枚 14px 的 ``.lock``。密度是三个数里最容易被按住
# 的量（薄层的 d 与 ρ 相关，读者常先把 ρ 钉在手册值上再拟合 d），方框摆在标签旁边，扫参数名
# 的时候就答了「这个数是我按住的还是求解器在动的」。
LOCK_BOX_PX = 14
LOCK_GLYPH = "✓"
LOCKED_TOOLTIP = "已锁定"
UNLOCKED_TOOLTIP = "未锁定"

# 空态数字格显示的字符。``QDoubleSpinBox`` 只有一种「不显示数字」的办法：把
# ``specialValueText`` 顶在下限上，所以这个串不能是空串——空串等于「没有特殊文本」，
# 显示的还是下限那个数。
BLANK_NUMBER_TEXT = "—"

# 声明里长度以 Å 存，可见的每一处都是 nm。``parameters.grouping`` 对参数表做的是同一
# 道换算，两处共用一个常数才不会有一处漏改。
NM_PER_ANGSTROM = 0.1

# :func:`layer_bounds` 里这一项不是界限，是密度声明此刻的倍率（setting 改过的初值优先于
# 结构里的 ``density_scale``）。卡片、参数表、结果表都写有效密度 = 体密度 × 这个倍率；
# 卡片照体密度画的话，同一层在三处读出三个数。两端写同一个数是为了和其余各项同一形状。
DENSITY_SCALE_KEY = "density_scale"


def layer_bounds(
    definitions: Sequence[api.ParameterDefinition],
    index: int,
    material: api.MaterialSpec,
) -> dict[str, tuple[float, float]]:
    """The display-unit span each of the layer's editable numbers may move in.

    密度那一行要多转一道：声明里是无量纲的 ``density_scale``（相对材料体密度的倍率），
    卡片显示的是绝对的 g·cm⁻³。换算是线性的，两端界限乘同一个体密度就是准确值。显式
    给 SLD 的材料没有体密度可乘，那一项就不给——编造一段界限等于把「我不知道」画成
    「就是这一段」。

    拿不到声明的量原样缺席（结构刚建好、曲线还没导入时整份都是空的）。
    """
    by_name = {definition.name: definition for definition in definitions}
    bounds: dict[str, tuple[float, float]] = {}
    for key, suffix, scale in (
        ("thickness", "thickness_a", NM_PER_ANGSTROM),
        ("roughness", "roughness_a", NM_PER_ANGSTROM),
        ("density", "density_scale", material.bulk_density_g_cm3),
    ):
        definition = by_name.get(f"component.{index}.{suffix}")
        if definition is None or scale is None:
            continue
        bounds[key] = (definition.lower * scale, definition.upper * scale)
    density = by_name.get(f"component.{index}.density_scale")
    if density is not None:
        bounds[DENSITY_SCALE_KEY] = (density.initial, density.initial)
    return bounds


def layer_locks(definitions: Sequence[api.ParameterDefinition], index: int) -> dict[str, bool]:
    """Whether each of the layer's editable numbers is currently held fixed.

    和 :func:`layer_bounds` 读的是同一批声明，键也一样。没有对应声明的量原样缺席：那时候
    连锁没锁都不知道，画一枚方框等于替声明说话。
    """
    by_name = {definition.name: definition for definition in definitions}
    locks: dict[str, bool] = {}
    for key, suffix in (
        ("thickness", "thickness_a"),
        ("roughness", "roughness_a"),
        ("density", "density_scale"),
    ):
        definition = by_name.get(f"component.{index}.{suffix}")
        if definition is None:
            continue
        locks[key] = bool(definition.locked)
    return locks


def component_hint(component: object | None) -> str:
    """卡片关着时那一句：没选中、选中的是周期块（或它的子层）、梯度层，还是别的什么。

    点到周期块的子层时，编辑器报的是那个块；这里说清这一层属于哪个块、去哪儿改，而不是让
    读者以为自己什么都没选中。
    """
    if component is None:
        return EMPTY_HINT
    if isinstance(component, api.PeriodicBlock):
        return PERIODIC_HINT.format(name=component.name, layers=len(component.layers), repeats=component.repeats)
    if isinstance(component, api.GradientLayerSpec):
        return GRADIENT_HINT.format(name=component.name)
    return UNSUPPORTED_HINT


def material_label(material: api.MaterialSpec) -> str:
    """这一格显示的那行字：材料叫什么，以及它的 SLD 是从哪儿来的。

    名字和化学式是同一个（``Si``）时多写什么都是重复；不是同一个就说清楚密度是另给的；
    连化学式都没有的层只能靠直接给定的 SLD，那一格得承认这件事。
    """
    if material.formula is None:
        return f"{material.name}{DIRECT_SLD_SUFFIX}"
    if material.name == material.formula:
        return material.formula
    return f"{material.name}{CUSTOM_DENSITY_SUFFIX}"


class BoundState(NamedTuple):
    """绑定这一层时，四个框里各是什么。

    提交闸门比的是这个，而不是重建出来的 ``LayerSpec``：nm↔Å 来回换算差在小数第十几位上
    （``48.7 / 0.1 == 486.99999999999994``），拿重建件跟原件比，每次失焦都会看出一次「改了」。
    逐格比显示值，再只换真的动过的那几格，没碰的字段就逐位不变。
    """

    label: str
    thickness: float
    roughness: float
    density: float


def _field_width(editor: QDoubleSpinBox) -> int:
    """框宽：设计稿的 96px，但至少要写得下 ``NUMBER_DECIMALS`` 位小数的一个取值。

    框里显示的位数必须整个写在屏上：屏上只写得出一部分时，读者读到的是一个看起来更精确、
    而且错的数，他也不知道自己没看见后面几位。

    十个数字的字形不一定同宽（``1`` 常比 ``0`` 窄），按此刻恰好写着的那串去量，换一层材料
    就可能差几像素；取最宽的那个数字，一次算准所有取值。
    """
    metrics = QFontMetricsF(editor.font())
    digits = FIELD_INTEGER_DIGITS + NUMBER_DECIMALS
    widest = max(metrics.horizontalAdvance(digit) for digit in "0123456789")
    needed = ceil(digits * widest + metrics.horizontalAdvance(".")) + FIELD_CHROME_PX
    return max(FIELD_WIDTH_PX, needed)


def _number(name: str, label: str, minimum: float) -> QDoubleSpinBox:
    editor = QDoubleSpinBox()
    editor.setObjectName(name)
    editor.setAccessibleName(label)
    editor.setDecimals(NUMBER_DECIMALS)
    editor.setRange(minimum, 1_000_000.0)
    # 设计稿那只框是纯输入框，框里只有数字。默认的上下箭头要在这 96px 里占掉 18px——够写
    # 三位小数，而这三格的全部意思就是把解出来的位数摆给人看。数字仍能用上下方向键和滚轮
    # 调，少的只是那两枚在设计稿里从来没有过的箭头。
    editor.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
    editor.setFixedWidth(_field_width(editor))
    return editor


def _material_field(editor: QLineEdit, button: QToolButton) -> QFrame:
    """设计稿的 ``.inp.sel``：一只框，``▾`` 在框里靠右。

    输入框和按钮各自带边，屏幕上就是两只挨着的框，读者会以为那枚 ``▾`` 是另一个控件。边
    画在外面这只 ``QFrame`` 上，里面两件去掉自己的边，点框里任何地方都在编辑同一样东西。
    """
    field = QFrame()
    field.setObjectName("selectedLayerMaterialField")
    layout = QHBoxLayout(field)
    # 设计稿 ``.inp{padding:0 10px}``：左右内缩由外框给，里面的输入框自己不再留白，否则
    # 文字会离左边框 20px。
    layout.setContentsMargins(FIELD_MARGIN_PX, 0, FIELD_MARGIN_PX, 0)
    layout.setSpacing(0)
    layout.addWidget(editor, 1)
    layout.addWidget(button)
    return field


def _lock_chip() -> QLabel:
    """设计稿的 ``.lock``：14px 的小方框，锁住时填成主色并打一个勾。

    ``QLabel`` 而不是 ``QCheckBox``——它报的是声明此刻的状态，点它不改任何东西；能点的
    复选框会让读者以为锁是在这里开关的，而锁归参数表管。
    """
    chip = QLabel()
    chip.setObjectName("selectedLayerDensityLock")
    chip.setFixedSize(LOCK_BOX_PX, LOCK_BOX_PX)
    chip.setAlignment(Qt.AlignmentFlag.AlignCenter)
    return chip


def _edited_material(
    material: api.MaterialSpec,
    bound: BoundState,
    label: str,
    density: float,
    scale: float,
) -> api.MaterialSpec:
    """把两格里改动过的那些写回材料，没动过的原样留着。

    那行字没动就绝不能拿它当化学式：框里显示的是材料标签，``a-Si（自定义密度）`` 不是
    periodictable 认得的串，写回去这一层的 SLD 从此算不出来。它动了才是化学式——那时还要
    撤掉可能存在的 SLD 覆盖，``MaterialSpec`` 只许一个 SLD 来源，两个都给会被当场拒掉。

    体密度是 ``None`` 的层（直接给定 SLD）那一格是空的，空格里读出来的数不是这一层的密度，
    不能顺手写进去。

    框里写的是有效密度（体密度 × ``scale``），所以写回体密度时除掉倍率：倍率不动，有效密度
    就正好是读者键入的那个数。
    """
    if label == bound.label:
        if material.bulk_density_g_cm3 is None or density == bound.density:
            return material
        return replace(material, bulk_density_g_cm3=density / scale)
    return replace(
        material,
        name=followed_name(material.name, material.formula, label),
        formula=label,
        bulk_density_g_cm3=_changed_density(material, bound, label, density, scale),
        sld_override_a2=None,
    )


def followed_name(name: str, old_formula: str | None, new_formula: str | None) -> str:
    """名字原本就是旧化学式（叫 ``SiO2`` 的 SiO2 层）时跟着化学式换；读者起过的名字原样留着。

    不跟的话，从菜单换成 Si3N4 之后层堆叠、抬头、参数表分组行仍然写着 SiO2。
    """
    if old_formula is None or new_formula is None or name != old_formula:
        return name
    return new_formula


def _changed_density(
    material: api.MaterialSpec,
    bound: BoundState,
    formula: str,
    density: float,
    scale: float,
) -> float | None:
    """换了化学式之后这一层的体密度。

    这一次提交里读者亲手改过密度，就用他的；否则表里有这个化学式就带入名义密度——旧密度属于
    旧材料，留着它等于说 Si3N4 的密度是 2.2；表里没有就留着屏上那个数，读者看得见、改得了。
    「改没改过」按框里的显示值比：换算回体密度再比，八位小数的取整会让没碰过的框看起来改过。
    """
    if material.bulk_density_g_cm3 is not None and density != bound.density:
        return density / scale
    nominal = api.INITIAL_DENSITIES_G_CM3.get(formula)
    return material.bulk_density_g_cm3 if nominal is None else nominal


class SelectedLayerCard(QWidget):
    """Edit the currently selected plain layer, or state why it cannot."""

    def __init__(
        self,
        commit_layer: CommitLayer,
        bounds_for: BoundsLookup | None = None,
        locks_for: LocksLookup | None = None,
        parent: QWidget | None = None,
        *,
        studio_mode: bool = False,
        commit_sublayer: Callable[[int, int, api.LayerSpec], object] | None = None,
        on_view_parameters: Callable[[], None] | None = None,
        on_edit_transition: Callable[[], None] | None = None,
        on_edit_periodic: Callable[[], None] | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("selectedLayerCard")
        self.setAccessibleName("选中层")
        self._commit_layer = commit_layer
        self._commit_sublayer = commit_sublayer
        self._bounds_for = bounds_for
        self._locks_for = locks_for
        self._studio_mode = studio_mode
        self._studio_chrome = None
        self._index: int | None = None
        self._sub_index: int | None = None
        self._layer: api.LayerSpec | None = None
        # 绑定这一层时四个框里各是什么。提交闸门比的是它，见 :class:`BoundState`。
        self._bound: BoundState | None = None
        # 卡内不写层名：设计稿把它写进抬头「选中层 · a-Si 非晶硅」，卡内第一格直接是材料。
        # 抬头同时是这张卡的无障碍名称，层名写在那里比卡内再占一行更省高度。
        self.formula_editor = QLineEdit()
        self.formula_editor.setObjectName("selectedLayerFormulaInput")
        self.formula_editor.setAccessibleName(FORMULA_LABEL)
        self.formula_editor.setToolTip(FORMULA_HELP_TEXT)
        # 边归外面那只 ``QFrame``：一格里两道边就成了两只框。
        self.formula_editor.setFrame(False)
        self.material_menu_button = QToolButton()
        self.material_menu_button.setObjectName("selectedLayerMaterialMenuButton")
        self.material_menu_button.setText(MENU_GLYPH)
        self.material_menu_button.setAccessibleName(MENU_TOOLTIP)
        self.material_menu_button.setToolTip(MENU_TOOLTIP)
        self.material_menu_button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        menu = QMenu(self.material_menu_button)
        for formula in KNOWN_FORMULAS:
            action = menu.addAction(formula)
            # ``triggered`` 首个实参是 ``checked``；默认值绑住本轮的 ``formula``，闭包才不会
            # 全部落在最后一项上。
            action.triggered.connect(lambda _checked=False, value=formula: self._choose_formula(value))
        self.material_menu_button.setMenu(menu)
        self.material_field = _material_field(self.formula_editor, self.material_menu_button)
        self.formula_help = QLabel(FORMULA_HELP_TEXT)
        self.formula_help.setObjectName("selectedLayerFormulaHelp")
        self.formula_help.setProperty("mutedText", True)
        self.formula_help.setWordWrap(True)
        self.thickness_editor = _number("selectedLayerThicknessInput", THICKNESS_LABEL, MIN_THICKNESS_NM)
        self.roughness_editor = _number("selectedLayerRoughnessInput", ROUGHNESS_LABEL, 0.0)
        self.density_editor = _number("selectedLayerDensityInput", DENSITY_LABEL, 0.000001)
        self.thickness_rail = RailBar("selectedLayerThicknessRail")
        self.roughness_rail = RailBar("selectedLayerRoughnessRail")
        self.density_rail = RailBar("selectedLayerDensityRail")
        self.density_lock = _lock_chip()
        self.hint_label = QLabel()
        self.hint_label.setObjectName("selectedLayerHint")
        self.hint_label.setProperty("mutedText", True)
        self.hint_label.setWordWrap(True)
        self.error_label = QLabel()
        self.error_label.setObjectName("selectedLayerError")
        self.error_label.setProperty("statusKind", "error")
        self.error_label.setWordWrap(True)
        self.error_label.hide()
        if self._studio_mode:
            from xrr_fitter.gui.structure.studio_inspector import StudioLayerInspectorChrome
            from xrr_fitter.gui.studio_icons import studio_icon

            self.material_menu_button.setText("")
            self.material_menu_button.setIcon(studio_icon("chev", role="icongray", size=14))
            self._studio_chrome = StudioLayerInspectorChrome(
                self,
                on_view_parameters=on_view_parameters,
                on_edit_transition=on_edit_transition,
                on_edit_periodic=on_edit_periodic,
            )
            self._studio_chrome.build_layout(
                material_field=self.material_field,
                formula_help=self.formula_help,
                thickness_editor=self.thickness_editor,
                roughness_editor=self.roughness_editor,
                density_editor=self.density_editor,
                density_lock=self.density_lock,
                hint_label=self.hint_label,
                error_label=self.error_label,
                rails=(self.thickness_rail, self.roughness_rail, self.density_rail),
                commit_cb=self._commit,
            )
        else:
            self._arrange()
        # 条画的是「当前值落在哪儿」，所以边调边看离边界多远——这是读者调这三个数时唯一
        # 想知道的事，等到失焦才更新就晚了。
        for editor in self._number_editors:
            editor.valueChanged.connect(self._refresh_rails)
        # 设计稿这张卡里没有「应用」：一格填完就写回。``editingFinished`` 在失焦和回车时都
        # 发，值没变它也发，所以提交前要过 :meth:`_commit` 里那道闸门。
        self.formula_editor.editingFinished.connect(self._commit)
        for editor in self._number_editors:
            editor.editingFinished.connect(self._commit)
        self.show_component(None, None)

    def _field(
        self,
        layout: QVBoxLayout,
        name: str,
        label: str,
        editor: QWidget,
        rail: RailBar | None,
        *,
        chip: QLabel | None = None,
    ) -> None:
        """设计稿的 ``.field``：标签独占一行，输入框和条并排在下一行。

        标签摆左边（``QFormLayout`` 的默认）会吃掉「密度 ρ（g·cm⁻³）」那么宽的一列，
        剩给条的只有几十像素——三个数加两个符号写不下，先被挤掉的是右端的上界。

        ``chip`` 跟标签同排：把它和标签装进同一个 ``QHBoxLayout`` 而不是一个容器控件，
        两者的 ``geometry()`` 才都还是相对这张卡的，量得出「方框在标签右边、和它齐平」。
        """
        caption = QLabel(label)
        caption.setObjectName(name)
        if chip is None:
            layout.addWidget(caption)
        else:
            head = QHBoxLayout()
            head.setContentsMargins(0, 0, 0, 0)
            head.setSpacing(theme.SPACE_XS)
            head.addWidget(caption)
            head.addWidget(chip)
            head.addStretch(1)
            layout.addLayout(head)
        layout.addSpacing(FIELD_GAP_PX)
        if rail is None:
            layout.addWidget(editor)
            return
        row = QHBoxLayout()
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(theme.SPACE_SM)
        row.addWidget(editor)
        row.addWidget(rail, 1)
        layout.addLayout(row)

    def _arrange(self) -> None:
        # 间距全部显式给：格内 3px、格间 10px 是设计稿量出来的两个数，交给 ``setSpacing``
        # 只能得到同一个值。末尾那根弹簧吃掉多余高度，否则卡比 sizeHint 高时富余会摊进
        # 每个 ``QLabel``，把 3 和 10 一起撑大。
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self._field(layout, "selectedLayerFormulaLabel", FORMULA_LABEL, self.material_field, None)
        layout.addSpacing(FIELD_GAP_PX)
        layout.addWidget(self.formula_help)
        layout.addSpacing(FIELD_MARGIN_PX)
        self._field(layout, "selectedLayerThicknessLabel", THICKNESS_LABEL, self.thickness_editor, self.thickness_rail)
        layout.addSpacing(FIELD_MARGIN_PX)
        self._field(layout, "selectedLayerRoughnessLabel", ROUGHNESS_LABEL, self.roughness_editor, self.roughness_rail)
        layout.addSpacing(FIELD_MARGIN_PX)
        self._field(
            layout,
            "selectedLayerDensityLabel",
            DENSITY_LABEL,
            self.density_editor,
            self.density_rail,
            chip=self.density_lock,
        )
        layout.addSpacing(FIELD_MARGIN_PX)
        layout.addWidget(self.hint_label)
        layout.addWidget(self.error_label)
        layout.addStretch(1)

    @property
    def _editors(self) -> tuple[QWidget, ...]:
        return (
            self.material_field,
            self.thickness_editor,
            self.roughness_editor,
            self.density_editor,
        )

    @property
    def _number_editors(self) -> tuple[QDoubleSpinBox, ...]:
        return (self.thickness_editor, self.roughness_editor, self.density_editor)

    @property
    def _rails(self) -> tuple[tuple[str, QDoubleSpinBox, RailBar], ...]:
        return (
            ("thickness", self.thickness_editor, self.thickness_rail),
            ("roughness", self.roughness_editor, self.roughness_rail),
            ("density", self.density_editor, self.density_rail),
        )

    def _density_scale(self, layer: api.LayerSpec) -> float:
        """这一层此刻的密度倍率：声明的初值（setting 改过的优先），拿不到声明时用结构自己的。"""
        if self._bounds_for is None or self._index is None:
            return float(layer.density_scale)
        span = self._bounds_for(self._index).get(DENSITY_SCALE_KEY)
        return float(layer.density_scale) if span is None else float(span[0])

    def refresh_bounds(self) -> None:
        """Re-read the declarations behind the rails and the lock chip."""
        self._refresh_rails()
        self._refresh_lock()

    def _refresh_rails(self) -> None:
        bounds: LayerBounds = {}
        if self._layer is not None and self._index is not None and self._bounds_for is not None:
            bounds = self._bounds_for(self._index)
        for key, editor, rail in self._rails:
            span = bounds.get(key)
            if span is None:
                rail.clear()
                continue
            rail.set_span(span[0], editor.value(), span[1])
        if self._studio_chrome is not None and self._layer is not None:
            self._studio_chrome._apply_slider_bounds(self._layer, dict(bounds))

    def _refresh_lock(self) -> None:
        """把方框对齐到声明此刻说的话，说不出话时干脆不画。

        锁着画成实心并打勾，没锁只留一只空框；拿不到声明（结构还没提交）时连锁没锁都不
        知道，那就跟界限条一样空着——一枚永远写「未锁定」的方框，在这个参数真被按住时说
        的就是反话。
        """
        locks: LayerLocks = {}
        if self._layer is not None and self._index is not None and self._locks_for is not None:
            locks = self._locks_for(self._index)
        locked = locks.get("density")
        self.density_lock.setVisible(locked is not None)
        if locked is None:
            return
        self.density_lock.setText(LOCK_GLYPH if locked else "")
        self.density_lock.setProperty("locked", locked)
        self.density_lock.setToolTip(LOCKED_TOOLTIP if locked else UNLOCKED_TOOLTIP)
        theme.repolish(self.density_lock)

    def _blank(self) -> None:
        """Empty every field so a dead card cannot be read as a live one.

        没有层名那一行兜着「未选择」之后，卡内只剩这组数字；留着上一层的 48.7 会读成
        「当前选中层厚 48.7 nm」。

        空的办法只能是 ``specialValueText`` 顶在下限上。清 ``lineEdit()`` 不行：
        ``QAbstractSpinBox`` 在 show、换样式、换字体时都按 ``value`` 重刷显示，而卡片在
        真 app 里一定被显示过——那种空态只在没显示过的测试里是绿的。
        """
        self.formula_editor.clear()
        for editor in self._number_editors:
            editor.setSpecialValueText(BLANK_NUMBER_TEXT)
            editor.setValue(editor.minimum())

    def show_studio_selection(
        self,
        index: int | None,
        component: object | None,
        sub_index: int | None = None,
    ) -> None:
        """Bind a plain layer, a periodic block sublayer, or a medium in Studio mode."""
        if (
            isinstance(component, api.PeriodicBlock)
            and sub_index is not None
            and 0 <= sub_index < len(component.layers)
        ):
            sub_layer = component.layers[sub_index]
            self.show_component(index, sub_layer)
            self._sub_index = sub_index
            if self._studio_chrome is not None:
                block_title = component.name.strip() or " / ".join(layer.name for layer in component.layers[:2])
                self._studio_chrome.sync_state(
                    sub_layer,
                    subtitle=f"{block_title} 周期块   /   第 {sub_index + 1} 层",
                    bounds={},
                    repeats=component.repeats,
                    has_drift=component.drift is not None,
                    badge_role="accent" if sub_index % 2 == 0 else "blue",
                )
            return
        self._sub_index = None
        self.show_component(index, component)

    def _sync_studio_chrome(self, index: int | None, layer: api.LayerSpec | None, fallback: object | None) -> None:
        """Update Studio `膜层属性` chrome when active without inflating `show_component`."""
        if self._studio_chrome is None:
            return
        if layer is None:
            self._studio_chrome.sync_state(None, subtitle=component_hint(fallback), bounds={}, badge_role="mute")
            return
        bounds = dict(self._bounds_for(index)) if (self._bounds_for is not None and index is not None) else {}
        self._studio_chrome.sync_state(layer, subtitle=f"第 {(index or 0) + 1} 层   ·   普通膜层", bounds=bounds)

    def show_component(self, index: int | None, component: object | None) -> None:
        """Bind the card to ``component``, or shut it down when it cannot edit one."""
        self.error_label.hide()
        self._sub_index = None
        layer = component if isinstance(component, api.LayerSpec) else None
        self._index = index if layer is not None else None
        self._layer = layer
        for editor in self._editors:
            editor.setEnabled(layer is not None)
        if layer is None:
            self._bound = None
            self._blank()
            self.hint_label.setText(component_hint(component))
            self.hint_label.setVisible(self._studio_chrome is None)
            self._refresh_rails()
            self._refresh_lock()
            self._sync_studio_chrome(None, None, component)
            return
        self.hint_label.clear()
        self.hint_label.hide()
        for editor in self._number_editors:
            editor.setSpecialValueText("")
        label = material_label(layer.material)
        self.formula_editor.setText(label)
        self.thickness_editor.setValue(float(layer.thickness_a) * NM_PER_ANGSTROM)
        self.roughness_editor.setValue(float(layer.roughness_a) * NM_PER_ANGSTROM)
        self._bind_density_value(layer)
        self._bound = BoundState(
            label,
            self.thickness_editor.value(),
            self.roughness_editor.value(),
            self.density_editor.value(),
        )
        self._refresh_rails()
        self._refresh_lock()
        self._sync_studio_chrome(index, layer, component)

    def _bind_density_value(self, layer: api.LayerSpec) -> None:
        """Populate `density_editor` or blank/disable it for explicit-SLD layers."""
        density = layer.material.bulk_density_g_cm3
        if density is None:
            self.density_editor.setSpecialValueText(BLANK_NUMBER_TEXT)
            self.density_editor.setValue(self.density_editor.minimum())
            self.density_editor.setEnabled(False)
        else:
            self.density_editor.setValue(float(density) * self._density_scale(layer))

    def _choose_formula(self, formula: str) -> None:
        """▾ 菜单里点中一个化学式：填进框里并立刻写回。

        点菜单不会让输入框失焦，``editingFinished`` 因此不发。不在这里提交的话，选完还得
        再点一次别处才生效，而读者已经做完了「选材料」这个动作。
        """
        self.formula_editor.setText(formula)
        self._commit()

    def _dispatch_commit(self, index: int, edited: api.LayerSpec) -> None:
        """Route a validated `LayerSpec` edit to either sublayer or top-level commit."""
        if self._sub_index is not None and self._commit_sublayer is not None:
            self._commit_sublayer(index, self._sub_index, edited)
        else:
            self._commit_layer(index, edited)

    def _commit(self) -> None:
        """Write the four fields back, but only when one of them actually moved."""
        layer = self._layer
        index = self._index
        bound = self._bound
        if layer is None or index is None or bound is None:
            return
        label = self.formula_editor.text().strip()
        thickness = self.thickness_editor.value()
        roughness = self.roughness_editor.value()
        density = self.density_editor.value()
        if (label, thickness, roughness, density) == bound:
            return
        try:
            material = _edited_material(layer.material, bound, label, density, self._density_scale(layer))
            edited = replace(
                layer,
                name=followed_name(layer.name, layer.material.formula, material.formula),
                material=material,
                thickness_a=layer.thickness_a if thickness == bound.thickness else thickness / NM_PER_ANGSTROM,
                roughness_a=layer.roughness_a if roughness == bound.roughness else roughness / NM_PER_ANGSTROM,
            )
            self._dispatch_commit(index, edited)
        except (TypeError, ValueError) as error:
            self._reject(error, layer)
            return
        self.error_label.hide()
        if self._index == index:
            self._remember(edited)

    def _remember(self, edited: api.LayerSpec) -> None:
        """把刚提交的这一层记成新基线；换化学式时带入的名义密度也要落到框里。"""
        self._layer = edited
        density = edited.material.bulk_density_g_cm3
        if density is not None:
            self.density_editor.setValue(float(density) * self._density_scale(edited))
        self._bound = BoundState(
            self.formula_editor.text().strip(),
            self.thickness_editor.value(),
            self.roughness_editor.value(),
            self.density_editor.value(),
        )

    def _reject(self, error: BaseException, layer: api.LayerSpec) -> None:
        """说清楚为什么没写回，再把四格退回项目里那一层。

        不退的话框里留着一串项目里不存在的化学式，此后改任何一格都会拖着它一起提交、一起
        被拒——读者看到的是「改厚度也没反应」。
        """
        self.error_label.setText(f"{structure_error_text(error)}已恢复原值，项目未改动。")
        self.error_label.show()
        bound = self._bound
        if bound is None:
            return
        self.formula_editor.setText(bound.label)
        self.thickness_editor.setValue(bound.thickness)
        self.roughness_editor.setValue(bound.roughness)
        if layer.material.bulk_density_g_cm3 is not None:
            self.density_editor.setValue(bound.density)
