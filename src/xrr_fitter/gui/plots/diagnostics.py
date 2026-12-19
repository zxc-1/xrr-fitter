"""Stable Matplotlib diagnostic views and non-scientific summaries.

Figures are constructed directly, without pyplot or global rcParams changes.
Each Qt canvas owns its queued redraw timer and every text artist receives a
local CJK font before drawing. Candidate comparison and batch-trend rendering
live here because they combine result evidence rather than one scientific
curve family.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from math import isfinite

import numpy as np
from matplotlib import font_manager
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.figure import Figure
from matplotlib.text import Text
from matplotlib.ticker import AutoMinorLocator, FixedLocator, LogFormatter
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QTabWidget, QVBoxLayout, QWidget

from xrr_fitter.gui import theme
from xrr_fitter.gui.noise import NOISE_MODE_SHORT_LABELS, objective_text, residual_label
from xrr_fitter.gui.plots.live import LiveReflectivityPlot
from xrr_fitter.gui.plots.series_key import SERIES_KEY_CARDS, build_series_key
from xrr_fitter.gui.results.candidate_row import candidate_title

# 候选 A / B … 是结果列表那一行的位置，而列表不按求解器产出的先后排（推荐解排第一，其余按目标值）。
# 图例与热图行名要和列表叫同一个名字，就得用列表那一套排法，不另写一份。
from xrr_fitter.gui.results.candidates import _display_order

# χ²ᵥ 只算一遍。残差卡的抬头和右栏判定卡的指标行读的是同一个数，两处各自实现会在某天
# 一处改了自由度口径而另一处没改时，让同一屏出现两个「约化 χ²ᵥ」。判定卡先有这个函数，
# 所以它留在原处（``gui.results`` 不引用 ``gui.plots``，这条边不成环）。
from xrr_fitter.gui.results.verdict import free_parameter_count, reduced_chi_squared

# The switchable diagnostic tabs, in display order. The log view leads because
# reflectivity spans several decades: on a linear axis everything below the
# critical angle collapses onto the baseline, so the raw view answers far fewer
# questions than its former first position implied.
TAB_SPECS = (
    ("log", "对数反射率", "查看仅应用显示下限的归一化反射率"),
    ("raw", "原始数据与模型", "查看存储角度、原始强度、拟合点和排除点"),
    ("qz4", "qz⁴·R", "查看当前候选 qz 网格上的 qz 四次方诊断"),
    ("residual", "加权残差", "查看当前候选发布的全长加权残差"),
    ("candidates", "候选解比较", "比较全部保留候选及其审计状态"),
    ("residual_map", "残差热图", "按候选逐行比较加权残差，定位共同失配的 q 区间"),
    ("parameter_map", "参数热图", "按候选逐行比较归一化参数值，查看结构解的分歧"),
    ("uncertainty", "不确定度", "查看当前候选的参数相关矩阵、参数剖面与区间证据"),
    ("trend", "批量趋势", "查看多个数据集的厚度和周期趋势"),
)

# The SLD depth profile is not a tab. Judging a fit means reading curve
# agreement and the resulting structure together, so it occupies a companion
# pane that stays on screen whichever diagnostic tab is selected.
COMPANION_SPEC = ("sld", "SLD 深度剖面", "查看当前候选的实部和虚部 SLD")

# The weighted residual is both: 设计稿 帧① 的 ``.tabs`` 里有「加权残差」这一段，而
# ``.canvas-body`` 同时钉着那张残差卡。两处指的是同一张图——两条曲线铺在四个数量级上，
# 残差都已经出结构了还读作吻合，所以残差是它上面那一段的校验，不该要求读者离开那一段才
# 看得到；而它同时也值得单独占满画布放大来看。一个控件只有一个父件，所以这张卡在 tab 页与
# splitter 那一格之间搬家（见 ``panel._sync_residual_home``），永远只画一遍。
RESIDUAL_KEY = "residual"

# 「加权残差」这一页的正文就是那张搬来搬去的残差卡，所以 ``build_tabs`` 给它建一个空壳；
# 壳留在 tab 里不动，卡才好在两处之间来回。
RESIDUAL_TAB_HOST_NAME = "plotResidualTabHost"

COMPANION_SPECS = (COMPANION_SPEC,)
COMPANION_KEYS = (COMPANION_SPEC[0],)

VIEW_SPECS = (*TAB_SPECS, *COMPANION_SPECS)

# The four interactive reflectivity panes render live through pyqtgraph
# (LiveReflectivityPlot); every other view stays matplotlib. build_tabs keys on
# this set to build heterogeneous tabs, and panel dispatch keys on the widget
# type (isinstance) so the all-matplotlib scratch preflight still takes the
# draw_* path while the live dict takes the show_* path.
LIVE_PANE_KEYS = ("log", "raw", "qz4", "residual")

# The two semantic groups that split the switchable diagnostic tabs into two
# stacked QTabWidgets.  The reflectivity group holds the interactive pyqtgraph
# panes showing curve agreement; the analysis group holds the static matplotlib
# views answering comparative and statistical questions.
REFLECTIVITY_KEYS = ("log", "raw", "qz4", "residual")
ANALYSIS_KEYS = ("candidates", "residual_map", "parameter_map", "uncertainty", "trend")

# 残差卡第二句在还没有拟合结果时的说法。写「尚未拟合」而不是把判读那一句留空：空着的
# 副标题会读成「这次拟合没有可说的」，而实际是还没有一次拟合可读。
RESIDUAL_UNFITTED_TEXT = "尚未拟合"
# χ²ᵥ 算不出来时（残差全是拟合窗口外的 nan，或 ν ≤ 0）只报这一句，不补一个默认数字。
RESIDUAL_CHI_UNAVAILABLE_TEXT = "χ²ᵥ 不可用"

# The plot-card header for each reflectivity pane: a title naming both axes in
# full, and a note on what the pane does to the data.  A pg pane can fit only an
# axis width of text, so it carries no in-plot title of its own; the card header
# spans the pane and is where the reading is spelled out.
PLOT_CARD_SPECS = {
    "log": ("反射率 R vs 散射角 2θ", "归一化"),
    "raw": ("原始强度 vs 存储角度", "拟合点与排除点"),
    "qz4": ("qz⁴·R vs 散射矢量 qz", "抑制菲涅尔衰减 · 非拟合数据"),
    # 残差卡压在反射率卡正下方，横轴跟它同为散射角：同一个点在两张卡上落在同一条竖线上。
    "residual": ("加权残差 vs 散射角 2θ", RESIDUAL_UNFITTED_TEXT),
}

# 数据集名只冠在画数据的那三张卡上。残差卡的第二句写这次拟合的判读（χ²ᵥ 与有无系统性
# 结构），不是「屏幕上是哪条曲线」——那个名字同一屏已经出现三遍了。
DATASET_PREFIXED_CARDS = ("log", "raw", "qz4")

# The residual card is a strip, not a second full plot: it reads as a band around
# zero, and every pixel it takes comes off the curve it is judging.
MIN_RESIDUAL_PLOT_H = 96

# What each pane actually draws, as ``(shape, colour role, caption)`` entries for
# ``theme.build_legend``.  These are read off ``live.py``'s managed items rather
# than copied from the mockup: the fit window lands only on the log and raw panes
# (``panel._draw_range``) and the clipped glyph only on the log pane, so keying
# either one elsewhere would name a mark that never appears there; the masked ✕ is
# drawn on both, so both key it.  The glyph entries carry their mark in the caption
# and so ask for no swatch.
PLOT_CARD_LEGENDS = {
    "log": (
        ("dot", "observed", "观测数据"),
        ("dash", "candidate", "当前拟合模型"),
        ("box", "range", "拟合窗口"),
        ("plain", "neutral", "▽ 截断点（低于本底）"),
        ("plain", "neutral", "✕ 掩膜排除点"),
    ),
    "raw": (
        ("dot", "observed", "拟合点"),
        ("dash", "candidate", "当前拟合模型"),
        ("box", "range", "拟合窗口"),
        ("plain", "neutral", "✕ 掩膜排除点"),
    ),
    "qz4": (
        ("dot", "observed", "诊断变换数据"),
        ("dash", "candidate", "当前拟合模型"),
    ),
    "residual": (
        ("dot", "observed", "(数据−模型)/σ"),
        # 残差已经除过 σ，所以那条浅带是能直接读的绝对刻度；图例给它一个名字，否则读者
        # 只知道背景比别处浅一块。零参考线不进图例：一条穿过零的实线不需要解释。
        ("box", "observed", "±1σ 区间"),
    ),
}

DIAGNOSTIC_LABELS = {
    "gauss_hermite_unconverged": "Gauss-Hermite 积分未收敛",
    "ideal_reflectivity_above_one": "理想反射率超过 1",
    "nevot_croce_applicability_exceeded": "Nevot-Croce 适用范围超限",
    "suspected_diffuse_background": "疑似漫散射背景",
    "suspected_unmodeled_footprint": "疑似未建模的足迹效应",
}

CJK_FONT_FAMILIES = (
    "Noto Sans SC",
    "Hiragino Sans GB",
    "Heiti SC",
    "Noto Sans CJK SC",
    "Source Han Sans SC",
    "Microsoft YaHei",
    "Arial Unicode MS",
    "PingFang SC",
)
MPL_BUNDLED_FONTS_REGISTERED: set[str] = set()


def _ensure_mpl_bundled_fonts() -> None:
    for filename in ("Inter-VF.ttf", "NotoSansSC-VF.ttf"):
        path = theme.FONTS_DIR / filename
        key = str(path)
        if key not in MPL_BUNDLED_FONTS_REGISTERED and path.is_file():
            font_manager.fontManager.addfont(key)
            MPL_BUNDLED_FONTS_REGISTERED.add(key)


@dataclass(frozen=True, slots=True)
class DiagnosticView:
    """One fixed figure, canvas, and primary axes for a diagnostic tab."""

    figure: Figure
    canvas: object
    axes: object


class DiagnosticCanvas(FigureCanvasQTAgg):
    """Coalesce redraws on a QObject-owned timer that can be cancelled."""

    def __init__(self, figure: Figure) -> None:
        super().__init__(figure)
        self._draw_pending = False
        self._released = False
        self._draw_timer = QTimer(self)
        self._draw_timer.setSingleShot(True)
        self._draw_timer.timeout.connect(self._draw_queued)

    def draw_idle(self) -> None:
        if self.figure is not None and not self._released and not self._draw_pending:
            self._draw_pending = True
            if self.isVisible():
                self._draw_timer.start(0)

    def cancel_pending_draw(self) -> None:
        self._draw_timer.stop()
        self._draw_pending = False

    def _apply_theme_palette(self) -> None:
        """Refresh an existing figure after the application appearance flips."""
        if self._released or self.figure is None:
            return
        apply_figure_font(self.figure)
        self.draw_idle()

    def release(self) -> None:
        self.cancel_pending_draw()
        self._released = True
        if hasattr(self, "renderer"):
            del self.renderer
        self._lastKey = None

    def _draw_queued(self) -> None:
        if not self._draw_pending:
            return
        if self.figure is None or self._released:
            self._draw_pending = False
            return
        if not self.isVisible():
            return
        _owner = self.window()
        self._draw_pending = False
        self.renderer = self.get_renderer()
        self.renderer.clear()
        self.figure.draw(self.renderer)
        try:
            self.update()
        except RuntimeError as error:
            deleted = "Internal C++ object (DiagnosticCanvas) already deleted"
            if not self._released and deleted not in str(error):
                raise
            self._released = True

    def paintEvent(self, event: object) -> None:
        if self._released:
            return
        _owner = self.window()
        super().paintEvent(event)

    def showEvent(self, event: object) -> None:
        super().showEvent(event)
        if self._draw_pending and not self._released:
            self._draw_timer.start(0)

    def closeEvent(self, event: object) -> None:
        self.release()
        super().closeEvent(event)


SCRATCH_VIEWS: dict[str, DiagnosticView] | None = None


def _cjk_font() -> font_manager.FontProperties:
    _ensure_mpl_bundled_fonts()
    for family in CJK_FONT_FAMILIES:
        properties = font_manager.FontProperties(family=family)
        try:
            font_manager.findfont(properties, fallback_to_default=False)
        except ValueError:
            continue
        return font_manager.FontProperties(family=(family, "Inter", "DejaVu Sans"))
    return font_manager.FontProperties(family="sans-serif")


def apply_figure_font(figure: Figure) -> None:
    """Apply the local font and theme palette to the figure's current artists.

    Every draw ends here, and ``Axes.clear()`` resets facecolor and tick colours
    to the Matplotlib defaults, so the palette has to be reapplied at this point
    rather than only at construction.

    Only the family is overridden.  Assigning a whole ``FontProperties`` used to
    replace every other property along with it, which reset each artist's size
    back to the rcParam default and made a caller's explicit ``fontsize`` dead on
    arrival: a caption asking to be smaller than its title came out the same size.

    只走已经存在的文字，不用 ``findobj``：``Axes.clear()`` 把刻度恢复成惰性列表，``findobj`` 经
    ``Axis.get_children`` 会按定位器把整列刻度一个个造出来——一次投影里这一遍就占了三成时间，而且
    大多落在不在屏上的视图里。这里每根轴至多造出第 0 个刻度（见 ``_axes_texts``）。
    """
    _left_align_titles(figure)
    apply_figure_palette(figure)
    for axes in figure.axes:
        _settle_spines(axes)
    families = _cjk_font().get_family()
    for artist in _existing_texts(figure):
        artist.set_fontfamily(families)


def _settle_spines(axes: object) -> None:
    """先把四条脊线定位，渲染时补刻度才不会把第 0 个刻度连同它的字体一起扔掉。

    ``Axes.clear()`` 之后第 0 个刻度已经在了、脊线却还没定位；渲染要更多刻度时第一次取脊线变换会
    定位脊线，而定位会调 ``Axis.reset_ticks()``——带着字体的第 0 个刻度被丢弃，后面的刻度全按默认
    字体重造。这里提前定位（定过的再取一次是空操作），之后造的刻度才从套过字体的第 0 个那里抄。
    """
    for name in ("left", "right", "bottom", "top"):
        spine = axes.spines.get(name)
        if spine is not None and spine.axis is not None:
            spine.get_spine_transform()
    for child in axes.child_axes:
        _settle_spines(child)


def _existing_texts(figure: Figure) -> Iterator[Text]:
    """图上此刻已经存在的文字：标题、轴标签、注记、图例，以及已经造出来的刻度标签。"""
    yield from figure.texts
    for axes in figure.axes:
        yield from _axes_texts(axes)


def _axes_texts(axes: object) -> Iterator[Text]:
    yield from (child for child in axes.get_children() if isinstance(child, Text))
    for axis in (axes.xaxis, axes.yaxis):
        yield axis.label
        yield axis.offsetText
        # 读一次刻度列表：已经造好的整列都过一遍；还是惰性的只造出第 0 个——渲染时补出来的刻度从它
        # 那里抄字体（``Axis._copy_tick_props``），所以它得在这一遍里先套上，而不是指望别处先造了它。
        for tick in (*axis.majorTicks, *axis.minorTicks):
            yield tick.label1
            yield tick.label2
    legend = axes.get_legend()
    if legend is not None:
        yield from legend.get_texts()
        yield legend.get_title()
    # ``inset_axes`` 造出来的子轴（相关矩阵的读数栏）不在 ``figure.axes`` 里，挂在父轴下面。
    for child in axes.child_axes:
        yield from _axes_texts(child)


def _left_align_titles(figure: Figure) -> None:
    """Send each axes title to its left edge, clear of the floating mode bar.

    That bar hovers over the plot's top-right corner, which is the band a centred
    title occupies: at the width the plot gets once both docks are open, the title
    runs under the bar's leftmost glyph.  Moving it to the opposite corner lets the
    two share one band.

    The title Matplotlib already owns is repositioned rather than swapped for the
    ``loc="left"`` one, because that alternative is a *different* artist: the text
    would move to ``_left_title`` and the default ``get_title()`` would start
    answering with an empty string, which is how the drawn titles are asserted.
    This runs on every draw because ``Axes.clear()`` rebuilds the title centred,
    and each draw_* clears before it paints.
    """
    for axes in figure.axes:
        title = axes.title
        title.set_horizontalalignment("left")
        # _update_title_position rewrites y on every render but preserves x, so
        # this survives resizes and redraws without being reapplied there.
        title.set_position((0.0, title.get_position()[1]))


def draw_empty(view: DiagnosticView, title: str, message: str = "暂无可用数据") -> None:
    # Spine visibility survives Axes.clear(), so only ticks are blanked here;
    # hiding spines would leave later real draws without an axes frame.
    #
    # Every pane gets its own caption.  On the uncertainty figure, which is split
    # in two, only the primary pane used to be titled and captioned, and
    # ``clear()`` also drops the title its companion was given at construction:
    # that half came up blank on startup, reading as a real plot whose curve had
    # failed to draw.  A title an axes already carries is put back, so each pane
    # keeps saying what it will show once evidence arrives.
    kept = tuple((axes, axes.get_title()) for axes in view.figure.axes)
    for axes in view.figure.axes:
        axes.clear()
        axes.set_xticks(())
        axes.set_yticks(())
    palette = apply_figure_palette(view.figure)
    for axes, previous_title in kept:
        axes.set_title(title if axes is view.axes else previous_title)
        axes.text(
            0.5,
            0.5,
            message,
            ha="center",
            va="center",
            transform=axes.transAxes,
            color=palette.muted,
        )
    apply_figure_font(view.figure)
    view.canvas.draw_idle()


def _axes(figure: Figure, key: str) -> object:
    """建这只 tab 的绘图区；不确定度那只要两张，上下叠。

    并肩排会把两张图各压到半栏宽，而上面那张是方阵——半栏宽的方阵留给刻度、图例和 colorbar
    的余地只剩一百多像素。设计稿把它们排成两张各占满栏宽的卡，形状按那个来。
    """
    if key == "uncertainty":
        correlation, profile = figure.subplots(2, 1)
        profile.set_title("参数剖面与区间")
        return correlation
    return figure.subplots()


def current_plot_palette() -> theme.PlotPalette:
    """Resolve the figure palette from the running application's palette.

    Delegates to :func:`theme.current_plot_palette` so the matplotlib figures
    and the pyqtgraph panes share one resolver.  Kept as a module-global name
    here because ``apply_figure_palette`` and the ``draw_*`` functions call it
    late-bound, and tests monkeypatch ``diagnostics.current_plot_palette`` to
    force a palette onto that matplotlib path.
    """
    return theme.current_plot_palette()


# An odd number of levels, so the lookup table holds a true middle index and the
# neutral hue lands on zero rather than a step past it.
DIVERGING_LEVELS = 257


def diverging_colormap() -> LinearSegmentedColormap:
    """A signed colour scale built from the palette's two diverging hues.

    Matplotlib's built-in diverging maps are fixed at a light-background
    contrast, so on the dark palette the negative end sinks toward the panel it
    is drawn on. The neutral midpoint is what keeps a near-zero value from
    reading as a weak signal of one sign. Resolved per draw, like every other
    figure colour, so an appearance change reaches it on the next repaint.
    """
    palette = current_plot_palette()
    return LinearSegmentedColormap.from_list(
        "xrr_diverging",
        (palette.diverging_neg, palette.diverging_mid, palette.diverging_pos),
        N=DIVERGING_LEVELS,
    )


def apply_figure_palette(figure: Figure) -> theme.PlotPalette:
    """Paint one figure's structural colours and return the palette used."""
    palette = current_plot_palette()
    figure.set_facecolor(palette.background)
    for axes in figure.axes:
        axes.set_facecolor(palette.background)
        axes.tick_params(colors=palette.foreground, which="both")
        for spine in axes.spines.values():
            spine.set_color(palette.muted)
        for text in (axes.title, axes.xaxis.label, axes.yaxis.label):
            text.set_color(palette.foreground)
        legend = axes.get_legend()
        if legend is not None:
            _paint_legend(legend, palette)
    return palette


