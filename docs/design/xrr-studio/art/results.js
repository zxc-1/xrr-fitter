// 结果复核

// 临时查看候选
sheets["preview"] = c => `
<g data-layer="backdrop">
{{results}}
</g>
<rect x="1251" y="72" width="349" height="893" fill="${c.base}"/>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">候选复核</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
${c.dark ? `<g data-name="badge · #72AEFF">` : `<g data-name="badge · #316ACE">`}
${c.dark ? `<rect x="1273" y="155" width="113" height="24" rx="12" fill="#72aeff" fill-opacity="0.13"/>` : `<rect x="1273" y="155" width="113" height="24" rx="12" fill="#316ace" fill-opacity="0.079"/>`}
<text x="1329.5" y="171.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.blue}">临时预览</text>
</g>
<g data-name="info">
${c.dark ? `<rect x="1273" y="206" width="304" height="82" rx="8" fill="#72aeff" fill-opacity="0.13"/>` : `<rect x="1273" y="206" width="304" height="82" rx="8" fill="#316ace" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(1284.5 218.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.blue}" stroke-width="2"/>
<text x="1312" y="240.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">参数和曲线暂时显示候选 02。</text>
<text x="1312" y="262.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">保存和导出仍使用候选 01。</text>
</g>
<g data-name="pairs">
<text x="1273" y="339.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">自动推荐</text>
<text x="1575" y="339.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">候选解 01</text>
<text x="1273" y="384.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">项目采用</text>
<text x="1575" y="384.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">候选解 01</text>
<text x="1273" y="429.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">正在查看</text>
<text x="1575" y="429.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">候选解 02</text>
</g>
<path d="M1251 470L1598 470" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<rect x="1273" y="504" width="304" height="58" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1292" y="537.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 01</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="1470" y="520" width="86" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="1470" y="520" width="86" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="1513" y="536.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">推荐</text>
</g>
<rect x="1273" y="579" width="304" height="58" rx="8" fill="${c.tint}" stroke="${c.accent}" stroke-width="1"/>
<text x="1292" y="612.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 02</text>
${c.dark ? `<g data-name="badge · #56DFCA">` : `<g data-name="badge · #007B73">`}
${c.dark ? `<rect x="1470" y="595" width="86" height="24" rx="12" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="1470" y="595" width="86" height="24" rx="12" fill="#007b73" fill-opacity="0.079"/>`}
<text x="1513" y="611.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">有效</text>
</g>
<rect x="1273" y="654" width="304" height="58" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1292" y="687.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 03</text>
${c.dark ? `<g data-name="badge · #FFBD71">` : `<g data-name="badge · #A15312">`}
${c.dark ? `<rect x="1470" y="670" width="86" height="24" rx="12" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="1470" y="670" width="86" height="24" rx="12" fill="#a15312" fill-opacity="0.079"/>`}
<text x="1513" y="686.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.warn}">已归档</text>
</g>
<rect x="1273" y="729" width="304" height="58" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1292" y="762.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 04</text>
${c.dark ? `<g data-name="badge · #FF9D98">` : `<g data-name="badge · #B93E43">`}
${c.dark ? `<rect x="1470" y="745" width="86" height="24" rx="12" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="1470" y="745" width="86" height="24" rx="12" fill="#b93e43" fill-opacity="0.079"/>`}
<text x="1513" y="761.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.danger}">无效</text>
</g>
<g data-name="action · 采用此候选">
<g data-name="btn · 采用此候选">
<rect x="1273" y="887" width="304" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="1425" y="910.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">采用此候选</text>
</g>
</g>
<rect x="386" y="709" width="231" height="40" fill="${c.base}"/>
${c.dark ? `<g data-name="badge · #72AEFF">` : `<g data-name="badge · #316ACE">`}
${c.dark ? `<rect x="397" y="717" width="167" height="24" rx="12" fill="#72aeff" fill-opacity="0.13"/>` : `<rect x="397" y="717" width="167" height="24" rx="12" fill="#316ace" fill-opacity="0.079"/>`}
<text x="480.5" y="733.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.blue}">候选解 02  ·  临时预览</text>
</g>
<rect x="455" y="802" width="104" height="37" fill="${c.base}"/>
<text x="507" y="822.886" text-anchor="middle" font-size="14" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.816</text>
`;

// 正式采用候选
sheets["adopt"] = c => `
<g data-layer="backdrop">
{{results}}
</g>
<rect x="1251" y="72" width="349" height="893" fill="${c.base}"/>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">候选复核</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="1273" y="155" width="113" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="1273" y="155" width="113" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="1329.5" y="171.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">已采用</text>
</g>
<g data-name="info">
${c.dark ? `<rect x="1273" y="206" width="304" height="82" rx="8" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="1273" y="206" width="304" height="82" rx="8" fill="#168160" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(1284.5 218.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.green}" stroke-width="2"/>
<text x="1312" y="240.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">当前项目已采用候选 02。</text>
<text x="1312" y="262.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">保存、SLD 和导出均指向它。</text>
</g>
<g data-name="pairs">
<text x="1273" y="339.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">自动推荐</text>
<text x="1575" y="339.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">候选解 01</text>
<text x="1273" y="384.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">项目采用</text>
<text x="1575" y="384.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">候选解 02</text>
<text x="1273" y="429.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">正在查看</text>
<text x="1575" y="429.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">候选解 02</text>
</g>
<path d="M1251 470L1598 470" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<rect x="1273" y="504" width="304" height="58" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1292" y="537.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 01</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="1470" y="520" width="86" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="1470" y="520" width="86" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="1513" y="536.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">推荐</text>
</g>
<rect x="1273" y="579" width="304" height="58" rx="8" fill="${c.tint}" stroke="${c.accent}" stroke-width="1"/>
<text x="1292" y="612.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 02</text>
${c.dark ? `<g data-name="badge · #56DFCA">` : `<g data-name="badge · #007B73">`}
${c.dark ? `<rect x="1470" y="595" width="86" height="24" rx="12" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="1470" y="595" width="86" height="24" rx="12" fill="#007b73" fill-opacity="0.079"/>`}
<text x="1513" y="611.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">已采用</text>
</g>
<rect x="1273" y="654" width="304" height="58" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1292" y="687.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 03</text>
${c.dark ? `<g data-name="badge · #FFBD71">` : `<g data-name="badge · #A15312">`}
${c.dark ? `<rect x="1470" y="670" width="86" height="24" rx="12" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="1470" y="670" width="86" height="24" rx="12" fill="#a15312" fill-opacity="0.079"/>`}
<text x="1513" y="686.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.warn}">已归档</text>
</g>
<rect x="1273" y="729" width="304" height="58" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1292" y="762.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 04</text>
${c.dark ? `<g data-name="badge · #FF9D98">` : `<g data-name="badge · #B93E43">`}
${c.dark ? `<rect x="1470" y="745" width="86" height="24" rx="12" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="1470" y="745" width="86" height="24" rx="12" fill="#b93e43" fill-opacity="0.079"/>`}
<text x="1513" y="761.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.danger}">无效</text>
</g>
<g data-name="action · 已采用此候选">
<rect x="1273" y="887" width="304" height="38" rx="8" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="1425" y="910.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.subtle}">已采用此候选</text>
</g>
<rect x="386" y="709" width="231" height="40" fill="${c.base}"/>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="397" y="717" width="167" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="397" y="717" width="167" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="480.5" y="733.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">候选解 02  ·  已采用</text>
</g>
<rect x="455" y="802" width="104" height="37" fill="${c.base}"/>
<text x="507" y="822.886" text-anchor="middle" font-size="14" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.816</text>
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
<text x="553" y="919.886" text-anchor="start" font-size="14" font-weight="530" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">已采用候选解 02，保存与导出会使用当前选择。</text>
<path data-name="icon-x" transform="translate(1063 907) scale(0.667)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
`;

// 归档候选
sheets["archive"] = c => `
<g data-layer="backdrop">
{{results}}
</g>
<rect x="1251" y="72" width="349" height="893" fill="${c.base}"/>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">候选复核</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
${c.dark ? `<g data-name="badge · #FFBD71">` : `<g data-name="badge · #A15312">`}
${c.dark ? `<rect x="1273" y="155" width="113" height="24" rx="12" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="1273" y="155" width="113" height="24" rx="12" fill="#a15312" fill-opacity="0.079"/>`}
<text x="1329.5" y="171.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.warn}">已归档</text>
</g>
<g data-name="info">
${c.dark ? `<rect x="1273" y="206" width="304" height="82" rx="8" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="1273" y="206" width="304" height="82" rx="8" fill="#a15312" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(1284.5 218.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.warn}" stroke-width="2"/>
<text x="1312" y="240.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.warn}">该解在早期阶段被淘汰。</text>
<text x="1312" y="262.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.warn}">采用前需要额外确认。</text>
</g>
<g data-name="pairs">
<text x="1273" y="339.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">自动推荐</text>
<text x="1575" y="339.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">候选解 01</text>
<text x="1273" y="384.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">项目采用</text>
<text x="1575" y="384.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">候选解 01</text>
<text x="1273" y="429.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">正在查看</text>
<text x="1575" y="429.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">候选解 03</text>
</g>
<path d="M1251 470L1598 470" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<rect x="1273" y="504" width="304" height="58" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1292" y="537.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 01</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="1470" y="520" width="86" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="1470" y="520" width="86" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="1513" y="536.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">推荐</text>
</g>
<rect x="1273" y="579" width="304" height="58" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1292" y="612.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 02</text>
${c.dark ? `<g data-name="badge · #56DFCA">` : `<g data-name="badge · #007B73">`}
${c.dark ? `<rect x="1470" y="595" width="86" height="24" rx="12" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="1470" y="595" width="86" height="24" rx="12" fill="#007b73" fill-opacity="0.079"/>`}
<text x="1513" y="611.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">有效</text>
</g>
<rect x="1273" y="654" width="304" height="58" rx="8" fill="${c.tint}" stroke="${c.accent}" stroke-width="1"/>
<text x="1292" y="687.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 03</text>
${c.dark ? `<g data-name="badge · #FFBD71">` : `<g data-name="badge · #A15312">`}
${c.dark ? `<rect x="1470" y="670" width="86" height="24" rx="12" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="1470" y="670" width="86" height="24" rx="12" fill="#a15312" fill-opacity="0.079"/>`}
<text x="1513" y="686.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.warn}">已归档</text>
</g>
<rect x="1273" y="729" width="304" height="58" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1292" y="762.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 04</text>
${c.dark ? `<g data-name="badge · #FF9D98">` : `<g data-name="badge · #B93E43">`}
${c.dark ? `<rect x="1470" y="745" width="86" height="24" rx="12" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="1470" y="745" width="86" height="24" rx="12" fill="#b93e43" fill-opacity="0.079"/>`}
<text x="1513" y="761.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.danger}">无效</text>
</g>
<g data-name="action · 采用归档候选">
<g data-name="btn · 采用归档候选">
<rect x="1273" y="887" width="304" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="1425" y="910.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">采用归档候选</text>
</g>
</g>
<rect x="386" y="709" width="231" height="40" fill="${c.base}"/>
${c.dark ? `<g data-name="badge · #FFBD71">` : `<g data-name="badge · #A15312">`}
${c.dark ? `<rect x="397" y="717" width="167" height="24" rx="12" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="397" y="717" width="167" height="24" rx="12" fill="#a15312" fill-opacity="0.079"/>`}
<text x="480.5" y="733.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.warn}">候选解 03  ·  已归档</text>
</g>
<rect x="455" y="802" width="104" height="37" fill="${c.base}"/>
<text x="507" y="822.886" text-anchor="middle" font-size="14" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.873</text>
`;

// 无效候选
sheets["invalid"] = c => `
<g data-layer="backdrop">
{{results}}
</g>
<rect x="1251" y="72" width="349" height="893" fill="${c.base}"/>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">候选复核</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
${c.dark ? `<g data-name="badge · #FF9D98">` : `<g data-name="badge · #B93E43">`}
${c.dark ? `<rect x="1273" y="155" width="113" height="24" rx="12" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="1273" y="155" width="113" height="24" rx="12" fill="#b93e43" fill-opacity="0.079"/>`}
<text x="1329.5" y="171.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.danger}">无效候选</text>
</g>
<g data-name="info">
${c.dark ? `<rect x="1273" y="206" width="304" height="82" rx="8" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="1273" y="206" width="304" height="82" rx="8" fill="#b93e43" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(1284.5 218.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.danger}" stroke-width="2"/>
<text x="1312" y="240.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.danger}">数值校验失败，仅保留失败记录。</text>
<text x="1312" y="262.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.danger}">不能采用、导出或采样。</text>
</g>
<g data-name="pairs">
<text x="1273" y="339.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">自动推荐</text>
<text x="1575" y="339.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">候选解 01</text>
<text x="1273" y="384.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">项目采用</text>
<text x="1575" y="384.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">候选解 01</text>
<text x="1273" y="429.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">正在查看</text>
<text x="1575" y="429.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">候选解 04</text>
</g>
<path d="M1251 470L1598 470" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<rect x="1273" y="504" width="304" height="58" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1292" y="537.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 01</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="1470" y="520" width="86" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="1470" y="520" width="86" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="1513" y="536.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">推荐</text>
</g>
<rect x="1273" y="579" width="304" height="58" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1292" y="612.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 02</text>
${c.dark ? `<g data-name="badge · #56DFCA">` : `<g data-name="badge · #007B73">`}
${c.dark ? `<rect x="1470" y="595" width="86" height="24" rx="12" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="1470" y="595" width="86" height="24" rx="12" fill="#007b73" fill-opacity="0.079"/>`}
<text x="1513" y="611.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">有效</text>
</g>
<rect x="1273" y="654" width="304" height="58" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1292" y="687.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 03</text>
${c.dark ? `<g data-name="badge · #FFBD71">` : `<g data-name="badge · #A15312">`}
${c.dark ? `<rect x="1470" y="670" width="86" height="24" rx="12" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="1470" y="670" width="86" height="24" rx="12" fill="#a15312" fill-opacity="0.079"/>`}
<text x="1513" y="686.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.warn}">已归档</text>
</g>
<rect x="1273" y="729" width="304" height="58" rx="8" fill="${c.tint}" stroke="${c.accent}" stroke-width="1"/>
<text x="1292" y="762.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 04</text>
${c.dark ? `<g data-name="badge · #FF9D98">` : `<g data-name="badge · #B93E43">`}
${c.dark ? `<rect x="1470" y="745" width="86" height="24" rx="12" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="1470" y="745" width="86" height="24" rx="12" fill="#b93e43" fill-opacity="0.079"/>`}
<text x="1513" y="761.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.danger}">无效</text>
</g>
<g data-name="action · 无法采用">
<rect x="1273" y="887" width="304" height="38" rx="8" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="1425" y="910.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.subtle}">无法采用</text>
</g>
<rect x="386" y="709" width="231" height="40" fill="${c.base}"/>
${c.dark ? `<g data-name="badge · #FF9D98">` : `<g data-name="badge · #B93E43">`}
${c.dark ? `<rect x="397" y="717" width="167" height="24" rx="12" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="397" y="717" width="167" height="24" rx="12" fill="#b93e43" fill-opacity="0.079"/>`}
<text x="480.5" y="733.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.danger}">候选解 04  ·  无效候选</text>
</g>
<rect x="276" y="158" width="951" height="508" fill="${c.base}"/>
<path data-name="icon-info" transform="translate(733.5 334.5) scale(1.458)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.danger}" stroke-width="1.85"/>
<text x="751" y="418.631" text-anchor="middle" font-size="19" font-weight="590" fill="${c.ink}">此候选没有有效曲线</text>
<text x="751" y="459.235" text-anchor="middle" font-size="15" font-weight="480" fill="${c.mute}">请在右侧选择通过校验的候选解。</text>
<rect x="280" y="797" width="944" height="142" fill="${c.base}"/>
<text x="749" y="871.886" text-anchor="middle" font-size="14" font-weight="480" fill="${c.mute}">数值校验失败，无法显示参数。</text>
`;

// 强相关提示
sheets["coupled"] = c => `
<g data-layer="backdrop">
{{results}}
</g>
<rect x="1251" y="72" width="349" height="893" fill="${c.base}"/>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">候选复核</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
${c.dark ? `<g data-name="badge · #FFBD71">` : `<g data-name="badge · #A15312">`}
${c.dark ? `<rect x="1273" y="155" width="113" height="24" rx="12" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="1273" y="155" width="113" height="24" rx="12" fill="#a15312" fill-opacity="0.079"/>`}
<text x="1329.5" y="171.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.warn}">强相关</text>
</g>
<g data-name="info">
${c.dark ? `<rect x="1273" y="206" width="304" height="82" rx="8" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="1273" y="206" width="304" height="82" rx="8" fill="#a15312" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(1284.5 218.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.warn}" stroke-width="2"/>
<text x="1312" y="240.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.warn}">Mo 厚度与密度强负相关。</text>
<text x="1312" y="262.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.warn}">请检查剖面是否闭合。</text>
</g>
<g data-name="pairs">
<text x="1273" y="339.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">自动推荐</text>
<text x="1575" y="339.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">候选解 01</text>
<text x="1273" y="384.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">项目采用</text>
<text x="1575" y="384.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">候选解 01</text>
<text x="1273" y="429.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">正在查看</text>
<text x="1575" y="429.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">候选解 01</text>
</g>
<path d="M1251 470L1598 470" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<rect x="1273" y="504" width="304" height="58" rx="8" fill="${c.tint}" stroke="${c.accent}" stroke-width="1"/>
<text x="1292" y="537.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 01</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="1470" y="520" width="86" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="1470" y="520" width="86" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="1513" y="536.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">推荐</text>
</g>
<rect x="1273" y="579" width="304" height="58" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1292" y="612.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 02</text>
${c.dark ? `<g data-name="badge · #56DFCA">` : `<g data-name="badge · #007B73">`}
${c.dark ? `<rect x="1470" y="595" width="86" height="24" rx="12" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="1470" y="595" width="86" height="24" rx="12" fill="#007b73" fill-opacity="0.079"/>`}
<text x="1513" y="611.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">有效</text>
</g>
<rect x="1273" y="654" width="304" height="58" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1292" y="687.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 03</text>
${c.dark ? `<g data-name="badge · #FFBD71">` : `<g data-name="badge · #A15312">`}
${c.dark ? `<rect x="1470" y="670" width="86" height="24" rx="12" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="1470" y="670" width="86" height="24" rx="12" fill="#a15312" fill-opacity="0.079"/>`}
<text x="1513" y="686.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.warn}">已归档</text>
</g>
<rect x="1273" y="729" width="304" height="58" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1292" y="762.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 04</text>
${c.dark ? `<g data-name="badge · #FF9D98">` : `<g data-name="badge · #B93E43">`}
${c.dark ? `<rect x="1470" y="745" width="86" height="24" rx="12" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="1470" y="745" width="86" height="24" rx="12" fill="#b93e43" fill-opacity="0.079"/>`}
<text x="1513" y="761.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.danger}">无效</text>
</g>
<g data-name="action · 查看相关矩阵">
<g data-name="btn · 查看相关矩阵">
<rect x="1273" y="887" width="304" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="1425" y="910.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">查看相关矩阵</text>
</g>
</g>
`;

// 多解判定
sheets["multiple"] = c => `
<g data-layer="backdrop">
{{results}}
</g>
<rect x="1251" y="72" width="349" height="893" fill="${c.base}"/>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">候选复核</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
${c.dark ? `<g data-name="badge · #FFBD71">` : `<g data-name="badge · #A15312">`}
${c.dark ? `<rect x="1273" y="155" width="113" height="24" rx="12" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="1273" y="155" width="113" height="24" rx="12" fill="#a15312" fill-opacity="0.079"/>`}
<text x="1329.5" y="171.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.warn}">多解</text>
</g>
<g data-name="info">
${c.dark ? `<rect x="1273" y="206" width="304" height="82" rx="8" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="1273" y="206" width="304" height="82" rx="8" fill="#a15312" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(1284.5 218.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.warn}" stroke-width="2"/>
<text x="1312" y="240.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.warn}">两个结构解具有接近的目标值。</text>
<text x="1312" y="262.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.warn}">请对照候选曲线和参数热图。</text>
</g>
<g data-name="pairs">
<text x="1273" y="339.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">自动推荐</text>
<text x="1575" y="339.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">候选解 01</text>
<text x="1273" y="384.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">项目采用</text>
<text x="1575" y="384.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">候选解 01</text>
<text x="1273" y="429.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">正在查看</text>
<text x="1575" y="429.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">候选解 01</text>
</g>
<path d="M1251 470L1598 470" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<rect x="1273" y="504" width="304" height="58" rx="8" fill="${c.tint}" stroke="${c.accent}" stroke-width="1"/>
<text x="1292" y="537.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 01</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="1470" y="520" width="86" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="1470" y="520" width="86" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="1513" y="536.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">推荐</text>
</g>
<rect x="1273" y="579" width="304" height="58" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1292" y="612.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 02</text>
${c.dark ? `<g data-name="badge · #56DFCA">` : `<g data-name="badge · #007B73">`}
${c.dark ? `<rect x="1470" y="595" width="86" height="24" rx="12" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="1470" y="595" width="86" height="24" rx="12" fill="#007b73" fill-opacity="0.079"/>`}
<text x="1513" y="611.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">有效</text>
</g>
<rect x="1273" y="654" width="304" height="58" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1292" y="687.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 03</text>
${c.dark ? `<g data-name="badge · #FFBD71">` : `<g data-name="badge · #A15312">`}
${c.dark ? `<rect x="1470" y="670" width="86" height="24" rx="12" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="1470" y="670" width="86" height="24" rx="12" fill="#a15312" fill-opacity="0.079"/>`}
<text x="1513" y="686.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.warn}">已归档</text>
</g>
<rect x="1273" y="729" width="304" height="58" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1292" y="762.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 04</text>
${c.dark ? `<g data-name="badge · #FF9D98">` : `<g data-name="badge · #B93E43">`}
${c.dark ? `<rect x="1470" y="745" width="86" height="24" rx="12" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="1470" y="745" width="86" height="24" rx="12" fill="#b93e43" fill-opacity="0.079"/>`}
<text x="1513" y="761.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.danger}">无效</text>
</g>
<g data-name="action · 比较候选">
<g data-name="btn · 比较候选">
<rect x="1273" y="887" width="304" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="1425" y="910.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">比较候选</text>
</g>
</g>
`;

// 不可信判定
sheets["untrusted"] = c => `
<g data-layer="backdrop">
{{results}}
</g>
<rect x="1251" y="72" width="349" height="893" fill="${c.base}"/>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">候选复核</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
${c.dark ? `<g data-name="badge · #FF9D98">` : `<g data-name="badge · #B93E43">`}
${c.dark ? `<rect x="1273" y="155" width="113" height="24" rx="12" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="1273" y="155" width="113" height="24" rx="12" fill="#b93e43" fill-opacity="0.079"/>`}
<text x="1329.5" y="171.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.danger}">不可信</text>
</g>
<g data-name="info">
${c.dark ? `<rect x="1273" y="206" width="304" height="82" rx="8" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="1273" y="206" width="304" height="82" rx="8" fill="#b93e43" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(1284.5 218.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.danger}" stroke-width="2"/>
<text x="1312" y="240.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.danger}">厚度命中边界，区间向一侧开放。</text>
<text x="1312" y="262.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.danger}">请先核对数据范围和厚度界限。</text>
</g>
<g data-name="pairs">
<text x="1273" y="339.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">自动推荐</text>
<text x="1575" y="339.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">候选解 01</text>
<text x="1273" y="384.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">项目采用</text>
<text x="1575" y="384.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">候选解 01</text>
<text x="1273" y="429.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">正在查看</text>
<text x="1575" y="429.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">候选解 01</text>
</g>
<path d="M1251 470L1598 470" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<rect x="1273" y="504" width="304" height="58" rx="8" fill="${c.tint}" stroke="${c.accent}" stroke-width="1"/>
<text x="1292" y="537.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 01</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="1470" y="520" width="86" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="1470" y="520" width="86" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="1513" y="536.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">推荐</text>
</g>
<rect x="1273" y="579" width="304" height="58" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1292" y="612.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 02</text>
${c.dark ? `<g data-name="badge · #56DFCA">` : `<g data-name="badge · #007B73">`}
${c.dark ? `<rect x="1470" y="595" width="86" height="24" rx="12" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="1470" y="595" width="86" height="24" rx="12" fill="#007b73" fill-opacity="0.079"/>`}
<text x="1513" y="611.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">有效</text>
</g>
<rect x="1273" y="654" width="304" height="58" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1292" y="687.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 03</text>
${c.dark ? `<g data-name="badge · #FFBD71">` : `<g data-name="badge · #A15312">`}
${c.dark ? `<rect x="1470" y="670" width="86" height="24" rx="12" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="1470" y="670" width="86" height="24" rx="12" fill="#a15312" fill-opacity="0.079"/>`}
<text x="1513" y="686.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.warn}">已归档</text>
</g>
<rect x="1273" y="729" width="304" height="58" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1292" y="762.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">候选解 04</text>
${c.dark ? `<g data-name="badge · #FF9D98">` : `<g data-name="badge · #B93E43">`}
${c.dark ? `<rect x="1470" y="745" width="86" height="24" rx="12" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="1470" y="745" width="86" height="24" rx="12" fill="#b93e43" fill-opacity="0.079"/>`}
<text x="1513" y="761.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.danger}">无效</text>
</g>
<g data-name="action · 检查参数范围">
<g data-name="btn · 检查参数范围">
<rect x="1273" y="887" width="304" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="1425" y="910.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">检查参数范围</text>
</g>
</g>
`;

// 逐点结果与均匀性
sheets["uniform"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-3}}
${c.dark ? `` : `<rect x="273" y="90" width="958" height="860" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="860" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="860" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="131.631" text-anchor="start" font-size="19" font-weight="620" fill="${c.ink}">逐点逐层结果</text>
<text x="1204" y="129.886" text-anchor="end" font-size="14" font-weight="490" fill="${c.mute}">同批分组  /  Mo 与 Si   ·   组 01</text>
<path d="M274 161L1230 161" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="batch">
<g data-name="tabs">
<rect x="685" y="18" width="230" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<text x="744" y="38.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">独立拟合</text>
<rect x="800" y="21" width="112" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="856" y="38.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">联合拟合</text>
</g>
<rect x="4" y="74" width="244" height="202" fill="${c.base}"/>
<text x="22" y="111.584" text-anchor="start" font-size="16" font-weight="600" fill="${c.ink}">数据集</text>
${c.dark ? `<g data-name="badge · #A9BDCD">` : `<g data-name="badge · #597080">`}
${c.dark ? `<rect x="85" y="94" width="26" height="24" rx="12" fill="#a9bdcd" fill-opacity="0.13"/>` : `<rect x="85" y="94" width="26" height="24" rx="12" fill="#597080" fill-opacity="0.079"/>`}
<text x="98" y="110.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.mute}">3</text>
</g>
<path data-name="icon-plus" transform="translate(212.5 96.5) scale(0.792)" d="M5 12h14M12 5v14" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<circle cx="30" cy="150" r="4" fill="${c.blue}"/>
<text x="44" y="154.886" text-anchor="start" font-size="14" font-weight="540" fill="${c.ink}">P01  ·  Mo / Si</text>
<g data-name="spark">
<defs><linearGradient id="xf-uniform-3" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="138" y2="160">
<stop offset="0" stop-color="${c.blue}" stop-opacity="0.18"/>
<stop offset="1" stop-color="${c.blue}" stop-opacity="0.015"/>
</linearGradient></defs>
<polygon points="{{p31}}" fill="url(#xf-uniform-3)"/>
<polyline points="{{p32}}" fill="none" stroke="${c.blue}" stroke-width="1.3"/>
</g>
<circle cx="30" cy="199" r="4" fill="${c.lav}"/>
<text x="44" y="203.886" text-anchor="start" font-size="14" font-weight="540" fill="${c.ink}">P02  ·  Mo / Si</text>
<g data-name="spark">
<defs><linearGradient id="xf-uniform-4" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="187" y2="209">
<stop offset="0" stop-color="${c.lav}" stop-opacity="0.18"/>
<stop offset="1" stop-color="${c.lav}" stop-opacity="0.015"/>
</linearGradient></defs>
<polygon points="{{p33}}" fill="url(#xf-uniform-4)"/>
<polyline points="{{p34}}" fill="none" stroke="${c.lav}" stroke-width="1.3"/>
</g>
<rect x="13" y="227" width="228" height="42" rx="8" fill="${c.tint}"/>
<circle cx="30" cy="248" r="4" fill="${c.orange}"/>
<text x="44" y="252.886" text-anchor="start" font-size="14" font-weight="540" fill="${c.ink}">P03  ·  Mo / Si</text>
<g data-name="spark">
<defs><linearGradient id="xf-uniform-5" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="236" y2="258">
<stop offset="0" stop-color="${c.orange}" stop-opacity="0.18"/>
<stop offset="1" stop-color="${c.orange}" stop-opacity="0.015"/>
</linearGradient></defs>
<polygon points="{{p35}}" fill="url(#xf-uniform-5)"/>
<polyline points="{{p36}}" fill="none" stroke="${c.orange}" stroke-width="1.3"/>
</g>
<rect x="150" y="972" width="230" height="26" fill="${c.base}"/>
<text x="163" y="988.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">P03  ·  Mo / Si</text>
</g>
<g data-name="tabs">
<rect x="685" y="18" width="230" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="688" y="21" width="112" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="744" y="38.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">独立拟合</text>
<text x="856" y="38.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">联合拟合</text>
</g>
<g data-name="table">
<rect x="300" y="194" width="904" height="338" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="301" y="195" width="902" height="37" rx="7" fill="${c.soft}"/>
<text x="314" y="217.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">点位</text>
<text x="418" y="217.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">膜层</text>
<text x="631" y="217.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">厚度 (nm)</text>
<text x="770" y="217.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">密度 (g/cm³)</text>
<text x="916" y="217.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">粗糙度 (nm)</text>
<text x="944" y="217.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">自动判定</text>
<text x="1078" y="217.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">统计成员</text>
<path d="M301 232L1203 232" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="261.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P01</text>
<text x="418" y="261.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo</text>
<text x="631" y="261.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.800</text>
<text x="770" y="261.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">9.869</text>
<text x="916" y="261.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.300</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="939" y="245" width="116" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="939" y="245" width="116" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="997" y="261.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">通过</text>
</g>
<text x="1078" y="261.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">是</text>
<path d="M301 282L1203 282" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="311.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P01</text>
<text x="418" y="311.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Si</text>
<text x="631" y="311.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">4.200</text>
<text x="770" y="311.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.282</text>
<text x="916" y="311.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.400</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="939" y="295" width="116" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="939" y="295" width="116" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="997" y="311.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">通过</text>
</g>
<text x="1078" y="311.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">是</text>
<path d="M301 332L1203 332" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="361.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P02</text>
<text x="418" y="361.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo</text>
<text x="631" y="361.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.820</text>
<text x="770" y="361.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">9.869</text>
<text x="916" y="361.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.300</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="939" y="345" width="116" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="939" y="345" width="116" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="997" y="361.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">通过</text>
</g>
<text x="1078" y="361.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">是</text>
<path d="M301 382L1203 382" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="411.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P02</text>
<text x="418" y="411.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Si</text>
<text x="631" y="411.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">4.210</text>
<text x="770" y="411.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.282</text>
<text x="916" y="411.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.400</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="939" y="395" width="116" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="939" y="395" width="116" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="997" y="411.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">通过</text>
</g>
<text x="1078" y="411.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">是</text>
<rect x="301" y="432" width="902" height="50" fill="${c.tint}"/>
<rect x="300" y="438" width="3" height="38" rx="1" fill="${c.accent}"/>
<path d="M301 432L1203 432" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="461.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P03</text>
<text x="418" y="461.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo</text>
<text x="631" y="461.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.780</text>
<text x="770" y="461.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">9.869</text>
<text x="916" y="461.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.300</text>
${c.dark ? `<g data-name="badge · #FFBD71">` : `<g data-name="badge · #A15312">`}
${c.dark ? `<rect x="939" y="445" width="116" height="24" rx="12" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="939" y="445" width="116" height="24" rx="12" fill="#a15312" fill-opacity="0.079"/>`}
<text x="997" y="461.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.warn}">复核</text>
</g>
<text x="1078" y="461.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">否</text>
<path d="M301 482L1203 482" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="511.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P03</text>
<text x="418" y="511.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Si</text>
<text x="631" y="511.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">4.200</text>
<text x="770" y="511.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.282</text>
<text x="916" y="511.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.400</text>
${c.dark ? `<g data-name="badge · #FFBD71">` : `<g data-name="badge · #A15312">`}
${c.dark ? `<rect x="939" y="495" width="116" height="24" rx="12" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="939" y="495" width="116" height="24" rx="12" fill="#a15312" fill-opacity="0.079"/>`}
<text x="997" y="511.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.warn}">复核</text>
</g>
<text x="1078" y="511.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">否</text>
</g>
<text x="300" y="591.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">厚度均匀性</text>
${c.dark ? `<g data-name="badge · #56DFCA">` : `<g data-name="badge · #007B73">`}
${c.dark ? `<rect x="438" y="574" width="102" height="24" rx="12" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="438" y="574" width="102" height="24" rx="12" fill="#007b73" fill-opacity="0.079"/>`}
<text x="489" y="590.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">2 / 3 个点</text>
</g>
<g data-name="table">
<rect x="300" y="628" width="904" height="154" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="301" y="629" width="902" height="37" rx="7" fill="${c.soft}"/>
<text x="314" y="651.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">膜层</text>
<text x="454" y="651.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">统计点位</text>
<text x="743" y="651.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">均值 (nm)</text>
<text x="920" y="651.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">总体标准差 (nm)</text>
<text x="1040" y="651.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">CV</text>
<text x="1190" y="651.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">相对极差</text>
<path d="M301 666L1203 666" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="699.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo</text>
<text x="454" y="699.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P01、P02</text>
<text x="743" y="699.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.810</text>
<text x="920" y="699.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.010</text>
<text x="1040" y="699.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.356%</text>
<text x="1190" y="699.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.712%</text>
<path d="M301 724L1203 724" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="314" y="757.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Si</text>
<text x="454" y="757.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P01、P02</text>
<text x="743" y="757.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">4.205</text>
<text x="920" y="757.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.005</text>
<text x="1040" y="757.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.119%</text>
<text x="1190" y="757.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.238%</text>
</g>
<g data-name="info">
${c.dark ? `<rect x="300" y="838" width="904" height="57" rx="8" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="300" y="838" width="904" height="57" rx="8" fill="#a15312" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(311.5 850.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.warn}" stroke-width="2"/>
<text x="339" y="871.386" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.warn}">P03 处于人工复核状态，当前统计只使用 P01 与 P02。</text>
</g>
<g data-name="side">
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">统计成员</text>
<path data-name="icon-more" transform="translate(1554 97) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.2"/>
</g>
<g data-name="pairs">
<text x="1273" y="175.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">当前点位</text>
<text x="1575" y="175.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P03</text>
<text x="1273" y="227.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">材料</text>
<text x="1575" y="227.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo</text>
<text x="1273" y="279.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">厚度</text>
<text x="1575" y="279.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">2.780 nm</text>
<text x="1273" y="331.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">自动判定</text>
<text x="1575" y="331.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">复核</text>
<text x="1273" y="383.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">参与均匀性统计</text>
<text x="1575" y="383.886" text-anchor="end" font-size="14" font-weight="555" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">否</text>
</g>
<g data-name="info">
${c.dark ? `<rect x="1273" y="466" width="304" height="76" rx="8" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="1273" y="466" width="304" height="76" rx="8" fill="#a15312" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(1284.5 478.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.warn}" stroke-width="2"/>
<text x="1312" y="497.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.warn}">参数对计数权重敏感。</text>
<text x="1312" y="519.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.warn}">请复核原始计数与拟合区间。</text>
</g>
<g data-name="action · 查看批量趋势">
<g data-name="btn · 查看批量趋势">
<rect x="1273" y="892" width="304" height="38" rx="8" fill="${c.tint}"/>
<path data-name="icon-chart" transform="translate(1369.5 902.5) scale(0.708)" d="M3 4v16h18 M6 15l5-6 4 3 6-8" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1437" y="915.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.accent}">查看批量趋势</text>
</g>
</g>
`;
