// 拟合控制

// 一键自动拟合
sheets["auto"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-4}}
${c.dark ? `` : `<rect x="273" y="90" width="958" height="860" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="860" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="860" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="131.631" text-anchor="start" font-size="19" font-weight="620" fill="${c.ink}">自动拟合</text>
<text x="1204" y="129.886" text-anchor="end" font-size="14" font-weight="490" fill="${c.mute}">Mo / Si   /   导入批次 03</text>
<path d="M274 161L1230 161" fill="none" stroke="${c.stroke}" stroke-width="1"/>
{{common-batch-9}}
<g data-name="tabs">
<rect x="685" y="18" width="230" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="688" y="21" width="112" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="744" y="38.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">独立拟合</text>
<text x="856" y="38.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">联合拟合</text>
</g>
<g data-name="topactions">
<rect x="1260" y="6" width="338" height="56" fill="${c.base}"/>
<g data-name="action · 导出">
<rect x="1276" y="15" width="108" height="38" rx="8" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="1330" y="38.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.subtle}">导出</text>
</g>
<g data-name="action · 一键拟合">
<g data-name="btn · 一键拟合">
<rect x="1397" y="15" width="178" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-play" transform="translate(1444.5 25.5) scale(0.708)" d="M6 4l13 8-13 8z" fill="${c.primary}" stroke="${c.primary}" stroke-width="2"/>
<text x="1498" y="38.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">一键拟合</text>
</g>
</g>
</g>
<rect x="1185" y="970" width="215" height="28" fill="${c.base}"/>
<circle cx="1207" cy="984" r="3" fill="${c.accent}"/>
<text x="1219" y="988.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">就绪</text>
<g data-name="strip">
<rect x="300" y="190" width="904" height="88" rx="9" fill="${c.soft}"/>
<text x="318" y="217.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">数据集</text>
<text x="317" y="254.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">3</text>
<path d="M526 209L526 259" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="544" y="217.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">有效点</text>
<text x="543" y="254.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">5,400</text>
<path d="M752 209L752 259" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="770" y="217.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">处理方式</text>
<text x="769" y="254.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">自动分组</text>
<path d="M978 209L978 259" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="996" y="217.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">状态</text>
<text x="995" y="254.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.accent}">准备就绪</text>
</g>
<text x="300" y="332.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">数据集与任务</text>
<g data-name="table">
<rect x="300" y="364" width="904" height="212" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="301" y="365" width="902" height="37" rx="7" fill="${c.soft}"/>
<text x="314" y="387.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">数据集</text>
<text x="549" y="387.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">点数</text>
<text x="677" y="387.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">仪器</text>
<text x="867" y="387.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">自动分组</text>
<text x="1068" y="387.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">校验</text>
<rect x="301" y="402" width="902" height="58" fill="${c.tint}"/>
<rect x="300" y="408" width="3" height="46" rx="1" fill="${c.accent}"/>
<path d="M301 402L1203 402" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="435.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P01  ·  Mo / Si</text>
<text x="549" y="435.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">1,800</text>
<text x="677" y="435.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Cu-Lab-01</text>
<text x="867" y="435.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">同批同结构</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="1063" y="419" width="132" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="1063" y="419" width="132" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="1129" y="435.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">可运行</text>
</g>
<path d="M301 460L1203 460" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="493.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P02  ·  Mo / Si</text>
<text x="549" y="493.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">1,800</text>
<text x="677" y="493.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Cu-Lab-01</text>
<text x="867" y="493.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">同批同结构</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="1063" y="477" width="132" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="1063" y="477" width="132" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="1129" y="493.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">可运行</text>
</g>
<path d="M301 518L1203 518" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="551.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P03  ·  Mo / Si</text>
<text x="549" y="551.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">1,800</text>
<text x="677" y="551.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Cu-Lab-01</text>
<text x="867" y="551.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">同批同结构</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="1063" y="535" width="132" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="1063" y="535" width="132" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="1129" y="551.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">可运行</text>
</g>
</g>
<text x="300" y="634.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">本次自动处理流程</text>
<g data-name="stages">
<circle cx="327" cy="704" r="12" fill="${c.accent}"/>
<text x="327" y="708.188" text-anchor="middle" font-size="12" font-weight="600" fill="${c.primary}">1</text>
<text x="350" y="708.886" text-anchor="start" font-size="14" font-weight="570" fill="${c.accent}">预拟合</text>
<path d="M490.5 704L524.5 704" fill="none" stroke="${c.edge}" stroke-width="1"/>
${c.dark ? `<circle cx="548.5" cy="704" r="12" fill="#93a9bd" fill-opacity="0.13"/>` : `<circle cx="548.5" cy="704" r="12" fill="#718695" fill-opacity="0.079"/>`}
<text x="548.5" y="708.188" text-anchor="middle" font-size="12" font-weight="600" fill="${c.subtle}">2</text>
<text x="571.5" y="708.886" text-anchor="start" font-size="14" font-weight="480" fill="${c.subtle}">质量检查</text>
<path d="M712 704L746 704" fill="none" stroke="${c.edge}" stroke-width="1"/>
${c.dark ? `<circle cx="770" cy="704" r="12" fill="#93a9bd" fill-opacity="0.13"/>` : `<circle cx="770" cy="704" r="12" fill="#718695" fill-opacity="0.079"/>`}
<text x="770" y="708.188" text-anchor="middle" font-size="12" font-weight="600" fill="${c.subtle}">3</text>
<text x="793" y="708.886" text-anchor="start" font-size="14" font-weight="480" fill="${c.subtle}">联合精修</text>
<path d="M933.5 704L967.5 704" fill="none" stroke="${c.edge}" stroke-width="1"/>
${c.dark ? `<circle cx="991.5" cy="704" r="12" fill="#93a9bd" fill-opacity="0.13"/>` : `<circle cx="991.5" cy="704" r="12" fill="#718695" fill-opacity="0.079"/>`}
<text x="991.5" y="708.188" text-anchor="middle" font-size="12" font-weight="600" fill="${c.subtle}">4</text>
<text x="1014.5" y="708.886" text-anchor="start" font-size="14" font-weight="480" fill="${c.subtle}">统计</text>
</g>
<g data-name="info">
${c.dark ? `<rect x="300" y="800" width="904" height="68" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="300" y="800" width="904" height="68" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(311.5 812.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="339" y="838.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">本批 3 份数据具有相同物理签名。将先并行预拟合，通过检查的点进入联合精修。</text>
</g>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">启动检查</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<g data-name="pairs">
<text x="1273" y="179.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">批量模式</text>
<text x="1575" y="179.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">独立</text>
<text x="1273" y="231.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">数据来源</text>
<text x="1575" y="231.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">已校验</text>
<text x="1273" y="283.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">结构</text>
<text x="1575" y="283.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo / Si  × 20</text>
<text x="1273" y="335.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">共享组</text>
<text x="1575" y="335.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">按自动分组</text>
<text x="1273" y="387.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">光源</text>
<text x="1575" y="387.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">单色 X 射线</text>
</g>
<path d="M1251 422L1599 422" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="1273" y="478.235" text-anchor="start" font-size="15" font-weight="580" fill="${c.ink}">显示高级选项</text>
<g data-name="switch">
<rect x="1544" y="464" width="32" height="18" rx="9" fill="${c.edge}"/>
<circle cx="1553" cy="473" r="6.8" fill="${c.base}"/>
</g>
<g data-name="info">
${c.dark ? `<rect x="1273" y="534" width="304" height="76" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="1273" y="534" width="304" height="76" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(1284.5 546.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1312" y="565.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">仅同一导入批次内按物理签名</text>
<text x="1312" y="587.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">分组，跨批次分别运行。</text>
</g>
<g data-name="action · 自动拟合">
<g data-name="btn · 自动拟合">
<rect x="1273" y="883" width="304" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-play" transform="translate(1383.5 893.5) scale(0.708)" d="M6 4l13 8-13 8z" fill="${c.primary}" stroke="${c.primary}" stroke-width="2"/>
<text x="1437" y="906.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">自动拟合</text>
</g>
</g>
`;

// 手动拟合
sheets["manual"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-4}}
${c.dark ? `` : `<rect x="273" y="90" width="958" height="860" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="860" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="860" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="131.631" text-anchor="start" font-size="19" font-weight="620" fill="${c.ink}">手动拟合</text>
<text x="1204" y="129.886" text-anchor="end" font-size="14" font-weight="490" fill="${c.mute}">Mo / Si   /   导入批次 03</text>
<path d="M274 161L1230 161" fill="none" stroke="${c.stroke}" stroke-width="1"/>
{{common-batch-9}}
<g data-name="tabs">
<rect x="685" y="18" width="230" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="688" y="21" width="112" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="744" y="38.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">独立拟合</text>
<text x="856" y="38.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">联合拟合</text>
</g>
<g data-name="topactions">
<rect x="1260" y="6" width="338" height="56" fill="${c.base}"/>
<g data-name="action · 导出">
<rect x="1276" y="15" width="108" height="38" rx="8" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="1330" y="38.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.subtle}">导出</text>
</g>
<g data-name="action · 开始拟合">
<g data-name="btn · 开始拟合">
<rect x="1397" y="15" width="178" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-play" transform="translate(1444.5 25.5) scale(0.708)" d="M6 4l13 8-13 8z" fill="${c.primary}" stroke="${c.primary}" stroke-width="2"/>
<text x="1498" y="38.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">开始拟合</text>
</g>
</g>
</g>
<rect x="1185" y="970" width="215" height="28" fill="${c.base}"/>
<circle cx="1207" cy="984" r="3" fill="${c.accent}"/>
<text x="1219" y="988.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">就绪</text>
<g data-name="strip">
<rect x="300" y="190" width="904" height="88" rx="9" fill="${c.soft}"/>
<text x="318" y="217.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">数据集</text>
<text x="317" y="254.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">3</text>
<path d="M526 209L526 259" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="544" y="217.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">有效点</text>
<text x="543" y="254.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">5,400</text>
<path d="M752 209L752 259" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="770" y="217.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">处理方式</text>
<text x="769" y="254.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">独立</text>
<path d="M978 209L978 259" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="996" y="217.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">状态</text>
<text x="995" y="254.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.accent}">准备就绪</text>
</g>
<text x="300" y="332.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">数据集与任务</text>
<g data-name="table">
<rect x="300" y="364" width="904" height="212" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="301" y="365" width="902" height="37" rx="7" fill="${c.soft}"/>
<text x="314" y="387.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">数据集</text>
<text x="549" y="387.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">点数</text>
<text x="677" y="387.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">仪器</text>
<text x="867" y="387.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">共享方式</text>
<text x="1068" y="387.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">校验</text>
<rect x="301" y="402" width="902" height="58" fill="${c.tint}"/>
<rect x="300" y="408" width="3" height="46" rx="1" fill="${c.accent}"/>
<path d="M301 402L1203 402" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="435.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P01  ·  Mo / Si</text>
<text x="549" y="435.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">1,800</text>
<text x="677" y="435.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Cu-Lab-01</text>
<text x="867" y="435.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">独立</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="1063" y="419" width="132" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="1063" y="419" width="132" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="1129" y="435.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">可运行</text>
</g>
<path d="M301 460L1203 460" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="493.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P02  ·  Mo / Si</text>
<text x="549" y="493.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">1,800</text>
<text x="677" y="493.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Cu-Lab-01</text>
<text x="867" y="493.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">独立</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="1063" y="477" width="132" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="1063" y="477" width="132" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="1129" y="493.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">可运行</text>
</g>
<path d="M301 518L1203 518" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="551.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P03  ·  Mo / Si</text>
<text x="549" y="551.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">1,800</text>
<text x="677" y="551.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Cu-Lab-01</text>
<text x="867" y="551.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">独立</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="1063" y="535" width="132" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="1063" y="535" width="132" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="1129" y="551.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">可运行</text>
</g>
</g>
<text x="300" y="634.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">手动拟合设置</text>
<g data-name="inp · 初始种子">
<text x="300" y="687.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">初始种子</text>
<rect x="300" y="700" width="271" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="312" y="723.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">2301</text>
</g>
<g data-name="inp · 噪声模型">
<text x="600" y="687.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">噪声模型</text>
<rect x="600" y="700" width="291" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="612" y="723.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">稳健对数</text>
<path data-name="icon-chev" transform="translate(865.5 711.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="inp · 工作模式">
<text x="915" y="687.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">工作模式</text>
<rect x="915" y="700" width="289" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="927" y="723.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">高级选项</text>
<path data-name="icon-chev" transform="translate(1178.5 711.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="info">
${c.dark ? `<rect x="300" y="800" width="904" height="68" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="300" y="800" width="904" height="68" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(311.5 812.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="339" y="838.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">本次按项目参数分别求解。启用高级选项时，仍可在独立模式中选择自动拟合。</text>
</g>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">启动检查</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<g data-name="pairs">
<text x="1273" y="179.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">批量模式</text>
<text x="1575" y="179.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">独立</text>
<text x="1273" y="231.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">数据来源</text>
<text x="1575" y="231.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">已校验</text>
<text x="1273" y="283.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">结构</text>
<text x="1575" y="283.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo / Si  × 20</text>
<text x="1273" y="335.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">共享组</text>
<text x="1575" y="335.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">无</text>
<text x="1273" y="387.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">光源</text>
<text x="1575" y="387.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">单色 X 射线</text>
</g>
<path d="M1251 422L1599 422" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="1273" y="478.235" text-anchor="start" font-size="15" font-weight="580" fill="${c.ink}">显示高级选项</text>
<g data-name="switch">
<rect x="1544" y="464" width="32" height="18" rx="9" fill="${c.accent}"/>
<circle cx="1567" cy="473" r="6.8" fill="${c.base}"/>
</g>
<g data-name="info">
${c.dark ? `<rect x="1273" y="534" width="304" height="76" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="1273" y="534" width="304" height="76" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(1284.5 546.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1312" y="565.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">启动前重新校验当前项目中的</text>
<text x="1312" y="587.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">数据、参数和共享规则。</text>
</g>
<g data-name="action · 自动拟合">
<g data-name="btn · 自动拟合">
<rect x="1273" y="821" width="304" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-play" transform="translate(1383.5 831.5) scale(0.708)" d="M6 4l13 8-13 8z" fill="${c.body}" stroke="${c.body}" stroke-width="2"/>
<text x="1437" y="844.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">自动拟合</text>
</g>
</g>
<g data-name="action · 开始拟合">
<g data-name="btn · 开始拟合">
<rect x="1273" y="883" width="304" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-play" transform="translate(1383.5 893.5) scale(0.708)" d="M6 4l13 8-13 8z" fill="${c.primary}" stroke="${c.primary}" stroke-width="2"/>
<text x="1437" y="906.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">开始拟合</text>
</g>
</g>
`;

// 联合拟合未就绪
sheets["joint-error"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-4}}
${c.dark ? `` : `<rect x="273" y="90" width="958" height="860" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="860" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="860" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="131.631" text-anchor="start" font-size="19" font-weight="620" fill="${c.ink}">联合拟合检查</text>
<text x="1204" y="129.886" text-anchor="end" font-size="14" font-weight="490" fill="${c.mute}">Mo / Si   /   导入批次 03</text>
<path d="M274 161L1230 161" fill="none" stroke="${c.stroke}" stroke-width="1"/>
{{common-batch-9}}
<g data-name="topactions">
<rect x="1260" y="6" width="338" height="56" fill="${c.base}"/>
<g data-name="action · 导出">
<rect x="1276" y="15" width="108" height="38" rx="8" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="1330" y="38.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.subtle}">导出</text>
</g>
<g data-name="action · 开始拟合">
<rect x="1397" y="15" width="178" height="38" rx="8" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="1486" y="38.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.subtle}">开始拟合</text>
</g>
</g>
<rect x="1185" y="970" width="215" height="28" fill="${c.base}"/>
<circle cx="1207" cy="984" r="3" fill="${c.warn}"/>
<text x="1219" y="988.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">需要共享规则</text>
<g data-name="strip">
<rect x="300" y="190" width="904" height="88" rx="9" fill="${c.soft}"/>
<text x="318" y="217.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">数据集</text>
<text x="317" y="254.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">3</text>
<path d="M526 209L526 259" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="544" y="217.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">有效点</text>
<text x="543" y="254.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">5,400</text>
<path d="M752 209L752 259" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="770" y="217.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">处理方式</text>
<text x="769" y="254.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">联合</text>
<path d="M978 209L978 259" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="996" y="217.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">状态</text>
<text x="995" y="254.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.danger}">未就绪</text>
</g>
<text x="300" y="332.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">数据集与任务</text>
<g data-name="table">
<rect x="300" y="364" width="904" height="212" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="301" y="365" width="902" height="37" rx="7" fill="${c.soft}"/>
<text x="314" y="387.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">数据集</text>
<text x="549" y="387.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">点数</text>
<text x="677" y="387.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">仪器</text>
<text x="867" y="387.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">共享方式</text>
<text x="1068" y="387.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">校验</text>
<rect x="301" y="402" width="902" height="58" fill="${c.tint}"/>
<rect x="300" y="408" width="3" height="46" rx="1" fill="${c.accent}"/>
<path d="M301 402L1203 402" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="435.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P01  ·  Mo / Si</text>
<text x="549" y="435.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">1,800</text>
<text x="677" y="435.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Cu-Lab-01</text>
<text x="867" y="435.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">未设置</text>
${c.dark ? `<g data-name="badge · #FFBD71">` : `<g data-name="badge · #A15312">`}
${c.dark ? `<rect x="1063" y="419" width="132" height="24" rx="12" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="1063" y="419" width="132" height="24" rx="12" fill="#a15312" fill-opacity="0.079"/>`}
<text x="1129" y="435.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.warn}">待检查</text>
</g>
<path d="M301 460L1203 460" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="493.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P02  ·  Mo / Si</text>
<text x="549" y="493.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">1,800</text>
<text x="677" y="493.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Cu-Lab-01</text>
<text x="867" y="493.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">未设置</text>
${c.dark ? `<g data-name="badge · #FFBD71">` : `<g data-name="badge · #A15312">`}
${c.dark ? `<rect x="1063" y="477" width="132" height="24" rx="12" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="1063" y="477" width="132" height="24" rx="12" fill="#a15312" fill-opacity="0.079"/>`}
<text x="1129" y="493.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.warn}">待检查</text>
</g>
<path d="M301 518L1203 518" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="551.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P03  ·  Mo / Si</text>
<text x="549" y="551.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">1,800</text>
<text x="677" y="551.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Cu-Lab-01</text>
<text x="867" y="551.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">未设置</text>
${c.dark ? `<g data-name="badge · #FFBD71">` : `<g data-name="badge · #A15312">`}
${c.dark ? `<rect x="1063" y="535" width="132" height="24" rx="12" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="1063" y="535" width="132" height="24" rx="12" fill="#a15312" fill-opacity="0.079"/>`}
<text x="1129" y="551.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.warn}">待检查</text>
</g>
</g>
<text x="300" y="634.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">共享规则缺失</text>
<text x="300" y="694.235" text-anchor="start" font-size="15" font-weight="450" fill="${c.body}">请先选择两个或更多数据集，添加共同自由参数。</text>
<g data-name="action · 添加共享组">
<g data-name="btn · 添加共享组">
<rect x="1035" y="670" width="167" height="38" rx="8" fill="${c.tint}"/>
<path data-name="icon-plus" transform="translate(1070 680.5) scale(0.708)" d="M5 12h14M12 5v14" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1130.5" y="693.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.accent}">添加共享组</text>
</g>
</g>
<g data-name="info">
${c.dark ? `<rect x="300" y="800" width="904" height="68" rx="8" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="300" y="800" width="904" height="68" rx="8" fill="#b93e43" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(311.5 812.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.danger}" stroke-width="2"/>
<text x="339" y="838.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.danger}">联合拟合需要至少一条可用的共享规则。已暂停启动，请先在参数表中完成共享设置。</text>
</g>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">启动检查</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<g data-name="pairs">
<text x="1273" y="179.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">批量模式</text>
<text x="1575" y="179.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">联合</text>
<text x="1273" y="231.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">数据来源</text>
<text x="1575" y="231.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">已校验</text>
<text x="1273" y="283.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">结构</text>
<text x="1575" y="283.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo / Si  × 20</text>
<text x="1273" y="335.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">共享组</text>
<text x="1575" y="335.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">缺失</text>
<text x="1273" y="387.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">光源</text>
<text x="1575" y="387.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">单色 X 射线</text>
</g>
<path d="M1251 422L1599 422" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="1273" y="478.235" text-anchor="start" font-size="15" font-weight="580" fill="${c.ink}">显示高级选项</text>
<g data-name="switch">
<rect x="1544" y="464" width="32" height="18" rx="9" fill="${c.accent}"/>
<circle cx="1567" cy="473" r="6.8" fill="${c.base}"/>
</g>
<g data-name="info">
${c.dark ? `<rect x="1273" y="534" width="304" height="76" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="1273" y="534" width="304" height="76" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(1284.5 546.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1312" y="565.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">启动前重新校验当前项目中的</text>
<text x="1312" y="587.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">数据、参数和共享规则。</text>
</g>
<g data-name="action · 检查共享规则">
<g data-name="btn · 检查共享规则">
<rect x="1273" y="883" width="304" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-link" transform="translate(1369.5 893.5) scale(0.708)" d="M9 15l6-6M7 11l-2 2a4 4 0 0 0 6 6l2-2m-2-10 2-2a4 4 0 0 1 6 6l-2 2" fill="none" stroke="${c.primary}" stroke-width="2"/>
<text x="1437" y="906.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">检查共享规则</text>
</g>
</g>
`;

// 联合拟合校验通过
sheets["joint-ready"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-4}}
${c.dark ? `` : `<rect x="273" y="90" width="958" height="860" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="860" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="860" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="131.631" text-anchor="start" font-size="19" font-weight="620" fill="${c.ink}">联合拟合检查</text>
<text x="1204" y="129.886" text-anchor="end" font-size="14" font-weight="490" fill="${c.mute}">Mo / Si   /   导入批次 03</text>
<path d="M274 161L1230 161" fill="none" stroke="${c.stroke}" stroke-width="1"/>
{{common-batch-9}}
<g data-name="topactions">
<rect x="1260" y="6" width="338" height="56" fill="${c.base}"/>
<g data-name="action · 导出">
<rect x="1276" y="15" width="108" height="38" rx="8" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="1330" y="38.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.subtle}">导出</text>
</g>
<g data-name="action · 开始拟合">
<g data-name="btn · 开始拟合">
<rect x="1397" y="15" width="178" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-play" transform="translate(1444.5 25.5) scale(0.708)" d="M6 4l13 8-13 8z" fill="${c.primary}" stroke="${c.primary}" stroke-width="2"/>
<text x="1498" y="38.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">开始拟合</text>
</g>
</g>
</g>
<rect x="1185" y="970" width="215" height="28" fill="${c.base}"/>
<circle cx="1207" cy="984" r="3" fill="${c.accent}"/>
<text x="1219" y="988.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">就绪</text>
<g data-name="strip">
<rect x="300" y="190" width="904" height="88" rx="9" fill="${c.soft}"/>
<text x="318" y="217.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">数据集</text>
<text x="317" y="254.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">3</text>
<path d="M526 209L526 259" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="544" y="217.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">有效点</text>
<text x="543" y="254.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">5,400</text>
<path d="M752 209L752 259" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="770" y="217.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">处理方式</text>
<text x="769" y="254.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">联合</text>
<path d="M978 209L978 259" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="996" y="217.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">状态</text>
<text x="995" y="254.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.accent}">准备就绪</text>
</g>
<text x="300" y="332.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">数据集与任务</text>
<g data-name="table">
<rect x="300" y="364" width="904" height="212" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="301" y="365" width="902" height="37" rx="7" fill="${c.soft}"/>
<text x="314" y="387.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">数据集</text>
<text x="549" y="387.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">点数</text>
<text x="677" y="387.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">仪器</text>
<text x="867" y="387.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">共享方式</text>
<text x="1068" y="387.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">校验</text>
<rect x="301" y="402" width="902" height="58" fill="${c.tint}"/>
<rect x="300" y="408" width="3" height="46" rx="1" fill="${c.accent}"/>
<path d="M301 402L1203 402" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="435.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P01  ·  Mo / Si</text>
<text x="549" y="435.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">1,800</text>
<text x="677" y="435.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Cu-Lab-01</text>
<text x="867" y="435.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">3 个共享组</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="1063" y="419" width="132" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="1063" y="419" width="132" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="1129" y="435.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">可运行</text>
</g>
<path d="M301 460L1203 460" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="493.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P02  ·  Mo / Si</text>
<text x="549" y="493.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">1,800</text>
<text x="677" y="493.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Cu-Lab-01</text>
<text x="867" y="493.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">3 个共享组</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="1063" y="477" width="132" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="1063" y="477" width="132" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="1129" y="493.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">可运行</text>
</g>
<path d="M301 518L1203 518" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="551.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P03  ·  Mo / Si</text>
<text x="549" y="551.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">1,800</text>
<text x="677" y="551.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Cu-Lab-01</text>
<text x="867" y="551.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">3 个共享组</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="1063" y="535" width="132" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="1063" y="535" width="132" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="1129" y="551.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">可运行</text>
</g>
</g>
<text x="300" y="634.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">共享规则已通过检查</text>
${c.dark ? `<g data-name="badge · #56DFCA">` : `<g data-name="badge · #007B73">`}
${c.dark ? `<rect x="300" y="688" width="197" height="24" rx="12" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="300" y="688" width="197" height="24" rx="12" fill="#007b73" fill-opacity="0.079"/>`}
<text x="398.5" y="704.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">Mo  ·  密度</text>
</g>
${c.dark ? `<g data-name="badge · #56DFCA">` : `<g data-name="badge · #007B73">`}
${c.dark ? `<rect x="520" y="688" width="197" height="24" rx="12" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="520" y="688" width="197" height="24" rx="12" fill="#007b73" fill-opacity="0.079"/>`}
<text x="618.5" y="704.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">Si  ·  密度</text>
</g>
${c.dark ? `<g data-name="badge · #56DFCA">` : `<g data-name="badge · #007B73">`}
${c.dark ? `<rect x="740" y="688" width="197" height="24" rx="12" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="740" y="688" width="197" height="24" rx="12" fill="#007b73" fill-opacity="0.079"/>`}
<text x="838.5" y="704.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">Mo  ·  粗糙度</text>
</g>
<g data-name="info">
${c.dark ? `<rect x="300" y="800" width="904" height="68" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="300" y="800" width="904" height="68" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(311.5 812.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="339" y="838.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">三个共享组的参数、单位与可行范围一致。仪器标识、分辨率域和足迹模型均兼容。</text>
</g>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">启动检查</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<g data-name="pairs">
<text x="1273" y="179.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">批量模式</text>
<text x="1575" y="179.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">联合</text>
<text x="1273" y="231.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">数据来源</text>
<text x="1575" y="231.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">已校验</text>
<text x="1273" y="283.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">结构</text>
<text x="1575" y="283.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo / Si  × 20</text>
<text x="1273" y="335.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">共享组</text>
<text x="1575" y="335.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">3</text>
<text x="1273" y="387.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">光源</text>
<text x="1575" y="387.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">单色 X 射线</text>
</g>
<path d="M1251 422L1599 422" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="1273" y="478.235" text-anchor="start" font-size="15" font-weight="580" fill="${c.ink}">显示高级选项</text>
<g data-name="switch">
<rect x="1544" y="464" width="32" height="18" rx="9" fill="${c.accent}"/>
<circle cx="1567" cy="473" r="6.8" fill="${c.base}"/>
</g>
<g data-name="info">
${c.dark ? `<rect x="1273" y="534" width="304" height="76" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="1273" y="534" width="304" height="76" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(1284.5 546.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1312" y="565.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">启动前重新校验当前项目中的</text>
<text x="1312" y="587.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">数据、参数和共享规则。</text>
</g>
<g data-name="action · 开始拟合">
<g data-name="btn · 开始拟合">
<rect x="1273" y="883" width="304" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-play" transform="translate(1383.5 893.5) scale(0.708)" d="M6 4l13 8-13 8z" fill="${c.primary}" stroke="${c.primary}" stroke-width="2"/>
<text x="1437" y="906.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">开始拟合</text>
</g>
</g>
`;

// 自动批量运行
sheets["batch"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-4}}
${c.dark ? `` : `<rect x="273" y="90" width="958" height="860" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="860" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="860" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="131.631" text-anchor="start" font-size="19" font-weight="620" fill="${c.ink}">批量拟合</text>
<text x="1204" y="129.886" text-anchor="end" font-size="14" font-weight="490" fill="${c.mute}">Mo / Si   /   导入批次 03</text>
<path d="M274 161L1230 161" fill="none" stroke="${c.stroke}" stroke-width="1"/>
{{common-batch-9}}
<g data-name="tabs">
<rect x="685" y="18" width="230" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="688" y="21" width="112" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="744" y="38.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">独立拟合</text>
<text x="856" y="38.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">联合拟合</text>
</g>
<g data-name="topactions">
<rect x="1260" y="6" width="338" height="56" fill="${c.base}"/>
<g data-name="action · 导出">
<rect x="1276" y="15" width="108" height="38" rx="8" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="1330" y="38.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.subtle}">导出</text>
</g>
<g data-name="action · 暂停拟合">
<g data-name="btn · 暂停拟合">
<rect x="1397" y="15" width="178" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-pause" transform="translate(1444.5 25.5) scale(0.708)" d="M8 5v14M16 5v14" fill="none" stroke="${c.primary}" stroke-width="2"/>
<text x="1498" y="38.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">暂停拟合</text>
</g>
</g>
</g>
<rect x="1185" y="970" width="215" height="28" fill="${c.base}"/>
<circle cx="1207" cy="984" r="3" fill="${c.accent}"/>
<text x="1219" y="988.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">正在计算</text>
<g data-name="strip">
<rect x="300" y="190" width="904" height="88" rx="9" fill="${c.soft}"/>
<text x="318" y="217.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">数据集</text>
<text x="317" y="254.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">3</text>
<path d="M526 209L526 259" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="544" y="217.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">有效点</text>
<text x="543" y="254.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">5,400</text>
<path d="M752 209L752 259" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="770" y="217.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">处理方式</text>
<text x="769" y="254.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">自动分组</text>
<path d="M978 209L978 259" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="996" y="217.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">总体进度</text>
<text x="995" y="254.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.accent}">62.4%</text>
</g>
<text x="300" y="332.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">数据集与任务</text>
<g data-name="table">
<rect x="300" y="366" width="904" height="212" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="301" y="367" width="902" height="37" rx="7" fill="${c.soft}"/>
<text x="314" y="389.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">数据集</text>
<text x="521" y="389.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">阶段</text>
<text x="710" y="389.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">进度</text>
<text x="910" y="389.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">当前状态</text>
<text x="1078" y="389.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">统计成员</text>
<path d="M301 404L1203 404" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="437.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P01  ·  Mo / Si</text>
<text x="521" y="437.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">预拟合</text>
<text x="710" y="437.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">80 / 80</text>
${c.dark ? `<g data-name="badge · #56DFCA">` : `<g data-name="badge · #007B73">`}
${c.dark ? `<rect x="905" y="421" width="150" height="24" rx="12" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="905" y="421" width="150" height="24" rx="12" fill="#007b73" fill-opacity="0.079"/>`}
<text x="980" y="437.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">等待精修</text>
</g>
<text x="1078" y="437.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">待判定</text>
<rect x="301" y="462" width="902" height="58" fill="${c.tint}"/>
<rect x="300" y="468" width="3" height="46" rx="1" fill="${c.accent}"/>
<path d="M301 462L1203 462" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="495.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P02  ·  Mo / Si</text>
<text x="521" y="495.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">预拟合</text>
<text x="710" y="495.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">56 / 80</text>
${c.dark ? `<g data-name="badge · #56DFCA">` : `<g data-name="badge · #007B73">`}
${c.dark ? `<rect x="905" y="479" width="150" height="24" rx="12" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="905" y="479" width="150" height="24" rx="12" fill="#007b73" fill-opacity="0.079"/>`}
<text x="980" y="495.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">计算中</text>
</g>
<text x="1078" y="495.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">待判定</text>
<path d="M301 520L1203 520" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="553.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P03  ·  Mo / Si</text>
<text x="521" y="553.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">隔离重拟合</text>
<text x="710" y="553.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">14 / 80</text>
${c.dark ? `<g data-name="badge · #56DFCA">` : `<g data-name="badge · #007B73">`}
${c.dark ? `<rect x="905" y="537" width="150" height="24" rx="12" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="905" y="537" width="150" height="24" rx="12" fill="#007b73" fill-opacity="0.079"/>`}
<text x="980" y="553.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">计算中</text>
</g>
<text x="1078" y="553.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">待判定</text>
</g>
<text x="300" y="635.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">P02   ·   当前数据快照</text>
<g data-name="spark">
<defs><linearGradient id="xf-batch-6" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="673" y2="831">
<stop offset="0" stop-color="${c.blue}" stop-opacity="0.18"/>
<stop offset="1" stop-color="${c.blue}" stop-opacity="0.015"/>
</linearGradient></defs>
<polygon points="{{p57}}" fill="url(#xf-batch-6)"/>
<polyline points="{{p58}}" fill="none" stroke="${c.blue}" stroke-width="1.3"/>
</g>
<path d="M304 842L1194 842" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="880.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">0.08°</text>
<text x="1154" y="880.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">12.00°</text>
<text x="752" y="881.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">散射角 2θ</text>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">运行详情</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<g data-name="pairs">
<text x="1273" y="179.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">批量模式</text>
<text x="1575" y="179.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">独立</text>
<text x="1273" y="231.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">数据来源</text>
<text x="1575" y="231.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">已校验</text>
<text x="1273" y="283.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">结构</text>
<text x="1575" y="283.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo / Si  × 20</text>
<text x="1273" y="335.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">共享组</text>
<text x="1575" y="335.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">按自动分组</text>
<text x="1273" y="387.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">光源</text>
<text x="1575" y="387.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">单色 X 射线</text>
</g>
<path d="M1251 422L1599 422" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="pairs">
<text x="1273" y="480.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">已用时间</text>
<text x="1575" y="480.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">02:46</text>
<text x="1273" y="533.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">检查点</text>
<text x="1575" y="533.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">已发布</text>
<text x="1273" y="586.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">阶段</text>
<text x="1575" y="586.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">预拟合</text>
</g>
<g data-name="action · 跳过本阶段">
<g data-name="btn · 跳过本阶段">
<rect x="1273" y="825" width="304" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-arrow" transform="translate(1376.5 835.5) scale(0.708)" d="M4 12h16M14 6l6 6-6 6" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1437" y="848.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">跳过本阶段</text>
</g>
</g>
<g data-name="action · 停止拟合">
<g data-name="btn · 停止拟合">
<rect x="1273" y="885" width="304" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-stop" transform="translate(1383.5 895.5) scale(0.708)" d="M5 5h14v14H5z" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1437" y="908.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">停止拟合</text>
</g>
</g>
`;

// 联合精修运行
sheets["joint"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-4}}
${c.dark ? `` : `<rect x="273" y="90" width="958" height="860" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="860" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="860" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="131.631" text-anchor="start" font-size="19" font-weight="620" fill="${c.ink}">联合拟合</text>
<text x="1204" y="129.886" text-anchor="end" font-size="14" font-weight="490" fill="${c.mute}">Mo / Si   /   导入批次 03</text>
<path d="M274 161L1230 161" fill="none" stroke="${c.stroke}" stroke-width="1"/>
{{common-batch-9}}
<g data-name="topactions">
<rect x="1260" y="6" width="338" height="56" fill="${c.base}"/>
<g data-name="action · 导出">
<rect x="1276" y="15" width="108" height="38" rx="8" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="1330" y="38.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.subtle}">导出</text>
</g>
<g data-name="action · 暂停拟合">
<g data-name="btn · 暂停拟合">
<rect x="1397" y="15" width="178" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-pause" transform="translate(1444.5 25.5) scale(0.708)" d="M8 5v14M16 5v14" fill="none" stroke="${c.primary}" stroke-width="2"/>
<text x="1498" y="38.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">暂停拟合</text>
</g>
</g>
</g>
<rect x="1185" y="970" width="215" height="28" fill="${c.base}"/>
<circle cx="1207" cy="984" r="3" fill="${c.accent}"/>
<text x="1219" y="988.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">正在计算</text>
<g data-name="strip">
<rect x="300" y="190" width="904" height="88" rx="9" fill="${c.soft}"/>
<text x="318" y="217.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">数据集</text>
<text x="317" y="254.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">3</text>
<path d="M526 209L526 259" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="544" y="217.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">有效点</text>
<text x="543" y="254.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">5,400</text>
<path d="M752 209L752 259" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="770" y="217.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">处理方式</text>
<text x="769" y="254.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">联合</text>
<path d="M978 209L978 259" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="996" y="217.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">总体进度</text>
<text x="995" y="254.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.accent}">62.4%</text>
</g>
<text x="300" y="332.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">数据集与任务</text>
<g data-name="table">
<rect x="300" y="366" width="904" height="212" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="301" y="367" width="902" height="37" rx="7" fill="${c.soft}"/>
<text x="314" y="389.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">数据集</text>
<text x="521" y="389.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">阶段</text>
<text x="710" y="389.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">进度</text>
<text x="910" y="389.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">当前状态</text>
<text x="1078" y="389.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">统计成员</text>
<path d="M301 404L1203 404" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="437.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P01  ·  Mo / Si</text>
<text x="521" y="437.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">联合精修</text>
<text x="710" y="437.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">156 / 250</text>
${c.dark ? `<g data-name="badge · #56DFCA">` : `<g data-name="badge · #007B73">`}
${c.dark ? `<rect x="905" y="421" width="150" height="24" rx="12" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="905" y="421" width="150" height="24" rx="12" fill="#007b73" fill-opacity="0.079"/>`}
<text x="980" y="437.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">计算中</text>
</g>
<text x="1078" y="437.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">待判定</text>
<rect x="301" y="462" width="902" height="58" fill="${c.tint}"/>
<rect x="300" y="468" width="3" height="46" rx="1" fill="${c.accent}"/>
<path d="M301 462L1203 462" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="495.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P02  ·  Mo / Si</text>
<text x="521" y="495.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">联合精修</text>
<text x="710" y="495.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">156 / 250</text>
${c.dark ? `<g data-name="badge · #56DFCA">` : `<g data-name="badge · #007B73">`}
${c.dark ? `<rect x="905" y="479" width="150" height="24" rx="12" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="905" y="479" width="150" height="24" rx="12" fill="#007b73" fill-opacity="0.079"/>`}
<text x="980" y="495.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">计算中</text>
</g>
<text x="1078" y="495.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">待判定</text>
<path d="M301 520L1203 520" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="553.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P03  ·  Mo / Si</text>
<text x="521" y="553.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">联合精修</text>
<text x="710" y="553.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">156 / 250</text>
${c.dark ? `<g data-name="badge · #56DFCA">` : `<g data-name="badge · #007B73">`}
${c.dark ? `<rect x="905" y="537" width="150" height="24" rx="12" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="905" y="537" width="150" height="24" rx="12" fill="#007b73" fill-opacity="0.079"/>`}
<text x="980" y="553.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">计算中</text>
</g>
<text x="1078" y="553.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">待判定</text>
</g>
<text x="300" y="635.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">P02   ·   当前数据快照</text>
<g data-name="spark">
<defs><linearGradient id="xf-joint-6" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="673" y2="831">
<stop offset="0" stop-color="${c.blue}" stop-opacity="0.18"/>
<stop offset="1" stop-color="${c.blue}" stop-opacity="0.015"/>
</linearGradient></defs>
<polygon points="{{p57}}" fill="url(#xf-joint-6)"/>
<polyline points="{{p58}}" fill="none" stroke="${c.blue}" stroke-width="1.3"/>
</g>
<path d="M304 842L1194 842" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="880.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">0.08°</text>
<text x="1154" y="880.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">12.00°</text>
<text x="752" y="881.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">散射角 2θ</text>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">运行详情</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<g data-name="pairs">
<text x="1273" y="179.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">批量模式</text>
<text x="1575" y="179.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">联合</text>
<text x="1273" y="231.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">数据来源</text>
<text x="1575" y="231.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">已校验</text>
<text x="1273" y="283.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">结构</text>
<text x="1575" y="283.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo / Si  × 20</text>
<text x="1273" y="335.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">共享组</text>
<text x="1575" y="335.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">3</text>
<text x="1273" y="387.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">光源</text>
<text x="1575" y="387.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">单色 X 射线</text>
</g>
<path d="M1251 422L1599 422" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="pairs">
<text x="1273" y="480.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">已用时间</text>
<text x="1575" y="480.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">02:46</text>
<text x="1273" y="533.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">检查点</text>
<text x="1575" y="533.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">已发布</text>
<text x="1273" y="586.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">阶段</text>
<text x="1575" y="586.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">联合精修</text>
</g>
<g data-name="action · 跳过本阶段">
<g data-name="btn · 跳过本阶段">
<rect x="1273" y="825" width="304" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-arrow" transform="translate(1376.5 835.5) scale(0.708)" d="M4 12h16M14 6l6 6-6 6" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1437" y="848.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">跳过本阶段</text>
</g>
</g>
<g data-name="action · 停止拟合">
<g data-name="btn · 停止拟合">
<rect x="1273" y="885" width="304" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-stop" transform="translate(1383.5 895.5) scale(0.708)" d="M5 5h14v14H5z" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1437" y="908.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">停止拟合</text>
</g>
</g>
`;

// 暂停与继续
sheets["pause"] = c => `
<g data-layer="backdrop">
{{progress}}
</g>
<rect x="275" y="90" width="954" height="296" rx="12" fill="${c.base}"/>
<rect x="1251" y="71" width="349" height="894" fill="${c.base}"/>
<text x="301" y="132.631" text-anchor="start" font-size="19" font-weight="620" fill="${c.ink}">拟合进度</text>
${c.dark ? `<g data-name="badge · #56DFCA">` : `<g data-name="badge · #007B73">`}
${c.dark ? `<rect x="414" y="114" width="137" height="24" rx="12" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="414" y="114" width="137" height="24" rx="12" fill="#007b73" fill-opacity="0.079"/>`}
<text x="482.5" y="130.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">已暂停</text>
</g>
<text x="1021" y="130.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">mo-si-periodic  ·  1,800 点</text>
<g data-name="strip">
<rect x="301" y="166" width="903" height="88" rx="9" fill="${c.soft}"/>
<text x="319" y="193.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">最近进度</text>
<text x="318" y="230.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">62.4%</text>
<path d="M526.75 185L526.75 235" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="544.75" y="193.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">最优目标函数 J</text>
<text x="543.75" y="230.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0.0938</text>
<path d="M752.5 185L752.5 235" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="770.5" y="193.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">最近阶段</text>
<text x="769.5" y="230.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">D  /  共 9 阶段</text>
<path d="M978.25 185L978.25 235" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="996.25" y="193.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">已用时间</text>
<text x="995.25" y="230.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">02:46</text>
</g>
<rect x="301" y="280" width="901" height="6" rx="3" fill="${c.stroke}"/>
<rect x="301" y="280" width="562" height="6" rx="3" fill="${c.accent}"/>
<g data-name="info">
${c.dark ? `<rect x="301" y="312" width="902" height="52" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="301" y="312" width="902" height="52" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(312.5 324.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="340" y="342.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">计算已停在安全检查点。已完成的阶段和当前最优值会保留。</text>
</g>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">计算记录</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<g data-name="pairs">
<text x="1273" y="177.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">拟合方式</text>
<text x="1575" y="177.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">独立拟合</text>
<text x="1273" y="229.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">最新阶段</text>
<text x="1575" y="229.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">粗糙度与仪器精修</text>
<text x="1273" y="281.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">最近检查点</text>
<text x="1575" y="281.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">阶段 D</text>
<text x="1273" y="333.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">种子</text>
<text x="1575" y="333.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">2301</text>
<text x="1273" y="385.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">数据源</text>
<text x="1575" y="385.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">已校验</text>
</g>
<path d="M1251 435L1599 435" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="1273" y="484.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">阶段记录</text>
<path data-name="icon-ok" transform="translate(1275 530) scale(0.75)" d="M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M8 12l3 3 5-6" fill="none" stroke="${c.green}" stroke-width="1.85"/>
<text x="1304" y="543.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">初筛候选</text>
<text x="1575" y="543.537" text-anchor="end" font-size="13" font-weight="490" fill="${c.mute}">完成</text>
<path data-name="icon-ok" transform="translate(1275 581) scale(0.75)" d="M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M8 12l3 3 5-6" fill="none" stroke="${c.green}" stroke-width="1.85"/>
<text x="1304" y="594.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">全局搜索</text>
<text x="1575" y="594.537" text-anchor="end" font-size="13" font-weight="490" fill="${c.mute}">完成</text>
<path data-name="icon-ok" transform="translate(1275 632) scale(0.75)" d="M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M8 12l3 3 5-6" fill="none" stroke="${c.green}" stroke-width="1.85"/>
<text x="1304" y="645.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">密度精修</text>
<text x="1575" y="645.537" text-anchor="end" font-size="13" font-weight="490" fill="${c.mute}">完成</text>
<path data-name="icon-info" transform="translate(1275 683) scale(0.75)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="1304" y="696.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">粗糙度与仪器精修</text>
<text x="1575" y="696.537" text-anchor="end" font-size="13" font-weight="490" fill="${c.accent}">已暂停</text>
<g data-name="topactions">
<rect x="1260" y="6" width="338" height="56" fill="${c.base}"/>
<g data-name="action · 导出">
<rect x="1276" y="15" width="108" height="38" rx="8" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="1330" y="38.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.subtle}">导出</text>
</g>
<g data-name="action · 继续拟合">
<g data-name="btn · 继续拟合">
<rect x="1397" y="15" width="178" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-play" transform="translate(1444.5 25.5) scale(0.708)" d="M6 4l13 8-13 8z" fill="${c.primary}" stroke="${c.primary}" stroke-width="2"/>
<text x="1498" y="38.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">继续拟合</text>
</g>
</g>
</g>
<g data-name="action · 停止拟合">
<g data-name="btn · 停止拟合">
<rect x="1273" y="887" width="304" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1425" y="910.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">停止拟合</text>
</g>
</g>
<rect x="1185" y="970" width="215" height="28" fill="${c.base}"/>
<circle cx="1207" cy="984" r="3" fill="${c.accent}"/>
<text x="1219" y="988.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">已暂停</text>
`;

// 跳过当前阶段
sheets["skip"] = c => `
<g data-layer="backdrop">
{{progress}}
</g>
<rect x="275" y="90" width="954" height="296" rx="12" fill="${c.base}"/>
<rect x="1251" y="71" width="349" height="894" fill="${c.base}"/>
<text x="301" y="132.631" text-anchor="start" font-size="19" font-weight="620" fill="${c.ink}">拟合进度</text>
${c.dark ? `<g data-name="badge · #FFBD71">` : `<g data-name="badge · #A15312">`}
${c.dark ? `<rect x="414" y="114" width="137" height="24" rx="12" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="414" y="114" width="137" height="24" rx="12" fill="#a15312" fill-opacity="0.079"/>`}
<text x="482.5" y="130.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.warn}">正在跳过</text>
</g>
<text x="1021" y="130.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">mo-si-periodic  ·  1,800 点</text>
<g data-name="strip">
<rect x="301" y="166" width="903" height="88" rx="9" fill="${c.soft}"/>
<text x="319" y="193.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">最近进度</text>
<text x="318" y="230.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">62.4%</text>
<path d="M526.75 185L526.75 235" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="544.75" y="193.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">最优目标函数 J</text>
<text x="543.75" y="230.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0.0938</text>
<path d="M752.5 185L752.5 235" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="770.5" y="193.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">最近阶段</text>
<text x="769.5" y="230.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">D  /  共 9 阶段</text>
<path d="M978.25 185L978.25 235" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="996.25" y="193.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">已用时间</text>
<text x="995.25" y="230.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">02:46</text>
</g>
<rect x="301" y="280" width="901" height="6" rx="3" fill="${c.stroke}"/>
<rect x="301" y="280" width="562" height="6" rx="3" fill="${c.warn}"/>
<g data-name="info">
${c.dark ? `<rect x="301" y="312" width="902" height="52" rx="8" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="301" y="312" width="902" height="52" rx="8" fill="#a15312" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(312.5 324.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.warn}" stroke-width="2"/>
<text x="340" y="342.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.warn}">已请求跳过本阶段。结束当前操作后会继续下一阶段。</text>
</g>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">计算记录</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<g data-name="pairs">
<text x="1273" y="177.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">拟合方式</text>
<text x="1575" y="177.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">独立拟合</text>
<text x="1273" y="229.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">最新阶段</text>
<text x="1575" y="229.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">粗糙度与仪器精修</text>
<text x="1273" y="281.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">最近检查点</text>
<text x="1575" y="281.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">阶段 D</text>
<text x="1273" y="333.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">种子</text>
<text x="1575" y="333.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">2301</text>
<text x="1273" y="385.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">数据源</text>
<text x="1575" y="385.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">已校验</text>
</g>
<path d="M1251 435L1599 435" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="1273" y="484.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">阶段记录</text>
<path data-name="icon-ok" transform="translate(1275 530) scale(0.75)" d="M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M8 12l3 3 5-6" fill="none" stroke="${c.green}" stroke-width="1.85"/>
<text x="1304" y="543.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">初筛候选</text>
<text x="1575" y="543.537" text-anchor="end" font-size="13" font-weight="490" fill="${c.mute}">完成</text>
<path data-name="icon-ok" transform="translate(1275 581) scale(0.75)" d="M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M8 12l3 3 5-6" fill="none" stroke="${c.green}" stroke-width="1.85"/>
<text x="1304" y="594.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">全局搜索</text>
<text x="1575" y="594.537" text-anchor="end" font-size="13" font-weight="490" fill="${c.mute}">完成</text>
<path data-name="icon-ok" transform="translate(1275 632) scale(0.75)" d="M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M8 12l3 3 5-6" fill="none" stroke="${c.green}" stroke-width="1.85"/>
<text x="1304" y="645.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">密度精修</text>
<text x="1575" y="645.537" text-anchor="end" font-size="13" font-weight="490" fill="${c.mute}">完成</text>
<path data-name="icon-info" transform="translate(1275 683) scale(0.75)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.warn}" stroke-width="1.85"/>
<text x="1304" y="696.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">粗糙度与仪器精修</text>
<text x="1575" y="696.537" text-anchor="end" font-size="13" font-weight="490" fill="${c.warn}">正在跳过</text>
<g data-name="topactions">
<rect x="1260" y="6" width="338" height="56" fill="${c.base}"/>
<g data-name="action · 导出">
<rect x="1276" y="15" width="108" height="38" rx="8" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="1330" y="38.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.subtle}">导出</text>
</g>
<g data-name="action · 正在跳过">
<rect x="1397" y="15" width="178" height="38" rx="8" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="1486" y="38.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.subtle}">正在跳过</text>
</g>
</g>
<g data-name="action · 停止拟合">
<g data-name="btn · 停止拟合">
<rect x="1273" y="887" width="304" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1425" y="910.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">停止拟合</text>
</g>
</g>
<rect x="1185" y="970" width="215" height="28" fill="${c.base}"/>
<circle cx="1207" cy="984" r="3" fill="${c.warn}"/>
<text x="1219" y="988.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">正在跳过</text>
`;

// 正在停止
sheets["stopping"] = c => `
<g data-layer="backdrop">
{{progress}}
</g>
<rect x="275" y="90" width="954" height="296" rx="12" fill="${c.base}"/>
<rect x="1251" y="71" width="349" height="894" fill="${c.base}"/>
<text x="301" y="132.631" text-anchor="start" font-size="19" font-weight="620" fill="${c.ink}">拟合进度</text>
${c.dark ? `<g data-name="badge · #FFBD71">` : `<g data-name="badge · #A15312">`}
${c.dark ? `<rect x="414" y="114" width="137" height="24" rx="12" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="414" y="114" width="137" height="24" rx="12" fill="#a15312" fill-opacity="0.079"/>`}
<text x="482.5" y="130.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.warn}">停止中</text>
</g>
<text x="1021" y="130.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">mo-si-periodic  ·  1,800 点</text>
<g data-name="strip">
<rect x="301" y="166" width="903" height="88" rx="9" fill="${c.soft}"/>
<text x="319" y="193.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">最近进度</text>
<text x="318" y="230.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">62.4%</text>
<path d="M526.75 185L526.75 235" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="544.75" y="193.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">最优目标函数 J</text>
<text x="543.75" y="230.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0.0938</text>
<path d="M752.5 185L752.5 235" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="770.5" y="193.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">最近阶段</text>
<text x="769.5" y="230.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">D  /  共 9 阶段</text>
<path d="M978.25 185L978.25 235" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="996.25" y="193.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">已用时间</text>
<text x="995.25" y="230.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">02:46</text>
</g>
<rect x="301" y="280" width="901" height="6" rx="3" fill="${c.stroke}"/>
<rect x="301" y="280" width="562" height="6" rx="3" fill="${c.warn}"/>
<g data-name="info">
${c.dark ? `<rect x="301" y="312" width="902" height="52" rx="8" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="301" y="312" width="902" height="52" rx="8" fill="#a15312" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(312.5 324.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.warn}" stroke-width="2"/>
<text x="340" y="342.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.warn}">已发送停止请求，正在等待后台计算退出。尚未完成的数据集不会生成新结果。</text>
</g>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">计算记录</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<g data-name="pairs">
<text x="1273" y="177.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">拟合方式</text>
<text x="1575" y="177.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">独立拟合</text>
<text x="1273" y="229.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">最新阶段</text>
<text x="1575" y="229.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">粗糙度与仪器精修</text>
<text x="1273" y="281.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">最近检查点</text>
<text x="1575" y="281.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">阶段 D</text>
<text x="1273" y="333.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">种子</text>
<text x="1575" y="333.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">2301</text>
<text x="1273" y="385.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">数据源</text>
<text x="1575" y="385.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">已校验</text>
</g>
<path d="M1251 435L1599 435" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="1273" y="484.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">阶段记录</text>
<path data-name="icon-ok" transform="translate(1275 530) scale(0.75)" d="M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M8 12l3 3 5-6" fill="none" stroke="${c.green}" stroke-width="1.85"/>
<text x="1304" y="543.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">初筛候选</text>
<text x="1575" y="543.537" text-anchor="end" font-size="13" font-weight="490" fill="${c.mute}">完成</text>
<path data-name="icon-ok" transform="translate(1275 581) scale(0.75)" d="M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M8 12l3 3 5-6" fill="none" stroke="${c.green}" stroke-width="1.85"/>
<text x="1304" y="594.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">全局搜索</text>
<text x="1575" y="594.537" text-anchor="end" font-size="13" font-weight="490" fill="${c.mute}">完成</text>
<path data-name="icon-ok" transform="translate(1275 632) scale(0.75)" d="M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M8 12l3 3 5-6" fill="none" stroke="${c.green}" stroke-width="1.85"/>
<text x="1304" y="645.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">密度精修</text>
<text x="1575" y="645.537" text-anchor="end" font-size="13" font-weight="490" fill="${c.mute}">完成</text>
<path data-name="icon-info" transform="translate(1275 683) scale(0.75)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.warn}" stroke-width="1.85"/>
<text x="1304" y="696.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">粗糙度与仪器精修</text>
<text x="1575" y="696.537" text-anchor="end" font-size="13" font-weight="490" fill="${c.warn}">停止中</text>
<g data-name="topactions">
<rect x="1260" y="6" width="338" height="56" fill="${c.base}"/>
<g data-name="action · 导出">
<rect x="1276" y="15" width="108" height="38" rx="8" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="1330" y="38.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.subtle}">导出</text>
</g>
<g data-name="action · 停止中">
<rect x="1397" y="15" width="178" height="38" rx="8" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="1486" y="38.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.subtle}">停止中</text>
</g>
</g>
<g data-name="action · 强制停止拟合">
<g data-name="btn · 强制停止拟合">
<rect x="1273" y="887" width="304" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1425" y="910.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">强制停止拟合</text>
</g>
</g>
<rect x="1185" y="970" width="215" height="28" fill="${c.base}"/>
<circle cx="1207" cy="984" r="3" fill="${c.warn}"/>
<text x="1219" y="988.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">停止中</text>
`;

// 检查点恢复
sheets["resume"] = c => `
<g data-layer="backdrop">
{{progress}}
</g>
<rect x="275" y="90" width="954" height="296" rx="12" fill="${c.base}"/>
<rect x="1251" y="71" width="349" height="894" fill="${c.base}"/>
<text x="301" y="132.631" text-anchor="start" font-size="19" font-weight="620" fill="${c.ink}">拟合进度</text>
${c.dark ? `<g data-name="badge · #56DFCA">` : `<g data-name="badge · #007B73">`}
${c.dark ? `<rect x="414" y="114" width="137" height="24" rx="12" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="414" y="114" width="137" height="24" rx="12" fill="#007b73" fill-opacity="0.079"/>`}
<text x="482.5" y="130.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">检查点可用</text>
</g>
<text x="1021" y="130.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">mo-si-periodic  ·  1,800 点</text>
<g data-name="strip">
<rect x="301" y="166" width="903" height="88" rx="9" fill="${c.soft}"/>
<text x="319" y="193.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">最近进度</text>
<text x="318" y="230.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">62.4%</text>
<path d="M526.75 185L526.75 235" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="544.75" y="193.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">最优目标函数 J</text>
<text x="543.75" y="230.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0.0938</text>
<path d="M752.5 185L752.5 235" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="770.5" y="193.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">最近阶段</text>
<text x="769.5" y="230.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">D  /  共 9 阶段</text>
<path d="M978.25 185L978.25 235" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="996.25" y="193.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">已用时间</text>
<text x="995.25" y="230.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">02:46</text>
</g>
<rect x="301" y="280" width="901" height="6" rx="3" fill="${c.stroke}"/>
<rect x="301" y="280" width="562" height="6" rx="3" fill="${c.accent}"/>
<g data-name="info">
${c.dark ? `<rect x="301" y="312" width="902" height="52" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="301" y="312" width="902" height="52" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(312.5 324.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="340" y="342.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">已校验数据、结构、参数、候选顺序和随机种子。继续拟合会从此处恢复。</text>
</g>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">计算记录</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<g data-name="pairs">
<text x="1273" y="177.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">拟合方式</text>
<text x="1575" y="177.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">独立拟合</text>
<text x="1273" y="229.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">最新阶段</text>
<text x="1575" y="229.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">粗糙度与仪器精修</text>
<text x="1273" y="281.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">最近检查点</text>
<text x="1575" y="281.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">阶段 D</text>
<text x="1273" y="333.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">种子</text>
<text x="1575" y="333.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">2301</text>
<text x="1273" y="385.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">数据源</text>
<text x="1575" y="385.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">已校验</text>
</g>
<path d="M1251 435L1599 435" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="1273" y="484.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">阶段记录</text>
<path data-name="icon-ok" transform="translate(1275 530) scale(0.75)" d="M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M8 12l3 3 5-6" fill="none" stroke="${c.green}" stroke-width="1.85"/>
<text x="1304" y="543.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">初筛候选</text>
<text x="1575" y="543.537" text-anchor="end" font-size="13" font-weight="490" fill="${c.mute}">完成</text>
<path data-name="icon-ok" transform="translate(1275 581) scale(0.75)" d="M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M8 12l3 3 5-6" fill="none" stroke="${c.green}" stroke-width="1.85"/>
<text x="1304" y="594.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">全局搜索</text>
<text x="1575" y="594.537" text-anchor="end" font-size="13" font-weight="490" fill="${c.mute}">完成</text>
<path data-name="icon-ok" transform="translate(1275 632) scale(0.75)" d="M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M8 12l3 3 5-6" fill="none" stroke="${c.green}" stroke-width="1.85"/>
<text x="1304" y="645.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">密度精修</text>
<text x="1575" y="645.537" text-anchor="end" font-size="13" font-weight="490" fill="${c.mute}">完成</text>
<path data-name="icon-info" transform="translate(1275 683) scale(0.75)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="1304" y="696.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">粗糙度与仪器精修</text>
<text x="1575" y="696.537" text-anchor="end" font-size="13" font-weight="490" fill="${c.accent}">检查点可用</text>
<g data-name="topactions">
<rect x="1260" y="6" width="338" height="56" fill="${c.base}"/>
<g data-name="action · 导出">
<rect x="1276" y="15" width="108" height="38" rx="8" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="1330" y="38.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.subtle}">导出</text>
</g>
<g data-name="action · 继续拟合">
<g data-name="btn · 继续拟合">
<rect x="1397" y="15" width="178" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-play" transform="translate(1444.5 25.5) scale(0.708)" d="M6 4l13 8-13 8z" fill="${c.primary}" stroke="${c.primary}" stroke-width="2"/>
<text x="1498" y="38.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">继续拟合</text>
</g>
</g>
</g>
<g data-name="action · 从检查点继续">
<g data-name="btn · 从检查点继续">
<rect x="1273" y="887" width="304" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1425" y="910.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">从检查点继续</text>
</g>
</g>
<rect x="1185" y="970" width="215" height="28" fill="${c.base}"/>
<circle cx="1207" cy="984" r="3" fill="${c.accent}"/>
<text x="1219" y="988.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">检查点可用</text>
`;

// 拒绝不兼容检查点
sheets["mismatch"] = c => `
<g data-layer="backdrop">
{{progress}}
</g>
<rect x="275" y="90" width="954" height="296" rx="12" fill="${c.base}"/>
<rect x="1251" y="71" width="349" height="894" fill="${c.base}"/>
<text x="301" y="132.631" text-anchor="start" font-size="19" font-weight="620" fill="${c.ink}">拟合进度</text>
${c.dark ? `<g data-name="badge · #FF9D98">` : `<g data-name="badge · #B93E43">`}
${c.dark ? `<rect x="414" y="114" width="137" height="24" rx="12" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="414" y="114" width="137" height="24" rx="12" fill="#b93e43" fill-opacity="0.079"/>`}
<text x="482.5" y="130.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.danger}">检查点不兼容</text>
</g>
<text x="1021" y="130.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">mo-si-periodic  ·  1,800 点</text>
<g data-name="strip">
<rect x="301" y="166" width="903" height="88" rx="9" fill="${c.soft}"/>
<text x="319" y="193.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">最近进度</text>
<text x="318" y="230.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">62.4%</text>
<path d="M526.75 185L526.75 235" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="544.75" y="193.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">最优目标函数 J</text>
<text x="543.75" y="230.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0.0938</text>
<path d="M752.5 185L752.5 235" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="770.5" y="193.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">最近阶段</text>
<text x="769.5" y="230.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">D  /  共 9 阶段</text>
<path d="M978.25 185L978.25 235" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="996.25" y="193.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">已用时间</text>
<text x="995.25" y="230.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">02:46</text>
</g>
<rect x="301" y="280" width="901" height="6" rx="3" fill="${c.stroke}"/>
<rect x="301" y="280" width="562" height="6" rx="3" fill="${c.danger}"/>
<g data-name="info">
${c.dark ? `<rect x="301" y="312" width="902" height="52" rx="8" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="301" y="312" width="902" height="52" rx="8" fill="#b93e43" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(312.5 324.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.danger}" stroke-width="2"/>
<text x="340" y="342.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.danger}">当前结构与检查点中的结构不一致，无法继续。核对结构后重试，或重新拟合。</text>
</g>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">计算记录</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<g data-name="pairs">
<text x="1273" y="177.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">拟合方式</text>
<text x="1575" y="177.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">独立拟合</text>
<text x="1273" y="229.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">最新阶段</text>
<text x="1575" y="229.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">粗糙度与仪器精修</text>
<text x="1273" y="281.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">最近检查点</text>
<text x="1575" y="281.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">阶段 D</text>
<text x="1273" y="333.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">种子</text>
<text x="1575" y="333.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">2301</text>
<text x="1273" y="385.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">数据源</text>
<text x="1575" y="385.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">已校验</text>
</g>
<path d="M1251 435L1599 435" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="1273" y="484.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">阶段记录</text>
<path data-name="icon-ok" transform="translate(1275 530) scale(0.75)" d="M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M8 12l3 3 5-6" fill="none" stroke="${c.green}" stroke-width="1.85"/>
<text x="1304" y="543.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">初筛候选</text>
<text x="1575" y="543.537" text-anchor="end" font-size="13" font-weight="490" fill="${c.mute}">完成</text>
<path data-name="icon-ok" transform="translate(1275 581) scale(0.75)" d="M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M8 12l3 3 5-6" fill="none" stroke="${c.green}" stroke-width="1.85"/>
<text x="1304" y="594.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">全局搜索</text>
<text x="1575" y="594.537" text-anchor="end" font-size="13" font-weight="490" fill="${c.mute}">完成</text>
<path data-name="icon-ok" transform="translate(1275 632) scale(0.75)" d="M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M8 12l3 3 5-6" fill="none" stroke="${c.green}" stroke-width="1.85"/>
<text x="1304" y="645.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">密度精修</text>
<text x="1575" y="645.537" text-anchor="end" font-size="13" font-weight="490" fill="${c.mute}">完成</text>
<path data-name="icon-info" transform="translate(1275 683) scale(0.75)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.danger}" stroke-width="1.85"/>
<text x="1304" y="696.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">粗糙度与仪器精修</text>
<text x="1575" y="696.537" text-anchor="end" font-size="13" font-weight="490" fill="${c.danger}">检查点不兼容</text>
<g data-name="topactions">
<rect x="1260" y="6" width="338" height="56" fill="${c.base}"/>
<g data-name="action · 导出">
<rect x="1276" y="15" width="108" height="38" rx="8" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="1330" y="38.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.subtle}">导出</text>
</g>
<g data-name="action · 重新拟合">
<g data-name="btn · 重新拟合">
<rect x="1397" y="15" width="178" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-play" transform="translate(1444.5 25.5) scale(0.708)" d="M6 4l13 8-13 8z" fill="${c.primary}" stroke="${c.primary}" stroke-width="2"/>
<text x="1498" y="38.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">重新拟合</text>
</g>
</g>
</g>
<g data-name="action · 检查样品结构">
<g data-name="btn · 检查样品结构">
<rect x="1273" y="887" width="304" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1425" y="910.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">检查样品结构</text>
</g>
</g>
<rect x="1185" y="970" width="215" height="28" fill="${c.base}"/>
<circle cx="1207" cy="984" r="3" fill="${c.danger}"/>
<text x="1219" y="988.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">检查点不兼容</text>
`;

// 计算失败
sheets["worker"] = c => `
<g data-layer="backdrop">
{{progress}}
</g>
<rect x="275" y="90" width="954" height="296" rx="12" fill="${c.base}"/>
<rect x="1251" y="71" width="349" height="894" fill="${c.base}"/>
<text x="301" y="132.631" text-anchor="start" font-size="19" font-weight="620" fill="${c.ink}">拟合进度</text>
${c.dark ? `<g data-name="badge · #FF9D98">` : `<g data-name="badge · #B93E43">`}
${c.dark ? `<rect x="414" y="114" width="137" height="24" rx="12" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="414" y="114" width="137" height="24" rx="12" fill="#b93e43" fill-opacity="0.079"/>`}
<text x="482.5" y="130.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.danger}">拟合失败</text>
</g>
<text x="1021" y="130.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">mo-si-periodic  ·  1,800 点</text>
<g data-name="strip">
<rect x="301" y="166" width="903" height="88" rx="9" fill="${c.soft}"/>
<text x="319" y="193.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">最近进度</text>
<text x="318" y="230.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">62.4%</text>
<path d="M526.75 185L526.75 235" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="544.75" y="193.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">最优目标函数 J</text>
<text x="543.75" y="230.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0.0938</text>
<path d="M752.5 185L752.5 235" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="770.5" y="193.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">最近阶段</text>
<text x="769.5" y="230.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">D  /  共 9 阶段</text>
<path d="M978.25 185L978.25 235" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="996.25" y="193.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">已用时间</text>
<text x="995.25" y="230.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">02:46</text>
</g>
<rect x="301" y="280" width="901" height="6" rx="3" fill="${c.stroke}"/>
<rect x="301" y="280" width="562" height="6" rx="3" fill="${c.danger}"/>
<g data-name="info">
${c.dark ? `<rect x="301" y="312" width="902" height="52" rx="8" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="301" y="312" width="902" height="52" rx="8" fill="#b93e43" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(312.5 324.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.danger}" stroke-width="2"/>
<text x="340" y="342.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.danger}">WorkerError · process exited with code 1.  后台进程异常退出，未发布新的拟合结果。</text>
</g>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">计算记录</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<g data-name="pairs">
<text x="1273" y="177.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">拟合方式</text>
<text x="1575" y="177.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">独立拟合</text>
<text x="1273" y="229.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">最新阶段</text>
<text x="1575" y="229.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">粗糙度与仪器精修</text>
<text x="1273" y="281.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">最近检查点</text>
<text x="1575" y="281.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">阶段 D</text>
<text x="1273" y="333.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">种子</text>
<text x="1575" y="333.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">2301</text>
<text x="1273" y="385.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">数据源</text>
<text x="1575" y="385.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">已校验</text>
</g>
<path d="M1251 435L1599 435" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="1273" y="484.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">阶段记录</text>
<path data-name="icon-ok" transform="translate(1275 530) scale(0.75)" d="M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M8 12l3 3 5-6" fill="none" stroke="${c.green}" stroke-width="1.85"/>
<text x="1304" y="543.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">初筛候选</text>
<text x="1575" y="543.537" text-anchor="end" font-size="13" font-weight="490" fill="${c.mute}">完成</text>
<path data-name="icon-ok" transform="translate(1275 581) scale(0.75)" d="M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M8 12l3 3 5-6" fill="none" stroke="${c.green}" stroke-width="1.85"/>
<text x="1304" y="594.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">全局搜索</text>
<text x="1575" y="594.537" text-anchor="end" font-size="13" font-weight="490" fill="${c.mute}">完成</text>
<path data-name="icon-ok" transform="translate(1275 632) scale(0.75)" d="M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M8 12l3 3 5-6" fill="none" stroke="${c.green}" stroke-width="1.85"/>
<text x="1304" y="645.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">密度精修</text>
<text x="1575" y="645.537" text-anchor="end" font-size="13" font-weight="490" fill="${c.mute}">完成</text>
<path data-name="icon-info" transform="translate(1275 683) scale(0.75)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.danger}" stroke-width="1.85"/>
<text x="1304" y="696.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">粗糙度与仪器精修</text>
<text x="1575" y="696.537" text-anchor="end" font-size="13" font-weight="490" fill="${c.danger}">拟合失败</text>
<g data-name="topactions">
<rect x="1260" y="6" width="338" height="56" fill="${c.base}"/>
<g data-name="action · 导出">
<rect x="1276" y="15" width="108" height="38" rx="8" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="1330" y="38.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.subtle}">导出</text>
</g>
<g data-name="action · 重新拟合">
<g data-name="btn · 重新拟合">
<rect x="1397" y="15" width="178" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-play" transform="translate(1444.5 25.5) scale(0.708)" d="M6 4l13 8-13 8z" fill="${c.primary}" stroke="${c.primary}" stroke-width="2"/>
<text x="1498" y="38.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">重新拟合</text>
</g>
</g>
</g>
<g data-name="action · 检查拟合设置">
<g data-name="btn · 检查拟合设置">
<rect x="1273" y="887" width="304" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1425" y="910.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">检查拟合设置</text>
</g>
</g>
<rect x="1185" y="970" width="215" height="28" fill="${c.base}"/>
<circle cx="1207" cy="984" r="3" fill="${c.danger}"/>
<text x="1219" y="988.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">拟合失败</text>
`;
