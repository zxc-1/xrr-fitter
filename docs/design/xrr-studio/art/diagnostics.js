// 曲线诊断

// 原始数据与模型
sheets["raw"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-3}}
${c.dark ? `` : `<rect x="273" y="90" width="958" height="860" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="860" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="860" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="131.631" text-anchor="start" font-size="19" font-weight="620" fill="${c.ink}">原始数据与模型</text>
<text x="1204" y="129.886" text-anchor="end" font-size="14" font-weight="490" fill="${c.mute}">mo-si-periodic   /   候选解 01</text>
<path d="M274 161L1230 161" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="tabs">
<rect x="299" y="185" width="907" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<text x="358.312" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">对数 R</text>
<rect x="414.625" y="188" width="112.625" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="470.938" y="205.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">原始强度</text>
<text x="583.562" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">qz⁴ · R</text>
<text x="696.188" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">加权残差</text>
<text x="808.812" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">候选比较</text>
<text x="921.438" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">残差热图</text>
<text x="1034.062" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">参数热图</text>
<text x="1146.688" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">批量趋势</text>
</g>
<path d="M304 247L322 247" fill="none" stroke="${c.blue}" stroke-width="2.5"/>
<text x="330" y="251.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">拟合点</text>
<path d="M470 247L488 247" fill="none" stroke="${c.orange}" stroke-width="2.5"/>
<text x="496" y="251.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">当前模型</text>
<path data-name="icon-x" transform="translate(619.5 239.5) scale(0.625)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.danger}" stroke-width="1.85"/>
<text x="644" y="251.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">排除点</text>
<g data-name="plotgrid">
<path d="M367 287L367 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="367" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">0.0</text>
<path d="M470 287L470 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="470" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">0.2</text>
<path d="M573 287L573 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="573" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">0.4</text>
<path d="M676 287L676 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="676" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">0.6</text>
<path d="M779 287L779 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="779" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">0.8</text>
<path d="M882 287L882 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="882" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">1.0</text>
<path d="M985 287L985 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="985" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">1.2</text>
<path d="M1088 287L1088 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="1088" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">1.4</text>
<path d="M1191 287L1191 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="1191" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">1.6</text>
<path d="M367 691L1191 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="695.537" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">0.0</text>
<path d="M367 610.2L1191 610.2" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="614.737" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">0.2</text>
<path d="M367 529.4L1191 529.4" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="533.937" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">0.4</text>
<path d="M367 448.6L1191 448.6" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="453.137" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">0.6</text>
<path d="M367 367.8L1191 367.8" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="372.337" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">0.8</text>
<path d="M367 287L1191 287" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="291.537" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">1.0</text>
<path d="M367 287L367 691" fill="none" stroke="${c.edge}" stroke-width="1"/>
<path d="M367 691L1191 691" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="779" y="750.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">存储角度 2θ  (°)</text>
<g transform="translate(301 489)">
<g transform="rotate(-90)">
<text x="0" y="4.886" text-anchor="middle" font-size="14" font-weight="530" fill="${c.body}">原始强度  I</text>
</g></g>
</g>
<defs><clipPath id="xf-raw-3"><rect x="367" y="287" width="824" height="404" rx="0"/></clipPath></defs>
<g clip-path="url(#xf-raw-3)">
<path data-name="观测点" d="{{p39}}" fill="none" stroke="${c.blue}" stroke-opacity="0.81" stroke-width="4.5"/>
<polyline points="{{p40}}" fill="none" stroke="${c.orange}" stroke-width="2"/>
<path data-name="icon-x" transform="translate(403.2 327.206) scale(0.417)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.danger}" stroke-width="1.85"/>
<path data-name="icon-x" transform="translate(406.612 328.086) scale(0.417)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.danger}" stroke-width="1.85"/>
<path data-name="icon-x" transform="translate(410.025 326.615) scale(0.417)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.danger}" stroke-width="1.85"/>
<path data-name="icon-x" transform="translate(413.437 321.919) scale(0.417)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.danger}" stroke-width="1.85"/>
<path data-name="icon-x" transform="translate(416.849 326.877) scale(0.417)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.danger}" stroke-width="1.85"/>
<path data-name="icon-x" transform="translate(420.262 321.429) scale(0.417)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.danger}" stroke-width="1.85"/>
<path data-name="icon-x" transform="translate(423.674 328.244) scale(0.417)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.danger}" stroke-width="1.85"/>
<path data-name="icon-x" transform="translate(427.086 323.047) scale(0.417)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.danger}" stroke-width="1.85"/>
<path data-name="icon-x" transform="translate(430.499 326.759) scale(0.417)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.danger}" stroke-width="1.85"/>
<path data-name="icon-x" transform="translate(433.911 332.142) scale(0.417)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.danger}" stroke-width="1.85"/>
</g>
<g data-name="strip">
<rect x="300" y="813" width="904" height="88" rx="9" fill="${c.soft}"/>
<text x="318" y="840.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">角度约定</text>
<text x="317" y="877.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">散射角 2θ</text>
<path d="M601.333 832L601.333 882" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="619.333" y="840.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">当前视野</text>
<text x="618.333" y="877.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0° – 1.6°</text>
<path d="M902.667 832L902.667 882" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="920.667" y="840.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">来源</text>
<text x="919.667" y="877.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">示例数据</text>
</g>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">原始强度</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<g data-name="inp · 数据集">
<text x="1273" y="174.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">数据集</text>
<rect x="1273" y="187" width="304" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1285" y="210.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">mo-si-periodic</text>
<path data-name="icon-chev" transform="translate(1551.5 198.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="pairs">
<text x="1273" y="287.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">数据点</text>
<text x="1575" y="287.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">1,800</text>
<text x="1273" y="336.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">扫描轴</text>
<text x="1575" y="336.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">2θ</text>
<text x="1273" y="385.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">波长 λ</text>
<text x="1575" y="385.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">1.5406 Å</text>
<text x="1273" y="434.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">模型</text>
<text x="1575" y="434.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo / Si   × 20</text>
</g>
<path d="M1251 488L1599 488" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="info">
${c.dark ? `<rect x="1273" y="536" width="304" height="76" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="1273" y="536" width="304" height="76" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(1284.5 548.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1312" y="567.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">放大低角区域，检查原始读数</text>
<text x="1312" y="589.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">和被掩膜排除的测量点。</text>
</g>
<g data-name="action · 查看候选解">
<g data-name="btn · 查看候选解">
<rect x="1273" y="890" width="304" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-chart" transform="translate(1376.5 900.5) scale(0.708)" d="M3 4v16h18 M6 15l5-6 4 3 6-8" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1437" y="913.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">查看候选解</text>
</g>
</g>
`;

// qz⁴ · R 变换
sheets["q4"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-3}}
${c.dark ? `` : `<rect x="273" y="90" width="958" height="860" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="860" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="860" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="131.631" text-anchor="start" font-size="19" font-weight="620" fill="${c.ink}">qz⁴ · R</text>
<text x="1204" y="129.886" text-anchor="end" font-size="14" font-weight="490" fill="${c.mute}">mo-si-periodic   /   候选解 01</text>
<path d="M274 161L1230 161" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="tabs">
<rect x="299" y="185" width="907" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<text x="358.312" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">对数 R</text>
<text x="470.938" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">原始强度</text>
<rect x="527.25" y="188" width="112.625" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="583.562" y="205.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">qz⁴ · R</text>
<text x="696.188" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">加权残差</text>
<text x="808.812" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">候选比较</text>
<text x="921.438" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">残差热图</text>
<text x="1034.062" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">参数热图</text>
<text x="1146.688" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">批量趋势</text>
</g>
<path d="M304 247L322 247" fill="none" stroke="${c.blue}" stroke-width="2.5"/>
<text x="330" y="251.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">变换数据</text>
<path d="M470 247L488 247" fill="none" stroke="${c.orange}" stroke-width="2.5"/>
<text x="496" y="251.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">参考模型</text>
<text x="970" y="251.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">诊断变换   ·   仅用于查看</text>
<g data-name="plotgrid">
<path d="M367 287L367 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="367" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">0.0</text>
<path d="M462.814 287L462.814 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="462.814" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">0.1</text>
<path d="M558.628 287L558.628 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="558.628" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">0.2</text>
<path d="M654.442 287L654.442 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="654.442" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">0.3</text>
<path d="M750.256 287L750.256 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="750.256" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">0.4</text>
<path d="M846.07 287L846.07 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="846.07" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">0.5</text>
<path d="M941.884 287L941.884 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="941.884" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">0.6</text>
<path d="M1037.698 287L1037.698 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="1037.698" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">0.7</text>
<path d="M1133.512 287L1133.512 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="1133.512" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">0.8</text>
<path d="M367 691L1191 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="695.537" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">0.00</text>
<path d="M367 610.2L1191 610.2" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="614.737" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">24.98</text>
<path d="M367 529.4L1191 529.4" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="533.937" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">49.96</text>
<path d="M367 448.6L1191 448.6" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="453.137" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">74.94</text>
<path d="M367 367.8L1191 367.8" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="372.337" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">99.92</text>
<path d="M367 287L1191 287" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="291.537" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">124.90</text>
<path d="M367 287L367 691" fill="none" stroke="${c.edge}" stroke-width="1"/>
<path d="M367 691L1191 691" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="779" y="750.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">qz  (Å⁻¹)</text>
<g transform="translate(301 489)">
<g transform="rotate(-90)">
<text x="0" y="4.886" text-anchor="middle" font-size="14" font-weight="530" fill="${c.body}">qz⁴ · R   (10⁻⁶ Å⁻⁴)</text>
</g></g>
</g>
<defs><clipPath id="xf-q4-3"><rect x="367" y="287" width="824" height="404" rx="0"/></clipPath></defs>
<g clip-path="url(#xf-q4-3)">
<path data-name="观测点" d="{{p41}}" fill="none" stroke="${c.blue}" stroke-opacity="0.72" stroke-width="4"/>
<polyline points="{{p42}}" fill="none" stroke="${c.orange}" stroke-width="1.65"/>
</g>
<g data-name="strip">
<rect x="300" y="813" width="904" height="88" rx="9" fill="${c.soft}"/>
<text x="318" y="840.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">横轴变换</text>
<text x="317" y="877.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">4π sin θ / λ</text>
<path d="M601.333 832L601.333 882" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="619.333" y="840.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">波长</text>
<text x="618.333" y="877.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">1.5406 Å</text>
<path d="M902.667 832L902.667 882" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="920.667" y="840.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">数据点</text>
<text x="919.667" y="877.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">1,800</text>
</g>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">诊断变换</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<g data-name="inp · 数据集">
<text x="1273" y="174.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">数据集</text>
<rect x="1273" y="187" width="304" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1285" y="210.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">mo-si-periodic</text>
<path data-name="icon-chev" transform="translate(1551.5 198.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="pairs">
<text x="1273" y="287.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">数据点</text>
<text x="1575" y="287.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">1,800</text>
<text x="1273" y="336.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">扫描轴</text>
<text x="1575" y="336.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">2θ</text>
<text x="1273" y="385.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">波长 λ</text>
<text x="1575" y="385.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">1.5406 Å</text>
<text x="1273" y="434.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">模型</text>
<text x="1575" y="434.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo / Si   × 20</text>
</g>
<path d="M1251 488L1599 488" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="info">
${c.dark ? `<rect x="1273" y="536" width="304" height="76" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="1273" y="536" width="304" height="76" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(1284.5 548.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1312" y="567.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">qz⁴ 放大高角区域的振荡。</text>
<text x="1312" y="589.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">该变换仅用于查看曲线。</text>
</g>
<g data-name="action · 查看候选解">
<g data-name="btn · 查看候选解">
<rect x="1273" y="890" width="304" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-chart" transform="translate(1376.5 900.5) scale(0.708)" d="M3 4v16h18 M6 15l5-6 4 3 6-8" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1437" y="913.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">查看候选解</text>
</g>
</g>
`;

// 独立加权残差
sheets["weight"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-3}}
${c.dark ? `` : `<rect x="273" y="90" width="958" height="860" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="860" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="860" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="131.631" text-anchor="start" font-size="19" font-weight="620" fill="${c.ink}">加权残差</text>
<text x="1204" y="129.886" text-anchor="end" font-size="14" font-weight="490" fill="${c.mute}">mo-si-periodic   /   候选解 01</text>
<path d="M274 161L1230 161" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<rect x="1290" y="970" width="138" height="27" fill="${c.base}"/>
<text x="1302" y="988.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">高斯噪声示意</text>
<g data-name="tabs">
<rect x="299" y="185" width="907" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<text x="358.312" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">对数 R</text>
<text x="470.938" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">原始强度</text>
<text x="583.562" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">qz⁴ · R</text>
<rect x="639.875" y="188" width="112.625" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="696.188" y="205.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">加权残差</text>
<text x="808.812" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">候选比较</text>
<text x="921.438" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">残差热图</text>
<text x="1034.062" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">参数热图</text>
<text x="1146.688" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">批量趋势</text>
</g>
<path d="M304 247L322 247" fill="none" stroke="${c.blue}" stroke-width="2.5"/>
<text x="330" y="251.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">标准化残差</text>
<path d="M470 247L488 247" fill="none" stroke="${c.accent}" stroke-width="2.5"/>
<text x="496" y="251.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">±1σ 区间</text>
<g data-name="plotgrid">
<path d="M367 287L367 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="367" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">0</text>
<path d="M435.667 287L435.667 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="435.667" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">1</text>
<path d="M504.333 287L504.333 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="504.333" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">2</text>
<path d="M573 287L573 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="573" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">3</text>
<path d="M641.667 287L641.667 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="641.667" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">4</text>
<path d="M710.333 287L710.333 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="710.333" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">5</text>
<path d="M779 287L779 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="779" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">6</text>
<path d="M847.667 287L847.667 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="847.667" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">7</text>
<path d="M916.333 287L916.333 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="916.333" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">8</text>
<path d="M985 287L985 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="985" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">9</text>
<path d="M1053.667 287L1053.667 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="1053.667" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">10</text>
<path d="M1122.333 287L1122.333 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="1122.333" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">11</text>
<path d="M1191 287L1191 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="1191" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">12</text>
<path d="M367 691L1191 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="695.537" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">-4</text>
<path d="M367 640.5L1191 640.5" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="645.037" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">-3</text>
<path d="M367 590L1191 590" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="594.537" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">-2</text>
<path d="M367 539.5L1191 539.5" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="544.037" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">-1</text>
<path d="M367 489L1191 489" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="493.537" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">0</text>
<path d="M367 438.5L1191 438.5" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="443.037" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">1</text>
<path d="M367 388L1191 388" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="392.537" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">2</text>
<path d="M367 337.5L1191 337.5" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="342.037" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">3</text>
<path d="M367 287L1191 287" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="291.537" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">4</text>
<path d="M367 287L367 691" fill="none" stroke="${c.edge}" stroke-width="1"/>
<path d="M367 691L1191 691" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="779" y="750.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">散射角 2θ  (°)</text>
<g transform="translate(301 489)">
<g transform="rotate(-90)">
<text x="0" y="4.886" text-anchor="middle" font-size="14" font-weight="530" fill="${c.body}">(I − I模型) / σ</text>
</g></g>
</g>
<rect x="367" y="438.5" width="824" height="101" fill="${c.accent}" fill-opacity="0.12"/>
<path d="M367 489L1191 489" fill="none" stroke="${c.mute}" stroke-width="1.2" stroke-dasharray="4.8 4.8"/>
<path data-name="观测点" d="{{p43}}" fill="none" stroke="${c.blue}" stroke-opacity="0.65" stroke-width="3.6"/>
<g data-name="strip">
<rect x="300" y="813" width="904" height="88" rx="9" fill="${c.soft}"/>
<text x="318" y="840.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">噪声模型</text>
<text x="317" y="877.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">高斯</text>
<path d="M526 832L526 882" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="544" y="840.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">残差均值</text>
<text x="543" y="877.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0.016</text>
<path d="M752 832L752 882" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="770" y="840.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">均方根</text>
<text x="769" y="877.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">1.005</text>
<path d="M978 832L978 882" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="996" y="840.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">标准差来源</text>
<text x="995" y="877.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">模型的 1%</text>
</g>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">残差读数</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<g data-name="inp · 数据集">
<text x="1273" y="174.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">数据集</text>
<rect x="1273" y="187" width="304" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1285" y="210.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">mo-si-periodic</text>
<path data-name="icon-chev" transform="translate(1551.5 198.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="pairs">
<text x="1273" y="287.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">数据点</text>
<text x="1575" y="287.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">1,800</text>
<text x="1273" y="336.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">扫描轴</text>
<text x="1575" y="336.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">2θ</text>
<text x="1273" y="385.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">波长 λ</text>
<text x="1575" y="385.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">1.5406 Å</text>
<text x="1273" y="434.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">模型</text>
<text x="1575" y="434.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo / Si   × 20</text>
</g>
<path d="M1251 488L1599 488" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="info">
${c.dark ? `<rect x="1273" y="536" width="304" height="76" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="1273" y="536" width="304" height="76" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(1284.5 548.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1312" y="567.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">浅色带标出 ±1σ。这里用示例</text>
<text x="1312" y="589.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">标准差展示高斯残差的读法。</text>
</g>
<g data-name="action · 查看候选解">
<g data-name="btn · 查看候选解">
<rect x="1273" y="890" width="304" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-chart" transform="translate(1376.5 900.5) scale(0.708)" d="M3 4v16h18 M6 15l5-6 4 3 6-8" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1437" y="913.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">查看候选解</text>
</g>
</g>
`;

// 候选解比较
sheets["compare"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-3}}
${c.dark ? `` : `<rect x="273" y="90" width="958" height="860" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="860" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="860" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="131.631" text-anchor="start" font-size="19" font-weight="620" fill="${c.ink}">候选解比较</text>
<text x="1204" y="129.886" text-anchor="end" font-size="14" font-weight="490" fill="${c.mute}">mo-si-periodic   /   候选解 01</text>
<path d="M274 161L1230 161" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="tabs">
<rect x="299" y="185" width="907" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<text x="358.312" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">对数 R</text>
<text x="470.938" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">原始强度</text>
<text x="583.562" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">qz⁴ · R</text>
<text x="696.188" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">加权残差</text>
<rect x="752.5" y="188" width="112.625" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="808.812" y="205.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">候选比较</text>
<text x="921.438" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">残差热图</text>
<text x="1034.062" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">参数热图</text>
<text x="1146.688" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">批量趋势</text>
</g>
<path d="M304 247L322 247" fill="none" stroke="${c.blue}" stroke-width="2.5"/>
<text x="330" y="251.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">候选 01  ·  已采用</text>
<path d="M470 247L488 247" fill="none" stroke="${c.orange}" stroke-width="2.5"/>
<text x="496" y="251.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">候选 02  ·  预览</text>
<path d="M649 247L667 247" fill="none" stroke="${c.lav}" stroke-width="2.5"/>
<text x="675" y="251.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">候选 03</text>
<g data-name="plotgrid">
<path d="M392.354 287L392.354 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="392.354" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">0.42</text>
<path d="M519.123 287L519.123 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="519.123" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">0.44</text>
<path d="M645.892 287L645.892 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="645.892" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">0.46</text>
<path d="M772.662 287L772.662 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="772.662" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">0.48</text>
<path d="M899.431 287L899.431 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="899.431" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">0.5</text>
<path d="M1026.2 287L1026.2 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="1026.2" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">0.52</text>
<path d="M1152.969 287L1152.969 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="1152.969" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">0.54</text>
<path d="M367 691L1191 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="695.537" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">10⁻⁸</text>
<path d="M367 610.2L1191 610.2" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="614.737" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">10⁻⁷</text>
<path d="M367 529.4L1191 529.4" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="533.937" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">10⁻⁶</text>
<path d="M367 448.6L1191 448.6" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="453.137" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">10⁻⁵</text>
<path d="M367 367.8L1191 367.8" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="372.337" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">10⁻⁴</text>
<path d="M367 287L1191 287" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="291.537" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">10⁻³</text>
<path d="M367 287L367 691" fill="none" stroke="${c.edge}" stroke-width="1"/>
<path d="M367 691L1191 691" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="779" y="750.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">qz  (Å⁻¹)   ·   选区放大</text>
<g transform="translate(301 489)">
<g transform="rotate(-90)">
<text x="0" y="4.886" text-anchor="middle" font-size="14" font-weight="530" fill="${c.body}">反射率  R</text>
</g></g>
</g>
<defs><clipPath id="xf-compare-3"><rect x="367" y="287" width="824" height="404" rx="0"/></clipPath></defs>
<g clip-path="url(#xf-compare-3)">
<path data-name="观测点" d="{{p44}}" fill="none" stroke="${c.mute}" stroke-opacity="0.37" stroke-width="5"/>
<polyline points="{{p45}}" fill="none" stroke="${c.lav}" stroke-width="1.75"/>
<polyline points="{{p46}}" fill="none" stroke="${c.orange}" stroke-width="1.75"/>
<polyline points="{{p47}}" fill="none" stroke="${c.blue}" stroke-width="1.75"/>
</g>
<g data-name="info">
${c.dark ? `<rect x="300" y="819" width="904" height="60" rx="8" fill="#72aeff" fill-opacity="0.13"/>` : `<rect x="300" y="819" width="904" height="60" rx="8" fill="#316ace" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(311.5 831.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.blue}" stroke-width="2"/>
<text x="339" y="853.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">正在预览候选 02。项目保存与结果导出仍使用候选 01。</text>
</g>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">候选解</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<rect x="1273" y="151" width="304" height="62" rx="9" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1289" y="177.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 01</text>
<text x="1289" y="198.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">已采用</text>
<text x="1555" y="185.537" text-anchor="end" font-size="13" font-weight="480" font-family="Menlo, Consolas, monospace" fill="${c.body}">ΔJ  0.0000</text>
<rect x="1273" y="226" width="304" height="62" rx="9" fill="${c.tint}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1289" y="252.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 02</text>
<text x="1289" y="273.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">预览中</text>
<text x="1555" y="260.537" text-anchor="end" font-size="13" font-weight="480" font-family="Menlo, Consolas, monospace" fill="${c.body}">ΔJ  0.0021</text>
<rect x="1273" y="301" width="304" height="62" rx="9" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1289" y="327.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 03</text>
<text x="1289" y="348.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">有效</text>
<text x="1555" y="335.537" text-anchor="end" font-size="13" font-weight="480" font-family="Menlo, Consolas, monospace" fill="${c.body}">ΔJ  0.0073</text>
<rect x="1273" y="376" width="304" height="62" rx="9" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1289" y="402.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 04</text>
<text x="1289" y="423.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">已归档</text>
<text x="1555" y="410.537" text-anchor="end" font-size="13" font-weight="480" font-family="Menlo, Consolas, monospace" fill="${c.body}">ΔJ  0.0802</text>
<rect x="1273" y="451" width="304" height="62" rx="9" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1289" y="477.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 05</text>
<text x="1289" y="498.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">已归档</text>
<text x="1555" y="485.537" text-anchor="end" font-size="13" font-weight="480" font-family="Menlo, Consolas, monospace" fill="${c.body}">ΔJ  0.1297</text>
<path d="M1251 560L1599 560" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="info">
${c.dark ? `<rect x="1273" y="598" width="304" height="78" rx="8" fill="#72aeff" fill-opacity="0.13"/>` : `<rect x="1273" y="598" width="304" height="78" rx="8" fill="#316ace" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(1284.5 610.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.blue}" stroke-width="2"/>
<text x="1312" y="630.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">预览仅改变当前图形。</text>
<text x="1312" y="652.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">采用后会改变保存和导出内容。</text>
</g>
<g data-name="action · 采用候选 02">
<g data-name="btn · 采用候选 02">
<rect x="1273" y="892" width="304" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(1373.773 902.5) scale(0.708)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2"/>
<text x="1437" y="915.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">采用候选 02</text>
</g>
</g>
`;

// 残差热图
sheets["resmap"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-3}}
${c.dark ? `` : `<rect x="273" y="90" width="958" height="860" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="860" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="860" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="131.631" text-anchor="start" font-size="19" font-weight="620" fill="${c.ink}">残差热图</text>
<text x="1204" y="129.886" text-anchor="end" font-size="14" font-weight="490" fill="${c.mute}">mo-si-periodic   /   候选解 01</text>
<path d="M274 161L1230 161" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="tabs">
<rect x="299" y="185" width="907" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<text x="358.312" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">对数 R</text>
<text x="470.938" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">原始强度</text>
<text x="583.562" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">qz⁴ · R</text>
<text x="696.188" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">加权残差</text>
<text x="808.812" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">候选比较</text>
<rect x="865.125" y="188" width="112.625" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="921.438" y="205.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">残差热图</text>
<text x="1034.062" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">参数热图</text>
<text x="1146.688" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">批量趋势</text>
</g>
<text x="300" y="274.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">按候选比较失配位置</text>
<text x="1033" y="273.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">示意数据   /   5 个候选</text>
<text x="312" y="392.786" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">候选 01</text>
<path data-name="icon-check" transform="translate(392 379.9) scale(0.667)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<rect x="434" y="352.9" width="5.157" height="70" fill="${c.dark ? `#2a405b` : `#d6e2f3`}"/>
<rect x="439.007" y="352.9" width="5.157" height="70" fill="${c.dark ? `#2b435f` : `#d2dff2`}"/>
<rect x="444.013" y="352.9" width="5.157" height="70" fill="${c.dark ? `#323841` : `#f3ece7`}"/>
<rect x="449.02" y="352.9" width="5.157" height="70" fill="${c.dark ? `#1f3043` : `#eef3f9`}"/>
<rect x="454.027" y="352.9" width="5.157" height="70" fill="${c.dark ? `#62544b` : `#f0d0bd`}"/>
<rect x="459.033" y="352.9" width="5.157" height="70" fill="${c.dark ? `#213448` : `#e9eff7`}"/>
<rect x="464.04" y="352.9" width="5.157" height="70" fill="${c.dark ? `#c58b5f` : `#e89968`}"/>
<rect x="469.047" y="352.9" width="5.157" height="70" fill="${c.dark ? `#3d3e43` : `#f3e6de`}"/>
<rect x="474.053" y="352.9" width="5.157" height="70" fill="${c.dark ? `#304968` : `#c9d8f0`}"/>
<rect x="479.06" y="352.9" width="5.157" height="70" fill="${c.dark ? `#363a41` : `#f3eae4`}"/>
<rect x="484.067" y="352.9" width="5.157" height="70" fill="${c.dark ? `#775f4f` : `#eec5ac`}"/>
<rect x="489.073" y="352.9" width="5.157" height="70" fill="${c.dark ? `#213347` : `#eaf0f8`}"/>
<rect x="494.08" y="352.9" width="5.157" height="70" fill="${c.dark ? `#6c594d` : `#efcbb5`}"/>
<rect x="499.087" y="352.9" width="5.157" height="70" fill="${c.dark ? `#b2815b` : `#eaa378`}"/>
<rect x="504.093" y="352.9" width="5.157" height="70" fill="${c.dark ? `#474445` : `#f2e0d5`}"/>
<rect x="509.1" y="352.9" width="5.157" height="70" fill="${c.dark ? `#213347` : `#eaf0f8`}"/>
<rect x="514.107" y="352.9" width="5.157" height="70" fill="${c.dark ? `#806451` : `#eec0a4`}"/>
<rect x="519.113" y="352.9" width="5.157" height="70" fill="${c.dark ? `#213346` : `#ebf0f8`}"/>
<rect x="524.12" y="352.9" width="5.157" height="70" fill="${c.dark ? `#203246` : `#ebf1f8`}"/>
<rect x="529.127" y="352.9" width="5.157" height="70" fill="${c.dark ? `#5e514a` : `#f0d3c1`}"/>
<rect x="534.133" y="352.9" width="5.157" height="70" fill="${c.dark ? `#67564c` : `#efceb9`}"/>
<rect x="539.14" y="352.9" width="5.157" height="70" fill="${c.dark ? `#203245` : `#ecf2f8`}"/>
<rect x="544.147" y="352.9" width="5.157" height="70" fill="${c.dark ? `#213347` : `#eaf0f8`}"/>
<rect x="549.153" y="352.9" width="5.157" height="70" fill="${c.dark ? `#283e57` : `#d9e4f4`}"/>
<rect x="554.16" y="352.9" width="5.157" height="70" fill="${c.dark ? `#24394f` : `#e2eaf6`}"/>
<rect x="559.167" y="352.9" width="5.157" height="70" fill="${c.dark ? `#866852` : `#edbc9f`}"/>
<rect x="564.173" y="352.9" width="5.157" height="70" fill="${c.dark ? `#5c5049` : `#f0d4c3`}"/>
<rect x="569.18" y="352.9" width="5.157" height="70" fill="${c.dark ? `#273d55` : `#dce6f4`}"/>
<rect x="574.187" y="352.9" width="5.157" height="70" fill="${c.dark ? `#365376` : `#baceed`}"/>
<rect x="579.193" y="352.9" width="5.157" height="70" fill="${c.dark ? `#3a5a80` : `#b0c6eb`}"/>
<rect x="584.2" y="352.9" width="5.157" height="70" fill="${c.dark ? `#2e4865` : `#cbdaf1`}"/>
<rect x="589.207" y="352.9" width="5.157" height="70" fill="${c.dark ? `#826651` : `#edbea2`}"/>
<rect x="594.213" y="352.9" width="5.157" height="70" fill="${c.dark ? `#705b4d` : `#efc9b1`}"/>
<rect x="599.22" y="352.9" width="5.157" height="70" fill="${c.dark ? `#37557a` : `#b7cbec`}"/>
<rect x="604.227" y="352.9" width="5.157" height="70" fill="${c.dark ? `#2b435f` : `#d2dff2`}"/>
<rect x="609.233" y="352.9" width="5.157" height="70" fill="${c.dark ? `#273d55` : `#dce6f4`}"/>
<rect x="614.24" y="352.9" width="5.157" height="70" fill="${c.dark ? `#29405a` : `#d7e2f3`}"/>
<rect x="619.247" y="352.9" width="5.157" height="70" fill="${c.dark ? `#414144` : `#f2e3da`}"/>
<rect x="624.253" y="352.9" width="5.157" height="70" fill="${c.dark ? `#37557a` : `#b7cbec`}"/>
<rect x="629.26" y="352.9" width="5.157" height="70" fill="${c.dark ? `#474545` : `#f2dfd4`}"/>
<rect x="634.267" y="352.9" width="5.157" height="70" fill="${c.dark ? `#476d9d` : `#93b1e4`}"/>
<rect x="639.273" y="352.9" width="5.157" height="70" fill="${c.dark ? `#1d2d3e` : `#f3f7fa`}"/>
<rect x="644.28" y="352.9" width="5.157" height="70" fill="${c.dark ? `#484545` : `#f2dfd4`}"/>
<rect x="649.287" y="352.9" width="5.157" height="70" fill="${c.dark ? `#2d4561` : `#cfddf2`}"/>
<rect x="654.293" y="352.9" width="5.157" height="70" fill="${c.dark ? `#273c55` : `#dce6f4`}"/>
<rect x="659.3" y="352.9" width="5.157" height="70" fill="${c.dark ? `#2a415c` : `#d5e1f3`}"/>
<rect x="664.307" y="352.9" width="5.157" height="70" fill="${c.dark ? `#29343f` : `#f4f0ee`}"/>
<rect x="669.313" y="352.9" width="5.157" height="70" fill="${c.dark ? `#1d2d3c` : `#f5f7f9`}"/>
<rect x="674.32" y="352.9" width="5.157" height="70" fill="${c.dark ? `#464345` : `#f2e1d6`}"/>
<rect x="679.327" y="352.9" width="5.157" height="70" fill="${c.dark ? `#3f608b` : `#a6bfe8`}"/>
<rect x="684.333" y="352.9" width="5.157" height="70" fill="${c.dark ? `#1f2e3d` : `#f5f6f7`}"/>
<rect x="689.34" y="352.9" width="5.157" height="70" fill="${c.dark ? `#263b52` : `#dfe8f5`}"/>
<rect x="694.347" y="352.9" width="5.157" height="70" fill="${c.dark ? `#2d4663` : `#cedbf1`}"/>
<rect x="699.353" y="352.9" width="5.157" height="70" fill="${c.dark ? `#584e48` : `#f1d6c6`}"/>
<rect x="704.36" y="352.9" width="5.157" height="70" fill="${c.dark ? `#25313e` : `#f4f3f2`}"/>
<rect x="709.367" y="352.9" width="5.157" height="70" fill="${c.dark ? `#7a614f` : `#eec3a9`}"/>
<rect x="714.373" y="352.9" width="5.157" height="70" fill="${c.dark ? `#a77a59` : `#ebaa82`}"/>
<rect x="719.38" y="352.9" width="5.157" height="70" fill="${c.dark ? `#303740` : `#f3ede8`}"/>
<rect x="724.387" y="352.9" width="5.157" height="70" fill="${c.dark ? `#444244` : `#f2e2d8`}"/>
<rect x="729.393" y="352.9" width="5.157" height="70" fill="${c.dark ? `#60534a` : `#f0d1bf`}"/>
<rect x="734.4" y="352.9" width="5.157" height="70" fill="${c.dark ? `#213347` : `#eaf0f8`}"/>
<rect x="739.407" y="352.9" width="5.157" height="70" fill="${c.dark ? `#4a4646` : `#f2ded2`}"/>
<rect x="744.413" y="352.9" width="5.157" height="70" fill="${c.dark ? `#957055` : `#ecb492`}"/>
<rect x="749.42" y="352.9" width="5.157" height="70" fill="${c.dark ? `#434244` : `#f2e2d8`}"/>
<rect x="754.427" y="352.9" width="5.157" height="70" fill="${c.dark ? `#203346` : `#ebf1f8`}"/>
<rect x="759.433" y="352.9" width="5.157" height="70" fill="${c.dark ? `#7a614f` : `#eec3a9`}"/>
<rect x="764.44" y="352.9" width="5.157" height="70" fill="${c.dark ? `#9e7557` : `#ebaf8a`}"/>
<rect x="769.447" y="352.9" width="5.157" height="70" fill="${c.dark ? `#464445` : `#f2e0d6`}"/>
<rect x="774.453" y="352.9" width="5.157" height="70" fill="${c.dark ? `#4d4846` : `#f1dcd0`}"/>
<rect x="779.46" y="352.9" width="5.157" height="70" fill="${c.dark ? `#414144` : `#f2e3da`}"/>
<rect x="784.467" y="352.9" width="5.157" height="70" fill="${c.dark ? `#f2a568` : `#e57f41`}"/>
<rect x="789.473" y="352.9" width="5.157" height="70" fill="${c.orange}"/>
<rect x="794.48" y="352.9" width="5.157" height="70" fill="${c.dark ? `#8a6a53` : `#edba9b`}"/>
<rect x="799.487" y="352.9" width="5.157" height="70" fill="${c.orange}"/>
<rect x="804.493" y="352.9" width="5.157" height="70" fill="${c.dark ? `#856752` : `#edbd9f`}"/>
<rect x="809.5" y="352.9" width="5.157" height="70" fill="${c.dark ? `#5481bb` : `#759cdd`}"/>
<rect x="814.507" y="352.9" width="5.157" height="70" fill="${c.dark ? `#3e5f89` : `#a8c0e9`}"/>
<rect x="819.513" y="352.9" width="5.157" height="70" fill="${c.dark ? `#253950` : `#e1eaf6`}"/>
<rect x="824.52" y="352.9" width="5.157" height="70" fill="${c.dark ? `#273d55` : `#dbe5f4`}"/>
<rect x="829.527" y="352.9" width="5.157" height="70" fill="${c.dark ? `#353a41` : `#f3eae4`}"/>
<rect x="834.533" y="352.9" width="5.157" height="70" fill="${c.dark ? `#5c5049` : `#f0d4c3`}"/>
<rect x="839.54" y="352.9" width="5.157" height="70" fill="${c.dark ? `#5b5049` : `#f0d4c4`}"/>
<rect x="844.547" y="352.9" width="5.157" height="70" fill="${c.dark ? `#24303e` : `#f4f4f3`}"/>
<rect x="849.553" y="352.9" width="5.157" height="70" fill="${c.dark ? `#446997` : `#99b6e5`}"/>
<rect x="854.56" y="352.9" width="5.157" height="70" fill="${c.dark ? `#4b73a7` : `#8aaae2`}"/>
<rect x="859.567" y="352.9" width="5.157" height="70" fill="${c.dark ? `#3b5b83` : `#aec4ea`}"/>
<rect x="864.573" y="352.9" width="5.157" height="70" fill="${c.dark ? `#383c42` : `#f3e8e2`}"/>
<rect x="869.58" y="352.9" width="5.157" height="70" fill="${c.dark ? `#213448` : `#e9eff7`}"/>
<rect x="874.587" y="352.9" width="5.157" height="70" fill="${c.dark ? `#60524a` : `#f0d2bf`}"/>
<rect x="879.593" y="352.9" width="5.157" height="70" fill="${c.dark ? `#263b52` : `#dfe8f5`}"/>
<rect x="884.6" y="352.9" width="5.157" height="70" fill="${c.dark ? `#1e2f40` : `#f1f5f9`}"/>
<rect x="889.607" y="352.9" width="5.157" height="70" fill="${c.dark ? `#24394f` : `#e2eaf6`}"/>
<rect x="894.613" y="352.9" width="5.157" height="70" fill="${c.dark ? `#263b52` : `#dfe8f5`}"/>
<rect x="899.62" y="352.9" width="5.157" height="70" fill="${c.dark ? `#4e4846` : `#f1dccf`}"/>
<rect x="904.627" y="352.9" width="5.157" height="70" fill="${c.dark ? `#5b4f49` : `#f0d5c4`}"/>
<rect x="909.633" y="352.9" width="5.157" height="70" fill="${c.dark ? `#60524a` : `#f0d2bf`}"/>
<rect x="914.64" y="352.9" width="5.157" height="70" fill="${c.dark ? `#464345` : `#f2e1d6`}"/>
<rect x="919.647" y="352.9" width="5.157" height="70" fill="${c.dark ? `#2a415b` : `#d6e1f3`}"/>
<rect x="924.653" y="352.9" width="5.157" height="70" fill="${c.dark ? `#1f3042` : `#eff4f9`}"/>
<rect x="929.66" y="352.9" width="5.157" height="70" fill="${c.dark ? `#474445` : `#f2e0d5`}"/>
<rect x="934.667" y="352.9" width="5.157" height="70" fill="${c.dark ? `#66564b` : `#efceba`}"/>
<rect x="939.673" y="352.9" width="5.157" height="70" fill="${c.dark ? `#725d4e` : `#efc7af`}"/>
<rect x="944.68" y="352.9" width="5.157" height="70" fill="${c.dark ? `#222f3d` : `#f5f5f5`}"/>
<rect x="949.687" y="352.9" width="5.157" height="70" fill="${c.dark ? `#9d7557` : `#ebaf8b`}"/>
<rect x="954.693" y="352.9" width="5.157" height="70" fill="${c.dark ? `#314c6c` : `#c5d5ef`}"/>
<rect x="959.7" y="352.9" width="5.157" height="70" fill="${c.dark ? `#24384d` : `#e3ebf6`}"/>
<rect x="964.707" y="352.9" width="5.157" height="70" fill="${c.dark ? `#1f3043` : `#eef3f9`}"/>
<rect x="969.713" y="352.9" width="5.157" height="70" fill="${c.dark ? `#304a6a` : `#c7d7f0`}"/>
<rect x="974.72" y="352.9" width="5.157" height="70" fill="${c.dark ? `#1d2e3e` : `#f3f6f9`}"/>
<rect x="979.727" y="352.9" width="5.157" height="70" fill="${c.dark ? `#886952` : `#edbb9c`}"/>
<rect x="984.733" y="352.9" width="5.157" height="70" fill="${c.dark ? `#213447` : `#eaf0f7`}"/>
<rect x="989.74" y="352.9" width="5.157" height="70" fill="${c.dark ? `#886952` : `#edbb9d`}"/>
<rect x="994.747" y="352.9" width="5.157" height="70" fill="${c.dark ? `#283d56` : `#dbe5f4`}"/>
<rect x="999.753" y="352.9" width="5.157" height="70" fill="${c.dark ? `#2e3640` : `#f4eeea`}"/>
<rect x="1004.76" y="352.9" width="5.157" height="70" fill="${c.dark ? `#594e49` : `#f0d6c5`}"/>
<rect x="1009.767" y="352.9" width="5.157" height="70" fill="${c.dark ? `#363a41` : `#f3eae4`}"/>
<rect x="1014.773" y="352.9" width="5.157" height="70" fill="${c.dark ? `#1e2d3c` : `#f5f7f9`}"/>
<rect x="1019.78" y="352.9" width="5.157" height="70" fill="${c.dark ? `#5481bb` : `#759bdd`}"/>
<rect x="1024.787" y="352.9" width="5.157" height="70" fill="${c.dark ? `#212f3d` : `#f5f5f6`}"/>
<rect x="1029.793" y="352.9" width="5.157" height="70" fill="${c.dark ? `#363b41` : `#f3e9e3`}"/>
<rect x="1034.8" y="352.9" width="5.157" height="70" fill="${c.dark ? `#474445` : `#f2e0d5`}"/>
<rect x="1039.807" y="352.9" width="5.157" height="70" fill="${c.dark ? `#464445` : `#f2e0d5`}"/>
<rect x="1044.813" y="352.9" width="5.157" height="70" fill="${c.dark ? `#355275` : `#bbceed`}"/>
<rect x="1049.82" y="352.9" width="5.157" height="70" fill="${c.dark ? `#466c9c` : `#94b2e4`}"/>
<rect x="1054.827" y="352.9" width="5.157" height="70" fill="${c.dark ? `#4a4646` : `#f2ded2`}"/>
<rect x="1059.833" y="352.9" width="5.157" height="70" fill="${c.dark ? `#3b5c83` : `#adc4ea`}"/>
<rect x="1064.84" y="352.9" width="5.157" height="70" fill="${c.dark ? `#26323e` : `#f4f2f1`}"/>
<rect x="1069.847" y="352.9" width="5.157" height="70" fill="${c.dark ? `#29333f` : `#f4f1ef`}"/>
<rect x="1074.853" y="352.9" width="5.157" height="70" fill="${c.dark ? `#2c4460` : `#d1def2`}"/>
<rect x="1079.86" y="352.9" width="5.157" height="70" fill="${c.dark ? `#24374d` : `#e4ecf6`}"/>
<rect x="1084.867" y="352.9" width="5.157" height="70" fill="${c.dark ? `#345073` : `#bed0ee`}"/>
<rect x="1089.873" y="352.9" width="5.157" height="70" fill="${c.dark ? `#1d2d3e` : `#f3f6fa`}"/>
<rect x="1094.88" y="352.9" width="5.157" height="70" fill="${c.dark ? `#23374c` : `#e5ecf6`}"/>
<rect x="1099.887" y="352.9" width="5.157" height="70" fill="${c.dark ? `#24384d` : `#e3ebf6`}"/>
<rect x="1104.893" y="352.9" width="5.157" height="70" fill="${c.dark ? `#2e4765` : `#ccdaf1`}"/>
<rect x="1109.9" y="352.9" width="5.157" height="70" fill="${c.dark ? `#23364b` : `#e6edf7`}"/>
<rect x="1114.907" y="352.9" width="5.157" height="70" fill="${c.dark ? `#283e57` : `#dae4f4`}"/>
<rect x="1119.913" y="352.9" width="5.157" height="70" fill="${c.dark ? `#6fa9f8` : `#386fd0`}"/>
<rect x="1124.92" y="352.9" width="5.157" height="70" fill="${c.dark ? `#2c4561` : `#cfddf2`}"/>
<rect x="1129.927" y="352.9" width="5.157" height="70" fill="${c.dark ? `#2a415b` : `#d5e1f3`}"/>
<rect x="1134.933" y="352.9" width="5.157" height="70" fill="${c.dark ? `#574d48` : `#f1d7c7`}"/>
<rect x="1139.94" y="352.9" width="5.157" height="70" fill="${c.dark ? `#1d2d3d` : `#f4f7fa`}"/>
<rect x="1144.947" y="352.9" width="5.157" height="70" fill="${c.dark ? `#1e2d3c` : `#f5f7f8`}"/>
<rect x="1149.953" y="352.9" width="5.157" height="70" fill="${c.dark ? `#3e5f89` : `#a8c0e9`}"/>
<rect x="1154.96" y="352.9" width="5.157" height="70" fill="${c.dark ? `#836651` : `#edbea1`}"/>
<rect x="1159.967" y="352.9" width="5.157" height="70" fill="${c.dark ? `#a07657` : `#ebae88`}"/>
<rect x="1164.973" y="352.9" width="5.157" height="70" fill="${c.dark ? `#755e4f` : `#eec6ad`}"/>
<rect x="1169.98" y="352.9" width="5.157" height="70" fill="${c.dark ? `#2b435e` : `#d3dff2`}"/>
<rect x="1174.987" y="352.9" width="5.157" height="70" fill="${c.dark ? `#1d2e3f` : `#f2f6f9`}"/>
<rect x="1179.993" y="352.9" width="5.157" height="70" fill="${c.dark ? `#67564c` : `#efceb9`}"/>
<text x="312" y="470.586" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">候选 02</text>
<rect x="434" y="430.7" width="5.157" height="70" fill="${c.dark ? `#8f6d54` : `#ecb796`}"/>
<rect x="439.007" y="430.7" width="5.157" height="70" fill="${c.dark ? `#404043` : `#f2e4db`}"/>
<rect x="444.013" y="430.7" width="5.157" height="70" fill="${c.dark ? `#273d56` : `#dbe5f4`}"/>
<rect x="449.02" y="430.7" width="5.157" height="70" fill="${c.dark ? `#3b3d42` : `#f3e7df`}"/>
<rect x="454.027" y="430.7" width="5.157" height="70" fill="${c.dark ? `#8b6b53` : `#edb99a`}"/>
<rect x="459.033" y="430.7" width="5.157" height="70" fill="${c.dark ? `#343a41` : `#f3eae5`}"/>
<rect x="464.04" y="430.7" width="5.157" height="70" fill="${c.dark ? `#f6a769` : `#e57d3e`}"/>
<rect x="469.047" y="430.7" width="5.157" height="70" fill="${c.dark ? `#705b4d` : `#efc9b2`}"/>
<rect x="474.053" y="430.7" width="5.157" height="70" fill="${c.dark ? `#323840` : `#f3ece7`}"/>
<rect x="479.06" y="430.7" width="5.157" height="70" fill="${c.dark ? `#5d514a` : `#f0d3c2`}"/>
<rect x="484.067" y="430.7" width="5.157" height="70" fill="${c.dark ? `#947055` : `#ecb492`}"/>
<rect x="489.073" y="430.7" width="5.157" height="70" fill="${c.dark ? `#2a425d` : `#d4e0f3`}"/>
<rect x="494.08" y="430.7" width="5.157" height="70" fill="${c.dark ? `#2c353f` : `#f4efec`}"/>
<rect x="499.087" y="430.7" width="5.157" height="70" fill="${c.dark ? `#bb855d` : `#e99f71`}"/>
<rect x="504.093" y="430.7" width="5.157" height="70" fill="${c.dark ? `#4c4746` : `#f1ddd0`}"/>
<rect x="509.1" y="430.7" width="5.157" height="70" fill="${c.dark ? `#212f3d` : `#f5f5f5`}"/>
<rect x="514.107" y="430.7" width="5.157" height="70" fill="${c.dark ? `#4d4746` : `#f1ddd0`}"/>
<rect x="519.113" y="430.7" width="5.157" height="70" fill="${c.dark ? `#294059` : `#d7e3f3`}"/>
<rect x="524.12" y="430.7" width="5.157" height="70" fill="${c.dark ? `#41638f` : `#a2bce7`}"/>
<rect x="529.127" y="430.7" width="5.157" height="70" fill="${c.dark ? `#1d2d3e` : `#f3f7fa`}"/>
<rect x="534.133" y="430.7" width="5.157" height="70" fill="${c.dark ? `#3d3e43` : `#f3e6de`}"/>
<rect x="539.14" y="430.7" width="5.157" height="70" fill="${c.dark ? `#1e2d3d` : `#f5f7f8`}"/>
<rect x="544.147" y="430.7" width="5.157" height="70" fill="${c.dark ? `#3c5d85` : `#abc3e9`}"/>
<rect x="549.153" y="430.7" width="5.157" height="70" fill="${c.dark ? `#1f3144` : `#edf2f8`}"/>
<rect x="554.16" y="430.7" width="5.157" height="70" fill="${c.dark ? `#2f4967` : `#c9d8f0`}"/>
<rect x="559.167" y="430.7" width="5.157" height="70" fill="${c.dark ? `#434244` : `#f2e2d8`}"/>
<rect x="564.173" y="430.7" width="5.157" height="70" fill="${c.dark ? `#6c594d` : `#efcbb5`}"/>
<rect x="569.18" y="430.7" width="5.157" height="70" fill="${c.dark ? `#363b41` : `#f3e9e3`}"/>
<rect x="574.187" y="430.7" width="5.157" height="70" fill="${c.dark ? `#283f58` : `#d9e4f4`}"/>
<rect x="579.193" y="430.7" width="5.157" height="70" fill="${c.dark ? `#3a5980` : `#b1c7eb`}"/>
<rect x="584.2" y="430.7" width="5.157" height="70" fill="${c.dark ? `#223549` : `#e8eef7`}"/>
<rect x="589.207" y="430.7" width="5.157" height="70" fill="${c.dark ? `#514a47` : `#f1dacc`}"/>
<rect x="594.213" y="430.7" width="5.157" height="70" fill="${c.dark ? `#1d2d3d` : `#f4f7fa`}"/>
<rect x="599.22" y="430.7" width="5.157" height="70" fill="${c.dark ? `#2d4663` : `#cedcf1`}"/>
<rect x="604.227" y="430.7" width="5.157" height="70" fill="${c.dark ? `#213448` : `#e9f0f7`}"/>
<rect x="609.233" y="430.7" width="5.157" height="70" fill="${c.dark ? `#2c353f` : `#f4efec`}"/>
<rect x="614.24" y="430.7" width="5.157" height="70" fill="${c.dark ? `#2e4764` : `#cddbf1`}"/>
<rect x="619.247" y="430.7" width="5.157" height="70" fill="${c.dark ? `#484545` : `#f2dfd4`}"/>
<rect x="624.253" y="430.7" width="5.157" height="70" fill="${c.dark ? `#1f3042` : `#eff4f9`}"/>
<rect x="629.26" y="430.7" width="5.157" height="70" fill="${c.dark ? `#464445` : `#f2e0d5`}"/>
<rect x="634.267" y="430.7" width="5.157" height="70" fill="${c.dark ? `#27323e` : `#f4f2f0`}"/>
<rect x="639.273" y="430.7" width="5.157" height="70" fill="${c.dark ? `#4b4746` : `#f1ddd1`}"/>
<rect x="644.28" y="430.7" width="5.157" height="70" fill="${c.dark ? `#544c48` : `#f1d8ca`}"/>
<rect x="649.287" y="430.7" width="5.157" height="70" fill="${c.dark ? `#24303e` : `#f4f4f3`}"/>
<rect x="654.293" y="430.7" width="5.157" height="70" fill="${c.dark ? `#434244` : `#f2e2d9`}"/>
<rect x="659.3" y="430.7" width="5.157" height="70" fill="${c.dark ? `#323841` : `#f3ece7`}"/>
<rect x="664.307" y="430.7" width="5.157" height="70" fill="${c.dark ? `#373b42` : `#f3e9e3`}"/>
<rect x="669.313" y="430.7" width="5.157" height="70" fill="${c.dark ? `#504947` : `#f1dbcd`}"/>
<rect x="674.32" y="430.7" width="5.157" height="70" fill="${c.dark ? `#7f6450` : `#eec0a5`}"/>
<rect x="679.327" y="430.7" width="5.157" height="70" fill="${c.dark ? `#314c6d` : `#c4d5ef`}"/>
<rect x="684.333" y="430.7" width="5.157" height="70" fill="${c.dark ? `#353a41` : `#f3eae4`}"/>
<rect x="689.34" y="430.7" width="5.157" height="70" fill="${c.dark ? `#25313e` : `#f4f3f2`}"/>
<rect x="694.347" y="430.7" width="5.157" height="70" fill="${c.dark ? `#38567b` : `#b6caec`}"/>
<rect x="699.353" y="430.7" width="5.157" height="70" fill="${c.dark ? `#353a41` : `#f3eae4`}"/>
<rect x="704.36" y="430.7" width="5.157" height="70" fill="${c.dark ? `#2c4561` : `#d0ddf2`}"/>
<rect x="709.367" y="430.7" width="5.157" height="70" fill="${c.dark ? `#544c48` : `#f1d8ca`}"/>
<rect x="714.373" y="430.7" width="5.157" height="70" fill="${c.dark ? `#24313e` : `#f4f3f3`}"/>
<rect x="719.38" y="430.7" width="5.157" height="70" fill="${c.dark ? `#1d2e3f` : `#f2f6f9`}"/>
<rect x="724.387" y="430.7" width="5.157" height="70" fill="${c.dark ? `#2e4765` : `#ccdaf1`}"/>
<rect x="729.393" y="430.7" width="5.157" height="70" fill="${c.dark ? `#68574c` : `#efcdb8`}"/>
<rect x="734.4" y="430.7" width="5.157" height="70" fill="${c.dark ? `#3c3e43` : `#f3e6de`}"/>
<rect x="739.407" y="430.7" width="5.157" height="70" fill="${c.dark ? `#926e54` : `#ecb694`}"/>
<rect x="744.413" y="430.7" width="5.157" height="70" fill="${c.dark ? `#1c2c3d` : `#f4f7fa`}"/>
<rect x="749.42" y="430.7" width="5.157" height="70" fill="${c.dark ? `#24303e` : `#f4f4f3`}"/>
<rect x="754.427" y="430.7" width="5.157" height="70" fill="${c.dark ? `#24394f` : `#e2eaf6`}"/>
<rect x="759.433" y="430.7" width="5.157" height="70" fill="${c.dark ? `#373b41` : `#f3e9e3`}"/>
<rect x="764.44" y="430.7" width="5.157" height="70" fill="${c.dark ? `#574d48` : `#f1d7c7`}"/>
<rect x="769.447" y="430.7" width="5.157" height="70" fill="${c.dark ? `#283e57` : `#dae4f4`}"/>
<rect x="774.453" y="430.7" width="5.157" height="70" fill="${c.dark ? `#404043` : `#f2e4db`}"/>
<rect x="779.46" y="430.7" width="5.157" height="70" fill="${c.dark ? `#26323e` : `#f4f2f1`}"/>
<rect x="784.467" y="430.7" width="5.157" height="70" fill="${c.dark ? `#c68c5f` : `#e89867`}"/>
<rect x="789.473" y="430.7" width="5.157" height="70" fill="${c.dark ? `#c88d60` : `#e89766`}"/>
<rect x="794.48" y="430.7" width="5.157" height="70" fill="${c.dark ? `#65554b` : `#f0cfbb`}"/>
<rect x="799.487" y="430.7" width="5.157" height="70" fill="${c.dark ? `#d99763` : `#e78d57`}"/>
<rect x="804.493" y="430.7" width="5.157" height="70" fill="${c.dark ? `#9f7657` : `#ebae88`}"/>
<rect x="809.5" y="430.7" width="5.157" height="70" fill="${c.dark ? `#38577c` : `#b4c9eb`}"/>
<rect x="814.507" y="430.7" width="5.157" height="70" fill="${c.dark ? `#202e3d` : `#f5f6f6`}"/>
<rect x="819.513" y="430.7" width="5.157" height="70" fill="${c.dark ? `#203245` : `#ebf1f8`}"/>
<rect x="824.52" y="430.7" width="5.157" height="70" fill="${c.dark ? `#3c5c84` : `#adc4ea`}"/>
<rect x="829.527" y="430.7" width="5.157" height="70" fill="${c.dark ? `#4c4746` : `#f1ddd0`}"/>
<rect x="834.533" y="430.7" width="5.157" height="70" fill="${c.dark ? `#1f3042` : `#eff4f9`}"/>
<rect x="839.54" y="430.7" width="5.157" height="70" fill="${c.dark ? `#715c4d` : `#efc8b1`}"/>
<rect x="844.547" y="430.7" width="5.157" height="70" fill="${c.dark ? `#23374d` : `#e4ecf6`}"/>
<rect x="849.553" y="430.7" width="5.157" height="70" fill="${c.dark ? `#324d6e` : `#c3d4ef`}"/>
<rect x="854.56" y="430.7" width="5.157" height="70" fill="${c.dark ? `#223549` : `#e8eff7`}"/>
<rect x="859.567" y="430.7" width="5.157" height="70" fill="${c.dark ? `#365377` : `#bacded`}"/>
<rect x="864.573" y="430.7" width="5.157" height="70" fill="${c.dark ? `#25394f` : `#e2eaf6`}"/>
<rect x="869.58" y="430.7" width="5.157" height="70" fill="${c.dark ? `#2d353f` : `#f4efec`}"/>
<rect x="874.587" y="430.7" width="5.157" height="70" fill="${c.dark ? `#62544b` : `#f0d0bd`}"/>
<rect x="879.593" y="430.7" width="5.157" height="70" fill="${c.dark ? `#534b47` : `#f1d9ca`}"/>
<rect x="884.6" y="430.7" width="5.157" height="70" fill="${c.dark ? `#6c594d` : `#efcbb5`}"/>
<rect x="889.607" y="430.7" width="5.157" height="70" fill="${c.dark ? `#464445` : `#f2e0d5`}"/>
<rect x="894.613" y="430.7" width="5.157" height="70" fill="${c.dark ? `#253a51` : `#e0e8f5`}"/>
<rect x="899.62" y="430.7" width="5.157" height="70" fill="${c.dark ? `#584e49` : `#f0d6c6`}"/>
<rect x="904.627" y="430.7" width="5.157" height="70" fill="${c.dark ? `#363b41` : `#f3e9e4`}"/>
<rect x="909.633" y="430.7" width="5.157" height="70" fill="${c.dark ? `#7e6350` : `#eec1a5`}"/>
<rect x="914.64" y="430.7" width="5.157" height="70" fill="${c.dark ? `#1f3143` : `#eef3f8`}"/>
<rect x="919.647" y="430.7" width="5.157" height="70" fill="${c.dark ? `#212f3d` : `#f5f5f6`}"/>
<rect x="924.653" y="430.7" width="5.157" height="70" fill="${c.dark ? `#6c594c` : `#efcbb5`}"/>
<rect x="929.66" y="430.7" width="5.157" height="70" fill="${c.dark ? `#323941` : `#f3ebe7`}"/>
<rect x="934.667" y="430.7" width="5.157" height="70" fill="${c.dark ? `#62544b` : `#f0d0bd`}"/>
<rect x="939.673" y="430.7" width="5.157" height="70" fill="${c.dark ? `#b9845c` : `#e9a073`}"/>
<rect x="944.68" y="430.7" width="5.157" height="70" fill="${c.dark ? `#1e2f41` : `#f0f5f9`}"/>
<rect x="949.687" y="430.7" width="5.157" height="70" fill="${c.dark ? `#8f6d54` : `#ecb797`}"/>
<rect x="954.693" y="430.7" width="5.157" height="70" fill="${c.dark ? `#353a41` : `#f3eae5`}"/>
<rect x="959.7" y="430.7" width="5.157" height="70" fill="${c.dark ? `#273c55` : `#dce6f4`}"/>
<rect x="964.707" y="430.7" width="5.157" height="70" fill="${c.dark ? `#213448` : `#e9eff7`}"/>
<rect x="969.713" y="430.7" width="5.157" height="70" fill="${c.dark ? `#263b52` : `#dfe8f5`}"/>
<rect x="974.72" y="430.7" width="5.157" height="70" fill="${c.dark ? `#494545` : `#f2dfd3`}"/>
<rect x="979.727" y="430.7" width="5.157" height="70" fill="${c.dark ? `#554c48` : `#f1d8c9`}"/>
<rect x="984.733" y="430.7" width="5.157" height="70" fill="${c.dark ? `#253a51` : `#e0e9f5`}"/>
<rect x="989.74" y="430.7" width="5.157" height="70" fill="${c.dark ? `#c58b5f` : `#e89968`}"/>
<rect x="994.747" y="430.7" width="5.157" height="70" fill="${c.dark ? `#213448` : `#e9f0f7`}"/>
<rect x="999.753" y="430.7" width="5.157" height="70" fill="${c.dark ? `#2e4865` : `#cbdaf1`}"/>
<rect x="1004.76" y="430.7" width="5.157" height="70" fill="${c.dark ? `#26313e` : `#f4f3f2`}"/>
<rect x="1009.767" y="430.7" width="5.157" height="70" fill="${c.dark ? `#273d56` : `#dbe5f4`}"/>
<rect x="1014.773" y="430.7" width="5.157" height="70" fill="${c.dark ? `#39577d` : `#b4c9eb`}"/>
<rect x="1019.78" y="430.7" width="5.157" height="70" fill="${c.dark ? `#5684c0` : `#7098dc`}"/>
<rect x="1024.787" y="430.7" width="5.157" height="70" fill="${c.dark ? `#293f58` : `#d8e3f4`}"/>
<rect x="1029.793" y="430.7" width="5.157" height="70" fill="${c.dark ? `#426591` : `#9fbae7`}"/>
<rect x="1034.8" y="430.7" width="5.157" height="70" fill="${c.dark ? `#584e48` : `#f1d6c6`}"/>
<rect x="1039.807" y="430.7" width="5.157" height="70" fill="${c.dark ? `#1d2c3c` : `#f5f8fa`}"/>
<rect x="1044.813" y="430.7" width="5.157" height="70" fill="${c.dark ? `#23374c` : `#e5ecf6`}"/>
<rect x="1049.82" y="430.7" width="5.157" height="70" fill="${c.dark ? `#4d76ab` : `#86a7e1`}"/>
<rect x="1054.827" y="430.7" width="5.157" height="70" fill="${c.dark ? `#68574c` : `#efcdb8`}"/>
<rect x="1059.833" y="430.7" width="5.157" height="70" fill="${c.dark ? `#436795` : `#9bb7e6`}"/>
<rect x="1064.84" y="430.7" width="5.157" height="70" fill="${c.dark ? `#202e3d` : `#f5f6f6`}"/>
<rect x="1069.847" y="430.7" width="5.157" height="70" fill="${c.dark ? `#9d7557` : `#ebaf8a`}"/>
<rect x="1074.853" y="430.7" width="5.157" height="70" fill="${c.dark ? `#22364b` : `#e6edf7`}"/>
<rect x="1079.86" y="430.7" width="5.157" height="70" fill="${c.dark ? `#2c4561` : `#d0ddf2`}"/>
<rect x="1084.867" y="430.7" width="5.157" height="70" fill="${c.dark ? `#3f618b` : `#a6bfe8`}"/>
<rect x="1089.873" y="430.7" width="5.157" height="70" fill="${c.dark ? `#1f3143` : `#eef3f8`}"/>
<rect x="1094.88" y="430.7" width="5.157" height="70" fill="${c.dark ? `#23364b` : `#e6edf7`}"/>
<rect x="1099.887" y="430.7" width="5.157" height="70" fill="${c.dark ? `#213347` : `#eaf0f8`}"/>
<rect x="1104.893" y="430.7" width="5.157" height="70" fill="${c.dark ? `#5c5049` : `#f0d4c3`}"/>
<rect x="1109.9" y="430.7" width="5.157" height="70" fill="${c.dark ? `#1f3042` : `#eff4f9`}"/>
<rect x="1114.907" y="430.7" width="5.157" height="70" fill="${c.dark ? `#6b584c` : `#efccb6`}"/>
<rect x="1119.913" y="430.7" width="5.157" height="70" fill="${c.dark ? `#4c75a9` : `#88a9e1`}"/>
<rect x="1124.92" y="430.7" width="5.157" height="70" fill="${c.dark ? `#29333f` : `#f4f1ef`}"/>
<rect x="1129.927" y="430.7" width="5.157" height="70" fill="${c.dark ? `#856752` : `#edbda0`}"/>
<rect x="1134.933" y="430.7" width="5.157" height="70" fill="${c.dark ? `#af7f5a` : `#eaa57b`}"/>
<rect x="1139.94" y="430.7" width="5.157" height="70" fill="${c.dark ? `#4a4646` : `#f2ded2`}"/>
<rect x="1144.947" y="430.7" width="5.157" height="70" fill="${c.dark ? `#1f2e3d` : `#f5f6f7`}"/>
<rect x="1149.953" y="430.7" width="5.157" height="70" fill="${c.dark ? `#23364b` : `#e6edf7`}"/>
<rect x="1154.96" y="430.7" width="5.157" height="70" fill="${c.dark ? `#6d5a4d` : `#efcab4`}"/>
<rect x="1159.967" y="430.7" width="5.157" height="70" fill="${c.dark ? `#cd9061` : `#e89461`}"/>
<rect x="1164.973" y="430.7" width="5.157" height="70" fill="${c.dark ? `#2e3640` : `#f4eeeb`}"/>
<rect x="1169.98" y="430.7" width="5.157" height="70" fill="${c.dark ? `#3c5c84` : `#adc4ea`}"/>
<rect x="1174.987" y="430.7" width="5.157" height="70" fill="${c.dark ? `#2a425c` : `#d5e0f3`}"/>
<rect x="1179.993" y="430.7" width="5.157" height="70" fill="${c.dark ? `#3b3e42` : `#f3e6df`}"/>
<text x="312" y="548.386" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">候选 03</text>
<rect x="434" y="508.5" width="5.157" height="70" fill="${c.dark ? `#25313e` : `#f4f3f2`}"/>
<rect x="439.007" y="508.5" width="5.157" height="70" fill="${c.dark ? `#2a425c` : `#d4e0f3`}"/>
<rect x="444.013" y="508.5" width="5.157" height="70" fill="${c.dark ? `#1d2d3c` : `#f5f7f9`}"/>
<rect x="449.02" y="508.5" width="5.157" height="70" fill="${c.dark ? `#755e4e` : `#eec6ad`}"/>
<rect x="454.027" y="508.5" width="5.157" height="70" fill="${c.dark ? `#826551` : `#edbfa2`}"/>
<rect x="459.033" y="508.5" width="5.157" height="70" fill="${c.dark ? `#363b41` : `#f3e9e4`}"/>
<rect x="464.04" y="508.5" width="5.157" height="70" fill="${c.dark ? `#ca8e60` : `#e89664`}"/>
<rect x="469.047" y="508.5" width="5.157" height="70" fill="${c.dark ? `#343a41` : `#f3eae5`}"/>
<rect x="474.053" y="508.5" width="5.157" height="70" fill="${c.dark ? `#1d2d3e` : `#f3f7fa`}"/>
<rect x="479.06" y="508.5" width="5.157" height="70" fill="${c.dark ? `#23364c` : `#e5edf6`}"/>
<rect x="484.067" y="508.5" width="5.157" height="70" fill="${c.dark ? `#333941` : `#f3ebe6`}"/>
<rect x="489.073" y="508.5" width="5.157" height="70" fill="${c.dark ? `#5a89c8` : `#6992da`}"/>
<rect x="494.08" y="508.5" width="5.157" height="70" fill="${c.dark ? `#222f3d` : `#f5f5f5`}"/>
<rect x="499.087" y="508.5" width="5.157" height="70" fill="${c.dark ? `#383c42` : `#f3e8e1`}"/>
<rect x="504.093" y="508.5" width="5.157" height="70" fill="${c.dark ? `#213447` : `#eaf0f7`}"/>
<rect x="509.1" y="508.5" width="5.157" height="70" fill="${c.dark ? `#283f58` : `#d9e4f4`}"/>
<rect x="514.107" y="508.5" width="5.157" height="70" fill="${c.dark ? `#3f4043` : `#f2e4dc`}"/>
<rect x="519.113" y="508.5" width="5.157" height="70" fill="${c.dark ? `#1e2d3c` : `#f5f7f9`}"/>
<rect x="524.12" y="508.5" width="5.157" height="70" fill="${c.dark ? `#3f618c` : `#a5bee8`}"/>
<rect x="529.127" y="508.5" width="5.157" height="70" fill="${c.dark ? `#213347` : `#eaf0f8`}"/>
<rect x="534.133" y="508.5" width="5.157" height="70" fill="${c.dark ? `#213347` : `#eaf0f8`}"/>
<rect x="539.14" y="508.5" width="5.157" height="70" fill="${c.dark ? `#355174` : `#bdcfed`}"/>
<rect x="544.147" y="508.5" width="5.157" height="70" fill="${c.soft}"/>
<rect x="549.153" y="508.5" width="5.157" height="70" fill="${c.dark ? `#283e57` : `#d9e4f4`}"/>
<rect x="554.16" y="508.5" width="5.157" height="70" fill="${c.dark ? `#273d55` : `#dce6f4`}"/>
<rect x="559.167" y="508.5" width="5.157" height="70" fill="${c.dark ? `#62544b` : `#f0d0bd`}"/>
<rect x="564.173" y="508.5" width="5.157" height="70" fill="${c.dark ? `#7f6450` : `#eec0a5`}"/>
<rect x="569.18" y="508.5" width="5.157" height="70" fill="${c.dark ? `#3d3e43` : `#f3e6de`}"/>
<rect x="574.187" y="508.5" width="5.157" height="70" fill="${c.dark ? `#2e4865` : `#cbdaf1`}"/>
<rect x="579.193" y="508.5" width="5.157" height="70" fill="${c.dark ? `#3d5e87` : `#aac1e9`}"/>
<rect x="584.2" y="508.5" width="5.157" height="70" fill="${c.dark ? `#554c48` : `#f1d8c9`}"/>
<rect x="589.207" y="508.5" width="5.157" height="70" fill="${c.dark ? `#544b48` : `#f1d9ca`}"/>
<rect x="594.213" y="508.5" width="5.157" height="70" fill="${c.dark ? `#3c3e43` : `#f3e6de`}"/>
<rect x="599.22" y="508.5" width="5.157" height="70" fill="${c.dark ? `#4a4646` : `#f2ded2`}"/>
<rect x="604.227" y="508.5" width="5.157" height="70" fill="${c.dark ? `#1d2d3c` : `#f5f7f9`}"/>
<rect x="609.233" y="508.5" width="5.157" height="70" fill="${c.dark ? `#1f3143` : `#eef3f8`}"/>
<rect x="614.24" y="508.5" width="5.157" height="70" fill="${c.dark ? `#203346` : `#ebf1f8`}"/>
<rect x="619.247" y="508.5" width="5.157" height="70" fill="${c.dark ? `#524a47` : `#f1dacc`}"/>
<rect x="624.253" y="508.5" width="5.157" height="70" fill="${c.dark ? `#474445` : `#f2e0d5`}"/>
<rect x="629.26" y="508.5" width="5.157" height="70" fill="${c.dark ? `#6b594c` : `#efcbb5`}"/>
<rect x="634.267" y="508.5" width="5.157" height="70" fill="${c.dark ? `#23303e` : `#f4f4f4`}"/>
<rect x="639.273" y="508.5" width="5.157" height="70" fill="${c.dark ? `#5d5049` : `#f0d4c2`}"/>
<rect x="644.28" y="508.5" width="5.157" height="70" fill="${c.dark ? `#5b4f49` : `#f0d5c4`}"/>
<rect x="649.287" y="508.5" width="5.157" height="70" fill="${c.dark ? `#6f5b4d` : `#efc9b2`}"/>
<rect x="654.293" y="508.5" width="5.157" height="70" fill="${c.dark ? `#5c5049` : `#f0d4c3`}"/>
<rect x="659.3" y="508.5" width="5.157" height="70" fill="${c.dark ? `#66564b` : `#efceba`}"/>
<rect x="664.307" y="508.5" width="5.157" height="70" fill="${c.dark ? `#7d6350` : `#eec1a7`}"/>
<rect x="669.313" y="508.5" width="5.157" height="70" fill="${c.dark ? `#8a6a53` : `#edba9b`}"/>
<rect x="674.32" y="508.5" width="5.157" height="70" fill="${c.dark ? `#775f4f` : `#eec5ab`}"/>
<rect x="679.327" y="508.5" width="5.157" height="70" fill="${c.dark ? `#2a425d` : `#d4e0f3`}"/>
<rect x="684.333" y="508.5" width="5.157" height="70" fill="${c.dark ? `#534b47` : `#f1d9cb`}"/>
<rect x="689.34" y="508.5" width="5.157" height="70" fill="${c.dark ? `#213448` : `#e9eff7`}"/>
<rect x="694.347" y="508.5" width="5.157" height="70" fill="${c.dark ? `#2d4562` : `#cfddf2`}"/>
<rect x="699.353" y="508.5" width="5.157" height="70" fill="${c.dark ? `#574d48` : `#f1d7c7`}"/>
<rect x="704.36" y="508.5" width="5.157" height="70" fill="${c.dark ? `#806451` : `#eec0a4`}"/>
<rect x="709.367" y="508.5" width="5.157" height="70" fill="${c.dark ? `#564d48` : `#f1d7c8`}"/>
<rect x="714.373" y="508.5" width="5.157" height="70" fill="${c.dark ? `#61534a` : `#f0d1be`}"/>
<rect x="719.38" y="508.5" width="5.157" height="70" fill="${c.dark ? `#494545` : `#f2dfd3`}"/>
<rect x="724.387" y="508.5" width="5.157" height="70" fill="${c.dark ? `#213347` : `#eaf0f8`}"/>
<rect x="729.393" y="508.5" width="5.157" height="70" fill="${c.dark ? `#23303d` : `#f4f4f4`}"/>
<rect x="734.4" y="508.5" width="5.157" height="70" fill="${c.dark ? `#334f70` : `#c1d2ee`}"/>
<rect x="739.407" y="508.5" width="5.157" height="70" fill="${c.dark ? `#1e2d3c` : `#f5f7f8`}"/>
<rect x="744.413" y="508.5" width="5.157" height="70" fill="${c.dark ? `#715c4e` : `#efc8b0`}"/>
<rect x="749.42" y="508.5" width="5.157" height="70" fill="${c.dark ? `#283f58` : `#d9e4f4`}"/>
<rect x="754.427" y="508.5" width="5.157" height="70" fill="${c.dark ? `#304b6a` : `#c7d6f0`}"/>
<rect x="759.433" y="508.5" width="5.157" height="70" fill="${c.dark ? `#27323e` : `#f4f2f1`}"/>
<rect x="764.44" y="508.5" width="5.157" height="70" fill="${c.dark ? `#26323e` : `#f4f2f1`}"/>
<rect x="769.447" y="508.5" width="5.157" height="70" fill="${c.dark ? `#1e2e40` : `#f1f5f9`}"/>
<rect x="774.453" y="508.5" width="5.157" height="70" fill="${c.dark ? `#212f3d` : `#f5f5f6`}"/>
<rect x="779.46" y="508.5" width="5.157" height="70" fill="${c.dark ? `#1f3143` : `#eef3f8`}"/>
<rect x="784.467" y="508.5" width="5.157" height="70" fill="${c.dark ? `#a27858` : `#ebac86`}"/>
<rect x="789.473" y="508.5" width="5.157" height="70" fill="${c.dark ? `#e19b65` : `#e6894f`}"/>
<rect x="794.48" y="508.5" width="5.157" height="70" fill="${c.dark ? `#977155` : `#ecb390`}"/>
<rect x="799.487" y="508.5" width="5.157" height="70" fill="${c.dark ? `#a97b59` : `#eaa981`}"/>
<rect x="804.493" y="508.5" width="5.157" height="70" fill="${c.dark ? `#eba167` : `#e68347`}"/>
<rect x="809.5" y="508.5" width="5.157" height="70" fill="${c.dark ? `#5887c5` : `#6c95db`}"/>
<rect x="814.507" y="508.5" width="5.157" height="70" fill="${c.dark ? `#212f3d` : `#f5f5f6`}"/>
<rect x="819.513" y="508.5" width="5.157" height="70" fill="${c.dark ? `#574d48` : `#f1d7c7`}"/>
<rect x="824.52" y="508.5" width="5.157" height="70" fill="${c.dark ? `#304b6a` : `#c7d7f0`}"/>
<rect x="829.527" y="508.5" width="5.157" height="70" fill="${c.dark ? `#4f4947` : `#f1dbce`}"/>
<rect x="834.533" y="508.5" width="5.157" height="70" fill="${c.dark ? `#79614f` : `#eec3a9`}"/>
<rect x="839.54" y="508.5" width="5.157" height="70" fill="${c.dark ? `#c88d60` : `#e89765`}"/>
<rect x="844.547" y="508.5" width="5.157" height="70" fill="${c.dark ? `#ad7e5a` : `#eaa67d`}"/>
<rect x="849.553" y="508.5" width="5.157" height="70" fill="${c.dark ? `#213448` : `#e9eff7`}"/>
<rect x="854.56" y="508.5" width="5.157" height="70" fill="${c.dark ? `#2e4866` : `#cbdaf1`}"/>
<rect x="859.567" y="508.5" width="5.157" height="70" fill="${c.dark ? `#23374c` : `#e5ecf6`}"/>
<rect x="864.573" y="508.5" width="5.157" height="70" fill="${c.dark ? `#4c4746` : `#f1ddd1`}"/>
<rect x="869.58" y="508.5" width="5.157" height="70" fill="${c.dark ? `#2f3740` : `#f4edea`}"/>
<rect x="874.587" y="508.5" width="5.157" height="70" fill="${c.dark ? `#5f524a` : `#f0d2c0`}"/>
<rect x="879.593" y="508.5" width="5.157" height="70" fill="${c.dark ? `#393c42` : `#f3e8e1`}"/>
<rect x="884.6" y="508.5" width="5.157" height="70" fill="${c.dark ? `#816551` : `#edbfa3`}"/>
<rect x="889.607" y="508.5" width="5.157" height="70" fill="${c.dark ? `#2b343f` : `#f4f0ed`}"/>
<rect x="894.613" y="508.5" width="5.157" height="70" fill="${c.dark ? `#27323e` : `#f4f2f1`}"/>
<rect x="899.62" y="508.5" width="5.157" height="70" fill="${c.dark ? `#5f524a` : `#f0d2c0`}"/>
<rect x="904.627" y="508.5" width="5.157" height="70" fill="${c.dark ? `#a47858` : `#ebac85`}"/>
<rect x="909.633" y="508.5" width="5.157" height="70" fill="${c.dark ? `#a87b59` : `#eba981`}"/>
<rect x="914.64" y="508.5" width="5.157" height="70" fill="${c.dark ? `#60534a` : `#f0d1bf`}"/>
<rect x="919.647" y="508.5" width="5.157" height="70" fill="${c.dark ? `#2b435e` : `#d3dff2`}"/>
<rect x="924.653" y="508.5" width="5.157" height="70" fill="${c.dark ? `#6b594c` : `#efcbb6`}"/>
<rect x="929.66" y="508.5" width="5.157" height="70" fill="${c.dark ? `#4d4846` : `#f1dcd0`}"/>
<rect x="934.667" y="508.5" width="5.157" height="70" fill="${c.dark ? `#514a47` : `#f1dacc`}"/>
<rect x="939.673" y="508.5" width="5.157" height="70" fill="${c.dark ? `#c28a5e` : `#e99a6b`}"/>
<rect x="944.68" y="508.5" width="5.157" height="70" fill="${c.dark ? `#3e5f88` : `#a8c0e9`}"/>
<rect x="949.687" y="508.5" width="5.157" height="70" fill="${c.dark ? `#404144` : `#f2e3db`}"/>
<rect x="954.693" y="508.5" width="5.157" height="70" fill="${c.dark ? `#2d4562` : `#cfddf2`}"/>
<rect x="959.7" y="508.5" width="5.157" height="70" fill="${c.dark ? `#345173` : `#bed0ee`}"/>
<rect x="964.707" y="508.5" width="5.157" height="70" fill="${c.dark ? `#345073` : `#bed0ee`}"/>
<rect x="969.713" y="508.5" width="5.157" height="70" fill="${c.dark ? `#23374c` : `#e5ecf6`}"/>
<rect x="974.72" y="508.5" width="5.157" height="70" fill="${c.dark ? `#22303d` : `#f5f4f4`}"/>
<rect x="979.727" y="508.5" width="5.157" height="70" fill="${c.dark ? `#2c4561` : `#d0ddf2`}"/>
<rect x="984.733" y="508.5" width="5.157" height="70" fill="${c.dark ? `#213347` : `#eaf0f8`}"/>
<rect x="989.74" y="508.5" width="5.157" height="70" fill="${c.dark ? `#313840` : `#f3ece8`}"/>
<rect x="994.747" y="508.5" width="5.157" height="70" fill="${c.dark ? `#486e9f` : `#91b0e4`}"/>
<rect x="999.753" y="508.5" width="5.157" height="70" fill="${c.dark ? `#2b425d` : `#d4e0f3`}"/>
<rect x="1004.76" y="508.5" width="5.157" height="70" fill="${c.dark ? `#1e2f40` : `#f1f5f9`}"/>
<rect x="1009.767" y="508.5" width="5.157" height="70" fill="${c.dark ? `#213448` : `#e9f0f7`}"/>
<rect x="1014.773" y="508.5" width="5.157" height="70" fill="${c.dark ? `#4d76ab` : `#86a7e1`}"/>
<rect x="1019.78" y="508.5" width="5.157" height="70" fill="${c.dark ? `#5b8bca` : `#6690da`}"/>
<rect x="1024.787" y="508.5" width="5.157" height="70" fill="${c.dark ? `#2e4765` : `#ccdaf1`}"/>
<rect x="1029.793" y="508.5" width="5.157" height="70" fill="${c.dark ? `#1f2d3d` : `#f5f7f8`}"/>
<rect x="1034.8" y="508.5" width="5.157" height="70" fill="${c.dark ? `#7a6150` : `#eec3a9`}"/>
<rect x="1039.807" y="508.5" width="5.157" height="70" fill="${c.dark ? `#8b6a53` : `#edba9a`}"/>
<rect x="1044.813" y="508.5" width="5.157" height="70" fill="${c.dark ? `#283e57` : `#dae4f4`}"/>
<rect x="1049.82" y="508.5" width="5.157" height="70" fill="${c.dark ? `#3d5e87` : `#a9c1e9`}"/>
<rect x="1054.827" y="508.5" width="5.157" height="70" fill="${c.dark ? `#8e6d54` : `#ecb797`}"/>
<rect x="1059.833" y="508.5" width="5.157" height="70" fill="${c.dark ? `#1f3143` : `#eef3f8`}"/>
<rect x="1064.84" y="508.5" width="5.157" height="70" fill="${c.dark ? `#504947` : `#f1dbcd`}"/>
<rect x="1069.847" y="508.5" width="5.157" height="70" fill="${c.dark ? `#cd9061` : `#e89462`}"/>
<rect x="1074.853" y="508.5" width="5.157" height="70" fill="${c.dark ? `#213447` : `#eaf0f7`}"/>
<rect x="1079.86" y="508.5" width="5.157" height="70" fill="${c.dark ? `#363b41` : `#f3e9e3`}"/>
<rect x="1084.867" y="508.5" width="5.157" height="70" fill="${c.dark ? `#1c2c3d` : `#f4f8fa`}"/>
<rect x="1089.873" y="508.5" width="5.157" height="70" fill="${c.dark ? `#5c5049` : `#f0d4c3`}"/>
<rect x="1094.88" y="508.5" width="5.157" height="70" fill="${c.dark ? `#826551` : `#edbfa2`}"/>
<rect x="1099.887" y="508.5" width="5.157" height="70" fill="${c.dark ? `#574d48` : `#f1d7c7`}"/>
<rect x="1104.893" y="508.5" width="5.157" height="70" fill="${c.dark ? `#313840` : `#f3ece8`}"/>
<rect x="1109.9" y="508.5" width="5.157" height="70" fill="${c.dark ? `#3e3f43` : `#f2e5dd`}"/>
<rect x="1114.907" y="508.5" width="5.157" height="70" fill="${c.dark ? `#a97b59` : `#eaa980`}"/>
<rect x="1119.913" y="508.5" width="5.157" height="70" fill="${c.dark ? `#4e78ae` : `#82a5e0`}"/>
<rect x="1124.92" y="508.5" width="5.157" height="70" fill="${c.dark ? `#454344` : `#f2e1d7`}"/>
<rect x="1129.927" y="508.5" width="5.157" height="70" fill="${c.dark ? `#484545` : `#f2dfd4`}"/>
<rect x="1134.933" y="508.5" width="5.157" height="70" fill="${c.dark ? `#9a7356` : `#ecb18d`}"/>
<rect x="1139.94" y="508.5" width="5.157" height="70" fill="${c.dark ? `#534b47` : `#f1d9cb`}"/>
<rect x="1144.947" y="508.5" width="5.157" height="70" fill="${c.dark ? `#213448` : `#e9eff7`}"/>
<rect x="1149.953" y="508.5" width="5.157" height="70" fill="${c.dark ? `#283f58` : `#d9e4f4`}"/>
<rect x="1154.96" y="508.5" width="5.157" height="70" fill="${c.dark ? `#7e6350` : `#eec1a5`}"/>
<rect x="1159.967" y="508.5" width="5.157" height="70" fill="${c.dark ? `#bb865d` : `#e99e71`}"/>
<rect x="1164.973" y="508.5" width="5.157" height="70" fill="${c.dark ? `#3d3e43` : `#f3e6de`}"/>
<rect x="1169.98" y="508.5" width="5.157" height="70" fill="${c.dark ? `#283f58` : `#d9e4f4`}"/>
<rect x="1174.987" y="508.5" width="5.157" height="70" fill="${c.dark ? `#1d2e3f` : `#f2f6f9`}"/>
<rect x="1179.993" y="508.5" width="5.157" height="70" fill="${c.dark ? `#373b42` : `#f3e9e2`}"/>
<text x="312" y="626.186" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">候选 04</text>
<rect x="434" y="586.3" width="5.157" height="70" fill="${c.dark ? `#1c2d3d` : `#f4f7fa`}"/>
<rect x="439.007" y="586.3" width="5.157" height="70" fill="${c.dark ? `#27323e` : `#f4f2f0`}"/>
<rect x="444.013" y="586.3" width="5.157" height="70" fill="${c.dark ? `#203245` : `#ecf2f8`}"/>
<rect x="449.02" y="586.3" width="5.157" height="70" fill="${c.dark ? `#906d54` : `#ecb796`}"/>
<rect x="454.027" y="586.3" width="5.157" height="70" fill="${c.dark ? `#775f4f` : `#eec5ab`}"/>
<rect x="459.033" y="586.3" width="5.157" height="70" fill="${c.dark ? `#24384e` : `#e3ebf6`}"/>
<rect x="464.04" y="586.3" width="5.157" height="70" fill="${c.dark ? `#bf885e` : `#e99c6d`}"/>
<rect x="469.047" y="586.3" width="5.157" height="70" fill="${c.dark ? `#213347` : `#eaf0f7`}"/>
<rect x="474.053" y="586.3" width="5.157" height="70" fill="${c.dark ? `#3d5f88` : `#a9c1e9`}"/>
<rect x="479.06" y="586.3" width="5.157" height="70" fill="${c.dark ? `#39587e` : `#b3c8eb`}"/>
<rect x="484.067" y="586.3" width="5.157" height="70" fill="${c.dark ? `#5e514a` : `#f0d3c1`}"/>
<rect x="489.073" y="586.3" width="5.157" height="70" fill="${c.dark ? `#4d75aa` : `#86a8e1`}"/>
<rect x="494.08" y="586.3" width="5.157" height="70" fill="${c.dark ? `#345173` : `#bed0ee`}"/>
<rect x="499.087" y="586.3" width="5.157" height="70" fill="${c.dark ? `#29343f` : `#f4f0ee`}"/>
<rect x="504.093" y="586.3" width="5.157" height="70" fill="${c.dark ? `#1e3041` : `#f0f4f9`}"/>
<rect x="509.1" y="586.3" width="5.157" height="70" fill="${c.dark ? `#2b425d` : `#d4e0f2`}"/>
<rect x="514.107" y="586.3" width="5.157" height="70" fill="${c.dark ? `#1d2d3e` : `#f3f6fa`}"/>
<rect x="519.113" y="586.3" width="5.157" height="70" fill="${c.dark ? `#2e4866` : `#cbdaf1`}"/>
<rect x="524.12" y="586.3" width="5.157" height="70" fill="${c.dark ? `#4d76ab` : `#86a7e1`}"/>
<rect x="529.127" y="586.3" width="5.157" height="70" fill="${c.dark ? `#1d2e3f` : `#f2f6f9`}"/>
<rect x="534.133" y="586.3" width="5.157" height="70" fill="${c.dark ? `#1d2d3d` : `#f4f7fa`}"/>
<rect x="539.14" y="586.3" width="5.157" height="70" fill="${c.dark ? `#22364b` : `#e6edf7`}"/>
<rect x="544.147" y="586.3" width="5.157" height="70" fill="${c.dark ? `#2a415c` : `#d5e1f3`}"/>
<rect x="549.153" y="586.3" width="5.157" height="70" fill="${c.dark ? `#324d6d` : `#c4d4ef`}"/>
<rect x="554.16" y="586.3" width="5.157" height="70" fill="${c.dark ? `#486e9f` : `#92b0e4`}"/>
<rect x="559.167" y="586.3" width="5.157" height="70" fill="${c.dark ? `#b4825b` : `#eaa277`}"/>
<rect x="564.173" y="586.3" width="5.157" height="70" fill="${c.dark ? `#a47858` : `#ebac85`}"/>
<rect x="569.18" y="586.3" width="5.157" height="70" fill="${c.dark ? `#514a47` : `#f1dacc`}"/>
<rect x="574.187" y="586.3" width="5.157" height="70" fill="${c.dark ? `#68574c` : `#efcdb8`}"/>
<rect x="579.193" y="586.3" width="5.157" height="70" fill="${c.dark ? `#454344` : `#f2e1d7`}"/>
<rect x="584.2" y="586.3" width="5.157" height="70" fill="${c.dark ? `#65554b` : `#f0cfbb`}"/>
<rect x="589.207" y="586.3" width="5.157" height="70" fill="${c.dark ? `#a77a59` : `#ebaa82`}"/>
<rect x="594.213" y="586.3" width="5.157" height="70" fill="${c.dark ? `#7f6450` : `#eec0a5`}"/>
<rect x="599.22" y="586.3" width="5.157" height="70" fill="${c.dark ? `#474445` : `#f2e0d5`}"/>
<rect x="604.227" y="586.3" width="5.157" height="70" fill="${c.dark ? `#353a41` : `#f3eae4`}"/>
<rect x="609.233" y="586.3" width="5.157" height="70" fill="${c.dark ? `#705b4d` : `#efc9b1`}"/>
<rect x="614.24" y="586.3" width="5.157" height="70" fill="${c.dark ? `#60524a` : `#f0d2bf`}"/>
<rect x="619.247" y="586.3" width="5.157" height="70" fill="${c.dark ? `#ab7d5a` : `#eaa77f`}"/>
<rect x="624.253" y="586.3" width="5.157" height="70" fill="${c.dark ? `#1e2f40` : `#f1f5f9`}"/>
<rect x="629.26" y="586.3" width="5.157" height="70" fill="${c.dark ? `#78604f` : `#eec4ab`}"/>
<rect x="634.267" y="586.3" width="5.157" height="70" fill="${c.dark ? `#765f4f` : `#eec5ac`}"/>
<rect x="639.273" y="586.3" width="5.157" height="70" fill="${c.dark ? `#ae7f5a` : `#eaa57c`}"/>
<rect x="644.28" y="586.3" width="5.157" height="70" fill="${c.dark ? `#554c48` : `#f1d8c9`}"/>
<rect x="649.287" y="586.3" width="5.157" height="70" fill="${c.dark ? `#4c4746` : `#f1ddd1`}"/>
<rect x="654.293" y="586.3" width="5.157" height="70" fill="${c.dark ? `#7b6250` : `#eec2a8`}"/>
<rect x="659.3" y="586.3" width="5.157" height="70" fill="${c.dark ? `#212f3d` : `#f5f5f5`}"/>
<rect x="664.307" y="586.3" width="5.157" height="70" fill="${c.dark ? `#7d6350` : `#eec1a6`}"/>
<rect x="669.313" y="586.3" width="5.157" height="70" fill="${c.dark ? `#273c55` : `#dce6f4`}"/>
<rect x="674.32" y="586.3" width="5.157" height="70" fill="${c.dark ? `#2b343f` : `#f4f0ed`}"/>
<rect x="679.327" y="586.3" width="5.157" height="70" fill="${c.dark ? `#476d9d` : `#93b1e4`}"/>
<rect x="684.333" y="586.3" width="5.157" height="70" fill="${c.dark ? `#333941` : `#f3ebe6`}"/>
<rect x="689.34" y="586.3" width="5.157" height="70" fill="${c.dark ? `#253a50` : `#e0e9f5`}"/>
<rect x="694.347" y="586.3" width="5.157" height="70" fill="${c.dark ? `#355174` : `#bdcfed`}"/>
<rect x="699.353" y="586.3" width="5.157" height="70" fill="${c.dark ? `#203246` : `#ebf1f8`}"/>
<rect x="704.36" y="586.3" width="5.157" height="70" fill="${c.dark ? `#3b5b82` : `#aec5ea`}"/>
<rect x="709.367" y="586.3" width="5.157" height="70" fill="${c.dark ? `#404043` : `#f2e4db`}"/>
<rect x="714.373" y="586.3" width="5.157" height="70" fill="${c.dark ? `#345173` : `#bed0ee`}"/>
<rect x="719.38" y="586.3" width="5.157" height="70" fill="${c.dark ? `#293f59` : `#d8e3f3`}"/>
<rect x="724.387" y="586.3" width="5.157" height="70" fill="${c.dark ? `#2d4663` : `#cedbf1`}"/>
<rect x="729.393" y="586.3" width="5.157" height="70" fill="${c.dark ? `#2f3740` : `#f4edea`}"/>
<rect x="734.4" y="586.3" width="5.157" height="70" fill="${c.dark ? `#24384e` : `#e3ebf6`}"/>
<rect x="739.407" y="586.3" width="5.157" height="70" fill="${c.dark ? `#454345` : `#f2e1d6`}"/>
<rect x="744.413" y="586.3" width="5.157" height="70" fill="${c.dark ? `#203245` : `#ecf1f8`}"/>
<rect x="749.42" y="586.3" width="5.157" height="70" fill="${c.dark ? `#2a415c` : `#d5e1f3`}"/>
<rect x="754.427" y="586.3" width="5.157" height="70" fill="${c.dark ? `#1f3143` : `#eef3f8`}"/>
<rect x="759.433" y="586.3" width="5.157" height="70" fill="${c.dark ? `#7e6350` : `#eec1a5`}"/>
<rect x="764.44" y="586.3" width="5.157" height="70" fill="${c.dark ? `#27323e` : `#f4f2f1`}"/>
<rect x="769.447" y="586.3" width="5.157" height="70" fill="${c.dark ? `#444244` : `#f2e2d8`}"/>
<rect x="774.453" y="586.3" width="5.157" height="70" fill="${c.dark ? `#6a584c` : `#efccb6`}"/>
<rect x="779.46" y="586.3" width="5.157" height="70" fill="${c.dark ? `#bf885e` : `#e99c6d`}"/>
<rect x="784.467" y="586.3" width="5.157" height="70" fill="${c.dark ? `#c88d60` : `#e89765`}"/>
<rect x="789.473" y="586.3" width="5.157" height="70" fill="${c.orange}"/>
<rect x="794.48" y="586.3" width="5.157" height="70" fill="${c.dark ? `#b9845c` : `#e9a073`}"/>
<rect x="799.487" y="586.3" width="5.157" height="70" fill="${c.dark ? `#e19b65` : `#e68950`}"/>
<rect x="804.493" y="586.3" width="5.157" height="70" fill="${c.orange}"/>
<rect x="809.5" y="586.3" width="5.157" height="70" fill="${c.dark ? `#293f59` : `#d8e3f3`}"/>
<rect x="814.507" y="586.3" width="5.157" height="70" fill="${c.dark ? `#29405a` : `#d6e2f3`}"/>
<rect x="819.513" y="586.3" width="5.157" height="70" fill="${c.dark ? `#4f4947` : `#f1dbce`}"/>
<rect x="824.52" y="586.3" width="5.157" height="70" fill="${c.dark ? `#5c5049` : `#f0d4c2`}"/>
<rect x="829.527" y="586.3" width="5.157" height="70" fill="${c.dark ? `#5a4f49` : `#f0d5c5`}"/>
<rect x="834.533" y="586.3" width="5.157" height="70" fill="${c.dark ? `#8a6a53` : `#edba9b`}"/>
<rect x="839.54" y="586.3" width="5.157" height="70" fill="${c.dark ? `#eca167` : `#e58346`}"/>
<rect x="844.547" y="586.3" width="5.157" height="70" fill="${c.dark ? `#987256` : `#ecb28f`}"/>
<rect x="849.553" y="586.3" width="5.157" height="70" fill="${c.dark ? `#263b53` : `#dee7f5`}"/>
<rect x="854.56" y="586.3" width="5.157" height="70" fill="${c.dark ? `#2d4561` : `#cfddf2`}"/>
<rect x="859.567" y="586.3" width="5.157" height="70" fill="${c.dark ? `#1f3144` : `#edf2f8`}"/>
<rect x="864.573" y="586.3" width="5.157" height="70" fill="${c.dark ? `#6e5a4d` : `#efcab3`}"/>
<rect x="869.58" y="586.3" width="5.157" height="70" fill="${c.dark ? `#896952` : `#edbb9c`}"/>
<rect x="874.587" y="586.3" width="5.157" height="70" fill="${c.dark ? `#9b7356` : `#ecb18d`}"/>
<rect x="879.593" y="586.3" width="5.157" height="70" fill="${c.dark ? `#5c5049` : `#f0d4c3`}"/>
<rect x="884.6" y="586.3" width="5.157" height="70" fill="${c.dark ? `#5f524a` : `#f0d2c0`}"/>
<rect x="889.607" y="586.3" width="5.157" height="70" fill="${c.dark ? `#946f55` : `#ecb593`}"/>
<rect x="894.613" y="586.3" width="5.157" height="70" fill="${c.dark ? `#22354a` : `#e7eef7`}"/>
<rect x="899.62" y="586.3" width="5.157" height="70" fill="${c.dark ? `#3f4043` : `#f2e4dc`}"/>
<rect x="904.627" y="586.3" width="5.157" height="70" fill="${c.dark ? `#755e4e` : `#eec6ad`}"/>
<rect x="909.633" y="586.3" width="5.157" height="70" fill="${c.dark ? `#203346` : `#ebf1f8`}"/>
<rect x="914.64" y="586.3" width="5.157" height="70" fill="${c.dark ? `#23364c` : `#e5edf6`}"/>
<rect x="919.647" y="586.3" width="5.157" height="70" fill="${c.dark ? `#2e4764` : `#cddbf1`}"/>
<rect x="924.653" y="586.3" width="5.157" height="70" fill="${c.dark ? `#1f3144` : `#edf2f8`}"/>
<rect x="929.66" y="586.3" width="5.157" height="70" fill="${c.dark ? `#1e2f41` : `#f0f4f9`}"/>
<rect x="934.667" y="586.3" width="5.157" height="70" fill="${c.dark ? `#454345` : `#f2e1d6`}"/>
<rect x="939.673" y="586.3" width="5.157" height="70" fill="${c.dark ? `#866852` : `#edbc9f`}"/>
<rect x="944.68" y="586.3" width="5.157" height="70" fill="${c.dark ? `#2d4662` : `#cedcf1`}"/>
<rect x="949.687" y="586.3" width="5.157" height="70" fill="${c.dark ? `#253950` : `#e1eaf6`}"/>
<rect x="954.693" y="586.3" width="5.157" height="70" fill="${c.dark ? `#1e2f41` : `#f0f4f9`}"/>
<rect x="959.7" y="586.3" width="5.157" height="70" fill="${c.dark ? `#29405a` : `#d7e2f3`}"/>
<rect x="964.707" y="586.3" width="5.157" height="70" fill="${c.dark ? `#2c4561` : `#cfddf2`}"/>
<rect x="969.713" y="586.3" width="5.157" height="70" fill="${c.dark ? `#263b53` : `#dee7f5`}"/>
<rect x="974.72" y="586.3" width="5.157" height="70" fill="${c.dark ? `#253a50` : `#e1e9f5`}"/>
<rect x="979.727" y="586.3" width="5.157" height="70" fill="${c.dark ? `#303740` : `#f3ede8`}"/>
<rect x="984.733" y="586.3" width="5.157" height="70" fill="${c.dark ? `#23364b` : `#e6edf7`}"/>
<rect x="989.74" y="586.3" width="5.157" height="70" fill="${c.dark ? `#816551` : `#edbfa3`}"/>
<rect x="994.747" y="586.3" width="5.157" height="70" fill="${c.dark ? `#334f71` : `#c0d1ee`}"/>
<rect x="999.753" y="586.3" width="5.157" height="70" fill="${c.dark ? `#1e2d3c` : `#f5f7f9`}"/>
<rect x="1004.76" y="586.3" width="5.157" height="70" fill="${c.dark ? `#2b353f` : `#f4efed`}"/>
<rect x="1009.767" y="586.3" width="5.157" height="70" fill="${c.dark ? `#1c2d3d` : `#f4f7fa`}"/>
<rect x="1014.773" y="586.3" width="5.157" height="70" fill="${c.dark ? `#3b5b82` : `#afc5ea`}"/>
<rect x="1019.78" y="586.3" width="5.157" height="70" fill="${c.dark ? `#40638e` : `#a2bce7`}"/>
<rect x="1024.787" y="586.3" width="5.157" height="70" fill="${c.dark ? `#383c42` : `#f3e8e2`}"/>
<rect x="1029.793" y="586.3" width="5.157" height="70" fill="${c.dark ? `#484545` : `#f2dfd4`}"/>
<rect x="1034.8" y="586.3" width="5.157" height="70" fill="${c.dark ? `#ac7d5a` : `#eaa77e`}"/>
<rect x="1039.807" y="586.3" width="5.157" height="70" fill="${c.dark ? `#be875e` : `#e99d6e`}"/>
<rect x="1044.813" y="586.3" width="5.157" height="70" fill="${c.dark ? `#4e4846` : `#f1dcce`}"/>
<rect x="1049.82" y="586.3" width="5.157" height="70" fill="${c.dark ? `#323941` : `#f3ebe7`}"/>
<rect x="1054.827" y="586.3" width="5.157" height="70" fill="${c.dark ? `#8f6d54` : `#ecb796`}"/>
<rect x="1059.833" y="586.3" width="5.157" height="70" fill="${c.dark ? `#4b4646` : `#f1ded1`}"/>
<rect x="1064.84" y="586.3" width="5.157" height="70" fill="${c.dark ? `#856752` : `#edbd9f`}"/>
<rect x="1069.847" y="586.3" width="5.157" height="70" fill="${c.dark ? `#745e4e` : `#eec6ae`}"/>
<rect x="1074.853" y="586.3" width="5.157" height="70" fill="${c.dark ? `#323941` : `#f3ebe7`}"/>
<rect x="1079.86" y="586.3" width="5.157" height="70" fill="${c.dark ? `#484545` : `#f2dfd4`}"/>
<rect x="1084.867" y="586.3" width="5.157" height="70" fill="${c.dark ? `#24394f` : `#e2eaf6`}"/>
<rect x="1089.873" y="586.3" width="5.157" height="70" fill="${c.dark ? `#2c353f` : `#f4efed`}"/>
<rect x="1094.88" y="586.3" width="5.157" height="70" fill="${c.dark ? `#806551` : `#edbfa3`}"/>
<rect x="1099.887" y="586.3" width="5.157" height="70" fill="${c.dark ? `#514a47` : `#f1dacc`}"/>
<rect x="1104.893" y="586.3" width="5.157" height="70" fill="${c.dark ? `#69574c` : `#efcdb8`}"/>
<rect x="1109.9" y="586.3" width="5.157" height="70" fill="${c.dark ? `#5c5049` : `#f0d4c3`}"/>
<rect x="1114.907" y="586.3" width="5.157" height="70" fill="${c.dark ? `#584e48` : `#f0d6c6`}"/>
<rect x="1119.913" y="586.3" width="5.157" height="70" fill="${c.dark ? `#446998` : `#99b5e5`}"/>
<rect x="1124.92" y="586.3" width="5.157" height="70" fill="${c.dark ? `#22303d` : `#f5f4f4`}"/>
<rect x="1129.927" y="586.3" width="5.157" height="70" fill="${c.dark ? `#78604f` : `#eec4ab`}"/>
<rect x="1134.933" y="586.3" width="5.157" height="70" fill="${c.dark ? `#7f6450` : `#eec0a5`}"/>
<rect x="1139.94" y="586.3" width="5.157" height="70" fill="${c.dark ? `#3d3f43` : `#f3e5dd`}"/>
<rect x="1144.947" y="586.3" width="5.157" height="70" fill="${c.dark ? `#3c5d85` : `#abc3e9`}"/>
<rect x="1149.953" y="586.3" width="5.157" height="70" fill="${c.dark ? `#4e78ae` : `#82a5e0`}"/>
<rect x="1154.96" y="586.3" width="5.157" height="70" fill="${c.dark ? `#936f55` : `#ecb593`}"/>
<rect x="1159.967" y="586.3" width="5.157" height="70" fill="${c.dark ? `#8e6c54` : `#ecb898`}"/>
<rect x="1164.973" y="586.3" width="5.157" height="70" fill="${c.dark ? `#3e3f43` : `#f2e5dc`}"/>
<rect x="1169.98" y="586.3" width="5.157" height="70" fill="${c.dark ? `#4d76ab` : `#85a7e1`}"/>
<rect x="1174.987" y="586.3" width="5.157" height="70" fill="${c.dark ? `#273d55` : `#dbe5f4`}"/>
<rect x="1179.993" y="586.3" width="5.157" height="70" fill="${c.dark ? `#3c3e43` : `#f3e6df`}"/>
<text x="312" y="703.986" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">候选 05</text>
<rect x="434" y="664.1" width="5.157" height="70" fill="${c.dark ? `#203246` : `#ebf1f8`}"/>
<rect x="439.007" y="664.1" width="5.157" height="70" fill="${c.dark ? `#2c4460` : `#d1def2`}"/>
<rect x="444.013" y="664.1" width="5.157" height="70" fill="${c.dark ? `#2b353f` : `#f4efed`}"/>
<rect x="449.02" y="664.1" width="5.157" height="70" fill="${c.dark ? `#2d353f` : `#f4efec`}"/>
<rect x="454.027" y="664.1" width="5.157" height="70" fill="${c.dark ? `#2d3640` : `#f4eeeb`}"/>
<rect x="459.033" y="664.1" width="5.157" height="70" fill="${c.dark ? `#253950` : `#e1e9f5`}"/>
<rect x="464.04" y="664.1" width="5.157" height="70" fill="${c.dark ? `#896952` : `#edbb9c`}"/>
<rect x="469.047" y="664.1" width="5.157" height="70" fill="${c.dark ? `#213448` : `#e9eff7`}"/>
<rect x="474.053" y="664.1" width="5.157" height="70" fill="${c.dark ? `#24384d` : `#e4ebf6`}"/>
<rect x="479.06" y="664.1" width="5.157" height="70" fill="${c.dark ? `#2d4663` : `#cedcf1`}"/>
<rect x="484.067" y="664.1" width="5.157" height="70" fill="${c.dark ? `#594f49` : `#f0d5c5`}"/>
<rect x="489.073" y="664.1" width="5.157" height="70" fill="${c.dark ? `#5785c1` : `#6f97dc`}"/>
<rect x="494.08" y="664.1" width="5.157" height="70" fill="${c.dark ? `#534b47` : `#f1d9ca`}"/>
<rect x="499.087" y="664.1" width="5.157" height="70" fill="${c.dark ? `#735d4e` : `#eec7af`}"/>
<rect x="504.093" y="664.1" width="5.157" height="70" fill="${c.dark ? `#28333f` : `#f4f1ef`}"/>
<rect x="509.1" y="664.1" width="5.157" height="70" fill="${c.dark ? `#2d3640` : `#f4eeeb`}"/>
<rect x="514.107" y="664.1" width="5.157" height="70" fill="${c.dark ? `#8e6c54` : `#ecb898`}"/>
<rect x="519.113" y="664.1" width="5.157" height="70" fill="${c.dark ? `#23364b` : `#e5edf7`}"/>
<rect x="524.12" y="664.1" width="5.157" height="70" fill="${c.dark ? `#2c4460` : `#d1def2`}"/>
<rect x="529.127" y="664.1" width="5.157" height="70" fill="${c.dark ? `#414144` : `#f2e3da`}"/>
<rect x="534.133" y="664.1" width="5.157" height="70" fill="${c.dark ? `#393c42` : `#f3e8e1`}"/>
<rect x="539.14" y="664.1" width="5.157" height="70" fill="${c.dark ? `#323841` : `#f3ece7`}"/>
<rect x="544.147" y="664.1" width="5.157" height="70" fill="${c.dark ? `#4c4746` : `#f1ddd0`}"/>
<rect x="549.153" y="664.1" width="5.157" height="70" fill="${c.dark ? `#554c48` : `#f1d8c9`}"/>
<rect x="554.16" y="664.1" width="5.157" height="70" fill="${c.dark ? `#365376` : `#baceed`}"/>
<rect x="559.167" y="664.1" width="5.157" height="70" fill="${c.dark ? `#a47958` : `#ebab84`}"/>
<rect x="564.173" y="664.1" width="5.157" height="70" fill="${c.dark ? `#b3815b` : `#eaa378`}"/>
<rect x="569.18" y="664.1" width="5.157" height="70" fill="${c.dark ? `#a77a59` : `#ebaa82`}"/>
<rect x="574.187" y="664.1" width="5.157" height="70" fill="${c.dark ? `#8a6a53` : `#edba9b`}"/>
<rect x="579.193" y="664.1" width="5.157" height="70" fill="${c.dark ? `#584e48` : `#f1d6c6`}"/>
<rect x="584.2" y="664.1" width="5.157" height="70" fill="${c.dark ? `#3b3e42` : `#f3e6df`}"/>
<rect x="589.207" y="664.1" width="5.157" height="70" fill="${c.dark ? `#554c48` : `#f1d8c9`}"/>
<rect x="594.213" y="664.1" width="5.157" height="70" fill="${c.dark ? `#78604f` : `#eec4aa`}"/>
<rect x="599.22" y="664.1" width="5.157" height="70" fill="${c.dark ? `#3e3f43` : `#f2e5dd`}"/>
<rect x="604.227" y="664.1" width="5.157" height="70" fill="${c.dark ? `#8f6d54` : `#ecb796`}"/>
<rect x="609.233" y="664.1" width="5.157" height="70" fill="${c.dark ? `#304a69` : `#c8d8f0`}"/>
<rect x="614.24" y="664.1" width="5.157" height="70" fill="${c.dark ? `#584e49` : `#f0d6c6`}"/>
<rect x="619.247" y="664.1" width="5.157" height="70" fill="${c.dark ? `#2e3640` : `#f4eeea`}"/>
<rect x="624.253" y="664.1" width="5.157" height="70" fill="${c.dark ? `#213448` : `#e9eff7`}"/>
<rect x="629.26" y="664.1" width="5.157" height="70" fill="${c.dark ? `#755e4e` : `#eec6ad`}"/>
<rect x="634.267" y="664.1" width="5.157" height="70" fill="${c.dark ? `#564c48` : `#f1d8c8`}"/>
<rect x="639.273" y="664.1" width="5.157" height="70" fill="${c.dark ? `#3a3d42` : `#f3e7e0`}"/>
<rect x="644.28" y="664.1" width="5.157" height="70" fill="${c.dark ? `#5c5049` : `#f0d4c3`}"/>
<rect x="649.287" y="664.1" width="5.157" height="70" fill="${c.dark ? `#22354a` : `#e7eef7`}"/>
<rect x="654.293" y="664.1" width="5.157" height="70" fill="${c.dark ? `#313840` : `#f3ece8`}"/>
<rect x="659.3" y="664.1" width="5.157" height="70" fill="${c.dark ? `#363b41` : `#f3e9e3`}"/>
<rect x="664.307" y="664.1" width="5.157" height="70" fill="${c.dark ? `#977155` : `#ecb390`}"/>
<rect x="669.313" y="664.1" width="5.157" height="70" fill="${c.dark ? `#26323e` : `#f4f2f1`}"/>
<rect x="674.32" y="664.1" width="5.157" height="70" fill="${c.dark ? `#345072` : `#bfd1ee`}"/>
<rect x="679.327" y="664.1" width="5.157" height="70" fill="${c.dark ? `#3f618b` : `#a6bfe8`}"/>
<rect x="684.333" y="664.1" width="5.157" height="70" fill="${c.dark ? `#2e4866` : `#cbdaf1`}"/>
<rect x="689.34" y="664.1" width="5.157" height="70" fill="${c.dark ? `#1d2e3f` : `#f2f6f9`}"/>
<rect x="694.347" y="664.1" width="5.157" height="70" fill="${c.dark ? `#365376` : `#bbceed`}"/>
<rect x="699.353" y="664.1" width="5.157" height="70" fill="${c.dark ? `#203144` : `#edf2f8`}"/>
<rect x="704.36" y="664.1" width="5.157" height="70" fill="${c.dark ? `#1f3144` : `#edf2f8`}"/>
<rect x="709.367" y="664.1" width="5.157" height="70" fill="${c.dark ? `#1d2e3f` : `#f2f6f9`}"/>
<rect x="714.373" y="664.1" width="5.157" height="70" fill="${c.dark ? `#2f4866` : `#cbd9f0`}"/>
<rect x="719.38" y="664.1" width="5.157" height="70" fill="${c.dark ? `#2f4967` : `#c9d8f0`}"/>
<rect x="724.387" y="664.1" width="5.157" height="70" fill="${c.dark ? `#283e57` : `#dae4f4`}"/>
<rect x="729.393" y="664.1" width="5.157" height="70" fill="${c.dark ? `#7e6350` : `#eec1a5`}"/>
<rect x="734.4" y="664.1" width="5.157" height="70" fill="${c.dark ? `#24313e` : `#f4f3f3`}"/>
<rect x="739.407" y="664.1" width="5.157" height="70" fill="${c.dark ? `#846752` : `#edbda0`}"/>
<rect x="744.413" y="664.1" width="5.157" height="70" fill="${c.dark ? `#4a4645` : `#f2ded3`}"/>
<rect x="749.42" y="664.1" width="5.157" height="70" fill="${c.dark ? `#494545` : `#f2dfd3`}"/>
<rect x="754.427" y="664.1" width="5.157" height="70" fill="${c.dark ? `#313840` : `#f3ece8`}"/>
<rect x="759.433" y="664.1" width="5.157" height="70" fill="${c.dark ? `#4e4846` : `#f1dccf`}"/>
<rect x="764.44" y="664.1" width="5.157" height="70" fill="${c.dark ? `#9d7557` : `#ebaf8a`}"/>
<rect x="769.447" y="664.1" width="5.157" height="70" fill="${c.dark ? `#4b4746` : `#f1ddd1`}"/>
<rect x="774.453" y="664.1" width="5.157" height="70" fill="${c.dark ? `#6f5b4d` : `#efc9b2`}"/>
<rect x="779.46" y="664.1" width="5.157" height="70" fill="${c.dark ? `#725d4e` : `#efc7b0`}"/>
<rect x="784.467" y="664.1" width="5.157" height="70" fill="${c.orange}"/>
<rect x="789.473" y="664.1" width="5.157" height="70" fill="${c.orange}"/>
<rect x="794.48" y="664.1" width="5.157" height="70" fill="${c.dark ? `#c0895e` : `#e99b6c`}"/>
<rect x="799.487" y="664.1" width="5.157" height="70" fill="${c.orange}"/>
<rect x="804.493" y="664.1" width="5.157" height="70" fill="${c.orange}"/>
<rect x="809.5" y="664.1" width="5.157" height="70" fill="${c.dark ? `#283e57` : `#dae5f4`}"/>
<rect x="814.507" y="664.1" width="5.157" height="70" fill="${c.dark ? `#383c42` : `#f3e8e2`}"/>
<rect x="819.513" y="664.1" width="5.157" height="70" fill="${c.dark ? `#a57958` : `#ebab84`}"/>
<rect x="824.52" y="664.1" width="5.157" height="70" fill="${c.dark ? `#303740` : `#f3ede9`}"/>
<rect x="829.527" y="664.1" width="5.157" height="70" fill="${c.dark ? `#79614f` : `#eec3a9`}"/>
<rect x="834.533" y="664.1" width="5.157" height="70" fill="${c.dark ? `#936f55` : `#ecb593`}"/>
<rect x="839.54" y="664.1" width="5.157" height="70" fill="${c.dark ? `#df9a64` : `#e68a52`}"/>
<rect x="844.547" y="664.1" width="5.157" height="70" fill="${c.dark ? `#b6835c` : `#e9a175`}"/>
<rect x="849.553" y="664.1" width="5.157" height="70" fill="${c.dark ? `#273c54` : `#dde6f5`}"/>
<rect x="854.56" y="664.1" width="5.157" height="70" fill="${c.dark ? `#2b435f` : `#d2def2`}"/>
<rect x="859.567" y="664.1" width="5.157" height="70" fill="${c.dark ? `#4d4846` : `#f1dcd0`}"/>
<rect x="864.573" y="664.1" width="5.157" height="70" fill="${c.dark ? `#2d3640` : `#f4eeeb`}"/>
<rect x="869.58" y="664.1" width="5.157" height="70" fill="${c.dark ? `#484545` : `#f2dfd4`}"/>
<rect x="874.587" y="664.1" width="5.157" height="70" fill="${c.dark ? `#836651` : `#edbea1`}"/>
<rect x="879.593" y="664.1" width="5.157" height="70" fill="${c.dark ? `#2f3740` : `#f4edea`}"/>
<rect x="884.6" y="664.1" width="5.157" height="70" fill="${c.dark ? `#424144` : `#f2e3d9`}"/>
<rect x="889.607" y="664.1" width="5.157" height="70" fill="${c.dark ? `#1f2d3d` : `#f5f7f8`}"/>
<rect x="894.613" y="664.1" width="5.157" height="70" fill="${c.dark ? `#345072` : `#bfd1ee`}"/>
<rect x="899.62" y="664.1" width="5.157" height="70" fill="${c.dark ? `#3d3e43` : `#f3e6de`}"/>
<rect x="904.627" y="664.1" width="5.157" height="70" fill="${c.dark ? `#213447` : `#eaf0f7`}"/>
<rect x="909.633" y="664.1" width="5.157" height="70" fill="${c.dark ? `#484545` : `#f2dfd4`}"/>
<rect x="914.64" y="664.1" width="5.157" height="70" fill="${c.dark ? `#1d2d3e` : `#f3f7fa`}"/>
<rect x="919.647" y="664.1" width="5.157" height="70" fill="${c.dark ? `#365376` : `#bbceed`}"/>
<rect x="924.653" y="664.1" width="5.157" height="70" fill="${c.dark ? `#2b435e` : `#d3dff2`}"/>
<rect x="929.66" y="664.1" width="5.157" height="70" fill="${c.dark ? `#4a4645` : `#f2ded3`}"/>
<rect x="934.667" y="664.1" width="5.157" height="70" fill="${c.dark ? `#424244` : `#f2e2d9`}"/>
<rect x="939.673" y="664.1" width="5.157" height="70" fill="${c.dark ? `#303740` : `#f4ede9`}"/>
<rect x="944.68" y="664.1" width="5.157" height="70" fill="${c.dark ? `#24384e` : `#e2ebf6`}"/>
<rect x="949.687" y="664.1" width="5.157" height="70" fill="${c.dark ? `#62544b` : `#f0d0bd`}"/>
<rect x="954.693" y="664.1" width="5.157" height="70" fill="${c.dark ? `#2e4866` : `#cbd9f1`}"/>
<rect x="959.7" y="664.1" width="5.157" height="70" fill="${c.dark ? `#314c6b` : `#c5d5ef`}"/>
<rect x="964.707" y="664.1" width="5.157" height="70" fill="${c.dark ? `#3f618b` : `#a6bfe8`}"/>
<rect x="969.713" y="664.1" width="5.157" height="70" fill="${c.dark ? `#1e2f41` : `#f0f5f9`}"/>
<rect x="974.72" y="664.1" width="5.157" height="70" fill="${c.dark ? `#24384e` : `#e3ebf6`}"/>
<rect x="979.727" y="664.1" width="5.157" height="70" fill="${c.dark ? `#4e4846` : `#f1dccf`}"/>
<rect x="984.733" y="664.1" width="5.157" height="70" fill="${c.dark ? `#444344` : `#f2e1d7`}"/>
<rect x="989.74" y="664.1" width="5.157" height="70" fill="${c.dark ? `#7e6350` : `#eec1a5`}"/>
<rect x="994.747" y="664.1" width="5.157" height="70" fill="${c.dark ? `#504947` : `#f1dbcd`}"/>
<rect x="999.753" y="664.1" width="5.157" height="70" fill="${c.dark ? `#393c42` : `#f3e8e1`}"/>
<rect x="1004.76" y="664.1" width="5.157" height="70" fill="${c.dark ? `#957055` : `#ecb491`}"/>
<rect x="1009.767" y="664.1" width="5.157" height="70" fill="${c.dark ? `#534b47` : `#f1d9cb`}"/>
<rect x="1014.773" y="664.1" width="5.157" height="70" fill="${c.dark ? `#1f3143` : `#eef3f8`}"/>
<rect x="1019.78" y="664.1" width="5.157" height="70" fill="${c.dark ? `#22354a` : `#e7eef7`}"/>
<rect x="1024.787" y="664.1" width="5.157" height="70" fill="${c.dark ? `#5e514a` : `#f0d3c1`}"/>
<rect x="1029.793" y="664.1" width="5.157" height="70" fill="${c.dark ? `#987256` : `#ecb28f`}"/>
<rect x="1034.8" y="664.1" width="5.157" height="70" fill="${c.dark ? `#a17758` : `#ebad87`}"/>
<rect x="1039.807" y="664.1" width="5.157" height="70" fill="${c.dark ? `#b1805b` : `#eaa47a`}"/>
<rect x="1044.813" y="664.1" width="5.157" height="70" fill="${c.dark ? `#876852` : `#edbc9e`}"/>
<rect x="1049.82" y="664.1" width="5.157" height="70" fill="${c.dark ? `#22354a` : `#e7eef7`}"/>
<rect x="1054.827" y="664.1" width="5.157" height="70" fill="${c.dark ? `#d29262` : `#e7925d`}"/>
<rect x="1059.833" y="664.1" width="5.157" height="70" fill="${c.dark ? `#6c594d` : `#efcbb5`}"/>
<rect x="1064.84" y="664.1" width="5.157" height="70" fill="${c.dark ? `#8f6d54` : `#ecb797`}"/>
<rect x="1069.847" y="664.1" width="5.157" height="70" fill="${c.dark ? `#b6835c` : `#e9a175`}"/>
<rect x="1074.853" y="664.1" width="5.157" height="70" fill="${c.dark ? `#584e48` : `#f0d6c6`}"/>
<rect x="1079.86" y="664.1" width="5.157" height="70" fill="${c.dark ? `#67564c` : `#efceb9`}"/>
<rect x="1084.867" y="664.1" width="5.157" height="70" fill="${c.dark ? `#25313e` : `#f4f3f3`}"/>
<rect x="1089.873" y="664.1" width="5.157" height="70" fill="${c.dark ? `#4d4746` : `#f1ddd0`}"/>
<rect x="1094.88" y="664.1" width="5.157" height="70" fill="${c.dark ? `#404043` : `#f2e4db`}"/>
<rect x="1099.887" y="664.1" width="5.157" height="70" fill="${c.dark ? `#5c5049` : `#f0d4c3`}"/>
<rect x="1104.893" y="664.1" width="5.157" height="70" fill="${c.dark ? `#1d2e3f` : `#f2f6f9`}"/>
<rect x="1109.9" y="664.1" width="5.157" height="70" fill="${c.dark ? `#3a597f` : `#b2c7eb`}"/>
<rect x="1114.907" y="664.1" width="5.157" height="70" fill="${c.dark ? `#223549` : `#e8eef7`}"/>
<rect x="1119.913" y="664.1" width="5.157" height="70" fill="${c.dark ? `#5988c6` : `#6b94db`}"/>
<rect x="1124.92" y="664.1" width="5.157" height="70" fill="${c.dark ? `#2b435f` : `#d2dff2`}"/>
<rect x="1129.927" y="664.1" width="5.157" height="70" fill="${c.dark ? `#273d55` : `#dce6f4`}"/>
<rect x="1134.933" y="664.1" width="5.157" height="70" fill="${c.dark ? `#997256` : `#ecb28e`}"/>
<rect x="1139.94" y="664.1" width="5.157" height="70" fill="${c.dark ? `#304a69` : `#c8d7f0`}"/>
<rect x="1144.947" y="664.1" width="5.157" height="70" fill="${c.dark ? `#4d76ac` : `#85a7e1`}"/>
<rect x="1149.953" y="664.1" width="5.157" height="70" fill="${c.dark ? `#466b9b` : `#96b3e5`}"/>
<rect x="1154.96" y="664.1" width="5.157" height="70" fill="${c.dark ? `#544c48` : `#f1d8c9`}"/>
<rect x="1159.967" y="664.1" width="5.157" height="70" fill="${c.dark ? `#8c6b53` : `#edb999`}"/>
<rect x="1164.973" y="664.1" width="5.157" height="70" fill="${c.dark ? `#3d3e43` : `#f3e6de`}"/>
<rect x="1169.98" y="664.1" width="5.157" height="70" fill="${c.dark ? `#3f608a` : `#a6bfe8`}"/>
<rect x="1174.987" y="664.1" width="5.157" height="70" fill="${c.dark ? `#2f3740` : `#f4ede9`}"/>
<rect x="1179.993" y="664.1" width="5.157" height="70" fill="${c.dark ? `#2e3640` : `#f4eeeb`}"/>
<rect x="781.467" y="346" width="31.033" height="395" rx="4" fill="none" stroke="${c.ink}" stroke-width="1.8"/>
<text x="434" y="764.537" text-anchor="middle" font-size="13" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">0.0</text>
<text x="522.353" y="764.537" text-anchor="middle" font-size="13" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">0.1</text>
<text x="610.706" y="764.537" text-anchor="middle" font-size="13" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">0.2</text>
<text x="699.059" y="764.537" text-anchor="middle" font-size="13" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">0.3</text>
<text x="787.412" y="764.537" text-anchor="middle" font-size="13" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">0.4</text>
<text x="875.765" y="764.537" text-anchor="middle" font-size="13" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">0.5</text>
<text x="964.118" y="764.537" text-anchor="middle" font-size="13" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">0.6</text>
<text x="1052.471" y="764.537" text-anchor="middle" font-size="13" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">0.7</text>
<text x="1140.824" y="764.537" text-anchor="middle" font-size="13" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">0.8</text>
<text x="809.5" y="794.886" text-anchor="middle" font-size="14" font-weight="540" fill="${c.body}">qz  (Å⁻¹)</text>
<defs><linearGradient id="xf-resmap-3" gradientUnits="userSpaceOnUse" x1="494" x2="954" y1="851" y2="851">
<stop offset="0" stop-color="${c.blue}"/>
<stop offset="0.5" stop-color="${c.soft}"/>
<stop offset="1" stop-color="${c.orange}"/>
</linearGradient></defs>
<rect x="494" y="851" width="460" height="12" rx="5" fill="url(#xf-resmap-3)"/>
<text x="474" y="861.537" text-anchor="end" font-size="13" font-weight="500" fill="${c.body}">−2.35</text>
<text x="974" y="861.537" text-anchor="start" font-size="13" font-weight="500" fill="${c.body}">+2.35</text>
<text x="724" y="886.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">0</text>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">共同失配</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<rect x="1273" y="151" width="304" height="62" rx="9" fill="${c.tint}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1289" y="177.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 01</text>
<text x="1289" y="198.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">已采用</text>
<text x="1555" y="185.537" text-anchor="end" font-size="13" font-weight="480" font-family="Menlo, Consolas, monospace" fill="${c.body}">ΔJ  0.0000</text>
<rect x="1273" y="226" width="304" height="62" rx="9" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1289" y="252.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 02</text>
<text x="1289" y="273.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">有效</text>
<text x="1555" y="260.537" text-anchor="end" font-size="13" font-weight="480" font-family="Menlo, Consolas, monospace" fill="${c.body}">ΔJ  0.0021</text>
<rect x="1273" y="301" width="304" height="62" rx="9" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1289" y="327.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 03</text>
<text x="1289" y="348.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">有效</text>
<text x="1555" y="335.537" text-anchor="end" font-size="13" font-weight="480" font-family="Menlo, Consolas, monospace" fill="${c.body}">ΔJ  0.0073</text>
<rect x="1273" y="376" width="304" height="62" rx="9" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1289" y="402.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 04</text>
<text x="1289" y="423.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">已归档</text>
<text x="1555" y="410.537" text-anchor="end" font-size="13" font-weight="480" font-family="Menlo, Consolas, monospace" fill="${c.body}">ΔJ  0.0802</text>
<rect x="1273" y="451" width="304" height="62" rx="9" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1289" y="477.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 05</text>
<text x="1289" y="498.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">已归档</text>
<text x="1555" y="485.537" text-anchor="end" font-size="13" font-weight="480" font-family="Menlo, Consolas, monospace" fill="${c.body}">ΔJ  0.1297</text>
<path d="M1251 560L1599 560" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="info">
${c.dark ? `<rect x="1273" y="598" width="304" height="78" rx="8" fill="#72aeff" fill-opacity="0.13"/>` : `<rect x="1273" y="598" width="304" height="78" rx="8" fill="#316ace" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(1284.5 610.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.blue}" stroke-width="2"/>
<text x="1312" y="630.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">多个候选在 qz ≈ 0.41 Å⁻¹ 附近</text>
<text x="1312" y="652.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">有同向偏差，请检查原始数据。</text>
</g>
<g data-name="action · 查看候选比较">
<g data-name="btn · 查看候选比较">
<rect x="1273" y="892" width="304" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-chart" transform="translate(1369.5 902.5) scale(0.708)" d="M3 4v16h18 M6 15l5-6 4 3 6-8" fill="none" stroke="${c.primary}" stroke-width="2"/>
<text x="1437" y="915.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">查看候选比较</text>
</g>
</g>
`;

// 参数热图
sheets["parmap"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-3}}
${c.dark ? `` : `<rect x="273" y="90" width="958" height="860" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="860" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="860" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="131.631" text-anchor="start" font-size="19" font-weight="620" fill="${c.ink}">参数热图</text>
<text x="1204" y="129.886" text-anchor="end" font-size="14" font-weight="490" fill="${c.mute}">mo-si-periodic   /   候选解 01</text>
<path d="M274 161L1230 161" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="tabs">
<rect x="299" y="185" width="907" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<text x="358.312" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">对数 R</text>
<text x="470.938" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">原始强度</text>
<text x="583.562" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">qz⁴ · R</text>
<text x="696.188" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">加权残差</text>
<text x="808.812" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">候选比较</text>
<text x="921.438" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">残差热图</text>
<rect x="977.75" y="188" width="112.625" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1034.062" y="205.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">参数热图</text>
<text x="1146.688" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">批量趋势</text>
</g>
<text x="300" y="274.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">按候选比较参数位置</text>
<text x="1033" y="273.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">示意数据   /   5 个候选</text>
<text x="312" y="392.786" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">候选 01</text>
<path data-name="icon-check" transform="translate(392 379.9) scale(0.667)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<rect x="436" y="352.9" width="103.286" height="70" rx="6" fill="${c.dark ? `#2b5b61` : `#b5d8d7`}"/>
<text x="487.643" y="393.135" text-anchor="middle" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.26</text>
<rect x="543.286" y="352.9" width="103.286" height="70" rx="6" fill="${c.dark ? `#4bbdaf` : `#2f938d`}"/>
<text x="594.929" y="393.135" text-anchor="middle" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.base}">0.81</text>
<rect x="650.571" y="352.9" width="103.286" height="70" rx="6" fill="${c.dark ? `#347676` : `#90c5c2`}"/>
<text x="702.214" y="393.135" text-anchor="middle" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.41</text>
<rect x="757.857" y="352.9" width="103.286" height="70" rx="6" fill="${c.dark ? `#3f9992` : `#60aca8`}"/>
<text x="809.5" y="393.135" text-anchor="middle" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.dark ? `#162330` : `#132c3c`}">0.61</text>
<rect x="865.143" y="352.9" width="103.286" height="70" rx="6" fill="${c.dark ? `#377f7e` : `#84bebc`}"/>
<text x="916.786" y="393.135" text-anchor="middle" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.46</text>
<rect x="972.429" y="352.9" width="103.286" height="70" rx="6" fill="${c.dark ? `#327072` : `#97c8c6`}"/>
<text x="1024.071" y="393.135" text-anchor="middle" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.38</text>
<rect x="1079.714" y="352.9" width="103.286" height="70" rx="6" fill="${c.dark ? `#46aea3` : `#439d98`}"/>
<text x="1131.357" y="393.135" text-anchor="middle" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.base}">0.73</text>
<text x="312" y="470.586" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">候选 02</text>
<rect x="436" y="430.7" width="103.286" height="70" rx="6" fill="${c.dark ? `#327072` : `#98c9c7`}"/>
<text x="487.643" y="470.935" text-anchor="middle" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.38</text>
<rect x="543.286" y="430.7" width="103.286" height="70" rx="6" fill="${c.dark ? `#42a199` : `#55a7a2`}"/>
<text x="594.929" y="470.935" text-anchor="middle" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.dark ? `#162330` : `#132c3c`}">0.65</text>
<rect x="650.571" y="430.7" width="103.286" height="70" rx="6" fill="${c.dark ? `#2f676b` : `#a4cfce`}"/>
<text x="702.214" y="470.935" text-anchor="middle" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.33</text>
<rect x="757.857" y="430.7" width="103.286" height="70" rx="6" fill="${c.dark ? `#4cc0b1` : `#2b918b`}"/>
<text x="809.5" y="470.935" text-anchor="middle" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.base}">0.83</text>
<rect x="865.143" y="430.7" width="103.286" height="70" rx="6" fill="${c.dark ? `#46ada3` : `#449e98`}"/>
<text x="916.786" y="470.935" text-anchor="middle" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.base}">0.72</text>
<rect x="972.429" y="430.7" width="103.286" height="70" rx="6" fill="${c.dark ? `#367b7b` : `#89c1bf`}"/>
<text x="1024.071" y="470.935" text-anchor="middle" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.44</text>
<rect x="1079.714" y="430.7" width="103.286" height="70" rx="6" fill="${c.dark ? `#4dc3b4` : `#268e88`}"/>
<text x="1131.357" y="470.935" text-anchor="middle" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.base}">0.85</text>
<text x="312" y="548.386" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">候选 03</text>
<rect x="436" y="508.5" width="103.286" height="70" rx="6" fill="${c.dark ? `#2f676a` : `#a5cfce`}"/>
<text x="487.643" y="548.735" text-anchor="middle" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.33</text>
<rect x="543.286" y="508.5" width="103.286" height="70" rx="6" fill="${c.dark ? `#409b94` : `#5daba6`}"/>
<text x="594.929" y="548.735" text-anchor="middle" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.dark ? `#162330` : `#132c3c`}">0.62</text>
<rect x="650.571" y="508.5" width="103.286" height="70" rx="6" fill="${c.dark ? `#326e71` : `#9acac8`}"/>
<text x="702.214" y="548.735" text-anchor="middle" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.37</text>
<rect x="757.857" y="508.5" width="103.286" height="70" rx="6" fill="${c.dark ? `#3d928d` : `#69b1ad`}"/>
<text x="809.5" y="548.735" text-anchor="middle" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.dark ? `#162330` : `#132c3c`}">0.57</text>
<rect x="865.143" y="508.5" width="103.286" height="70" rx="6" fill="${c.dark ? `#3e9690` : `#63aeaa`}"/>
<text x="916.786" y="548.735" text-anchor="middle" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.dark ? `#162330` : `#132c3c`}">0.59</text>
<rect x="972.429" y="508.5" width="103.286" height="70" rx="6" fill="${c.dark ? `#3a8885` : `#77b8b5`}"/>
<text x="1024.071" y="548.735" text-anchor="middle" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.51</text>
<rect x="1079.714" y="508.5" width="103.286" height="70" rx="6" fill="${c.dark ? `#4dc4b5` : `#248e87`}"/>
<text x="1131.357" y="548.735" text-anchor="middle" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.base}">0.85</text>
<text x="312" y="626.186" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">候选 04</text>
<rect x="436" y="586.3" width="103.286" height="70" rx="6" fill="${c.dark ? `#29545c` : `#bedcdc`}"/>
<text x="487.643" y="626.535" text-anchor="middle" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.22</text>
<rect x="543.286" y="586.3" width="103.286" height="70" rx="6" fill="${c.dark ? `#4bbdaf` : `#2e928c`}"/>
<text x="594.929" y="626.535" text-anchor="middle" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.base}">0.81</text>
<rect x="650.571" y="586.3" width="103.286" height="70" rx="6" fill="${c.dark ? `#2b5b61` : `#b4d7d6`}"/>
<text x="702.214" y="626.535" text-anchor="middle" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.26</text>
<rect x="757.857" y="586.3" width="103.286" height="70" rx="6" fill="${c.dark ? `#50cdbc` : `#198881`}"/>
<text x="809.5" y="626.535" text-anchor="middle" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.base}">0.90</text>
<rect x="865.143" y="586.3" width="103.286" height="70" rx="6" fill="${c.dark ? `#49b7aa` : `#369791`}"/>
<text x="916.786" y="626.535" text-anchor="middle" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.base}">0.78</text>
<rect x="972.429" y="586.3" width="103.286" height="70" rx="6" fill="${c.dark ? `#347778` : `#8ec3c1`}"/>
<text x="1024.071" y="626.535" text-anchor="middle" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.42</text>
<rect x="1079.714" y="586.3" width="103.286" height="70" rx="6" fill="${c.dark ? `#398683` : `#7ab9b6`}"/>
<text x="1131.357" y="626.535" text-anchor="middle" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.50</text>
<text x="312" y="703.986" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">候选 05</text>
<rect x="436" y="664.1" width="103.286" height="70" rx="6" fill="${c.dark ? `#29545b` : `#bfdcdc`}"/>
<text x="487.643" y="704.335" text-anchor="middle" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.22</text>
<rect x="543.286" y="664.1" width="103.286" height="70" rx="6" fill="${c.dark ? `#49b6aa` : `#389892`}"/>
<text x="594.929" y="704.335" text-anchor="middle" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.base}">0.77</text>
<rect x="650.571" y="664.1" width="103.286" height="70" rx="6" fill="${c.dark ? `#1f3543` : `#e9f2f3`}"/>
<text x="702.214" y="704.335" text-anchor="middle" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.05</text>
<rect x="757.857" y="664.1" width="103.286" height="70" rx="6" fill="${c.accent}"/>
<text x="809.5" y="704.335" text-anchor="middle" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.base}">1.00</text>
<rect x="865.143" y="664.1" width="103.286" height="70" rx="6" fill="${c.dark ? `#52d2c0` : `#12847d`}"/>
<text x="916.786" y="704.335" text-anchor="middle" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.base}">0.93</text>
<rect x="972.429" y="664.1" width="103.286" height="70" rx="6" fill="${c.dark ? `#316d70` : `#9ccac9`}"/>
<text x="1024.071" y="704.335" text-anchor="middle" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.36</text>
<rect x="1079.714" y="664.1" width="103.286" height="70" rx="6" fill="${c.dark ? `#4fc8b8` : `#1f8b84`}"/>
<text x="1131.357" y="704.335" text-anchor="middle" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.base}">0.87</text>
<text x="487.643" y="331.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">Mo 厚度</text>
<text x="594.929" y="331.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">Mo 密度</text>
<text x="702.214" y="331.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">Mo 粗糙度</text>
<text x="809.5" y="331.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">Si 厚度</text>
<text x="916.786" y="331.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">Si 密度</text>
<text x="1024.071" y="331.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">Si 粗糙度</text>
<text x="1131.357" y="331.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">标度</text>
<defs><linearGradient id="xf-parmap-3" gradientUnits="userSpaceOnUse" x1="494" x2="954" y1="851" y2="851">
<stop offset="0" stop-color="${c.soft}"/>
<stop offset="1" stop-color="${c.accent}"/>
</linearGradient></defs>
<rect x="494" y="851" width="460" height="12" rx="5" fill="url(#xf-parmap-3)"/>
<text x="474" y="861.537" text-anchor="end" font-size="13" font-weight="500" fill="${c.body}">下限   0</text>
<text x="974" y="861.537" text-anchor="start" font-size="13" font-weight="500" fill="${c.body}">1   上限</text>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">参数分歧</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<rect x="1273" y="151" width="304" height="62" rx="9" fill="${c.tint}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1289" y="177.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 01</text>
<text x="1289" y="198.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">已采用</text>
<text x="1555" y="185.537" text-anchor="end" font-size="13" font-weight="480" font-family="Menlo, Consolas, monospace" fill="${c.body}">ΔJ  0.0000</text>
<rect x="1273" y="226" width="304" height="62" rx="9" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1289" y="252.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 02</text>
<text x="1289" y="273.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">有效</text>
<text x="1555" y="260.537" text-anchor="end" font-size="13" font-weight="480" font-family="Menlo, Consolas, monospace" fill="${c.body}">ΔJ  0.0021</text>
<rect x="1273" y="301" width="304" height="62" rx="9" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1289" y="327.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 03</text>
<text x="1289" y="348.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">有效</text>
<text x="1555" y="335.537" text-anchor="end" font-size="13" font-weight="480" font-family="Menlo, Consolas, monospace" fill="${c.body}">ΔJ  0.0073</text>
<rect x="1273" y="376" width="304" height="62" rx="9" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1289" y="402.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 04</text>
<text x="1289" y="423.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">已归档</text>
<text x="1555" y="410.537" text-anchor="end" font-size="13" font-weight="480" font-family="Menlo, Consolas, monospace" fill="${c.body}">ΔJ  0.0802</text>
<rect x="1273" y="451" width="304" height="62" rx="9" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1289" y="477.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 05</text>
<text x="1289" y="498.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">已归档</text>
<text x="1555" y="485.537" text-anchor="end" font-size="13" font-weight="480" font-family="Menlo, Consolas, monospace" fill="${c.body}">ΔJ  0.1297</text>
<path d="M1251 560L1599 560" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="info">
${c.dark ? `<rect x="1273" y="598" width="304" height="78" rx="8" fill="#72aeff" fill-opacity="0.13"/>` : `<rect x="1273" y="598" width="304" height="78" rx="8" fill="#316ace" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(1284.5 610.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.blue}" stroke-width="2"/>
<text x="1312" y="630.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">按参数上下限归一化。</text>
<text x="1312" y="652.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">每列只比较同一个物理量。</text>
</g>
<g data-name="action · 查看候选比较">
<g data-name="btn · 查看候选比较">
<rect x="1273" y="892" width="304" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-chart" transform="translate(1369.5 902.5) scale(0.708)" d="M3 4v16h18 M6 15l5-6 4 3 6-8" fill="none" stroke="${c.primary}" stroke-width="2"/>
<text x="1437" y="915.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">查看候选比较</text>
</g>
</g>
`;

// 批量趋势
sheets["trend"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-3}}
${c.dark ? `` : `<rect x="273" y="90" width="958" height="860" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="860" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="860" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="131.631" text-anchor="start" font-size="19" font-weight="620" fill="${c.ink}">批量趋势</text>
<text x="1204" y="129.886" text-anchor="end" font-size="14" font-weight="490" fill="${c.mute}">同批点位  /  组 01</text>
<path d="M274 161L1230 161" fill="none" stroke="${c.stroke}" stroke-width="1"/>
{{common-batch-9}}
<g data-name="tabs">
<rect x="685" y="18" width="230" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="688" y="21" width="112" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="744" y="38.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">独立拟合</text>
<text x="856" y="38.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">联合拟合</text>
</g>
<g data-name="tabs">
<rect x="299" y="185" width="907" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<text x="358.312" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">对数 R</text>
<text x="470.938" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">原始强度</text>
<text x="583.562" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">qz⁴ · R</text>
<text x="696.188" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">加权残差</text>
<text x="808.812" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">候选比较</text>
<text x="921.438" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">残差热图</text>
<text x="1034.062" y="205.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">参数热图</text>
<rect x="1090.375" y="188" width="112.625" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1146.688" y="205.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">批量趋势</text>
</g>
<path d="M304 250L322 250" fill="none" stroke="${c.blue}" stroke-width="2.5"/>
<text x="330" y="254.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">Mo 厚度  ·  nm</text>
<path d="M500 250L518 250" fill="none" stroke="${c.accent}" stroke-width="2.5"/>
<text x="526" y="254.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">单周期厚度  ·  nm</text>
<g data-name="plotgrid">
<path d="M573 303L573 491" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="573" y="516.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">P01</text>
<path d="M779 303L779 491" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="779" y="516.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">P02</text>
<path d="M985 303L985 491" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="985" y="516.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">P03</text>
<path d="M367 491L1191 491" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="495.537" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">2.74</text>
<path d="M367 444L1191 444" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="448.537" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">2.77</text>
<path d="M367 397L1191 397" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="401.537" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">2.80</text>
<path d="M367 350L1191 350" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="354.537" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">2.83</text>
<path d="M367 303L1191 303" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="307.537" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">2.86</text>
<path d="M367 303L367 491" fill="none" stroke="${c.edge}" stroke-width="1"/>
<path d="M367 491L1191 491" fill="none" stroke="${c.edge}" stroke-width="1"/>
<g transform="translate(301 397)">
<g transform="rotate(-90)">
<text x="0" y="4.886" text-anchor="middle" font-size="14" font-weight="530" fill="${c.body}">Mo 厚度  (nm)</text>
</g></g>
</g>
<path d="M367 397L1191 397" fill="none" stroke="${c.subtle}" stroke-width="1" stroke-dasharray="4 4"/>
<polyline points="573 397 779 365.667 985 428.333" fill="none" stroke="${c.blue}" stroke-width="2.6"/>
<circle cx="573" cy="397" r="5" fill="${c.base}" stroke="${c.blue}" stroke-width="2"/>
<text x="573" y="379.537" text-anchor="middle" font-size="13" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.blue}">2.80</text>
<circle cx="779" cy="365.667" r="5" fill="${c.base}" stroke="${c.blue}" stroke-width="2"/>
<text x="779" y="348.204" text-anchor="middle" font-size="13" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.blue}">2.82</text>
<circle cx="985" cy="428.333" r="5" fill="${c.base}" stroke="${c.blue}" stroke-width="2"/>
<text x="985" y="410.87" text-anchor="middle" font-size="13" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.blue}">2.78</text>
<g data-name="plotgrid">
<path d="M573 578L573 766" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="573" y="791.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">P01</text>
<path d="M779 578L779 766" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="779" y="791.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">P02</text>
<path d="M985 578L985 766" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="985" y="791.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">P03</text>
<path d="M367 766L1191 766" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="770.537" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">6.94</text>
<path d="M367 719L1191 719" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="723.537" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">6.97</text>
<path d="M367 672L1191 672" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="676.537" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">7.00</text>
<path d="M367 625L1191 625" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="629.537" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">7.03</text>
<path d="M367 578L1191 578" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="582.537" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">7.06</text>
<path d="M367 578L367 766" fill="none" stroke="${c.edge}" stroke-width="1"/>
<path d="M367 766L1191 766" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="779" y="825.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">点位</text>
<g transform="translate(301 672)">
<g transform="rotate(-90)">
<text x="0" y="4.886" text-anchor="middle" font-size="14" font-weight="530" fill="${c.body}">周期  (nm)</text>
</g></g>
</g>
<path d="M367 672L1191 672" fill="none" stroke="${c.subtle}" stroke-width="1" stroke-dasharray="4 4"/>
<polyline points="573 672 779 625 985 703.333" fill="none" stroke="${c.accent}" stroke-width="2.6"/>
<circle cx="573" cy="672" r="5" fill="${c.base}" stroke="${c.accent}" stroke-width="2"/>
<text x="573" y="654.537" text-anchor="middle" font-size="13" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.accent}">7.00</text>
<circle cx="779" cy="625" r="5" fill="${c.base}" stroke="${c.accent}" stroke-width="2"/>
<text x="779" y="607.537" text-anchor="middle" font-size="13" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.accent}">7.03</text>
<circle cx="985" cy="703.333" r="5" fill="${c.base}" stroke="${c.accent}" stroke-width="2"/>
<text x="985" y="685.87" text-anchor="middle" font-size="13" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.accent}">6.98</text>
<g data-name="info">
${c.dark ? `<rect x="300" y="869" width="904" height="46" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="300" y="869" width="904" height="46" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(311.5 881.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="339" y="896.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">横轴按数据集顺序排列。趋势图用于检查点位变化，统计成员请在均匀性表中核对。</text>
</g>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">趋势设置</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<g data-name="inp · 样品组">
<text x="1273" y="174.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">样品组</text>
<rect x="1273" y="187" width="304" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1285" y="210.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">Mo / Si   ·   组 01</text>
<path data-name="icon-chev" transform="translate(1551.5 198.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="pairs">
<text x="1273" y="287.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">数据集</text>
<text x="1575" y="287.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">3</text>
<text x="1273" y="336.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">排序</text>
<text x="1575" y="336.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">项目顺序</text>
<text x="1273" y="385.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">膜层</text>
<text x="1575" y="385.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo</text>
<text x="1273" y="434.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">厚度单位</text>
<text x="1575" y="434.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">nm</text>
</g>
<path d="M1251 488L1599 488" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="info">
${c.dark ? `<rect x="1273" y="536" width="304" height="76" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="1273" y="536" width="304" height="76" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(1284.5 548.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1312" y="567.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">均匀性统计只纳入同组中</text>
<text x="1312" y="589.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">通过判定且标记为成员的点。</text>
</g>
<g data-name="action · 查看均匀性">
<g data-name="btn · 查看均匀性">
<rect x="1273" y="890" width="304" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-chart" transform="translate(1376.5 900.5) scale(0.708)" d="M3 4v16h18 M6 15l5-6 4 3 6-8" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1437" y="913.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">查看均匀性</text>
</g>
</g>
`;