def _paint_legend(legend: object, palette: theme.PlotPalette) -> None:
    """图例的底、框与字跟着画布换色。

    matplotlib 的图例底色取 rcParams 的 ``axes.facecolor``（默认白），不看所在轴的底色：深色画布上
    于是浮着一块白底黑字的框。框线取网格色叠在画布上的那个实色——``framealpha`` 会盖掉颜色自带的
    透明度，直接给网格色的话框线比网格本身还重。
    """
    frame = legend.get_frame()
    frame.set_facecolor(palette.background)
    alpha = palette.grid[3]
    edge = tuple(
        alpha * ink + (1.0 - alpha) * base for ink, base in zip(palette.grid[:3], palette.background[:3], strict=True)
    )
    frame.set_edgecolor((*edge, 1.0))
    for text in (*legend.get_texts(), legend.get_title()):
        text.set_color(palette.foreground)


# 一族曲线的外观轮转。颜色只取 ``theme.DATA_SEQUENCE``；轮完一圈换线型与记号，两者周期互质，
# 加上颜色要到第 120 条才会与前面某一条同貌。
SERIES_LINESTYLES = ("-", "--", ":", "-.")
SERIES_MARKERS = ("o", "s", "^", "D", "v")


def series_style(index: int, *, markers: bool = True) -> dict[str, object]:
    """第 ``index`` 条系列曲线的颜色、线型与记号，直接展开给 ``axes.plot``。

    不交给 matplotlib 默认的 tab10 轮转：那十色里的红与绿在常见色觉缺陷下读成同一种颜色，深浅两种
    画布上的对比也没人校过；而十色一轮，17 个自由参数的剖面里第 1 条和第 11 条同色同形。
    """
    colours = theme.DATA_SEQUENCE
    cycle = index // len(colours)
    style: dict[str, object] = {
        "color": colours[index % len(colours)],
        "linestyle": SERIES_LINESTYLES[cycle % len(SERIES_LINESTYLES)],
    }
    if markers:
        style["marker"] = SERIES_MARKERS[cycle % len(SERIES_MARKERS)]
    return style


