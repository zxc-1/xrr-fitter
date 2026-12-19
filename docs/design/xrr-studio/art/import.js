// 数据导入

// 首次选择光路
sheets["preset"] = c => `
<g data-layer="backdrop">
{{start}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="301" y="85.3" width="998" height="842.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="302" y="85.85" width="996" height="840.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="303" y="86.4" width="994" height="839.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="304" y="86.95" width="992" height="838.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="305" y="87.5" width="990" height="837" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="306" y="88.05" width="988" height="835.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="307" y="88.6" width="986" height="834.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="308" y="89.15" width="984" height="833.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="309" y="89.7" width="982" height="831.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="310" y="90.25" width="980" height="830.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="311" y="90.8" width="978" height="829.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="312" y="91.35" width="976" height="827.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="313" y="91.9" width="974" height="826.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="314" y="92.45" width="972" height="825.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="315" y="88" width="970" height="824" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(347 88)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-database" transform="translate(10.5 36.5) scale(0.958)" d="M4 6a8 3 0 1 0 16 0 8 3 0 1 0-16 0 M4 6v12a8 3 0 0 0 16 0V6M4 12a8 3 0 0 0 16 0" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">选择测量预设</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">首次导入  /  选择光路后保存为项目预设</text>
<path data-name="icon-x" transform="translate(877 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L938 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 748L938 748" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 保存并继续">
<rect x="796" y="767" width="110" height="38" rx="8" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="851" y="790.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.subtle}">保存并继续</text>
</g>
<g data-name="action · 取消">
<g data-name="btn · 取消">
<rect x="693" y="767" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="738.5" y="790.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
</g>
<text x="0" y="790.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">当前项目   /   多层膜分析</text>
<g data-name="stages">
${c.dark ? `<circle cx="12" cy="131" r="12" fill="#56dfca" fill-opacity="0.13"/>` : `<circle cx="12" cy="131" r="12" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-check" transform="translate(5 124) scale(0.583)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="35" y="135.886" text-anchor="start" font-size="14" font-weight="480" fill="${c.accent}">选择文件</text>
<path d="M180.5 131L214.5 131" fill="none" stroke="${c.edge}" stroke-width="1"/>
<circle cx="238.5" cy="131" r="12" fill="${c.accent}"/>
<text x="238.5" y="135.188" text-anchor="middle" font-size="12" font-weight="600" fill="${c.primary}">2</text>
<text x="261.5" y="135.886" text-anchor="start" font-size="14" font-weight="570" fill="${c.accent}">测量预设</text>
<path d="M407 131L441 131" fill="none" stroke="${c.edge}" stroke-width="1"/>
${c.dark ? `<circle cx="465" cy="131" r="12" fill="#93a9bd" fill-opacity="0.13"/>` : `<circle cx="465" cy="131" r="12" fill="#718695" fill-opacity="0.079"/>`}
<text x="465" y="135.188" text-anchor="middle" font-size="12" font-weight="600" fill="${c.subtle}">3</text>
<text x="488" y="135.886" text-anchor="start" font-size="14" font-weight="480" fill="${c.subtle}">检查数据</text>
<path d="M633.5 131L667.5 131" fill="none" stroke="${c.edge}" stroke-width="1"/>
${c.dark ? `<circle cx="691.5" cy="131" r="12" fill="#93a9bd" fill-opacity="0.13"/>` : `<circle cx="691.5" cy="131" r="12" fill="#718695" fill-opacity="0.079"/>`}
<text x="691.5" y="135.188" text-anchor="middle" font-size="12" font-weight="600" fill="${c.subtle}">4</text>
<text x="714.5" y="135.886" text-anchor="start" font-size="14" font-weight="480" fill="${c.subtle}">导入</text>
</g>
<g data-name="inp · 来源文件夹">
<text x="0" y="182.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">来源文件夹</text>
<rect x="0" y="195" width="599" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="218.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">Measurements  /  Wafer 03</text>
</g>
<g data-name="btn · 浏览">
<rect x="610" y="195" width="111" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-folder" transform="translate(638 205.5) scale(0.708)" d="M2.5 6a2 2 0 012-2h5l2 3h8a2 2 0 012 2v9a2 2 0 01-2 2h-15a2 2 0 01-2-2z M3 11h18" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="677.5" y="218.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">浏览</text>
</g>
<g data-name="check">
<rect x="756" y="207" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(757 208) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
<text x="783" y="218.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">递归导入子目录</text>
<path d="M0 263L906 263" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="0" y="305.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">入射光路</text>
<circle cx="180" cy="300" r="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1.5"/>
<text x="198" y="304.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.body}">单色</text>
<circle cx="363" cy="300" r="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1.5"/>
<text x="381" y="304.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.body}">混合 Kα</text>
<g data-name="info">
${c.dark ? `<rect x="0" y="342" width="906" height="46" rx="8" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="0" y="342" width="906" height="46" rx="8" fill="#a15312" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 354.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.warn}" stroke-width="2"/>
<text x="39" y="369.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.warn}">请选择单色或混合 Kα。确认前不会为本次导入指定光源。</text>
</g>
<g data-name="inp · 波长 λ">
<text x="0" y="436.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">波长 λ</text>
<rect x="0" y="449" width="443" height="38" rx="7" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="472.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">等待选择光路</text>
<text x="431" y="472.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">Å</text>
</g>
<g data-name="inp · 角度约定">
<text x="463" y="436.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">角度约定</text>
<rect x="463" y="449" width="443" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="475" y="472.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">散射角 2θ</text>
<path data-name="icon-chev" transform="translate(880.5 460.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<path data-name="icon-right" transform="translate(-1 529) scale(0.75)" d="m9 6 6 6-6 6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<text x="28" y="543.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">仪器与分辨率</text>
<path d="M0 575L906 575" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="0" y="619.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">列映射</text>
<text x="0" y="646.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">默认只读取角度与强度。额外数据列需手动指定。</text>
<g data-name="btn · 高级列映射">
<rect x="764" y="608" width="142" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-setting" transform="translate(786.5 618.5) scale(0.708)" d="M3 7h5M12 7h9M3 17h10M17 17h4 M12 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0M17 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="847" y="631.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">高级列映射</text>
</g>
<text x="0" y="703.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">噪声模型    稳健对数（探索）</text>
</g>
</g>
`;

// 更换预设与混合 Kα
sheets["instrument"] = c => `
<g data-layer="backdrop">
{{start}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="301" y="85.3" width="998" height="842.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="302" y="85.85" width="996" height="840.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="303" y="86.4" width="994" height="839.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="304" y="86.95" width="992" height="838.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="305" y="87.5" width="990" height="837" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="306" y="88.05" width="988" height="835.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="307" y="88.6" width="986" height="834.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="308" y="89.15" width="984" height="833.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="309" y="89.7" width="982" height="831.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="310" y="90.25" width="980" height="830.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="311" y="90.8" width="978" height="829.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="312" y="91.35" width="976" height="827.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="313" y="91.9" width="974" height="826.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="314" y="92.45" width="972" height="825.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="315" y="88" width="970" height="824" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(347 88)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-database" transform="translate(10.5 36.5) scale(0.958)" d="M4 6a8 3 0 1 0 16 0 8 3 0 1 0-16 0 M4 6v12a8 3 0 0 0 16 0V6M4 12a8 3 0 0 0 16 0" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">更换测量预设</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">高级选项  /  后续导入将复用此预设</text>
<path data-name="icon-x" transform="translate(877 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L938 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 748L938 748" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 更新预设">
<g data-name="btn · 更新预设">
<rect x="798" y="767" width="108" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="852" y="790.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">更新预设</text>
</g>
</g>
<g data-name="action · 取消">
<g data-name="btn · 取消">
<rect x="695" y="767" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="740.5" y="790.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
</g>
<text x="0" y="790.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">当前项目   /   多层膜分析</text>
<g data-name="stages">
${c.dark ? `<circle cx="12" cy="131" r="12" fill="#56dfca" fill-opacity="0.13"/>` : `<circle cx="12" cy="131" r="12" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-check" transform="translate(5 124) scale(0.583)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="35" y="135.886" text-anchor="start" font-size="14" font-weight="480" fill="${c.accent}">选择文件</text>
<path d="M180.5 131L214.5 131" fill="none" stroke="${c.edge}" stroke-width="1"/>
<circle cx="238.5" cy="131" r="12" fill="${c.accent}"/>
<text x="238.5" y="135.188" text-anchor="middle" font-size="12" font-weight="600" fill="${c.primary}">2</text>
<text x="261.5" y="135.886" text-anchor="start" font-size="14" font-weight="570" fill="${c.accent}">测量预设</text>
<path d="M407 131L441 131" fill="none" stroke="${c.edge}" stroke-width="1"/>
${c.dark ? `<circle cx="465" cy="131" r="12" fill="#93a9bd" fill-opacity="0.13"/>` : `<circle cx="465" cy="131" r="12" fill="#718695" fill-opacity="0.079"/>`}
<text x="465" y="135.188" text-anchor="middle" font-size="12" font-weight="600" fill="${c.subtle}">3</text>
<text x="488" y="135.886" text-anchor="start" font-size="14" font-weight="480" fill="${c.subtle}">检查数据</text>
<path d="M633.5 131L667.5 131" fill="none" stroke="${c.edge}" stroke-width="1"/>
${c.dark ? `<circle cx="691.5" cy="131" r="12" fill="#93a9bd" fill-opacity="0.13"/>` : `<circle cx="691.5" cy="131" r="12" fill="#718695" fill-opacity="0.079"/>`}
<text x="691.5" y="135.188" text-anchor="middle" font-size="12" font-weight="600" fill="${c.subtle}">4</text>
<text x="714.5" y="135.886" text-anchor="start" font-size="14" font-weight="480" fill="${c.subtle}">导入</text>
</g>
<g data-name="inp · 来源文件夹">
<text x="0" y="182.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">来源文件夹</text>
<rect x="0" y="195" width="599" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="218.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">Measurements  /  Wafer 03</text>
</g>
<g data-name="btn · 浏览">
<rect x="610" y="195" width="111" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-folder" transform="translate(638 205.5) scale(0.708)" d="M2.5 6a2 2 0 012-2h5l2 3h8a2 2 0 012 2v9a2 2 0 01-2 2h-15a2 2 0 01-2-2z M3 11h18" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="677.5" y="218.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">浏览</text>
</g>
<g data-name="check">
<rect x="756" y="207" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(757 208) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
<text x="783" y="218.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">递归导入子目录</text>
<path d="M0 263L906 263" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="0" y="305.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">入射光路</text>
<circle cx="180" cy="300" r="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1.5"/>
<text x="198" y="304.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.body}">单色</text>
<circle cx="363" cy="300" r="8" fill="${c.base}" stroke="${c.accent}" stroke-width="1.5"/>
<circle cx="363" cy="300" r="4.5" fill="${c.accent}"/>
<text x="381" y="304.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.body}">混合 Kα</text>
${c.dark ? `<g data-name="badge · #72AEFF">` : `<g data-name="badge · #316ACE">`}
${c.dark ? `<rect x="742" y="288" width="164" height="24" rx="12" fill="#72aeff" fill-opacity="0.13"/>` : `<rect x="742" y="288" width="164" height="24" rx="12" fill="#316ace" fill-opacity="0.079"/>`}
<text x="824" y="304.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.blue}">原预设 · 单色</text>
</g>
<g data-name="inp · Kα₁ 波长">
<text x="0" y="355.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">Kα₁ 波长</text>
<rect x="0" y="368" width="288.667" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="391.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">1.54056</text>
<text x="276.667" y="391.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">Å</text>
</g>
<g data-name="inp · Kα₂ 波长">
<text x="308.667" y="355.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">Kα₂ 波长</text>
<rect x="308.667" y="368" width="288.667" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="320.667" y="391.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">1.54439</text>
<text x="585.333" y="391.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">Å</text>
</g>
<g data-name="inp · Kα₂ / Kα₁ 强度比">
<text x="617.333" y="355.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">Kα₂ / Kα₁ 强度比</text>
<rect x="617.333" y="368" width="288.667" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="629.333" y="391.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0.500</text>
</g>
<path data-name="icon-chev" transform="translate(0 443) scale(0.75)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<text x="28" y="457.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">仪器与分辨率</text>
<g data-name="inp · 仪器标识">
<text x="0" y="502.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">仪器标识</text>
<rect x="0" y="515" width="288.667" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="538.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">Cu-Lab-01</text>
</g>
<g data-name="inp · 分辨率域">
<text x="308.667" y="502.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">分辨率域</text>
<rect x="308.667" y="515" width="288.667" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="320.667" y="538.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">θ</text>
<path data-name="icon-chev" transform="translate(571.833 526.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="inp · 足迹模式">
<text x="617.333" y="502.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">足迹模式</text>
<rect x="617.333" y="515" width="288.667" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="629.333" y="538.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">几何换算</text>
<path data-name="icon-chev" transform="translate(880.5 526.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="inp · 样品长度">
<text x="0" y="579.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">样品长度</text>
<rect x="0" y="592" width="288.667" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="615.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">20.0</text>
<text x="276.667" y="615.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">mm</text>
</g>
<g data-name="inp · 光束宽度">
<text x="308.667" y="579.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">光束宽度</text>
<rect x="308.667" y="592" width="288.667" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="320.667" y="615.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0.10</text>
<text x="585.333" y="615.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">mm</text>
</g>
<g data-name="inp · 背景模型">
<text x="617.333" y="579.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">背景模型</text>
<rect x="617.333" y="592" width="288.667" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="629.333" y="615.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">常数</text>
<path data-name="icon-chev" transform="translate(880.5 603.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="info">
${c.dark ? `<rect x="0" y="669" width="906" height="46" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="0" y="669" width="906" height="46" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 681.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="39" y="696.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">导入新数据时使用此预设。请先核对仪器参数和角度单位。</text>
</g>
</g>
</g>
`;

// 部分文件解析失败
sheets["partial"] = c => `
<g data-layer="backdrop">
{{start}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="301" y="85.3" width="998" height="842.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="302" y="85.85" width="996" height="840.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="303" y="86.4" width="994" height="839.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="304" y="86.95" width="992" height="838.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="305" y="87.5" width="990" height="837" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="306" y="88.05" width="988" height="835.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="307" y="88.6" width="986" height="834.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="308" y="89.15" width="984" height="833.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="309" y="89.7" width="982" height="831.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="310" y="90.25" width="980" height="830.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="311" y="90.8" width="978" height="829.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="312" y="91.35" width="976" height="827.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="313" y="91.9" width="974" height="826.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="314" y="92.45" width="972" height="825.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="315" y="88" width="970" height="824" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(347 88)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-database" transform="translate(10.5 36.5) scale(0.958)" d="M4 6a8 3 0 1 0 16 0 8 3 0 1 0-16 0 M4 6v12a8 3 0 0 0 16 0V6M4 12a8 3 0 0 0 16 0" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">核对导入文件</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">按文件处理解析问题，保留其余可导入项</text>
<path data-name="icon-x" transform="translate(877 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L938 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 748L938 748" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 导入 2 个文件">
<g data-name="btn · 导入 2 个文件">
<rect x="781" y="767" width="125" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="843.5" y="790.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">导入 2 个文件</text>
</g>
</g>
<g data-name="action · 取消">
<g data-name="btn · 取消">
<rect x="678" y="767" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="723.5" y="790.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
</g>
<text x="0" y="790.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">当前项目   /   多层膜分析</text>
<g data-name="stages">
${c.dark ? `<circle cx="12" cy="131" r="12" fill="#56dfca" fill-opacity="0.13"/>` : `<circle cx="12" cy="131" r="12" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-check" transform="translate(5 124) scale(0.583)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="35" y="135.886" text-anchor="start" font-size="14" font-weight="480" fill="${c.accent}">选择文件</text>
<path d="M180.5 131L214.5 131" fill="none" stroke="${c.edge}" stroke-width="1"/>
${c.dark ? `<circle cx="238.5" cy="131" r="12" fill="#56dfca" fill-opacity="0.13"/>` : `<circle cx="238.5" cy="131" r="12" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-check" transform="translate(231.5 124) scale(0.583)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="261.5" y="135.886" text-anchor="start" font-size="14" font-weight="480" fill="${c.accent}">测量预设</text>
<path d="M407 131L441 131" fill="none" stroke="${c.edge}" stroke-width="1"/>
<circle cx="465" cy="131" r="12" fill="${c.accent}"/>
<text x="465" y="135.188" text-anchor="middle" font-size="12" font-weight="600" fill="${c.primary}">3</text>
<text x="488" y="135.886" text-anchor="start" font-size="14" font-weight="570" fill="${c.accent}">检查数据</text>
<path d="M633.5 131L667.5 131" fill="none" stroke="${c.edge}" stroke-width="1"/>
${c.dark ? `<circle cx="691.5" cy="131" r="12" fill="#93a9bd" fill-opacity="0.13"/>` : `<circle cx="691.5" cy="131" r="12" fill="#718695" fill-opacity="0.079"/>`}
<text x="691.5" y="135.188" text-anchor="middle" font-size="12" font-weight="600" fill="${c.subtle}">4</text>
<text x="714.5" y="135.886" text-anchor="start" font-size="14" font-weight="480" fill="${c.subtle}">导入</text>
</g>
<g data-name="strip">
<rect x="0" y="171" width="906" height="88" rx="9" fill="${c.soft}"/>
<text x="18" y="198.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">已扫描</text>
<text x="17" y="235.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">3 个文件</text>
<path d="M226.5 190L226.5 240" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="244.5" y="198.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">可导入</text>
<text x="243.5" y="235.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.green}">2 个文件</text>
<path d="M453 190L453 240" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="471" y="198.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">解析失败</text>
<text x="470" y="235.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.danger}">1 个文件</text>
<path d="M679.5 190L679.5 240" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="697.5" y="198.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">测量预设</text>
<text x="696.5" y="235.329" text-anchor="start" font-size="21" font-weight="620" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">Cu · 混合 Kα</text>
</g>
<text x="0" y="308.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">文件预览</text>
<g data-name="btn · 列映射">
<rect x="788" y="284" width="118" height="35" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-setting" transform="translate(812.5 293) scale(0.708)" d="M3 7h5M12 7h9M3 17h10M17 17h4 M12 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0M17 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="859" y="306.386" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">列映射</text>
</g>
<g data-name="table">
<rect x="0" y="337" width="906" height="200" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="1" y="338" width="904" height="37" rx="7" fill="${c.soft}"/>
<text x="14" y="360.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">文件名</text>
<text x="254" y="360.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">数据点</text>
<text x="374" y="360.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">检测列数</text>
<text x="526" y="360.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">问题与恢复操作</text>
<text x="796" y="360.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">状态</text>
<path d="M1 375L905 375" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="14" y="406.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P01 Si+Mo.xy</text>
<text x="254" y="406.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">1,800</text>
<text x="374" y="406.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">4 列</text>
<text x="526" y="406.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">—</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="791" y="390" width="106" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="791" y="390" width="106" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="844" y="406.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">可导入</text>
</g>
<path d="M1 429L905 429" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="14" y="460.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P02 Si+Mo.xy</text>
<text x="254" y="460.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">1,800</text>
<text x="374" y="460.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">4 列</text>
<text x="526" y="460.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">—</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="791" y="444" width="106" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="791" y="444" width="106" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="844" y="460.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">可导入</text>
</g>
<rect x="1" y="483" width="904" height="54" fill="${c.tint}"/>
<rect x="0" y="489" width="3" height="42" rx="1" fill="${c.accent}"/>
<path d="M1 483L905 483" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="14" y="514.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">P03 Si+Mo.xy</text>
<text x="254" y="514.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">—</text>
<text x="374" y="514.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">2 列</text>
<text x="526" y="514.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">缺少第 4 列，检查列映射</text>
${c.dark ? `<g data-name="badge · #FF9D98">` : `<g data-name="badge · #B93E43">`}
${c.dark ? `<rect x="791" y="498" width="106" height="24" rx="12" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="791" y="498" width="106" height="24" rx="12" fill="#b93e43" fill-opacity="0.079"/>`}
<text x="844" y="514.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.danger}">解析失败</text>
</g>
</g>
<text x="0" y="594.584" text-anchor="start" font-size="16" font-weight="600" fill="${c.ink}">P03 Si+Mo.xy</text>
${c.dark ? `<g data-name="badge · #FF9D98">` : `<g data-name="badge · #B93E43">`}
${c.dark ? `<rect x="149" y="577" width="90" height="24" rx="12" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="149" y="577" width="90" height="24" rx="12" fill="#b93e43" fill-opacity="0.079"/>`}
<text x="194" y="593.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.danger}">列不匹配</text>
</g>
<g data-name="info">
${c.dark ? `<rect x="0" y="625" width="906" height="76" rx="8" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="0" y="625" width="906" height="76" rx="8" fill="#a15312" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 637.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.warn}" stroke-width="2"/>
<text x="39" y="656.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.warn}">第 4 列用于分辨率，此文件只有 2 列。请更换文件，或调整映射后重新检查。</text>
<text x="39" y="678.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.warn}">继续导入时会跳过该文件，其他两份数据将处于待拟合状态。</text>
</g>
</g>
</g>
`;

// 高级列映射
sheets["mapping"] = c => `
<g data-layer="backdrop">
{{partial}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="346" y="134.3" width="908" height="744.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="347" y="134.85" width="906" height="742.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="348" y="135.4" width="904" height="741.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="349" y="135.95" width="902" height="740.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="350" y="136.5" width="900" height="739" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="351" y="137.05" width="898" height="737.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="352" y="137.6" width="896" height="736.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="353" y="138.15" width="894" height="735.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="354" y="138.7" width="892" height="733.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="355" y="139.25" width="890" height="732.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="356" y="139.8" width="888" height="731.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="357" y="140.35" width="886" height="729.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="358" y="140.9" width="884" height="728.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="359" y="141.45" width="882" height="727.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="360" y="137" width="880" height="726" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(392 137)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-setting" transform="translate(10.5 36.5) scale(0.958)" d="M3 7h5M12 7h9M3 17h10M17 17h4 M12 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0M17 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">高级列映射</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">P01 Si+Mo.xy    /    4 列   ·   1,800 行</text>
<path data-name="icon-x" transform="translate(787 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L848 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 650L848 650" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 应用映射">
<g data-name="btn · 应用映射">
<rect x="708" y="669" width="108" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="762" y="692.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">应用映射</text>
</g>
</g>
<g data-name="action · 取消">
<g data-name="btn · 取消">
<rect x="605" y="669" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="650.5" y="692.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
</g>
<text x="0" y="692.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">列号从 1 开始</text>
<text x="0" y="137.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">原始数据预览</text>
${c.dark ? `<g data-name="badge · #4EDBA7">` : `<g data-name="badge · #168160">`}
${c.dark ? `<rect x="712" y="120" width="104" height="24" rx="12" fill="#4edba7" fill-opacity="0.13"/>` : `<rect x="712" y="120" width="104" height="24" rx="12" fill="#168160" fill-opacity="0.079"/>`}
<text x="764" y="136.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">映射有效</text>
</g>
<g data-name="table">
<rect x="0" y="167" width="816" height="164" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="1" y="168" width="814" height="37" rx="7" fill="${c.soft}"/>
<text x="14" y="190.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">行号</text>
<text x="236" y="190.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">1   ·   2θ</text>
<text x="446" y="190.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">2   ·   强度</text>
<text x="636" y="190.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">3   ·   标准差</text>
<text x="802" y="190.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">4   ·   分辨率</text>
<path d="M1 205L815 205" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="14" y="230.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">1</text>
<text x="236" y="230.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.08000</text>
<text x="446" y="230.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.accent}">0.888104</text>
<text x="636" y="230.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.00910</text>
<text x="802" y="230.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.01500</text>
<path d="M1 247L815 247" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="14" y="272.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">2</text>
<text x="236" y="272.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.08663</text>
<text x="446" y="272.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.accent}">0.885925</text>
<text x="636" y="272.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.00910</text>
<text x="802" y="272.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.01500</text>
<path d="M1 289L815 289" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="14" y="314.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">3</text>
<text x="236" y="314.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.09325</text>
<text x="446" y="314.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.accent}">0.889568</text>
<text x="636" y="314.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.00910</text>
<text x="802" y="314.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.01500</text>
</g>
<g data-name="inp · 散射角  2θ">
<text x="0" y="382.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">散射角  2θ</text>
<rect x="0" y="395" width="258.667" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="418.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">第 1 列</text>
<path data-name="icon-chev" transform="translate(233.167 406.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="inp · 强度  I">
<text x="278.667" y="382.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">强度  I</text>
<rect x="278.667" y="395" width="258.667" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="290.667" y="418.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">第 2 列</text>
<path data-name="icon-chev" transform="translate(511.833 406.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="inp · 分辨率类型">
<text x="557.333" y="382.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">分辨率类型</text>
<rect x="557.333" y="395" width="258.667" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="569.333" y="418.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">σ(2θ) / °</text>
<path data-name="icon-chev" transform="translate(790.5 406.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="check">
<rect x="1" y="472" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(2 473) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
<g data-name="inp · 强度不确定度列">
<text x="28" y="483.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">强度不确定度列</text>
<rect x="28" y="496" width="370" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="40" y="519.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">第 3 列</text>
<path data-name="icon-chev" transform="translate(372.5 507.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="check">
<rect x="419" y="472" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(420 473) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
<g data-name="inp · 分辨率列">
<text x="446" y="483.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">分辨率列</text>
<rect x="446" y="496" width="370" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="458" y="519.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">第 4 列</text>
<path data-name="icon-chev" transform="translate(790.5 507.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<rect x="25" y="493" width="376" height="44" rx="9" fill="none" stroke="${c.accent}" stroke-opacity="0.25" stroke-width="3"/>
<rect x="28" y="496" width="370" height="38" rx="7" fill="none" stroke="${c.accent}" stroke-width="1.5"/>
<g data-name="info">
${c.dark ? `<rect x="0" y="571" width="816" height="46" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="0" y="571" width="816" height="46" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 583.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="39" y="598.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">四个字段分别使用独立的数据列，角度与分辨率均按度读取。</text>
</g>
</g>
</g>
`;

// 列映射冲突
sheets["duplicate"] = c => `
<g data-layer="backdrop">
{{partial}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="346" y="134.3" width="908" height="744.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="347" y="134.85" width="906" height="742.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="348" y="135.4" width="904" height="741.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="349" y="135.95" width="902" height="740.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="350" y="136.5" width="900" height="739" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="351" y="137.05" width="898" height="737.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="352" y="137.6" width="896" height="736.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="353" y="138.15" width="894" height="735.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="354" y="138.7" width="892" height="733.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="355" y="139.25" width="890" height="732.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="356" y="139.8" width="888" height="731.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="357" y="140.35" width="886" height="729.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="358" y="140.9" width="884" height="728.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="359" y="141.45" width="882" height="727.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="360" y="137" width="880" height="726" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(392 137)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-setting" transform="translate(10.5 36.5) scale(0.958)" d="M3 7h5M12 7h9M3 17h10M17 17h4 M12 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0M17 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">高级列映射</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">P01 Si+Mo.xy    /    4 列   ·   1,800 行</text>
<path data-name="icon-x" transform="translate(787 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L848 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 650L848 650" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 应用映射">
<rect x="708" y="669" width="108" height="38" rx="8" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="762" y="692.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.subtle}">应用映射</text>
</g>
<g data-name="action · 取消">
<g data-name="btn · 取消">
<rect x="605" y="669" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="650.5" y="692.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
</g>
<text x="0" y="692.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">列号从 1 开始</text>
<text x="0" y="137.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">原始数据预览</text>
${c.dark ? `<g data-name="badge · #FF9D98">` : `<g data-name="badge · #B93E43">`}
${c.dark ? `<rect x="712" y="120" width="104" height="24" rx="12" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="712" y="120" width="104" height="24" rx="12" fill="#b93e43" fill-opacity="0.079"/>`}
<text x="764" y="136.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.danger}">列重复</text>
</g>
<g data-name="table">
<rect x="0" y="167" width="816" height="164" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="1" y="168" width="814" height="37" rx="7" fill="${c.soft}"/>
<text x="14" y="190.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">行号</text>
<text x="236" y="190.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">1   ·   2θ</text>
<text x="446" y="190.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">2   ·   强度</text>
<text x="636" y="190.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">3   ·   标准差</text>
<text x="802" y="190.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">4   ·   分辨率</text>
<path d="M1 205L815 205" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="14" y="230.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">1</text>
<text x="236" y="230.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.08000</text>
<text x="446" y="230.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.danger}">0.888104</text>
<text x="636" y="230.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.00910</text>
<text x="802" y="230.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.01500</text>
<path d="M1 247L815 247" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="14" y="272.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">2</text>
<text x="236" y="272.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.08663</text>
<text x="446" y="272.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.danger}">0.885925</text>
<text x="636" y="272.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.00910</text>
<text x="802" y="272.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.01500</text>
<path d="M1 289L815 289" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="14" y="314.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">3</text>
<text x="236" y="314.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.09325</text>
<text x="446" y="314.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.danger}">0.889568</text>
<text x="636" y="314.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.00910</text>
<text x="802" y="314.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.01500</text>
</g>
<g data-name="inp · 散射角  2θ">
<text x="0" y="382.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">散射角  2θ</text>
<rect x="0" y="395" width="258.667" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="12" y="418.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">第 1 列</text>
<path data-name="icon-chev" transform="translate(233.167 406.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="inp · 强度  I">
<text x="278.667" y="382.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">强度  I</text>
<rect x="278.667" y="395" width="258.667" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="290.667" y="418.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">第 2 列</text>
<path data-name="icon-chev" transform="translate(511.833 406.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="inp · 分辨率类型">
<text x="557.333" y="382.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">分辨率类型</text>
<rect x="557.333" y="395" width="258.667" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="569.333" y="418.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">σ(2θ) / °</text>
<path data-name="icon-chev" transform="translate(790.5 406.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="check">
<rect x="1" y="472" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(2 473) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
<g data-name="inp · 强度不确定度列">
<text x="28" y="483.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">强度不确定度列</text>
<rect x="28" y="496" width="370" height="38" rx="7" fill="${c.base}" stroke="${c.danger}" stroke-width="1"/>
<text x="40" y="519.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">第 2 列</text>
<path data-name="icon-chev" transform="translate(372.5 507.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="check">
<rect x="419" y="472" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(420 473) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
<g data-name="inp · 分辨率列">
<text x="446" y="483.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">分辨率列</text>
<rect x="446" y="496" width="370" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="458" y="519.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">第 4 列</text>
<path data-name="icon-chev" transform="translate(790.5 507.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="info">
${c.dark ? `<rect x="0" y="571" width="816" height="46" rx="8" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="0" y="571" width="816" height="46" rx="8" fill="#b93e43" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 583.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.danger}" stroke-width="2"/>
<text x="39" y="598.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.danger}">第 2 列已用于强度。请将强度不确定度改为其他列，或取消勾选。</text>
</g>
</g>
</g>
`;

// 确认实际基底
sheets["substrate"] = c => `
<g data-layer="backdrop">
{{partial}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="434" y="239.3" width="732" height="534.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="435" y="239.85" width="730" height="532.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="436" y="240.4" width="728" height="531.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="437" y="240.95" width="726" height="530.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="438" y="241.5" width="724" height="529" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="439" y="242.05" width="722" height="527.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="440" y="242.6" width="720" height="526.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="441" y="243.15" width="718" height="525.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="442" y="243.7" width="716" height="523.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="443" y="244.25" width="714" height="522.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="444" y="244.8" width="712" height="521.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="445" y="245.35" width="710" height="519.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="446" y="245.9" width="708" height="518.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="447" y="246.45" width="706" height="517.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="448" y="242" width="704" height="516" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(480 242)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-stack" transform="translate(10.5 36.5) scale(0.958)" d="m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">确认实际基底</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">同一层序只需确认一次   ·   2 个文件</text>
<path data-name="icon-x" transform="translate(611 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L672 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 440L672 440" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 确认基底">
<rect x="532" y="459" width="108" height="38" rx="8" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="586" y="482.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.subtle}">确认基底</text>
</g>
<g data-name="action · 取消">
<g data-name="btn · 取消">
<rect x="429" y="459" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="474.5" y="482.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
</g>
<text x="0" y="482.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">P01 Si+Mo.xy   /   P02 Si+Mo.xy</text>
<text x="0" y="138.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">共享层序</text>
<text x="512" y="137.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">从基底侧到表面侧</text>
${c.dark ? `<rect x="0" y="169" width="180" height="68" rx="9" fill="#a9bdcd" fill-opacity="0.13" stroke="#a9bdcd" stroke-opacity="0.32" stroke-width="1"/>` : `<rect x="0" y="169" width="180" height="68" rx="9" fill="#597080" fill-opacity="0.079" stroke="#597080" stroke-opacity="0.32" stroke-width="1"/>`}
<rect x="15" y="185" width="6" height="36" rx="3" fill="${c.mute}"/>
<text x="39" y="208.235" text-anchor="start" font-size="15" font-weight="600" fill="${c.mute}">实际基底  ?</text>
<path data-name="icon-arrow" transform="translate(195.5 193.5) scale(0.792)" d="M4 12h16M14 6l6 6-6 6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
${c.dark ? `<rect x="230" y="169" width="180" height="68" rx="9" fill="#72aeff" fill-opacity="0.13" stroke="#72aeff" stroke-opacity="0.32" stroke-width="1"/>` : `<rect x="230" y="169" width="180" height="68" rx="9" fill="#316ace" fill-opacity="0.079" stroke="#316ace" stroke-opacity="0.32" stroke-width="1"/>`}
<rect x="245" y="185" width="6" height="36" rx="3" fill="${c.blue}"/>
<text x="269" y="208.235" text-anchor="start" font-size="15" font-weight="600" fill="${c.blue}">Si  ·  有限层</text>
<path data-name="icon-arrow" transform="translate(425.5 193.5) scale(0.792)" d="M4 12h16M14 6l6 6-6 6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
${c.dark ? `<rect x="460" y="169" width="180" height="68" rx="9" fill="#56dfca" fill-opacity="0.13" stroke="#56dfca" stroke-opacity="0.32" stroke-width="1"/>` : `<rect x="460" y="169" width="180" height="68" rx="9" fill="#007b73" fill-opacity="0.079" stroke="#007b73" stroke-opacity="0.32" stroke-width="1"/>`}
<rect x="475" y="185" width="6" height="36" rx="3" fill="${c.accent}"/>
<text x="499" y="208.235" text-anchor="start" font-size="15" font-weight="600" fill="${c.accent}">Mo  ·  表面层</text>
<g data-name="inp · 实际基底材料">
<text x="0" y="286.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">实际基底材料</text>
<rect x="0" y="299" width="640" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
</g>
<rect x="-3" y="296" width="646" height="44" rx="9" fill="none" stroke="${c.accent}" stroke-opacity="0.25" stroke-width="3"/>
<rect x="0" y="299" width="640" height="38" rx="7" fill="none" stroke="${c.accent}" stroke-width="1.5"/>
<path d="M14 309L14 327" fill="none" stroke="${c.accent}" stroke-width="1.4"/>
<text x="24" y="322.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">输入材料化学式，例如 Al2O3</text>
<g data-name="info">
${c.dark ? `<rect x="0" y="365" width="640" height="46" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="0" y="365" width="640" height="46" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 377.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="39" y="392.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">最靠近基底的 Si 是有限膜层。请根据样品记录填写真实基底。</text>
</g>
</g>
</g>
`;

// 基底材料无效
sheets["bad-formula"] = c => `
<g data-layer="backdrop">
{{partial}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="434" y="239.3" width="732" height="534.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="435" y="239.85" width="730" height="532.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="436" y="240.4" width="728" height="531.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="437" y="240.95" width="726" height="530.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="438" y="241.5" width="724" height="529" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="439" y="242.05" width="722" height="527.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="440" y="242.6" width="720" height="526.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="441" y="243.15" width="718" height="525.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="442" y="243.7" width="716" height="523.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="443" y="244.25" width="714" height="522.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="444" y="244.8" width="712" height="521.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="445" y="245.35" width="710" height="519.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="446" y="245.9" width="708" height="518.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="447" y="246.45" width="706" height="517.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="448" y="242" width="704" height="516" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(480 242)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-stack" transform="translate(10.5 36.5) scale(0.958)" d="m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">确认实际基底</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">同一层序只需确认一次   ·   2 个文件</text>
<path data-name="icon-x" transform="translate(611 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L672 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 440L672 440" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 确认基底">
<rect x="532" y="459" width="108" height="38" rx="8" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="586" y="482.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.subtle}">确认基底</text>
</g>
<g data-name="action · 取消">
<g data-name="btn · 取消">
<rect x="429" y="459" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="474.5" y="482.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
</g>
<text x="0" y="482.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">P01 Si+Mo.xy   /   P02 Si+Mo.xy</text>
<text x="0" y="138.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">共享层序</text>
<text x="512" y="137.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">从基底侧到表面侧</text>
${c.dark ? `<rect x="0" y="169" width="180" height="68" rx="9" fill="#a9bdcd" fill-opacity="0.13" stroke="#a9bdcd" stroke-opacity="0.32" stroke-width="1"/>` : `<rect x="0" y="169" width="180" height="68" rx="9" fill="#597080" fill-opacity="0.079" stroke="#597080" stroke-opacity="0.32" stroke-width="1"/>`}
<rect x="15" y="185" width="6" height="36" rx="3" fill="${c.mute}"/>
<text x="39" y="208.235" text-anchor="start" font-size="15" font-weight="600" fill="${c.mute}">实际基底  ?</text>
<path data-name="icon-arrow" transform="translate(195.5 193.5) scale(0.792)" d="M4 12h16M14 6l6 6-6 6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
${c.dark ? `<rect x="230" y="169" width="180" height="68" rx="9" fill="#72aeff" fill-opacity="0.13" stroke="#72aeff" stroke-opacity="0.32" stroke-width="1"/>` : `<rect x="230" y="169" width="180" height="68" rx="9" fill="#316ace" fill-opacity="0.079" stroke="#316ace" stroke-opacity="0.32" stroke-width="1"/>`}
<rect x="245" y="185" width="6" height="36" rx="3" fill="${c.blue}"/>
<text x="269" y="208.235" text-anchor="start" font-size="15" font-weight="600" fill="${c.blue}">Si  ·  有限层</text>
<path data-name="icon-arrow" transform="translate(425.5 193.5) scale(0.792)" d="M4 12h16M14 6l6 6-6 6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
${c.dark ? `<rect x="460" y="169" width="180" height="68" rx="9" fill="#56dfca" fill-opacity="0.13" stroke="#56dfca" stroke-opacity="0.32" stroke-width="1"/>` : `<rect x="460" y="169" width="180" height="68" rx="9" fill="#007b73" fill-opacity="0.079" stroke="#007b73" stroke-opacity="0.32" stroke-width="1"/>`}
<rect x="475" y="185" width="6" height="36" rx="3" fill="${c.accent}"/>
<text x="499" y="208.235" text-anchor="start" font-size="15" font-weight="600" fill="${c.accent}">Mo  ·  表面层</text>
<g data-name="inp · 实际基底材料">
<text x="0" y="286.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">实际基底材料</text>
<rect x="0" y="299" width="640" height="38" rx="7" fill="${c.base}" stroke="${c.danger}" stroke-width="1"/>
<text x="12" y="322.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">Xx2</text>
</g>
<g data-name="info">
${c.dark ? `<rect x="0" y="365" width="640" height="46" rx="8" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="0" y="365" width="640" height="46" rx="8" fill="#b93e43" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 377.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.danger}" stroke-width="2"/>
<text x="39" y="392.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.danger}">无法识别元素 Xx。请检查化学式的元素符号和大小写。</text>
</g>
</g>
</g>
`;
