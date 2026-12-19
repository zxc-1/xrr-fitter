const scenes = [
  {
    "id": "work",
    "label": "主工作台",
    "group": "总览",
    "note": "曲线与参数表同屏，右侧显示样品模型和拟合设置。"
  },
  {
    "id": "start",
    "label": "开始分析",
    "group": "总览",
    "note": "从测量文件、文件夹、已有项目或示例进入。"
  },
  {
    "id": "structure",
    "label": "样品结构与剖面",
    "group": "总览",
    "note": "按 Mo/Si 周期膜示例计算 SLD。膜层示意图表达材料顺序。"
  },
  {
    "id": "results",
    "label": "拟合结果",
    "group": "总览",
    "note": "残差取自示例观测和参考模型。可信度、候选与目标函数为界面示意。"
  },
  {
    "id": "progress",
    "label": "拟合运行中",
    "group": "总览",
    "note": "显示实时曲线、当前计算阶段和预计剩余时间。"
  },
  {
    "id": "correlation",
    "label": "参数相关矩阵",
    "group": "总览",
    "note": "相关矩阵、参数剖面、SLD 可信带和 MCMC 后验四个入口与现有程序一致。"
  },
  {
    "id": "import",
    "label": "导入预览",
    "group": "总览",
    "note": "确认角度、光源与列映射。仪器与分辨率可展开检查。",
    "dialog": [
      307.0,
      118.0,
      986,
      764
    ],
    "base": "start"
  },
  {
    "id": "export-with",
    "label": "导出选项与区间证据",
    "group": "总览",
    "note": "参数表包含当前候选的 16–84% 区间。",
    "dialog": [
      311.0,
      116.0,
      978,
      768
    ],
    "base": "results"
  },
  {
    "id": "loading",
    "label": "冷启动",
    "group": "启动与引导",
    "note": "初始化工作区时显示加载状态。"
  },
  {
    "id": "guide1",
    "label": "引导 01 · 导入",
    "group": "启动与引导",
    "note": "只读引导，使用示例文件。",
    "dialog": [
      295.0,
      145.0,
      1010,
      710
    ],
    "base": "start"
  },
  {
    "id": "guide2",
    "label": "引导 02 · 结构",
    "group": "启动与引导",
    "note": "从入射介质到基底。",
    "dialog": [
      295.0,
      145.0,
      1010,
      710
    ],
    "base": "structure"
  },
  {
    "id": "guide3",
    "label": "引导 03 · 拟合",
    "group": "启动与引导",
    "note": "仅演示运行进度。",
    "dialog": [
      295.0,
      145.0,
      1010,
      710
    ],
    "base": "progress"
  },
  {
    "id": "guide4",
    "label": "引导 04 · 复核",
    "group": "启动与引导",
    "note": "完成引导后返回工作区。",
    "dialog": [
      295.0,
      145.0,
      1010,
      710
    ],
    "base": "results"
  },
  {
    "id": "restore",
    "label": "退出引导",
    "group": "启动与引导",
    "note": "先前的项目与高级选项保持不变。",
    "base": "work"
  },
  {
    "id": "preset",
    "label": "首次选择光路",
    "group": "数据导入",
    "note": "首次自动导入不预选光路。文件夹可选递归。",
    "dialog": [
      315.0,
      88.0,
      970,
      824
    ],
    "base": "start"
  },
  {
    "id": "instrument",
    "label": "更换预设与混合 Kα",
    "group": "数据导入",
    "note": "高级模式下更换测量预设，展开仪器与分辨率。",
    "dialog": [
      315.0,
      88.0,
      970,
      824
    ],
    "base": "start"
  },
  {
    "id": "partial",
    "label": "部分文件解析失败",
    "group": "数据导入",
    "note": "失败项保留文件名、原因和恢复动作。有效文件可以继续导入。",
    "dialog": [
      315.0,
      88.0,
      970,
      824
    ],
    "base": "start"
  },
  {
    "id": "mapping",
    "label": "高级列映射",
    "group": "数据导入",
    "note": "同时预览角度、强度、标准差和分辨率的来源。",
    "dialog": [
      360.0,
      137.0,
      880,
      726
    ],
    "base": "partial"
  },
  {
    "id": "duplicate",
    "label": "列映射冲突",
    "group": "数据导入",
    "note": "定位重复使用的数据列，暂停应用映射。",
    "dialog": [
      360.0,
      137.0,
      880,
      726
    ],
    "base": "partial"
  },
  {
    "id": "substrate",
    "label": "确认实际基底",
    "group": "数据导入",
    "note": "文件名层序按基底侧到表面侧阅读。输入框保持为空。",
    "dialog": [
      448.0,
      242.0,
      704,
      516
    ],
    "base": "partial"
  },
  {
    "id": "bad-formula",
    "label": "基底材料无效",
    "group": "数据导入",
    "note": "保留输入并提示首个不能识别的元素。",
    "dialog": [
      448.0,
      242.0,
      704,
      516
    ],
    "base": "partial"
  },
  {
    "id": "data",
    "label": "数据页与预设复用",
    "group": "测量数据",
    "note": "展开原始测量记录和已保存预设。"
  },
  {
    "id": "range",
    "label": "选择拟合区间",
    "group": "测量数据",
    "note": "拖动角度端点，表格同步标记区间外的点。"
  },
  {
    "id": "point",
    "label": "单点掩膜",
    "group": "测量数据",
    "note": "标记单个测量点并核对原始读数。"
  },
  {
    "id": "mask",
    "label": "范围掩膜",
    "group": "测量数据",
    "note": "范围、数量和排除状态同时可见。"
  },
  {
    "id": "changed",
    "label": "源文件内容变化",
    "group": "测量数据",
    "note": "保持显示预期与实际 SHA-256。"
  },
  {
    "id": "missing",
    "label": "找不到源文件",
    "group": "测量数据",
    "note": "摘要缺失时不显示猜测值。"
  },
  {
    "id": "denied",
    "label": "源文件不可读",
    "group": "测量数据",
    "note": "说明读取失败原因。"
  },
  {
    "id": "reload",
    "label": "重新加载确认",
    "group": "测量数据",
    "note": "比较同一路径上的摘要变化。哈希为演示。",
    "dialog": [
      344.5,
      179.0,
      911,
      642
    ],
    "base": "changed"
  },
  {
    "id": "relink",
    "label": "重新链接确认",
    "group": "测量数据",
    "note": "比较原路径、实际摘要及候选文件。",
    "dialog": [
      344.5,
      179.0,
      911,
      642
    ],
    "base": "changed"
  },
  {
    "id": "rebound",
    "label": "重新链接完成",
    "group": "测量数据",
    "note": "明确列出新来源不能沿用的设置。",
    "base": "data"
  },
  {
    "id": "stack-back",
    "label": "基底选中",
    "group": "结构编辑",
    "note": "半无限基底保持在结构末端，右侧仅显示适用属性。"
  },
  {
    "id": "reorder",
    "label": "普通层拖动重排",
    "group": "结构编辑",
    "note": "拖动镜像和插入线同时显示。"
  },
  {
    "id": "stack-gradient",
    "label": "梯度层选中",
    "group": "结构编辑",
    "note": "局部 SLD 对照上、下界面。"
  },
  {
    "id": "material",
    "label": "材料与膜层菜单",
    "group": "结构编辑",
    "note": "层操作和常用材料的二级菜单。"
  },
  {
    "id": "oxide",
    "label": "自动氧化层建议",
    "group": "结构编辑",
    "note": "提示 Si 基底自动氧化层的来源与厚度。"
  },
  {
    "id": "reject",
    "label": "拒绝氧化层",
    "group": "结构编辑",
    "note": "保留拒绝记录和操作反馈。"
  },
  {
    "id": "interface",
    "label": "拖动 SLD 界面",
    "group": "结构编辑",
    "note": "局部示意显示界面位置与对应厚度的增量。"
  },
  {
    "id": "layer",
    "label": "添加普通层",
    "group": "结构编辑",
    "note": "材料、密度、厚度与界面粗糙度。",
    "dialog": [
      409.0,
      242.0,
      782,
      516
    ],
    "base": "structure"
  },
  {
    "id": "transition",
    "label": "界面过渡与分支",
    "group": "结构编辑",
    "note": "开启过渡后关闭独立粗糙度输入，检查两条分支和切片上限。",
    "dialog": [
      409.0,
      119.0,
      782,
      762
    ],
    "base": "structure"
  },
  {
    "id": "back",
    "label": "编辑半无限基底",
    "group": "结构编辑",
    "note": "基底仅设置化学式、密度和连接界面。",
    "dialog": [
      468.0,
      258.0,
      664,
      484
    ],
    "base": "stack-back"
  },
  {
    "id": "bad-back",
    "label": "基底校验",
    "group": "结构编辑",
    "note": "无效粗糙度保留在原位置。",
    "dialog": [
      468.0,
      258.0,
      664,
      484
    ],
    "base": "stack-back"
  },
  {
    "id": "gradient",
    "label": "添加梯度层",
    "group": "结构编辑",
    "note": "分别定义 SLD 实部与吸收。",
    "dialog": [
      367.0,
      135.0,
      866,
      730
    ],
    "base": "structure"
  },
  {
    "id": "gradient-edit",
    "label": "编辑梯度层",
    "group": "结构编辑",
    "note": "单独检查膜厚、上界面粗糙度与切片。",
    "dialog": [
      367.0,
      135.0,
      866,
      730
    ],
    "base": "structure"
  },
  {
    "id": "gradient-error",
    "label": "梯度层校验",
    "group": "结构编辑",
    "note": "不接受零切片厚度。",
    "dialog": [
      367.0,
      135.0,
      866,
      730
    ],
    "base": "structure"
  },
  {
    "id": "periodic",
    "label": "周期块与随机漂移",
    "group": "结构编辑",
    "note": "编辑子层顺序、重复次数与随机种子。漂移按无量纲比例表达。",
    "dialog": [
      326.0,
      83.0,
      948,
      834
    ],
    "base": "structure"
  },
  {
    "id": "sine",
    "label": "正弦漂移",
    "group": "结构编辑",
    "note": "幅度、周期与相位联动预览。",
    "dialog": [
      326.0,
      83.0,
      948,
      834
    ],
    "base": "structure"
  },
  {
    "id": "linear",
    "label": "线性漂移",
    "group": "结构编辑",
    "note": "以每周期比例增量表达。",
    "dialog": [
      326.0,
      83.0,
      948,
      834
    ],
    "base": "structure"
  },
  {
    "id": "period-error",
    "label": "周期漂移校验",
    "group": "结构编辑",
    "note": "指出首个厚度无效的周期。",
    "dialog": [
      326.0,
      83.0,
      948,
      834
    ],
    "base": "structure"
  },
  {
    "id": "param-menu",
    "label": "参数行菜单",
    "group": "参数与约束",
    "note": "固定、范围、先验和共享。",
    "base": "work"
  },
  {
    "id": "group-menu",
    "label": "参数组菜单",
    "group": "参数与约束",
    "note": "成组固定或释放。",
    "base": "work"
  },
  {
    "id": "bounds",
    "label": "固定与范围",
    "group": "参数与约束",
    "note": "输入焦点与固定状态保持可辨。",
    "base": "work"
  },
  {
    "id": "advanced",
    "label": "高级仪器参数",
    "group": "参数与约束",
    "note": "分辨率域、背景模型、足迹及标度弱先验。",
    "base": "work"
  },
  {
    "id": "prior",
    "label": "参数先验",
    "group": "参数与约束",
    "note": "按物理单位编辑先验，显示分布示意。",
    "dialog": [
      431.0,
      193.5,
      738,
      613
    ],
    "base": "work"
  },
  {
    "id": "prior-error",
    "label": "非法先验",
    "group": "参数与约束",
    "note": "保留无效标准差，停止预览。",
    "dialog": [
      431.0,
      193.5,
      738,
      613
    ],
    "base": "work"
  },
  {
    "id": "sharing",
    "label": "共享规则工作区",
    "group": "参数与约束",
    "note": "对照共享组、成员及共同界限。"
  },
  {
    "id": "constraints",
    "label": "约束工作区",
    "group": "参数与约束",
    "note": "对照表达式与来源参数。"
  },
  {
    "id": "share",
    "label": "跨数据集共享",
    "group": "参数与约束",
    "note": "以共同自由参数建立共享组。",
    "dialog": [
      389.0,
      159.0,
      822,
      682
    ],
    "base": "sharing"
  },
  {
    "id": "conflict",
    "label": "共享组冲突",
    "group": "参数与约束",
    "note": "重复名称和冲突定位。",
    "dialog": [
      389.0,
      159.0,
      822,
      682
    ],
    "base": "sharing"
  },
  {
    "id": "no-share",
    "label": "无可共享参数",
    "group": "参数与约束",
    "note": "说明被剔除的原因。",
    "dialog": [
      389.0,
      159.0,
      822,
      682
    ],
    "base": "sharing"
  },
  {
    "id": "constraint",
    "label": "关系约束构建器",
    "group": "参数与约束",
    "note": "先压入常数和参数，再执行运算。",
    "dialog": [
      345.0,
      134.0,
      910,
      732
    ],
    "base": "constraints"
  },
  {
    "id": "stack-error",
    "label": "操作数不足",
    "group": "参数与约束",
    "note": "标记执行失败的减法，保留原操作数。",
    "dialog": [
      345.0,
      134.0,
      910,
      732
    ],
    "base": "constraints"
  },
  {
    "id": "auto",
    "label": "一键自动拟合",
    "group": "拟合控制",
    "note": "独立模式下同批同签名的点先预拟合，再联合精修。"
  },
  {
    "id": "manual",
    "label": "手动拟合",
    "group": "拟合控制",
    "note": "高级选项下的独立拟合与自动拟合入口。"
  },
  {
    "id": "joint-error",
    "label": "联合拟合未就绪",
    "group": "拟合控制",
    "note": "缺少共享规则时给出修正入口。"
  },
  {
    "id": "joint-ready",
    "label": "联合拟合校验通过",
    "group": "拟合控制",
    "note": "显示三个共享组和预检结果。"
  },
  {
    "id": "batch",
    "label": "自动批量运行",
    "group": "拟合控制",
    "note": "显示隔离重拟合及不同点的独立进度。"
  },
  {
    "id": "joint",
    "label": "联合精修运行",
    "group": "拟合控制",
    "note": "使用显式共享组，单个成员不单独改变联合进度。"
  },
  {
    "id": "pause",
    "label": "暂停与继续",
    "group": "拟合控制",
    "note": "在安全检查点暂停，继续时保留最优状态。",
    "base": "progress"
  },
  {
    "id": "skip",
    "label": "跳过当前阶段",
    "group": "拟合控制",
    "note": "其余阶段继续。",
    "base": "progress"
  },
  {
    "id": "stopping",
    "label": "正在停止",
    "group": "拟合控制",
    "note": "先请求协作停止，等待后台退出。",
    "base": "progress"
  },
  {
    "id": "resume",
    "label": "检查点恢复",
    "group": "拟合控制",
    "note": "身份匹配后才显示继续拟合。",
    "base": "progress"
  },
  {
    "id": "mismatch",
    "label": "拒绝不兼容检查点",
    "group": "拟合控制",
    "note": "说明结构不匹配的处理方式。",
    "base": "progress"
  },
  {
    "id": "worker",
    "label": "计算失败",
    "group": "拟合控制",
    "note": "异常类型和退出码为示例。",
    "base": "progress"
  },
  {
    "id": "raw",
    "label": "原始数据与模型",
    "group": "曲线诊断",
    "note": "低角局部放大，线性强度与掩膜点同屏。"
  },
  {
    "id": "q4",
    "label": "qz⁴ · R 变换",
    "group": "曲线诊断",
    "note": "由示例反射率、散射角与波长换算。"
  },
  {
    "id": "weight",
    "label": "独立加权残差",
    "group": "曲线诊断",
    "note": "高斯噪声示意，标准差取模型值的 1%。"
  },
  {
    "id": "compare",
    "label": "候选解比较",
    "group": "曲线诊断",
    "note": "图形预览与持久选择分开。曲线偏移用于演示比较。"
  },
  {
    "id": "resmap",
    "label": "残差热图",
    "group": "曲线诊断",
    "note": "使用示意残差展示多个候选的共同失配区域。"
  },
  {
    "id": "parmap",
    "label": "参数热图",
    "group": "曲线诊断",
    "note": "示意值按每个参数自己的范围归一化。"
  },
  {
    "id": "trend",
    "label": "批量趋势",
    "group": "曲线诊断",
    "note": "分轴查看 Mo 厚度和单周期厚度，数值为示意。"
  },
  {
    "id": "preview",
    "label": "临时查看候选",
    "group": "结果复核",
    "note": "只改变查看对象。",
    "base": "results"
  },
  {
    "id": "adopt",
    "label": "正式采用候选",
    "group": "结果复核",
    "note": "持久选择切换至候选 02。",
    "base": "results"
  },
  {
    "id": "archive",
    "label": "归档候选",
    "group": "结果复核",
    "note": "早期淘汰的候选需要另行确认。",
    "base": "results"
  },
  {
    "id": "invalid",
    "label": "无效候选",
    "group": "结果复核",
    "note": "无效解仅保留失败记录。",
    "base": "results"
  },
  {
    "id": "coupled",
    "label": "强相关提示",
    "group": "结果复核",
    "note": "引导查看相关矩阵与参数剖面。",
    "base": "results"
  },
  {
    "id": "multiple",
    "label": "多解判定",
    "group": "结果复核",
    "note": "用候选比较进一步确认。",
    "base": "results"
  },
  {
    "id": "untrusted",
    "label": "不可信判定",
    "group": "结果复核",
    "note": "指出命中边界与单侧开放区间。",
    "base": "results"
  },
  {
    "id": "uniform",
    "label": "逐点结果与均匀性",
    "group": "结果复核",
    "note": "统计按同组、同层、同材料的有效成员计算，数值为演示。"
  },
  {
    "id": "profile",
    "label": "参数剖面",
    "group": "不确定度",
    "note": "剖面交点和阈值为界面示意。"
  },
  {
    "id": "band",
    "label": "SLD 可信带",
    "group": "不确定度",
    "note": "示例结构剖面叠加示意区间，底部显示完整深度。"
  },
  {
    "id": "posterior",
    "label": "MCMC 后验分布",
    "group": "不确定度",
    "note": "直方图与三处分位数来自模拟样本。"
  },
  {
    "id": "convergence",
    "label": "收敛与分位数",
    "group": "不确定度",
    "note": "展示预热、链轨迹、接受率、split-R̂ 和 ESS。"
  },
  {
    "id": "bootstrap",
    "label": "Bootstrap 重采样",
    "group": "不确定度",
    "note": "独立查看重采样次数、失败率和边界命中。"
  },
  {
    "id": "evidence",
    "label": "只读推断证据",
    "group": "不确定度",
    "note": "普通模式仅展示已有证据。",
    "dialog": [
      373.0,
      175.0,
      854,
      650
    ],
    "base": "correlation"
  },
  {
    "id": "mcmc",
    "label": "配置 MCMC",
    "group": "不确定度",
    "note": "同时看到有效候选、自由度及最少链数。",
    "dialog": [
      373.0,
      175.0,
      854,
      650
    ],
    "base": "correlation"
  },
  {
    "id": "walkers",
    "label": "采样链数不足",
    "group": "不确定度",
    "note": "按 2 × 自由参数数目 + 2 校验。",
    "dialog": [
      373.0,
      175.0,
      854,
      650
    ],
    "base": "correlation"
  },
  {
    "id": "sampling",
    "label": "采样运行中",
    "group": "不确定度",
    "note": "锁定本次配置，允许取消。",
    "dialog": [
      373.0,
      175.0,
      854,
      650
    ],
    "base": "correlation"
  },
  {
    "id": "sampled",
    "label": "采样结束",
    "group": "不确定度",
    "note": "证据附加到当前候选。",
    "dialog": [
      373.0,
      175.0,
      854,
      650
    ],
    "base": "correlation"
  },
  {
    "id": "no-evidence",
    "label": "证据不可用",
    "group": "不确定度",
    "note": "候选之间不借用协方差或后验。",
    "dialog": [
      373.0,
      175.0,
      854,
      650
    ],
    "base": "correlation"
  },
  {
    "id": "chain-error",
    "label": "采样异常",
    "group": "不确定度",
    "note": "保留原始异常示例与返回入口。",
    "dialog": [
      373.0,
      175.0,
      854,
      650
    ],
    "base": "correlation"
  },
  {
    "id": "export-without",
    "label": "缺少区间证据",
    "group": "结果导出",
    "note": "保留参数表并记录区间不可用的原因。",
    "dialog": [
      311.0,
      116.0,
      978,
      768
    ],
    "base": "results"
  },
  {
    "id": "formats",
    "label": "格式与清单联动",
    "group": "结果导出",
    "note": "勾选 CSV、SVG 与 ORSO 后更新文件格式。",
    "dialog": [
      311.0,
      116.0,
      978,
      768
    ],
    "base": "results"
  },
  {
    "id": "blocked",
    "label": "不可导出",
    "group": "结果导出",
    "note": "缺少有效候选时提供恢复路径。",
    "dialog": [
      465.0,
      298.0,
      670,
      404
    ],
    "base": "invalid"
  },
  {
    "id": "exporting",
    "label": "导出进度",
    "group": "结果导出",
    "note": "采用不显示百分比的等待条，写入中不可取消。",
    "dialog": [
      462.0,
      322.5,
      676,
      355
    ],
    "base": "results"
  },
  {
    "id": "export-failed",
    "label": "导出失败",
    "group": "结果导出",
    "note": "展示原始异常与目标路径。",
    "dialog": [
      443.0,
      288.0,
      714,
      424
    ],
    "base": "results"
  },
  {
    "id": "receipt",
    "label": "导出完成摘要",
    "group": "结果导出",
    "note": "目录、文件名和清单均为示例，提供打开运行目录的入口。",
    "dialog": [
      345.0,
      126.0,
      910,
      748
    ],
    "base": "results"
  },
  {
    "id": "dirty",
    "label": "保存当前项目的更改",
    "group": "确认与恢复",
    "note": "本次更改还没有保存。选择“不保存”会放弃本次修改。选择“取消”可留在当前工作区。",
    "dialog": [
      478.0,
      320.0,
      644,
      360
    ],
    "base": "work"
  },
  {
    "id": "draft",
    "label": "恢复自动保存草稿",
    "group": "确认与恢复",
    "note": "发现一份未保存的草稿。恢复后可继续检查膜层和参数。保存前，磁盘上的原项目保持不变。",
    "dialog": [
      478.0,
      320.0,
      644,
      360
    ],
    "base": "start"
  },
  {
    "id": "mode-change",
    "label": "切换到联合拟合",
    "group": "确认与恢复",
    "note": "将清除 2 个数据集的结果和检查点。切换后需要配置共享规则并重新拟合。可通过“编辑 › 撤销”恢复。",
    "dialog": [
      478.0,
      320.0,
      644,
      360
    ],
    "base": "results"
  },
  {
    "id": "noise-change",
    "label": "切换噪声模型",
    "group": "确认与恢复",
    "note": "将清除全部 2 个数据集的结果和检查点。请确认强度标准差来源，切换后重新拟合。可通过“编辑 › 撤销”恢复。",
    "dialog": [
      478.0,
      320.0,
      644,
      360
    ],
    "base": "results"
  },
  {
    "id": "clear",
    "label": "清除当前拟合结果",
    "group": "确认与恢复",
    "note": "将清除当前结果、候选解和不确定度证据。其他数据集保持不变。可通过“编辑 › 撤销”恢复。",
    "dialog": [
      478.0,
      320.0,
      644,
      360
    ],
    "base": "results"
  },
  {
    "id": "accept-archive",
    "label": "采用已归档的候选解",
    "group": "确认与恢复",
    "note": "该候选在搜索早期已被淘汰。采用后项目保存与导出将使用候选 03。自动推荐的候选和原置信度判定保持不变。",
    "dialog": [
      478.0,
      320.0,
      644,
      360
    ],
    "base": "archive"
  },
  {
    "id": "cancel-chain",
    "label": "取消 MCMC 采样",
    "group": "确认与恢复",
    "note": "本次采样已经运行约 18 分钟。取消会丢弃整条链，不会留下部分样本。工作区将恢复至本次采样开始前的状态。",
    "dialog": [
      478.0,
      320.0,
      644,
      360
    ],
    "base": "sampling"
  },
  {
    "id": "quit",
    "label": "停止计算并退出",
    "group": "确认与恢复",
    "note": "当前仍有拟合任务运行。退出会先请求停止，并保留已经发布的检查点。未完成的数据集不会产生新结果。",
    "dialog": [
      478.0,
      320.0,
      644,
      360
    ],
    "base": "progress"
  },
  {
    "id": "force",
    "label": "强制结束后台计算",
    "group": "确认与恢复",
    "note": "后台计算未能在 5 秒内停止。强制结束可能丢失尚未写入的检查点，也可能损坏未完成的工作状态。",
    "dialog": [
      478.0,
      320.0,
      644,
      360
    ],
    "base": "stopping"
  },
  {
    "id": "source-error",
    "label": "重新链接失败",
    "group": "确认与恢复",
    "note": "FileNotFoundError · No such file or directory文件在确认前已移动。原工作区与源声明已保留。请重新选择存在且可读取的测量文件。",
    "dialog": [
      478.0,
      320.0,
      644,
      360
    ],
    "base": "changed"
  },
  {
    "id": "save-error",
    "label": "另存为失败",
    "group": "确认与恢复",
    "note": "PermissionError · Permission denied原项目路径、拟合结果和未保存修改已保留。请检查目标文件夹的写入权限。",
    "dialog": [
      478.0,
      320.0,
      644,
      360
    ],
    "base": "work"
  },
  {
    "id": "file",
    "label": "文件菜单",
    "group": "菜单与布局",
    "note": "显示 macOS 键位。导入快捷键只在数据面板内生效。",
    "base": "work"
  },
  {
    "id": "edit",
    "label": "编辑菜单",
    "group": "菜单与布局",
    "note": "撤销与重做按可用状态显示。",
    "base": "work"
  },
  {
    "id": "view",
    "label": "视图菜单",
    "group": "菜单与布局",
    "note": "图形、引导及高级选项分别设置。",
    "base": "work"
  },
  {
    "id": "fit",
    "label": "拟合菜单",
    "group": "菜单与布局",
    "note": "空闲时禁用停止命令。",
    "base": "results"
  },
  {
    "id": "help",
    "label": "帮助菜单",
    "group": "菜单与布局",
    "note": "用户手册与应用信息。",
    "base": "work"
  },
  {
    "id": "hover",
    "label": "聚焦、悬停与禁用",
    "group": "菜单与布局",
    "note": "输入框焦点与图标说明。",
    "base": "work"
  },
  {
    "id": "zoom",
    "label": "画布放大与还原",
    "group": "菜单与布局",
    "note": "保留三栏，展开中央图表。"
  },
  {
    "id": "compact",
    "label": "最小窗口布局",
    "group": "菜单与布局",
    "note": "1272 × 693 逻辑像素，保留三栏、拟合操作和关键参数。"
  },
  {
    "id": "dual",
    "label": "反射率与 SLD 同屏",
    "group": "菜单与布局",
    "note": "高级选项下将反射率和样品深度剖面上下并置，分隔条可调。"
  },
  {
    "id": "about",
    "label": "关于 XRR Fitter",
    "group": "菜单与布局",
    "note": "版本 0.2.5 和应用信息。",
    "dialog": [
      456.0,
      238.0,
      688,
      524
    ],
    "base": "work"
  }
];

