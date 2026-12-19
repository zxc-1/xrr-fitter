// 参数与约束

// 参数行菜单
sheets["param-menu"] = c => `
<g data-layer="backdrop">
{{work}}
</g>
<g data-name="menu">
<rect x="647" y="520.3" width="285" height="231.2" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="648" y="520.85" width="283" height="229.9" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="649" y="521.4" width="281" height="228.6" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="650" y="521.95" width="279" height="227.3" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="651" y="522.5" width="277" height="226" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="652" y="523.05" width="275" height="224.7" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="653" y="523.6" width="273" height="223.4" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="654" y="524.15" width="271" height="222.1" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="655" y="524.7" width="269" height="220.8" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="656" y="525.25" width="267" height="219.5" rx="15" fill="#000e20" fill-opacity="0.005"/>
<rect x="657" y="525.8" width="265" height="218.2" rx="14" fill="#000e20" fill-opacity="0.005"/>
<rect x="658" y="526.35" width="263" height="216.9" rx="13" fill="#000e20" fill-opacity="0.005"/>
<rect x="659" y="526.9" width="261" height="215.6" rx="12" fill="#000e20" fill-opacity="0.005"/>
<rect x="660" y="527.45" width="259" height="214.3" rx="11" fill="#000e20" fill-opacity="0.005"/>
<rect x="661" y="523" width="257" height="213" rx="10" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="695" y="553.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">固定参数</text>
<text x="695" y="590.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">设置范围…</text>
<rect x="667" y="607" width="245" height="33" rx="6" fill="${c.tint}"/>
<text x="695" y="627.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.accent}">编辑先验…</text>
<path d="M673 648L906 648" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="695" y="676.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">加入共享组…</text>
<text x="695" y="713.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">添加约束…</text>
</g>
`;

// 参数组菜单
sheets["group-menu"] = c => `
<g data-layer="backdrop">
{{work}}
</g>
<g data-name="menu">
<rect x="306" y="576.3" width="282" height="157.2" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="307" y="576.85" width="280" height="155.9" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="308" y="577.4" width="278" height="154.6" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="309" y="577.95" width="276" height="153.3" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="310" y="578.5" width="274" height="152" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="311" y="579.05" width="272" height="150.7" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="312" y="579.6" width="270" height="149.4" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="313" y="580.15" width="268" height="148.1" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="314" y="580.7" width="266" height="146.8" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="315" y="581.25" width="264" height="145.5" rx="15" fill="#000e20" fill-opacity="0.005"/>
<rect x="316" y="581.8" width="262" height="144.2" rx="14" fill="#000e20" fill-opacity="0.005"/>
<rect x="317" y="582.35" width="260" height="142.9" rx="13" fill="#000e20" fill-opacity="0.005"/>
<rect x="318" y="582.9" width="258" height="141.6" rx="12" fill="#000e20" fill-opacity="0.005"/>
<rect x="319" y="583.45" width="256" height="140.3" rx="11" fill="#000e20" fill-opacity="0.005"/>
<rect x="320" y="579" width="254" height="139" rx="10" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="326" y="589" width="242" height="33" rx="6" fill="${c.tint}"/>
<text x="354" y="609.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.accent}">固定本组</text>
<text x="354" y="646.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">释放本组</text>
<path d="M332 667L562 667" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="354" y="695.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">设置本组范围…</text>
</g>
`;

