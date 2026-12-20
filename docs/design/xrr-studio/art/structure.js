// 结构编辑

// 基底选中
sheets["stack-back"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-2}}
${c.dark ? `` : `<rect x="273" y="90" width="958" height="446" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="446" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="446" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="132.631" text-anchor="start" font-size="19" font-weight="620" fill="${c.ink}">样品结构</text>
<text x="424" y="130.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">入射侧  →  基底</text>
<g data-name="btn · 添加周期块">
<rect x="931" y="107" width="126" height="36" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-stack" transform="translate(945.5 116.5) scale(0.708)" d="m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1006" y="129.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">添加周期块</text>
</g>
<g data-name="btn · 添加膜层">
<rect x="1069" y="107" width="131" height="36" rx="8" fill="${c.tint}"/>
<path data-name="icon-plus" transform="translate(1093 116.5) scale(0.708)" d="M5 12h14M12 5v14" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1146.5" y="129.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.accent}">添加膜层</text>
</g>
<path d="M274 161L1230 161" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="table">
<rect x="300" y="185" width="699" height="320" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="301" y="186" width="697" height="37" rx="7" fill="${c.soft}"/>
<text x="314" y="208.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">顺序</text>
<text x="379" y="208.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">材料</text>
<text x="522" y="208.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">类型</text>
<text x="842" y="208.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">厚度 (nm)</text>
<text x="985" y="208.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">粗糙度 (nm)</text>
<path d="M301 223L998 223" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="251.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">01</text>
<text x="379" y="251.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Air</text>
<text x="522" y="251.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">入射介质</text>
<text x="842" y="251.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">∞</text>
<text x="985" y="251.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">—</text>
<path d="M301 270L998 270" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="298.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">02</text>
<text x="379" y="298.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">SiO₂</text>
<text x="522" y="298.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">保护层</text>
<text x="842" y="298.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.000</text>
<text x="985" y="298.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.250</text>
<path d="M301 317L998 317" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="345.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">03</text>
<text x="379" y="345.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo–Si</text>
<text x="522" y="345.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">梯度层</text>
<text x="842" y="345.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.500</text>
<text x="985" y="345.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.150</text>
<path d="M301 364L998 364" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="392.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">04</text>
<text x="379" y="392.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo / Si</text>
<text x="522" y="392.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">周期块  × 20</text>
<text x="842" y="392.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">140.000</text>
<text x="985" y="392.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.200</text>
<path d="M301 411L998 411" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="439.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">05</text>
<text x="379" y="439.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">SiO₂</text>
<text x="522" y="439.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">自动氧化层</text>
<text x="842" y="439.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">1.600</text>
<text x="985" y="439.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.300</text>
<rect x="301" y="458" width="697" height="47" fill="${c.tint}"/>
<rect x="300" y="464" width="3" height="35" rx="1" fill="${c.accent}"/>
<path d="M301 458L998 458" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="486.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">06</text>
<text x="379" y="486.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Si</text>
<text x="522" y="486.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">半无限基底</text>
<text x="842" y="486.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">∞</text>
<text x="985" y="486.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.500</text>
</g>
<rect x="1020" y="185" width="185" height="320" rx="9" fill="${c.soft}"/>
{{common-cube-11}}
<text x="1112" y="447.886" text-anchor="middle" font-size="14" font-weight="520" fill="${c.mute}">结构示意</text>
<text x="1112" y="476.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">有限层  4</text>
${c.dark ? `` : `<rect x="273" y="554" width="958" height="396" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="553" width="956" height="396" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="552" width="956" height="396" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="595.282" text-anchor="start" font-size="18" font-weight="600" fill="${c.ink}">SLD 深度剖面</text>
<path d="M477 589L495 589" fill="none" stroke="${c.accent}" stroke-width="2.5"/>
<text x="503" y="593.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">实部</text>
<path d="M563 589L581 589" fill="none" stroke="${c.orange}" stroke-width="2.5"/>
<text x="589" y="593.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">吸收</text>
${c.dark ? `<g data-name="badge · #A9BDCD">` : `<g data-name="badge · #597080">`}
${c.dark ? `<rect x="1077" y="577" width="126" height="24" rx="12" fill="#a9bdcd" fill-opacity="0.13"/>` : `<rect x="1077" y="577" width="126" height="24" rx="12" fill="#597080" fill-opacity="0.079"/>`}
<text x="1140" y="593.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.mute}">局部示意</text>
</g>
<path d="M275 622L1229 622" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M357 658L1192 658" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="341" y="662.188" text-anchor="end" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">80</text>
<path d="M357 710.5L1192 710.5" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="341" y="714.688" text-anchor="end" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">60</text>
<path d="M357 763L1192 763" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="341" y="767.188" text-anchor="end" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">40</text>
<path d="M357 815.5L1192 815.5" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="341" y="819.688" text-anchor="end" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">20</text>
<path d="M357 868L1192 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="341" y="872.188" text-anchor="end" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">0</text>
<path d="M357 658L357 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="357" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">0</text>
<path d="M496.167 658L496.167 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="496.167" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">2</text>
<path d="M635.333 658L635.333 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="635.333" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">4</text>
<path d="M774.5 658L774.5 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="774.5" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">6</text>
<path d="M913.667 658L913.667 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="913.667" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">8</text>
<path d="M1052.833 658L1052.833 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="1052.833" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">10</text>
<path d="M1192 658L1192 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="1192" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">12</text>
<text x="771" y="924.886" text-anchor="middle" font-size="14" font-weight="500" fill="${c.body}">深度 z  (nm)</text>
<g transform="translate(302 762)">
<g transform="rotate(-90)">
<text x="0" y="4.886" text-anchor="middle" font-size="14" font-weight="500" fill="${c.body}">SLD  (10⁻⁶ Å⁻²)</text>
</g></g>
<defs><linearGradient id="xf-stack-back-18" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="658" y2="868">
<stop offset="0" stop-color="${c.accent}" stop-opacity="0.21"/>
<stop offset="1" stop-color="${c.accent}" stop-opacity="0.02"/>
</linearGradient></defs>
<polygon points="{{p18}}" fill="url(#xf-stack-back-18)"/>
<polyline points="{{p19}}" fill="none" stroke="${c.accent}" stroke-width="2"/>
<polyline points="{{p20}}" fill="none" stroke="${c.orange}" stroke-width="2"/>
<path d="M496.167 645L496.167 868" fill="none" stroke="${c.accent}" stroke-width="1" stroke-dasharray="4 4"/>
<circle cx="496.167" cy="648" r="5" fill="${c.base}" stroke="${c.accent}" stroke-width="2"/>
<path d="M670.125 645L670.125 868" fill="none" stroke="${c.accent}" stroke-width="1" stroke-dasharray="4 4"/>
<circle cx="670.125" cy="648" r="5" fill="${c.base}" stroke="${c.accent}" stroke-width="2"/>
<path d="M864.958 645L864.958 868" fill="none" stroke="${c.accent}" stroke-width="1" stroke-dasharray="4 4"/>
<circle cx="864.958" cy="648" r="5" fill="${c.base}" stroke="${c.accent}" stroke-width="2"/>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">膜层属性</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<text x="1274" y="173.376" text-anchor="start" font-size="24" font-weight="620" fill="${c.accent}">Si</text>
<text x="1274" y="206.235" text-anchor="start" font-size="15" font-weight="450" fill="${c.mute}">半无限基底</text>
<path d="M1250 237L1600 237" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="pairs">
<text x="1273" y="280.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">厚度</text>
<text x="1575" y="280.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">∞ nm</text>
<text x="1273" y="330.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">粗糙度</text>
<text x="1575" y="330.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">0.500 nm</text>
<text x="1273" y="380.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">密度</text>
<text x="1575" y="380.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">2.329 g/cm³</text>
</g>
<g data-name="action · 编辑半无限基底">
<g data-name="btn · 编辑半无限基底">
<rect x="1273" y="422" width="304" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-setting" transform="translate(1362.5 432.5) scale(0.708)" d="M3 7h5M12 7h9M3 17h10M17 17h4 M12 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0M17 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1437" y="445.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">编辑半无限基底</text>
</g>
</g>
<text x="1273" y="922.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">半无限基底固定在最后一行。</text>
`;

// 普通层拖动重排
sheets["reorder"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-2}}
${c.dark ? `` : `<rect x="273" y="90" width="958" height="446" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="446" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="446" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="132.631" text-anchor="start" font-size="19" font-weight="620" fill="${c.ink}">样品结构</text>
<text x="424" y="130.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">入射侧  →  基底</text>
<g data-name="btn · 添加周期块">
<rect x="931" y="107" width="126" height="36" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-stack" transform="translate(945.5 116.5) scale(0.708)" d="m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1006" y="129.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">添加周期块</text>
</g>
<g data-name="btn · 添加膜层">
<rect x="1069" y="107" width="131" height="36" rx="8" fill="${c.tint}"/>
<path data-name="icon-plus" transform="translate(1093 116.5) scale(0.708)" d="M5 12h14M12 5v14" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1146.5" y="129.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.accent}">添加膜层</text>
</g>
<path d="M274 161L1230 161" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="table">
<rect x="300" y="185" width="699" height="320" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="301" y="186" width="697" height="37" rx="7" fill="${c.soft}"/>
<text x="314" y="208.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">顺序</text>
<text x="379" y="208.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">材料</text>
<text x="522" y="208.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">类型</text>
<text x="842" y="208.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">厚度 (nm)</text>
<text x="985" y="208.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">粗糙度 (nm)</text>
<path d="M301 223L998 223" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="251.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">01</text>
<text x="379" y="251.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Air</text>
<text x="522" y="251.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">入射介质</text>
<text x="842" y="251.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">∞</text>
<text x="985" y="251.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">—</text>
<rect x="301" y="270" width="697" height="47" fill="${c.tint}"/>
<rect x="300" y="276" width="3" height="35" rx="1" fill="${c.accent}"/>
<path d="M301 270L998 270" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="298.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">02</text>
<text x="379" y="298.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">SiO₂</text>
<text x="522" y="298.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">保护层</text>
<text x="842" y="298.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.000</text>
<text x="985" y="298.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.250</text>
<path d="M301 317L998 317" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="345.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">03</text>
<text x="379" y="345.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo–Si</text>
<text x="522" y="345.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">梯度层</text>
<text x="842" y="345.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.500</text>
<text x="985" y="345.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.150</text>
<path d="M301 364L998 364" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="392.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">04</text>
<text x="379" y="392.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo / Si</text>
<text x="522" y="392.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">周期块  × 20</text>
<text x="842" y="392.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">140.000</text>
<text x="985" y="392.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.200</text>
<path d="M301 411L998 411" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="439.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">05</text>
<text x="379" y="439.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">SiO₂</text>
<text x="522" y="439.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">自动氧化层</text>
<text x="842" y="439.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">1.600</text>
<text x="985" y="439.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.300</text>
<path d="M301 458L998 458" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="486.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">06</text>
<text x="379" y="486.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Si</text>
<text x="522" y="486.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">半无限基底</text>
<text x="842" y="486.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">∞</text>
<text x="985" y="486.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.500</text>
</g>
<rect x="1020" y="185" width="185" height="320" rx="9" fill="${c.soft}"/>
{{common-cube-11}}
<text x="1112" y="447.886" text-anchor="middle" font-size="14" font-weight="520" fill="${c.mute}">结构示意</text>
<text x="1112" y="476.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">有限层  4</text>
${c.dark ? `` : `<rect x="273" y="554" width="958" height="396" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="553" width="956" height="396" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="552" width="956" height="396" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="595.282" text-anchor="start" font-size="18" font-weight="600" fill="${c.ink}">SLD 深度剖面</text>
<path d="M477 589L495 589" fill="none" stroke="${c.accent}" stroke-width="2.5"/>
<text x="503" y="593.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">实部</text>
<path d="M563 589L581 589" fill="none" stroke="${c.orange}" stroke-width="2.5"/>
<text x="589" y="593.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">吸收</text>
${c.dark ? `<g data-name="badge · #A9BDCD">` : `<g data-name="badge · #597080">`}
${c.dark ? `<rect x="1077" y="577" width="126" height="24" rx="12" fill="#a9bdcd" fill-opacity="0.13"/>` : `<rect x="1077" y="577" width="126" height="24" rx="12" fill="#597080" fill-opacity="0.079"/>`}
<text x="1140" y="593.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.mute}">局部示意</text>
</g>
<path d="M275 622L1229 622" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M357 658L1192 658" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="341" y="662.188" text-anchor="end" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">80</text>
<path d="M357 710.5L1192 710.5" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="341" y="714.688" text-anchor="end" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">60</text>
<path d="M357 763L1192 763" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="341" y="767.188" text-anchor="end" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">40</text>
<path d="M357 815.5L1192 815.5" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="341" y="819.688" text-anchor="end" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">20</text>
<path d="M357 868L1192 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="341" y="872.188" text-anchor="end" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">0</text>
<path d="M357 658L357 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="357" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">0</text>
<path d="M496.167 658L496.167 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="496.167" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">2</text>
<path d="M635.333 658L635.333 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="635.333" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">4</text>
<path d="M774.5 658L774.5 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="774.5" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">6</text>
<path d="M913.667 658L913.667 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="913.667" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">8</text>
<path d="M1052.833 658L1052.833 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="1052.833" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">10</text>
<path d="M1192 658L1192 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="1192" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">12</text>
<text x="771" y="924.886" text-anchor="middle" font-size="14" font-weight="500" fill="${c.body}">深度 z  (nm)</text>
<g transform="translate(302 762)">
<g transform="rotate(-90)">
<text x="0" y="4.886" text-anchor="middle" font-size="14" font-weight="500" fill="${c.body}">SLD  (10⁻⁶ Å⁻²)</text>
</g></g>
<defs><linearGradient id="xf-reorder-18" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="658" y2="868">
<stop offset="0" stop-color="${c.accent}" stop-opacity="0.21"/>
<stop offset="1" stop-color="${c.accent}" stop-opacity="0.02"/>
</linearGradient></defs>
<polygon points="{{p18}}" fill="url(#xf-reorder-18)"/>
<polyline points="{{p19}}" fill="none" stroke="${c.accent}" stroke-width="2"/>
<polyline points="{{p20}}" fill="none" stroke="${c.orange}" stroke-width="2"/>
<path d="M496.167 645L496.167 868" fill="none" stroke="${c.accent}" stroke-width="1" stroke-dasharray="4 4"/>
<circle cx="496.167" cy="648" r="5" fill="${c.base}" stroke="${c.accent}" stroke-width="2"/>
<path d="M670.125 645L670.125 868" fill="none" stroke="${c.accent}" stroke-width="1" stroke-dasharray="4 4"/>
<circle cx="670.125" cy="648" r="5" fill="${c.base}" stroke="${c.accent}" stroke-width="2"/>
<path d="M864.958 645L864.958 868" fill="none" stroke="${c.accent}" stroke-width="1" stroke-dasharray="4 4"/>
<circle cx="864.958" cy="648" r="5" fill="${c.base}" stroke="${c.accent}" stroke-width="2"/>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">膜层属性</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<text x="1274" y="173.376" text-anchor="start" font-size="24" font-weight="620" fill="${c.accent}">SiO₂</text>
<text x="1274" y="206.235" text-anchor="start" font-size="15" font-weight="450" fill="${c.mute}">保护层</text>
<path d="M1250 237L1600 237" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="pairs">
<text x="1273" y="280.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">厚度</text>
<text x="1575" y="280.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">2.000 nm</text>
<text x="1273" y="330.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">粗糙度</text>
<text x="1575" y="330.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">0.250 nm</text>
<text x="1273" y="380.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">密度</text>
<text x="1575" y="380.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">2.200 g/cm³</text>
</g>
<g data-name="action · 编辑保护层">
<g data-name="btn · 编辑保护层">
<rect x="1273" y="422" width="304" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-setting" transform="translate(1376.5 432.5) scale(0.708)" d="M3 7h5M12 7h9M3 17h10M17 17h4 M12 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0M17 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1437" y="445.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">编辑保护层</text>
</g>
</g>
<path d="M302 364L998 364" fill="none" stroke="${c.accent}" stroke-width="2.2"/>
<circle cx="303" cy="364" r="4" fill="${c.accent}"/>
<rect x="411" y="313.3" width="351" height="61.2" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="412" y="313.85" width="349" height="59.9" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="413" y="314.4" width="347" height="58.6" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="414" y="314.95" width="345" height="57.3" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="415" y="315.5" width="343" height="56" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="416" y="316.05" width="341" height="54.7" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="417" y="316.6" width="339" height="53.4" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="418" y="317.15" width="337" height="52.1" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="419" y="317.7" width="335" height="50.8" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="420" y="318.25" width="333" height="49.5" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="421" y="318.8" width="331" height="48.2" rx="15" fill="#000e20" fill-opacity="0.005"/>
<rect x="422" y="319.35" width="329" height="46.9" rx="14" fill="#000e20" fill-opacity="0.005"/>
<rect x="423" y="319.9" width="327" height="45.6" rx="13" fill="#000e20" fill-opacity="0.005"/>
<rect x="424" y="320.45" width="325" height="44.3" rx="12" fill="#000e20" fill-opacity="0.005"/>
<rect x="425" y="316" width="323" height="43" rx="11" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<path data-name="icon-move" transform="translate(441.5 328.5) scale(0.708)" d="M12 2v20M2 12h20M9 5l3-3 3 3M9 19l3 3 3-3M5 9l-3 3 3 3M19 9l3 3-3 3" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="471" y="341.886" text-anchor="start" font-size="14" font-weight="570" fill="${c.accent}">SiO₂   ·   移至梯度层下方</text>
<text x="1273" y="922.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">深度图随结构调整同步更新。</text>
`;

// 梯度层选中
sheets["stack-gradient"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-2}}
${c.dark ? `` : `<rect x="273" y="90" width="958" height="446" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="446" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="446" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="132.631" text-anchor="start" font-size="19" font-weight="620" fill="${c.ink}">样品结构</text>
<text x="424" y="130.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">入射侧  →  基底</text>
<g data-name="btn · 添加周期块">
<rect x="931" y="107" width="126" height="36" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-stack" transform="translate(945.5 116.5) scale(0.708)" d="m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1006" y="129.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">添加周期块</text>
</g>
<g data-name="btn · 添加膜层">
<rect x="1069" y="107" width="131" height="36" rx="8" fill="${c.tint}"/>
<path data-name="icon-plus" transform="translate(1093 116.5) scale(0.708)" d="M5 12h14M12 5v14" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1146.5" y="129.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.accent}">添加膜层</text>
</g>
<path d="M274 161L1230 161" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="table">
<rect x="300" y="185" width="699" height="320" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="301" y="186" width="697" height="37" rx="7" fill="${c.soft}"/>
<text x="314" y="208.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">顺序</text>
<text x="379" y="208.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">材料</text>
<text x="522" y="208.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">类型</text>
<text x="842" y="208.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">厚度 (nm)</text>
<text x="985" y="208.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">粗糙度 (nm)</text>
<path d="M301 223L998 223" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="251.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">01</text>
<text x="379" y="251.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Air</text>
<text x="522" y="251.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">入射介质</text>
<text x="842" y="251.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">∞</text>
<text x="985" y="251.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">—</text>
<path d="M301 270L998 270" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="298.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">02</text>
<text x="379" y="298.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">SiO₂</text>
<text x="522" y="298.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">保护层</text>
<text x="842" y="298.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.000</text>
<text x="985" y="298.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.250</text>
<rect x="301" y="317" width="697" height="47" fill="${c.tint}"/>
<rect x="300" y="323" width="3" height="35" rx="1" fill="${c.accent}"/>
<path d="M301 317L998 317" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="345.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">03</text>
<text x="379" y="345.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo–Si</text>
<text x="522" y="345.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">梯度层</text>
<text x="842" y="345.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.500</text>
<text x="985" y="345.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.150</text>
<path d="M301 364L998 364" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="392.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">04</text>
<text x="379" y="392.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo / Si</text>
<text x="522" y="392.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">周期块  × 20</text>
<text x="842" y="392.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">140.000</text>
<text x="985" y="392.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.200</text>
<path d="M301 411L998 411" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="439.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">05</text>
<text x="379" y="439.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">SiO₂</text>
<text x="522" y="439.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">自动氧化层</text>
<text x="842" y="439.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">1.600</text>
<text x="985" y="439.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.300</text>
<path d="M301 458L998 458" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="486.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">06</text>
<text x="379" y="486.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Si</text>
<text x="522" y="486.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">半无限基底</text>
<text x="842" y="486.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">∞</text>
<text x="985" y="486.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.500</text>
</g>
<rect x="1020" y="185" width="185" height="320" rx="9" fill="${c.soft}"/>
{{common-cube-11}}
<text x="1112" y="447.886" text-anchor="middle" font-size="14" font-weight="520" fill="${c.mute}">结构示意</text>
<text x="1112" y="476.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">有限层  4</text>
${c.dark ? `` : `<rect x="273" y="554" width="958" height="396" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="553" width="956" height="396" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="552" width="956" height="396" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="595.282" text-anchor="start" font-size="18" font-weight="600" fill="${c.ink}">SLD 深度剖面</text>
<path d="M477 589L495 589" fill="none" stroke="${c.accent}" stroke-width="2.5"/>
<text x="503" y="593.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">实部</text>
<path d="M563 589L581 589" fill="none" stroke="${c.orange}" stroke-width="2.5"/>
<text x="589" y="593.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">吸收</text>
${c.dark ? `<g data-name="badge · #A9BDCD">` : `<g data-name="badge · #597080">`}
${c.dark ? `<rect x="1077" y="577" width="126" height="24" rx="12" fill="#a9bdcd" fill-opacity="0.13"/>` : `<rect x="1077" y="577" width="126" height="24" rx="12" fill="#597080" fill-opacity="0.079"/>`}
<text x="1140" y="593.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.mute}">局部示意</text>
</g>
<path d="M275 622L1229 622" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M357 658L1192 658" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="341" y="662.188" text-anchor="end" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">80</text>
<path d="M357 710.5L1192 710.5" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="341" y="714.688" text-anchor="end" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">60</text>
<path d="M357 763L1192 763" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="341" y="767.188" text-anchor="end" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">40</text>
<path d="M357 815.5L1192 815.5" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="341" y="819.688" text-anchor="end" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">20</text>
<path d="M357 868L1192 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="341" y="872.188" text-anchor="end" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">0</text>
<path d="M357 658L357 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="357" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">0</text>
<path d="M496.167 658L496.167 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="496.167" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">2</text>
<path d="M635.333 658L635.333 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="635.333" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">4</text>
<path d="M774.5 658L774.5 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="774.5" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">6</text>
<path d="M913.667 658L913.667 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="913.667" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">8</text>
<path d="M1052.833 658L1052.833 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="1052.833" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">10</text>
<path d="M1192 658L1192 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="1192" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">12</text>
<text x="771" y="924.886" text-anchor="middle" font-size="14" font-weight="500" fill="${c.body}">深度 z  (nm)</text>
<g transform="translate(302 762)">
<g transform="rotate(-90)">
<text x="0" y="4.886" text-anchor="middle" font-size="14" font-weight="500" fill="${c.body}">SLD  (10⁻⁶ Å⁻²)</text>
</g></g>
<defs><linearGradient id="xf-stack-gradient-18" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="658" y2="868">
<stop offset="0" stop-color="${c.accent}" stop-opacity="0.21"/>
<stop offset="1" stop-color="${c.accent}" stop-opacity="0.02"/>
</linearGradient></defs>
<polygon points="{{p18}}" fill="url(#xf-stack-gradient-18)"/>
<polyline points="{{p19}}" fill="none" stroke="${c.accent}" stroke-width="2"/>
<polyline points="{{p20}}" fill="none" stroke="${c.orange}" stroke-width="2"/>
<path d="M496.167 645L496.167 868" fill="none" stroke="${c.accent}" stroke-width="1" stroke-dasharray="4 4"/>
<circle cx="496.167" cy="648" r="5" fill="${c.base}" stroke="${c.accent}" stroke-width="2"/>
<path d="M670.125 645L670.125 868" fill="none" stroke="${c.accent}" stroke-width="1" stroke-dasharray="4 4"/>
<circle cx="670.125" cy="648" r="5" fill="${c.base}" stroke="${c.accent}" stroke-width="2"/>
<path d="M864.958 645L864.958 868" fill="none" stroke="${c.accent}" stroke-width="1" stroke-dasharray="4 4"/>
<circle cx="864.958" cy="648" r="5" fill="${c.base}" stroke="${c.accent}" stroke-width="2"/>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">膜层属性</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<text x="1274" y="173.376" text-anchor="start" font-size="24" font-weight="620" fill="${c.accent}">Mo–Si</text>
<text x="1274" y="206.235" text-anchor="start" font-size="15" font-weight="450" fill="${c.mute}">梯度层</text>
<path d="M1250 237L1600 237" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="pairs">
<text x="1273" y="280.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">厚度</text>
<text x="1575" y="280.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">2.500 nm</text>
<text x="1273" y="330.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">粗糙度</text>
<text x="1575" y="330.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">0.150 nm</text>
<text x="1273" y="380.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">密度</text>
<text x="1575" y="380.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">按深度变化</text>
</g>
<g data-name="action · 编辑梯度层">
<g data-name="btn · 编辑梯度层">
<rect x="1273" y="422" width="304" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-setting" transform="translate(1376.5 432.5) scale(0.708)" d="M3 7h5M12 7h9M3 17h10M17 17h4 M12 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0M17 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1437" y="445.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">编辑梯度层</text>
</g>
</g>
<text x="1273" y="922.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">深度图随结构调整同步更新。</text>
`;

// 材料与膜层菜单
sheets["material"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-2}}
${c.dark ? `` : `<rect x="273" y="90" width="958" height="446" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="446" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="446" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="132.631" text-anchor="start" font-size="19" font-weight="620" fill="${c.ink}">样品结构</text>
<text x="424" y="130.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">入射侧  →  基底</text>
<g data-name="btn · 添加周期块">
<rect x="931" y="107" width="126" height="36" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-stack" transform="translate(945.5 116.5) scale(0.708)" d="m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1006" y="129.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">添加周期块</text>
</g>
<g data-name="btn · 添加膜层">
<rect x="1069" y="107" width="131" height="36" rx="8" fill="${c.tint}"/>
<path data-name="icon-plus" transform="translate(1093 116.5) scale(0.708)" d="M5 12h14M12 5v14" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1146.5" y="129.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.accent}">添加膜层</text>
</g>
<path d="M274 161L1230 161" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="table">
<rect x="300" y="185" width="699" height="320" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="301" y="186" width="697" height="37" rx="7" fill="${c.soft}"/>
<text x="314" y="208.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">顺序</text>
<text x="379" y="208.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">材料</text>
<text x="522" y="208.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">类型</text>
<text x="842" y="208.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">厚度 (nm)</text>
<text x="985" y="208.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">粗糙度 (nm)</text>
<path d="M301 223L998 223" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="251.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">01</text>
<text x="379" y="251.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Air</text>
<text x="522" y="251.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">入射介质</text>
<text x="842" y="251.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">∞</text>
<text x="985" y="251.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">—</text>
<rect x="301" y="270" width="697" height="47" fill="${c.tint}"/>
<rect x="300" y="276" width="3" height="35" rx="1" fill="${c.accent}"/>
<path d="M301 270L998 270" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="298.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">02</text>
<text x="379" y="298.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">SiO₂</text>
<text x="522" y="298.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">保护层</text>
<text x="842" y="298.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.000</text>
<text x="985" y="298.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.250</text>
<path d="M301 317L998 317" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="345.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">03</text>
<text x="379" y="345.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo–Si</text>
<text x="522" y="345.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">梯度层</text>
<text x="842" y="345.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.500</text>
<text x="985" y="345.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.150</text>
<path d="M301 364L998 364" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="392.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">04</text>
<text x="379" y="392.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo / Si</text>
<text x="522" y="392.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">周期块  × 20</text>
<text x="842" y="392.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">140.000</text>
<text x="985" y="392.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.200</text>
<path d="M301 411L998 411" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="439.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">05</text>
<text x="379" y="439.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">SiO₂</text>
<text x="522" y="439.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">自动氧化层</text>
<text x="842" y="439.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">1.600</text>
<text x="985" y="439.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.300</text>
<path d="M301 458L998 458" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="486.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">06</text>
<text x="379" y="486.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Si</text>
<text x="522" y="486.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">半无限基底</text>
<text x="842" y="486.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">∞</text>
<text x="985" y="486.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.500</text>
</g>
<rect x="1020" y="185" width="185" height="320" rx="9" fill="${c.soft}"/>
{{common-cube-11}}
<text x="1112" y="447.886" text-anchor="middle" font-size="14" font-weight="520" fill="${c.mute}">结构示意</text>
<text x="1112" y="476.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">有限层  4</text>
${c.dark ? `` : `<rect x="273" y="554" width="958" height="396" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="553" width="956" height="396" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="552" width="956" height="396" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="595.282" text-anchor="start" font-size="18" font-weight="600" fill="${c.ink}">SLD 深度剖面</text>
<path d="M477 589L495 589" fill="none" stroke="${c.accent}" stroke-width="2.5"/>
<text x="503" y="593.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">实部</text>
<path d="M563 589L581 589" fill="none" stroke="${c.orange}" stroke-width="2.5"/>
<text x="589" y="593.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">吸收</text>
${c.dark ? `<g data-name="badge · #A9BDCD">` : `<g data-name="badge · #597080">`}
${c.dark ? `<rect x="1077" y="577" width="126" height="24" rx="12" fill="#a9bdcd" fill-opacity="0.13"/>` : `<rect x="1077" y="577" width="126" height="24" rx="12" fill="#597080" fill-opacity="0.079"/>`}
<text x="1140" y="593.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.mute}">局部示意</text>
</g>
<path d="M275 622L1229 622" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M357 658L1192 658" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="341" y="662.188" text-anchor="end" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">80</text>
<path d="M357 710.5L1192 710.5" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="341" y="714.688" text-anchor="end" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">60</text>
<path d="M357 763L1192 763" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="341" y="767.188" text-anchor="end" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">40</text>
<path d="M357 815.5L1192 815.5" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="341" y="819.688" text-anchor="end" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">20</text>
<path d="M357 868L1192 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="341" y="872.188" text-anchor="end" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">0</text>
<path d="M357 658L357 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="357" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">0</text>
<path d="M496.167 658L496.167 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="496.167" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">2</text>
<path d="M635.333 658L635.333 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="635.333" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">4</text>
<path d="M774.5 658L774.5 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="774.5" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">6</text>
<path d="M913.667 658L913.667 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="913.667" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">8</text>
<path d="M1052.833 658L1052.833 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="1052.833" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">10</text>
<path d="M1192 658L1192 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="1192" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">12</text>
<text x="771" y="924.886" text-anchor="middle" font-size="14" font-weight="500" fill="${c.body}">深度 z  (nm)</text>
<g transform="translate(302 762)">
<g transform="rotate(-90)">
<text x="0" y="4.886" text-anchor="middle" font-size="14" font-weight="500" fill="${c.body}">SLD  (10⁻⁶ Å⁻²)</text>
</g></g>
<defs><linearGradient id="xf-material-18" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="658" y2="868">
<stop offset="0" stop-color="${c.accent}" stop-opacity="0.21"/>
<stop offset="1" stop-color="${c.accent}" stop-opacity="0.02"/>
</linearGradient></defs>
<polygon points="{{p18}}" fill="url(#xf-material-18)"/>
<polyline points="{{p19}}" fill="none" stroke="${c.accent}" stroke-width="2"/>
<polyline points="{{p20}}" fill="none" stroke="${c.orange}" stroke-width="2"/>
<path d="M496.167 645L496.167 868" fill="none" stroke="${c.accent}" stroke-width="1" stroke-dasharray="4 4"/>
<circle cx="496.167" cy="648" r="5" fill="${c.base}" stroke="${c.accent}" stroke-width="2"/>
<path d="M670.125 645L670.125 868" fill="none" stroke="${c.accent}" stroke-width="1" stroke-dasharray="4 4"/>
<circle cx="670.125" cy="648" r="5" fill="${c.base}" stroke="${c.accent}" stroke-width="2"/>
<path d="M864.958 645L864.958 868" fill="none" stroke="${c.accent}" stroke-width="1" stroke-dasharray="4 4"/>
<circle cx="864.958" cy="648" r="5" fill="${c.base}" stroke="${c.accent}" stroke-width="2"/>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">膜层属性</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<text x="1274" y="173.376" text-anchor="start" font-size="24" font-weight="620" fill="${c.accent}">SiO₂</text>
<text x="1274" y="206.235" text-anchor="start" font-size="15" font-weight="450" fill="${c.mute}">保护层</text>
<path d="M1250 237L1600 237" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="pairs">
<text x="1273" y="280.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">厚度</text>
<text x="1575" y="280.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">2.000 nm</text>
<text x="1273" y="330.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">粗糙度</text>
<text x="1575" y="330.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">0.250 nm</text>
<text x="1273" y="380.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">密度</text>
<text x="1575" y="380.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">2.200 g/cm³</text>
</g>
<g data-name="action · 编辑保护层">
<g data-name="btn · 编辑保护层">
<rect x="1273" y="422" width="304" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-setting" transform="translate(1376.5 432.5) scale(0.708)" d="M3 7h5M12 7h9M3 17h10M17 17h4 M12 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0M17 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1437" y="445.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">编辑保护层</text>
</g>
</g>
<g data-name="menu">
<rect x="782" y="300.3" width="285" height="268.2" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="783" y="300.85" width="283" height="266.9" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="784" y="301.4" width="281" height="265.6" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="785" y="301.95" width="279" height="264.3" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="786" y="302.5" width="277" height="263" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="787" y="303.05" width="275" height="261.7" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="788" y="303.6" width="273" height="260.4" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="789" y="304.15" width="271" height="259.1" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="790" y="304.7" width="269" height="257.8" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="791" y="305.25" width="267" height="256.5" rx="15" fill="#000e20" fill-opacity="0.005"/>
<rect x="792" y="305.8" width="265" height="255.2" rx="14" fill="#000e20" fill-opacity="0.005"/>
<rect x="793" y="306.35" width="263" height="253.9" rx="13" fill="#000e20" fill-opacity="0.005"/>
<rect x="794" y="306.9" width="261" height="252.6" rx="12" fill="#000e20" fill-opacity="0.005"/>
<rect x="795" y="307.45" width="259" height="251.3" rx="11" fill="#000e20" fill-opacity="0.005"/>
<rect x="796" y="303" width="257" height="250" rx="10" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="802" y="313" width="245" height="33" rx="6" fill="${c.tint}"/>
<text x="830" y="333.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.accent}">材料库</text>
<text x="1037" y="333.537" text-anchor="end" font-size="13" font-weight="460" fill="${c.mute}">›</text>
<text x="830" y="370.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">添加普通层</text>
<text x="830" y="407.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">添加梯度层</text>
<path d="M808 428L1041 428" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="830" y="456.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">编辑膜层</text>
<text x="830" y="493.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">复制膜层</text>
<text x="830" y="530.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.danger}">删除膜层</text>
</g>
<g data-name="menu">
<rect x="1030" y="306.3" width="240" height="182.2" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="1031" y="306.85" width="238" height="180.9" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="1032" y="307.4" width="236" height="179.6" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="1033" y="307.95" width="234" height="178.3" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="1034" y="308.5" width="232" height="177" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="1035" y="309.05" width="230" height="175.7" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="1036" y="309.6" width="228" height="174.4" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="1037" y="310.15" width="226" height="173.1" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="1038" y="310.7" width="224" height="171.8" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="1039" y="311.25" width="222" height="170.5" rx="15" fill="#000e20" fill-opacity="0.005"/>
<rect x="1040" y="311.8" width="220" height="169.2" rx="14" fill="#000e20" fill-opacity="0.005"/>
<rect x="1041" y="312.35" width="218" height="167.9" rx="13" fill="#000e20" fill-opacity="0.005"/>
<rect x="1042" y="312.9" width="216" height="166.6" rx="12" fill="#000e20" fill-opacity="0.005"/>
<rect x="1043" y="313.45" width="214" height="165.3" rx="11" fill="#000e20" fill-opacity="0.005"/>
<rect x="1044" y="309" width="212" height="164" rx="10" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1078" y="339.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">Si  ·  硅</text>
<rect x="1050" y="356" width="200" height="33" rx="6" fill="${c.tint}"/>
<path data-name="icon-check" transform="translate(1057 365) scale(0.583)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="1078" y="376.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.accent}">SiO₂  ·  二氧化硅</text>
<text x="1078" y="413.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">Mo  ·  钼</text>
<text x="1078" y="450.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">Al₂O₃  ·  氧化铝</text>
</g>
<text x="1273" y="922.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">深度图随结构调整同步更新。</text>
`;

// 自动氧化层建议
sheets["oxide"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-2}}
${c.dark ? `` : `<rect x="273" y="90" width="958" height="446" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="446" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="446" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="132.631" text-anchor="start" font-size="19" font-weight="620" fill="${c.ink}">样品结构</text>
<text x="424" y="130.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">入射侧  →  基底</text>
<g data-name="btn · 添加周期块">
<rect x="931" y="107" width="126" height="36" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-stack" transform="translate(945.5 116.5) scale(0.708)" d="m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1006" y="129.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">添加周期块</text>
</g>
<g data-name="btn · 添加膜层">
<rect x="1069" y="107" width="131" height="36" rx="8" fill="${c.tint}"/>
<path data-name="icon-plus" transform="translate(1093 116.5) scale(0.708)" d="M5 12h14M12 5v14" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1146.5" y="129.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.accent}">添加膜层</text>
</g>
<path d="M274 161L1230 161" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="table">
<rect x="300" y="185" width="699" height="273" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="301" y="186" width="697" height="37" rx="7" fill="${c.soft}"/>
<text x="314" y="208.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">顺序</text>
<text x="379" y="208.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">材料</text>
<text x="522" y="208.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">类型</text>
<text x="842" y="208.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">厚度 (nm)</text>
<text x="985" y="208.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">粗糙度 (nm)</text>
<path d="M301 223L998 223" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="251.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">01</text>
<text x="379" y="251.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Air</text>
<text x="522" y="251.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">入射介质</text>
<text x="842" y="251.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">∞</text>
<text x="985" y="251.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">—</text>
<path d="M301 270L998 270" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="298.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">02</text>
<text x="379" y="298.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">SiO₂</text>
<text x="522" y="298.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">保护层</text>
<text x="842" y="298.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.000</text>
<text x="985" y="298.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.250</text>
<path d="M301 317L998 317" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="345.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">03</text>
<text x="379" y="345.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo–Si</text>
<text x="522" y="345.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">梯度层</text>
<text x="842" y="345.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.500</text>
<text x="985" y="345.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.150</text>
<path d="M301 364L998 364" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="392.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">04</text>
<text x="379" y="392.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo / Si</text>
<text x="522" y="392.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">周期块  × 20</text>
<text x="842" y="392.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">140.000</text>
<text x="985" y="392.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.200</text>
<rect x="301" y="411" width="697" height="47" fill="${c.tint}"/>
<rect x="300" y="417" width="3" height="35" rx="1" fill="${c.accent}"/>
<path d="M301 411L998 411" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="439.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">06</text>
<text x="379" y="439.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Si</text>
<text x="522" y="439.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">半无限基底</text>
<text x="842" y="439.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">∞</text>
<text x="985" y="439.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.500</text>
</g>
<rect x="1020" y="185" width="185" height="320" rx="9" fill="${c.soft}"/>
{{common-cube-11}}
<text x="1112" y="447.886" text-anchor="middle" font-size="14" font-weight="520" fill="${c.mute}">结构示意</text>
<text x="1112" y="476.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">有限层  3</text>
${c.dark ? `` : `<rect x="273" y="554" width="958" height="396" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="553" width="956" height="396" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="552" width="956" height="396" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="595.282" text-anchor="start" font-size="18" font-weight="600" fill="${c.ink}">SLD 深度剖面</text>
<path d="M477 589L495 589" fill="none" stroke="${c.accent}" stroke-width="2.5"/>
<text x="503" y="593.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">实部</text>
<path d="M563 589L581 589" fill="none" stroke="${c.orange}" stroke-width="2.5"/>
<text x="589" y="593.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">吸收</text>
${c.dark ? `<g data-name="badge · #A9BDCD">` : `<g data-name="badge · #597080">`}
${c.dark ? `<rect x="1077" y="577" width="126" height="24" rx="12" fill="#a9bdcd" fill-opacity="0.13"/>` : `<rect x="1077" y="577" width="126" height="24" rx="12" fill="#597080" fill-opacity="0.079"/>`}
<text x="1140" y="593.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.mute}">局部示意</text>
</g>
<path d="M275 622L1229 622" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M357 658L1192 658" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="341" y="662.188" text-anchor="end" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">80</text>
<path d="M357 710.5L1192 710.5" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="341" y="714.688" text-anchor="end" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">60</text>
<path d="M357 763L1192 763" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="341" y="767.188" text-anchor="end" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">40</text>
<path d="M357 815.5L1192 815.5" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="341" y="819.688" text-anchor="end" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">20</text>
<path d="M357 868L1192 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="341" y="872.188" text-anchor="end" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">0</text>
<path d="M357 658L357 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="357" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">0</text>
<path d="M496.167 658L496.167 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="496.167" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">2</text>
<path d="M635.333 658L635.333 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="635.333" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">4</text>
<path d="M774.5 658L774.5 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="774.5" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">6</text>
<path d="M913.667 658L913.667 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="913.667" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">8</text>
<path d="M1052.833 658L1052.833 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="1052.833" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">10</text>
<path d="M1192 658L1192 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="1192" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">12</text>
<text x="771" y="924.886" text-anchor="middle" font-size="14" font-weight="500" fill="${c.body}">深度 z  (nm)</text>
<g transform="translate(302 762)">
<g transform="rotate(-90)">
<text x="0" y="4.886" text-anchor="middle" font-size="14" font-weight="500" fill="${c.body}">SLD  (10⁻⁶ Å⁻²)</text>
</g></g>
<defs><linearGradient id="xf-oxide-18" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="658" y2="868">
<stop offset="0" stop-color="${c.accent}" stop-opacity="0.21"/>
<stop offset="1" stop-color="${c.accent}" stop-opacity="0.02"/>
</linearGradient></defs>
<polygon points="{{p18}}" fill="url(#xf-oxide-18)"/>
<polyline points="{{p19}}" fill="none" stroke="${c.accent}" stroke-width="2"/>
<polyline points="{{p20}}" fill="none" stroke="${c.orange}" stroke-width="2"/>
<path d="M496.167 645L496.167 868" fill="none" stroke="${c.accent}" stroke-width="1" stroke-dasharray="4 4"/>
<circle cx="496.167" cy="648" r="5" fill="${c.base}" stroke="${c.accent}" stroke-width="2"/>
<path d="M670.125 645L670.125 868" fill="none" stroke="${c.accent}" stroke-width="1" stroke-dasharray="4 4"/>
<circle cx="670.125" cy="648" r="5" fill="${c.base}" stroke="${c.accent}" stroke-width="2"/>
<path d="M864.958 645L864.958 868" fill="none" stroke="${c.accent}" stroke-width="1" stroke-dasharray="4 4"/>
<circle cx="864.958" cy="648" r="5" fill="${c.base}" stroke="${c.accent}" stroke-width="2"/>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">膜层属性</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<text x="1274" y="173.376" text-anchor="start" font-size="24" font-weight="620" fill="${c.accent}">Si</text>
<text x="1274" y="206.235" text-anchor="start" font-size="15" font-weight="450" fill="${c.mute}">半无限基底</text>
<path d="M1250 237L1600 237" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="pairs">
<text x="1273" y="280.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">厚度</text>
<text x="1575" y="280.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">∞ nm</text>
<text x="1273" y="330.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">粗糙度</text>
<text x="1575" y="330.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">0.500 nm</text>
<text x="1273" y="380.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">密度</text>
<text x="1575" y="380.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">2.329 g/cm³</text>
</g>
<g data-name="action · 编辑半无限基底">
<g data-name="btn · 编辑半无限基底">
<rect x="1273" y="422" width="304" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-setting" transform="translate(1362.5 432.5) scale(0.708)" d="M3 7h5M12 7h9M3 17h10M17 17h4 M12 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0M17 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1437" y="445.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">编辑半无限基底</text>
</g>
</g>
<g data-name="info">
${c.dark ? `<rect x="1273" y="524" width="304" height="74" rx="8" fill="#72aeff" fill-opacity="0.13"/>` : `<rect x="1273" y="524" width="304" height="74" rx="8" fill="#316ace" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(1284.5 536.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.blue}" stroke-width="2"/>
<text x="1312" y="554.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">检测到 Si 基底，建议添加</text>
<text x="1312" y="576.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">1.60 nm 原生氧化层。</text>
</g>
<g data-name="action · 添加氧化层">
<g data-name="btn · 添加氧化层">
<rect x="1273" y="623" width="304" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-plus" transform="translate(1376.5 633.5) scale(0.708)" d="M5 12h14M12 5v14" fill="none" stroke="${c.primary}" stroke-width="2"/>
<text x="1437" y="646.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">添加氧化层</text>
</g>
</g>
<g data-name="action · 忽略氧化层建议">
<g data-name="btn · 忽略氧化层建议">
<rect x="1273" y="679" width="304" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-x" transform="translate(1362.5 689.5) scale(0.708)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1437" y="702.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">忽略氧化层建议</text>
</g>
</g>
<text x="1273" y="922.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">深度图随结构调整同步更新。</text>
`;

// 拒绝氧化层
sheets["reject"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-2}}
${c.dark ? `` : `<rect x="273" y="90" width="958" height="446" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="446" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="446" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="132.631" text-anchor="start" font-size="19" font-weight="620" fill="${c.ink}">样品结构</text>
<text x="424" y="130.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">入射侧  →  基底</text>
<g data-name="btn · 添加周期块">
<rect x="931" y="107" width="126" height="36" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-stack" transform="translate(945.5 116.5) scale(0.708)" d="m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1006" y="129.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">添加周期块</text>
</g>
<g data-name="btn · 添加膜层">
<rect x="1069" y="107" width="131" height="36" rx="8" fill="${c.tint}"/>
<path data-name="icon-plus" transform="translate(1093 116.5) scale(0.708)" d="M5 12h14M12 5v14" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1146.5" y="129.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.accent}">添加膜层</text>
</g>
<path d="M274 161L1230 161" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="table">
<rect x="300" y="185" width="699" height="273" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="301" y="186" width="697" height="37" rx="7" fill="${c.soft}"/>
<text x="314" y="208.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">顺序</text>
<text x="379" y="208.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">材料</text>
<text x="522" y="208.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">类型</text>
<text x="842" y="208.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">厚度 (nm)</text>
<text x="985" y="208.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">粗糙度 (nm)</text>
<path d="M301 223L998 223" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="251.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">01</text>
<text x="379" y="251.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Air</text>
<text x="522" y="251.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">入射介质</text>
<text x="842" y="251.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">∞</text>
<text x="985" y="251.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">—</text>
<path d="M301 270L998 270" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="298.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">02</text>
<text x="379" y="298.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">SiO₂</text>
<text x="522" y="298.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">保护层</text>
<text x="842" y="298.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.000</text>
<text x="985" y="298.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.250</text>
<path d="M301 317L998 317" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="345.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">03</text>
<text x="379" y="345.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo–Si</text>
<text x="522" y="345.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">梯度层</text>
<text x="842" y="345.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.500</text>
<text x="985" y="345.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.150</text>
<path d="M301 364L998 364" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="392.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">04</text>
<text x="379" y="392.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo / Si</text>
<text x="522" y="392.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">周期块  × 20</text>
<text x="842" y="392.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">140.000</text>
<text x="985" y="392.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.200</text>
<rect x="301" y="411" width="697" height="47" fill="${c.tint}"/>
<rect x="300" y="417" width="3" height="35" rx="1" fill="${c.accent}"/>
<path d="M301 411L998 411" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="439.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">06</text>
<text x="379" y="439.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Si</text>
<text x="522" y="439.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">半无限基底</text>
<text x="842" y="439.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">∞</text>
<text x="985" y="439.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.500</text>
</g>
<rect x="1020" y="185" width="185" height="320" rx="9" fill="${c.soft}"/>
{{common-cube-11}}
<text x="1112" y="447.886" text-anchor="middle" font-size="14" font-weight="520" fill="${c.mute}">结构示意</text>
<text x="1112" y="476.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">有限层  3</text>
${c.dark ? `` : `<rect x="273" y="554" width="958" height="396" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="553" width="956" height="396" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="552" width="956" height="396" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="595.282" text-anchor="start" font-size="18" font-weight="600" fill="${c.ink}">SLD 深度剖面</text>
<path d="M477 589L495 589" fill="none" stroke="${c.accent}" stroke-width="2.5"/>
<text x="503" y="593.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">实部</text>
<path d="M563 589L581 589" fill="none" stroke="${c.orange}" stroke-width="2.5"/>
<text x="589" y="593.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">吸收</text>
${c.dark ? `<g data-name="badge · #A9BDCD">` : `<g data-name="badge · #597080">`}
${c.dark ? `<rect x="1077" y="577" width="126" height="24" rx="12" fill="#a9bdcd" fill-opacity="0.13"/>` : `<rect x="1077" y="577" width="126" height="24" rx="12" fill="#597080" fill-opacity="0.079"/>`}
<text x="1140" y="593.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.mute}">局部示意</text>
</g>
<path d="M275 622L1229 622" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M357 658L1192 658" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="341" y="662.188" text-anchor="end" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">80</text>
<path d="M357 710.5L1192 710.5" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="341" y="714.688" text-anchor="end" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">60</text>
<path d="M357 763L1192 763" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="341" y="767.188" text-anchor="end" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">40</text>
<path d="M357 815.5L1192 815.5" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="341" y="819.688" text-anchor="end" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">20</text>
<path d="M357 868L1192 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="341" y="872.188" text-anchor="end" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">0</text>
<path d="M357 658L357 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="357" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">0</text>
<path d="M496.167 658L496.167 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="496.167" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">2</text>
<path d="M635.333 658L635.333 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="635.333" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">4</text>
<path d="M774.5 658L774.5 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="774.5" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">6</text>
<path d="M913.667 658L913.667 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="913.667" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">8</text>
<path d="M1052.833 658L1052.833 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="1052.833" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">10</text>
<path d="M1192 658L1192 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="1192" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">12</text>
<text x="771" y="924.886" text-anchor="middle" font-size="14" font-weight="500" fill="${c.body}">深度 z  (nm)</text>
<g transform="translate(302 762)">
<g transform="rotate(-90)">
<text x="0" y="4.886" text-anchor="middle" font-size="14" font-weight="500" fill="${c.body}">SLD  (10⁻⁶ Å⁻²)</text>
</g></g>
<defs><linearGradient id="xf-reject-18" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="658" y2="868">
<stop offset="0" stop-color="${c.accent}" stop-opacity="0.21"/>
<stop offset="1" stop-color="${c.accent}" stop-opacity="0.02"/>
</linearGradient></defs>
<polygon points="{{p18}}" fill="url(#xf-reject-18)"/>
<polyline points="{{p19}}" fill="none" stroke="${c.accent}" stroke-width="2"/>
<polyline points="{{p20}}" fill="none" stroke="${c.orange}" stroke-width="2"/>
<path d="M496.167 645L496.167 868" fill="none" stroke="${c.accent}" stroke-width="1" stroke-dasharray="4 4"/>
<circle cx="496.167" cy="648" r="5" fill="${c.base}" stroke="${c.accent}" stroke-width="2"/>
<path d="M670.125 645L670.125 868" fill="none" stroke="${c.accent}" stroke-width="1" stroke-dasharray="4 4"/>
<circle cx="670.125" cy="648" r="5" fill="${c.base}" stroke="${c.accent}" stroke-width="2"/>
<path d="M864.958 645L864.958 868" fill="none" stroke="${c.accent}" stroke-width="1" stroke-dasharray="4 4"/>
<circle cx="864.958" cy="648" r="5" fill="${c.base}" stroke="${c.accent}" stroke-width="2"/>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">膜层属性</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<text x="1274" y="173.376" text-anchor="start" font-size="24" font-weight="620" fill="${c.accent}">Si</text>
<text x="1274" y="206.235" text-anchor="start" font-size="15" font-weight="450" fill="${c.mute}">半无限基底</text>
<path d="M1250 237L1600 237" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="pairs">
<text x="1273" y="280.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">厚度</text>
<text x="1575" y="280.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">∞ nm</text>
<text x="1273" y="330.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">粗糙度</text>
<text x="1575" y="330.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">0.500 nm</text>
<text x="1273" y="380.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">密度</text>
<text x="1575" y="380.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">2.329 g/cm³</text>
</g>
<g data-name="action · 编辑半无限基底">
<g data-name="btn · 编辑半无限基底">
<rect x="1273" y="422" width="304" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-setting" transform="translate(1362.5 432.5) scale(0.708)" d="M3 7h5M12 7h9M3 17h10M17 17h4 M12 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0M17 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1437" y="445.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">编辑半无限基底</text>
</g>
</g>
<rect x="491" y="885.3" width="618" height="72.2" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="492" y="885.85" width="616" height="70.9" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="493" y="886.4" width="614" height="69.6" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="494" y="886.95" width="612" height="68.3" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="495" y="887.5" width="610" height="67" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="496" y="888.05" width="608" height="65.7" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="497" y="888.6" width="606" height="64.4" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="498" y="889.15" width="604" height="63.1" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="499" y="889.7" width="602" height="61.8" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="500" y="890.25" width="600" height="60.5" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="501" y="890.8" width="598" height="59.2" rx="15" fill="#000e20" fill-opacity="0.005"/>
<rect x="502" y="891.35" width="596" height="57.9" rx="14" fill="#000e20" fill-opacity="0.005"/>
<rect x="503" y="891.9" width="594" height="56.6" rx="13" fill="#000e20" fill-opacity="0.005"/>
<rect x="504" y="892.45" width="592" height="55.3" rx="12" fill="#000e20" fill-opacity="0.005"/>
<rect x="505" y="888" width="590" height="54" rx="11" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<path data-name="icon-ok" transform="translate(521 905) scale(0.833)" d="M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M8 12l3 3 5-6" fill="none" stroke="${c.green}" stroke-width="1.85"/>
<text x="553" y="919.886" text-anchor="start" font-size="14" font-weight="530" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">已忽略氧化层建议，样品结构保持不变。</text>
<path data-name="icon-x" transform="translate(1063 907) scale(0.667)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<text x="1273" y="922.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">半无限基底固定在最后一行。</text>
`;

// 拖动 SLD 界面
sheets["interface"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-2}}
${c.dark ? `` : `<rect x="273" y="90" width="958" height="446" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="446" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="446" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="132.631" text-anchor="start" font-size="19" font-weight="620" fill="${c.ink}">样品结构</text>
<text x="424" y="130.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">入射侧  →  基底</text>
<g data-name="btn · 添加周期块">
<rect x="931" y="107" width="126" height="36" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-stack" transform="translate(945.5 116.5) scale(0.708)" d="m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1006" y="129.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">添加周期块</text>
</g>
<g data-name="btn · 添加膜层">
<rect x="1069" y="107" width="131" height="36" rx="8" fill="${c.tint}"/>
<path data-name="icon-plus" transform="translate(1093 116.5) scale(0.708)" d="M5 12h14M12 5v14" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1146.5" y="129.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.accent}">添加膜层</text>
</g>
<path d="M274 161L1230 161" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="table">
<rect x="300" y="185" width="699" height="320" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="301" y="186" width="697" height="37" rx="7" fill="${c.soft}"/>
<text x="314" y="208.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">顺序</text>
<text x="379" y="208.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">材料</text>
<text x="522" y="208.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">类型</text>
<text x="842" y="208.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">厚度 (nm)</text>
<text x="985" y="208.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">粗糙度 (nm)</text>
<path d="M301 223L998 223" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="251.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">01</text>
<text x="379" y="251.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Air</text>
<text x="522" y="251.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">入射介质</text>
<text x="842" y="251.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">∞</text>
<text x="985" y="251.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">—</text>
<path d="M301 270L998 270" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="298.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">02</text>
<text x="379" y="298.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">SiO₂</text>
<text x="522" y="298.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">保护层</text>
<text x="842" y="298.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.000</text>
<text x="985" y="298.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.250</text>
<rect x="301" y="317" width="697" height="47" fill="${c.tint}"/>
<rect x="300" y="323" width="3" height="35" rx="1" fill="${c.accent}"/>
<path d="M301 317L998 317" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="345.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">03</text>
<text x="379" y="345.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo–Si</text>
<text x="522" y="345.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">梯度层</text>
<text x="842" y="345.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.850</text>
<text x="985" y="345.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.150</text>
<path d="M301 364L998 364" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="392.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">04</text>
<text x="379" y="392.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo / Si</text>
<text x="522" y="392.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">周期块  × 20</text>
<text x="842" y="392.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">140.000</text>
<text x="985" y="392.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.200</text>
<path d="M301 411L998 411" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="439.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">05</text>
<text x="379" y="439.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">SiO₂</text>
<text x="522" y="439.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">自动氧化层</text>
<text x="842" y="439.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">1.600</text>
<text x="985" y="439.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.300</text>
<path d="M301 458L998 458" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="486.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">06</text>
<text x="379" y="486.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Si</text>
<text x="522" y="486.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">半无限基底</text>
<text x="842" y="486.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">∞</text>
<text x="985" y="486.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.500</text>
</g>
<rect x="1020" y="185" width="185" height="320" rx="9" fill="${c.soft}"/>
{{common-cube-11}}
<text x="1112" y="447.886" text-anchor="middle" font-size="14" font-weight="520" fill="${c.mute}">结构示意</text>
<text x="1112" y="476.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">有限层  4</text>
${c.dark ? `` : `<rect x="273" y="554" width="958" height="396" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="553" width="956" height="396" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="552" width="956" height="396" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="595.282" text-anchor="start" font-size="18" font-weight="600" fill="${c.ink}">SLD 深度剖面</text>
<path d="M477 589L495 589" fill="none" stroke="${c.accent}" stroke-width="2.5"/>
<text x="503" y="593.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">实部</text>
<path d="M563 589L581 589" fill="none" stroke="${c.orange}" stroke-width="2.5"/>
<text x="589" y="593.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">吸收</text>
${c.dark ? `<g data-name="badge · #A9BDCD">` : `<g data-name="badge · #597080">`}
${c.dark ? `<rect x="1077" y="577" width="126" height="24" rx="12" fill="#a9bdcd" fill-opacity="0.13"/>` : `<rect x="1077" y="577" width="126" height="24" rx="12" fill="#597080" fill-opacity="0.079"/>`}
<text x="1140" y="593.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.mute}">局部示意</text>
</g>
<path d="M275 622L1229 622" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M357 658L1192 658" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="341" y="662.188" text-anchor="end" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">80</text>
<path d="M357 710.5L1192 710.5" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="341" y="714.688" text-anchor="end" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">60</text>
<path d="M357 763L1192 763" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="341" y="767.188" text-anchor="end" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">40</text>
<path d="M357 815.5L1192 815.5" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="341" y="819.688" text-anchor="end" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">20</text>
<path d="M357 868L1192 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="341" y="872.188" text-anchor="end" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">0</text>
<path d="M357 658L357 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="357" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">0</text>
<path d="M496.167 658L496.167 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="496.167" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">2</text>
<path d="M635.333 658L635.333 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="635.333" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">4</text>
<path d="M774.5 658L774.5 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="774.5" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">6</text>
<path d="M913.667 658L913.667 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="913.667" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">8</text>
<path d="M1052.833 658L1052.833 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="1052.833" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">10</text>
<path d="M1192 658L1192 868" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="1192" y="892.188" text-anchor="middle" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">12</text>
<text x="771" y="924.886" text-anchor="middle" font-size="14" font-weight="500" fill="${c.body}">深度 z  (nm)</text>
<g transform="translate(302 762)">
<g transform="rotate(-90)">
<text x="0" y="4.886" text-anchor="middle" font-size="14" font-weight="500" fill="${c.body}">SLD  (10⁻⁶ Å⁻²)</text>
</g></g>
<defs><linearGradient id="xf-interface-18" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="658" y2="868">
<stop offset="0" stop-color="${c.accent}" stop-opacity="0.21"/>
<stop offset="1" stop-color="${c.accent}" stop-opacity="0.02"/>
</linearGradient></defs>
<polygon points="{{p21}}" fill="url(#xf-interface-18)"/>
<polyline points="{{p22}}" fill="none" stroke="${c.accent}" stroke-width="2"/>
<polyline points="{{p23}}" fill="none" stroke="${c.orange}" stroke-width="2"/>
<path d="M496.167 645L496.167 868" fill="none" stroke="${c.accent}" stroke-width="1" stroke-dasharray="4 4"/>
<circle cx="496.167" cy="648" r="5" fill="${c.base}" stroke="${c.accent}" stroke-width="2"/>
<path d="M694.479 645L694.479 868" fill="none" stroke="${c.accent}" stroke-width="1" stroke-dasharray="4 4"/>
<circle cx="694.479" cy="648" r="5" fill="${c.base}" stroke="${c.accent}" stroke-width="2"/>
<path d="M889.312 645L889.312 868" fill="none" stroke="${c.accent}" stroke-width="1" stroke-dasharray="4 4"/>
<circle cx="889.312" cy="648" r="5" fill="${c.base}" stroke="${c.accent}" stroke-width="2"/>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">膜层属性</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<text x="1274" y="173.376" text-anchor="start" font-size="24" font-weight="620" fill="${c.accent}">Mo–Si</text>
<text x="1274" y="206.235" text-anchor="start" font-size="15" font-weight="450" fill="${c.mute}">梯度层</text>
<path d="M1250 237L1600 237" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="pairs">
<text x="1273" y="280.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">厚度</text>
<text x="1575" y="280.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">2.850 nm</text>
<text x="1273" y="330.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">粗糙度</text>
<text x="1575" y="330.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">0.150 nm</text>
<text x="1273" y="380.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">密度</text>
<text x="1575" y="380.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">按深度变化</text>
</g>
<g data-name="action · 编辑梯度层">
<g data-name="btn · 编辑梯度层">
<rect x="1273" y="422" width="304" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-setting" transform="translate(1376.5 432.5) scale(0.708)" d="M3 7h5M12 7h9M3 17h10M17 17h4 M12 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0M17 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1437" y="445.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">编辑梯度层</text>
</g>
</g>
<rect x="697.479" y="665.3" width="232" height="88.2" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="698.479" y="665.85" width="230" height="86.9" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="699.479" y="666.4" width="228" height="85.6" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="700.479" y="666.95" width="226" height="84.3" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="701.479" y="667.5" width="224" height="83" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="702.479" y="668.05" width="222" height="81.7" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="703.479" y="668.6" width="220" height="80.4" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="704.479" y="669.15" width="218" height="79.1" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="705.479" y="669.7" width="216" height="77.8" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="706.479" y="670.25" width="214" height="76.5" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="707.479" y="670.8" width="212" height="75.2" rx="15" fill="#000e20" fill-opacity="0.005"/>
<rect x="708.479" y="671.35" width="210" height="73.9" rx="14" fill="#000e20" fill-opacity="0.005"/>
<rect x="709.479" y="671.9" width="208" height="72.6" rx="13" fill="#000e20" fill-opacity="0.005"/>
<rect x="710.479" y="672.45" width="206" height="71.3" rx="12" fill="#000e20" fill-opacity="0.005"/>
<rect x="711.479" y="668" width="204" height="70" rx="11" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="726.479" y="693.886" text-anchor="start" font-size="14" font-weight="580" fill="${c.ink}">界面深度   4.85 nm</text>
<text x="726.479" y="720.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">厚度变化   +0.35 nm</text>
<rect x="1418" y="256" width="164" height="38" fill="${c.base}"/>
<text x="1574" y="281.235" text-anchor="end" font-size="15" font-weight="580" font-family="Menlo, Consolas, monospace" fill="${c.accent}">2.850 nm</text>
<g data-name="info">
${c.dark ? `<rect x="1273" y="525" width="304" height="74" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="1273" y="525" width="304" height="74" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(1284.5 537.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1312" y="555.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">拖动中  ·  松开更新厚度。</text>
<text x="1312" y="577.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">按 Esc 放弃本次调整。</text>
</g>
<text x="1273" y="922.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">深度图随结构调整同步更新。</text>
`;

// 添加普通层
sheets["layer"] = c => `
<g data-layer="backdrop">
{{structure}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="395" y="239.3" width="810" height="534.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="396" y="239.85" width="808" height="532.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="397" y="240.4" width="806" height="531.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="398" y="240.95" width="804" height="530.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="399" y="241.5" width="802" height="529" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="400" y="242.05" width="800" height="527.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="401" y="242.6" width="798" height="526.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="402" y="243.15" width="796" height="525.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="403" y="243.7" width="794" height="523.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="404" y="244.25" width="792" height="522.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="405" y="244.8" width="790" height="521.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="406" y="245.35" width="788" height="519.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="407" y="245.9" width="786" height="518.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="408" y="246.45" width="784" height="517.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="409" y="242" width="782" height="516" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(441 242)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-stack" transform="translate(10.5 36.5) scale(0.958)" d="m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">添加普通层</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">Mo / Si 周期膜   /   在选中层下方插入</text>
<path data-name="icon-x" transform="translate(689 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L750 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 440L750 440" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 添加膜层">
<g data-name="btn · 添加膜层">
<rect x="610" y="459" width="108" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="664" y="482.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">添加膜层</text>
</g>
</g>
<g data-name="action · 取消">
<g data-name="btn · 取消">
<rect x="507" y="459" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="552.5" y="482.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
</g>
<text x="0" y="482.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">显示长度单位为 nm</text>
<g data-name="inp · 膜层名称">
<text x="0" y="139.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">膜层名称</text>
<rect x="0" y="152" width="349" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="175.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">保护层</text>
</g>
<g data-name="inp · 材料化学式">
<text x="369" y="139.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">材料化学式</text>
<rect x="369" y="152" width="349" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="381" y="175.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">SiO2</text>
</g>
<g data-name="inp · 厚度  d">
<text x="0" y="223.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">厚度  d</text>
<rect x="0" y="236" width="226" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="259.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">2.000</text>
<text x="214" y="259.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">nm</text>
</g>
<g data-name="inp · 密度  ρ">
<text x="246" y="223.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">密度  ρ</text>
<rect x="246" y="236" width="226" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="258" y="259.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">2.200</text>
<text x="460" y="259.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">g/cm³</text>
</g>
<g data-name="inp · 粗糙度  σ">
<text x="492" y="223.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">粗糙度  σ</text>
<rect x="492" y="236" width="226" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="504" y="259.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0.250</text>
<text x="706" y="259.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">nm</text>
</g>
<path d="M0 304L718 304" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="0" y="346.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">界面过渡</text>
<g data-name="switch">
<rect x="686" y="332" width="32" height="18" rx="9" fill="${c.edge}"/>
<circle cx="695" cy="341" r="6.8" fill="${c.base}"/>
</g>
<text x="0" y="393.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">默认用粗糙度描述界面。开启过渡后可设置分支、权重与切片上限。</text>
</g>
</g>
`;

// 界面过渡与分支
sheets["transition"] = c => `
<g data-layer="backdrop">
{{structure}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="395" y="116.3" width="810" height="780.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="396" y="116.85" width="808" height="778.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="397" y="117.4" width="806" height="777.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="398" y="117.95" width="804" height="776.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="399" y="118.5" width="802" height="775" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="400" y="119.05" width="800" height="773.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="401" y="119.6" width="798" height="772.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="402" y="120.15" width="796" height="771.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="403" y="120.7" width="794" height="769.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="404" y="121.25" width="792" height="768.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="405" y="121.8" width="790" height="767.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="406" y="122.35" width="788" height="765.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="407" y="122.9" width="786" height="764.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="408" y="123.45" width="784" height="763.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="409" y="119" width="782" height="762" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(441 119)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-stack" transform="translate(10.5 36.5) scale(0.958)" d="m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">添加普通层</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">Mo / Si 周期膜   /   在选中层下方插入</text>
<path data-name="icon-x" transform="translate(689 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L750 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 686L750 686" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 添加膜层">
<g data-name="btn · 添加膜层">
<rect x="610" y="705" width="108" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="664" y="728.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">添加膜层</text>
</g>
</g>
<g data-name="action · 取消">
<g data-name="btn · 取消">
<rect x="507" y="705" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="552.5" y="728.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
</g>
<text x="0" y="728.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">显示长度单位为 nm</text>
<g data-name="inp · 膜层名称">
<text x="0" y="139.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">膜层名称</text>
<rect x="0" y="152" width="349" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="175.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">保护层</text>
</g>
<g data-name="inp · 材料化学式">
<text x="369" y="139.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">材料化学式</text>
<rect x="369" y="152" width="349" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="381" y="175.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">SiO2</text>
</g>
<g data-name="inp · 厚度  d">
<text x="0" y="223.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">厚度  d</text>
<rect x="0" y="236" width="226" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="259.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">2.000</text>
<text x="214" y="259.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">nm</text>
</g>
<g data-name="inp · 密度  ρ">
<text x="246" y="223.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">密度  ρ</text>
<rect x="246" y="236" width="226" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="258" y="259.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">2.200</text>
<text x="460" y="259.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">g/cm³</text>
</g>
<g data-name="inp · 粗糙度  σ">
<text x="492" y="223.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">粗糙度  σ</text>
<rect x="492" y="236" width="226" height="38" rx="7" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="504" y="259.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">0.000</text>
<text x="706" y="259.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">nm</text>
</g>
<path d="M0 304L718 304" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="0" y="346.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">界面过渡</text>
<g data-name="switch">
<rect x="686" y="332" width="32" height="18" rx="9" fill="${c.accent}"/>
<circle cx="709" cy="341" r="6.8" fill="${c.base}"/>
</g>
<g data-name="inp · 切片上限">
<text x="0" y="391.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">切片上限</text>
<rect x="0" y="404" width="207" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="427.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0.100</text>
<text x="195" y="427.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">nm</text>
</g>
<g data-name="table">
<rect x="233" y="374" width="485" height="134" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="234" y="375" width="483" height="37" rx="7" fill="${c.soft}"/>
<text x="247" y="397.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">过渡类型</text>
<text x="541" y="397.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">权重</text>
<text x="704" y="397.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">宽度 (nm)</text>
<rect x="234" y="412" width="483" height="48" fill="${c.tint}"/>
<rect x="233" y="418" width="3" height="36" rx="1" fill="${c.accent}"/>
<path d="M234 412L717 412" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="247" y="440.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">erf</text>
<text x="541" y="440.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.700</text>
<text x="704" y="440.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.300</text>
<path d="M234 460L717 460" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="247" y="488.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">linear</text>
<text x="541" y="488.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.300</text>
<text x="704" y="488.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.120</text>
</g>
<rect x="0" y="472" width="207" height="99" rx="8" fill="${c.soft}"/>
<defs><linearGradient id="xf-transition-1" gradientUnits="userSpaceOnUse" x1="15" x2="15" y1="486" y2="554">
<stop offset="0" stop-color="${c.accent}" stop-opacity="0.2"/>
<stop offset="1" stop-color="${c.accent}" stop-opacity="0.01"/>
</linearGradient></defs>
<polygon points="{{p24}}" fill="url(#xf-transition-1)"/>
<polyline points="{{p25}}" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="233" y="552.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">总权重</text>
<text x="718" y="552.886" text-anchor="end" font-size="14" font-weight="600" font-family="Menlo, Consolas, monospace" fill="${c.accent}">1.000</text>
<g data-name="info">
${c.dark ? `<rect x="0" y="609" width="718" height="46" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="0" y="609" width="718" height="46" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 621.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="39" y="636.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">过渡函数已定义界面宽度。启用后，粗糙度输入框会锁定。</text>
</g>
</g>
</g>
`;

// 编辑半无限基底
sheets["back"] = c => `
<g data-layer="backdrop">
{{stack-back}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="454" y="255.3" width="692" height="502.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="455" y="255.85" width="690" height="500.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="456" y="256.4" width="688" height="499.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="457" y="256.95" width="686" height="498.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="458" y="257.5" width="684" height="497" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="459" y="258.05" width="682" height="495.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="460" y="258.6" width="680" height="494.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="461" y="259.15" width="678" height="493.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="462" y="259.7" width="676" height="491.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="463" y="260.25" width="674" height="490.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="464" y="260.8" width="672" height="489.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="465" y="261.35" width="670" height="487.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="466" y="261.9" width="668" height="486.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="467" y="262.45" width="666" height="485.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="468" y="258" width="664" height="484" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(500 258)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-stack" transform="translate(10.5 36.5) scale(0.958)" d="m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">编辑半无限基底</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">当前结构   /   末端介质</text>
<path data-name="icon-x" transform="translate(571 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L632 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 408L632 408" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 保存基底">
<g data-name="btn · 保存基底">
<rect x="492" y="427" width="108" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="546" y="450.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">保存基底</text>
</g>
</g>
<g data-name="action · 取消">
<g data-name="btn · 取消">
<rect x="389" y="427" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="434.5" y="450.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
</g>
<text x="0" y="450.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">半无限介质无需输入厚度</text>
<g data-name="inp · 材料化学式">
<text x="0" y="140.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">材料化学式</text>
<rect x="0" y="153" width="290" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="176.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">Si</text>
</g>
<g data-name="inp · 密度  ρ">
<text x="310" y="140.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">密度  ρ</text>
<rect x="310" y="153" width="290" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="322" y="176.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">2.329</text>
<text x="588" y="176.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">g/cm³</text>
</g>
<g data-name="inp · 连接界面粗糙度  σ">
<text x="0" y="230.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">连接界面粗糙度  σ</text>
<rect x="0" y="243" width="600" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="266.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0.500</text>
<text x="588" y="266.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">nm</text>
</g>
<g data-name="info">
${c.dark ? `<rect x="0" y="326" width="600" height="46" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="0" y="326" width="600" height="46" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 338.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="39" y="353.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">此处的粗糙度描述最下方有限层与基底的界面。</text>
</g>
</g>
</g>
`;

// 基底校验
sheets["bad-back"] = c => `
<g data-layer="backdrop">
{{stack-back}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="454" y="255.3" width="692" height="502.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="455" y="255.85" width="690" height="500.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="456" y="256.4" width="688" height="499.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="457" y="256.95" width="686" height="498.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="458" y="257.5" width="684" height="497" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="459" y="258.05" width="682" height="495.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="460" y="258.6" width="680" height="494.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="461" y="259.15" width="678" height="493.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="462" y="259.7" width="676" height="491.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="463" y="260.25" width="674" height="490.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="464" y="260.8" width="672" height="489.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="465" y="261.35" width="670" height="487.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="466" y="261.9" width="668" height="486.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="467" y="262.45" width="666" height="485.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="468" y="258" width="664" height="484" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(500 258)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-stack" transform="translate(10.5 36.5) scale(0.958)" d="m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">编辑半无限基底</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">当前结构   /   末端介质</text>
<path data-name="icon-x" transform="translate(571 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L632 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 408L632 408" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 保存基底">
<rect x="492" y="427" width="108" height="38" rx="8" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="546" y="450.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.subtle}">保存基底</text>
</g>
<g data-name="action · 取消">
<g data-name="btn · 取消">
<rect x="389" y="427" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="434.5" y="450.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
</g>
<text x="0" y="450.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">半无限介质无需输入厚度</text>
<g data-name="inp · 材料化学式">
<text x="0" y="140.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">材料化学式</text>
<rect x="0" y="153" width="290" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="176.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">Si</text>
</g>
<g data-name="inp · 密度  ρ">
<text x="310" y="140.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">密度  ρ</text>
<rect x="310" y="153" width="290" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="322" y="176.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">2.329</text>
<text x="588" y="176.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">g/cm³</text>
</g>
<g data-name="inp · 连接界面粗糙度  σ">
<text x="0" y="230.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">连接界面粗糙度  σ</text>
<rect x="0" y="243" width="600" height="38" rx="7" fill="${c.base}" stroke="${c.danger}" stroke-width="1"/>
<text x="12" y="266.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">−0.100</text>
<text x="588" y="266.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">nm</text>
</g>
<g data-name="info">
${c.dark ? `<rect x="0" y="326" width="600" height="46" rx="8" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="0" y="326" width="600" height="46" rx="8" fill="#b93e43" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 338.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.danger}" stroke-width="2"/>
<text x="39" y="353.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.danger}">粗糙度不能为负，请输入大于或等于 0 的值。</text>
</g>
</g>
</g>
`;

// 添加梯度层
sheets["gradient"] = c => `
<g data-layer="backdrop">
{{structure}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="353" y="132.3" width="894" height="748.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="354" y="132.85" width="892" height="746.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="355" y="133.4" width="890" height="745.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="356" y="133.95" width="888" height="744.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="357" y="134.5" width="886" height="743" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="358" y="135.05" width="884" height="741.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="359" y="135.6" width="882" height="740.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="360" y="136.15" width="880" height="739.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="361" y="136.7" width="878" height="737.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="362" y="137.25" width="876" height="736.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="363" y="137.8" width="874" height="735.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="364" y="138.35" width="872" height="733.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="365" y="138.9" width="870" height="732.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="366" y="139.45" width="868" height="731.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="367" y="135" width="866" height="730" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(399 135)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-curve" transform="translate(10.5 36.5) scale(0.958)" d="M3 3v17h18M6 7c2-3 3 9 6 4s3 5 6 4l3-3" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">添加梯度层</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">线性 SLD 梯度   /   从上界面到下界面</text>
<path data-name="icon-x" transform="translate(773 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L834 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 654L834 654" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 添加梯度层">
<g data-name="btn · 添加梯度层">
<rect x="692" y="673" width="110" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="747" y="696.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">添加梯度层</text>
</g>
</g>
<g data-name="action · 取消">
<g data-name="btn · 取消">
<rect x="589" y="673" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="634.5" y="696.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
</g>
<text x="0" y="696.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">SLD 单位为 10⁻⁶ Å⁻²</text>
<g data-name="inp · 膜层名称">
<text x="0" y="136.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">膜层名称</text>
<rect x="0" y="149" width="391" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="172.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">Mo–Si 梯度层</text>
</g>
<g data-name="inp · 厚度  d">
<text x="411" y="136.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">厚度  d</text>
<rect x="411" y="149" width="391" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="423" y="172.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">2.000</text>
<text x="790" y="172.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">nm</text>
</g>
<g data-name="inp · 上界面粗糙度  σ">
<text x="0" y="220.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">上界面粗糙度  σ</text>
<rect x="0" y="233" width="391" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="256.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0.150</text>
<text x="379" y="256.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">nm</text>
</g>
<g data-name="inp · 切片上限">
<text x="411" y="220.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">切片上限</text>
<rect x="411" y="233" width="391" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="423" y="256.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0.050</text>
<text x="790" y="256.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">nm</text>
</g>
<path d="M0 301L802 301" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="0" y="342.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">散射长度密度  /  SLD</text>
<g data-name="inp · 上侧实部">
<text x="0" y="397.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">上侧实部</text>
<rect x="0" y="410" width="189" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="433.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">73.260</text>
</g>
<g data-name="inp · 上侧吸收">
<text x="206" y="397.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">上侧吸收</text>
<rect x="206" y="410" width="189" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="218" y="433.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">1.250</text>
</g>
<g data-name="inp · 下侧实部">
<text x="0" y="489.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">下侧实部</text>
<rect x="0" y="502" width="189" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="525.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">19.630</text>
</g>
<g data-name="inp · 下侧吸收">
<text x="206" y="489.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">下侧吸收</text>
<rect x="206" y="502" width="189" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="218" y="525.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0.420</text>
</g>
<rect x="425" y="372" width="377" height="178" rx="10" fill="${c.soft}"/>
<path d="M445 398L463 398" fill="none" stroke="${c.accent}" stroke-width="2.5"/>
<text x="471" y="402.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">实部</text>
<path d="M545 398L563 398" fill="none" stroke="${c.orange}" stroke-width="2.5"/>
<text x="571" y="402.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">吸收</text>
<text x="724" y="402.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">示意</text>
<path d="M449 426L780 426" fill="none" stroke="${c.edge}" stroke-width="1" stroke-dasharray="3 4"/>
<path d="M449 455L780 455" fill="none" stroke="${c.edge}" stroke-width="1" stroke-dasharray="3 4"/>
<path d="M449 484L780 484" fill="none" stroke="${c.edge}" stroke-width="1" stroke-dasharray="3 4"/>
<path d="M449 513L780 513" fill="none" stroke="${c.edge}" stroke-width="1" stroke-dasharray="3 4"/>
<path d="M449 428L780 493" fill="none" stroke="${c.accent}" stroke-width="2.2"/>
<circle cx="449" cy="428" r="4" fill="${c.base}" stroke="${c.accent}" stroke-width="2"/>
<circle cx="780" cy="493" r="4" fill="${c.base}" stroke="${c.accent}" stroke-width="2"/>
<path d="M449 511L780 512" fill="none" stroke="${c.orange}" stroke-width="2.2"/>
<circle cx="449" cy="511" r="4" fill="${c.base}" stroke="${c.orange}" stroke-width="2"/>
<circle cx="780" cy="512" r="4" fill="${c.base}" stroke="${c.orange}" stroke-width="2"/>
<text x="445" y="536.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">上侧</text>
<text x="781" y="536.537" text-anchor="end" font-size="13" font-weight="450" fill="${c.mute}">下侧</text>
<g data-name="info">
${c.dark ? `<rect x="0" y="578" width="802" height="46" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="0" y="578" width="802" height="46" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 590.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="39" y="605.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">按深度对 SLD 实部和吸收分别插值，切片上限控制离散精度。</text>
</g>
</g>
</g>
`;

// 编辑梯度层
sheets["gradient-edit"] = c => `
<g data-layer="backdrop">
{{structure}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="353" y="132.3" width="894" height="748.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="354" y="132.85" width="892" height="746.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="355" y="133.4" width="890" height="745.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="356" y="133.95" width="888" height="744.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="357" y="134.5" width="886" height="743" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="358" y="135.05" width="884" height="741.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="359" y="135.6" width="882" height="740.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="360" y="136.15" width="880" height="739.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="361" y="136.7" width="878" height="737.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="362" y="137.25" width="876" height="736.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="363" y="137.8" width="874" height="735.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="364" y="138.35" width="872" height="733.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="365" y="138.9" width="870" height="732.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="366" y="139.45" width="868" height="731.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="367" y="135" width="866" height="730" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(399 135)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-curve" transform="translate(10.5 36.5) scale(0.958)" d="M3 3v17h18M6 7c2-3 3 9 6 4s3 5 6 4l3-3" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">编辑梯度层</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">线性 SLD 梯度   /   从上界面到下界面</text>
<path data-name="icon-x" transform="translate(773 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L834 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 654L834 654" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 保存修改">
<g data-name="btn · 保存修改">
<rect x="694" y="673" width="108" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="748" y="696.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">保存修改</text>
</g>
</g>
<g data-name="action · 取消">
<g data-name="btn · 取消">
<rect x="591" y="673" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="636.5" y="696.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
</g>
<text x="0" y="696.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">SLD 单位为 10⁻⁶ Å⁻²</text>
<g data-name="inp · 膜层名称">
<text x="0" y="136.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">膜层名称</text>
<rect x="0" y="149" width="391" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="172.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">Mo–Si 梯度层</text>
</g>
<g data-name="inp · 厚度  d">
<text x="411" y="136.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">厚度  d</text>
<rect x="411" y="149" width="391" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="423" y="172.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">2.500</text>
<text x="790" y="172.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">nm</text>
</g>
<g data-name="inp · 上界面粗糙度  σ">
<text x="0" y="220.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">上界面粗糙度  σ</text>
<rect x="0" y="233" width="391" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="256.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0.150</text>
<text x="379" y="256.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">nm</text>
</g>
<g data-name="inp · 切片上限">
<text x="411" y="220.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">切片上限</text>
<rect x="411" y="233" width="391" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="423" y="256.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0.050</text>
<text x="790" y="256.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">nm</text>
</g>
<path d="M0 301L802 301" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="0" y="342.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">散射长度密度  /  SLD</text>
<g data-name="inp · 上侧实部">
<text x="0" y="397.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">上侧实部</text>
<rect x="0" y="410" width="189" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="433.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">73.260</text>
</g>
<g data-name="inp · 上侧吸收">
<text x="206" y="397.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">上侧吸收</text>
<rect x="206" y="410" width="189" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="218" y="433.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">1.250</text>
</g>
<g data-name="inp · 下侧实部">
<text x="0" y="489.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">下侧实部</text>
<rect x="0" y="502" width="189" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="525.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">19.630</text>
</g>
<g data-name="inp · 下侧吸收">
<text x="206" y="489.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">下侧吸收</text>
<rect x="206" y="502" width="189" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="218" y="525.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0.420</text>
</g>
<rect x="425" y="372" width="377" height="178" rx="10" fill="${c.soft}"/>
<path d="M445 398L463 398" fill="none" stroke="${c.accent}" stroke-width="2.5"/>
<text x="471" y="402.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">实部</text>
<path d="M545 398L563 398" fill="none" stroke="${c.orange}" stroke-width="2.5"/>
<text x="571" y="402.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">吸收</text>
<text x="724" y="402.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">示意</text>
<path d="M449 426L780 426" fill="none" stroke="${c.edge}" stroke-width="1" stroke-dasharray="3 4"/>
<path d="M449 455L780 455" fill="none" stroke="${c.edge}" stroke-width="1" stroke-dasharray="3 4"/>
<path d="M449 484L780 484" fill="none" stroke="${c.edge}" stroke-width="1" stroke-dasharray="3 4"/>
<path d="M449 513L780 513" fill="none" stroke="${c.edge}" stroke-width="1" stroke-dasharray="3 4"/>
<path d="M449 428L780 493" fill="none" stroke="${c.accent}" stroke-width="2.2"/>
<circle cx="449" cy="428" r="4" fill="${c.base}" stroke="${c.accent}" stroke-width="2"/>
<circle cx="780" cy="493" r="4" fill="${c.base}" stroke="${c.accent}" stroke-width="2"/>
<path d="M449 511L780 512" fill="none" stroke="${c.orange}" stroke-width="2.2"/>
<circle cx="449" cy="511" r="4" fill="${c.base}" stroke="${c.orange}" stroke-width="2"/>
<circle cx="780" cy="512" r="4" fill="${c.base}" stroke="${c.orange}" stroke-width="2"/>
<text x="445" y="536.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">上侧</text>
<text x="781" y="536.537" text-anchor="end" font-size="13" font-weight="450" fill="${c.mute}">下侧</text>
<g data-name="info">
${c.dark ? `<rect x="0" y="578" width="802" height="46" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="0" y="578" width="802" height="46" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 590.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="39" y="605.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">按深度对 SLD 实部和吸收分别插值，切片上限控制离散精度。</text>
</g>
</g>
</g>
`;

// 梯度层校验
sheets["gradient-error"] = c => `
<g data-layer="backdrop">
{{structure}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="353" y="132.3" width="894" height="748.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="354" y="132.85" width="892" height="746.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="355" y="133.4" width="890" height="745.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="356" y="133.95" width="888" height="744.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="357" y="134.5" width="886" height="743" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="358" y="135.05" width="884" height="741.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="359" y="135.6" width="882" height="740.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="360" y="136.15" width="880" height="739.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="361" y="136.7" width="878" height="737.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="362" y="137.25" width="876" height="736.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="363" y="137.8" width="874" height="735.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="364" y="138.35" width="872" height="733.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="365" y="138.9" width="870" height="732.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="366" y="139.45" width="868" height="731.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="367" y="135" width="866" height="730" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(399 135)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-curve" transform="translate(10.5 36.5) scale(0.958)" d="M3 3v17h18M6 7c2-3 3 9 6 4s3 5 6 4l3-3" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">编辑梯度层</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">线性 SLD 梯度   /   从上界面到下界面</text>
<path data-name="icon-x" transform="translate(773 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L834 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 654L834 654" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 保存修改">
<rect x="694" y="673" width="108" height="38" rx="8" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="748" y="696.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.subtle}">保存修改</text>
</g>
<g data-name="action · 取消">
<g data-name="btn · 取消">
<rect x="591" y="673" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="636.5" y="696.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
</g>
<text x="0" y="696.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">SLD 单位为 10⁻⁶ Å⁻²</text>
<g data-name="inp · 膜层名称">
<text x="0" y="136.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">膜层名称</text>
<rect x="0" y="149" width="391" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="172.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">Mo–Si 梯度层</text>
</g>
<g data-name="inp · 厚度  d">
<text x="411" y="136.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">厚度  d</text>
<rect x="411" y="149" width="391" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="423" y="172.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">2.500</text>
<text x="790" y="172.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">nm</text>
</g>
<g data-name="inp · 上界面粗糙度  σ">
<text x="0" y="220.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">上界面粗糙度  σ</text>
<rect x="0" y="233" width="391" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="256.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0.150</text>
<text x="379" y="256.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">nm</text>
</g>
<g data-name="inp · 切片上限">
<text x="411" y="220.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">切片上限</text>
<rect x="411" y="233" width="391" height="38" rx="7" fill="${c.base}" stroke="${c.danger}" stroke-width="1"/>
<text x="423" y="256.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0.000</text>
<text x="790" y="256.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">nm</text>
</g>
<path d="M0 301L802 301" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="0" y="342.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">散射长度密度  /  SLD</text>
<g data-name="inp · 上侧实部">
<text x="0" y="397.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">上侧实部</text>
<rect x="0" y="410" width="189" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="433.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">73.260</text>
</g>
<g data-name="inp · 上侧吸收">
<text x="206" y="397.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">上侧吸收</text>
<rect x="206" y="410" width="189" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="218" y="433.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">1.250</text>
</g>
<g data-name="inp · 下侧实部">
<text x="0" y="489.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">下侧实部</text>
<rect x="0" y="502" width="189" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="525.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">19.630</text>
</g>
<g data-name="inp · 下侧吸收">
<text x="206" y="489.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">下侧吸收</text>
<rect x="206" y="502" width="189" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="218" y="525.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0.420</text>
</g>
<rect x="425" y="372" width="377" height="178" rx="10" fill="${c.soft}"/>
<path d="M445 398L463 398" fill="none" stroke="${c.accent}" stroke-width="2.5"/>
<text x="471" y="402.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">实部</text>
<path d="M545 398L563 398" fill="none" stroke="${c.orange}" stroke-width="2.5"/>
<text x="571" y="402.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">吸收</text>
<text x="724" y="402.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">示意</text>
<path d="M449 426L780 426" fill="none" stroke="${c.edge}" stroke-width="1" stroke-dasharray="3 4"/>
<path d="M449 455L780 455" fill="none" stroke="${c.edge}" stroke-width="1" stroke-dasharray="3 4"/>
<path d="M449 484L780 484" fill="none" stroke="${c.edge}" stroke-width="1" stroke-dasharray="3 4"/>
<path d="M449 513L780 513" fill="none" stroke="${c.edge}" stroke-width="1" stroke-dasharray="3 4"/>
<path d="M449 428L780 493" fill="none" stroke="${c.accent}" stroke-width="2.2"/>
<circle cx="449" cy="428" r="4" fill="${c.base}" stroke="${c.accent}" stroke-width="2"/>
<circle cx="780" cy="493" r="4" fill="${c.base}" stroke="${c.accent}" stroke-width="2"/>
<path d="M449 511L780 512" fill="none" stroke="${c.orange}" stroke-width="2.2"/>
<circle cx="449" cy="511" r="4" fill="${c.base}" stroke="${c.orange}" stroke-width="2"/>
<circle cx="780" cy="512" r="4" fill="${c.base}" stroke="${c.orange}" stroke-width="2"/>
<text x="445" y="536.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">上侧</text>
<text x="781" y="536.537" text-anchor="end" font-size="13" font-weight="450" fill="${c.mute}">下侧</text>
<g data-name="info">
${c.dark ? `<rect x="0" y="578" width="802" height="46" rx="8" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="0" y="578" width="802" height="46" rx="8" fill="#b93e43" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 590.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.danger}" stroke-width="2"/>
<text x="39" y="605.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.danger}">切片上限必须大于 0 nm。请检查切片厚度。</text>
</g>
</g>
</g>
`;

// 周期块与随机漂移
sheets["periodic"] = c => `
<g data-layer="backdrop">
{{structure}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="312" y="80.3" width="976" height="852.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="313" y="80.85" width="974" height="850.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="314" y="81.4" width="972" height="849.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="315" y="81.95" width="970" height="848.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="316" y="82.5" width="968" height="847" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="317" y="83.05" width="966" height="845.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="318" y="83.6" width="964" height="844.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="319" y="84.15" width="962" height="843.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="320" y="84.7" width="960" height="841.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="321" y="85.25" width="958" height="840.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="322" y="85.8" width="956" height="839.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="323" y="86.35" width="954" height="837.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="324" y="86.9" width="952" height="836.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="325" y="87.45" width="950" height="835.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="326" y="83" width="948" height="834" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(358 83)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-stack" transform="translate(10.5 36.5) scale(0.958)" d="m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">编辑周期块</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">样品结构   /   Mo 与 Si</text>
<path data-name="icon-x" transform="translate(855 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L916 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 758L916 758" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 保存周期块">
<g data-name="btn · 保存周期块">
<rect x="774" y="777" width="110" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="829" y="800.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">保存周期块</text>
</g>
</g>
<g data-name="action · 取消">
<g data-name="btn · 取消">
<rect x="671" y="777" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="716.5" y="800.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
</g>
<text x="0" y="800.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">从入射侧向基底排列子层</text>
<g data-name="inp · 周期块名称">
<text x="0" y="136.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">周期块名称</text>
<rect x="0" y="149" width="281.333" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="172.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">Mo / Si</text>
</g>
<g data-name="inp · 重复次数">
<text x="301.333" y="136.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">重复次数</text>
<rect x="301.333" y="149" width="281.333" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="313.333" y="172.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">20</text>
</g>
<g data-name="inp · 单周期厚度">
<text x="602.667" y="136.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">单周期厚度</text>
<rect x="602.667" y="149" width="281.333" height="38" rx="7" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="614.667" y="172.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">7.000</text>
<text x="872" y="172.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">nm</text>
</g>
<text x="0" y="241.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">子层顺序</text>
<g data-name="btn · 上移">
<rect x="548" y="218" width="75" height="34" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-up" transform="translate(558 226.5) scale(0.708)" d="M12 16V3M6 9l6-6 6 6M3 15v4q0 2 2 2h14q2 0 2-2v-4" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="597.5" y="239.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">上移</text>
</g>
<g data-name="btn · 下移">
<rect x="635" y="218" width="75" height="34" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-down" transform="translate(645 226.5) scale(0.708)" d="M12 3v12m-5-5 5 5 5-5M3 15v4q0 2 2 2h14q2 0 2-2v-4" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="684.5" y="239.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">下移</text>
</g>
<g data-name="btn · 添加">
<rect x="722" y="218" width="75" height="34" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-plus" transform="translate(732 226.5) scale(0.708)" d="M5 12h14M12 5v14" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="771.5" y="239.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">添加</text>
</g>
<g data-name="btn · 移除">
<rect x="809" y="218" width="75" height="34" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-x" transform="translate(819 226.5) scale(0.708)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="858.5" y="239.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">移除</text>
</g>
<g data-name="table">
<rect x="0" y="274" width="884" height="134" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="1" y="275" width="882" height="37" rx="7" fill="${c.soft}"/>
<text x="14" y="297.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">顺序</text>
<text x="84" y="297.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">名称</text>
<text x="275" y="297.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">材料</text>
<text x="563" y="297.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">厚度 (nm)</text>
<text x="719" y="297.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">密度 (g/cm³)</text>
<text x="870" y="297.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">粗糙度 (nm)</text>
<rect x="1" y="312" width="882" height="48" fill="${c.tint}"/>
<rect x="0" y="318" width="3" height="36" rx="1" fill="${c.accent}"/>
<path d="M1 312L883 312" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="14" y="340.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">01</text>
<text x="84" y="340.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">钼</text>
<text x="275" y="340.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo</text>
<text x="563" y="340.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.800</text>
<text x="719" y="340.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">9.869</text>
<text x="870" y="340.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.300</text>
<path d="M1 360L883 360" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="14" y="388.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">02</text>
<text x="84" y="388.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">硅</text>
<text x="275" y="388.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Si</text>
<text x="563" y="388.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">4.200</text>
<text x="719" y="388.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.282</text>
<text x="870" y="388.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.400</text>
</g>
<path d="M0 440L884 440" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="0" y="483.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">周期漂移</text>
<g data-name="tabs">
<rect x="507" y="462" width="377" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<text x="556.375" y="482.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">无</text>
<text x="649.125" y="482.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">线性</text>
<text x="741.875" y="482.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">正弦</text>
<rect x="788.25" y="465" width="92.75" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="834.625" y="482.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">随机</text>
</g>
<g data-name="inp · 作用目标">
<text x="0" y="534.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">作用目标</text>
<rect x="0" y="547" width="281.333" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="570.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">厚度</text>
<path data-name="icon-chev" transform="translate(255.833 558.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="inp · 随机幅度">
<text x="301.333" y="534.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">随机幅度</text>
<rect x="301.333" y="547" width="281.333" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="313.333" y="570.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0.015</text>
<text x="570.667" y="570.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">比例</text>
</g>
<g data-name="inp · 随机种子">
<text x="602.667" y="534.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">随机种子</text>
<rect x="602.667" y="547" width="281.333" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="614.667" y="570.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">2301</text>
</g>
<rect x="0" y="607" width="238" height="46" rx="6" fill="${c.soft}"/>
<polyline points="{{p26}}" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="261" y="634.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">工程种子 2301  +  块偏移 0   ·   漂移示意</text>
<g data-name="info">
${c.dark ? `<rect x="0" y="679" width="884" height="46" rx="8" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="0" y="679" width="884" height="46" rx="8" fill="#a15312" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 691.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.warn}" stroke-width="2"/>
<text x="39" y="706.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.warn}">漂移量是无量纲比例。启用漂移后需要逐周期计算，拟合时间会增加。</text>
</g>
</g>
</g>
`;

// 正弦漂移
sheets["sine"] = c => `
<g data-layer="backdrop">
{{structure}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="312" y="80.3" width="976" height="852.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="313" y="80.85" width="974" height="850.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="314" y="81.4" width="972" height="849.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="315" y="81.95" width="970" height="848.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="316" y="82.5" width="968" height="847" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="317" y="83.05" width="966" height="845.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="318" y="83.6" width="964" height="844.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="319" y="84.15" width="962" height="843.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="320" y="84.7" width="960" height="841.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="321" y="85.25" width="958" height="840.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="322" y="85.8" width="956" height="839.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="323" y="86.35" width="954" height="837.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="324" y="86.9" width="952" height="836.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="325" y="87.45" width="950" height="835.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="326" y="83" width="948" height="834" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(358 83)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-stack" transform="translate(10.5 36.5) scale(0.958)" d="m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">编辑周期块</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">样品结构   /   Mo 与 Si</text>
<path data-name="icon-x" transform="translate(855 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L916 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 758L916 758" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 保存周期块">
<g data-name="btn · 保存周期块">
<rect x="774" y="777" width="110" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="829" y="800.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">保存周期块</text>
</g>
</g>
<g data-name="action · 取消">
<g data-name="btn · 取消">
<rect x="671" y="777" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="716.5" y="800.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
</g>
<text x="0" y="800.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">从入射侧向基底排列子层</text>
<g data-name="inp · 周期块名称">
<text x="0" y="136.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">周期块名称</text>
<rect x="0" y="149" width="281.333" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="172.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">Mo / Si</text>
</g>
<g data-name="inp · 重复次数">
<text x="301.333" y="136.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">重复次数</text>
<rect x="301.333" y="149" width="281.333" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="313.333" y="172.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">20</text>
</g>
<g data-name="inp · 单周期厚度">
<text x="602.667" y="136.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">单周期厚度</text>
<rect x="602.667" y="149" width="281.333" height="38" rx="7" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="614.667" y="172.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">7.000</text>
<text x="872" y="172.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">nm</text>
</g>
<text x="0" y="241.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">子层顺序</text>
<g data-name="btn · 上移">
<rect x="548" y="218" width="75" height="34" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-up" transform="translate(558 226.5) scale(0.708)" d="M12 16V3M6 9l6-6 6 6M3 15v4q0 2 2 2h14q2 0 2-2v-4" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="597.5" y="239.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">上移</text>
</g>
<g data-name="btn · 下移">
<rect x="635" y="218" width="75" height="34" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-down" transform="translate(645 226.5) scale(0.708)" d="M12 3v12m-5-5 5 5 5-5M3 15v4q0 2 2 2h14q2 0 2-2v-4" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="684.5" y="239.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">下移</text>
</g>
<g data-name="btn · 添加">
<rect x="722" y="218" width="75" height="34" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-plus" transform="translate(732 226.5) scale(0.708)" d="M5 12h14M12 5v14" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="771.5" y="239.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">添加</text>
</g>
<g data-name="btn · 移除">
<rect x="809" y="218" width="75" height="34" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-x" transform="translate(819 226.5) scale(0.708)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="858.5" y="239.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">移除</text>
</g>
<g data-name="table">
<rect x="0" y="274" width="884" height="134" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="1" y="275" width="882" height="37" rx="7" fill="${c.soft}"/>
<text x="14" y="297.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">顺序</text>
<text x="84" y="297.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">名称</text>
<text x="275" y="297.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">材料</text>
<text x="563" y="297.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">厚度 (nm)</text>
<text x="719" y="297.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">密度 (g/cm³)</text>
<text x="870" y="297.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">粗糙度 (nm)</text>
<rect x="1" y="312" width="882" height="48" fill="${c.tint}"/>
<rect x="0" y="318" width="3" height="36" rx="1" fill="${c.accent}"/>
<path d="M1 312L883 312" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="14" y="340.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">01</text>
<text x="84" y="340.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">钼</text>
<text x="275" y="340.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo</text>
<text x="563" y="340.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.800</text>
<text x="719" y="340.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">9.869</text>
<text x="870" y="340.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.300</text>
<path d="M1 360L883 360" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="14" y="388.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">02</text>
<text x="84" y="388.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">硅</text>
<text x="275" y="388.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Si</text>
<text x="563" y="388.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">4.200</text>
<text x="719" y="388.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.282</text>
<text x="870" y="388.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.400</text>
</g>
<path d="M0 440L884 440" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="0" y="483.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">周期漂移</text>
<g data-name="tabs">
<rect x="507" y="462" width="377" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<text x="556.375" y="482.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">无</text>
<text x="649.125" y="482.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">线性</text>
<rect x="695.5" y="465" width="92.75" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="741.875" y="482.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">正弦</text>
<text x="834.625" y="482.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">随机</text>
</g>
<g data-name="inp · 作用目标">
<text x="0" y="534.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">作用目标</text>
<rect x="0" y="547" width="206" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="570.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">厚度</text>
<path data-name="icon-chev" transform="translate(180.5 558.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="inp · 正弦幅度">
<text x="226" y="534.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">正弦幅度</text>
<rect x="226" y="547" width="206" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="238" y="570.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0.020</text>
<text x="420" y="570.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">比例</text>
</g>
<g data-name="inp · 正弦周期">
<text x="452" y="534.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">正弦周期</text>
<rect x="452" y="547" width="206" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="464" y="570.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">5.00</text>
<text x="646" y="570.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">周期</text>
</g>
<g data-name="inp · 相位">
<text x="678" y="534.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">相位</text>
<rect x="678" y="547" width="206" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="690" y="570.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0.00</text>
<text x="872" y="570.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">rad</text>
</g>
<rect x="0" y="607" width="238" height="46" rx="6" fill="${c.soft}"/>
<polyline points="{{p27}}" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="261" y="634.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">正弦漂移以 5 个周期为一轮，幅度为基值的 2%。</text>
<g data-name="info">
${c.dark ? `<rect x="0" y="679" width="884" height="46" rx="8" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="0" y="679" width="884" height="46" rx="8" fill="#a15312" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 691.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.warn}" stroke-width="2"/>
<text x="39" y="706.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.warn}">漂移量是无量纲比例。启用漂移后需要逐周期计算，拟合时间会增加。</text>
</g>
</g>
</g>
`;

// 线性漂移
sheets["linear"] = c => `
<g data-layer="backdrop">
{{structure}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="312" y="80.3" width="976" height="852.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="313" y="80.85" width="974" height="850.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="314" y="81.4" width="972" height="849.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="315" y="81.95" width="970" height="848.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="316" y="82.5" width="968" height="847" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="317" y="83.05" width="966" height="845.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="318" y="83.6" width="964" height="844.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="319" y="84.15" width="962" height="843.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="320" y="84.7" width="960" height="841.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="321" y="85.25" width="958" height="840.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="322" y="85.8" width="956" height="839.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="323" y="86.35" width="954" height="837.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="324" y="86.9" width="952" height="836.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="325" y="87.45" width="950" height="835.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="326" y="83" width="948" height="834" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(358 83)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-stack" transform="translate(10.5 36.5) scale(0.958)" d="m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">编辑周期块</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">样品结构   /   Mo 与 Si</text>
<path data-name="icon-x" transform="translate(855 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L916 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 758L916 758" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 保存周期块">
<g data-name="btn · 保存周期块">
<rect x="774" y="777" width="110" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="829" y="800.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">保存周期块</text>
</g>
</g>
<g data-name="action · 取消">
<g data-name="btn · 取消">
<rect x="671" y="777" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="716.5" y="800.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
</g>
<text x="0" y="800.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">从入射侧向基底排列子层</text>
<g data-name="inp · 周期块名称">
<text x="0" y="136.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">周期块名称</text>
<rect x="0" y="149" width="281.333" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="172.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">Mo / Si</text>
</g>
<g data-name="inp · 重复次数">
<text x="301.333" y="136.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">重复次数</text>
<rect x="301.333" y="149" width="281.333" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="313.333" y="172.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">20</text>
</g>
<g data-name="inp · 单周期厚度">
<text x="602.667" y="136.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">单周期厚度</text>
<rect x="602.667" y="149" width="281.333" height="38" rx="7" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="614.667" y="172.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">7.000</text>
<text x="872" y="172.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">nm</text>
</g>
<text x="0" y="241.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">子层顺序</text>
<g data-name="btn · 上移">
<rect x="548" y="218" width="75" height="34" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-up" transform="translate(558 226.5) scale(0.708)" d="M12 16V3M6 9l6-6 6 6M3 15v4q0 2 2 2h14q2 0 2-2v-4" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="597.5" y="239.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">上移</text>
</g>
<g data-name="btn · 下移">
<rect x="635" y="218" width="75" height="34" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-down" transform="translate(645 226.5) scale(0.708)" d="M12 3v12m-5-5 5 5 5-5M3 15v4q0 2 2 2h14q2 0 2-2v-4" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="684.5" y="239.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">下移</text>
</g>
<g data-name="btn · 添加">
<rect x="722" y="218" width="75" height="34" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-plus" transform="translate(732 226.5) scale(0.708)" d="M5 12h14M12 5v14" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="771.5" y="239.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">添加</text>
</g>
<g data-name="btn · 移除">
<rect x="809" y="218" width="75" height="34" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-x" transform="translate(819 226.5) scale(0.708)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="858.5" y="239.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">移除</text>
</g>
<g data-name="table">
<rect x="0" y="274" width="884" height="134" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="1" y="275" width="882" height="37" rx="7" fill="${c.soft}"/>
<text x="14" y="297.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">顺序</text>
<text x="84" y="297.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">名称</text>
<text x="275" y="297.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">材料</text>
<text x="563" y="297.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">厚度 (nm)</text>
<text x="719" y="297.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">密度 (g/cm³)</text>
<text x="870" y="297.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">粗糙度 (nm)</text>
<rect x="1" y="312" width="882" height="48" fill="${c.tint}"/>
<rect x="0" y="318" width="3" height="36" rx="1" fill="${c.accent}"/>
<path d="M1 312L883 312" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="14" y="340.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">01</text>
<text x="84" y="340.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">钼</text>
<text x="275" y="340.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo</text>
<text x="563" y="340.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.800</text>
<text x="719" y="340.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">9.869</text>
<text x="870" y="340.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.300</text>
<path d="M1 360L883 360" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="14" y="388.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">02</text>
<text x="84" y="388.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">硅</text>
<text x="275" y="388.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Si</text>
<text x="563" y="388.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">4.200</text>
<text x="719" y="388.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.282</text>
<text x="870" y="388.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.400</text>
</g>
<path d="M0 440L884 440" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="0" y="483.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">周期漂移</text>
<g data-name="tabs">
<rect x="507" y="462" width="377" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<text x="556.375" y="482.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">无</text>
<rect x="602.75" y="465" width="92.75" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="649.125" y="482.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">线性</text>
<text x="741.875" y="482.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">正弦</text>
<text x="834.625" y="482.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">随机</text>
</g>
<g data-name="inp · 作用目标">
<text x="0" y="534.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">作用目标</text>
<rect x="0" y="547" width="432" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="570.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">厚度</text>
<path data-name="icon-chev" transform="translate(406.5 558.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="inp · 每周期增量">
<text x="452" y="534.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">每周期增量</text>
<rect x="452" y="547" width="432" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="464" y="570.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0.002</text>
<text x="872" y="570.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">比例</text>
</g>
<rect x="0" y="607" width="238" height="46" rx="6" fill="${c.soft}"/>
<polyline points="{{p28}}" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="261" y="634.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">每周期增加基值的 0.2%。</text>
<g data-name="info">
${c.dark ? `<rect x="0" y="679" width="884" height="46" rx="8" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="0" y="679" width="884" height="46" rx="8" fill="#a15312" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 691.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.warn}" stroke-width="2"/>
<text x="39" y="706.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.warn}">漂移量是无量纲比例。启用漂移后需要逐周期计算，拟合时间会增加。</text>
</g>
</g>
</g>
`;

// 周期漂移校验
sheets["period-error"] = c => `
<g data-layer="backdrop">
{{structure}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="312" y="80.3" width="976" height="852.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="313" y="80.85" width="974" height="850.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="314" y="81.4" width="972" height="849.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="315" y="81.95" width="970" height="848.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="316" y="82.5" width="968" height="847" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="317" y="83.05" width="966" height="845.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="318" y="83.6" width="964" height="844.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="319" y="84.15" width="962" height="843.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="320" y="84.7" width="960" height="841.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="321" y="85.25" width="958" height="840.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="322" y="85.8" width="956" height="839.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="323" y="86.35" width="954" height="837.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="324" y="86.9" width="952" height="836.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="325" y="87.45" width="950" height="835.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="326" y="83" width="948" height="834" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(358 83)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-stack" transform="translate(10.5 36.5) scale(0.958)" d="m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">编辑周期块</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">样品结构   /   Mo 与 Si</text>
<path data-name="icon-x" transform="translate(855 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L916 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 758L916 758" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 保存周期块">
<rect x="774" y="777" width="110" height="38" rx="8" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="829" y="800.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.subtle}">保存周期块</text>
</g>
<g data-name="action · 取消">
<g data-name="btn · 取消">
<rect x="671" y="777" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="716.5" y="800.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
</g>
<text x="0" y="800.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">从入射侧向基底排列子层</text>
<g data-name="inp · 周期块名称">
<text x="0" y="136.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">周期块名称</text>
<rect x="0" y="149" width="281.333" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="172.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">Mo / Si</text>
</g>
<g data-name="inp · 重复次数">
<text x="301.333" y="136.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">重复次数</text>
<rect x="301.333" y="149" width="281.333" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="313.333" y="172.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">20</text>
</g>
<g data-name="inp · 单周期厚度">
<text x="602.667" y="136.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">单周期厚度</text>
<rect x="602.667" y="149" width="281.333" height="38" rx="7" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="614.667" y="172.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">7.000</text>
<text x="872" y="172.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">nm</text>
</g>
<text x="0" y="241.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">子层顺序</text>
<g data-name="btn · 上移">
<rect x="548" y="218" width="75" height="34" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-up" transform="translate(558 226.5) scale(0.708)" d="M12 16V3M6 9l6-6 6 6M3 15v4q0 2 2 2h14q2 0 2-2v-4" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="597.5" y="239.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">上移</text>
</g>
<g data-name="btn · 下移">
<rect x="635" y="218" width="75" height="34" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-down" transform="translate(645 226.5) scale(0.708)" d="M12 3v12m-5-5 5 5 5-5M3 15v4q0 2 2 2h14q2 0 2-2v-4" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="684.5" y="239.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">下移</text>
</g>
<g data-name="btn · 添加">
<rect x="722" y="218" width="75" height="34" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-plus" transform="translate(732 226.5) scale(0.708)" d="M5 12h14M12 5v14" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="771.5" y="239.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">添加</text>
</g>
<g data-name="btn · 移除">
<rect x="809" y="218" width="75" height="34" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-x" transform="translate(819 226.5) scale(0.708)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="858.5" y="239.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">移除</text>
</g>
<g data-name="table">
<rect x="0" y="274" width="884" height="134" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="1" y="275" width="882" height="37" rx="7" fill="${c.soft}"/>
<text x="14" y="297.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">顺序</text>
<text x="84" y="297.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">名称</text>
<text x="275" y="297.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">材料</text>
<text x="563" y="297.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">厚度 (nm)</text>
<text x="719" y="297.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">密度 (g/cm³)</text>
<text x="870" y="297.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">粗糙度 (nm)</text>
<rect x="1" y="312" width="882" height="48" fill="${c.tint}"/>
<rect x="0" y="318" width="3" height="36" rx="1" fill="${c.accent}"/>
<path d="M1 312L883 312" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="14" y="340.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">01</text>
<text x="84" y="340.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">钼</text>
<text x="275" y="340.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo</text>
<text x="563" y="340.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.800</text>
<text x="719" y="340.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">9.869</text>
<text x="870" y="340.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.300</text>
<path d="M1 360L883 360" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="14" y="388.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">02</text>
<text x="84" y="388.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">硅</text>
<text x="275" y="388.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Si</text>
<text x="563" y="388.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">4.200</text>
<text x="719" y="388.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.282</text>
<text x="870" y="388.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.400</text>
</g>
<path d="M0 440L884 440" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="0" y="483.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">周期漂移</text>
<g data-name="tabs">
<rect x="507" y="462" width="377" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<text x="556.375" y="482.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">无</text>
<rect x="602.75" y="465" width="92.75" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="649.125" y="482.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">线性</text>
<text x="741.875" y="482.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">正弦</text>
<text x="834.625" y="482.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">随机</text>
</g>
<g data-name="inp · 作用目标">
<text x="0" y="534.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">作用目标</text>
<rect x="0" y="547" width="432" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="570.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">厚度</text>
<path data-name="icon-chev" transform="translate(406.5 558.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="inp · 每周期增量">
<text x="452" y="534.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">每周期增量</text>
<rect x="452" y="547" width="432" height="38" rx="7" fill="${c.base}" stroke="${c.danger}" stroke-width="1"/>
<text x="464" y="570.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">−0.080</text>
<text x="872" y="570.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">比例</text>
</g>
<g data-name="info">
${c.dark ? `<rect x="0" y="610" width="884" height="46" rx="8" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="0" y="610" width="884" height="46" rx="8" fill="#b93e43" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 622.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.danger}" stroke-width="2"/>
<text x="39" y="637.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.danger}">第 14 个周期的厚度将小于 0。请减小负增量的绝对值。</text>
</g>
<g data-name="info">
${c.dark ? `<rect x="0" y="679" width="884" height="46" rx="8" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="0" y="679" width="884" height="46" rx="8" fill="#a15312" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 691.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.warn}" stroke-width="2"/>
<text x="39" y="706.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.warn}">漂移量是无量纲比例。启用漂移后需要逐周期计算，拟合时间会增加。</text>
</g>
</g>
</g>
`;