const palette = {
  "light": {
    "base": "#ffffff",
    "bg": "#f0f4f7",
    "soft": "#f5f8fa",
    "stroke": "#dce4eb",
    "edge": "#ccd7e1",
    "ink": "#132c3c",
    "body": "#334c5c",
    "mute": "#597080",
    "subtle": "#718695",
    "icongray": "#4c6576",
    "accent": "#007b73",
    "tint": "#e3f5f1",
    "primary": "#ffffff",
    "blue": "#316ace",
    "orange": "#e47836",
    "green": "#168160",
    "greenbg": "#e6f7f0",
    "grid": "#e5ebf0",
    "lav": "#7468cc",
    "danger": "#b93e43",
    "warn": "#a15312",
    "dark": false
  },
  "dark": {
    "base": "#162330",
    "bg": "#0a131d",
    "soft": "#1c2c3c",
    "stroke": "#2d4050",
    "edge": "#395067",
    "ink": "#edf5ff",
    "body": "#d1dfec",
    "mute": "#a9bdcd",
    "subtle": "#93a9bd",
    "icongray": "#acc2d2",
    "accent": "#56dfca",
    "tint": "#163f40",
    "primary": "#0b282b",
    "blue": "#72aeff",
    "orange": "#ffac6b",
    "green": "#4edba7",
    "greenbg": "#123f36",
    "grid": "#293a4c",
    "lav": "#ada5f7",
    "danger": "#ff9d98",
    "warn": "#ffbd71",
    "dark": true
  }
};

const sheets = Object.create(null);
