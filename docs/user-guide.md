# XRR Fitter 用户指南

本指南覆盖公共 Python API 与 PySide6 图形工作台。所有集成代码只应通过
`xrr_fitter.api` 调用项目、拟合、批处理和导出能力；`xrr_fitter` 的其他模块是
内部实现，不是受支持的应用边界。

## 1. 坐标、单位和输入

- 输入列 `two_theta_deg` 表示仪器记录的 `2θ`，单位为 degree；物理计算使用
  `θ = two_theta_deg / 2 + import_angle_offset_deg`。
- 长度统一使用 Å，`qz` 使用 `Å⁻¹`，复 X-ray SLD 使用 `Å⁻²`。
- 只有角度从 `2θ` 转成入射角时除以二。原始强度、归一化强度和模型强度
  **never divided by two**。
- 每次导入必须给出显式 `BeamSpec`。单色束使用 `wavelength_a`；混合 Kα
  保存 `wavelength_1_a`、`wavelength_2_a` 和 `intensity_ratio_21`，两条波长
  的材料光学常数和层栈分别展开。

最小导入示例：

```python
from pathlib import Path
import xrr_fitter.api as api

beam = api.BeamSpec(kind="monochromatic", wavelength_a=1.5406)
data = api.import_data(
    Path("sample.xy"),
    beam,
    import_angle_offset_deg=0.0,
    column_mapping=None,
)
```

### 自动导入文件名

自动入口支持两种命名方式。普通文件严格读取文件 stem 的最后一个空格分隔段：

```text
<样品标识> <基底侧膜层>+...+<表面侧膜层>
```

每个 `+` token 都是有限膜层，不包含基底。例如 `P1 Zr.xy` 表示一个 Zr
单层；`S300-1 Si3N4+Si+Zr.xy` 表示从基底侧到表面侧依次为
`Si3N4 / Si / Zr`。内部结构按表面到基底保存，导入只反转一次顺序。数据无法解析或
材料无法建模的文件会单独失败，并显示文件名和恢复动作，不阻塞同批其他文件。

文件名和父文件夹名都解析不出材料段时，文件仍会导入，但不生成结构
（`structure=None`）。这包括写错的材料段：`sample_001.xy`、`P1 Zr+.xy`（空 token）
和 `P1 Foo.xy`（不是化学式）都按无结构导入，不会报导入失败。只要项目里有这样的
数据集，一键拟合的就绪检查就不通过，界面提示“数据集 … 尚未定义结构，请先在左侧
初始化样品结构”。先为它定义结构（左侧“初始化结构”后编辑层栈，或调用
`api.set_structure`），或按上面的格式改名后重新导入。周期多层无法在文件名中声明，
例如 `P1 (Mo+Si)x20.xy` 也按无结构导入；需要在层栈中用“周期结构…”添加周期块。

对于仪器导出的点位文件，也可以把材料堆栈放在父文件夹名中。例如：

```text
S300-1-260424-2 CrSiC+SiCMo+TaN/
└── S300-1-260424-2 W02_exported.xy
```

当文件 stem 以父文件夹的样品标识开头时，导入从父文件夹读取膜层，并把末尾的
`_exported` 技术后缀从数据集名称和 ID 中去掉；上例的名称和 ID 为
`S300-1-260424-2 W02`，内部层序为 `TaN / SiCMo / CrSiC`。`W02` 保留为点位标识，
不会被误识别为材料。

基底默认是 Si。只有最左侧有限膜层恰为 `Si` 时，命名不能唯一确定实际基底，GUI
才会按相同层序组询问一次。确认 Si 基底后，系统在基底与最底层膜之间自动插入
SiO2 自然氧化层；若相邻层已是精确 `SiO2`，则不重复插入。自动氧化层使用
2.20 g/cm3 名义密度、10 Å 初始厚度、2-50 Å 厚度边界，并锁定名义密度。

有已知化学式和名义密度的 token 使用 formula-density 模型。`CrSiC`、`SiCMo`
等未知配比代号使用直接有效 SLD 模型；结果可报告有效 SLD 和波长相关电子密度，
但质量密度显示“配比未知，无法换算”，不会伪造 g/cm3 数值。

`DataColumnMapping` 固定 `two_theta`、`intensity`、可选误差/分辨率列及其语义。
扫描到达探测器零点（2θ≈0）时，导入在临界边以下（qz < 0.015 Å⁻¹，低于任何致密
膜材的全反射边）检查直射束。“先降后升”可能来自零点处的直射束。程序比较带尖峰和
不带尖峰的足迹模型，对搜索过的中心、宽度和拐点作多重检验校正。采用名义 5σ 阈值，
按观测计数估计误差时，显著性仅为近似值。通过检查后再精修宽度。导入的默认拟合
掩码排除直射束仍占计数超过 0.1% 的前几个点。数据本身和有效性
掩码不变。导入预览状态显示“ℹ 已排除直射束”，告警写明排除的点数和 2θ 上限，并随
拟合结果和导出一起保留。被排除的点可以在拟合范围或点掩码中恢复；恢复后结果会另外
注明这些点仍含直射束贡献。直射束一直延伸到上述区域末端、扫描没有到达零点，或数据
没有“先降后升”时，导入不改掩码，只在零点附近有观测时提示检查直射束。这些判断针对
未做足迹校正的原始计数；足迹已校正或模拟的平台曲线若在临界边以下被人为刻出凹陷，
也可能被当成直射束，此时同样按告警恢复即可。足迹满斑角的拟合上界来自几何物理域，
不再由第一个临界边候选限制。

导入会保留原始行、解析状态、重复角合并来源、原始字节 SHA-256、归一化、
`r_floor` 和初始拟合掩码；不会用解析后的文本重新计算“等价”哈希。`r_floor` 取高角最后
20% 有效点相邻差值的稳健噪声的 3 倍。计数很少的尾部有一半以上差值相同，中位偏差为零，
这时改用最小的非零偏差（整数计数即一个计数）；尾部完全没有起伏时用扫描中最弱的正强度，
并在导入告警里写明。

## 2. 项目格式与版本

当前持久格式为：

```text
SCHEMA_VERSION = 5
ALGORITHM_VERSION = "xrr-fit-v2-poisson-22"
```

加载器会拒绝不支持的 schema 或 algorithm version，不静默迁移成当前算法。
版本 `-22` 增加了对背景和层厚强相关时的计数复核，并按参数判断似然比区间是否有效。
估计值、复核状态和置信水平可能变化。原始采集数据不变。
版本 `-21` 修正粗糙度剖面交点和连续支撑范围。计数重估遇到新的粗糙度上限或求解停滞时，
可在原预算内重试。部分单曲线还会按传播到对数强度的计数误差重估，详见第 13 节。
点估计、支撑范围和复核状态可能变化。
版本 `-20` 改进了计数重估时接近零的粗糙度和分辨率求解，并按实际采样角复核满斑角。
点估计、支撑范围和复核状态可能变化。自动复核条件和判读方法见第 13 节。
版本 `-19` 在现有起点和评估预算内复查低频膜厚、零背景附近的收敛和计数重估的分辨率。
当零足迹角仍能解释数据时，稳健对数拟合与联合拟合会将该角度列为不可辨识，
保留其他可辨识参数的不确定度。点估计、复核状态和统计资格可能变化。
版本 `-18` 对未声明测量误差的原始计数增加原生氧化层复核。使用初始区域权重时，
如果各自由粗糙度均有可辨识的协方差、厚度正态近似区间的半宽超过 3 Å，
且计数权重导致的估计位移超过分辨要求，
程序会请求复核，并在剩余预算允许时重估。最优解、复核状态和统计资格可能变化。
版本 `-17` 校正了直射束检测、联合拟合的计数权重和粗糙度边界处理。
`-21` 及更早的工程与检查点请用对应原版本打开。
在新版中请从原始数据重新导入，不要直接改文件里的版本号。
双层膜在原有九个特征起点内增加按各层折射修正的频谱假设。联合精修扫描粗糙度时
固定以 Å 表示的物理值，邻层厚度改变时重新计算允许的比例。自动恢复会报告开始、
逐层扫描和完成事件。
此前版本的两项判断仍适用。一是已判定的系统性残差或残差自相关不再把结果判为不可信，
而是按第 9 节作为可用但相关的原因、用自己的名字列出，多解和聚类支持仍然先判；理想反射率
超过 1 仍判不可信，自动判定仍把这些结果送去复核；残差的中心化幅度不超过 1e-8 时，表面
薄层频谱筛查和残差自相关一样不再报告。二是声明厚度小于拟合范围一个傅里叶分辨间隔
（2π/Δq）的层，只要同一叠层里还有可分辨的自由膜层，就和自动插入的原生氧化层一样在厚度
特征起点里保持声明值，频谱峰交给可分辨的膜层；每个搜索阶段都按声明厚度判断，不按上一阶段
得到的几何判断。
本次不改变 schema=5，也不改模型、积分、默认噪声模式和拟合预算。
项目根保存 `fit_config`、`input_angle_kind="two_theta_deg"`、`batch_mode`、
ordered datasets、sharing rules 和 `ProjectUiState`。`base_directory` 仅在
`load_project()` 后由项目文件所在目录赋值，是 runtime-only 字段，绝不写入
JSON。

