// 不确定度

// 参数剖面
sheets["profile"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-5}}
${c.dark ? `` : `<rect x="273" y="90" width="958" height="860" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="860" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="860" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="131.631" text-anchor="start" font-size="19" font-weight="620" fill="${c.ink}">不确定度分析</text>
<path d="M274 161L1230 161" fill="none" stroke="${c.stroke}" stroke-width="1"/>
${c.dark ? `<g data-name="badge · #56DFCA">` : `<g data-name="badge · #007B73">`}
${c.dark ? `<rect x="455" y="113" width="92" height="24" rx="12" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="455" y="113" width="92" height="24" rx="12" fill="#007b73" fill-opacity="0.079"/>`}
<text x="501" y="129.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">候选解 01</text>
</g>
<g data-name="tabs">
<rect x="752" y="109" width="453" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<text x="810.875" y="129.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">相关矩阵</text>
<rect x="866.75" y="112" width="111.75" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="922.625" y="129.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">参数剖面</text>
<text x="1034.375" y="129.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">SLD 可信带</text>
<text x="1146.125" y="129.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">MCMC 后验</text>
</g>
<text x="300" y="212.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">Mo 厚度  ·  参数剖面</text>
<text x="1033" y="211.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">候选解 01   /   示意数据</text>
<path d="M300 254L318 254" fill="none" stroke="${c.blue}" stroke-width="2.5"/>
<text x="326" y="258.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">剖面目标差  ΔJ</text>
<path d="M478 254L496 254" fill="none" stroke="${c.orange}" stroke-width="2.5"/>
<text x="504" y="258.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">阈值示意</text>
<g data-name="plotgrid">
<path d="M367 287L367 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="367" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">2.5</text>
<path d="M504.333 287L504.333 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="504.333" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">2.6</text>
<path d="M641.667 287L641.667 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="641.667" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">2.7</text>
<path d="M779 287L779 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="779" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">2.8</text>
<path d="M916.333 287L916.333 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="916.333" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">2.9</text>
<path d="M1053.667 287L1053.667 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="1053.667" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">3.0</text>
<path d="M1191 287L1191 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="1191" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">3.1</text>
<path d="M367 691L1191 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="695.537" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">0</text>
<path d="M367 610.2L1191 610.2" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="614.737" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">2</text>
<path d="M367 529.4L1191 529.4" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="533.937" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">4</text>
<path d="M367 448.6L1191 448.6" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="453.137" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">6</text>
<path d="M367 367.8L1191 367.8" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="372.337" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">8</text>
<path d="M367 287L1191 287" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="291.537" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">10</text>
<path d="M367 287L367 691" fill="none" stroke="${c.edge}" stroke-width="1"/>
<path d="M367 691L1191 691" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="779" y="750.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">Mo 厚度 d  (nm)</text>
<g transform="translate(301 489)">
<g transform="rotate(-90)">
<text x="0" y="4.886" text-anchor="middle" font-size="14" font-weight="530" fill="${c.body}">目标函数差  ΔJ</text>
</g></g>
</g>
<rect x="586.733" y="287" width="384.533" height="404" fill="${c.accent}" fill-opacity="0.085"/>
<path d="M367 611.816L1191 611.816" fill="none" stroke="${c.orange}" stroke-width="1.6" stroke-dasharray="8 8"/>
<polyline points="{{p48}}" fill="none" stroke="${c.blue}" stroke-width="2.1"/>
<circle cx="367" cy="327.4" r="3" fill="${c.base}" stroke="${c.blue}" stroke-width="1.6"/>
<circle cx="394.467" cy="374.264" r="3" fill="${c.base}" stroke="${c.blue}" stroke-width="1.6"/>
<circle cx="421.933" cy="417.896" r="3" fill="${c.base}" stroke="${c.blue}" stroke-width="1.6"/>
<circle cx="449.4" cy="458.296" r="3" fill="${c.base}" stroke="${c.blue}" stroke-width="1.6"/>
<circle cx="476.867" cy="495.464" r="3" fill="${c.base}" stroke="${c.blue}" stroke-width="1.6"/>
<circle cx="504.333" cy="529.4" r="3" fill="${c.base}" stroke="${c.blue}" stroke-width="1.6"/>
<circle cx="531.8" cy="560.104" r="3" fill="${c.base}" stroke="${c.blue}" stroke-width="1.6"/>
<circle cx="559.267" cy="587.576" r="3" fill="${c.base}" stroke="${c.blue}" stroke-width="1.6"/>
<circle cx="586.733" cy="611.816" r="3" fill="${c.base}" stroke="${c.blue}" stroke-width="1.6"/>
<circle cx="614.2" cy="632.824" r="3" fill="${c.base}" stroke="${c.blue}" stroke-width="1.6"/>
<circle cx="641.667" cy="650.6" r="3" fill="${c.base}" stroke="${c.blue}" stroke-width="1.6"/>
<circle cx="669.133" cy="665.144" r="3" fill="${c.base}" stroke="${c.blue}" stroke-width="1.6"/>
<circle cx="696.6" cy="676.456" r="3" fill="${c.base}" stroke="${c.blue}" stroke-width="1.6"/>
<circle cx="724.067" cy="684.536" r="3" fill="${c.base}" stroke="${c.blue}" stroke-width="1.6"/>
<circle cx="751.533" cy="689.384" r="3" fill="${c.base}" stroke="${c.blue}" stroke-width="1.6"/>
<circle cx="779" cy="691" r="3" fill="${c.base}" stroke="${c.blue}" stroke-width="1.6"/>
<circle cx="806.467" cy="689.384" r="3" fill="${c.base}" stroke="${c.blue}" stroke-width="1.6"/>
<circle cx="833.933" cy="684.536" r="3" fill="${c.base}" stroke="${c.blue}" stroke-width="1.6"/>
<circle cx="861.4" cy="676.456" r="3" fill="${c.base}" stroke="${c.blue}" stroke-width="1.6"/>
<circle cx="888.867" cy="665.144" r="3" fill="${c.base}" stroke="${c.blue}" stroke-width="1.6"/>
<circle cx="916.333" cy="650.6" r="3" fill="${c.base}" stroke="${c.blue}" stroke-width="1.6"/>
<circle cx="943.8" cy="632.824" r="3" fill="${c.base}" stroke="${c.blue}" stroke-width="1.6"/>
<circle cx="971.267" cy="611.816" r="3" fill="${c.base}" stroke="${c.blue}" stroke-width="1.6"/>
<circle cx="998.733" cy="587.576" r="3" fill="${c.base}" stroke="${c.blue}" stroke-width="1.6"/>
<circle cx="1026.2" cy="560.104" r="3" fill="${c.base}" stroke="${c.blue}" stroke-width="1.6"/>
<circle cx="1053.667" cy="529.4" r="3" fill="${c.base}" stroke="${c.blue}" stroke-width="1.6"/>
<circle cx="1081.133" cy="495.464" r="3" fill="${c.base}" stroke="${c.blue}" stroke-width="1.6"/>
<circle cx="1108.6" cy="458.296" r="3" fill="${c.base}" stroke="${c.blue}" stroke-width="1.6"/>
<circle cx="1136.067" cy="417.896" r="3" fill="${c.base}" stroke="${c.blue}" stroke-width="1.6"/>
<circle cx="1163.533" cy="374.264" r="3" fill="${c.base}" stroke="${c.blue}" stroke-width="1.6"/>
<circle cx="1191" cy="327.4" r="3" fill="${c.base}" stroke="${c.blue}" stroke-width="1.6"/>
<path d="M586.733 611.816L586.733 691" fill="none" stroke="${c.accent}" stroke-width="1.4" stroke-dasharray="5.6 5.6"/>
<circle cx="586.733" cy="611.816" r="5" fill="${c.accent}" stroke="${c.base}" stroke-width="1.5"/>
<path d="M971.267 611.816L971.267 691" fill="none" stroke="${c.accent}" stroke-width="1.4" stroke-dasharray="5.6 5.6"/>
<circle cx="971.267" cy="611.816" r="5" fill="${c.accent}" stroke="${c.base}" stroke-width="1.5"/>
<g data-name="strip">
<rect x="299" y="803" width="905" height="88" rx="9" fill="${c.soft}"/>
<text x="317" y="830.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">左交点</text>
<text x="316" y="867.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">2.660 nm</text>
<path d="M525.25 822L525.25 872" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="543.25" y="830.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">最优值</text>
<text x="542.25" y="867.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">2.800 nm</text>
<path d="M751.5 822L751.5 872" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="769.5" y="830.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">右交点</text>
<text x="768.5" y="867.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">2.940 nm</text>
<path d="M977.75 822L977.75 872" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="995.75" y="830.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">区间状态</text>
<text x="994.75" y="867.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">双侧闭合</text>
</g>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">剖面设置</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<g data-name="inp · 参数">
<text x="1273" y="181.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">参数</text>
<rect x="1273" y="194" width="304" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1285" y="217.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">Mo   /   厚度</text>
<path data-name="icon-chev" transform="translate(1551.5 205.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="pairs">
<text x="1273" y="314.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">扫描点</text>
<text x="1575" y="314.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">31</text>
<text x="1273" y="368.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">左侧</text>
<text x="1575" y="368.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">闭合</text>
<text x="1273" y="422.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">右侧</text>
<text x="1575" y="422.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">闭合</text>
<text x="1273" y="476.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">阈值 ΔJ</text>
<text x="1575" y="476.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">1.96</text>
</g>
<g data-name="info">
${c.dark ? `<rect x="1273" y="575" width="304" height="76" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="1273" y="575" width="304" height="76" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(1284.5 587.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1312" y="606.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">若剖面未与阈值相交，</text>
<text x="1312" y="628.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">相应一侧显示开放区间。</text>
</g>
`;

// SLD 可信带
sheets["band"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-5}}
${c.dark ? `` : `<rect x="273" y="90" width="958" height="860" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="860" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="860" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="131.631" text-anchor="start" font-size="19" font-weight="620" fill="${c.ink}">不确定度分析</text>
<path d="M274 161L1230 161" fill="none" stroke="${c.stroke}" stroke-width="1"/>
${c.dark ? `<g data-name="badge · #56DFCA">` : `<g data-name="badge · #007B73">`}
${c.dark ? `<rect x="455" y="113" width="92" height="24" rx="12" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="455" y="113" width="92" height="24" rx="12" fill="#007b73" fill-opacity="0.079"/>`}
<text x="501" y="129.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">候选解 01</text>
</g>
<g data-name="tabs">
<rect x="752" y="109" width="453" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<text x="810.875" y="129.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">相关矩阵</text>
<text x="922.625" y="129.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">参数剖面</text>
<rect x="978.5" y="112" width="111.75" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1034.375" y="129.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">SLD 可信带</text>
<text x="1146.125" y="129.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">MCMC 后验</text>
</g>
<text x="300" y="212.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">SLD 深度剖面与可信带</text>
<text x="1033" y="211.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">候选解 01   /   示意数据</text>
<path d="M301 250L319 250" fill="none" stroke="${c.accent}" stroke-width="2.5"/>
<text x="327" y="254.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">中位剖面</text>
<path d="M437 250L455 250" fill="none" stroke="${c.blue}" stroke-width="2.5"/>
<text x="463" y="254.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">P16 – P84</text>
<g data-name="plotgrid">
<path d="M367 287L367 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="367" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">0.0</text>
<path d="M470 287L470 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="470" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">3.5</text>
<path d="M573 287L573 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="573" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">7.0</text>
<path d="M676 287L676 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="676" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">10.5</text>
<path d="M779 287L779 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="779" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">14.0</text>
<path d="M882 287L882 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="882" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">17.5</text>
<path d="M985 287L985 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="985" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">21.0</text>
<path d="M1088 287L1088 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="1088" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">24.5</text>
<path d="M1191 287L1191 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="1191" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">28.0</text>
<path d="M367 691L1191 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="695.537" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">0</text>
<path d="M367 595.941L1191 595.941" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="600.478" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">20</text>
<path d="M367 500.882L1191 500.882" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="505.419" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">40</text>
<path d="M367 405.824L1191 405.824" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="410.361" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">60</text>
<path d="M367 310.765L1191 310.765" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="315.302" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">80</text>
<path d="M367 287L367 691" fill="none" stroke="${c.edge}" stroke-width="1"/>
<path d="M367 691L1191 691" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="779" y="750.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">深度 z  (nm)</text>
<g transform="translate(301 489)">
<g transform="rotate(-90)">
<text x="0" y="4.886" text-anchor="middle" font-size="14" font-weight="530" fill="${c.body}">SLD  (10⁻⁶ Å⁻²)</text>
</g></g>
</g>
<polygon points="{{p49}}" fill="${c.blue}" fill-opacity="0.28"/>
<polyline points="{{p50}}" fill="none" stroke="${c.accent}" stroke-width="2.4"/>
<path d="M720.143 287L720.143 691" fill="none" stroke="${c.mute}" stroke-width="1" stroke-dasharray="4 3"/>
<circle cx="720.143" cy="597.554" r="5" fill="${c.accent}" stroke="${c.base}" stroke-width="2"/>
<text x="300" y="800.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">完整深度范围</text>
<text x="1049" y="799.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">0 – 140 nm</text>
<defs><linearGradient id="xf-band-3" gradientUnits="userSpaceOnUse" x1="301" x2="301" y1="832" y2="904">
<stop offset="0" stop-color="${c.accent}" stop-opacity="0.2"/>
<stop offset="1" stop-color="${c.accent}" stop-opacity="0.01"/>
</linearGradient></defs>
<polygon points="{{p51}}" fill="url(#xf-band-3)"/>
<polyline points="{{p52}}" fill="none" stroke="${c.accent}" stroke-width="2"/>
<rect x="301" y="823" width="180" height="90" rx="6" fill="${c.blue}" fill-opacity="0.1" stroke="${c.blue}" stroke-width="1.5"/>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">可信带</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<g data-name="inp · 显示分量">
<text x="1273" y="171.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">显示分量</text>
<rect x="1273" y="184" width="304" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1285" y="207.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">SLD 实部</text>
<path data-name="icon-chev" transform="translate(1551.5 195.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="pairs">
<text x="1273" y="297.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">区间</text>
<text x="1575" y="297.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P16 – P84</text>
<text x="1273" y="345.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">可见范围</text>
<text x="1575" y="345.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">0 – 28 nm</text>
<text x="1273" y="393.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">光标深度</text>
<text x="1575" y="393.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">12.00 nm</text>
<text x="1273" y="441.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">单位</text>
<text x="1575" y="441.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">10⁻⁶ Å⁻²</text>
</g>
<g data-name="info">
${c.dark ? `<rect x="1273" y="549" width="304" height="76" rx="8" fill="#72aeff" fill-opacity="0.13"/>` : `<rect x="1273" y="549" width="304" height="76" rx="8" fill="#316ace" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(1284.5 561.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.blue}" stroke-width="2"/>
<text x="1312" y="580.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">蓝色区域表示逐深度的区间。</text>
<text x="1312" y="602.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">界面附近的不确定度较大。</text>
</g>
`;

// MCMC 后验分布
sheets["posterior"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-5}}
${c.dark ? `` : `<rect x="273" y="90" width="958" height="860" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="860" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="860" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="131.631" text-anchor="start" font-size="19" font-weight="620" fill="${c.ink}">不确定度分析</text>
<path d="M274 161L1230 161" fill="none" stroke="${c.stroke}" stroke-width="1"/>
${c.dark ? `<g data-name="badge · #56DFCA">` : `<g data-name="badge · #007B73">`}
${c.dark ? `<rect x="455" y="113" width="92" height="24" rx="12" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="455" y="113" width="92" height="24" rx="12" fill="#007b73" fill-opacity="0.079"/>`}
<text x="501" y="129.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">候选解 01</text>
</g>
<g data-name="tabs">
<rect x="752" y="109" width="453" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<text x="810.875" y="129.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">相关矩阵</text>
<text x="922.625" y="129.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">参数剖面</text>
<text x="1034.375" y="129.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">SLD 可信带</text>
<rect x="1090.25" y="112" width="111.75" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1146.125" y="129.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">MCMC 后验</text>
</g>
<text x="300" y="212.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">Mo 厚度  ·  边缘后验</text>
<text x="1033" y="211.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">候选解 01   /   示意数据</text>
<g data-name="plotgrid">
<path d="M367 287L367 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="367" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">2.64</text>
<path d="M470 287L470 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="470" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">2.68</text>
<path d="M573 287L573 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="573" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">2.72</text>
<path d="M676 287L676 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="676" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">2.76</text>
<path d="M779 287L779 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="779" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">2.80</text>
<path d="M882 287L882 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="882" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">2.84</text>
<path d="M985 287L985 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="985" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">2.88</text>
<path d="M1088 287L1088 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="1088" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">2.92</text>
<path d="M1191 287L1191 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="1191" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">2.96</text>
<path d="M367 691L1191 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="695.537" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">0</text>
<path d="M367 610.2L1191 610.2" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="614.737" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">3</text>
<path d="M367 529.4L1191 529.4" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="533.937" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">6</text>
<path d="M367 448.6L1191 448.6" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="453.137" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">9</text>
<path d="M367 367.8L1191 367.8" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="372.337" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">12</text>
<path d="M367 287L1191 287" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="291.537" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">15</text>
<path d="M367 287L367 691" fill="none" stroke="${c.edge}" stroke-width="1"/>
<path d="M367 691L1191 691" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="779" y="750.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">Mo 厚度  (nm)</text>
<g transform="translate(301 489)">
<g transform="rotate(-90)">
<text x="0" y="4.886" text-anchor="middle" font-size="14" font-weight="530" fill="${c.body}">概率密度  (nm⁻¹)</text>
</g></g>
</g>
<rect x="471" y="690.663" width="23.75" height="0.337" rx="2" fill="${c.blue}" fill-opacity="0.5"/>
<rect x="496.75" y="688.728" width="23.75" height="2.272" rx="2" fill="${c.blue}" fill-opacity="0.5"/>
<rect x="522.5" y="685.361" width="23.75" height="5.639" rx="2" fill="${c.blue}" fill-opacity="0.5"/>
<rect x="548.25" y="678.964" width="23.75" height="12.036" rx="2" fill="${c.blue}" fill-opacity="0.5"/>
<rect x="574" y="665.161" width="23.75" height="25.839" rx="2" fill="${c.blue}" fill-opacity="0.5"/>
<rect x="599.75" y="643.025" width="23.75" height="47.975" rx="2" fill="${c.blue}" fill-opacity="0.5"/>
<rect x="625.5" y="610.032" width="23.75" height="80.968" rx="2" fill="${c.blue}" fill-opacity="0.5"/>
<rect x="651.25" y="558.353" width="23.75" height="132.647" rx="2" fill="${c.blue}" fill-opacity="0.5"/>
<rect x="677" y="507.012" width="23.75" height="183.988" rx="2" fill="${c.blue}" fill-opacity="0.5"/>
<rect x="702.75" y="443.298" width="23.75" height="247.702" rx="2" fill="${c.blue}" fill-opacity="0.5"/>
<rect x="728.5" y="398.016" width="23.75" height="292.984" rx="2" fill="${c.blue}" fill-opacity="0.5"/>
<rect x="754.25" y="379.667" width="23.75" height="311.333" rx="2" fill="${c.blue}" fill-opacity="0.5"/>
<rect x="780" y="371.588" width="23.75" height="319.412" rx="2" fill="${c.blue}" fill-opacity="0.5"/>
<rect x="805.75" y="389.683" width="23.75" height="301.317" rx="2" fill="${c.blue}" fill-opacity="0.5"/>
<rect x="831.5" y="450.368" width="23.75" height="240.632" rx="2" fill="${c.blue}" fill-opacity="0.5"/>
<rect x="857.25" y="502.551" width="23.75" height="188.449" rx="2" fill="${c.blue}" fill-opacity="0.5"/>
<rect x="883" y="563.151" width="23.75" height="127.849" rx="2" fill="${c.blue}" fill-opacity="0.5"/>
<rect x="908.75" y="612.052" width="23.75" height="78.948" rx="2" fill="${c.blue}" fill-opacity="0.5"/>
<rect x="934.5" y="644.119" width="23.75" height="46.881" rx="2" fill="${c.blue}" fill-opacity="0.5"/>
<rect x="960.25" y="666.087" width="23.75" height="24.913" rx="2" fill="${c.blue}" fill-opacity="0.5"/>
<rect x="986" y="677.618" width="23.75" height="13.382" rx="2" fill="${c.blue}" fill-opacity="0.5"/>
<rect x="1011.75" y="686.792" width="23.75" height="4.208" rx="2" fill="${c.blue}" fill-opacity="0.5"/>
<rect x="1037.5" y="688.812" width="23.75" height="2.188" rx="2" fill="${c.blue}" fill-opacity="0.5"/>
<rect x="1063.25" y="690.074" width="23.75" height="0.926" rx="2" fill="${c.blue}" fill-opacity="0.5"/>
<rect x="1089" y="690.663" width="23.75" height="0.337" rx="2" fill="${c.blue}" fill-opacity="0.5"/>
<rect x="1114.75" y="690.916" width="23.75" height="0.084" rx="2" fill="${c.blue}" fill-opacity="0.5"/>
<rect x="1140.5" y="690.916" width="23.75" height="0.084" rx="2" fill="${c.blue}" fill-opacity="0.5"/>
<path d="M694.016 287L694.016 691" fill="none" stroke="${c.mute}" stroke-width="1.6" stroke-dasharray="6.4 6.4"/>
${c.dark ? `<g data-name="badge · #A9BDCD">` : `<g data-name="badge · #597080">`}
${c.dark ? `<rect x="670.016" y="245" width="48" height="24" rx="12" fill="#a9bdcd" fill-opacity="0.13"/>` : `<rect x="670.016" y="245" width="48" height="24" rx="12" fill="#597080" fill-opacity="0.079"/>`}
<text x="694.016" y="261.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.mute}">P16</text>
</g>
<path d="M779.285 287L779.285 691" fill="none" stroke="${c.accent}" stroke-width="1.6"/>
${c.dark ? `<g data-name="badge · #56DFCA">` : `<g data-name="badge · #007B73">`}
${c.dark ? `<rect x="755.285" y="245" width="48" height="24" rx="12" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="755.285" y="245" width="48" height="24" rx="12" fill="#007b73" fill-opacity="0.079"/>`}
<text x="779.285" y="261.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">P50</text>
</g>
<path d="M863.783 287L863.783 691" fill="none" stroke="${c.mute}" stroke-width="1.6" stroke-dasharray="6.4 6.4"/>
${c.dark ? `<g data-name="badge · #A9BDCD">` : `<g data-name="badge · #597080">`}
${c.dark ? `<rect x="839.783" y="245" width="48" height="24" rx="12" fill="#a9bdcd" fill-opacity="0.13"/>` : `<rect x="839.783" y="245" width="48" height="24" rx="12" fill="#597080" fill-opacity="0.079"/>`}
<text x="863.783" y="261.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.mute}">P84</text>
</g>
<g data-name="strip">
<rect x="300" y="813" width="904" height="88" rx="9" fill="${c.soft}"/>
<text x="318" y="840.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">P16</text>
<text x="317" y="877.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">2.7670 nm</text>
<path d="M601.333 832L601.333 882" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="619.333" y="840.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">P50  ·  中位</text>
<text x="618.333" y="877.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">2.8001 nm</text>
<path d="M902.667 832L902.667 882" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="920.667" y="840.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">P84</text>
<text x="919.667" y="877.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">2.8329 nm</text>
</g>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">分位数</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<g data-name="inp · 分析参数">
<text x="1273" y="175.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">分析参数</text>
<rect x="1273" y="188" width="304" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1285" y="211.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">Mo   /   厚度</text>
<path data-name="icon-chev" transform="translate(1551.5 199.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="pairs">
<text x="1273" y="291.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">样本数</text>
<text x="1575" y="291.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">32,000</text>
<text x="1273" y="342.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">采样链</text>
<text x="1575" y="342.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">32 walkers</text>
<text x="1273" y="393.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">步数 / 链</text>
<text x="1575" y="393.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">2,000</text>
<text x="1273" y="444.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">抽稀间隔</text>
<text x="1575" y="444.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">2</text>
</g>
<g data-name="info">
${c.dark ? `<rect x="1273" y="544" width="304" height="75" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="1273" y="544" width="304" height="75" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(1284.5 556.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1312" y="575.386" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">阅读分位数前，请先核对</text>
<text x="1312" y="597.386" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">收敛诊断和有效样本量。</text>
</g>
<g data-name="action · 查看收敛诊断">
<g data-name="btn · 查看收敛诊断">
<rect x="1273" y="888" width="304" height="38" rx="8" fill="${c.tint}"/>
<path data-name="icon-activity" transform="translate(1369.5 898.5) scale(0.708)" d="M2 12h5l3-8 4 16 3-8h5" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1437" y="911.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.accent}">查看收敛诊断</text>
</g>
</g>
`;

// 收敛与分位数
sheets["convergence"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-5}}
${c.dark ? `` : `<rect x="273" y="90" width="958" height="860" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="860" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="860" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="131.631" text-anchor="start" font-size="19" font-weight="620" fill="${c.ink}">不确定度分析</text>
<path d="M274 161L1230 161" fill="none" stroke="${c.stroke}" stroke-width="1"/>
${c.dark ? `<g data-name="badge · #56DFCA">` : `<g data-name="badge · #007B73">`}
${c.dark ? `<rect x="455" y="113" width="92" height="24" rx="12" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="455" y="113" width="92" height="24" rx="12" fill="#007b73" fill-opacity="0.079"/>`}
<text x="501" y="129.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">候选解 01</text>
</g>
<g data-name="tabs">
<rect x="752" y="109" width="453" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<text x="810.875" y="129.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">相关矩阵</text>
<text x="922.625" y="129.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">参数剖面</text>
<text x="1034.375" y="129.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">SLD 可信带</text>
<rect x="1090.25" y="112" width="111.75" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1146.125" y="129.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">MCMC 后验</text>
</g>
<text x="300" y="212.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">采样轨迹与收敛读数</text>
<text x="1033" y="211.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">候选解 01   /   示意数据</text>
<path d="M301 253L319 253" fill="none" stroke="${c.accent}" stroke-width="2.5"/>
<text x="327" y="257.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">4 条代表链</text>
<path d="M463 253L481 253" fill="none" stroke="${c.orange}" stroke-width="2.5"/>
<text x="489" y="257.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">预热阶段</text>
<g data-name="plotgrid">
<path d="M367 287L367 565" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="367" y="590.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">-500</text>
<path d="M531.8 287L531.8 565" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="531.8" y="590.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">0</text>
<path d="M696.6 287L696.6 565" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="696.6" y="590.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">500</text>
<path d="M861.4 287L861.4 565" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="861.4" y="590.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">1000</text>
<path d="M1026.2 287L1026.2 565" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="1026.2" y="590.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">1500</text>
<path d="M1191 287L1191 565" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="1191" y="590.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">2000</text>
<path d="M367 565L1191 565" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="569.537" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">2.6</text>
<path d="M367 495.5L1191 495.5" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="500.037" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">2.7</text>
<path d="M367 426L1191 426" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="430.537" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">2.8</text>
<path d="M367 356.5L1191 356.5" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="361.037" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">2.9</text>
<path d="M367 287L1191 287" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="291.537" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">3.0</text>
<path d="M367 287L367 565" fill="none" stroke="${c.edge}" stroke-width="1"/>
<path d="M367 565L1191 565" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="779" y="624.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">步数   /   0 为正式采样起点</text>
<g transform="translate(301 426)">
<g transform="rotate(-90)">
<text x="0" y="4.886" text-anchor="middle" font-size="14" font-weight="530" fill="${c.body}">Mo 厚度  (nm)</text>
</g></g>
</g>
<rect x="367" y="287" width="164.8" height="278" fill="${c.orange}" fill-opacity="0.13"/>
<path d="M531.8 287L531.8 565" fill="none" stroke="${c.orange}" stroke-width="1.5" stroke-dasharray="6 6"/>
<polyline points="{{p53}}" fill="none" stroke="${c.blue}" stroke-opacity="0.67" stroke-width="1.35"/>
<polyline points="{{p54}}" fill="none" stroke="${c.lav}" stroke-opacity="0.67" stroke-width="1.35"/>
<polyline points="{{p55}}" fill="none" stroke="${c.orange}" stroke-opacity="0.67" stroke-width="1.35"/>
<polyline points="{{p56}}" fill="none" stroke="${c.accent}" stroke-opacity="0.67" stroke-width="1.35"/>
<g data-name="table">
<rect x="300" y="668" width="904" height="218" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="301" y="669" width="902" height="37" rx="7" fill="${c.soft}"/>
<text x="314" y="691.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">参数</text>
<text x="661" y="691.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">P16</text>
<text x="804" y="691.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">P50</text>
<text x="928" y="691.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">P84</text>
<text x="1067" y="691.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">split-R̂</text>
<text x="1190" y="691.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">ESS</text>
<rect x="301" y="706" width="902" height="60" fill="${c.tint}"/>
<rect x="300" y="712" width="3" height="48" rx="1" fill="${c.accent}"/>
<path d="M301 706L1203 706" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="740.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo 厚度  (nm)</text>
<text x="661" y="740.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.767</text>
<text x="804" y="740.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.800</text>
<text x="928" y="740.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.833</text>
<text x="1067" y="740.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">1.006</text>
<text x="1190" y="740.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2,804</text>
<path d="M301 766L1203 766" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="800.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Si 厚度  (nm)</text>
<text x="661" y="800.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">4.168</text>
<text x="804" y="800.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">4.201</text>
<text x="928" y="800.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">4.233</text>
<text x="1067" y="800.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">1.009</text>
<text x="1190" y="800.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2,165</text>
<path d="M301 826L1203 826" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="860.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo 密度  (g/cm³)</text>
<text x="661" y="860.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">9.797</text>
<text x="804" y="860.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">9.869</text>
<text x="928" y="860.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">9.941</text>
<text x="1067" y="860.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">1.008</text>
<text x="1190" y="860.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2,458</text>
</g>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">收敛诊断</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<g data-name="pairs">
<text x="1273" y="184.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">walkers</text>
<text x="1575" y="184.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">32</text>
<text x="1273" y="244.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">步数 / 链</text>
<text x="1575" y="244.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">2,000</text>
<text x="1273" y="304.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">接受率</text>
<text x="1575" y="304.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">0.31</text>
<text x="1273" y="364.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">split-R̂ 最大值</text>
<text x="1575" y="364.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">1.009</text>
<text x="1273" y="424.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">ESS 最小值</text>
<text x="1575" y="424.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">2,165</text>
<text x="1273" y="484.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">预热步数</text>
<text x="1575" y="484.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">500</text>
</g>
<g data-name="info">
${c.dark ? `<rect x="1273" y="568" width="304" height="75" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="1273" y="568" width="304" height="75" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(1284.5 580.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1312" y="599.386" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">收敛读数只描述当前采样。</text>
<text x="1312" y="621.386" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">原拟合判定保持不变。</text>
</g>
`;

// Bootstrap 重采样
sheets["bootstrap"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-5}}
${c.dark ? `` : `<rect x="273" y="90" width="958" height="860" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="860" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="860" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="131.631" text-anchor="start" font-size="19" font-weight="620" fill="${c.ink}">不确定度分析</text>
<path d="M274 161L1230 161" fill="none" stroke="${c.stroke}" stroke-width="1"/>
${c.dark ? `<g data-name="badge · #56DFCA">` : `<g data-name="badge · #007B73">`}
${c.dark ? `<rect x="455" y="113" width="92" height="24" rx="12" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="455" y="113" width="92" height="24" rx="12" fill="#007b73" fill-opacity="0.079"/>`}
<text x="501" y="129.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">候选解 01</text>
</g>
<g data-name="tabs">
<rect x="752" y="109" width="453" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<text x="810.875" y="129.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">相关矩阵</text>
<text x="922.625" y="129.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">参数剖面</text>
<text x="1034.375" y="129.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">SLD 可信带</text>
<rect x="1090.25" y="112" width="111.75" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1146.125" y="129.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">MCMC 后验</text>
</g>
<text x="300" y="212.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">Bootstrap  ·  自助抽样</text>
<text x="1033" y="211.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">候选解 01   /   示意数据</text>
<g data-name="plotgrid">
<path d="M367 287L367 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="367" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">2.64</text>
<path d="M470 287L470 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="470" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">2.68</text>
<path d="M573 287L573 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="573" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">2.72</text>
<path d="M676 287L676 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="676" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">2.76</text>
<path d="M779 287L779 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="779" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">2.80</text>
<path d="M882 287L882 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="882" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">2.84</text>
<path d="M985 287L985 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="985" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">2.88</text>
<path d="M1088 287L1088 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="1088" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">2.92</text>
<path d="M1191 287L1191 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="1191" y="716.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">2.96</text>
<path d="M367 691L1191 691" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="695.537" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">0</text>
<path d="M367 610.2L1191 610.2" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="614.737" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">3</text>
<path d="M367 529.4L1191 529.4" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="533.937" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">6</text>
<path d="M367 448.6L1191 448.6" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="453.137" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">9</text>
<path d="M367 367.8L1191 367.8" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="372.337" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">12</text>
<path d="M367 287L1191 287" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="354" y="291.537" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">15</text>
<path d="M367 287L367 691" fill="none" stroke="${c.edge}" stroke-width="1"/>
<path d="M367 691L1191 691" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="779" y="750.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">Mo 厚度  (nm)</text>
<g transform="translate(301 489)">
<g transform="rotate(-90)">
<text x="0" y="4.886" text-anchor="middle" font-size="14" font-weight="530" fill="${c.body}">概率密度  (nm⁻¹)</text>
</g></g>
</g>
<rect x="464.941" y="676.4" width="46.471" height="14.6" rx="2" fill="${c.lav}" fill-opacity="0.5"/>
<rect x="513.412" y="654.499" width="46.471" height="36.501" rx="2" fill="${c.lav}" fill-opacity="0.5"/>
<rect x="561.882" y="639.899" width="46.471" height="51.101" rx="2" fill="${c.lav}" fill-opacity="0.5"/>
<rect x="610.353" y="544.997" width="46.471" height="146.003" rx="2" fill="${c.lav}" fill-opacity="0.5"/>
<rect x="658.824" y="530.396" width="46.471" height="160.604" rx="2" fill="${c.lav}" fill-opacity="0.5"/>
<rect x="707.294" y="493.895" width="46.471" height="197.105" rx="2" fill="${c.lav}" fill-opacity="0.5"/>
<rect x="755.765" y="450.094" width="46.471" height="240.906" rx="2" fill="${c.lav}" fill-opacity="0.5"/>
<rect x="804.235" y="450.094" width="46.471" height="240.906" rx="2" fill="${c.lav}" fill-opacity="0.5"/>
<rect x="852.706" y="501.196" width="46.471" height="189.804" rx="2" fill="${c.lav}" fill-opacity="0.5"/>
<rect x="901.176" y="610.698" width="46.471" height="80.302" rx="2" fill="${c.lav}" fill-opacity="0.5"/>
<rect x="949.647" y="647.199" width="46.471" height="43.801" rx="2" fill="${c.lav}" fill-opacity="0.5"/>
<rect x="998.118" y="669.099" width="46.471" height="21.901" rx="2" fill="${c.lav}" fill-opacity="0.5"/>
<rect x="1095.059" y="683.7" width="46.471" height="7.3" rx="2" fill="${c.lav}" fill-opacity="0.5"/>
<path d="M650.321 287L650.321 691" fill="none" stroke="${c.mute}" stroke-width="1.6" stroke-dasharray="6.4 6.4"/>
${c.dark ? `<g data-name="badge · #A9BDCD">` : `<g data-name="badge · #597080">`}
${c.dark ? `<rect x="626.321" y="245" width="48" height="24" rx="12" fill="#a9bdcd" fill-opacity="0.13"/>` : `<rect x="626.321" y="245" width="48" height="24" rx="12" fill="#597080" fill-opacity="0.079"/>`}
<text x="650.321" y="261.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.mute}">P16</text>
</g>
<path d="M779.191 287L779.191 691" fill="none" stroke="${c.accent}" stroke-width="1.6"/>
${c.dark ? `<g data-name="badge · #56DFCA">` : `<g data-name="badge · #007B73">`}
${c.dark ? `<rect x="755.191" y="245" width="48" height="24" rx="12" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="755.191" y="245" width="48" height="24" rx="12" fill="#007b73" fill-opacity="0.079"/>`}
<text x="779.191" y="261.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">P50</text>
</g>
<path d="M876.647 287L876.647 691" fill="none" stroke="${c.mute}" stroke-width="1.6" stroke-dasharray="6.4 6.4"/>
${c.dark ? `<g data-name="badge · #A9BDCD">` : `<g data-name="badge · #597080">`}
${c.dark ? `<rect x="852.647" y="245" width="48" height="24" rx="12" fill="#a9bdcd" fill-opacity="0.13"/>` : `<rect x="852.647" y="245" width="48" height="24" rx="12" fill="#597080" fill-opacity="0.079"/>`}
<text x="876.647" y="261.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.mute}">P84</text>
</g>
<g data-name="strip">
<rect x="300" y="813" width="904" height="88" rx="9" fill="${c.soft}"/>
<text x="318" y="840.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">P16</text>
<text x="317" y="877.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">2.7500 nm</text>
<path d="M601.333 832L601.333 882" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="619.333" y="840.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">P50  ·  中位</text>
<text x="618.333" y="877.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">2.8001 nm</text>
<path d="M902.667 832L902.667 882" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="920.667" y="840.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">P84</text>
<text x="919.667" y="877.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">2.8379 nm</text>
</g>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">重采样诊断</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<g data-name="inp · 分析参数">
<text x="1273" y="175.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">分析参数</text>
<rect x="1273" y="188" width="304" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1285" y="211.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">Mo   /   厚度</text>
<path data-name="icon-chev" transform="translate(1551.5 199.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="pairs">
<text x="1273" y="291.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">重采样次数</text>
<text x="1575" y="291.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">200</text>
<text x="1273" y="342.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">有效次数</text>
<text x="1575" y="342.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">196</text>
<text x="1273" y="393.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">失败率</text>
<text x="1575" y="393.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">2.0%</text>
<text x="1273" y="444.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">边界命中</text>
<text x="1575" y="444.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">3 / 196</text>
</g>
<g data-name="info">
${c.dark ? `<rect x="1273" y="544" width="304" height="75" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="1273" y="544" width="304" height="75" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(1284.5 556.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1312" y="575.386" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">显示当前候选的重采样证据。</text>
<text x="1312" y="597.386" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">失败的 4 次未进入分位数。</text>
</g>
<g data-name="action · 查看推断证据">
<g data-name="btn · 查看推断证据">
<rect x="1273" y="888" width="304" height="38" rx="8" fill="${c.tint}"/>
<path data-name="icon-activity" transform="translate(1369.5 898.5) scale(0.708)" d="M2 12h5l3-8 4 16 3-8h5" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1437" y="911.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.accent}">查看推断证据</text>
</g>
</g>
`;

// 只读推断证据
sheets["evidence"] = c => `
<g data-layer="backdrop">
{{correlation}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="359" y="172.3" width="882" height="668.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="360" y="172.85" width="880" height="666.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="361" y="173.4" width="878" height="665.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="362" y="173.95" width="876" height="664.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="363" y="174.5" width="874" height="663" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="364" y="175.05" width="872" height="661.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="365" y="175.6" width="870" height="660.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="366" y="176.15" width="868" height="659.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="367" y="176.7" width="866" height="657.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="368" y="177.25" width="864" height="656.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="369" y="177.8" width="862" height="655.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="370" y="178.35" width="860" height="653.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="371" y="178.9" width="858" height="652.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="372" y="179.45" width="856" height="651.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="373" y="175" width="854" height="650" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(405 175)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-bell" transform="translate(10.5 36.5) scale(0.958)" d="M2 19c7 0 5-15 10-15s3 15 10 15M12 8v2m0 3v2m0 3v2" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">推断证据</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">mo-si-periodic   /   候选解 01   /   只读</text>
<path data-name="icon-x" transform="translate(761 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L822 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 574L822 574" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 关闭">
<g data-name="btn · 关闭">
<rect x="682" y="593" width="108" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="736" y="616.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">关闭</text>
</g>
</g>
<text x="0" y="616.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">候选证据   ·   示意</text>
<g data-name="table">
<rect x="0" y="124" width="790" height="298" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="1" y="125" width="788" height="37" rx="7" fill="${c.soft}"/>
<text x="14" y="147.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">证据来源</text>
<text x="216" y="147.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">读数或说明</text>
<text x="609" y="147.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">状态</text>
<path d="M1 162L789 162" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="14" y="199.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">参数相关矩阵</text>
<text x="216" y="199.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo 厚度与密度呈负相关</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="604" y="182.5" width="177" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="604" y="182.5" width="177" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="692.5" y="198.688" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">可查看</text>
</g>
<path d="M1 227L789 227" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="14" y="264.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">参数剖面</text>
<text x="216" y="264.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo 厚度   ·   两侧闭合</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="604" y="247.5" width="177" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="604" y="247.5" width="177" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="692.5" y="263.688" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">已完成</text>
</g>
<path d="M1 292L789 292" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="14" y="329.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Bootstrap</text>
<text x="216" y="329.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">未生成重采样报告</text>
${c.dark ? `<g data-name="badge · #D1DFEC">` : `<g data-name="badge · #334C5C">`}
${c.dark ? `<rect x="604" y="312.5" width="177" height="24" rx="12" fill="#d1dfec" fill-opacity="0.13"/>` : `<rect x="604" y="312.5" width="177" height="24" rx="12" fill="#334c5c" fill-opacity="0.079"/>`}
<text x="692.5" y="328.688" text-anchor="middle" font-size="12" font-weight="550" fill="${c.body}">未运行</text>
</g>
<path d="M1 357L789 357" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="14" y="394.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">MCMC</text>
<text x="216" y="394.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">尚无后验分位数</text>
${c.dark ? `<g data-name="badge · #D1DFEC">` : `<g data-name="badge · #334C5C">`}
${c.dark ? `<rect x="604" y="377.5" width="177" height="24" rx="12" fill="#d1dfec" fill-opacity="0.13"/>` : `<rect x="604" y="377.5" width="177" height="24" rx="12" fill="#334c5c" fill-opacity="0.079"/>`}
<text x="692.5" y="393.688" text-anchor="middle" font-size="12" font-weight="550" fill="${c.body}">未运行</text>
</g>
</g>
<g data-name="info">
${c.dark ? `<rect x="0" y="457" width="790" height="77" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="0" y="457" width="790" height="77" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 469.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="39" y="500.386" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">这里可查看当前候选的已有证据。开启高级选项后可配置 MCMC。</text>
</g>
</g>
</g>
`;

// 配置 MCMC
sheets["mcmc"] = c => `
<g data-layer="backdrop">
{{correlation}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="359" y="172.3" width="882" height="668.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="360" y="172.85" width="880" height="666.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="361" y="173.4" width="878" height="665.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="362" y="173.95" width="876" height="664.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="363" y="174.5" width="874" height="663" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="364" y="175.05" width="872" height="661.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="365" y="175.6" width="870" height="660.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="366" y="176.15" width="868" height="659.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="367" y="176.7" width="866" height="657.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="368" y="177.25" width="864" height="656.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="369" y="177.8" width="862" height="655.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="370" y="178.35" width="860" height="653.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="371" y="178.9" width="858" height="652.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="372" y="179.45" width="856" height="651.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="373" y="175" width="854" height="650" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(405 175)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-bell" transform="translate(10.5 36.5) scale(0.958)" d="M2 19c7 0 5-15 10-15s3 15 10 15M12 8v2m0 3v2m0 3v2" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">不确定度分析</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">mo-si-periodic   /   候选解 01   /   高级选项</text>
<path data-name="icon-x" transform="translate(761 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L822 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 574L822 574" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 运行 MCMC">
<g data-name="btn · 运行 MCMC">
<rect x="674" y="593" width="116" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="732" y="616.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">运行 MCMC</text>
</g>
</g>
<g data-name="action · 关闭">
<g data-name="btn · 关闭">
<rect x="571" y="593" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="616.5" y="616.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">关闭</text>
</g>
</g>
<text x="0" y="616.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">候选证据   ·   示意</text>
<g data-name="strip">
<rect x="0" y="127" width="790" height="88" rx="9" fill="${c.soft}"/>
<text x="18" y="154.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">自由参数</text>
<text x="17" y="191.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">13</text>
<path d="M263.333 146L263.333 196" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="281.333" y="154.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">最少 walkers</text>
<text x="280.333" y="191.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">28</text>
<path d="M526.667 146L526.667 196" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="544.667" y="154.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">当前候选</text>
<text x="543.667" y="191.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">01  ·  有效</text>
</g>
<g data-name="inp · 采样链  walkers">
<text x="0" y="260.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">采样链  walkers</text>
<rect x="0" y="273" width="385" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="296.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">32</text>
</g>
<g data-name="inp · 预热步数  burn-in">
<text x="405" y="260.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">预热步数  burn-in</text>
<rect x="405" y="273" width="385" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="417" y="296.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">500</text>
</g>
<g data-name="inp · 正式步数  production">
<text x="0" y="340.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">正式步数  production</text>
<rect x="0" y="353" width="385" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="376.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">2,000</text>
</g>
<g data-name="inp · 抽稀间隔  thin">
<text x="405" y="340.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">抽稀间隔  thin</text>
<rect x="405" y="353" width="385" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="417" y="376.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">2</text>
</g>
<g data-name="info">
${c.dark ? `<rect x="0" y="449" width="790" height="76" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="0" y="449" width="790" height="76" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 461.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="39" y="491.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">walkers 最小值为 2 × 自由参数数目 + 2。当前配置符合要求。</text>
</g>
</g>
</g>
`;

// 采样链数不足
sheets["walkers"] = c => `
<g data-layer="backdrop">
{{correlation}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="359" y="172.3" width="882" height="668.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="360" y="172.85" width="880" height="666.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="361" y="173.4" width="878" height="665.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="362" y="173.95" width="876" height="664.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="363" y="174.5" width="874" height="663" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="364" y="175.05" width="872" height="661.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="365" y="175.6" width="870" height="660.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="366" y="176.15" width="868" height="659.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="367" y="176.7" width="866" height="657.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="368" y="177.25" width="864" height="656.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="369" y="177.8" width="862" height="655.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="370" y="178.35" width="860" height="653.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="371" y="178.9" width="858" height="652.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="372" y="179.45" width="856" height="651.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="373" y="175" width="854" height="650" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(405 175)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-bell" transform="translate(10.5 36.5) scale(0.958)" d="M2 19c7 0 5-15 10-15s3 15 10 15M12 8v2m0 3v2m0 3v2" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">检查采样配置</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">mo-si-periodic   /   候选解 01   /   高级选项</text>
<path data-name="icon-x" transform="translate(761 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L822 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 574L822 574" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 运行 MCMC">
<rect x="674" y="593" width="116" height="38" rx="8" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="732" y="616.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.subtle}">运行 MCMC</text>
</g>
<g data-name="action · 关闭">
<g data-name="btn · 关闭">
<rect x="571" y="593" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="616.5" y="616.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">关闭</text>
</g>
</g>
<text x="0" y="616.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">候选证据   ·   示意</text>
<g data-name="strip">
<rect x="0" y="127" width="790" height="88" rx="9" fill="${c.soft}"/>
<text x="18" y="154.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">自由参数</text>
<text x="17" y="191.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">13</text>
<path d="M263.333 146L263.333 196" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="281.333" y="154.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">最少 walkers</text>
<text x="280.333" y="191.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">28</text>
<path d="M526.667 146L526.667 196" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="544.667" y="154.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">当前候选</text>
<text x="543.667" y="191.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">01  ·  有效</text>
</g>
<g data-name="inp · 采样链  walkers">
<text x="0" y="260.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">采样链  walkers</text>
<rect x="0" y="273" width="385" height="38" rx="7" fill="${c.base}" stroke="${c.danger}" stroke-width="1"/>
<text x="12" y="296.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">20</text>
</g>
<g data-name="inp · 预热步数  burn-in">
<text x="405" y="260.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">预热步数  burn-in</text>
<rect x="405" y="273" width="385" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="417" y="296.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">500</text>
</g>
<g data-name="inp · 正式步数  production">
<text x="0" y="340.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">正式步数  production</text>
<rect x="0" y="353" width="385" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="376.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">2,000</text>
</g>
<g data-name="inp · 抽稀间隔  thin">
<text x="405" y="340.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">抽稀间隔  thin</text>
<rect x="405" y="353" width="385" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="417" y="376.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">2</text>
</g>
<g data-name="info">
${c.dark ? `<rect x="0" y="449" width="790" height="76" rx="8" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="0" y="449" width="790" height="76" rx="8" fill="#b93e43" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 461.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.danger}" stroke-width="2"/>
<text x="39" y="491.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.danger}">13 个自由参数至少需要 28 条采样链。请增大 walkers。</text>
</g>
</g>
</g>
`;

// 采样运行中
sheets["sampling"] = c => `
<g data-layer="backdrop">
{{correlation}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="359" y="172.3" width="882" height="668.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="360" y="172.85" width="880" height="666.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="361" y="173.4" width="878" height="665.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="362" y="173.95" width="876" height="664.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="363" y="174.5" width="874" height="663" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="364" y="175.05" width="872" height="661.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="365" y="175.6" width="870" height="660.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="366" y="176.15" width="868" height="659.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="367" y="176.7" width="866" height="657.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="368" y="177.25" width="864" height="656.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="369" y="177.8" width="862" height="655.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="370" y="178.35" width="860" height="653.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="371" y="178.9" width="858" height="652.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="372" y="179.45" width="856" height="651.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="373" y="175" width="854" height="650" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(405 175)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-bell" transform="translate(10.5 36.5) scale(0.958)" d="M2 19c7 0 5-15 10-15s3 15 10 15M12 8v2m0 3v2m0 3v2" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">正在运行 MCMC</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">mo-si-periodic   /   候选解 01   /   高级选项</text>
<path data-name="icon-x" transform="translate(761 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L822 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 574L822 574" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 取消采样">
<g data-name="btn · 取消采样">
<rect x="682" y="593" width="108" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="736" y="616.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">取消采样</text>
</g>
</g>
<text x="0" y="616.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">候选证据   ·   示意</text>
<g data-name="strip">
<rect x="0" y="127" width="790" height="88" rx="9" fill="${c.soft}"/>
<text x="18" y="154.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">自由参数</text>
<text x="17" y="191.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">13</text>
<path d="M263.333 146L263.333 196" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="281.333" y="154.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">最少 walkers</text>
<text x="280.333" y="191.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">28</text>
<path d="M526.667 146L526.667 196" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="544.667" y="154.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">当前候选</text>
<text x="543.667" y="191.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">01  ·  有效</text>
</g>
<g data-name="inp · 采样链  walkers">
<text x="0" y="260.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">采样链  walkers</text>
<rect x="0" y="273" width="385" height="38" rx="7" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="296.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">32</text>
</g>
<g data-name="inp · 预热步数  burn-in">
<text x="405" y="260.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">预热步数  burn-in</text>
<rect x="405" y="273" width="385" height="38" rx="7" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="417" y="296.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">500</text>
</g>
<g data-name="inp · 正式步数  production">
<text x="0" y="340.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">正式步数  production</text>
<rect x="0" y="353" width="385" height="38" rx="7" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="376.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">2,000</text>
</g>
<g data-name="inp · 抽稀间隔  thin">
<text x="405" y="340.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">抽稀间隔  thin</text>
<rect x="405" y="353" width="385" height="38" rx="7" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="417" y="376.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">2</text>
</g>
<text x="0" y="446.235" text-anchor="start" font-size="15" font-weight="570" fill="${c.ink}">正式采样   ·   1,260 / 2,000 步</text>
<text x="790" y="446.235" text-anchor="end" font-size="15" font-weight="600" font-family="Menlo, Consolas, monospace" fill="${c.accent}">63%</text>
<rect x="0" y="469" width="790" height="7" rx="3" fill="${c.stroke}"/>
<rect x="0" y="469" width="497.7" height="7" rx="3" fill="${c.accent}"/>
<text x="0" y="522.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">取消后恢复到启动采样前的项目。</text>
</g>
</g>
`;

// 采样结束
sheets["sampled"] = c => `
<g data-layer="backdrop">
{{correlation}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="359" y="172.3" width="882" height="668.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="360" y="172.85" width="880" height="666.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="361" y="173.4" width="878" height="665.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="362" y="173.95" width="876" height="664.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="363" y="174.5" width="874" height="663" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="364" y="175.05" width="872" height="661.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="365" y="175.6" width="870" height="660.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="366" y="176.15" width="868" height="659.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="367" y="176.7" width="866" height="657.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="368" y="177.25" width="864" height="656.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="369" y="177.8" width="862" height="655.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="370" y="178.35" width="860" height="653.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="371" y="178.9" width="858" height="652.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="372" y="179.45" width="856" height="651.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="373" y="175" width="854" height="650" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(405 175)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-bell" transform="translate(10.5 36.5) scale(0.958)" d="M2 19c7 0 5-15 10-15s3 15 10 15M12 8v2m0 3v2m0 3v2" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">MCMC 采样完成</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">mo-si-periodic   /   候选解 01   /   高级选项</text>
<path data-name="icon-x" transform="translate(761 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L822 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 574L822 574" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 查看后验">
<g data-name="btn · 查看后验">
<rect x="682" y="593" width="108" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="736" y="616.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">查看后验</text>
</g>
</g>
<g data-name="action · 关闭">
<g data-name="btn · 关闭">
<rect x="579" y="593" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="624.5" y="616.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">关闭</text>
</g>
</g>
<text x="0" y="616.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">候选证据   ·   示意</text>
<g data-name="strip">
<rect x="0" y="127" width="790" height="88" rx="9" fill="${c.soft}"/>
<text x="18" y="154.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">自由参数</text>
<text x="17" y="191.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">13</text>
<path d="M263.333 146L263.333 196" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="281.333" y="154.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">最少 walkers</text>
<text x="280.333" y="191.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">28</text>
<path d="M526.667 146L526.667 196" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="544.667" y="154.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">当前候选</text>
<text x="543.667" y="191.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">01  ·  有效</text>
</g>
<g data-name="inp · 采样链  walkers">
<text x="0" y="260.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">采样链  walkers</text>
<rect x="0" y="273" width="385" height="38" rx="7" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="296.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">32</text>
</g>
<g data-name="inp · 预热步数  burn-in">
<text x="405" y="260.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">预热步数  burn-in</text>
<rect x="405" y="273" width="385" height="38" rx="7" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="417" y="296.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">500</text>
</g>
<g data-name="inp · 正式步数  production">
<text x="0" y="340.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">正式步数  production</text>
<rect x="0" y="353" width="385" height="38" rx="7" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="376.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">2,000</text>
</g>
<g data-name="inp · 抽稀间隔  thin">
<text x="405" y="340.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">抽稀间隔  thin</text>
<rect x="405" y="353" width="385" height="38" rx="7" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="417" y="376.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">2</text>
</g>
<text x="0" y="446.235" text-anchor="start" font-size="15" font-weight="570" fill="${c.ink}">已附加候选报告   ·   32,000 个样本</text>
<text x="790" y="446.235" text-anchor="end" font-size="15" font-weight="600" font-family="Menlo, Consolas, monospace" fill="${c.accent}">100%</text>
<rect x="0" y="469" width="790" height="7" rx="3" fill="${c.stroke}"/>
<rect x="0" y="469" width="790" height="7" rx="3" fill="${c.accent}"/>
<text x="0" y="522.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">完成采样后请先查看收敛诊断。拟合判定保持不变。</text>
</g>
</g>
`;

// 证据不可用
sheets["no-evidence"] = c => `
<g data-layer="backdrop">
{{correlation}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="359" y="172.3" width="882" height="668.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="360" y="172.85" width="880" height="666.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="361" y="173.4" width="878" height="665.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="362" y="173.95" width="876" height="664.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="363" y="174.5" width="874" height="663" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="364" y="175.05" width="872" height="661.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="365" y="175.6" width="870" height="660.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="366" y="176.15" width="868" height="659.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="367" y="176.7" width="866" height="657.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="368" y="177.25" width="864" height="656.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="369" y="177.8" width="862" height="655.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="370" y="178.35" width="860" height="653.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="371" y="178.9" width="858" height="652.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="372" y="179.45" width="856" height="651.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="373" y="175" width="854" height="650" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(405 175)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-bell" transform="translate(10.5 36.5) scale(0.958)" d="M2 19c7 0 5-15 10-15s3 15 10 15M12 8v2m0 3v2m0 3v2" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">推断证据不可用</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">mo-si-periodic   /   候选解 02   /   只读</text>
<path data-name="icon-x" transform="translate(761 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L822 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 574L822 574" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 关闭">
<g data-name="btn · 关闭">
<rect x="682" y="593" width="108" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="736" y="616.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">关闭</text>
</g>
</g>
<text x="0" y="616.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">候选证据   ·   示意</text>
<g data-name="table">
<rect x="0" y="124" width="790" height="298" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="1" y="125" width="788" height="37" rx="7" fill="${c.soft}"/>
<text x="14" y="147.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">证据来源</text>
<text x="216" y="147.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">读数或说明</text>
<text x="609" y="147.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">状态</text>
<path d="M1 162L789 162" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="14" y="199.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">参数相关矩阵</text>
<text x="216" y="199.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">当前候选无协方差</text>
${c.dark ? `<g data-name="badge · #FFBD71">` : `<g data-name="badge · #A15312">`}
${c.dark ? `<rect x="604" y="182.5" width="177" height="24" rx="12" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="604" y="182.5" width="177" height="24" rx="12" fill="#a15312" fill-opacity="0.079"/>`}
<text x="692.5" y="198.688" text-anchor="middle" font-size="12" font-weight="550" fill="${c.warn}">不可用</text>
</g>
<path d="M1 227L789 227" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="14" y="264.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">参数剖面</text>
<text x="216" y="264.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">缺少该候选的剖面</text>
${c.dark ? `<g data-name="badge · #FFBD71">` : `<g data-name="badge · #A15312">`}
${c.dark ? `<rect x="604" y="247.5" width="177" height="24" rx="12" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="604" y="247.5" width="177" height="24" rx="12" fill="#a15312" fill-opacity="0.079"/>`}
<text x="692.5" y="263.688" text-anchor="middle" font-size="12" font-weight="550" fill="${c.warn}">不可用</text>
</g>
<path d="M1 292L789 292" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="14" y="329.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Bootstrap</text>
<text x="216" y="329.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">未生成重采样报告</text>
${c.dark ? `<g data-name="badge · #D1DFEC">` : `<g data-name="badge · #334C5C">`}
${c.dark ? `<rect x="604" y="312.5" width="177" height="24" rx="12" fill="#d1dfec" fill-opacity="0.13"/>` : `<rect x="604" y="312.5" width="177" height="24" rx="12" fill="#334c5c" fill-opacity="0.079"/>`}
<text x="692.5" y="328.688" text-anchor="middle" font-size="12" font-weight="550" fill="${c.body}">未运行</text>
</g>
<path d="M1 357L789 357" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="14" y="394.386" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">MCMC</text>
<text x="216" y="394.386" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">尚无后验分位数</text>
${c.dark ? `<g data-name="badge · #D1DFEC">` : `<g data-name="badge · #334C5C">`}
${c.dark ? `<rect x="604" y="377.5" width="177" height="24" rx="12" fill="#d1dfec" fill-opacity="0.13"/>` : `<rect x="604" y="377.5" width="177" height="24" rx="12" fill="#334c5c" fill-opacity="0.079"/>`}
<text x="692.5" y="393.688" text-anchor="middle" font-size="12" font-weight="550" fill="${c.body}">未运行</text>
</g>
</g>
<g data-name="info">
${c.dark ? `<rect x="0" y="457" width="790" height="77" rx="8" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="0" y="457" width="790" height="77" rx="8" fill="#a15312" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 469.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.warn}" stroke-width="2"/>
<text x="39" y="489.386" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.warn}">候选 02 缺少自己的不确定度证据，无法从此候选开始采样。</text>
<text x="39" y="511.386" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.warn}">请返回结果选择有证据的候选。</text>
</g>
</g>
</g>
`;

// 采样异常
sheets["chain-error"] = c => `
<g data-layer="backdrop">
{{correlation}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="359" y="172.3" width="882" height="668.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="360" y="172.85" width="880" height="666.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="361" y="173.4" width="878" height="665.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="362" y="173.95" width="876" height="664.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="363" y="174.5" width="874" height="663" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="364" y="175.05" width="872" height="661.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="365" y="175.6" width="870" height="660.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="366" y="176.15" width="868" height="659.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="367" y="176.7" width="866" height="657.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="368" y="177.25" width="864" height="656.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="369" y="177.8" width="862" height="655.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="370" y="178.35" width="860" height="653.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="371" y="178.9" width="858" height="652.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="372" y="179.45" width="856" height="651.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="373" y="175" width="854" height="650" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(405 175)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-bell" transform="translate(10.5 36.5) scale(0.958)" d="M2 19c7 0 5-15 10-15s3 15 10 15M12 8v2m0 3v2m0 3v2" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">MCMC 采样失败</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">mo-si-periodic   /   候选解 01   /   高级选项</text>
<path data-name="icon-x" transform="translate(761 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L822 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 574L822 574" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 重新配置">
<g data-name="btn · 重新配置">
<rect x="682" y="593" width="108" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="736" y="616.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">重新配置</text>
</g>
</g>
<g data-name="action · 关闭">
<g data-name="btn · 关闭">
<rect x="579" y="593" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="624.5" y="616.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">关闭</text>
</g>
</g>
<text x="0" y="616.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">候选证据   ·   示意</text>
<g data-name="strip">
<rect x="0" y="127" width="790" height="88" rx="9" fill="${c.soft}"/>
<text x="18" y="154.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">自由参数</text>
<text x="17" y="191.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">13</text>
<path d="M263.333 146L263.333 196" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="281.333" y="154.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">最少 walkers</text>
<text x="280.333" y="191.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">28</text>
<path d="M526.667 146L526.667 196" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="544.667" y="154.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">当前候选</text>
<text x="543.667" y="191.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">01  ·  有效</text>
</g>
<g data-name="inp · 采样链  walkers">
<text x="0" y="260.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">采样链  walkers</text>
<rect x="0" y="273" width="385" height="38" rx="7" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="296.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">32</text>
</g>
<g data-name="inp · 预热步数  burn-in">
<text x="405" y="260.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">预热步数  burn-in</text>
<rect x="405" y="273" width="385" height="38" rx="7" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="417" y="296.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">500</text>
</g>
<g data-name="inp · 正式步数  production">
<text x="0" y="340.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">正式步数  production</text>
<rect x="0" y="353" width="385" height="38" rx="7" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="376.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">2,000</text>
</g>
<g data-name="inp · 抽稀间隔  thin">
<text x="405" y="340.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">抽稀间隔  thin</text>
<rect x="405" y="353" width="385" height="38" rx="7" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="417" y="376.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">2</text>
</g>
<g data-name="info">
${c.dark ? `<rect x="0" y="449" width="790" height="76" rx="8" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="0" y="449" width="790" height="76" rx="8" fill="#b93e43" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 461.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.danger}" stroke-width="2"/>
<text x="39" y="480.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.danger}">RuntimeError · Initial state has a large condition number.</text>
<text x="39" y="502.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.danger}">未生成采样报告，请检查初始状态与参数相关性。</text>
</g>
</g>
</g>
`;