// 固定与范围
sheets["bounds"] = c => `
<g data-layer="backdrop">
{{work}}
</g>
<rect x="1251" y="73" width="349" height="888" fill="${c.base}"/>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">初值与界限</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<text x="1273" y="174.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">Mo   ·   密度</text>
<text x="1273" y="201.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">当前层   /   质量密度</text>
<g data-name="inp · 初值">
<text x="1273" y="260.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">初值</text>
<rect x="1273" y="273" width="304" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1285" y="296.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">9.869</text>
<text x="1565" y="296.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">g/cm³</text>
</g>
<g data-name="inp · 下限">
<text x="1273" y="353.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">下限</text>
<rect x="1273" y="366" width="304" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1285" y="389.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">5.140</text>
<text x="1565" y="389.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">g/cm³</text>
</g>
<g data-name="inp · 上限">
<text x="1273" y="446.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">上限</text>
<rect x="1273" y="459" width="304" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1285" y="482.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">11.308</text>
<text x="1565" y="482.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">g/cm³</text>
</g>
<rect x="1270" y="363" width="310" height="44" rx="9" fill="none" stroke="${c.accent}" stroke-opacity="0.25" stroke-width="3"/>
<rect x="1273" y="366" width="304" height="38" rx="7" fill="none" stroke="${c.accent}" stroke-width="1.5"/>
<g data-name="slider">
<rect x="1278" y="544" width="291" height="4" rx="2" fill="${c.stroke}"/>
<rect x="1278" y="544" width="223.197" height="4" rx="2" fill="${c.accent}"/>
<circle cx="1501.197" cy="546" r="6" fill="${c.base}" stroke="${c.accent}" stroke-width="2.1"/>
</g>
<text x="1273" y="615.235" text-anchor="start" font-size="15" font-weight="570" fill="${c.ink}">固定此参数</text>
<g data-name="switch">
<rect x="1544" y="601" width="32" height="18" rx="9" fill="${c.accent}"/>
<circle cx="1567" cy="610" r="6.8" fill="${c.base}"/>
</g>
<g data-name="info">
${c.dark ? `<rect x="1273" y="658" width="304" height="76" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="1273" y="658" width="304" height="76" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(1284.5 670.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1312" y="689.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">拟合过程中密度保持为初值。</text>
<text x="1312" y="711.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">释放后继续使用当前上下限。</text>
</g>
<rect x="1122" y="818" width="38" height="31" fill="${c.tint}"/>
<path data-name="icon-lock" transform="translate(1133.5 824.5) scale(0.708)" d="M6 10h12v11H6zM8 10V7a4 4 0 0 1 8 0v3M12 14v3" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<g data-name="action · 应用设置">
<g data-name="btn · 应用设置">
<rect x="1273" y="888" width="304" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="1425" y="911.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">应用设置</text>
</g>
</g>
`;

// 高级仪器参数
sheets["advanced"] = c => `
<g data-layer="backdrop">
{{work}}
</g>
<rect x="1251" y="73" width="349" height="888" fill="${c.base}"/>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">高级仪器参数</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<g data-name="pairs">
<text x="1273" y="166.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">仪器标识</text>
<text x="1575" y="166.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Cu-Lab-01</text>
</g>
<g data-name="inp · 背景模型">
<text x="1273" y="220.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">背景模型</text>
<rect x="1273" y="233" width="304" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1285" y="256.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">幂律</text>
<path data-name="icon-chev" transform="translate(1551.5 244.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="inp · 分辨率域">
<text x="1273" y="302.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">分辨率域</text>
<rect x="1273" y="315" width="304" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1285" y="338.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">q</text>
<path data-name="icon-chev" transform="translate(1551.5 326.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="inp · 相对分辨率">
<text x="1273" y="384.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">相对分辨率</text>
<rect x="1273" y="397" width="304" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1285" y="420.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0.003</text>
</g>
<g data-name="inp · 足迹校正">
<text x="1273" y="466.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">足迹校正</text>
<rect x="1273" y="479" width="304" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1285" y="502.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">几何换算</text>
<path data-name="icon-chev" transform="translate(1551.5 490.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="inp · 样品长度">
<text x="1273" y="548.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">样品长度</text>
<rect x="1273" y="561" width="304" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1285" y="584.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">20.000</text>
<text x="1565" y="584.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">mm</text>
</g>
<g data-name="inp · 光束宽度">
<text x="1273" y="630.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">光束宽度</text>
<rect x="1273" y="643" width="304" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1285" y="666.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0.100</text>
<text x="1565" y="666.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">mm</text>
</g>
<path d="M1251 710L1599 710" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="1273" y="753.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">标度弱先验</text>
<g data-name="switch">
<rect x="1544" y="739" width="32" height="18" rx="9" fill="${c.accent}"/>
<circle cx="1567" cy="748" r="6.8" fill="${c.base}"/>
</g>
<g data-name="inp · 中心">
<text x="1273" y="805.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">中心</text>
<rect x="1273" y="818" width="143" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1285" y="841.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0.910</text>
</g>
<g data-name="inp · 标准差">
<text x="1434" y="805.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">标准差</text>
<rect x="1434" y="818" width="143" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1446" y="841.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0.050</text>
</g>
<g data-name="btn · 应用仪器设置">
<rect x="1273" y="893" width="304" height="39" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-setting" transform="translate(1369.5 904) scale(0.708)" d="M3 7h5M12 7h9M3 17h10M17 17h4 M12 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0M17 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0" fill="none" stroke="${c.primary}" stroke-width="2"/>
<text x="1437" y="917.386" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">应用仪器设置</text>
</g>
`;

// 参数先验
sheets["prior"] = c => `
<g data-layer="backdrop">
{{work}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="417" y="190.8" width="766" height="631.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="418" y="191.35" width="764" height="629.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="419" y="191.9" width="762" height="628.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="420" y="192.45" width="760" height="627.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="421" y="193" width="758" height="626" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="422" y="193.55" width="756" height="624.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="423" y="194.1" width="754" height="623.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="424" y="194.65" width="752" height="622.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="425" y="195.2" width="750" height="620.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="426" y="195.75" width="748" height="619.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="427" y="196.3" width="746" height="618.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="428" y="196.85" width="744" height="616.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="429" y="197.4" width="742" height="615.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="430" y="197.95" width="740" height="614.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="431" y="193.5" width="738" height="613" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(463 193.5)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-bell" transform="translate(10.5 36.5) scale(0.958)" d="M2 19c7 0 5-15 10-15s3 15 10 15M12 8v2m0 3v2m0 3v2" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">编辑参数先验</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">mo-si-periodic    /    Mo 厚度  d</text>
<path data-name="icon-x" transform="translate(645 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L706 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 537L706 537" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 应用先验">
<g data-name="btn · 应用先验">
<rect x="566" y="556" width="108" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="620" y="579.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">应用先验</text>
</g>
</g>
<g data-name="action · 取消">
<g data-name="btn · 取消">
<rect x="463" y="556" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="508.5" y="579.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
</g>
<text x="0" y="579.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">长度单位  nm</text>
<g data-name="tabs">
<rect x="0" y="124" width="674" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<text x="86.5" y="144.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">均匀</text>
<rect x="170" y="127" width="167" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="253.5" y="144.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">正态</text>
<text x="420.5" y="144.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">对数正态</text>
<text x="587.5" y="144.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">软范围</text>
</g>
<g data-name="inp · 均值  μ">
<text x="0" y="203.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">均值  μ</text>
<rect x="0" y="216" width="327" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="239.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">2.800</text>
<text x="315" y="239.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">nm</text>
</g>
<g data-name="inp · 标准差  σ">
<text x="347" y="203.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">标准差  σ</text>
<rect x="347" y="216" width="327" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="359" y="239.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0.120</text>
<text x="662" y="239.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">nm</text>
</g>
<rect x="0" y="290" width="674" height="133" rx="8" fill="${c.soft}"/>
<defs><linearGradient id="xf-prior-1" gradientUnits="userSpaceOnUse" x1="30" x2="30" y1="304" y2="382">
<stop offset="0" stop-color="${c.accent}" stop-opacity="0.2"/>
<stop offset="1" stop-color="${c.accent}" stop-opacity="0.01"/>
</linearGradient></defs>
<polygon points="{{p29}}" fill="url(#xf-prior-1)"/>
<polyline points="{{p30}}" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="30" y="407.188" text-anchor="middle" font-size="12" font-weight="460" font-family="Menlo, Consolas, monospace" fill="${c.mute}">2.32</text>
<text x="183.5" y="407.188" text-anchor="middle" font-size="12" font-weight="460" font-family="Menlo, Consolas, monospace" fill="${c.mute}">2.56</text>
<text x="337" y="407.188" text-anchor="middle" font-size="12" font-weight="460" font-family="Menlo, Consolas, monospace" fill="${c.mute}">2.80</text>
<text x="490.5" y="407.188" text-anchor="middle" font-size="12" font-weight="460" font-family="Menlo, Consolas, monospace" fill="${c.mute}">3.04</text>
<text x="644" y="407.188" text-anchor="middle" font-size="12" font-weight="460" font-family="Menlo, Consolas, monospace" fill="${c.mute}">3.28</text>
<path d="M337 302L337 382" fill="none" stroke="${c.accent}" stroke-width="1" stroke-dasharray="3 3"/>
<g data-name="info">
${c.dark ? `<rect x="0" y="457" width="674" height="46" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="0" y="457" width="674" height="46" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 469.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="39" y="484.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">先验分布与物理界限分别设置。预览显示当前均值和标准差。</text>
</g>
</g>
</g>
`;

// 非法先验
sheets["prior-error"] = c => `
<g data-layer="backdrop">
{{work}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="417" y="190.8" width="766" height="631.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="418" y="191.35" width="764" height="629.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="419" y="191.9" width="762" height="628.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="420" y="192.45" width="760" height="627.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="421" y="193" width="758" height="626" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="422" y="193.55" width="756" height="624.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="423" y="194.1" width="754" height="623.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="424" y="194.65" width="752" height="622.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="425" y="195.2" width="750" height="620.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="426" y="195.75" width="748" height="619.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="427" y="196.3" width="746" height="618.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="428" y="196.85" width="744" height="616.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="429" y="197.4" width="742" height="615.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="430" y="197.95" width="740" height="614.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="431" y="193.5" width="738" height="613" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(463 193.5)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-bell" transform="translate(10.5 36.5) scale(0.958)" d="M2 19c7 0 5-15 10-15s3 15 10 15M12 8v2m0 3v2m0 3v2" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">编辑参数先验</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">mo-si-periodic    /    Mo 厚度  d</text>
<path data-name="icon-x" transform="translate(645 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L706 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 537L706 537" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 应用先验">
<rect x="566" y="556" width="108" height="38" rx="8" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="620" y="579.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.subtle}">应用先验</text>
</g>
<g data-name="action · 取消">
<g data-name="btn · 取消">
<rect x="463" y="556" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="508.5" y="579.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
</g>
<text x="0" y="579.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">长度单位  nm</text>
<g data-name="tabs">
<rect x="0" y="124" width="674" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<text x="86.5" y="144.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">均匀</text>
<text x="253.5" y="144.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">正态</text>
<text x="420.5" y="144.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">对数正态</text>
<rect x="504" y="127" width="167" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="587.5" y="144.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">软范围</text>
</g>
<g data-name="inp · 下限">
<text x="0" y="203.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">下限</text>
<rect x="0" y="216" width="211.333" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="239.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">2.600</text>
<text x="199.333" y="239.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">nm</text>
</g>
<g data-name="inp · 上限">
<text x="231.333" y="203.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">上限</text>
<rect x="231.333" y="216" width="211.333" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="243.333" y="239.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">3.000</text>
<text x="430.667" y="239.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">nm</text>
</g>
<g data-name="inp · 标准差  σ">
<text x="462.667" y="203.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">标准差  σ</text>
<rect x="462.667" y="216" width="211.333" height="38" rx="7" fill="${c.base}" stroke="${c.danger}" stroke-width="1"/>
<text x="474.667" y="239.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0.000</text>
<text x="662" y="239.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">nm</text>
</g>
<rect x="0" y="290" width="674" height="133" rx="8" fill="${c.soft}"/>
<path data-name="icon-bell" transform="translate(321.5 316.5) scale(1.292)" d="M2 19c7 0 5-15 10-15s3 15 10 15M12 8v2m0 3v2m0 3v2" fill="none" stroke="${c.mute}" stroke-width="1.85"/>
<text x="337" y="385.886" text-anchor="middle" font-size="14" font-weight="500" fill="${c.mute}">修正 σ 后可查看先验分布</text>
<g data-name="info">
${c.dark ? `<rect x="0" y="457" width="674" height="46" rx="8" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="0" y="457" width="674" height="46" rx="8" fill="#b93e43" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 469.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.danger}" stroke-width="2"/>
<text x="39" y="484.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.danger}">标准差 σ 必须大于 0。</text>
</g>
</g>
</g>
`;

// 共享规则工作区
sheets["sharing"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-1}}
{{common-batch-9}}
{{common-graph-8}}
<rect x="426" y="102" width="235" height="42" fill="${c.base}"/>
<text x="438" y="127.235" text-anchor="start" font-size="15" font-weight="450" fill="${c.mute}">P01  ·  Mo / Si</text>
${c.dark ? `` : `<rect x="273" y="494" width="958" height="456" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="493" width="956" height="456" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="492" width="956" height="456" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="535.631" text-anchor="start" font-size="19" font-weight="600" fill="${c.ink}">参数表</text>
<g data-name="tabs">
<rect x="410" y="514" width="291" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<text x="460.5" y="534.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">初值与界限</text>
<rect x="508" y="517" width="95" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="555.5" y="534.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">共享</text>
<text x="650.5" y="534.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">约束</text>
</g>
<g data-name="action · 添加共享组">
<g data-name="btn · 添加共享组">
<rect x="1056" y="510" width="147" height="38" rx="8" fill="${c.tint}"/>
<path data-name="icon-plus" transform="translate(1081 520.5) scale(0.708)" d="M5 12h14M12 5v14" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1141.5" y="533.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.accent}">添加共享组</text>
</g>
</g>
<path d="M274 567L1230 567" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="table">
<rect x="300" y="596" width="902" height="221" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="301" y="597" width="900" height="37" rx="7" fill="${c.soft}"/>
<text x="314" y="619.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">共享组</text>
<text x="539" y="619.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">共同自由参数</text>
<text x="740" y="619.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">数据集</text>
<text x="1055" y="619.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">当前值</text>
<text x="1083" y="619.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">状态</text>
<rect x="301" y="634" width="900" height="61" fill="${c.tint}"/>
<rect x="300" y="640" width="3" height="49" rx="1" fill="${c.accent}"/>
<path d="M301 634L1201 634" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="669.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">mo-density</text>
<text x="539" y="669.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo  ·  密度</text>
<text x="740" y="669.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P01, P02, P03</text>
<text x="1055" y="669.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">9.869</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="1078" y="652.5" width="115" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="1078" y="652.5" width="115" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="1135.5" y="668.688" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">已共享</text>
</g>
<path d="M301 695L1201 695" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="730.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">si-density</text>
<text x="539" y="730.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Si  ·  密度</text>
<text x="740" y="730.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P01, P02, P03</text>
<text x="1055" y="730.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.282</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="1078" y="713.5" width="115" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="1078" y="713.5" width="115" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="1135.5" y="729.688" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">已共享</text>
</g>
<path d="M301 756L1201 756" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="791.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">mo-width</text>
<text x="539" y="791.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo  ·  粗糙度</text>
<text x="740" y="791.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P01, P02</text>
<text x="1055" y="791.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.300</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="1078" y="774.5" width="115" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="1078" y="774.5" width="115" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="1135.5" y="790.688" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">已共享</text>
</g>
</g>
<g data-name="info">
${c.dark ? `<rect x="300" y="855" width="902" height="46" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="300" y="855" width="902" height="46" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(311.5 867.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="339" y="882.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">编辑共享参数会影响组内全部成员。标度与本底可独立拟合。</text>
</g>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">共享组成员</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<text x="1273" y="172.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">mo-density</text>
<text x="1273" y="199.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">Mo  ·  密度   /   g/cm³</text>
<rect x="1273" y="240" width="304" height="65" rx="8" fill="${c.soft}"/>
<path data-name="icon-link" transform="translate(1288.5 261.5) scale(0.708)" d="M9 15l6-6M7 11l-2 2a4 4 0 0 0 6 6l2-2m-2-10 2-2a4 4 0 0 1 6 6l-2 2" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="1318" y="265.235" text-anchor="start" font-size="15" font-weight="600" fill="${c.ink}">P01</text>
<text x="1318" y="289.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">Mo / Si   ·   第 1 子层</text>
<text x="1556" y="275.235" text-anchor="end" font-size="15" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.ink}">9.869</text>
<rect x="1273" y="325" width="304" height="65" rx="8" fill="${c.soft}"/>
<path data-name="icon-link" transform="translate(1288.5 346.5) scale(0.708)" d="M9 15l6-6M7 11l-2 2a4 4 0 0 0 6 6l2-2m-2-10 2-2a4 4 0 0 1 6 6l-2 2" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="1318" y="350.235" text-anchor="start" font-size="15" font-weight="600" fill="${c.ink}">P02</text>
<text x="1318" y="374.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">Mo / Si   ·   第 1 子层</text>
<text x="1556" y="360.235" text-anchor="end" font-size="15" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.ink}">9.869</text>
<rect x="1273" y="410" width="304" height="65" rx="8" fill="${c.soft}"/>
<path data-name="icon-link" transform="translate(1288.5 431.5) scale(0.708)" d="M9 15l6-6M7 11l-2 2a4 4 0 0 0 6 6l2-2m-2-10 2-2a4 4 0 0 1 6 6l-2 2" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="1318" y="435.235" text-anchor="start" font-size="15" font-weight="600" fill="${c.ink}">P03</text>
<text x="1318" y="459.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">Mo / Si   ·   第 1 子层</text>
<text x="1556" y="445.235" text-anchor="end" font-size="15" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.ink}">9.869</text>
<g data-name="pairs">
<text x="1273" y="564.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">共同下限</text>
<text x="1575" y="564.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">5.140 g/cm³</text>
<text x="1273" y="615.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">共同上限</text>
<text x="1575" y="615.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">11.308 g/cm³</text>
<text x="1273" y="666.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">成员数</text>
<text x="1575" y="666.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">3</text>
</g>
<g data-name="action · 移除共享组">
<g data-name="btn · 移除共享组">
<rect x="1273" y="888" width="304" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-x" transform="translate(1376.5 898.5) scale(0.708)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1437" y="911.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">移除共享组</text>
</g>
</g>
`;

// 约束工作区
sheets["constraints"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-1}}
{{common-batch-9}}
{{common-graph-8}}
<rect x="426" y="102" width="235" height="42" fill="${c.base}"/>
<text x="438" y="127.235" text-anchor="start" font-size="15" font-weight="450" fill="${c.mute}">P01  ·  Mo / Si</text>
${c.dark ? `` : `<rect x="273" y="494" width="958" height="456" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="493" width="956" height="456" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="492" width="956" height="456" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="535.631" text-anchor="start" font-size="19" font-weight="600" fill="${c.ink}">参数表</text>
<g data-name="tabs">
<rect x="410" y="514" width="291" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<text x="460.5" y="534.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">初值与界限</text>
<text x="555.5" y="534.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">共享</text>
<rect x="603" y="517" width="95" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="650.5" y="534.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">约束</text>
</g>
<g data-name="action · 添加约束">
<g data-name="btn · 添加约束">
<rect x="1056" y="510" width="147" height="38" rx="8" fill="${c.tint}"/>
<path data-name="icon-plus" transform="translate(1088 520.5) scale(0.708)" d="M5 12h14M12 5v14" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1141.5" y="533.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.accent}">添加约束</text>
</g>
</g>
<path d="M274 567L1230 567" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="table">
<rect x="300" y="596" width="902" height="162" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="301" y="597" width="900" height="37" rx="7" fill="${c.soft}"/>
<text x="314" y="619.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">目标参数</text>
<text x="527" y="619.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">表达式</text>
<text x="1047" y="619.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">结果</text>
<text x="1075" y="619.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">状态</text>
<rect x="301" y="634" width="900" height="62" fill="${c.tint}"/>
<rect x="300" y="640" width="3" height="50" rx="1" fill="${c.accent}"/>
<path d="M301 634L1201 634" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="669.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P01  ·  Si 厚度</text>
<text x="527" y="669.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">70 Å  −  P01.Mo 厚度</text>
<text x="1047" y="669.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">42.00 Å</text>
${c.dark ? `<g data-name="badge · #56DFCA">` : `<g data-name="badge · #007B73">`}
${c.dark ? `<rect x="1070" y="653" width="123" height="24" rx="12" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="1070" y="653" width="123" height="24" rx="12" fill="#007b73" fill-opacity="0.079"/>`}
<text x="1131.5" y="669.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">受约束</text>
</g>
<path d="M301 696L1201 696" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="731.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P02  ·  Si 厚度</text>
<text x="527" y="731.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">70 Å  −  P02.Mo 厚度</text>
<text x="1047" y="731.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">41.80 Å</text>
${c.dark ? `<g data-name="badge · #56DFCA">` : `<g data-name="badge · #007B73">`}
${c.dark ? `<rect x="1070" y="715" width="123" height="24" rx="12" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="1070" y="715" width="123" height="24" rx="12" fill="#007b73" fill-opacity="0.079"/>`}
<text x="1131.5" y="731.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">受约束</text>
</g>
</g>
<g data-name="info">
${c.dark ? `<rect x="300" y="818" width="902" height="46" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="300" y="818" width="902" height="46" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(311.5 830.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="339" y="845.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">约束关系使用内部单位。长度常数 70 Å 对应界面中的 7.00 nm。</text>
</g>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">关系约束</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<text x="1273" y="176.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">P01   ·   Si 厚度</text>
<text x="1273" y="203.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">由下列两个操作数计算</text>
<rect x="1273" y="256" width="304" height="59" rx="9" fill="${c.soft}"/>
<text x="1425" y="290.584" text-anchor="middle" font-size="16" font-weight="580" fill="${c.body}">常数     70.00 Å</text>
<text x="1425" y="343.98" text-anchor="middle" font-size="20" font-weight="530" fill="${c.mute}">−</text>
<rect x="1273" y="360" width="304" height="59" rx="9" fill="${c.soft}"/>
<text x="1425" y="394.584" text-anchor="middle" font-size="16" font-weight="580" fill="${c.body}">Mo 厚度     28.00 Å</text>
<text x="1425" y="447.98" text-anchor="middle" font-size="20" font-weight="530" fill="${c.mute}">=</text>
<rect x="1273" y="464" width="304" height="59" rx="9" fill="${c.tint}"/>
<text x="1425" y="498.584" text-anchor="middle" font-size="16" font-weight="580" fill="${c.accent}">Si 厚度     42.00 Å</text>
<g data-name="info">
${c.dark ? `<rect x="1273" y="592" width="304" height="72" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="1273" y="592" width="304" height="72" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(1284.5 604.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1312" y="621.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">由约束驱动的参数不能再加入</text>
<text x="1312" y="643.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">跨数据集共享组。</text>
</g>
<g data-name="action · 删除约束">
<g data-name="btn · 删除约束">
<rect x="1273" y="888" width="304" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-x" transform="translate(1383.5 898.5) scale(0.708)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1437" y="911.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">删除约束</text>
</g>
</g>
`;

// 跨数据集共享
sheets["share"] = c => `
<g data-layer="backdrop">
{{sharing}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="375" y="156.3" width="850" height="700.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="376" y="156.85" width="848" height="698.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="377" y="157.4" width="846" height="697.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="378" y="157.95" width="844" height="696.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="379" y="158.5" width="842" height="695" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="380" y="159.05" width="840" height="693.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="381" y="159.6" width="838" height="692.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="382" y="160.15" width="836" height="691.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="383" y="160.7" width="834" height="689.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="384" y="161.25" width="832" height="688.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="385" y="161.8" width="830" height="687.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="386" y="162.35" width="828" height="685.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="387" y="162.9" width="826" height="684.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="388" y="163.45" width="824" height="683.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="389" y="159" width="822" height="682" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(421 159)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-link" transform="translate(10.5 36.5) scale(0.958)" d="M9 15l6-6M7 11l-2 2a4 4 0 0 0 6 6l2-2m-2-10 2-2a4 4 0 0 1 6 6l-2 2" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">添加参数共享组</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">联合拟合   /   选择至少两个数据集</text>
<path data-name="icon-x" transform="translate(729 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L790 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 606L790 606" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 添加共享">
<g data-name="btn · 添加共享">
<rect x="650" y="625" width="108" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="704" y="648.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">添加共享</text>
</g>
</g>
<g data-name="action · 取消">
<g data-name="btn · 取消">
<rect x="547" y="625" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="592.5" y="648.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
</g>
<text x="0" y="648.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">已选 3 个数据集</text>
<g data-name="inp · 共享组名称">
<text x="0" y="141.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">共享组名称</text>
<rect x="0" y="154" width="358" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="177.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">si-width</text>
</g>
<g data-name="inp · 共同自由参数">
<text x="378" y="141.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">共同自由参数</text>
<rect x="378" y="154" width="380" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="390" y="177.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">Si  ·  粗糙度  (nm)</text>
<path data-name="icon-chev" transform="translate(732.5 165.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<text x="0" y="252.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">数据集</text>
${c.dark ? `<g data-name="badge · #56DFCA">` : `<g data-name="badge · #007B73">`}
${c.dark ? `<rect x="635" y="235" width="123" height="24" rx="12" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="635" y="235" width="123" height="24" rx="12" fill="#007b73" fill-opacity="0.079"/>`}
<text x="696.5" y="251.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">3 / 3 已选择</text>
</g>
<g data-name="table">
<rect x="0" y="281" width="758" height="197" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="1" y="282" width="756" height="37" rx="7" fill="${c.soft}"/>
<g data-name="check">
<rect x="16" y="293" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(17 294) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
<text x="60" y="304.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">名称</text>
<text x="290" y="304.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">结构</text>
<text x="446" y="304.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">单位</text>
<text x="744" y="304.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">当前值</text>
<path d="M1 319L757 319" fill="none" stroke="${c.grid}" stroke-width="1"/>
<g data-name="check">
<rect x="16" y="338.5" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(17 339.5) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
<text x="60" y="350.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P01  ·  Mo / Si</text>
<text x="290" y="350.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">20 周期</text>
<text x="446" y="350.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">nm</text>
<text x="744" y="350.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.400</text>
<path d="M1 372L757 372" fill="none" stroke="${c.grid}" stroke-width="1"/>
<g data-name="check">
<rect x="16" y="391.5" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(17 392.5) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
<text x="60" y="403.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P02  ·  Mo / Si</text>
<text x="290" y="403.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">20 周期</text>
<text x="446" y="403.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">nm</text>
<text x="744" y="403.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.402</text>
<path d="M1 425L757 425" fill="none" stroke="${c.grid}" stroke-width="1"/>
<g data-name="check">
<rect x="16" y="444.5" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(17 445.5) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
<text x="60" y="456.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P03  ·  Mo / Si</text>
<text x="290" y="456.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">20 周期</text>
<text x="446" y="456.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">nm</text>
<text x="744" y="456.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.404</text>
</g>
<g data-name="info">
${c.dark ? `<rect x="0" y="508" width="758" height="60" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="0" y="508" width="758" height="60" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 520.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="39" y="542.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">固定、受约束或已加入共享组的参数会从列表中排除。</text>
</g>
</g>
</g>
`;

// 共享组冲突
sheets["conflict"] = c => `
<g data-layer="backdrop">
{{sharing}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="375" y="156.3" width="850" height="700.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="376" y="156.85" width="848" height="698.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="377" y="157.4" width="846" height="697.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="378" y="157.95" width="844" height="696.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="379" y="158.5" width="842" height="695" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="380" y="159.05" width="840" height="693.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="381" y="159.6" width="838" height="692.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="382" y="160.15" width="836" height="691.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="383" y="160.7" width="834" height="689.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="384" y="161.25" width="832" height="688.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="385" y="161.8" width="830" height="687.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="386" y="162.35" width="828" height="685.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="387" y="162.9" width="826" height="684.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="388" y="163.45" width="824" height="683.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="389" y="159" width="822" height="682" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(421 159)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-link" transform="translate(10.5 36.5) scale(0.958)" d="M9 15l6-6M7 11l-2 2a4 4 0 0 0 6 6l2-2m-2-10 2-2a4 4 0 0 1 6 6l-2 2" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">添加参数共享组</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">联合拟合   /   选择至少两个数据集</text>
<path data-name="icon-x" transform="translate(729 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L790 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 606L790 606" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 添加共享">
<rect x="650" y="625" width="108" height="38" rx="8" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="704" y="648.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.subtle}">添加共享</text>
</g>
<g data-name="action · 取消">
<g data-name="btn · 取消">
<rect x="547" y="625" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="592.5" y="648.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
</g>
<text x="0" y="648.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">已选 3 个数据集</text>
<g data-name="inp · 共享组名称">
<text x="0" y="141.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">共享组名称</text>
<rect x="0" y="154" width="358" height="38" rx="7" fill="${c.base}" stroke="${c.danger}" stroke-width="1"/>
<text x="12" y="177.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">mo-density</text>
</g>
<g data-name="inp · 共同自由参数">
<text x="378" y="141.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">共同自由参数</text>
<rect x="378" y="154" width="380" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="390" y="177.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">Si  ·  粗糙度  (nm)</text>
<path data-name="icon-chev" transform="translate(732.5 165.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<text x="0" y="252.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">数据集</text>
${c.dark ? `<g data-name="badge · #56DFCA">` : `<g data-name="badge · #007B73">`}
${c.dark ? `<rect x="635" y="235" width="123" height="24" rx="12" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="635" y="235" width="123" height="24" rx="12" fill="#007b73" fill-opacity="0.079"/>`}
<text x="696.5" y="251.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">3 / 3 已选择</text>
</g>
<g data-name="table">
<rect x="0" y="281" width="758" height="197" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="1" y="282" width="756" height="37" rx="7" fill="${c.soft}"/>
<g data-name="check">
<rect x="16" y="293" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(17 294) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
<text x="60" y="304.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">名称</text>
<text x="290" y="304.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">结构</text>
<text x="446" y="304.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">单位</text>
<text x="744" y="304.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">当前值</text>
<path d="M1 319L757 319" fill="none" stroke="${c.grid}" stroke-width="1"/>
<g data-name="check">
<rect x="16" y="338.5" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(17 339.5) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
<text x="60" y="350.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P01  ·  Mo / Si</text>
<text x="290" y="350.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">20 周期</text>
<text x="446" y="350.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">nm</text>
<text x="744" y="350.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.400</text>
<path d="M1 372L757 372" fill="none" stroke="${c.grid}" stroke-width="1"/>
<g data-name="check">
<rect x="16" y="391.5" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(17 392.5) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
<text x="60" y="403.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P02  ·  Mo / Si</text>
<text x="290" y="403.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">20 周期</text>
<text x="446" y="403.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">nm</text>
<text x="744" y="403.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.402</text>
<path d="M1 425L757 425" fill="none" stroke="${c.grid}" stroke-width="1"/>
<g data-name="check">
<rect x="16" y="444.5" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(17 445.5) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
<text x="60" y="456.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P03  ·  Mo / Si</text>
<text x="290" y="456.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">20 周期</text>
<text x="446" y="456.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">nm</text>
<text x="744" y="456.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.404</text>
</g>
<g data-name="info">
${c.dark ? `<rect x="0" y="508" width="758" height="60" rx="8" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="0" y="508" width="758" height="60" rx="8" fill="#b93e43" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 520.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.danger}" stroke-width="2"/>
<text x="39" y="542.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.danger}">组名 mo-density 已存在。请使用不同名称，保留原有共享组。</text>
</g>
</g>
</g>
`;

// 无可共享参数
sheets["no-share"] = c => `
<g data-layer="backdrop">
{{sharing}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="375" y="156.3" width="850" height="700.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="376" y="156.85" width="848" height="698.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="377" y="157.4" width="846" height="697.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="378" y="157.95" width="844" height="696.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="379" y="158.5" width="842" height="695" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="380" y="159.05" width="840" height="693.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="381" y="159.6" width="838" height="692.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="382" y="160.15" width="836" height="691.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="383" y="160.7" width="834" height="689.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="384" y="161.25" width="832" height="688.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="385" y="161.8" width="830" height="687.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="386" y="162.35" width="828" height="685.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="387" y="162.9" width="826" height="684.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="388" y="163.45" width="824" height="683.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="389" y="159" width="822" height="682" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(421 159)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-link" transform="translate(10.5 36.5) scale(0.958)" d="M9 15l6-6M7 11l-2 2a4 4 0 0 0 6 6l2-2m-2-10 2-2a4 4 0 0 1 6 6l-2 2" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">添加参数共享组</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">联合拟合   /   选择至少两个数据集</text>
<path data-name="icon-x" transform="translate(729 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L790 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 606L790 606" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 添加共享">
<rect x="650" y="625" width="108" height="38" rx="8" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="704" y="648.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.subtle}">添加共享</text>
</g>
<g data-name="action · 取消">
<g data-name="btn · 取消">
<rect x="547" y="625" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="592.5" y="648.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
</g>
<text x="0" y="648.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">已选 3 个数据集</text>
<g data-name="inp · 共享组名称">
<text x="0" y="141.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">共享组名称</text>
<rect x="0" y="154" width="358" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="177.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">si-width</text>
</g>
<g data-name="inp · 共同自由参数">
<text x="378" y="141.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">共同自由参数</text>
<rect x="378" y="154" width="380" height="38" rx="7" fill="${c.soft}" stroke="${c.danger}" stroke-width="1"/>
<text x="390" y="177.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">没有可用参数</text>
<path data-name="icon-chev" transform="translate(732.5 165.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<text x="0" y="252.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">数据集</text>
${c.dark ? `<g data-name="badge · #56DFCA">` : `<g data-name="badge · #007B73">`}
${c.dark ? `<rect x="635" y="235" width="123" height="24" rx="12" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="635" y="235" width="123" height="24" rx="12" fill="#007b73" fill-opacity="0.079"/>`}
<text x="696.5" y="251.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">3 / 3 已选择</text>
</g>
<g data-name="table">
<rect x="0" y="281" width="758" height="197" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="1" y="282" width="756" height="37" rx="7" fill="${c.soft}"/>
<g data-name="check">
<rect x="16" y="293" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(17 294) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
<text x="60" y="304.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">名称</text>
<text x="290" y="304.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">结构</text>
<text x="446" y="304.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">单位</text>
<text x="744" y="304.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">当前值</text>
<path d="M1 319L757 319" fill="none" stroke="${c.grid}" stroke-width="1"/>
<g data-name="check">
<rect x="16" y="338.5" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(17 339.5) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
<text x="60" y="350.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P01  ·  Mo / Si</text>
<text x="290" y="350.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">20 周期</text>
<text x="446" y="350.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">nm</text>
<text x="744" y="350.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">—</text>
<path d="M1 372L757 372" fill="none" stroke="${c.grid}" stroke-width="1"/>
<g data-name="check">
<rect x="16" y="391.5" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(17 392.5) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
<text x="60" y="403.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P02  ·  Mo / Si</text>
<text x="290" y="403.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">20 周期</text>
<text x="446" y="403.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">nm</text>
<text x="744" y="403.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">—</text>
<path d="M1 425L757 425" fill="none" stroke="${c.grid}" stroke-width="1"/>
<g data-name="check">
<rect x="16" y="444.5" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(17 445.5) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
<text x="60" y="456.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P03  ·  Mo / Si</text>
<text x="290" y="456.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">20 周期</text>
<text x="446" y="456.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">nm</text>
<text x="744" y="456.386" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">—</text>
</g>
<g data-name="info">
${c.dark ? `<rect x="0" y="508" width="758" height="60" rx="8" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="0" y="508" width="758" height="60" rx="8" fill="#b93e43" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 520.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.danger}" stroke-width="2"/>
<text x="39" y="542.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.danger}">没有共同的自由参数。请检查各数据集的固定状态、约束和已有共享组。</text>
</g>
</g>
</g>
`;

// 关系约束构建器
sheets["constraint"] = c => `
<g data-layer="backdrop">
{{constraints}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="331" y="131.3" width="938" height="750.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="332" y="131.85" width="936" height="748.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="333" y="132.4" width="934" height="747.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="334" y="132.95" width="932" height="746.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="335" y="133.5" width="930" height="745" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="336" y="134.05" width="928" height="743.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="337" y="134.6" width="926" height="742.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="338" y="135.15" width="924" height="741.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="339" y="135.7" width="922" height="739.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="340" y="136.25" width="920" height="738.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="341" y="136.8" width="918" height="737.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="342" y="137.35" width="916" height="735.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="343" y="137.9" width="914" height="734.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="344" y="138.45" width="912" height="733.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="345" y="134" width="910" height="732" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(377 134)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-link" transform="translate(10.5 36.5) scale(0.958)" d="M9 15l6-6M7 11l-2 2a4 4 0 0 0 6 6l2-2m-2-10 2-2a4 4 0 0 1 6 6l-2 2" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">添加关系约束</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">P03   /   Mo 与 Si 的厚度之和保持为 7.00 nm</text>
<path data-name="icon-x" transform="translate(817 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L878 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 656L878 656" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 添加约束">
<g data-name="btn · 添加约束">
<rect x="738" y="675" width="108" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="792" y="698.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">添加约束</text>
</g>
</g>
<g data-name="action · 取消">
<g data-name="btn · 取消">
<rect x="635" y="675" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="680.5" y="698.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
</g>
<text x="0" y="698.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">长度常数使用 Å</text>
<g data-name="inp · 目标参数">
<text x="0" y="140.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">目标参数</text>
<rect x="0" y="153" width="846" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="176.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">P03   /   Si 厚度  d</text>
<path data-name="icon-chev" transform="translate(820.5 164.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<path d="M0 223L846 223" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="0" y="263.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">构建表达式</text>
<text x="486" y="263.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">操作数栈</text>
<g data-name="inp · 常数">
<text x="0" y="310.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">常数</text>
<rect x="0" y="323" width="294" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="346.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">70.00</text>
<text x="282" y="346.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">Å</text>
</g>
<g data-name="action · 添加常数">
<g data-name="btn · 添加常数">
<rect x="306" y="323" width="121" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="366.5" y="346.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">添加常数</text>
</g>
</g>
<g data-name="inp · 自变量参数">
<text x="0" y="396.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">自变量参数</text>
<rect x="0" y="409" width="294" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="432.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">P03   /   Mo 厚度</text>
<path data-name="icon-chev" transform="translate(268.5 420.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="action · 添加参数">
<g data-name="btn · 添加参数">
<rect x="306" y="409" width="121" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="366.5" y="432.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">添加参数</text>
</g>
</g>
<g data-name="inp · 运算符">
<text x="0" y="482.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">运算符</text>
<rect x="0" y="495" width="294" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="518.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">−    减法</text>
<path data-name="icon-chev" transform="translate(268.5 506.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="action · 执行运算">
<g data-name="btn · 执行运算">
<rect x="306" y="495" width="121" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="366.5" y="518.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">执行运算</text>
</g>
</g>
<path d="M458 251L458 540" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<rect x="486" y="292" width="360" height="241" rx="10" fill="${c.soft}"/>
<text x="508" y="324.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">栈顶   ·   1 项</text>
<text x="821" y="324.537" text-anchor="end" font-size="13" font-weight="570" fill="${c.accent}">撤销一步</text>
<rect x="508" y="346" width="314" height="48" rx="7" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="524" y="375.584" text-anchor="start" font-size="16" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.accent}">70 Å − P03.Mo.d</text>
<path d="M509 421L821 421" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="508" y="456.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">表达式预览</text>
<text x="508" y="496.933" text-anchor="start" font-size="17" font-weight="600" fill="${c.ink}">Si 厚度  =  42.00 Å</text>
<g data-name="info">
${c.dark ? `<rect x="0" y="570" width="846" height="46" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="0" y="570" width="846" height="46" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 582.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="39" y="597.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">目标参数将由表达式计算。确认前请检查量纲和取值范围。</text>
</g>
</g>
</g>
`;

// 操作数不足
sheets["stack-error"] = c => `
<g data-layer="backdrop">
{{constraints}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="331" y="131.3" width="938" height="750.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="332" y="131.85" width="936" height="748.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="333" y="132.4" width="934" height="747.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="334" y="132.95" width="932" height="746.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="335" y="133.5" width="930" height="745" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="336" y="134.05" width="928" height="743.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="337" y="134.6" width="926" height="742.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="338" y="135.15" width="924" height="741.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="339" y="135.7" width="922" height="739.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="340" y="136.25" width="920" height="738.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="341" y="136.8" width="918" height="737.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="342" y="137.35" width="916" height="735.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="343" y="137.9" width="914" height="734.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="344" y="138.45" width="912" height="733.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="345" y="134" width="910" height="732" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(377 134)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-link" transform="translate(10.5 36.5) scale(0.958)" d="M9 15l6-6M7 11l-2 2a4 4 0 0 0 6 6l2-2m-2-10 2-2a4 4 0 0 1 6 6l-2 2" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">添加关系约束</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">P03   /   Mo 与 Si 的厚度之和保持为 7.00 nm</text>
<path data-name="icon-x" transform="translate(817 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L878 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 656L878 656" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 添加约束">
<rect x="738" y="675" width="108" height="38" rx="8" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="792" y="698.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.subtle}">添加约束</text>
</g>
<g data-name="action · 取消">
<g data-name="btn · 取消">
<rect x="635" y="675" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="680.5" y="698.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
</g>
<text x="0" y="698.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">长度常数使用 Å</text>
<g data-name="inp · 目标参数">
<text x="0" y="140.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">目标参数</text>
<rect x="0" y="153" width="846" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="176.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">P03   /   Si 厚度  d</text>
<path data-name="icon-chev" transform="translate(820.5 164.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<path d="M0 223L846 223" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="0" y="263.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">构建表达式</text>
<text x="486" y="263.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">操作数栈</text>
<g data-name="inp · 常数">
<text x="0" y="310.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">常数</text>
<rect x="0" y="323" width="294" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="346.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">70.00</text>
<text x="282" y="346.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">Å</text>
</g>
<g data-name="action · 添加常数">
<g data-name="btn · 添加常数">
<rect x="306" y="323" width="121" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="366.5" y="346.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">添加常数</text>
</g>
</g>
<g data-name="inp · 自变量参数">
<text x="0" y="396.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">自变量参数</text>
<rect x="0" y="409" width="294" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="432.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">P03   /   Mo 厚度</text>
<path data-name="icon-chev" transform="translate(268.5 420.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="action · 添加参数">
<g data-name="btn · 添加参数">
<rect x="306" y="409" width="121" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="366.5" y="432.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">添加参数</text>
</g>
</g>
<g data-name="inp · 运算符">
<text x="0" y="482.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">运算符</text>
<rect x="0" y="495" width="294" height="38" rx="7" fill="${c.base}" stroke="${c.danger}" stroke-width="1"/>
<text x="12" y="518.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">−    减法</text>
<path data-name="icon-chev" transform="translate(268.5 506.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="action · 执行运算">
<g data-name="btn · 执行运算">
<rect x="306" y="495" width="121" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="366.5" y="518.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">执行运算</text>
</g>
</g>
<path d="M458 251L458 540" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<rect x="486" y="292" width="360" height="241" rx="10" fill="${c.soft}"/>
<text x="508" y="324.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">栈顶   ·   1 项</text>
<text x="821" y="324.537" text-anchor="end" font-size="13" font-weight="570" fill="${c.accent}">撤销一步</text>
<rect x="508" y="346" width="314" height="48" rx="7" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="524" y="375.584" text-anchor="start" font-size="16" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.accent}">70 Å</text>
<path d="M509 421L821 421" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="508" y="456.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">表达式预览</text>
<text x="508" y="496.933" text-anchor="start" font-size="17" font-weight="600" fill="${c.ink}">还需要一个操作数</text>
<g data-name="info">
${c.dark ? `<rect x="0" y="570" width="846" height="46" rx="8" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="0" y="570" width="846" height="46" rx="8" fill="#b93e43" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 582.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.danger}" stroke-width="2"/>
<text x="39" y="597.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.danger}">减法需要两个操作数。先添加 Mo 厚度，再执行减法。</text>
</g>
</g>
</g>
`;