每个 `DatasetProject` 至少保存：

- 稳定且唯一的 `dataset_id`；
- 相对或绝对 `source_path` 与原始字节 `source_sha256`；
- 必需的 `BeamSpec`、`DataColumnMapping`、导入角度偏移；
- `fit_mask` 和 `fit_range_two_theta_deg`；
- `StructureSpec` 与完整 `InstrumentSpec`；
- 参数设置、结构证据、尺度先验、氧化层决定；
- 最近有效结果、检查点和项目级 UI candidate selection。

完整 `InstrumentSpec` 包含 `instrument_id`、`footprint_mode`、
`footprint_spill_angle_deg`、可选样品/光束几何尺寸、`background_kind` 和
`resolution_domain`。项目加载时不为缺少的 beam 或 instrument 猜默认值。

测量预设可以保存独立标定的相对分辨率 `σq/q`。导入对话框的仪器高级选项提供
“未标定”“固定标定值”和“标定范围内拟合”：只声明 `relative_sigma` 时固定该值；
同时声明 `relative_sigma_bounds=(lower, upper)` 时，从标定值开始在此范围内拟合。
只给范围时从中点开始。标定范围适用于每个搜索阶段，参数设置不能扩大它；要更换
标定范围，应修改仪器声明。未标定时保持原设置，不填入假定的仪器分辨率。
这些字段仅用于 `resolution_domain="q"`，角域分辨率继续使用既有 `sigma_theta_deg`。

```python
instrument = api.InstrumentSpec(
    relative_sigma=0.004,
    relative_sigma_bounds=(0.002, 0.008),
)
```

上面的数值只是接口示例，应替换成仪器的实际标定结果；预设随项目保存并用于后续导入。

### 创建、保存和加载

```python
from pathlib import Path
import xrr_fitter.api as api

source = Path("sample.xy").resolve()
beam = api.BeamSpec(kind="monochromatic", wavelength_a=1.5406)
instrument = api.InstrumentSpec(footprint_mode="none")

project = api.new_project()
project = api.add_dataset(
    project,
    source,
    instrument,
    display_name="sample",
    beam=beam,
)

air = api.MaterialSpec("Air", None, None, 0.0j)
si = api.MaterialSpec("Si", "Si", 2.329)
film = api.MaterialSpec("SiO2", "SiO2", 2.20)
structure = api.StructureSpec(
    air,
    (api.LayerSpec("film", film, 173.0, roughness_a=3.0),),
    si,
    backing_roughness_a=4.0,
)
dataset_id = project.datasets[0].dataset_id
project = api.set_structure(project, dataset_id, structure)

target = source.parent / "sample.xrrproj.json"
api.save_project(project, target)
loaded = api.load_project(target)
```

保存使用同目录临时文件、写满、`fsync` 和原子替换。写入失败会传播原异常并
清理本次临时文件，不把旧项目伪装成新版本。

### 标准 JSON 与 `null`

项目和 `fit_result.json` 均使用 standards-compliant JSON，编码时
`allow_nan=False`：

- 需要保持数组对齐的非有限数值槽写为 JSON `null`，加载后恢复为只读数组中
  的 `NaN`；
- 只有 `valid=false` 的无效 candidate 非有限 objective，以及没有可选
  candidate 的 stage `best_objective`，允许使用 documented `null` sentinel；
- valid candidate objective、普通必需标量和任意未列出的对象位置不得为
  `null`；
- 禁止写入非标准 `NaN` 或 `Infinity` 文本。

## 3. 源文件校验与失效

公开工作流中的：

```text
api.inspect_sources(project) -> ProjectValidation
```

只观察当前 source/hash，不修改项目。schema/object-graph 校验由项目构造和加载
内部执行，应用代码不应导入其内部实现。source status 精确为：

- `ok`：文件可读且原始字节 SHA-256 与声明一致；
- `missing`：路径不存在；
- `unreadable`：操作系统拒绝读取或发生 I/O 错误；
- `hash_mismatch`：文件可读，但原始字节与声明不同。

相对 source 只在 I/O 时相对 runtime `base_directory` 解析。校验绝不重写
`source_path` 或 expected hash。拟合和导出会在读取前校验，并在解析后再次比较
真实字节哈希，以关闭 validate/read 之间的 TOCTOU 窗口。

`load_project()` 会在恢复 workspace 时重新校验 source，并按 `independent` 或
`joint` 影响范围清除不再可信的派生状态。`save_project()` 在写入前也会重新校验，
不会把已知 stale 的结果持久化。接受当前路径的新字节或重新链接到另一文件必须走
两阶段事务：

```python
validation = api.inspect_sources(project)
if not validation.valid:
    preview = api.preview_source_update(project, dataset_id, Path("replacement.xy"))
    # 在应用中显示 old/new path 与 expected/observed SHA-256，再取得用户确认。
    project = api.accept_source_update(project, preview)
```

- `independent` 模式下，自动 dataset 具有非空 `fit_group_id` 时，只清理变更
  dataset 及共享该组 ID 的 datasets；同一项目中的其他自动组不受影响。组内自动
  状态回到 `PENDING`，但保留 `import_batch_id`、`fit_group_id` 和路由角色。
- `independent` 模式中没有自动组身份时，只清理受影响 dataset 的
  `structure_evidence`、已解析 scale prior、`last_valid_result`、checkpoint 和
  candidate selection。Expert `batch_mode="joint"` 始终清理所有 datasets 的共享
  派生状态，即使这些 rows 仍带有自动组身份。
- structure、mask、instrument、parameter 和 sharing 修改必须调用对应的
  `api.set_*` operation；这些 operation 在同一 immutable transaction 中处理失效。
- `accept_source_update()` 会再次核对 preview 对应的路径和字节。preview 之后发生
  变化会硬失败，不会接受未展示给用户的 source identity。

## 4. 结构证据、尺度先验与氧化层

`api.analyze_structure(project, dataset_id)` 返回观察性的
`structure_evidence`，不会自动附加到项目。它记录数据可支持的结构复杂度、峰位
等 provenance，供调用者决定是否持久化。

`ScalePriorState` 只有三种合法状态：

1. unresolved：`enabled=False, s_hat=None, tau_s_decades=None, reason=None`；
2. inactive：`enabled=False, s_hat=None, tau_s_decades>0, reason=非空`；
3. active：`enabled=True, s_hat>0, tau_s_decades>0, reason=None`。

inactive 表示已明确关闭并保留原因；unresolved 表示尚未由真实 compiled problem
解析。source 失效会回到 unresolved，不能保留旧平台估计。

`api.suggest_oxide_layers(structure)` 返回 immutable `OxideSuggestion`
tuple，不修改输入结构。接受或拒绝另存为 `OxideDecision`，字段为
`base_material`、`oxide_material`、`location`、`accepted` 和
`oxide_table_version`。决定记录 provenance；真正改变 layer structure 仍是单独、
显式的项目编辑事务。

## 5. 参数描述与校验

只从公共 API 获取稳定参数 namespace，并通过 service operation 提交设置：

```python
import xrr_fitter.api as api

definitions = api.describe_parameters(project, dataset_id)
settings = tuple(
    api.ParameterSetting(
        item.name,
        item.initial,
        item.lower,
        item.upper,
        freedom=api.ParameterFreedom.from_locked(item.locked),
    )
    for item in definitions
)
settings = api.validate_parameter_settings(definitions, settings)
project = api.set_parameter_settings(project, dataset_id, settings)
```