# Matplotlib labels the axes it creates for a colorbar, and that label is the
# only handle on it: a colorbar axes reports data of its own and holds no image,
# so nothing else tells it apart from a plotted pane.
COLORBAR_AXES_LABEL = "<colorbar>"


def apply_axes_grid(figure: Figure, palette: theme.PlotPalette) -> None:
    """Draw a reference grid behind the data on every plotted axes.

    Reading a value off a reflectivity curve means tracing it back to both
    axes, which bare tick marks make into guesswork across four decades.  The
    palette already carried a ``grid`` colour that nothing used; this is what
    consumes it.  Axes holding an image are skipped: a grid over the
    correlation matrix would sit on top of the cells it is meant to help read.
    """
    for axes in figure.axes:
        # An image axes would have its cells overdrawn, and a placeholder axes
        # holds only centred text: gridding either one adds lines that carry no
        # reading.  ``has_data`` is false for a text-only placeholder.  A
        # colorbar reports data of its own without holding an image, so it needs
        # its own exclusion: it is a legend for another axes, not a plot.
        if axes.images or axes.get_label() == COLORBAR_AXES_LABEL or not axes.has_data():
            continue
        axes.set_axisbelow(True)
        axes.grid(True, which="major", color=palette.grid, linewidth=0.6)
        # A log axis already places decade subdivisions itself, and a fixed
        # locator means the ticks are categories (one per dataset) rather than a
        # measurable scale: subdividing either one invents readings that are not
        # there.
        for axis, scale in ((axes.xaxis, axes.get_xscale()), (axes.yaxis, axes.get_yscale())):
            if scale == "linear" and not isinstance(axis.get_major_locator(), FixedLocator):
                axis.set_minor_locator(AutoMinorLocator())
        axes.grid(True, which="minor", color=palette.grid, linewidth=0.3, alpha=0.6)
        axes.tick_params(which="minor", length=2)


