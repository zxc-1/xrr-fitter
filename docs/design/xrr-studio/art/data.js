// 测量数据

// 数据页与预设复用
sheets["data"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-6}}
{{common-graph-7}}
<g data-name="tabs">
<rect x="548" y="169" width="395" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="551" y="172" width="129.667" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="615.833" y="189.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">拟合区间</text>
<text x="745.5" y="189.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">单点掩膜</text>
<text x="875.167" y="189.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">范围掩膜</text>
</g>
<path data-name="icon-range" transform="translate(1095 112) scale(0.833)" d="M6 3H3v18h3M18 3h3v18h-3M8 12h8" fill="none" stroke="${c.mute}" stroke-width="1.85"/>
${c.dark ? `` : `<rect x="273" y="656" width="958" height="294" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="655" width="956" height="294" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="654" width="956" height="294" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="696.282" text-anchor="start" font-size="18" font-weight="600" fill="${c.ink}">测量数据</text>
<g data-name="tabs">
<rect x="905" y="674" width="299" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="908" y="677" width="146.5" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="981.25" y="694.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">原始记录</text>
<text x="1127.75" y="694.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">掩膜明细</text>
</g>
<g data-name="table">
<rect x="300" y="730" width="904" height="182" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="301" y="731" width="902" height="37" rx="7" fill="${c.soft}"/>
<text x="314" y="753.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">行号</text>
<text x="559" y="753.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">2θ  (°)</text>
<text x="776" y="753.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">原始强度</text>
<text x="993" y="753.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">参考模型</text>
<text x="1021" y="753.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">参与状态</text>
<path d="M301 768L1203 768" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="796.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">1</text>
<text x="559" y="796.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.08000</text>
<text x="776" y="796.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">8.88104e-01</text>
<text x="993" y="796.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">8.96979e-01</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="1016" y="780" width="179" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="1016" y="780" width="179" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="1105.5" y="796.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">有效</text>
</g>
<path d="M301 816L1203 816" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="844.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">2</text>
<text x="559" y="844.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.08663</text>
<text x="776" y="844.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">8.85925e-01</text>
<text x="993" y="844.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">8.95892e-01</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="1016" y="828" width="179" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="1016" y="828" width="179" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="1105.5" y="844.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">有效</text>
</g>
<path d="M301 864L1203 864" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="892.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">3</text>
<text x="559" y="892.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.09325</text>
<text x="776" y="892.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">8.89568e-01</text>
<text x="993" y="892.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">8.94801e-01</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="1016" y="876" width="179" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="1016" y="876" width="179" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="1105.5" y="892.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">有效</text>
</g>
</g>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">测量条件</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<g data-name="inp · 测量预设">
<text x="1273" y="169.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">测量预设</text>
<rect x="1273" y="182" width="304" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1285" y="205.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">Cu   /   单色光   ·   已复用</text>
<path data-name="icon-chev" transform="translate(1551.5 193.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="btn · 更换测量预设">
<rect x="1273" y="244" width="304" height="37" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-setting" transform="translate(1369.5 254) scale(0.708)" d="M3 7h5M12 7h9M3 17h10M17 17h4 M12 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0M17 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1437" y="267.386" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">更换测量预设</text>
</g>
<g data-name="pairs">
<text x="1273" y="336.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">波长 λ</text>
<text x="1575" y="336.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">1.5406 Å</text>
<text x="1273" y="381.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">角度约定</text>
<text x="1575" y="381.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">2θ</text>
<text x="1273" y="426.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">有效点数</text>
<text x="1575" y="426.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">1,800 / 1,800</text>
</g>
<path d="M1251 467L1599 467" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="1273" y="508.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">拟合区间</text>
<g data-name="inp · 下限">
<text x="1273" y="558.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">下限</text>
<rect x="1273" y="571" width="141" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1285" y="594.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0.08</text>
<text x="1402" y="594.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">°</text>
</g>
<g data-name="inp · 上限">
<text x="1435" y="558.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">上限</text>
<rect x="1435" y="571" width="141" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1447" y="594.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">12.00</text>
<text x="1564" y="594.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">°</text>
</g>
<g data-name="info">
${c.dark ? `<rect x="1273" y="658" width="304" height="78" rx="8" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="1273" y="658" width="304" height="78" rx="8" fill="#168160" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(1284.5 670.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.green}" stroke-width="2"/>
<text x="1312" y="690.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">文件已校验。确认拟合范围后，</text>
<text x="1312" y="712.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">继续检查样品结构。</text>
</g>
<g data-name="action · 检查样品结构">
<g data-name="btn · 检查样品结构">
<rect x="1273" y="889" width="304" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(1369.5 899.5) scale(0.708)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2"/>
<text x="1437" y="912.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">检查样品结构</text>
</g>
</g>
<rect x="115" y="827" width="123" height="40" fill="${c.base}"/>
<text x="230" y="854.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">1,800 / 1,800</text>
`;

// 选择拟合区间
sheets["range"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-6}}
{{common-graph-7}}
<g data-name="tabs">
<rect x="548" y="169" width="395" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="551" y="172" width="129.667" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="615.833" y="189.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">拟合区间</text>
<text x="745.5" y="189.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">单点掩膜</text>
<text x="875.167" y="189.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">范围掩膜</text>
</g>
<path data-name="icon-range" transform="translate(1095 112) scale(0.833)" d="M6 3H3v18h3M18 3h3v18h-3M8 12h8" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<rect x="356" y="223" width="84.2" height="333" fill="${c.mute}" fill-opacity="0.15"/>
<rect x="1043.633" y="223" width="154.367" height="333" fill="${c.mute}" fill-opacity="0.15"/>
<path d="M440.2 223L440.2 556" fill="none" stroke="${c.accent}" stroke-width="1.45" stroke-dasharray="5.8 4.35"/>
<circle cx="440.2" cy="223" r="4" fill="${c.base}" stroke="${c.accent}" stroke-width="1.6"/>
<rect x="386.2" y="239" width="54" height="24" rx="6" fill="${c.accent}"/>
<text x="413.2" y="255.188" text-anchor="middle" font-size="12" font-weight="570" fill="${c.primary}">1.20°</text>
<path d="M1043.633 223L1043.633 556" fill="none" stroke="${c.accent}" stroke-width="1.45" stroke-dasharray="5.8 4.35"/>
<circle cx="1043.633" cy="223" r="4" fill="${c.base}" stroke="${c.accent}" stroke-width="1.6"/>
<rect x="1043.633" y="239" width="54" height="24" rx="6" fill="${c.accent}"/>
<text x="1070.633" y="255.188" text-anchor="middle" font-size="12" font-weight="570" fill="${c.primary}">9.80°</text>
${c.dark ? `` : `<rect x="273" y="656" width="958" height="294" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="655" width="956" height="294" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="654" width="956" height="294" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="696.282" text-anchor="start" font-size="18" font-weight="600" fill="${c.ink}">测量数据</text>
<g data-name="tabs">
<rect x="905" y="674" width="299" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="908" y="677" width="146.5" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="981.25" y="694.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">原始记录</text>
<text x="1127.75" y="694.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">掩膜明细</text>
</g>
<g data-name="table">
<rect x="300" y="730" width="904" height="182" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="301" y="731" width="902" height="37" rx="7" fill="${c.soft}"/>
<text x="314" y="753.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">行号</text>
<text x="559" y="753.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">2θ  (°)</text>
<text x="776" y="753.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">原始强度</text>
<text x="993" y="753.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">参考模型</text>
<text x="1021" y="753.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">参与状态</text>
<path d="M301 768L1203 768" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="796.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">170</text>
<text x="559" y="796.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">1.19978</text>
<text x="776" y="796.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">3.36801e-02</text>
<text x="993" y="796.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">3.32578e-02</text>
${c.dark ? `<g data-name="badge · #FF9D98">` : `<g data-name="badge · #B93E43">`}
${c.dark ? `<rect x="1016" y="780" width="179" height="24" rx="12" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="1016" y="780" width="179" height="24" rx="12" fill="#b93e43" fill-opacity="0.079"/>`}
<text x="1105.5" y="796.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.danger}">区间外</text>
</g>
<rect x="301" y="816" width="902" height="48" fill="${c.tint}"/>
<rect x="300" y="822" width="3" height="36" rx="1" fill="${c.accent}"/>
<path d="M301 816L1203 816" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="844.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">171</text>
<text x="559" y="844.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">1.20640</text>
<text x="776" y="844.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">5.01122e-02</text>
<text x="993" y="844.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">5.00689e-02</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="1016" y="828" width="179" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="1016" y="828" width="179" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="1105.5" y="844.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">有效</text>
</g>
<path d="M301 864L1203 864" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="892.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">172</text>
<text x="559" y="892.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">1.21303</text>
<text x="776" y="892.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">5.93984e-02</text>
<text x="993" y="892.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">5.87159e-02</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="1016" y="876" width="179" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="1016" y="876" width="179" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="1105.5" y="892.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">有效</text>
</g>
</g>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">编辑拟合数据</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<g data-name="inp · 测量预设">
<text x="1273" y="169.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">测量预设</text>
<rect x="1273" y="182" width="304" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1285" y="205.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">Cu   /   单色光   ·   已复用</text>
<path data-name="icon-chev" transform="translate(1551.5 193.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="pairs">
<text x="1273" y="336.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">波长 λ</text>
<text x="1575" y="336.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">1.5406 Å</text>
<text x="1273" y="381.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">角度约定</text>
<text x="1575" y="381.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">2θ</text>
<text x="1273" y="426.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">有效点数</text>
<text x="1575" y="426.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">1,297 / 1,800</text>
</g>
<path d="M1251 467L1599 467" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="1273" y="508.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">拟合区间</text>
<g data-name="inp · 下限">
<text x="1273" y="558.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">下限</text>
<rect x="1273" y="571" width="141" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1285" y="594.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">1.20</text>
<text x="1402" y="594.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">°</text>
</g>
<g data-name="inp · 上限">
<text x="1435" y="558.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">上限</text>
<rect x="1435" y="571" width="141" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1447" y="594.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">9.80</text>
<text x="1564" y="594.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">°</text>
</g>
<g data-name="info">
${c.dark ? `<rect x="1273" y="658" width="304" height="80" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="1273" y="658" width="304" height="80" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(1284.5 670.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1312" y="691.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">拖动两端标记调整范围。</text>
<text x="1312" y="713.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">区间外数据保留在原始记录中。</text>
</g>
<g data-name="action · 应用区间">
<g data-name="btn · 应用区间">
<rect x="1273" y="889" width="304" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(1383.5 899.5) scale(0.708)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2"/>
<text x="1437" y="912.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">应用区间</text>
</g>
</g>
<rect x="115" y="827" width="123" height="40" fill="${c.base}"/>
<text x="230" y="854.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">1,297 / 1,800</text>
`;

// 单点掩膜
sheets["point"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-6}}
{{common-graph-7}}
<g data-name="tabs">
<rect x="548" y="169" width="395" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<text x="615.833" y="189.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">拟合区间</text>
<rect x="680.667" y="172" width="129.667" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="745.5" y="189.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">单点掩膜</text>
<text x="875.167" y="189.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">范围掩膜</text>
</g>
<path data-name="icon-range" transform="translate(1095 112) scale(0.833)" d="M6 3H3v18h3M18 3h3v18h-3M8 12h8" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<circle cx="717.275" cy="368.354" r="9" fill="${c.base}" stroke="${c.danger}" stroke-width="1.6"/>
<path data-name="icon-x" transform="translate(710.275 361.354) scale(0.583)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.danger}" stroke-width="2"/>
<rect x="722.275" y="256.654" width="239" height="103.2" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="723.275" y="257.204" width="237" height="101.9" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="724.275" y="257.754" width="235" height="100.6" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="725.275" y="258.304" width="233" height="99.3" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="726.275" y="258.854" width="231" height="98" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="727.275" y="259.404" width="229" height="96.7" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="728.275" y="259.954" width="227" height="95.4" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="729.275" y="260.504" width="225" height="94.1" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="730.275" y="261.054" width="223" height="92.8" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="731.275" y="261.604" width="221" height="91.5" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="732.275" y="262.154" width="219" height="90.2" rx="15" fill="#000e20" fill-opacity="0.005"/>
<rect x="733.275" y="262.704" width="217" height="88.9" rx="14" fill="#000e20" fill-opacity="0.005"/>
<rect x="734.275" y="263.254" width="215" height="87.6" rx="13" fill="#000e20" fill-opacity="0.005"/>
<rect x="735.275" y="263.804" width="213" height="86.3" rx="12" fill="#000e20" fill-opacity="0.005"/>
<rect x="736.275" y="259.354" width="211" height="85" rx="11" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="750.275" y="290.589" text-anchor="start" font-size="15" font-weight="550" fill="${c.danger}">排除此点</text>
<text x="750.275" y="322.24" text-anchor="start" font-size="14" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.ink}">2θ   5.14882°</text>
${c.dark ? `` : `<rect x="273" y="656" width="958" height="294" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="655" width="956" height="294" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="654" width="956" height="294" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="696.282" text-anchor="start" font-size="18" font-weight="600" fill="${c.ink}">测量数据</text>
<g data-name="tabs">
<rect x="905" y="674" width="299" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<text x="981.25" y="694.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">原始记录</text>
<rect x="1054.5" y="677" width="146.5" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1127.75" y="694.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">掩膜明细</text>
</g>
<g data-name="table">
<rect x="300" y="730" width="904" height="182" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="301" y="731" width="902" height="37" rx="7" fill="${c.soft}"/>
<text x="314" y="753.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">行号</text>
<text x="559" y="753.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">2θ  (°)</text>
<text x="776" y="753.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">原始强度</text>
<text x="993" y="753.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">参考模型</text>
<text x="1021" y="753.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">参与状态</text>
<path d="M301 768L1203 768" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="796.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">765</text>
<text x="559" y="796.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">5.14219</text>
<text x="776" y="796.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">5.41859e-04</text>
<text x="993" y="796.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">5.39051e-04</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="1016" y="780" width="179" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="1016" y="780" width="179" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="1105.5" y="796.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">有效</text>
</g>
<rect x="301" y="816" width="902" height="48" fill="${c.tint}"/>
<rect x="300" y="822" width="3" height="36" rx="1" fill="${c.accent}"/>
<path d="M301 816L1203 816" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="844.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">766</text>
<text x="559" y="844.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">5.14882</text>
<text x="776" y="844.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">3.26388e-04</text>
<text x="993" y="844.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">3.29007e-04</text>
${c.dark ? `<g data-name="badge · #FF9D98">` : `<g data-name="badge · #B93E43">`}
${c.dark ? `<rect x="1016" y="828" width="179" height="24" rx="12" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="1016" y="828" width="179" height="24" rx="12" fill="#b93e43" fill-opacity="0.079"/>`}
<text x="1105.5" y="844.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.danger}">单点排除</text>
</g>
<path d="M301 864L1203 864" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="892.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">767</text>
<text x="559" y="892.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">5.15544</text>
<text x="776" y="892.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.33545e-04</text>
<text x="993" y="892.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.29814e-04</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="1016" y="876" width="179" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="1016" y="876" width="179" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="1105.5" y="892.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">有效</text>
</g>
</g>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">编辑拟合数据</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<g data-name="inp · 测量预设">
<text x="1273" y="169.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">测量预设</text>
<rect x="1273" y="182" width="304" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1285" y="205.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">Cu   /   单色光   ·   已复用</text>
<path data-name="icon-chev" transform="translate(1551.5 193.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="pairs">
<text x="1273" y="336.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">波长 λ</text>
<text x="1575" y="336.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">1.5406 Å</text>
<text x="1273" y="381.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">角度约定</text>
<text x="1575" y="381.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">2θ</text>
<text x="1273" y="426.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">有效点数</text>
<text x="1575" y="426.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">1,799 / 1,800</text>
</g>
<path d="M1251 467L1599 467" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="1273" y="508.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">拟合区间</text>
<g data-name="inp · 下限">
<text x="1273" y="558.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">下限</text>
<rect x="1273" y="571" width="141" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1285" y="594.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0.08</text>
<text x="1402" y="594.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">°</text>
</g>
<g data-name="inp · 上限">
<text x="1435" y="558.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">上限</text>
<rect x="1435" y="571" width="141" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1447" y="594.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">12.00</text>
<text x="1564" y="594.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">°</text>
</g>
<g data-name="info">
${c.dark ? `<rect x="1273" y="658" width="304" height="80" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="1273" y="658" width="304" height="80" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(1284.5 670.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1312" y="691.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">已选中 1 个点。</text>
<text x="1312" y="713.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">按 Esc 可取消本次操作。</text>
</g>
<g data-name="action · 排除所选点">
<g data-name="btn · 排除所选点">
<rect x="1273" y="889" width="304" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(1376.5 899.5) scale(0.708)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2"/>
<text x="1437" y="912.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">排除所选点</text>
</g>
</g>
<rect x="115" y="827" width="123" height="40" fill="${c.base}"/>
<text x="230" y="854.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">1,799 / 1,800</text>
`;

// 范围掩膜
sheets["mask"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-6}}
{{common-graph-7}}
<g data-name="tabs">
<rect x="548" y="169" width="395" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<text x="615.833" y="189.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">拟合区间</text>
<text x="745.5" y="189.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">单点掩膜</text>
<rect x="810.333" y="172" width="129.667" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="875.167" y="189.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">范围掩膜</text>
</g>
<path data-name="icon-range" transform="translate(1095 112) scale(0.833)" d="M6 3H3v18h3M18 3h3v18h-3M8 12h8" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<rect x="664.733" y="223" width="49.117" height="333" fill="${c.danger}" fill-opacity="0.14"/>
<path d="M664.733 223L664.733 556" fill="none" stroke="${c.danger}" stroke-width="1.45" stroke-dasharray="5.8 4.35"/>
<circle cx="664.733" cy="223" r="4" fill="${c.base}" stroke="${c.danger}" stroke-width="1.6"/>
<rect x="610.733" y="239" width="54" height="24" rx="6" fill="${c.danger}"/>
<text x="637.733" y="255.188" text-anchor="middle" font-size="12" font-weight="570" fill="${c.primary}">4.40°</text>
<path d="M713.85 223L713.85 556" fill="none" stroke="${c.danger}" stroke-width="1.45" stroke-dasharray="5.8 4.35"/>
<circle cx="713.85" cy="223" r="4" fill="${c.base}" stroke="${c.danger}" stroke-width="1.6"/>
<rect x="713.85" y="239" width="54" height="24" rx="6" fill="${c.danger}"/>
<text x="740.85" y="255.188" text-anchor="middle" font-size="12" font-weight="570" fill="${c.primary}">5.10°</text>
${c.dark ? `` : `<rect x="273" y="656" width="958" height="294" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="655" width="956" height="294" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="654" width="956" height="294" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="696.282" text-anchor="start" font-size="18" font-weight="600" fill="${c.ink}">测量数据</text>
<g data-name="tabs">
<rect x="905" y="674" width="299" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<text x="981.25" y="694.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">原始记录</text>
<rect x="1054.5" y="677" width="146.5" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1127.75" y="694.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">掩膜明细</text>
</g>
<g data-name="table">
<rect x="300" y="730" width="904" height="182" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="301" y="731" width="902" height="37" rx="7" fill="${c.soft}"/>
<text x="314" y="753.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">行号</text>
<text x="559" y="753.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">2θ  (°)</text>
<text x="776" y="753.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">原始强度</text>
<text x="993" y="753.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">参考模型</text>
<text x="1021" y="753.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">参与状态</text>
<path d="M301 768L1203 768" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="796.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">652</text>
<text x="559" y="796.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">4.39346</text>
<text x="776" y="796.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">3.91290e-05</text>
<text x="993" y="796.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">3.92235e-05</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="1016" y="780" width="179" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="1016" y="780" width="179" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="1105.5" y="796.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">有效</text>
</g>
<rect x="301" y="816" width="902" height="48" fill="${c.tint}"/>
<rect x="300" y="822" width="3" height="36" rx="1" fill="${c.accent}"/>
<path d="M301 816L1203 816" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="844.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">653</text>
<text x="559" y="844.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">4.40009</text>
<text x="776" y="844.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">3.60873e-05</text>
<text x="993" y="844.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">3.62666e-05</text>
${c.dark ? `<g data-name="badge · #FF9D98">` : `<g data-name="badge · #B93E43">`}
${c.dark ? `<rect x="1016" y="828" width="179" height="24" rx="12" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="1016" y="828" width="179" height="24" rx="12" fill="#b93e43" fill-opacity="0.079"/>`}
<text x="1105.5" y="844.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.danger}">范围排除</text>
</g>
<path d="M301 864L1203 864" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="892.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">654</text>
<text x="559" y="892.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">4.40671</text>
<text x="776" y="892.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">3.98733e-05</text>
<text x="993" y="892.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">3.96700e-05</text>
${c.dark ? `<g data-name="badge · #FF9D98">` : `<g data-name="badge · #B93E43">`}
${c.dark ? `<rect x="1016" y="876" width="179" height="24" rx="12" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="1016" y="876" width="179" height="24" rx="12" fill="#b93e43" fill-opacity="0.079"/>`}
<text x="1105.5" y="892.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.danger}">范围排除</text>
</g>
</g>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">编辑拟合数据</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<g data-name="inp · 测量预设">
<text x="1273" y="169.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">测量预设</text>
<rect x="1273" y="182" width="304" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1285" y="205.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">Cu   /   单色光   ·   已复用</text>
<path data-name="icon-chev" transform="translate(1551.5 193.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="pairs">
<text x="1273" y="336.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">波长 λ</text>
<text x="1575" y="336.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">1.5406 Å</text>
<text x="1273" y="381.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">角度约定</text>
<text x="1575" y="381.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">2θ</text>
<text x="1273" y="426.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">有效点数</text>
<text x="1575" y="426.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">1,694 / 1,800</text>
</g>
<path d="M1251 467L1599 467" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="1273" y="508.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">拟合区间</text>
<g data-name="inp · 下限">
<text x="1273" y="558.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">下限</text>
<rect x="1273" y="571" width="141" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1285" y="594.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0.08</text>
<text x="1402" y="594.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">°</text>
</g>
<g data-name="inp · 上限">
<text x="1435" y="558.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">上限</text>
<rect x="1435" y="571" width="141" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1447" y="594.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">12.00</text>
<text x="1564" y="594.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">°</text>
</g>
<g data-name="info">
${c.dark ? `<rect x="1273" y="658" width="304" height="80" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="1273" y="658" width="304" height="80" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(1284.5 670.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1312" y="691.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">已圈选 106 个点。</text>
<text x="1312" y="713.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">按 Esc 可取消本次操作。</text>
</g>
<g data-name="action · 应用范围掩膜">
<g data-name="btn · 应用范围掩膜">
<rect x="1273" y="889" width="304" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(1369.5 899.5) scale(0.708)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2"/>
<text x="1437" y="912.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">应用范围掩膜</text>
</g>
</g>
<rect x="115" y="827" width="123" height="40" fill="${c.base}"/>
<text x="230" y="854.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">1,694 / 1,800</text>
`;

// 源文件内容变化
sheets["changed"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-6}}
${c.dark ? `` : `<rect x="273" y="90" width="958" height="860" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="860" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="860" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="131.631" text-anchor="start" font-size="19" font-weight="620" fill="${c.ink}">源文件检查</text>
<text x="1204" y="129.886" text-anchor="end" font-size="14" font-weight="490" fill="${c.mute}">mo-si-periodic   /   数据完整性</text>
<path d="M274 161L1230 161" fill="none" stroke="${c.stroke}" stroke-width="1"/>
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
<rect x="0" y="970" width="450" height="28" fill="${c.base}"/>
<path data-name="icon-info" transform="translate(16 976) scale(0.667)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.danger}" stroke-width="1.85"/>
<text x="41" y="988.537" text-anchor="start" font-size="13" font-weight="450" fill="${c.danger}">源文件异常   ·   操作受限</text>
<rect x="1185" y="970" width="215" height="28" fill="${c.base}"/>
<circle cx="1207" cy="984" r="3" fill="${c.danger}"/>
<text x="1219" y="988.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">需要处理</text>
<text x="300" y="217.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">文件内容已变化</text>
<text x="300" y="244.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">Measurements / Wafer 03 / mo-si-periodic.xy</text>
${c.dark ? `<g data-name="badge · #FF9D98">` : `<g data-name="badge · #B93E43">`}
${c.dark ? `<rect x="1040" y="202" width="165" height="24" rx="12" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="1040" y="202" width="165" height="24" rx="12" fill="#b93e43" fill-opacity="0.079"/>`}
<text x="1122.5" y="218.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.danger}">hash_mismatch</text>
</g>
<rect x="300" y="307" width="904" height="99" rx="9" fill="${c.soft}"/>
<text x="320" y="337.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">项目记录的 SHA-256</text>
<text x="320" y="376.235" text-anchor="start" font-size="15" font-weight="510" font-family="Menlo, Consolas, monospace" fill="${c.body}">5bcdf3669698c4482e409b65fca794e500c41924953bc4f12dfe1aeee5d3bd70</text>
<rect x="300" y="437" width="904" height="99" rx="9" fill="${c.soft}"/>
<text x="320" y="467.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">当前文件的 SHA-256</text>
<text x="320" y="506.235" text-anchor="start" font-size="15" font-weight="510" font-family="Menlo, Consolas, monospace" fill="${c.danger}">fb80bb78f7dc413d2e40809da8be4dda87ddb748e7b612eef514fa228927bd8f</text>
<g data-name="info">
${c.dark ? `<rect x="300" y="579" width="904" height="55" rx="8" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="300" y="579" width="904" height="55" rx="8" fill="#b93e43" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(311.5 591.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.danger}" stroke-width="2"/>
<text x="339" y="611.386" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.danger}">源文件与项目记录不一致。请核对文件内容后决定是否接受当前数据。</text>
</g>
<text x="300" y="709.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">受影响的操作</text>
<g data-name="table">
<rect x="300" y="747" width="904" height="100" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="301" y="748" width="902" height="37" rx="7" fill="${c.soft}"/>
<text x="314" y="770.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">数据集</text>
<text x="533" y="770.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">受影响内容</text>
<text x="1026" y="770.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">当前状态</text>
<path d="M301 785L1203 785" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="820.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">mo-si-periodic</text>
<text x="533" y="820.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">旧结果与检查点已失效，拟合及导出暂停</text>
${c.dark ? `<g data-name="badge · #FFBD71">` : `<g data-name="badge · #A15312">`}
${c.dark ? `<rect x="1021" y="804" width="174" height="24" rx="12" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="1021" y="804" width="174" height="24" rx="12" fill="#a15312" fill-opacity="0.079"/>`}
<text x="1108" y="820.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.warn}">请处理来源</text>
</g>
</g>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">恢复数据源</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<text x="1273" y="181.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">使用原路径</text>
<text x="1273" y="208.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">接受此路径当前文件的内容。</text>
<g data-name="action · 重新加载数据源">
<g data-name="btn · 重新加载数据源">
<rect x="1273" y="245" width="304" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-reset" transform="translate(1362.5 255.5) scale(0.708)" d="M3 5v6h6 M3.5 10a8.5 8.5 0 1 1 1.4 7" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1437" y="268.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">重新加载数据源</text>
</g>
</g>
<path d="M1251 333L1598 333" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="1273" y="394.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">选择另一文件</text>
<text x="1273" y="421.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">核对新位置和摘要后再更新。</text>
<g data-name="action · 重新链接数据源">
<g data-name="btn · 重新链接数据源">
<rect x="1273" y="457" width="304" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-link" transform="translate(1362.5 467.5) scale(0.708)" d="M9 15l6-6M7 11l-2 2a4 4 0 0 0 6 6l2-2m-2-10 2-2a4 4 0 0 1 6 6l-2 2" fill="none" stroke="${c.primary}" stroke-width="2"/>
<text x="1437" y="480.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">重新链接数据源</text>
</g>
</g>
<g data-name="info">
${c.dark ? `<rect x="1273" y="551" width="304" height="78" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="1273" y="551" width="304" height="78" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(1284.5 563.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1312" y="583.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">确认前保留原项目中的源声明，</text>
<text x="1312" y="605.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">不会自动采用变化后的数据。</text>
</g>
`;

// 找不到源文件
sheets["missing"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-6}}
${c.dark ? `` : `<rect x="273" y="90" width="958" height="860" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="860" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="860" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="131.631" text-anchor="start" font-size="19" font-weight="620" fill="${c.ink}">源文件检查</text>
<text x="1204" y="129.886" text-anchor="end" font-size="14" font-weight="490" fill="${c.mute}">mo-si-periodic   /   数据完整性</text>
<path d="M274 161L1230 161" fill="none" stroke="${c.stroke}" stroke-width="1"/>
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
<rect x="0" y="970" width="450" height="28" fill="${c.base}"/>
<path data-name="icon-info" transform="translate(16 976) scale(0.667)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.danger}" stroke-width="1.85"/>
<text x="41" y="988.537" text-anchor="start" font-size="13" font-weight="450" fill="${c.danger}">源文件异常   ·   操作受限</text>
<rect x="1185" y="970" width="215" height="28" fill="${c.base}"/>
<circle cx="1207" cy="984" r="3" fill="${c.danger}"/>
<text x="1219" y="988.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">需要处理</text>
<text x="300" y="217.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">未找到源文件</text>
<text x="300" y="244.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">Measurements / Wafer 03 / mo-si-periodic.xy</text>
${c.dark ? `<g data-name="badge · #FF9D98">` : `<g data-name="badge · #B93E43">`}
${c.dark ? `<rect x="1040" y="202" width="165" height="24" rx="12" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="1040" y="202" width="165" height="24" rx="12" fill="#b93e43" fill-opacity="0.079"/>`}
<text x="1122.5" y="218.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.danger}">missing</text>
</g>
<rect x="300" y="307" width="904" height="99" rx="9" fill="${c.soft}"/>
<text x="320" y="337.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">项目记录的 SHA-256</text>
<text x="320" y="376.235" text-anchor="start" font-size="15" font-weight="510" font-family="Menlo, Consolas, monospace" fill="${c.body}">5bcdf3669698c4482e409b65fca794e500c41924953bc4f12dfe1aeee5d3bd70</text>
<rect x="300" y="437" width="904" height="99" rx="9" fill="${c.soft}"/>
<text x="320" y="467.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">当前文件的 SHA-256</text>
<text x="320" y="506.235" text-anchor="start" font-size="15" font-weight="510" font-family="Menlo, Consolas, monospace" fill="${c.danger}">不可用</text>
<g data-name="info">
${c.dark ? `<rect x="300" y="579" width="904" height="55" rx="8" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="300" y="579" width="904" height="55" rx="8" fill="#b93e43" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(311.5 591.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.danger}" stroke-width="2"/>
<text x="339" y="611.386" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.danger}">请确认测量文件是否移动或重命名，再选择新路径。</text>
</g>
<text x="300" y="709.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">受影响的操作</text>
<g data-name="table">
<rect x="300" y="747" width="904" height="100" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="301" y="748" width="902" height="37" rx="7" fill="${c.soft}"/>
<text x="314" y="770.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">数据集</text>
<text x="533" y="770.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">受影响内容</text>
<text x="1026" y="770.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">当前状态</text>
<path d="M301 785L1203 785" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="820.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">mo-si-periodic</text>
<text x="533" y="820.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">旧结果与检查点已失效，拟合及导出暂停</text>
${c.dark ? `<g data-name="badge · #FFBD71">` : `<g data-name="badge · #A15312">`}
${c.dark ? `<rect x="1021" y="804" width="174" height="24" rx="12" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="1021" y="804" width="174" height="24" rx="12" fill="#a15312" fill-opacity="0.079"/>`}
<text x="1108" y="820.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.warn}">请处理来源</text>
</g>
</g>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">恢复数据源</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<text x="1273" y="181.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">使用原路径</text>
<text x="1273" y="208.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">接受此路径当前文件的内容。</text>
<g data-name="action · 重新加载数据源">
<g data-name="btn · 重新加载数据源">
<rect x="1273" y="245" width="304" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-reset" transform="translate(1362.5 255.5) scale(0.708)" d="M3 5v6h6 M3.5 10a8.5 8.5 0 1 1 1.4 7" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1437" y="268.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">重新加载数据源</text>
</g>
</g>
<path d="M1251 333L1598 333" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="1273" y="394.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">选择另一文件</text>
<text x="1273" y="421.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">核对新位置和摘要后再更新。</text>
<g data-name="action · 重新链接数据源">
<g data-name="btn · 重新链接数据源">
<rect x="1273" y="457" width="304" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-link" transform="translate(1362.5 467.5) scale(0.708)" d="M9 15l6-6M7 11l-2 2a4 4 0 0 0 6 6l2-2m-2-10 2-2a4 4 0 0 1 6 6l-2 2" fill="none" stroke="${c.primary}" stroke-width="2"/>
<text x="1437" y="480.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">重新链接数据源</text>
</g>
</g>
<g data-name="info">
${c.dark ? `<rect x="1273" y="551" width="304" height="78" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="1273" y="551" width="304" height="78" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(1284.5 563.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1312" y="583.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">确认前保留原项目中的源声明，</text>
<text x="1312" y="605.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">不会自动采用变化后的数据。</text>
</g>
`;

// 源文件不可读
sheets["denied"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-6}}
${c.dark ? `` : `<rect x="273" y="90" width="958" height="860" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="860" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="860" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="131.631" text-anchor="start" font-size="19" font-weight="620" fill="${c.ink}">源文件检查</text>
<text x="1204" y="129.886" text-anchor="end" font-size="14" font-weight="490" fill="${c.mute}">mo-si-periodic   /   数据完整性</text>
<path d="M274 161L1230 161" fill="none" stroke="${c.stroke}" stroke-width="1"/>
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
<rect x="0" y="970" width="450" height="28" fill="${c.base}"/>
<path data-name="icon-info" transform="translate(16 976) scale(0.667)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.danger}" stroke-width="1.85"/>
<text x="41" y="988.537" text-anchor="start" font-size="13" font-weight="450" fill="${c.danger}">源文件异常   ·   操作受限</text>
<rect x="1185" y="970" width="215" height="28" fill="${c.base}"/>
<circle cx="1207" cy="984" r="3" fill="${c.danger}"/>
<text x="1219" y="988.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">需要处理</text>
<text x="300" y="217.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">无法读取源文件</text>
<text x="300" y="244.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">Measurements / Wafer 03 / mo-si-periodic.xy</text>
${c.dark ? `<g data-name="badge · #FF9D98">` : `<g data-name="badge · #B93E43">`}
${c.dark ? `<rect x="1040" y="202" width="165" height="24" rx="12" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="1040" y="202" width="165" height="24" rx="12" fill="#b93e43" fill-opacity="0.079"/>`}
<text x="1122.5" y="218.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.danger}">unreadable</text>
</g>
<rect x="300" y="307" width="904" height="99" rx="9" fill="${c.soft}"/>
<text x="320" y="337.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">项目记录的 SHA-256</text>
<text x="320" y="376.235" text-anchor="start" font-size="15" font-weight="510" font-family="Menlo, Consolas, monospace" fill="${c.body}">5bcdf3669698c4482e409b65fca794e500c41924953bc4f12dfe1aeee5d3bd70</text>
<rect x="300" y="437" width="904" height="99" rx="9" fill="${c.soft}"/>
<text x="320" y="467.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">当前文件的 SHA-256</text>
<text x="320" y="506.235" text-anchor="start" font-size="15" font-weight="510" font-family="Menlo, Consolas, monospace" fill="${c.danger}">不可用</text>
<g data-name="info">
${c.dark ? `<rect x="300" y="579" width="904" height="55" rx="8" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="300" y="579" width="904" height="55" rx="8" fill="#b93e43" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(311.5 591.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.danger}" stroke-width="2"/>
<text x="339" y="611.386" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.danger}">PermissionError · Permission denied.   请检查文件读取权限。</text>
</g>
<text x="300" y="709.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">受影响的操作</text>
<g data-name="table">
<rect x="300" y="747" width="904" height="100" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="301" y="748" width="902" height="37" rx="7" fill="${c.soft}"/>
<text x="314" y="770.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">数据集</text>
<text x="533" y="770.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">受影响内容</text>
<text x="1026" y="770.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">当前状态</text>
<path d="M301 785L1203 785" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="820.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">mo-si-periodic</text>
<text x="533" y="820.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">旧结果与检查点已失效，拟合及导出暂停</text>
${c.dark ? `<g data-name="badge · #FFBD71">` : `<g data-name="badge · #A15312">`}
${c.dark ? `<rect x="1021" y="804" width="174" height="24" rx="12" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="1021" y="804" width="174" height="24" rx="12" fill="#a15312" fill-opacity="0.079"/>`}
<text x="1108" y="820.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.warn}">请处理来源</text>
</g>
</g>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">恢复数据源</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<text x="1273" y="181.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">使用原路径</text>
<text x="1273" y="208.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">接受此路径当前文件的内容。</text>
<g data-name="action · 重新加载数据源">
<g data-name="btn · 重新加载数据源">
<rect x="1273" y="245" width="304" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-reset" transform="translate(1362.5 255.5) scale(0.708)" d="M3 5v6h6 M3.5 10a8.5 8.5 0 1 1 1.4 7" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1437" y="268.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">重新加载数据源</text>
</g>
</g>
<path d="M1251 333L1598 333" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="1273" y="394.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">选择另一文件</text>
<text x="1273" y="421.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">核对新位置和摘要后再更新。</text>
<g data-name="action · 重新链接数据源">
<g data-name="btn · 重新链接数据源">
<rect x="1273" y="457" width="304" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-link" transform="translate(1362.5 467.5) scale(0.708)" d="M9 15l6-6M7 11l-2 2a4 4 0 0 0 6 6l2-2m-2-10 2-2a4 4 0 0 1 6 6l-2 2" fill="none" stroke="${c.primary}" stroke-width="2"/>
<text x="1437" y="480.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">重新链接数据源</text>
</g>
</g>
<g data-name="info">
${c.dark ? `<rect x="1273" y="551" width="304" height="78" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="1273" y="551" width="304" height="78" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(1284.5 563.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1312" y="583.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">确认前保留原项目中的源声明，</text>
<text x="1312" y="605.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">不会自动采用变化后的数据。</text>
</g>
`;

// 重新加载确认
sheets["reload"] = c => `
<g data-layer="backdrop">
{{changed}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="330.5" y="176.3" width="939" height="660.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="331.5" y="176.85" width="937" height="658.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="332.5" y="177.4" width="935" height="657.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="333.5" y="177.95" width="933" height="656.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="334.5" y="178.5" width="931" height="655" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="335.5" y="179.05" width="929" height="653.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="336.5" y="179.6" width="927" height="652.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="337.5" y="180.15" width="925" height="651.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="338.5" y="180.7" width="923" height="649.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="339.5" y="181.25" width="921" height="648.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="340.5" y="181.8" width="919" height="647.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="341.5" y="182.35" width="917" height="645.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="342.5" y="182.9" width="915" height="644.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="343.5" y="183.45" width="913" height="643.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="344.5" y="179" width="911" height="642" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(376.5 179)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-link" transform="translate(10.5 36.5) scale(0.958)" d="M9 15l6-6M7 11l-2 2a4 4 0 0 0 6 6l2-2m-2-10 2-2a4 4 0 0 1 6 6l-2 2" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">确认重新加载数据源</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">mo-si-periodic    /    请逐项核对路径和文件摘要</text>
<path data-name="icon-x" transform="translate(818 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L879 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 566L879 566" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 接受新数据源">
<g data-name="btn · 接受新数据源">
<rect x="723" y="585" width="124" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="785" y="608.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">接受新数据源</text>
</g>
</g>
<g data-name="action · 取消">
<g data-name="btn · 取消">
<rect x="620" y="585" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="665.5" y="608.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
</g>
<text x="0" y="608.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">默认取消   ·   仅本次确认生效</text>
<text x="0" y="132.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">原路径</text>
<text x="0" y="160.584" text-anchor="start" font-size="16" font-weight="560" fill="${c.ink}">Measurements / Wafer 03 / mo-si-periodic.xy</text>
<text x="0" y="200.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">原记录 SHA-256</text>
<text x="0" y="227.886" text-anchor="start" font-size="14" font-weight="530" font-family="Menlo, Consolas, monospace" fill="${c.body}">5bcdf3669698c4482e409b65fca794e500c41924953bc4f12dfe1aeee5d3bd70</text>
<text x="0" y="268.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">原路径当前 SHA-256</text>
<text x="0" y="295.886" text-anchor="start" font-size="14" font-weight="530" font-family="Menlo, Consolas, monospace" fill="${c.body}">fb80bb78f7dc413d2e40809da8be4dda87ddb748e7b612eef514fa228927bd8f</text>
<path d="M0 312L847 312" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="0" y="336.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">新路径</text>
<text x="0" y="364.584" text-anchor="start" font-size="16" font-weight="560" fill="${c.ink}">Measurements / Wafer 03 / mo-si-periodic.xy</text>
<text x="0" y="404.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">新文件 SHA-256</text>
<text x="0" y="431.886" text-anchor="start" font-size="14" font-weight="530" font-family="Menlo, Consolas, monospace" fill="${c.accent}">fb80bb78f7dc413d2e40809da8be4dda87ddb748e7b612eef514fa228927bd8f</text>
<rect x="617" y="582" width="97" height="44" rx="9" fill="none" stroke="${c.accent}" stroke-opacity="0.25" stroke-width="3"/>
<rect x="620" y="585" width="91" height="38" rx="7" fill="none" stroke="${c.accent}" stroke-width="1.5"/>
<g data-name="info">
${c.dark ? `<rect x="0" y="465" width="847" height="73" rx="8" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="0" y="465" width="847" height="73" rx="8" fill="#a15312" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 477.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.warn}" stroke-width="2"/>
<text x="39" y="495.386" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.warn}">接受后会更新源声明，清除依赖旧数据的结构证据、标度先验、结果与检查点。</text>
<text x="39" y="517.386" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.warn}">无法沿用的参数设置会在加载成功后列出。</text>
</g>
</g>
</g>
`;

// 重新链接确认
sheets["relink"] = c => `
<g data-layer="backdrop">
{{changed}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="330.5" y="176.3" width="939" height="660.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="331.5" y="176.85" width="937" height="658.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="332.5" y="177.4" width="935" height="657.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="333.5" y="177.95" width="933" height="656.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="334.5" y="178.5" width="931" height="655" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="335.5" y="179.05" width="929" height="653.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="336.5" y="179.6" width="927" height="652.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="337.5" y="180.15" width="925" height="651.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="338.5" y="180.7" width="923" height="649.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="339.5" y="181.25" width="921" height="648.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="340.5" y="181.8" width="919" height="647.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="341.5" y="182.35" width="917" height="645.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="342.5" y="182.9" width="915" height="644.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="343.5" y="183.45" width="913" height="643.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="344.5" y="179" width="911" height="642" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(376.5 179)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-link" transform="translate(10.5 36.5) scale(0.958)" d="M9 15l6-6M7 11l-2 2a4 4 0 0 0 6 6l2-2m-2-10 2-2a4 4 0 0 1 6 6l-2 2" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">确认重新链接数据源</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">mo-si-periodic    /    请逐项核对路径和文件摘要</text>
<path data-name="icon-x" transform="translate(818 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L879 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 566L879 566" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 接受新数据源">
<g data-name="btn · 接受新数据源">
<rect x="723" y="585" width="124" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="785" y="608.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">接受新数据源</text>
</g>
</g>
<g data-name="action · 取消">
<g data-name="btn · 取消">
<rect x="620" y="585" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="665.5" y="608.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
</g>
<text x="0" y="608.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">默认取消   ·   仅本次确认生效</text>
<text x="0" y="132.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">原路径</text>
<text x="0" y="160.584" text-anchor="start" font-size="16" font-weight="560" fill="${c.ink}">Measurements / Wafer 03 / mo-si-periodic.xy</text>
<text x="0" y="200.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">原记录 SHA-256</text>
<text x="0" y="227.886" text-anchor="start" font-size="14" font-weight="530" font-family="Menlo, Consolas, monospace" fill="${c.body}">5bcdf3669698c4482e409b65fca794e500c41924953bc4f12dfe1aeee5d3bd70</text>
<text x="0" y="268.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">原路径当前 SHA-256</text>
<text x="0" y="295.886" text-anchor="start" font-size="14" font-weight="530" font-family="Menlo, Consolas, monospace" fill="${c.body}">fb80bb78f7dc413d2e40809da8be4dda87ddb748e7b612eef514fa228927bd8f</text>
<path d="M0 312L847 312" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="0" y="336.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">新路径</text>
<text x="0" y="364.584" text-anchor="start" font-size="16" font-weight="560" fill="${c.ink}">Archive / Wafer 03 / mo-si-periodic.xy</text>
<text x="0" y="404.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">新文件 SHA-256</text>
<text x="0" y="431.886" text-anchor="start" font-size="14" font-weight="530" font-family="Menlo, Consolas, monospace" fill="${c.accent}">5bcdf3669698c4482e409b65fca794e500c41924953bc4f12dfe1aeee5d3bd70</text>
<rect x="617" y="582" width="97" height="44" rx="9" fill="none" stroke="${c.accent}" stroke-opacity="0.25" stroke-width="3"/>
<rect x="620" y="585" width="91" height="38" rx="7" fill="none" stroke="${c.accent}" stroke-width="1.5"/>
<g data-name="info">
${c.dark ? `<rect x="0" y="465" width="847" height="73" rx="8" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="0" y="465" width="847" height="73" rx="8" fill="#a15312" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 477.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.warn}" stroke-width="2"/>
<text x="39" y="495.386" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.warn}">接受后会更新源声明，清除依赖旧数据的结构证据、标度先验、结果与检查点。</text>
<text x="39" y="517.386" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.warn}">无法沿用的参数设置会在加载成功后列出。</text>
</g>
</g>
</g>
`;

// 重新链接完成
sheets["rebound"] = c => `
<g data-layer="backdrop">
{{data}}
</g>
<rect x="284" y="723" width="929" height="215" fill="${c.base}"/>
<g data-name="info">
${c.dark ? `<rect x="299" y="755" width="905" height="111" rx="8" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="299" y="755" width="905" height="111" rx="8" fill="#a15312" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(310.5 767.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.warn}" stroke-width="2"/>
<text x="338" y="804.386" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.warn}">数据源已更新。以下设置与新数据不兼容，已移除。</text>
<text x="338" y="826.386" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.warn}">分辨率 σθ   ·   仪器标度弱先验</text>
</g>
`;