名称、单位、bounds、transform、integer/expert flags 和 sharing identity 都是
接口的一部分。未知名称、倒置 bounds 或不兼容设置必须抛错，不能忽略。

## 6. 可复现种子树

当前 `SERVICE_SEED_TREE_VERSION = 1`。服务根为：

```text
SeedSequence(project.master_seed,
             spawn_key=(SERVICE_SEED_TREE_VERSION,)).spawn(3)
```

三个固定分支顺序是 `independent -> joint -> MCMC`：

- independent 先按 sorted dataset ID 派生 dataset root；
- joint 使用单一 joint root；
- MCMC 先按 sorted dataset ID，再按 sorted candidate ID 派生 child seed；
- dataset/candidate 在项目或 UI 中重排不会改变对应稳定 child seed。

每个拟合分支把 child seed 作为运行时 `FitConfig.master_seed`，优化器内部 Stage
B/E 等 generation seeds 再由 `SeedSequence(runtime_master_seed).spawn(count)`
派生。项目持久 master seed 不被替换。

当前 bootstrap/uncertainty 是明确例外：它使用
`SeedSequence([config.master_seed, 0x554E434552544149]).generate_state(...)`
生成独立确定性 seed，不属于上述 MCMC branch，也不能声称 bootstrap 本身通过
`.spawn()` 或已写入 `FitResult.child_seeds`。

还需区分：

- project master seed：项目/拟合服务的持久根；
- optimizer generation seed：某次 Stage B/E 等搜索的 child；
- MCMC seed：选定 dataset/candidate 的 expert sampling branch；
- example generation seed：`EXAMPLE_SEED_TREE_VERSION = 1` 的独立 fixture
  domain，不等于 example project 的 master seed。

## 7. 独立与联合拟合

### 独立拟合

明确选择 `batch_fit_mode="independent"` 时，每个 dataset 独立编译参数、搜索、生成
confidence/uncertainty；一个 dataset 的失败不会伪装成成功，也不会覆盖另一个
dataset 的有效结果。

手动入口的最小示例可以从一个约 `100 Å` 的膜厚初值开始。先在参数表把该层的
`thickness_a` 设为 `100`，确认上下界和锁定状态，再运行 `strategy="local"` 的
精修。局部精修从给定初值出发，在有效边界内可能走得很远，不会自行增加其他起点；需要全局搜索
时必须明确选择 `smart` 或 `global`。结果只有在候选有限、物理约束通过、关键 profile
闭合且没有系统性残差等降级证据时才标为 `可信`。预览曲线、局部中间候选和恢复中的
候选都只能用于复核，不能当作最终发布证据。

### 联合拟合

`batch_mode="joint"` 的手动路径使用显式 `SharingRule`。每条规则至少包含两个
唯一的 `ParameterReference`，成员可以来自同一 dataset 的不同参数；同一 local
parameter 不能进入两条规则。能否实际共享由 joint compile 检查：

- 每个成员必须存在，并且是自由坐标，不能是锁定参数或约束目标；
- category、参数名末段、transform、integer、unit 以及上下界必须一致；
- instrument 类成员还要求完整 `InstrumentSpec` 相同，包括仪器身份和测量语义，
  仅 `instrument_id` 相同不足以通过检查。

因此没有一条笼统禁止 thickness、roughness、scale 或 background 的 family
黑名单；这些参数仍必须满足上述兼容性约束，而非任意两个自由参数都能共享。

调用 `api.validate_sharing_rules(project, rules)` 只校验声明图，不读取源数据，
也不保证成员仍然存在、自由或兼容。通过 `api.set_sharing_rules(project, rules)`
持久化后会使受影响结果失效；启动前仍需由 `api.preflight_fit()` 完成真实 joint
compile。joint 不合法或 resume 失败时不得静默 fallback 到 independent。

自动联合路径的规则生成不同于手动显式共享：按材料名归组自由的 density/实部
SLD；吸收项仅在每个出现位置都有显式释放证据时归组。粗糙度按相同结构路径
可选共享，thickness 与 instrument 参数不会自动共享。因此手动与自动结果或
耗时不能直接当作相同共享约束下的比较。

周期膜不靠文件名或单个频谱峰识别。导入曲线后可在一个测点建好周期模型，再用
`project = api.bind_periodic_template(project, dataset_ids, template)` 将它应用于选定测点。
`template` 可以是已建的 `StructureSpec`，也可以是来源测点 ID。应先核对成员和层序；
绑定会逐点校验，遇到不兼容项则整批拒绝。选择「自动联合」时，20 次重复的 Mo/Si
按一个周期块的两个子层处理，不会产生 40 个独立厚度样本。重复次数、层序或测量条件
不兼容的测点不会强行并入原组。预拟合异常的测点可被隔离，其结果单独判定。

批量模式有三种：

- `independent`：每个 dataset 单独拟合和判定。适合不希望跨曲线共享参数的批次。
- `auto-joint`：只在同一个 `import_batch_id` 内按物理签名分组。签名包含有序膜层、
  已确认基底、测量预设和影响物理模型的结构状态；文件路径、dataset ID、显示名、导入
  顺序和旧结果不会改变分组。单成员组走自动单点，多成员同签名组先做逐点预拟合，再
  进行联合精修。
- `custom-joint`：按显式 `SharingRule` 联合，至少需要两个 dataset 和一组可编译的
  共享规则。规则必须通过 joint compile；缺少成员、锁定参数、参数不兼容或只提供一条
  曲线时，前置检查拒绝启动。

自动联合的统计只包括同一 `fit_group_id` 中状态为 `PASSED` 且
`statistics_member=true` 的结果，并按相同 layer index/material 分开统计。报告显示
每组逐点结果、厚度均值、总体标准差、CV 和相对极差；`REVIEW`、`FAILED`、预拟合中和
被排除的点不进入统计。周期结构额外显示周期块的重复次数和适用的漂移结果；统计仍按
同一组、同一基础层路径计数，不把周期重复次数误当作独立 dataset 数量。

### 单 dataset 与 joint objective

对 dataset `d`：

```text
Delta_di = log10(Rmodel_di + Rfloor_d) - log10(Robs_di + Rfloor_d)
L_C(Delta) = 2 C^2 (sqrt(1 + (Delta/C)^2) - 1)
z_d = (log10(S_d) - log10(S_hat_d)) / tau_S,d       # only when active
J_d = (sum_i w_di^2 L_C(Delta_di) + z_d^2) / N_d
```

scale prior inactive 时省略 `z_d^2`。region weight 位于 robust argument 外，
因此所有数据点共享一个物理 saturation threshold `C`。

对 `K` 个 datasets：

```text
J_joint = (1/K) sum_d J_d
alpha_d = N_total / (K N_d)
```

joint local solver 保持 residual row 为未缩放的 `Delta_di`，外部 row weight 为
`sqrt(alpha_d) * w_di`。不能先缩放 Delta、把 `alpha_d` 放进 soft-L1 argument，
或继续使用一个 global `f_scale`；这些形式会改变 saturation threshold，不等价。

## 8. 进度、取消、检查点和恢复

同步拟合接收显式 progress 与 checkpoint callback：

```python
progress = []
checkpoints = []
fit_output = api.fit_project(
    project,
    progress_callback=progress.append,
    checkpoint_callback=checkpoints.append,
)
```

`FitProgress` 记录 `dataset_id`、stage、completed/total、当前 best objective 和
message。checkpoint callback 收到 immutable whole-project snapshot；它也可用于
同步事务回滚，因此是否可恢复取决于该项目中实际存在的 checkpoint，而不是是否收到过
名为 `checkpoint` 的事件。保存检查点后再调用用户 callback 的路径中，callback 失败
不会抹掉已保存的恢复证据，而会产生显式 `checkpoint_failed` 不可信结果。

需要协作取消或独立进程隔离时，使用 `api.start_fit_job(project,
checkpoint_path=None)`。调用方轮询 `OperationJob.poll()` 的有序 `OperationEvent`，
通过 `cancel()` 请求协作取消；超时后才可显式 `force_stop()`，并最终调用 `close()`
回收进程和队列。GUI 使用的也是这条公共边界，不在界面线程执行 optimizer。