def _view(key: str, *, qt: bool) -> DiagnosticView:
    title = next(title for name, title, _description in VIEW_SPECS if name == key)
    figure = Figure(layout="constrained") if qt else Figure(figsize=(0.8, 0.6), dpi=25)
    canvas = DiagnosticCanvas(figure) if qt else FigureCanvasAgg(figure)
    axes = _axes(figure, key)
    view = DiagnosticView(figure, canvas, axes)
    apply_figure_palette(figure)
    if qt:
        draw_empty(view, title)
    return view


def _configure_tab_bar(tabs: QTabWidget) -> None:
    """Apply shared tab-bar policy: no scroll arrows, elide long labels."""
    tab_bar = tabs.tabBar()
    tab_bar.setUsesScrollButtons(False)
    tab_bar.setElideMode(Qt.TextElideMode.ElideRight)


def plot_card_subtitle(key: str, dataset_id: str | None) -> str:
    """The plot card's caption: the active dataset, then what the pane shows.

    The dataset leads because the card sits in the middle column while the name of
    the active dataset is chosen in the left one; a reader comparing two exports
    otherwise has to look across the window to answer "whose curve is this?".
    With no dataset loaded there is nothing to name, so only the note remains
    rather than a placeholder standing in for one.

    残差卡不冠这个名字（见 ``DATASET_PREFIXED_CARDS``）：它的第二句是这次拟合的判读，
    由 ``residual_card_subtitle`` 写。
    """
    note = PLOT_CARD_SPECS[key][1]
    if dataset_id is None or key not in DATASET_PREFIXED_CARDS:
        return note
    return f"{dataset_id} · {note}"