取消或拟合失败：

- 以返回的 `updated_project` 为准，不把失败事件当作有效结果发布；
- 显式自动 joint 取消会回滚到事务开始的项目；显式自动 joint 失败会清除整组可发布结果与
  checkpoint，不能用某个成员的旧结果冒充本次联合成功；
- 返回显式 cancelled/untrusted/warnings，而不是 clean-fit 假成功；
- independent 会在完成当前边界后停止准备后续 dataset；
- joint checkpoint 必须在所有 datasets 间保持同一 stage、candidate graph、seed
  ledger 和 layout identity。

GUI 的阶段事件最高显示 99%，因为一次预拟合的 `finalizing` 后仍可能继续恢复或联合
精修。只有本次成员全部发布有效结果后才显示 100%；这表示计算与发布完成，不表示
科学结果“可信”。全部失败、部分成功、需复核及原始原因显示在主画布提示区，切换到
结果页或引导模式不会把这条提示藏进控制卡。仍在计算时不将过期 ETA 显示为剩余 0 秒。

恢复会精确核对 data hash、structure、instrument、parameter settings、config、
stage graph、candidate order、seed ledger 和 joint layout fingerprints。任何不匹配
都会显式拒绝，并保留 previous result/checkpoint；不会在背后重新开始一次“干净”
拟合。

`run_mcmc()` 只接受当前 source、parameter definitions 与有效 candidate 完全一致
的项目。同步调用成功时只为选定结果附加新的 MCMC report；需要取消时使用
`start_mcmc_job()` 并通过同一 `OperationJob` 协议处理事件。取消或失败不会修改输入
项目和 source bytes。

## 9. Confidence 与不确定度

持久 confidence labels 为：

- `不可信`：无有效解、候选非有限/物理违规、最佳簇支持不足、bootstrap 失败率
  超过 20%，或运行/检查点失败；
- `多解`：存在目标值近等价且物理上分离的 candidate clusters，profile path
  无法合并，或关键 thickness/period profile 双侧开放；
- `可用但相关`：没有触发多解，但存在 boundary hit、强相关、开放 profile、
  systematic residual/ACF、Nevot-Croce 适用性告警、Gauss-Hermite 积分在 65 点上限未收敛，
  或最佳簇支持较弱；残差类原因按自己的名字列出，不算参数相关；
- `可信`：给定当前 structure model 与数据范围，多个标准 seeds 汇聚且关键
  profiles 闭合，没有上述降级证据。

`可信` 不表示材料顺序已被实验唯一证明。报告应联合解释：

- profile likelihood 的 values/objectives 和两侧 closed/open；
- bootstrap intervals 与 failure rate；
- correlation matrix、strong correlation 和 boundary hits；
- unweighted log residual、weighted residual 与 residual ACF；
- structured physics diagnostics；
- 可选 expert MCMC 的 acceptance fraction、split-Rhat、ESS 和 boundary hits。

MCMC 输出固定标为“目标函数伪后验”，不是有已知计数似然时的严格贝叶斯覆盖；
一键 `fit_automatically()` 和手动 `fit_project()` 均不自动运行 MCMC。

## 10. Example projects

仓库提供两套未拟合、可整体搬迁的输入：

```text
examples/single-layer.xy
examples/single-layer.xrrproj.json
examples/mo-si-periodic.xy
examples/mo-si-periodic.xrrproj.json
```

- single layer：1200 点、`2θ=[0.08, 8.0]`、173 Å SiO2 film；
- Mo/Si：1800 点、`2θ=[0.08, 12.0]`、20 repeats；
- project 只保存 `.xy` basename，没有 candidate、fit result、checkpoint 或预埋
  recovery answer。

四个文件是受版本控制和发行身份校验约束的 canonical input。仓库维护者可通过
`xrr_fitter.io.examples.write_examples()` 在受控目标目录重建它们；该内部 writer
不是应用集成 API。使用任一 example 的公共 API workflow：

```python
from pathlib import Path
import xrr_fitter.api as api

path = Path("examples/single-layer.xrrproj.json")
project = api.load_project(path)
validation = api.inspect_sources(project)
if not validation.valid:
    raise RuntimeError(
        tuple(item.message for item in validation.datasets if item.status.value != "ok")
    )

for dataset in project.datasets:
    definitions = api.describe_parameters(project, dataset.dataset_id)
    settings = tuple(
        api.ParameterSetting(
            item.name,
            item.initial,
            item.lower,
            item.upper,
            freedom=api.ParameterFreedom.from_locked(item.locked),
        )
        for item in definitions
    )
    settings = api.validate_parameter_settings(definitions, settings)
    project = api.set_parameter_settings(project, dataset.dataset_id, settings)

readiness = api.preflight_fit(project)
if not readiness.ready:
    raise RuntimeError(readiness.message)

fit_output = api.fit_project(project)
if fit_output.cancelled:
    raise RuntimeError(fit_output.warnings)

updated = fit_output.updated_project
for dataset in fit_output.updated_project.datasets:
    result = dataset.last_valid_result
    candidate = None if result is None else result.best_candidate
    if candidate is None:
        raise RuntimeError(f"no valid result: {dataset.dataset_id}")
    updated = api.select_candidate(
        updated,
        dataset.dataset_id,
        candidate.candidate_id,
    )

api.save_project(updated, path.with_name("single-layer-fitted.xrrproj.json"))
manifest = api.export_result(
    updated,
    Path("exports"),
    formats=(*api.DEFAULT_FORMATS, api.ExportFormat.ORT),
)
print(manifest.run_directory)
```

上述手动流程发布拟合结果，不改变自动质量状态。需要检查一键质量判定及均匀性统计时，
将拟合调用改为 `api.fit_automatically(project)`；该流程发布 `PASSED` 或 `REVIEW` 状态。

把四个 example 文件一起复制到另一目录后，JSON 无需编辑；`load_project()` 会把
新目录设为 runtime `base_directory`，source status 仍应为 `ok`。

### 12 文件批量示例

例如一次导入 `sample_01.xy` 到 `sample_12.xy` 共 12 个文件，并为它们保存同一
`import_batch_id`。选择 `--batch-fit independent` 时会得到 12 条独立拟合记录，
统计不跨文件共享。选择 `--batch-fit auto-joint` 时，程序先按物理签名拆成若干组：
同签名且只有一个文件的组走自动单点，同签名有两个或更多文件的组先逐点预拟合，再做
联合精修；不同膜层、基底或测量预设的文件不会因为同批导入而被合并。选择
`--batch-fit custom-joint` 时，必须明确列出至少两个文件对应的共享参数规则，不能
用“12 个文件”本身代替共享声明。

每个文件仍有自己的候选、置信度和状态。只有 `PASSED` 且标为统计成员的同组结果参与
均值、总体标准差、CV 和相对极差；预拟合、`REVIEW`、`FAILED` 和未纳入统计的文件会
显示在结果中，但不会进入总体统计。周期膜会在结果中报告周期块、重复次数和周期漂移
参数，周期重复次数不会被计作额外文件。

## 11. 导出文件和语义

`api.export_result(result, output_dir, *, formats=api.DEFAULT_FORMATS)` 接受 fitted `XrrProject` 或
`ProjectFitResult`；后者先归一为 `updated_project`，持久
`dataset.last_valid_result` 是 artifact source of truth。导出先完成 schema、
result、source/TOCTOU 和 selected candidate preflight，才分配输出目录。

`formats` 是 `api.ExportFormat` 的集合，成员为 `xlsx` / `json` / `png` / `ort` / `csv` /
`svg`；`api.DEFAULT_FORMATS` 即 `(XLSX, JSON, PNG)`。空集合和拼错的格式名当场报
`ValueError`，不会静默发一棵少产物的树。给定顺序和重复项都不进产物：产物按路径排序。

每个 dataset 在默认集合下始终输出（`run_log.txt` 与格式选择无关，任何集合都关不掉它）：

```text
fit_result.xlsx
fit_result.json
fit_overview.png
sld_profile.png
residuals.png
run_log.txt
```

`formats` 里加入 `api.ExportFormat.ORT`（CLI 对应 `--ort`）时，每个 dataset 还会额外输出
ORSO `fit_result.ort`；同理 `CSV` 追加 `parameters.csv`，`SVG` 追加矢量
`sld_profile.svg`。只给默认集合时产物集合与这三种格式尚未存在时逐位一致。

`fit_result.xlsx` sheets 固定为：

```text
Parameters, Candidates, RawData, ModelResiduals,
Correlation, Profiles, RunInfo
```

Root 总有 `compatibility_summary.xlsx`。多 dataset 另有
`batch_summary.xlsx` 和 `parameter_trends.png`；单 dataset 不伪造 batch 文件。

兼容汇总的语义：

- `two_theta_deg`、`intensity_raw`、`intensity_normalized` 逐行保持 source data；
- `qz_a_inv` 和 `model_normalized` 使用 selected candidate 的 fitted-offset
  reporting grid；
- fit mask 显式保存，raw 与 normalized intensity 不混淆；
- `.thickness_a`、`.roughness_a`、`.microslab_max_a` 参数保留 Å，同时仅以
  `value_nm = value / 10` 增加 nm 兼容列；
- intensity/model values 永远不除以二。

`fit_result.json` 包含完整 persisted project、source/beam/instrument、raw data
provenance、model/residual arrays、所有 candidates、convergence、scale prior、
structure evidence、oxide decisions、confidence/warnings、版本和 seed identity。
`run_log.txt` 记录 stages、seeds、warnings、停止原因和 structured diagnostics。

导出先在 output root 下的 private `.partial-*` sibling 完整写文件，验证每个
manifest path 位于 run tree 且非空，`fsync` 文件/目录，再以同 filesystem 的
exclusive rename 一次发布 `<UTC timestamp>-<8hex>` 目录。已有 run 不覆盖；任意
异常只删除本次 owned partial tree 并原样传播。

## 12. 公共 API

唯一受支持的导入方式是：

```python
import xrr_fitter.api as api
```

R23 的公共 operation 按职责分组如下；完整类型和值对象集合由 `api.__all__` 固定，
包根 `xrr_fitter` 不做 re-export：

```text
new_project()
load_project(path)
save_project(project, path)
inspect_sources(project)
select_active_dataset(project, dataset_id)
select_candidate(project, dataset_id, candidate_id)
set_batch_mode(project, mode)
set_expert_mode(project, enabled)
set_workspace_state(project, state)
clear_fit_results(project, dataset_ids)

import_data(path, beam, import_angle_offset_deg, column_mapping)
add_dataset(project, source_path, instrument, display_name, column_mapping,
            import_angle_offset_deg, beam)
preview_import_batch(paths, preset, import_batch_id)
import_dataset_batch(project, preview, substrate_choices, column_mappings)
remove_dataset(project, dataset_id)
set_fit_mask(project, dataset_id, mask)
set_instrument(project, dataset_id, instrument)
preview_source_update(project, dataset_id, new_path)
accept_source_update(project, preview)

set_structure(project, dataset_id, structure)
describe_parameters(project, dataset_id)
analyze_structure(project, dataset_id)
validate_parameter_settings(definitions, settings)
set_parameter_settings(project, dataset_id, settings)
validate_structure(structure, beam)
validate_sharing_rules(project, rules)
set_sharing_rules(project, rules)
suggest_oxide_layers(structure)
accept_oxide_suggestion(project, dataset_id, suggestion)
record_oxide_decision(project, dataset_id, decision)

preflight_fit(project)
preflight_automatic_fit(project, import_batch_id)
fit_project(project, progress_callback, checkpoint_callback, *, strategy=None,
            batch_fit_mode=None, history_read=True, history_write=True)
fit_automatically(project, import_batch_id, progress_callback, checkpoint_callback,
                  *, strategy=None, batch_fit_mode=None,
                  history_read=True, history_write=True)
run_mcmc(project, dataset_id, candidate_id, config, progress_callback)
start_fit_job(project, checkpoint_path, *, strategy=None, batch_fit_mode=None,
              history_read=True, history_write=True)
start_automatic_fit_job(project, import_batch_id, checkpoint_path, *, strategy=None,
                        batch_fit_mode=None, history_read=True, history_write=True)
start_mcmc_job(project, dataset_id, candidate_id, config)
summarize_automatic_results(project, import_batch_id)
export_result(result, output_dir, *, formats=DEFAULT_FORMATS)
```

`strategy` 可选 `local`、`smart`、`global`；`batch_fit_mode` 可选
`independent`、`auto-joint`、`custom-joint`。新 GUI 工程保存
`strategy_defaults="v1"`，手动默认 `local`、自动默认 `smart`，并默认
`batch_fit_mode="independent"`。旧工程的 `None` 配置保持原有全局策略和启动路由，
不会因为打开新版 GUI 而改写成新选择。预检和后台入口只有在调用方真正给出选择时才接收
对应参数。

历史初值只在调用方显式提供 `XRR_HISTORY_DIR` 时读写。应把它指向一次性临时目录，
例如 `XRR_HISTORY_DIR="$(mktemp -d)"`；软件不会启用或创建任何本机默认历史目录。
同步 `fit_project()` 和 `fit_automatically()` 均支持 `history_read` 与
`history_write`，可以分别关闭读取或写入。历史只补允许优化且来源为默认值的结构参数，
不会覆盖手填值、固定项、表达式或来源不明的旧初值。先在本次数据、掩码和权重下比较
补值与原声明，平分保留声明。显式 `global` 保留原全局搜索。独立批次可使用同结构的
合格首片；联合记录按组校验并重新评分，不能把未通过的联合成员拆成合格单片。
后台作业也接受这两个开关。调用方接收最终结果后、关闭作业前调用
`result = job.accept_fit_result(event.fit_result)` 确认留档，可从 `result.warnings`
查看写入错误。直接关闭、取消或异常退出均不会发布。GUI 在工程接纳最终结果后自动确认。
拟合卡中「自动查找」和「自动留档」只控制本次打开的项目。可从「历史」查看、排除或
确认删除记录。两项都关闭即可让本次拟合不读写历史。合格联合记录可跨批参考，但自动
组队只使用本次范围内同一导入批次的兼容测点。恢复检查点时用冻结的起点、分组及种子，
不因历史记录新增或删除而重新选值。

使用新策略或批量方式的结果可在工程的 `FitResult.execution`、JSON 的
`run_info.fit_execution`、CSV、ORT、工作簿、运行清单和日志中核对。实际执行阶段按进度记录，
与最终候选保留的阶段摘要分开；未执行的跳过阶段不计入。采用历史补值时只记录匿名
来源 ID 和本次采用的初值，不导出历史库目录。旧工程没有执行记录时不会补造。

### 回到原搜索路径

升级前先另存工程，保留一份未经新版保存的原件。用副本核对文件范围、批量方式、共享
约束、种子和边界，撤销不需要的临时窄窗；选择「深度全局」，关闭「自动查找」和
「自动留档」。命令行为 `xrr-fitter-cli fit <副本> --strategy global --no-history-read --no-history-write`。
要回到串行求解，把副本的 `fit_config.local_workers` 设为 `1`。不要继续不同设置下的
检查点；选择重新开始，并在结果中核对实际阶段。快速卷积仅用于离线实验，生产路径仍用
精确积分。以上设置不会删除历史。要恢复旧版实现，请用已验证的旧版构建打开升级前的
原件，另存结果；不要让旧版覆盖新版工程，也不要假定它能读取新增字段。

`OperationJob` 提供只读 `pid`/`is_running` 以及 `poll()`、`cancel()`、
`force_stop()`、`close()`。调用者应显式处理异常、`ProjectValidation`、`FitReadiness`、
cancelled/untrusted result、`OperationError` 和 export 错误。服务不提供吞异常、
静默 fallback 或“部分成功即成功”的替代合同。

## 13. PySide6 图形工作台

启动桌面程序：

```bash
python -m xrr_fitter
# 安装 wheel 后也可使用：
xrr-fitter
```

主窗口设置的最小尺寸为 `1272×693`。启动后进入三栏主页：左侧为数据集与分析管线，
中部为结构、曲线和诊断画布，右侧检查器随分析步骤显示相关控件。通过「视图 ▸ 引导模式」
可打开**可选的只读引导**，四步分别说明导入、结构、拟合和结果；空项目也可浏览全部
步骤。引导不会导入数据、修改结构或启动拟合；完成或跳过后返回主页。顶栏的
「引导 / 专家」只切换界面；右侧参数区或「视图」菜单中的「显示高级选项」是独立的
项目开关，不会因结束引导而自动开启。