def _residual_metric_text(result: object, candidate: object) -> str:
    if candidate.noise_model != "gaussian":
        return f"J={objective_text(candidate.objective)} · {NOISE_MODE_SHORT_LABELS[candidate.noise_model]} · {residual_label(candidate)}"
    chi_squared = reduced_chi_squared(candidate.weighted_residuals, free_parameter_count(result))
    return RESIDUAL_CHI_UNAVAILABLE_TEXT if chi_squared is None else f"χ²ᵥ = {chi_squared:.3g}"


def residual_card_subtitle(result: object | None, candidate: object | None) -> str:
    """Only Gaussian residuals support χ²ᵥ; an unavailable diagnostic is not negative."""
    if result is None or candidate is None:
        return RESIDUAL_UNFITTED_TEXT
    text = _residual_metric_text(result, candidate)
    if text == RESIDUAL_CHI_UNAVAILABLE_TEXT:
        return text
    report = result.uncertainty
    if report is None or report.candidate_id not in (None, candidate.candidate_id):
        return text
    clause = {
        None: "系统性残差：未执行/不可用",
        False: "无系统性结构",
        True: "检出系统性结构",
    }[report.systematic_residual]
    return f"{text} · {clause}"


def _plot_card(canvas: QWidget, key: str) -> QFrame:
    name = f"plotCard:{key}"
    card, body = theme.titled_card(None, name, PLOT_CARD_SPECS[key][0], plot_card_subtitle(key, None))
    legend = (
        _residual_legend(card)
        if key == RESIDUAL_KEY
        else theme.build_legend(card, f"{name}Legend", PLOT_CARD_LEGENDS[key])
    )
    body.addWidget(legend)
    if key in SERIES_KEY_CARDS:
        body.addWidget(build_series_key(card, f"{name}SeriesKey"))
    body.addWidget(canvas, 1)
    if key != RESIDUAL_KEY:
        # Outer reflectivityCanvas owns the single XRR Studio card header & legend.
        card.setProperty("studioInnerPlotPage", True)
        body.setContentsMargins(10, 0, 14, 10)
        body.setSpacing(0)
        for child_name in (f"{name}Title", f"{name}Subtitle", f"{name}Legend"):
            child = card.findChild(QWidget, child_name)
            if child is not None:
                child.hide()
    return card


def _residual_legend(card: QWidget) -> QWidget:
    """Keep the Gaussian reference key independently hideable without rebuilding the pane."""
    legend = QWidget(card)
    legend.setObjectName("plotCard:residualLegend")
    row = QHBoxLayout(legend)
    row.setContentsMargins(0, 0, 0, 0)
    observed, band = PLOT_CARD_LEGENDS[RESIDUAL_KEY]
    observed_key = theme.build_legend(legend, "residualObservedLegend", (observed,))
    label = next(label for label in observed_key.findChildren(QLabel) if label.text())
    label.setObjectName("residualEvidenceLegendLabel")
    row.addWidget(observed_key)
    row.addWidget(theme.build_legend(legend, "residualSigmaLegend", (band,)))
    return legend


def _apply_residual_legend(root: QWidget, candidate: object | None) -> None:
    label = root.findChild(QLabel, "residualEvidenceLegendLabel")
    band = root.findChild(QWidget, "residualSigmaLegend")
    if label is None or band is None:
        return
    gaussian = candidate is not None and candidate.noise_model == "gaussian"
    text = "加权残差" if candidate is None else residual_label(candidate)
    label.setText("(数据−模型)/σ" if gaussian else text)
    band.setVisible(gaussian)


def _residual_tab_host() -> QWidget:
    """「加权残差」这一页的空壳，等那张唯一的残差卡搬进来。

    壳本身不画任何东西：它存在的理由是让 tab 有一页可切，而正文由 ``panel`` 在切页时把
    ``plotCard:residual`` 挪进来提供。没有这层壳，就得把卡直接 ``addTab`` 进去，卡也就
    从此归 tab 所有，钉在 splitter 下半段的那一格便再也拿不到它。
    """
    host = QWidget()
    host.setObjectName(RESIDUAL_TAB_HOST_NAME)
    layout = QVBoxLayout(host)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(0)
    return host


def residual_tab_host(reflectivity_tabs: QTabWidget) -> QWidget:
    """反射率 tab 组里那一页空壳。"""
    host = reflectivity_tabs.widget(REFLECTIVITY_KEYS.index(RESIDUAL_KEY))
    assert host is not None and host.objectName() == RESIDUAL_TAB_HOST_NAME
    return host