主页三栏不是可浮动的停靠面板，不能逐项隐藏或重排。画布内的垂直分隔区域可调整；
项目保存布局尺寸、图形视图和高级选项状态。「视图 ▸ 重置面板布局」恢复默认尺寸。

项目命令、导入、结构、图形交互、参数、拟合、候选、保存和导出均可通过键盘
聚焦；置信度同时使用文字和视觉标记，不以颜色作为唯一信息。诊断图的背景与文字
跟随系统浅色/暗色外观，数据曲线使用色盲安全配色。数值框和下拉框只有点进去（或用
Tab 聚焦）后才响应滚轮；未聚焦时滚轮滚动外层面板，不会改动其中的值。

### 13.1 普通一键流程

1. 先按“样品标识 + 空格 + 基底侧到表面侧膜层”命名文件，例如单层
   `P1 Zr.xy`；仪器导出数据也可按“材料堆栈文件夹 / 样品标识 + 点位_exported.xy”
   组织。选择“导入文件”或“导入文件夹”；文件夹模式可显式启用递归。
2. 项目首次自动导入时，导入框不预选光路，必须显式选择“单色”或“混合 Kα”并
   保存测量预设。后续批次复用项目中的预设；只有开启“显示高级选项”后选择“更换测量
   预设”才再次询问。额外列只有在“高级列映射”中声明后才解释。
3. 解析失败只进入导入失败表，表中同时显示文件名、问题和恢复操作；其他有效文件
   仍会提交。只有最左侧有限膜层是 `Si` 的结构组会弹出一次实际基底输入框，且不
   预填猜测值。
4. 有效 dataset 导入后保持 `PENDING`，工作台不会自动启动拟合。先检查或修改膜层、
   基底、自动 SiO2 和参数；在默认的「独立」批量模式且未开启高级选项时，点击顶栏
   “一键拟合”或控制区“自动拟合”，逐条独立拟合项目中可运行的自动数据集。选择
   「自动联合」时，以 `import_batch_id` 为边界：单成员组走单样品路径，
   同批同签名多点先并行预拟合，再联合精修。预拟合只有未通过阻断判定时才隔离重拟合，
   只有提示项的点照常进入联合精修和统计；不同曲线的目标值不互相比较。
5. 进度显示 dataset、stage、完成数和 best objective。worker 的部分快照会立即更新
   曲线；GUI 线程不执行 optimizer。点击“取消”只请求协作取消，已发布 checkpoint
   保留；关闭窗口超时后必须再次确认才强制终止进程。
6. 结果区按稳定 dataset 顺序显示逐点逐层结果和自动状态；合格多点组另显示厚度
   均值、总体标准差、CV 和相对极差。未知配比层显示有效 SLD/电子密度，但不显示
   虚假的质量密度。
7. “保存”写入项目、active dataset、候选 ID、expert mode、布局尺寸和图形
   tab。自动拟合不会导出；高级参数、控制区手动“开始拟合”及 MCMC 入口由
   “显示高级选项”开放，而结果导出在任一模式下均需显式执行。

### 13.2 自动路由、状态与 checkpoint

- 自动路由只在同一个 `import_batch_id` 内比较物理签名。签名包含有序膜层、确认后
  的基底、测量预设和影响物理模型的结构状态，不包含 source path、dataset ID、
  display name、厚度值、粗糙度值、导入顺序或旧拟合结果。
- 签名组只有一个 dataset 时角色为 `SINGLE`；同批同签名组有多个 datasets 时角色为
  `JOINT`。同一次选择中的不同签名拆成独立组，不会仅因同时导入而错误共享参数。
- `PENDING` 表示已导入或失效后等待自动拟合；`REFINING` 表示已路由并正在预拟合或
  联合精修；`PASSED` 表示候选通过自动质量门槛；`REVIEW` 表示保留了候选但证据要求
  人工复核；`FAILED` 表示没有可发布候选或准备/运行失败。`reason` 保存复核或失败
  原因。
- `statistics_member=true` 只允许出现在 `PASSED` 数据集上。均匀性只统计同一
  `fit_group_id`、相同 layer index/material 且明确属于统计总体的行；`REVIEW`、
  `FAILED` 和尚在 `REFINING` 的行不进入统计。
- 对采用稳健对数目标、原始观测为未合并非负整数的独立拟合与联合预拟合，软件在
  其他质量检查通过后还会检查参数对计数权重的敏感度。若一阶估计的偏移同时超过
  协方差标准差的 1.96 倍和精度目标（厚度为 1 Å 与 2% 的较大者，角度为 0.003°），
  该解对权重敏感。计算偏移时限制每个自由变量在物理范围内。
- 自动单条拟合和批量预拟合若对计数权重敏感，或粗糙度受到相邻层厚度限制，且没有其他阻断证据，
  程序可用各起点剩余的局部预算重拟合一次。仅适用于未合并、没有强度标准差列、
  可按归一化系数还原的原始非负整数观测。程序用相邻拟合点估计计数精度，保留
  `robust_log`，改变各点权重，在警告中注明，重新计算候选评分、区间和质量判定。
  两套权重下的目标值不能直接比较。已有检查点会按优化记录恢复相同权重。
  仍需复核的结果不进入统计。请核对仪器零点、原始计数和拟合区间。
  联合精修保留各成员的预拟合权重。该方法不保证真值在报告区间内。
  联合报告不使用单条曲线的偏移量判断共享参数。
- 单曲线拟合在初始区域权重下通过检查后，若自由粗糙度的损失支撑范围宽于 3 Å（点值容差的两倍），
  程序也可在上述计数条件和剩余预算内重估。若任一自由粗糙度与背景强相关，
  则跳过这项额外重估，保留原有的计数敏感度和边界检查。
  联合预拟合不会仅因单条曲线的支撑范围较宽而改变权重。若自由预拟合已判为多解或计数诊断失败，
  即使锁定材料后的独立重试收敛，仍须复核。
- 若单曲线在原区域权重下仅因自由层厚度或密度的不确定度未解决而需复核，
  且自由粗糙度触及零边界、损失支撑从零延伸超过 3 Å、上端由实测的损失交点确定，
  程序可用邻点计数传播到对数强度的标准差倒数调整权重。所有邻点估计须为正，
  且传播后的标准差均不超过稳健损失转折值。重估后重新执行全部质量检查。
  若数据仍无法分辨界面，请结合支撑范围解读，不能将零点估计视为理想光滑界面的证据。
- 若单曲线已通过检查，但自由层厚与背景强相关，且包含拟合值的双侧连续损失支撑宽于 6 Å，
  两侧均有测得的交点，同时满足上面的零粗糙度和计数条件，程序也会在剩余预算内复核一次。
  已通过的联合预拟合不触发此项。
- 不确定度面板显示最低点所在的连续支撑范围。若范围同时包含零和非零粗糙度，界面会提示两者都能解释数据。
  Excel 的 `Profiles` 表保留绝对阈值 `objective_threshold` 及两端 `support_lower`、`support_upper`。
  对不可辨识的参数、未闭合或分成多段的剖面，程序会说明无法给出双侧置信水平的原因。
  稳健对数拟合的损失支撑范围只能用于探索。
- 计数重估时，若下界为零的自由粗糙度起点紧贴上限且至少还可求值四次，先用至多一半预算（向上取整）
  在平方宽度坐标中求解。若用完这部分次数仍未收敛，再从同一起点以原单位坐标重试。
  起点在上限以内时也预留预算。若探测窄界面后新触及上限，或首段预算耗尽，
  再从原起点用反射信赖域法重试。采用有效目标值较低的解并保留其停止原因，所有求解与探测共用原预算。
- 自动拟合优先复核结构参数。有空余名额时，稳健对数拟合会围绕首个有效入射角和拟合值
  加密扫描满斑角，并考虑掩膜和角度偏移。联合拟合只用该参数所属的数据集确定采样位置。
  若其他参数的求解未收敛，程序不会用该点确定区间边界。上侧未闭合，或下侧既未闭合
  也未到达物理零点时，剖面区间标为不可用。