def build_residual_companion_pane(views: dict[str, DiagnosticView | LiveReflectivityPlot]) -> QFrame:
    """The residual as a card that can live either in its tab or beneath the tabs.

    It is the same plot card the tabbed views wear -- the residual did not stop
    being one of them, it stopped being reachable only by leaving another.  The
    floor is derived the way the SLD pane's is: ask the assembled card what its
    header, key and margins need, then add a strip of plot worth reading.  A
    hand-written total goes stale the moment a row is added to the header, and
    the card then honours it by collapsing the axes instead of by growing.
    """
    card = _plot_card(views[RESIDUAL_KEY], RESIDUAL_KEY)
    canvas_floor = views[RESIDUAL_KEY].minimumSizeHint().height()
    chrome = max(card.minimumSizeHint().height() - canvas_floor, 0)
    card.setMinimumHeight(chrome + MIN_RESIDUAL_PLOT_H)
    return card


def apply_plot_card_captions(
    root: QWidget,
    dataset_id: str | None,
    result: object | None = None,
    candidate: object | None = None,
) -> None:
    """Rewrite every reflectivity card's caption: dataset for three, verdict for one.

    The caption is rewritten in place rather than rebuilt: the card holds a live pg
    pane whose interaction state (the fit-range item, the current zoom) would be
    discarded along with the widget.
    """
    _apply_residual_legend(root, candidate)
    for key in PLOT_CARD_SPECS:
        caption = root.findChild(QLabel, f"plotCard:{key}Subtitle")
        if caption is None:
            continue
        text = residual_card_subtitle(result, candidate) if key == RESIDUAL_KEY else plot_card_subtitle(key, dataset_id)
        caption.setText(text)
        caption.setToolTip(text)


def build_tabs() -> tuple[QTabWidget, QTabWidget, dict[str, DiagnosticView | LiveReflectivityPlot]]:
    """Build two stacked tab groups and the SLD companion view.

    The reflectivity group holds the four interactive pyqtgraph panes that show
    curve agreement; the analysis group holds the five static matplotlib views
    answering comparative and statistical questions.  Each group is a separate
    QTabWidget so both can be visible simultaneously.  The residual and SLD panes
    are built here too but left unparented, for the caller to place beside the
    tabs rather than inside them.
    """
    reflectivity_tabs = QTabWidget()
    reflectivity_tabs.setObjectName("reflectivityTabs")
    reflectivity_tabs.setAccessibleName("反射率诊断")
    reflectivity_tabs.setToolTip("切换对数反射率、原始数据、qz⁴·R 和加权残差视图")
    _configure_tab_bar(reflectivity_tabs)

    analysis_tabs = QTabWidget()
    analysis_tabs.setObjectName("analysisTabs")
    analysis_tabs.setAccessibleName("分析诊断")
    analysis_tabs.setToolTip("切换候选解比较、热图、相关性和批量趋势视图")
    _configure_tab_bar(analysis_tabs)

    views: dict[str, DiagnosticView | LiveReflectivityPlot] = {}
    for key, title, description in VIEW_SPECS:
        if key in LIVE_PANE_KEYS:
            view: DiagnosticView | LiveReflectivityPlot = LiveReflectivityPlot()
            view.apply_palette(current_plot_palette())
            canvas: object = view
        else:
            view = _view(key, qt=True)
            canvas = view.canvas
        canvas.setObjectName(f"diagnosticCanvas:{key}")
        canvas.setAccessibleName(title)
        canvas.setAccessibleDescription(description)
        canvas.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        views[key] = view
        if key in COMPANION_KEYS:
            continue
        target = reflectivity_tabs if key in REFLECTIVITY_KEYS else analysis_tabs
        if key == RESIDUAL_KEY:
            page: QWidget = _residual_tab_host()
        elif key in PLOT_CARD_SPECS:
            page = _plot_card(canvas, key)
        else:
            page = canvas
        index = target.addTab(page, title)
        target.setTabToolTip(index, f"{title} — {description}")
    return reflectivity_tabs, analysis_tabs, views


def build_scratch_views() -> dict[str, DiagnosticView]:
    global SCRATCH_VIEWS
    if SCRATCH_VIEWS is None:
        SCRATCH_VIEWS = {key: _view(key, qt=False) for key, _title, _description in VIEW_SPECS}
    return dict(SCRATCH_VIEWS)


def release_scratch_views(views: dict[str, DiagnosticView]) -> None:
    for view in views.values():
        if hasattr(view.canvas, "renderer"):
            del view.canvas.renderer
        view.canvas._lastKey = None
    views.clear()


def diagnostic_text(diagnostic: object) -> str:
    code = str(diagnostic.code)
    message = str(diagnostic.message)
    label = DIAGNOSTIC_LABELS.get(code)
    if label is None:
        return f"{code}: {message}"
    return f"{label}（{code}: {message}）"


def candidate_is_inspection_only(candidate: object) -> bool:
    """Report whether a candidate may only be inspected, never compared.

    Three views ask this same question, so it is answered in one place: the
    comparison overlay, the candidate label, and the heatmaps, which would
    otherwise devote a row to a candidate whose objective is not even finite.
    """
    ranking = getattr(candidate, "ranking_objective", None)
    return bool(
        not getattr(candidate, "valid", False)
        or getattr(candidate, "stop_reason", "") == "early_eliminated"
        or not isfinite(float(getattr(candidate, "objective", float("inf"))))
        or (ranking is not None and not isfinite(float(ranking)))
    )


def finish_view(view: DiagnosticView) -> None:
    """Apply the grid, then the font, then queue the redraw.

    Grid first: it can install a minor locator, and the font pass afterwards
    then reaches every tick label that exists by the time it runs.
    """
    apply_axes_grid(view.figure, current_plot_palette())
    apply_figure_font(view.figure)
    view.canvas.draw_idle()


def listed_candidates(result: object | None) -> tuple[object, ...]:
    """结果里的候选，按结果列表自上而下的次序：第 n 个就是列表里的「候选 n」（``candidate_title``）。"""
    if result is None:
        return ()
    best = result.best_candidate
    return _display_order(tuple(result.candidates), None if best is None else best.candidate_id)


def candidate_label(candidate: object, *, selected: bool, ordinal: int) -> str:
    # 按候选在结果列表里的序号称呼（候选 A / B …，见 ``listed_candidates``）：读者在列表里认的是
    # 这个名字，图例写求解器 ID 两处就对不上。ID 仍在列表那一行的悬停里。
    parts = [candidate_title(ordinal), f"J={candidate.objective:g}"]
    if candidate_is_inspection_only(candidate):
        parts.append("仅供检查")
    else:
        parts.append("有效")
    if getattr(candidate, "stop_reason", "") == "early_eliminated":
        parts.append("早期淘汰")
    if selected:
        parts.append("查看中")
    return " · ".join(parts)


def draw_candidate_comparison(
    view: DiagnosticView,
    result: object | None,
    candidate_id: str | None,
) -> None:
    axes = view.axes
    axes.clear()
    palette = current_plot_palette()
    candidates = listed_candidates(result)
    for index, candidate in enumerate(candidates):
        qz = np.asarray(candidate.qz_a_inv, dtype=float)
        model = np.asarray(candidate.model_normalized, dtype=float)
        display = np.where(np.isfinite(model) & (model > 0.0), model, np.nan)
        selected = candidate.candidate_id == candidate_id
        # 颜色跟着候选在列表里的位置走，不跟着选中走：读者认的是「B 是那条橙线」，换一个选中不该
        # 让每条线都换色。选中只加粗、加实。按列表次序画，图例也就自上而下念 A、B、C。
        axes.plot(
            qz,
            display,
            **series_style(index, markers=False),
            linewidth=2.0 if selected else 1.0,
            alpha=1.0 if selected else 0.65,
            label=candidate_label(candidate, selected=selected, ordinal=index),
        )
    if not candidates:
        axes.text(0.5, 0.5, "暂无候选解", ha="center", va="center", transform=axes.transAxes, color=palette.muted)
    elif candidate_id is None:
        axes.text(0.02, 0.02, "尚未选择候选解", transform=axes.transAxes, color=palette.muted)
    axes.set(title="候选解比较", xlabel="qz (Å⁻¹)", ylabel="归一化 R", yscale="log")
    axes.yaxis.set_major_formatter(LogFormatter())
    if candidates:
        axes.legend(fontsize=theme.FONT_PT_SM)
    apply_axes_grid(view.figure, current_plot_palette())
    apply_figure_font(view.figure)
    view.canvas.draw_idle()


def validate_batch_trends(
    dataset_ids: tuple[str, ...],
    thickness_a: tuple[float, ...],
    period_a: tuple[float, ...],
) -> None:
    if len(dataset_ids) < 2:
        raise ValueError("batch trend requires at least two datasets")
    if len({len(dataset_ids), len(thickness_a), len(period_a)}) != 1:
        raise ValueError("batch trend columns must have equal lengths")
    if any(not value.strip() for value in dataset_ids) or len(set(dataset_ids)) != len(dataset_ids):
        raise ValueError("batch trend dataset ids must be nonempty and unique")
    if any(not isfinite(float(value)) for value in thickness_a + period_a):
        raise ValueError("batch trend values must be finite")


def draw_batch_trends(
    view: DiagnosticView,
    trends: tuple[tuple[str, ...], tuple[float, ...], tuple[float, ...]] | None,
) -> None:
    if trends is None:
        draw_empty(view, "批量趋势", "暂无批量趋势；请提供项目级趋势")
        return
    dataset_ids, thickness_a, period_a = trends
    axes = view.axes
    axes.clear()
    positions = tuple(range(len(dataset_ids)))
    axes.plot(positions, np.asarray(thickness_a) / 10.0, "o-", color=theme.DATA_SEQUENCE[0], label="厚度")
    axes.plot(positions, np.asarray(period_a) / 10.0, "s--", color=theme.DATA_SEQUENCE[1], label="周期")
    axes.set_xticks(positions, dataset_ids)
    axes.set(title="批量趋势", xlabel="数据集", ylabel="长度 (nm)")
    axes.legend()
    apply_axes_grid(view.figure, current_plot_palette())
    apply_figure_font(view.figure)
    view.canvas.draw_idle()