- 四个剖面名额用完时，符合条件的独立结果可单列 `flat_footprint_at_fixed_parameters`。
  在其他参数固定的条件下，零至首个有效入射角的模型响应相同。该范围仅说明这些角度无法区分，
  上端由采样位置决定，实际满斑角仍可能更大。损失支撑范围没有经过 95% 置信水平校准。
- worker 发布 checkpoint 时，工作台先接收包含 checkpoint 的 immutable project
  snapshot，再刷新内存状态；若调用方给出 checkpoint path，则子进程先通过
  `save_project()` 原子保存，再发布事件。保存过的兼容 checkpoint 会按 stage、
  candidate graph、seed ledger、data hash、structure、instrument、parameters 和
  config 校验后恢复，身份不匹配会明确拒绝。
- `independent` 自动项目中的 source、mask、structure、instrument 或参数变化只让
  对应自动组失效：清理变更 dataset 及共享其非空 `fit_group_id` 的成员，保留其他
  自动组。Expert `batch_mode="joint"` 项目始终沿用全项目失效规则。

### 13.3 Source hash 警告

打开项目时会重新计算原始字节 SHA-256。`missing`、`unreadable` 或
`hash_mismatch` 会持续显示 dataset、expected hash 和 actual hash（若可得），
清除 stale result/checkpoint，并阻止拟合和导出。工作台不会静默接受新字节。

- “重新加载数据源”表示明确接受声明路径当前字节，并更新 expected hash；
- “重新链接数据源”表示选择另一文件，再明确接受其路径和 hash；
- 两种操作都会清除依赖旧数据的结构证据、scale-prior 状态、结果和 checkpoint。
- 确认框显示 old/new path 与 SHA-256；确认后的 hash 与实际提交字节绑定。preview
  或 commit 失败会保留完整旧 workspace，并显示异常类型、原始消息和恢复动作。
- 新 source 不再兼容的 parameter settings 会被过滤，并在成功后列出具体名称，
  不会静默丢弃。

### 13.4 高级选项与候选状态

在右侧参数区勾选“显示高级选项”，或使用「视图 ▸ 显示高级选项」。这个项目级
`expert_mode` 与顶栏「引导 / 专家」界面切换彼此独立。开启后显示完整
bounds/lock/sharing、背景模型 `constant|linear|powerlaw`、分辨率域 `q|theta`、
scale weak prior。顶栏和拟合控制区的批量方式与搜索策略分别保存：

- 「独立」逐条拟合。所有数据集都属于自动导入角色且未开启高级选项时，“一键拟合”
  使用自动入口；开启高级选项后可按参数表手动启动，也可单独选择自动入口。
- 「自动联合」始终使用自动入口。无可用自动成员时由预检说明原因，不改走手动路线。
- 「自定义联合」使用参数表和共享编辑区，要求至少两个数据集，并在运行前声明能通过
  编译的跨数据集 `SharingRule`。切换方式及由此产生的布局变化可以一起撤销。

旧工程未指定批量方式时沿用原路由：原「独立」布局下的自动入口仍按批次和物理签名
分组，原「联合」保留已有共享规则。要让同批曲线各自独立求解，请明确选择「独立」。

点「预检」可查看本次范围、可运行和排除的文件、预计分组、共享与独立参数、声明起点和
求值预算，预检本身不查库。参数表中的「临时窄窗」先显示与现有边界的交集，确认后才
应用。它改变确定性求解范围，和 MCMC 先验是两件事。手动精修需要复核时，可以「调整参数」、
「尝试多个初值」或「扩大搜索」。多初值只复核一次，不会自行进入全局；扩大搜索时可选择
还原临时窄窗或保留现有边界。已有检查点时可按原设置继续、按新设置重跑或取消切换。

profile likelihood 证据位于结果不确定度区；开启高级选项还会显示中央下方的
SLD 深度剖面窗格（与反射率图上下并置，可用分隔条调整高度）。选择具有当前
candidate-owned uncertainty evidence 的有效候选后，结果区显示“不确定度分析…”
入口，点击后在独立窗口中配置并启动 MCMC。导出不属于自动完成条件；拟合结束并
选择有效候选后，使用工具栏“导出结果”、文件菜单“导出结果”或 `Ctrl+Shift+E`
显式创建新 run 目录。

普通流程不要求开启高级选项。修改参数、仪器模型、共享或项目级 scale prior
会按影响范围清除旧结果；不会以 fallback 继续使用不兼容状态。切换噪声模式或批量
模式会清除全部数据集的结果与检查点，已有结果时先确认；其余会清除结果的编辑在状态栏
写明清除了几个数据集，可用「编辑 ▸ 撤销」恢复。

未开启高级选项时隐藏 expert-only optimizer rows、背景/分辨率、MCMC 入口和 SLD 深度剖面
窗格，但不删除其持久状态；重新开启后会恢复相同控件、canvas 和可用
选择。诊断 tab 本身不再受模式影响，因此已保存的 tab 选择在两种模式下都能恢复。

- `invalid` candidate 表示物理/数值校验失败，不可持久化、导出或运行 MCMC；仍保留
  在列表中作为失败证据。
- `archived/早期淘汰` candidate 曾参与搜索但已被阶段淘汰，只能检查；选择它作为
  持久 candidate 前必须额外确认，且它不能替代自动推荐或 confidence。
- 普通 valid candidate 可被选择用于图形、参数、保存和导出；导出始终核对持久的
  selected candidate ID，而不是假定 `best_index`。

MCMC 只对当前有效候选运行，使用与自动拟合同一个 spawn controller。完成后只
附加 candidate-owned report，自动 confidence 保持不变；取消则恢复运行前项目。

### 13.5 项目命令与快捷键

- “新建”“打开”、关闭窗口和退出程序（macOS 的 ⌘Q 与 Dock「退出」）遇到 dirty
  project 时都先问「保存 / 不保存 / 取消」。「保存」走普通保存，未命名项目先选文件，
  取消选文件等于取消；选「取消」时当前 workspace 与自动保存草稿都不变。拟合等后台
  计算运行中关闭或退出，会先确认是否停止。撤销回到上次保存的状态时不再算作未保存。
- “另存为”会以新项目目录重新计算相对 source 声明，同时证明解析后的 source
  identity 未变化。保存、rebasing、UI 投影或 I/O 任一步失败都会恢复旧 project、
  result projection、validation、路径和 dirty 状态。
- `Open`：平台 `StandardKey.Open`；`Save`：`StandardKey.Save`；`Save As`：
  `StandardKey.SaveAs`。
- 导出：`Ctrl+Shift+E`；一键拟合：`Ctrl+Return`；取消：`Escape`。
- DataPanel 获得焦点时，导入文件为 `Ctrl+I`，导入文件夹为 `Ctrl+Shift+I`；这两个
  shortcut 只作用于 DataPanel 及其子控件，不抢占其他文本编辑器。
- 拟合运行时 `Escape` 只路由到 cooperative cancel；空闲时 plot 内的 `Escape`
  取消未完成的 range/mask interaction，不存在双重触发。

### 13.6 故障定位

- “数据不足”：检查 validation mask、拟合范围和排除点，不能强制启用校验失败点。
- “源文件已变化”：比较界面显示的 expected/actual SHA-256，再决定 reload/relink。
- “厚度参数预期不可辨识”：减少结构自由度或扩展有效 q 范围；警告不是成功证据。
- “联合拟合未就绪”：至少准备两个 source-valid datasets，逐项检查 structure、
  `instrument_id`、resolution/footprint domain 和 sharing member identity。
- “参数设置不兼容”：根据 readiness 中的 dataset/parameter 名称修正 bounds、lock、
  integer value 或 sharing；不要通过切换模式规避校验。
- stage 长时间不前进：记录界面中的 dataset、stage、completed/total、best objective
  和 checkpoint 状态；先用“取消拟合”请求协作停止。关闭窗口的 5 秒 deadline 到期
  后，只有明确确认才会进入 TERM -> KILL -> asynchronous reap。
- “checkpoint 不兼容”：核对 source hash、结构、instrument、parameter settings、
  fit config、candidate order 和 seed identity；保留旧结果，重新拟合生成新 checkpoint。
- worker technical failure：保留完整异常类型/消息和最近有效结果；dead-without-stopped
  错误同时报告 exit code/signal。不要把失败状态当作 clean completion。
- `多解`/`不可信`：检查候选簇、profile openness、boundary hits、相关性、残差和
  structured diagnostics，不只看曲线重合。
- 导出失败：错误消息包含失败路径和原始异常；修复目录权限或源 hash 后重试，
  不要删除以前已经发布的 run。

### 13.7 自动拟合性能基准

以下命令是 Apple Silicon 参考机上的手动 wall-clock 验收，不属于 CI 的时间断言：

```bash
python tools/benchmark_automatic_fit.py --single --repeat 3 --json
python tools/benchmark_automatic_fit.py --batch-size 4 --repeat 3 --json
python tools/benchmark_automatic_fit.py --adaptive --repeat 1 --json
```

参考目标分别为：常规单点 `median_seconds <= 20`；2-4 点批次
`median_seconds <= 45`；adaptive 中每个疑难 fixture 的 `elapsed_seconds <= 60`。
JSON 同时记录每阶段和总 `nfev`、bootstrap/profile 次数、状态及 recovery error。
CI 使用确定性 work-count 断言，不因机器负载放宽搜索或恢复质量门槛；若数值门槛
通过但墙钟超标，应单独报告 timing miss。

`python tools/verify.py statistical` 是发布验收入口，不是一次 GUI 自动拟合的计时命令。
默认不启动拟合：使用显式 `--statistical-results` 重验已有证据，或在获准新计算后传入
`--compute-statistical`。新计算完整拟合 220 个合成 case，并为恢复指标构建 bootstrap
和所需的 profile 证据；控制规则见[统计验收](architecture/statistical-verification.md)。
这些 case 复用实际运行的编译模型、目标函数、解析 Jacobian、搜索和不确定度实现。
GUI 普通自动路径则显式关闭 bootstrap，并只在质量证据触发时运行定向 profile，
因此单次实际运行不应按 `statistical` 的总耗时估算。统计验收会把可用 CPU 在外层
case 进程和内层局部任务之间统一分配，避免两层并发相乘造成过度调度。
恢复、歧义和模型误差三个分区共用一次进程池和同一全局任务队列，避免每个分区
重复启动 worker，并允许后续分区填补前一分区的尾部空闲核。

周期多层是统计验收中的主要长尾：重复数越高，Stage-E 局部求解和 profile 中的
周期 Parratt/Jacobian 计算越重。统计 corpus 只请求各 recovery metric 真正读取的
profile（例如二元周期结构只保留 period、fraction 和两项 roughness），12 参数布局
也使用证据聚焦选择，不再默认全量扫描。case 调度按预计光学工作量从重到轻提交，
避免最高重复数的周期 case 最后独占少量线程拖长整批完成时间。

### 13.8 界面截图

以下截图由 `tests/integration/test_gui_synthetic_xy_workflow.py` 的完整 GUI E2E
流程生成，使用该测试合成的 `S1 SiO2` / `S2 SiO2+Al2O3` 数据与其拟合结果，不包含
用户 source。平台为 macOS/PySide6 Fusion；覆盖 minimum/normal window、light/dark
palette 与 standard/expert 状态：

- [Light 1280×760](images/gui-light-1280x760.png)
- [Light 1600×900 Expert](images/gui-light-1600x900-expert.png)
- [Dark 1280×760](images/gui-dark-1280x760.png)
- [Dark 1600×900 Expert](images/gui-dark-1600x900-expert.png)

重新生成命令（逐张设置环境变量后运行同一个 GUI E2E 流程）：

```bash
QT_QPA_PLATFORM=offscreen PYTHONPATH=src \
  XRR_GUI_E2E_SCREENSHOT="$PWD/docs/images/gui-light-1280x760.png" \
  XRR_GUI_E2E_SCREENSHOT_SIZE=1280x760 \
  python -m pytest tests/integration/test_gui_synthetic_xy_workflow.py -q
```

追加 `XRR_GUI_E2E_SCREENSHOT_DARK=1` 得到暗色版，追加
`XRR_GUI_E2E_SCREENSHOT_EXPERT=1` 得到专家版（专家版使用 `1600x900`）。

## 14. 无头命令行

图形工作台之外，`xrr_fitter.cli` 提供一个不导入 PySide6 的无头入口，供批处理
与 CI 编排使用。它只经由 `xrr_fitter.api` 触达领域行为，与 GUI 处于同一架构层级。
声明的 console script 为 `xrr-fitter-cli`，等价的模块入口为
`python -m xrr_fitter.cli.main`。

四个子命令：

```text
xrr-fitter-cli validate <project>
xrr-fitter-cli fit <project> [--auto] [--output PATH] [--json-progress] \
    [--strategy local|smart|global] [--batch-fit independent|auto-joint|custom-joint] \
    [--no-history-read] [--no-history-write] [--skip-profiles]
xrr-fitter-cli mcmc <project> --dataset ID --candidate ID \
    --walkers N --burn-in N --steps N [--output PATH] [--json-progress]
xrr-fitter-cli export <project> <output_dir> [--ort]
```

- `validate` 只读校验工程与源文件的新鲜度，并报告拟合就绪状态，不运行任何优化器。
- `fit` 运行拟合流水线；`--auto` 走自动批次路径，`--output` 把更新后的工程写到指定
  路径。stdout 每个数据集输出一行摘要，包含 id、自动状态（手动为 `manual`）、置信度和
  各层厚度（Å）；警告在 stderr 使用与 GUI 相同的中文解释，并保留原始警告码。
  `--json-progress` 把进度写成 stdout 的 JSON Lines，并在最后追加 `type="fit_summary"`
  的摘要记录；否则进度写成 stderr 的文本行。原进度记录字段保持不变。
  `--strategy` 控制搜索深度，`--batch-fit` 控制分组；`--no-history-read` 和
  `--no-history-write` 分别禁用查找与留档。`--skip-profiles` 是预览，不是正式通过。
- `mcmc` 对选定候选运行采样并持久化增广后的工程。
- `export` 原子发布已有结果，并在 stdout 打印运行目录；`--ort` 额外生成每个
  dataset 的 ORSO `fit_result.ort`。

进程退出码构成无头编排的合同：

| 退出码 | 名称 | 含义 |
| --- | --- | --- |
| 0 | SUCCESS | 拟合有发布结果且本次范围内所有自动数据集均为 PASSED（自动模式），或所有手动结果均为 trusted/correlated 且残差诊断正常（手动模式）。其他命令成功也返回 0 |
| 1 | NOT_CONVERGED | 拟合取消、无发布结果、自动拟合有未通过项，或手动拟合存在 multiple/untrusted、残差异常或诊断不完整 |
| 2 | INVALID_INPUT | 工程文件缺失、不合法，或拟合前置检查未就绪 |
| 3 | STALE_SOURCE | 源文件相对工程记录已变化，拒绝在陈旧数据上拟合 |

自动拟合默认检查工程内所有自动数据集。重开限定导入批次的冻结任务时，只检查原批次，
其他批次不参与本次拟合和退出码判定。已有全局检查点的测点从检查点继续，尚未完成的
局部精修从冻结起点重算，不恢复局部迭代，也不重新查库。
即使置信度显示“可用但相关”，REVIEW 仍返回 1。先前 FAILED 的曲线不会自动重跑。
即使重试的曲线全部通过，本次范围内仍有 FAILED 时也返回 1，stderr 列出未重跑的失败项及原因。
stdout 摘要只包含本次发布的曲线。没有可运行的自动数据集时，拟合前置检查返回 2。
手动拟合（含联合拟合）中，任一数据集检出系统性残差、残差自相关或缺少任一诊断时，
即使置信度为“可用但相关”，也会返回 1 并在 stderr 列出数据集和原因。
联合拟合按数据集 ID 对应各条曲线的诊断。对应的记录缺失或重复时，该曲线的诊断标为不可用。
两项残差诊断
均正常时，“可用但相关”仍可返回 0，可能仍有参数触及边界或剖面区间未闭合等提示。
`--output` 仍保存结果供复核。

续跑不需要单独的子命令。`--output` 或 GUI 写出的 checkpoint 就是一份完整工程文件，
再次对它执行 `xrr-fitter-cli fit` 会自动核对 data hash、structure、instrument、
parameter settings、config、stage graph、candidate order、seed ledger 与 joint
layout fingerprint，一致则从记录的 stage 继续，不一致则显式拒绝并保留原结果。
