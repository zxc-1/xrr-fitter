// Reusable vector layers.

sheets["common-shell-1"] = c => `
<g data-name="shell">
<rect x="0" y="0" width="1600" height="68" fill="${c.base}"/>
<rect x="0" y="68" width="254" height="900" fill="${c.base}"/>
<rect x="1250" y="68" width="350" height="900" fill="${c.base}"/>
<rect x="0" y="968" width="1600" height="32" fill="${c.base}"/>
<path d="M254 68L254 968" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M1250 68L1250 968" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M0 68L1600 68" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M0 968L1600 968" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="logo">
<g transform="translate(23 18)">
<g transform="scale(1 1)">
<polygon points="0 22 16 14 32 22 16 30" fill="${c.dark ? `#086e73` : `#145762`}"/>
<polygon points="0 16 16 8 32 16 16 24" fill="#10968b"/>
<polygon points="0 10 16 2 32 10 16 18" fill="#39c1ae"/>
<polyline points="6 4 16 11 31 0" fill="none" stroke="#f4aa57" stroke-width="2.4"/>
</g></g>
</g>
<text x="65" y="42.329" text-anchor="start" font-size="21" font-weight="700" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">XRR Fitter</text>
<path d="M193 21L193 47" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path data-name="icon-folder" transform="translate(212 24) scale(0.833)" d="M2.5 6a2 2 0 012-2h5l2 3h8a2 2 0 012 2v9a2 2 0 01-2 2h-15a2 2 0 01-2-2z M3 11h18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<text x="242" y="39.235" text-anchor="start" font-size="15" font-weight="550" fill="${c.ink}">多层膜分析</text>
<path data-name="icon-chev" transform="translate(329.5 26.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path data-name="icon-ok" transform="translate(368 26) scale(0.667)" d="M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M8 12l3 3 5-6" fill="none" stroke="${c.green}" stroke-width="1.85"/>
<text x="390" y="38.537" text-anchor="start" font-size="13" font-weight="450" fill="${c.mute}">已保存</text>
<path d="M455 23L455 45" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path data-name="icon-back" transform="translate(472 25) scale(0.75)" d="M5 8h10a6 6 0 0 1 0 12h-3M9 3 4 8l5 5" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path data-name="icon-save" transform="translate(511 25) scale(0.75)" d="M4 3h13l4 4v14H3V3h1M8 3v6h8V3M7 21v-8h10v8" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<g data-name="tabs">
<rect x="685" y="18" width="230" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="688" y="21" width="112" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="744" y="38.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">独立拟合</text>
<text x="856" y="38.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">联合拟合</text>
</g>
<path data-name="icon-help" transform="translate(1176 24) scale(0.833)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0M9 9a3 3 0 1 1 4 3c-1 .4-1 1-1 1.6M12 17v.1" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
${c.dark ? `<path data-name="icon-sun" transform="translate(1220.5 24.5) scale(0.792)" d="M17 12a5 5 0 1 0-10 0 5 5 0 1 0 10 0M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5M17.5 17.5 19 19M5 19l1.5-1.5M17.5 6.5 19 5" fill="none" stroke="#acc2d2" stroke-width="1.85"/>` : `<path data-name="icon-moon" transform="translate(1220.5 24.5) scale(0.792)" d="M21 14a9 9 0 0 1-11-11 9 9 0 1 0 11 11Z" fill="none" stroke="#4c6576" stroke-width="1.85"/>`}
<path d="M1258 21L1258 47" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="btn · 导出">
<rect x="1280" y="15" width="108" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-down" transform="translate(1306.5 25.5) scale(0.708)" d="M12 3v12m-5-5 5 5 5-5M3 15v4q0 2 2 2h14q2 0 2-2v-4" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1346" y="38.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">导出</text>
</g>
<g data-name="btn · 开始拟合">
<rect x="1401" y="15" width="174" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-play" transform="translate(1444.5 25.5) scale(0.708)" d="M6 4l13 8-13 8z" fill="${c.primary}" stroke="${c.primary}" stroke-width="2"/>
<text x="1500" y="39.235" text-anchor="middle" font-size="15" font-weight="550" fill="${c.primary}">开始拟合</text>
</g>
<text x="22" y="111.584" text-anchor="start" font-size="16" font-weight="600" fill="${c.ink}">数据集</text>
<rect x="84" y="95.5" width="24" height="21" rx="10.5" fill="${c.soft}"/>
<text x="96" y="110.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.mute}">2</text>
<path data-name="icon-folder" transform="translate(180 97) scale(0.75)" d="M2.5 6a2 2 0 012-2h5l2 3h8a2 2 0 012 2v9a2 2 0 01-2 2h-15a2 2 0 01-2-2z M3 11h18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<rect x="209" y="92" width="28" height="28" rx="7" fill="${c.tint}"/>
<path data-name="icon-plus" transform="translate(214.5 97.5) scale(0.708)" d="M5 12h14M12 5v14" fill="none" stroke="${c.accent}" stroke-width="2.2"/>
<rect x="13" y="130" width="228" height="62" rx="9" fill="${c.tint}" stroke="${c.accent}" stroke-opacity="0.26" stroke-width="1"/>
<circle cx="31" cy="152" r="4" fill="${c.blue}"/>
<text x="45" y="155.886" text-anchor="start" font-size="14" font-weight="600" fill="${c.ink}">mo-si-periodic</text>
<text x="45" y="177.188" text-anchor="start" font-size="12" font-weight="450" fill="${c.mute}">1,800 点</text>
<g data-name="spark">
<defs><linearGradient id="xf-common-shell-1-1" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="148" y2="172">
<stop offset="0" stop-color="${c.blue}" stop-opacity="0.18"/>
<stop offset="1" stop-color="${c.blue}" stop-opacity="0.015"/>
</linearGradient></defs>
<polygon points="{{p1}}" fill="url(#xf-common-shell-1-1)"/>
<polyline points="{{p2}}" fill="none" stroke="${c.blue}" stroke-width="1.3"/>
</g>
<circle cx="31" cy="224" r="4" fill="${c.lav}"/>
<text x="45" y="227.886" text-anchor="start" font-size="14" font-weight="600" fill="${c.ink}">single-layer</text>
<text x="45" y="249.188" text-anchor="start" font-size="12" font-weight="450" fill="${c.mute}">1,200 点</text>
<g data-name="spark">
<defs><linearGradient id="xf-common-shell-1-2" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="220" y2="244">
<stop offset="0" stop-color="${c.lav}" stop-opacity="0.18"/>
<stop offset="1" stop-color="${c.lav}" stop-opacity="0.015"/>
</linearGradient></defs>
<polygon points="{{p3}}" fill="url(#xf-common-shell-1-2)"/>
<polyline points="{{p4}}" fill="none" stroke="${c.lav}" stroke-width="1.3"/>
</g>
<path d="M22 282L232 282" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="22" y="320.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.mute}">分析流程</text>
<path data-name="icon-database" transform="translate(27 355) scale(0.833)" d="M4 6a8 3 0 1 0 16 0 8 3 0 1 0-16 0 M4 6v12a8 3 0 0 0 16 0V6M4 12a8 3 0 0 0 16 0" fill="none" stroke="${c.body}" stroke-width="1.85"/>
<text x="60" y="370.235" text-anchor="start" font-size="15" font-weight="500" fill="${c.body}">测量数据</text>
<path data-name="icon-check" transform="translate(211.5 357.5) scale(0.625)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.accent}" stroke-width="2.2"/>
<path data-name="icon-stack" transform="translate(27 406) scale(0.833)" d="m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5" fill="none" stroke="${c.body}" stroke-width="1.85"/>
<text x="60" y="421.235" text-anchor="start" font-size="15" font-weight="500" fill="${c.body}">样品结构</text>
<path data-name="icon-check" transform="translate(211.5 408.5) scale(0.625)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.accent}" stroke-width="2.2"/>
<rect x="13" y="445" width="228" height="44" rx="8" fill="${c.tint}"/>
<rect x="13" y="455" width="3" height="24" rx="1.5" fill="${c.accent}"/>
<path data-name="icon-setting" transform="translate(27 457) scale(0.833)" d="M3 7h5M12 7h9M3 17h10M17 17h4 M12 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0M17 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="472.235" text-anchor="start" font-size="15" font-weight="600" fill="${c.accent}">参数与约束</text>
<path data-name="icon-right" transform="translate(211 459) scale(0.667)" d="m9 6 6 6-6 6" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<path data-name="icon-activity" transform="translate(27 508) scale(0.833)" d="M2 12h5l3-8 4 16 3-8h5" fill="none" stroke="${c.subtle}" stroke-width="1.85"/>
<text x="60" y="523.235" text-anchor="start" font-size="15" font-weight="500" fill="${c.subtle}">拟合进度</text>
<path data-name="icon-chart" transform="translate(27 559) scale(0.833)" d="M3 4v16h18 M6 15l5-6 4 3 6-8" fill="none" stroke="${c.subtle}" stroke-width="1.85"/>
<text x="60" y="574.235" text-anchor="start" font-size="15" font-weight="500" fill="${c.subtle}">拟合结果</text>
<path data-name="icon-bell" transform="translate(27 610) scale(0.833)" d="M2 19c7 0 5-15 10-15s3 15 10 15M12 8v2m0 3v2m0 3v2" fill="none" stroke="${c.subtle}" stroke-width="1.85"/>
<text x="60" y="625.235" text-anchor="start" font-size="15" font-weight="500" fill="${c.subtle}">不确定度</text>
<path d="M22 673L232 673" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="22" y="711.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.mute}">测量条件</text>
<path data-name="icon-setting" transform="translate(211.5 698.5) scale(0.708)" d="M3 7h5M12 7h9M3 17h10M17 17h4 M12 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0M17 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<text x="22" y="752.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">光源</text>
<text x="230" y="752.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">单色 X 射线</text>
<text x="22" y="786.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">波长 λ</text>
<text x="230" y="786.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">1.5406 Å</text>
<text x="22" y="820.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">扫描轴</text>
<text x="230" y="820.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">2θ</text>
<text x="22" y="854.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">数据点</text>
<text x="230" y="854.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">1,800 / 1,800</text>
<rect x="16" y="901" width="222" height="43" rx="8" fill="${c.soft}"/>
<path data-name="icon-help" transform="translate(28.5 914.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0M9 9a3 3 0 1 1 4 3c-1 .4-1 1-1 1.6M12 17v.1" fill="none" stroke="${c.mute}" stroke-width="1.85"/>
<text x="56" y="927.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.body}">操作引导</text>
<path data-name="icon-right" transform="translate(212.5 915.5) scale(0.625)" d="m9 6 6 6-6 6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path data-name="icon-shield" transform="translate(15.5 976.5) scale(0.625)" d="M12 2 4 5v6q0 7 8 11 8-4 8-11V5zM8 12l3 3 5-6" fill="none" stroke="${c.green}" stroke-width="1.85"/>
<text x="38" y="988.188" text-anchor="start" font-size="12" font-weight="450" fill="${c.mute}">源文件已校验</text>
<path d="M144 978L144 990" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="164" y="988.188" text-anchor="start" font-size="12" font-weight="500" fill="${c.mute}">mo-si-periodic.xy</text>
<text x="1578" y="988.188" text-anchor="end" font-size="12" font-weight="450" fill="${c.mute}">XRR Fitter    /    设计示例</text>
<circle cx="1206" cy="984" r="3" fill="${c.green}"/>
<text x="1218" y="988.188" text-anchor="start" font-size="12" font-weight="450" fill="${c.mute}">就绪</text>
<path d="M1280 978L1280 990" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="1302" y="988.188" text-anchor="start" font-size="12" font-weight="450" fill="${c.mute}">稳健对数损失</text>
</g>
`;

sheets["common-shell-2"] = c => `
<g data-name="shell">
<rect x="0" y="0" width="1600" height="68" fill="${c.base}"/>
<rect x="0" y="68" width="254" height="900" fill="${c.base}"/>
<rect x="1250" y="68" width="350" height="900" fill="${c.base}"/>
<rect x="0" y="968" width="1600" height="32" fill="${c.base}"/>
<path d="M254 68L254 968" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M1250 68L1250 968" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M0 68L1600 68" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M0 968L1600 968" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="logo">
<g transform="translate(23 18)">
<g transform="scale(1 1)">
<polygon points="0 22 16 14 32 22 16 30" fill="${c.dark ? `#086e73` : `#145762`}"/>
<polygon points="0 16 16 8 32 16 16 24" fill="#10968b"/>
<polygon points="0 10 16 2 32 10 16 18" fill="#39c1ae"/>
<polyline points="6 4 16 11 31 0" fill="none" stroke="#f4aa57" stroke-width="2.4"/>
</g></g>
</g>
<text x="65" y="42.329" text-anchor="start" font-size="21" font-weight="700" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">XRR Fitter</text>
<path d="M193 21L193 47" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path data-name="icon-folder" transform="translate(212 24) scale(0.833)" d="M2.5 6a2 2 0 012-2h5l2 3h8a2 2 0 012 2v9a2 2 0 01-2 2h-15a2 2 0 01-2-2z M3 11h18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<text x="242" y="39.235" text-anchor="start" font-size="15" font-weight="550" fill="${c.ink}">多层膜分析</text>
<path data-name="icon-chev" transform="translate(329.5 26.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path data-name="icon-ok" transform="translate(368 26) scale(0.667)" d="M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M8 12l3 3 5-6" fill="none" stroke="${c.green}" stroke-width="1.85"/>
<text x="390" y="38.537" text-anchor="start" font-size="13" font-weight="450" fill="${c.mute}">已保存</text>
<path d="M455 23L455 45" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path data-name="icon-back" transform="translate(472 25) scale(0.75)" d="M5 8h10a6 6 0 0 1 0 12h-3M9 3 4 8l5 5" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path data-name="icon-save" transform="translate(511 25) scale(0.75)" d="M4 3h13l4 4v14H3V3h1M8 3v6h8V3M7 21v-8h10v8" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<g data-name="tabs">
<rect x="685" y="18" width="230" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="688" y="21" width="112" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="744" y="38.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">独立拟合</text>
<text x="856" y="38.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">联合拟合</text>
</g>
<path data-name="icon-help" transform="translate(1176 24) scale(0.833)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0M9 9a3 3 0 1 1 4 3c-1 .4-1 1-1 1.6M12 17v.1" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
${c.dark ? `<path data-name="icon-sun" transform="translate(1220.5 24.5) scale(0.792)" d="M17 12a5 5 0 1 0-10 0 5 5 0 1 0 10 0M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5M17.5 17.5 19 19M5 19l1.5-1.5M17.5 6.5 19 5" fill="none" stroke="#acc2d2" stroke-width="1.85"/>` : `<path data-name="icon-moon" transform="translate(1220.5 24.5) scale(0.792)" d="M21 14a9 9 0 0 1-11-11 9 9 0 1 0 11 11Z" fill="none" stroke="#4c6576" stroke-width="1.85"/>`}
<path d="M1258 21L1258 47" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="btn · 导出">
<rect x="1280" y="15" width="108" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-down" transform="translate(1306.5 25.5) scale(0.708)" d="M12 3v12m-5-5 5 5 5-5M3 15v4q0 2 2 2h14q2 0 2-2v-4" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1346" y="38.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">导出</text>
</g>
<g data-name="btn · 开始拟合">
<rect x="1401" y="15" width="174" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-play" transform="translate(1444.5 25.5) scale(0.708)" d="M6 4l13 8-13 8z" fill="${c.primary}" stroke="${c.primary}" stroke-width="2"/>
<text x="1500" y="39.235" text-anchor="middle" font-size="15" font-weight="550" fill="${c.primary}">开始拟合</text>
</g>
<text x="22" y="111.584" text-anchor="start" font-size="16" font-weight="600" fill="${c.ink}">数据集</text>
<rect x="84" y="95.5" width="24" height="21" rx="10.5" fill="${c.soft}"/>
<text x="96" y="110.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.mute}">2</text>
<path data-name="icon-folder" transform="translate(180 97) scale(0.75)" d="M2.5 6a2 2 0 012-2h5l2 3h8a2 2 0 012 2v9a2 2 0 01-2 2h-15a2 2 0 01-2-2z M3 11h18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<rect x="209" y="92" width="28" height="28" rx="7" fill="${c.tint}"/>
<path data-name="icon-plus" transform="translate(214.5 97.5) scale(0.708)" d="M5 12h14M12 5v14" fill="none" stroke="${c.accent}" stroke-width="2.2"/>
<rect x="13" y="130" width="228" height="62" rx="9" fill="${c.tint}" stroke="${c.accent}" stroke-opacity="0.26" stroke-width="1"/>
<circle cx="31" cy="152" r="4" fill="${c.blue}"/>
<text x="45" y="155.886" text-anchor="start" font-size="14" font-weight="600" fill="${c.ink}">mo-si-periodic</text>
<text x="45" y="177.188" text-anchor="start" font-size="12" font-weight="450" fill="${c.mute}">1,800 点</text>
<g data-name="spark">
<defs><linearGradient id="xf-common-shell-2-1" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="148" y2="172">
<stop offset="0" stop-color="${c.blue}" stop-opacity="0.18"/>
<stop offset="1" stop-color="${c.blue}" stop-opacity="0.015"/>
</linearGradient></defs>
<polygon points="{{p1}}" fill="url(#xf-common-shell-2-1)"/>
<polyline points="{{p2}}" fill="none" stroke="${c.blue}" stroke-width="1.3"/>
</g>
<circle cx="31" cy="224" r="4" fill="${c.lav}"/>
<text x="45" y="227.886" text-anchor="start" font-size="14" font-weight="600" fill="${c.ink}">single-layer</text>
<text x="45" y="249.188" text-anchor="start" font-size="12" font-weight="450" fill="${c.mute}">1,200 点</text>
<g data-name="spark">
<defs><linearGradient id="xf-common-shell-2-2" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="220" y2="244">
<stop offset="0" stop-color="${c.lav}" stop-opacity="0.18"/>
<stop offset="1" stop-color="${c.lav}" stop-opacity="0.015"/>
</linearGradient></defs>
<polygon points="{{p3}}" fill="url(#xf-common-shell-2-2)"/>
<polyline points="{{p4}}" fill="none" stroke="${c.lav}" stroke-width="1.3"/>
</g>
<path d="M22 282L232 282" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="22" y="320.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.mute}">分析流程</text>
<path data-name="icon-database" transform="translate(27 355) scale(0.833)" d="M4 6a8 3 0 1 0 16 0 8 3 0 1 0-16 0 M4 6v12a8 3 0 0 0 16 0V6M4 12a8 3 0 0 0 16 0" fill="none" stroke="${c.body}" stroke-width="1.85"/>
<text x="60" y="370.235" text-anchor="start" font-size="15" font-weight="500" fill="${c.body}">测量数据</text>
<path data-name="icon-check" transform="translate(211.5 357.5) scale(0.625)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.accent}" stroke-width="2.2"/>
<rect x="13" y="394" width="228" height="44" rx="8" fill="${c.tint}"/>
<rect x="13" y="404" width="3" height="24" rx="1.5" fill="${c.accent}"/>
<path data-name="icon-stack" transform="translate(27 406) scale(0.833)" d="m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="421.235" text-anchor="start" font-size="15" font-weight="600" fill="${c.accent}">样品结构</text>
<path data-name="icon-right" transform="translate(211 408) scale(0.667)" d="m9 6 6 6-6 6" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<path data-name="icon-setting" transform="translate(27 457) scale(0.833)" d="M3 7h5M12 7h9M3 17h10M17 17h4 M12 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0M17 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0" fill="none" stroke="${c.body}" stroke-width="1.85"/>
<text x="60" y="472.235" text-anchor="start" font-size="15" font-weight="500" fill="${c.body}">参数与约束</text>
<path data-name="icon-activity" transform="translate(27 508) scale(0.833)" d="M2 12h5l3-8 4 16 3-8h5" fill="none" stroke="${c.subtle}" stroke-width="1.85"/>
<text x="60" y="523.235" text-anchor="start" font-size="15" font-weight="500" fill="${c.subtle}">拟合进度</text>
<path data-name="icon-chart" transform="translate(27 559) scale(0.833)" d="M3 4v16h18 M6 15l5-6 4 3 6-8" fill="none" stroke="${c.subtle}" stroke-width="1.85"/>
<text x="60" y="574.235" text-anchor="start" font-size="15" font-weight="500" fill="${c.subtle}">拟合结果</text>
<path data-name="icon-bell" transform="translate(27 610) scale(0.833)" d="M2 19c7 0 5-15 10-15s3 15 10 15M12 8v2m0 3v2m0 3v2" fill="none" stroke="${c.subtle}" stroke-width="1.85"/>
<text x="60" y="625.235" text-anchor="start" font-size="15" font-weight="500" fill="${c.subtle}">不确定度</text>
<path d="M22 673L232 673" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="22" y="711.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.mute}">测量条件</text>
<path data-name="icon-setting" transform="translate(211.5 698.5) scale(0.708)" d="M3 7h5M12 7h9M3 17h10M17 17h4 M12 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0M17 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<text x="22" y="752.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">光源</text>
<text x="230" y="752.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">单色 X 射线</text>
<text x="22" y="786.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">波长 λ</text>
<text x="230" y="786.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">1.5406 Å</text>
<text x="22" y="820.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">扫描轴</text>
<text x="230" y="820.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">2θ</text>
<text x="22" y="854.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">数据点</text>
<text x="230" y="854.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">1,800 / 1,800</text>
<rect x="16" y="901" width="222" height="43" rx="8" fill="${c.soft}"/>
<path data-name="icon-help" transform="translate(28.5 914.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0M9 9a3 3 0 1 1 4 3c-1 .4-1 1-1 1.6M12 17v.1" fill="none" stroke="${c.mute}" stroke-width="1.85"/>
<text x="56" y="927.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.body}">操作引导</text>
<path data-name="icon-right" transform="translate(212.5 915.5) scale(0.625)" d="m9 6 6 6-6 6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path data-name="icon-shield" transform="translate(15.5 976.5) scale(0.625)" d="M12 2 4 5v6q0 7 8 11 8-4 8-11V5zM8 12l3 3 5-6" fill="none" stroke="${c.green}" stroke-width="1.85"/>
<text x="38" y="988.188" text-anchor="start" font-size="12" font-weight="450" fill="${c.mute}">源文件已校验</text>
<path d="M144 978L144 990" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="164" y="988.188" text-anchor="start" font-size="12" font-weight="500" fill="${c.mute}">mo-si-periodic.xy</text>
<text x="1578" y="988.188" text-anchor="end" font-size="12" font-weight="450" fill="${c.mute}">XRR Fitter    /    设计示例</text>
<circle cx="1206" cy="984" r="3" fill="${c.green}"/>
<text x="1218" y="988.188" text-anchor="start" font-size="12" font-weight="450" fill="${c.mute}">就绪</text>
<path d="M1280 978L1280 990" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="1302" y="988.188" text-anchor="start" font-size="12" font-weight="450" fill="${c.mute}">稳健对数损失</text>
</g>
`;

sheets["common-shell-3"] = c => `
<g data-name="shell">
<rect x="0" y="0" width="1600" height="68" fill="${c.base}"/>
<rect x="0" y="68" width="254" height="900" fill="${c.base}"/>
<rect x="1250" y="68" width="350" height="900" fill="${c.base}"/>
<rect x="0" y="968" width="1600" height="32" fill="${c.base}"/>
<path d="M254 68L254 968" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M1250 68L1250 968" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M0 68L1600 68" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M0 968L1600 968" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="logo">
<g transform="translate(23 18)">
<g transform="scale(1 1)">
<polygon points="0 22 16 14 32 22 16 30" fill="${c.dark ? `#086e73` : `#145762`}"/>
<polygon points="0 16 16 8 32 16 16 24" fill="#10968b"/>
<polygon points="0 10 16 2 32 10 16 18" fill="#39c1ae"/>
<polyline points="6 4 16 11 31 0" fill="none" stroke="#f4aa57" stroke-width="2.4"/>
</g></g>
</g>
<text x="65" y="42.329" text-anchor="start" font-size="21" font-weight="700" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">XRR Fitter</text>
<path d="M193 21L193 47" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path data-name="icon-folder" transform="translate(212 24) scale(0.833)" d="M2.5 6a2 2 0 012-2h5l2 3h8a2 2 0 012 2v9a2 2 0 01-2 2h-15a2 2 0 01-2-2z M3 11h18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<text x="242" y="39.235" text-anchor="start" font-size="15" font-weight="550" fill="${c.ink}">多层膜分析</text>
<path data-name="icon-chev" transform="translate(329.5 26.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path data-name="icon-ok" transform="translate(368 26) scale(0.667)" d="M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M8 12l3 3 5-6" fill="none" stroke="${c.green}" stroke-width="1.85"/>
<text x="390" y="38.537" text-anchor="start" font-size="13" font-weight="450" fill="${c.mute}">已保存</text>
<path d="M455 23L455 45" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path data-name="icon-back" transform="translate(472 25) scale(0.75)" d="M5 8h10a6 6 0 0 1 0 12h-3M9 3 4 8l5 5" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path data-name="icon-save" transform="translate(511 25) scale(0.75)" d="M4 3h13l4 4v14H3V3h1M8 3v6h8V3M7 21v-8h10v8" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<g data-name="tabs">
<rect x="685" y="18" width="230" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="688" y="21" width="112" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="744" y="38.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">独立拟合</text>
<text x="856" y="38.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">联合拟合</text>
</g>
<path data-name="icon-help" transform="translate(1176 24) scale(0.833)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0M9 9a3 3 0 1 1 4 3c-1 .4-1 1-1 1.6M12 17v.1" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
${c.dark ? `<path data-name="icon-sun" transform="translate(1220.5 24.5) scale(0.792)" d="M17 12a5 5 0 1 0-10 0 5 5 0 1 0 10 0M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5M17.5 17.5 19 19M5 19l1.5-1.5M17.5 6.5 19 5" fill="none" stroke="#acc2d2" stroke-width="1.85"/>` : `<path data-name="icon-moon" transform="translate(1220.5 24.5) scale(0.792)" d="M21 14a9 9 0 0 1-11-11 9 9 0 1 0 11 11Z" fill="none" stroke="#4c6576" stroke-width="1.85"/>`}
<path d="M1258 21L1258 47" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="btn · 导出">
<rect x="1280" y="15" width="108" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-down" transform="translate(1306.5 25.5) scale(0.708)" d="M12 3v12m-5-5 5 5 5-5M3 15v4q0 2 2 2h14q2 0 2-2v-4" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1346" y="38.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">导出</text>
</g>
<g data-name="btn · 重新拟合">
<rect x="1401" y="15" width="174" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-play" transform="translate(1444.5 25.5) scale(0.708)" d="M6 4l13 8-13 8z" fill="${c.primary}" stroke="${c.primary}" stroke-width="2"/>
<text x="1500" y="39.235" text-anchor="middle" font-size="15" font-weight="550" fill="${c.primary}">重新拟合</text>
</g>
<text x="22" y="111.584" text-anchor="start" font-size="16" font-weight="600" fill="${c.ink}">数据集</text>
<rect x="84" y="95.5" width="24" height="21" rx="10.5" fill="${c.soft}"/>
<text x="96" y="110.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.mute}">2</text>
<path data-name="icon-folder" transform="translate(180 97) scale(0.75)" d="M2.5 6a2 2 0 012-2h5l2 3h8a2 2 0 012 2v9a2 2 0 01-2 2h-15a2 2 0 01-2-2z M3 11h18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<rect x="209" y="92" width="28" height="28" rx="7" fill="${c.tint}"/>
<path data-name="icon-plus" transform="translate(214.5 97.5) scale(0.708)" d="M5 12h14M12 5v14" fill="none" stroke="${c.accent}" stroke-width="2.2"/>
<rect x="13" y="130" width="228" height="62" rx="9" fill="${c.tint}" stroke="${c.accent}" stroke-opacity="0.26" stroke-width="1"/>
<circle cx="31" cy="152" r="4" fill="${c.blue}"/>
<text x="45" y="155.886" text-anchor="start" font-size="14" font-weight="600" fill="${c.ink}">mo-si-periodic</text>
<text x="45" y="177.188" text-anchor="start" font-size="12" font-weight="450" fill="${c.mute}">1,800 点</text>
<g data-name="spark">
<defs><linearGradient id="xf-common-shell-3-1" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="148" y2="172">
<stop offset="0" stop-color="${c.blue}" stop-opacity="0.18"/>
<stop offset="1" stop-color="${c.blue}" stop-opacity="0.015"/>
</linearGradient></defs>
<polygon points="{{p1}}" fill="url(#xf-common-shell-3-1)"/>
<polyline points="{{p2}}" fill="none" stroke="${c.blue}" stroke-width="1.3"/>
</g>
<circle cx="31" cy="224" r="4" fill="${c.lav}"/>
<text x="45" y="227.886" text-anchor="start" font-size="14" font-weight="600" fill="${c.ink}">single-layer</text>
<text x="45" y="249.188" text-anchor="start" font-size="12" font-weight="450" fill="${c.mute}">1,200 点</text>
<g data-name="spark">
<defs><linearGradient id="xf-common-shell-3-2" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="220" y2="244">
<stop offset="0" stop-color="${c.lav}" stop-opacity="0.18"/>
<stop offset="1" stop-color="${c.lav}" stop-opacity="0.015"/>
</linearGradient></defs>
<polygon points="{{p3}}" fill="url(#xf-common-shell-3-2)"/>
<polyline points="{{p4}}" fill="none" stroke="${c.lav}" stroke-width="1.3"/>
</g>
<path d="M22 282L232 282" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="22" y="320.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.mute}">分析流程</text>
<path data-name="icon-database" transform="translate(27 355) scale(0.833)" d="M4 6a8 3 0 1 0 16 0 8 3 0 1 0-16 0 M4 6v12a8 3 0 0 0 16 0V6M4 12a8 3 0 0 0 16 0" fill="none" stroke="${c.body}" stroke-width="1.85"/>
<text x="60" y="370.235" text-anchor="start" font-size="15" font-weight="500" fill="${c.body}">测量数据</text>
<path data-name="icon-check" transform="translate(211.5 357.5) scale(0.625)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.accent}" stroke-width="2.2"/>
<path data-name="icon-stack" transform="translate(27 406) scale(0.833)" d="m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5" fill="none" stroke="${c.body}" stroke-width="1.85"/>
<text x="60" y="421.235" text-anchor="start" font-size="15" font-weight="500" fill="${c.body}">样品结构</text>
<path data-name="icon-check" transform="translate(211.5 408.5) scale(0.625)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.accent}" stroke-width="2.2"/>
<path data-name="icon-setting" transform="translate(27 457) scale(0.833)" d="M3 7h5M12 7h9M3 17h10M17 17h4 M12 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0M17 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0" fill="none" stroke="${c.body}" stroke-width="1.85"/>
<text x="60" y="472.235" text-anchor="start" font-size="15" font-weight="500" fill="${c.body}">参数与约束</text>
<path data-name="icon-check" transform="translate(211.5 459.5) scale(0.625)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.accent}" stroke-width="2.2"/>
<path data-name="icon-activity" transform="translate(27 508) scale(0.833)" d="M2 12h5l3-8 4 16 3-8h5" fill="none" stroke="${c.body}" stroke-width="1.85"/>
<text x="60" y="523.235" text-anchor="start" font-size="15" font-weight="500" fill="${c.body}">拟合进度</text>
<path data-name="icon-check" transform="translate(211.5 510.5) scale(0.625)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.accent}" stroke-width="2.2"/>
<rect x="13" y="547" width="228" height="44" rx="8" fill="${c.tint}"/>
<rect x="13" y="557" width="3" height="24" rx="1.5" fill="${c.accent}"/>
<path data-name="icon-chart" transform="translate(27 559) scale(0.833)" d="M3 4v16h18 M6 15l5-6 4 3 6-8" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="574.235" text-anchor="start" font-size="15" font-weight="600" fill="${c.accent}">拟合结果</text>
<path data-name="icon-right" transform="translate(211 561) scale(0.667)" d="m9 6 6 6-6 6" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<path data-name="icon-bell" transform="translate(27 610) scale(0.833)" d="M2 19c7 0 5-15 10-15s3 15 10 15M12 8v2m0 3v2m0 3v2" fill="none" stroke="${c.subtle}" stroke-width="1.85"/>
<text x="60" y="625.235" text-anchor="start" font-size="15" font-weight="500" fill="${c.subtle}">不确定度</text>
<path d="M22 673L232 673" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="22" y="711.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.mute}">测量条件</text>
<path data-name="icon-setting" transform="translate(211.5 698.5) scale(0.708)" d="M3 7h5M12 7h9M3 17h10M17 17h4 M12 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0M17 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<text x="22" y="752.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">光源</text>
<text x="230" y="752.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">单色 X 射线</text>
<text x="22" y="786.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">波长 λ</text>
<text x="230" y="786.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">1.5406 Å</text>
<text x="22" y="820.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">扫描轴</text>
<text x="230" y="820.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">2θ</text>
<text x="22" y="854.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">数据点</text>
<text x="230" y="854.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">1,800 / 1,800</text>
<rect x="16" y="901" width="222" height="43" rx="8" fill="${c.soft}"/>
<path data-name="icon-help" transform="translate(28.5 914.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0M9 9a3 3 0 1 1 4 3c-1 .4-1 1-1 1.6M12 17v.1" fill="none" stroke="${c.mute}" stroke-width="1.85"/>
<text x="56" y="927.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.body}">操作引导</text>
<path data-name="icon-right" transform="translate(212.5 915.5) scale(0.625)" d="m9 6 6 6-6 6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path data-name="icon-shield" transform="translate(15.5 976.5) scale(0.625)" d="M12 2 4 5v6q0 7 8 11 8-4 8-11V5zM8 12l3 3 5-6" fill="none" stroke="${c.green}" stroke-width="1.85"/>
<text x="38" y="988.188" text-anchor="start" font-size="12" font-weight="450" fill="${c.mute}">源文件已校验</text>
<path d="M144 978L144 990" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="164" y="988.188" text-anchor="start" font-size="12" font-weight="500" fill="${c.mute}">mo-si-periodic.xy</text>
<text x="1578" y="988.188" text-anchor="end" font-size="12" font-weight="450" fill="${c.mute}">XRR Fitter    /    设计示例</text>
<circle cx="1206" cy="984" r="3" fill="${c.green}"/>
<text x="1218" y="988.188" text-anchor="start" font-size="12" font-weight="450" fill="${c.mute}">已完成</text>
<path d="M1280 978L1280 990" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="1302" y="988.188" text-anchor="start" font-size="12" font-weight="450" fill="${c.mute}">稳健对数损失</text>
</g>
`;

sheets["common-shell-4"] = c => `
<g data-name="shell">
<rect x="0" y="0" width="1600" height="68" fill="${c.base}"/>
<rect x="0" y="68" width="254" height="900" fill="${c.base}"/>
<rect x="1250" y="68" width="350" height="900" fill="${c.base}"/>
<rect x="0" y="968" width="1600" height="32" fill="${c.base}"/>
<path d="M254 68L254 968" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M1250 68L1250 968" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M0 68L1600 68" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M0 968L1600 968" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="logo">
<g transform="translate(23 18)">
<g transform="scale(1 1)">
<polygon points="0 22 16 14 32 22 16 30" fill="${c.dark ? `#086e73` : `#145762`}"/>
<polygon points="0 16 16 8 32 16 16 24" fill="#10968b"/>
<polygon points="0 10 16 2 32 10 16 18" fill="#39c1ae"/>
<polyline points="6 4 16 11 31 0" fill="none" stroke="#f4aa57" stroke-width="2.4"/>
</g></g>
</g>
<text x="65" y="42.329" text-anchor="start" font-size="21" font-weight="700" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">XRR Fitter</text>
<path d="M193 21L193 47" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path data-name="icon-folder" transform="translate(212 24) scale(0.833)" d="M2.5 6a2 2 0 012-2h5l2 3h8a2 2 0 012 2v9a2 2 0 01-2 2h-15a2 2 0 01-2-2z M3 11h18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<text x="242" y="39.235" text-anchor="start" font-size="15" font-weight="550" fill="${c.ink}">多层膜分析</text>
<path data-name="icon-chev" transform="translate(329.5 26.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path data-name="icon-ok" transform="translate(368 26) scale(0.667)" d="M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M8 12l3 3 5-6" fill="none" stroke="${c.green}" stroke-width="1.85"/>
<text x="390" y="38.537" text-anchor="start" font-size="13" font-weight="450" fill="${c.mute}">已保存</text>
<path d="M455 23L455 45" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path data-name="icon-back" transform="translate(472 25) scale(0.75)" d="M5 8h10a6 6 0 0 1 0 12h-3M9 3 4 8l5 5" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path data-name="icon-save" transform="translate(511 25) scale(0.75)" d="M4 3h13l4 4v14H3V3h1M8 3v6h8V3M7 21v-8h10v8" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<g data-name="tabs">
<rect x="685" y="18" width="230" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="688" y="21" width="112" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="744" y="38.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">独立拟合</text>
<text x="856" y="38.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">联合拟合</text>
</g>
<path data-name="icon-help" transform="translate(1176 24) scale(0.833)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0M9 9a3 3 0 1 1 4 3c-1 .4-1 1-1 1.6M12 17v.1" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
${c.dark ? `<path data-name="icon-sun" transform="translate(1220.5 24.5) scale(0.792)" d="M17 12a5 5 0 1 0-10 0 5 5 0 1 0 10 0M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5M17.5 17.5 19 19M5 19l1.5-1.5M17.5 6.5 19 5" fill="none" stroke="#acc2d2" stroke-width="1.85"/>` : `<path data-name="icon-moon" transform="translate(1220.5 24.5) scale(0.792)" d="M21 14a9 9 0 0 1-11-11 9 9 0 1 0 11 11Z" fill="none" stroke="#4c6576" stroke-width="1.85"/>`}
<path d="M1258 21L1258 47" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="btn · 导出">
<rect x="1280" y="15" width="108" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-down" transform="translate(1306.5 25.5) scale(0.708)" d="M12 3v12m-5-5 5 5 5-5M3 15v4q0 2 2 2h14q2 0 2-2v-4" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1346" y="38.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">导出</text>
</g>
<g data-name="btn · 暂停拟合">
<rect x="1401" y="15" width="174" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-pause" transform="translate(1446.5 25.5) scale(0.708)" d="M8 5v14M16 5v14" fill="none" stroke="${c.primary}" stroke-width="2"/>
<text x="1500" y="38.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">暂停拟合</text>
</g>
<text x="22" y="111.584" text-anchor="start" font-size="16" font-weight="600" fill="${c.ink}">数据集</text>
<rect x="84" y="95.5" width="24" height="21" rx="10.5" fill="${c.soft}"/>
<text x="96" y="110.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.mute}">2</text>
<path data-name="icon-folder" transform="translate(180 97) scale(0.75)" d="M2.5 6a2 2 0 012-2h5l2 3h8a2 2 0 012 2v9a2 2 0 01-2 2h-15a2 2 0 01-2-2z M3 11h18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<rect x="209" y="92" width="28" height="28" rx="7" fill="${c.tint}"/>
<path data-name="icon-plus" transform="translate(214.5 97.5) scale(0.708)" d="M5 12h14M12 5v14" fill="none" stroke="${c.accent}" stroke-width="2.2"/>
<rect x="13" y="130" width="228" height="62" rx="9" fill="${c.tint}" stroke="${c.accent}" stroke-opacity="0.26" stroke-width="1"/>
<circle cx="31" cy="152" r="4" fill="${c.blue}"/>
<text x="45" y="155.886" text-anchor="start" font-size="14" font-weight="600" fill="${c.ink}">mo-si-periodic</text>
<text x="45" y="177.188" text-anchor="start" font-size="12" font-weight="450" fill="${c.mute}">1,800 点</text>
<g data-name="spark">
<defs><linearGradient id="xf-common-shell-4-1" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="148" y2="172">
<stop offset="0" stop-color="${c.blue}" stop-opacity="0.18"/>
<stop offset="1" stop-color="${c.blue}" stop-opacity="0.015"/>
</linearGradient></defs>
<polygon points="{{p1}}" fill="url(#xf-common-shell-4-1)"/>
<polyline points="{{p2}}" fill="none" stroke="${c.blue}" stroke-width="1.3"/>
</g>
<circle cx="31" cy="224" r="4" fill="${c.lav}"/>
<text x="45" y="227.886" text-anchor="start" font-size="14" font-weight="600" fill="${c.ink}">single-layer</text>
<text x="45" y="249.188" text-anchor="start" font-size="12" font-weight="450" fill="${c.mute}">1,200 点</text>
<g data-name="spark">
<defs><linearGradient id="xf-common-shell-4-2" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="220" y2="244">
<stop offset="0" stop-color="${c.lav}" stop-opacity="0.18"/>
<stop offset="1" stop-color="${c.lav}" stop-opacity="0.015"/>
</linearGradient></defs>
<polygon points="{{p3}}" fill="url(#xf-common-shell-4-2)"/>
<polyline points="{{p4}}" fill="none" stroke="${c.lav}" stroke-width="1.3"/>
</g>
<path d="M22 282L232 282" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="22" y="320.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.mute}">分析流程</text>
<path data-name="icon-database" transform="translate(27 355) scale(0.833)" d="M4 6a8 3 0 1 0 16 0 8 3 0 1 0-16 0 M4 6v12a8 3 0 0 0 16 0V6M4 12a8 3 0 0 0 16 0" fill="none" stroke="${c.body}" stroke-width="1.85"/>
<text x="60" y="370.235" text-anchor="start" font-size="15" font-weight="500" fill="${c.body}">测量数据</text>
<path data-name="icon-check" transform="translate(211.5 357.5) scale(0.625)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.accent}" stroke-width="2.2"/>
<path data-name="icon-stack" transform="translate(27 406) scale(0.833)" d="m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5" fill="none" stroke="${c.body}" stroke-width="1.85"/>
<text x="60" y="421.235" text-anchor="start" font-size="15" font-weight="500" fill="${c.body}">样品结构</text>
<path data-name="icon-check" transform="translate(211.5 408.5) scale(0.625)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.accent}" stroke-width="2.2"/>
<path data-name="icon-setting" transform="translate(27 457) scale(0.833)" d="M3 7h5M12 7h9M3 17h10M17 17h4 M12 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0M17 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0" fill="none" stroke="${c.body}" stroke-width="1.85"/>
<text x="60" y="472.235" text-anchor="start" font-size="15" font-weight="500" fill="${c.body}">参数与约束</text>
<path data-name="icon-check" transform="translate(211.5 459.5) scale(0.625)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.accent}" stroke-width="2.2"/>
<rect x="13" y="496" width="228" height="44" rx="8" fill="${c.tint}"/>
<rect x="13" y="506" width="3" height="24" rx="1.5" fill="${c.accent}"/>
<path data-name="icon-activity" transform="translate(27 508) scale(0.833)" d="M2 12h5l3-8 4 16 3-8h5" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="523.235" text-anchor="start" font-size="15" font-weight="600" fill="${c.accent}">拟合进度</text>
<path data-name="icon-right" transform="translate(211 510) scale(0.667)" d="m9 6 6 6-6 6" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<path data-name="icon-chart" transform="translate(27 559) scale(0.833)" d="M3 4v16h18 M6 15l5-6 4 3 6-8" fill="none" stroke="${c.subtle}" stroke-width="1.85"/>
<text x="60" y="574.235" text-anchor="start" font-size="15" font-weight="500" fill="${c.subtle}">拟合结果</text>
<path data-name="icon-bell" transform="translate(27 610) scale(0.833)" d="M2 19c7 0 5-15 10-15s3 15 10 15M12 8v2m0 3v2m0 3v2" fill="none" stroke="${c.subtle}" stroke-width="1.85"/>
<text x="60" y="625.235" text-anchor="start" font-size="15" font-weight="500" fill="${c.subtle}">不确定度</text>
<path d="M22 673L232 673" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="22" y="711.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.mute}">测量条件</text>
<path data-name="icon-setting" transform="translate(211.5 698.5) scale(0.708)" d="M3 7h5M12 7h9M3 17h10M17 17h4 M12 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0M17 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<text x="22" y="752.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">光源</text>
<text x="230" y="752.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">单色 X 射线</text>
<text x="22" y="786.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">波长 λ</text>
<text x="230" y="786.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">1.5406 Å</text>
<text x="22" y="820.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">扫描轴</text>
<text x="230" y="820.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">2θ</text>
<text x="22" y="854.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">数据点</text>
<text x="230" y="854.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">1,800 / 1,800</text>
<rect x="16" y="901" width="222" height="43" rx="8" fill="${c.soft}"/>
<path data-name="icon-help" transform="translate(28.5 914.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0M9 9a3 3 0 1 1 4 3c-1 .4-1 1-1 1.6M12 17v.1" fill="none" stroke="${c.mute}" stroke-width="1.85"/>
<text x="56" y="927.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.body}">操作引导</text>
<path data-name="icon-right" transform="translate(212.5 915.5) scale(0.625)" d="m9 6 6 6-6 6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path data-name="icon-shield" transform="translate(15.5 976.5) scale(0.625)" d="M12 2 4 5v6q0 7 8 11 8-4 8-11V5zM8 12l3 3 5-6" fill="none" stroke="${c.green}" stroke-width="1.85"/>
<text x="38" y="988.188" text-anchor="start" font-size="12" font-weight="450" fill="${c.mute}">源文件已校验</text>
<path d="M144 978L144 990" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="164" y="988.188" text-anchor="start" font-size="12" font-weight="500" fill="${c.mute}">mo-si-periodic.xy</text>
<text x="1578" y="988.188" text-anchor="end" font-size="12" font-weight="450" fill="${c.mute}">XRR Fitter    /    设计示例</text>
<circle cx="1206" cy="984" r="3" fill="${c.orange}"/>
<text x="1218" y="988.188" text-anchor="start" font-size="12" font-weight="450" fill="${c.mute}">计算中</text>
<path d="M1280 978L1280 990" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="1302" y="988.188" text-anchor="start" font-size="12" font-weight="450" fill="${c.mute}">稳健对数损失</text>
</g>
`;

sheets["common-shell-5"] = c => `
<g data-name="shell">
<rect x="0" y="0" width="1600" height="68" fill="${c.base}"/>
<rect x="0" y="68" width="254" height="900" fill="${c.base}"/>
<rect x="1250" y="68" width="350" height="900" fill="${c.base}"/>
<rect x="0" y="968" width="1600" height="32" fill="${c.base}"/>
<path d="M254 68L254 968" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M1250 68L1250 968" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M0 68L1600 68" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M0 968L1600 968" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="logo">
<g transform="translate(23 18)">
<g transform="scale(1 1)">
<polygon points="0 22 16 14 32 22 16 30" fill="${c.dark ? `#086e73` : `#145762`}"/>
<polygon points="0 16 16 8 32 16 16 24" fill="#10968b"/>
<polygon points="0 10 16 2 32 10 16 18" fill="#39c1ae"/>
<polyline points="6 4 16 11 31 0" fill="none" stroke="#f4aa57" stroke-width="2.4"/>
</g></g>
</g>
<text x="65" y="42.329" text-anchor="start" font-size="21" font-weight="700" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">XRR Fitter</text>
<path d="M193 21L193 47" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path data-name="icon-folder" transform="translate(212 24) scale(0.833)" d="M2.5 6a2 2 0 012-2h5l2 3h8a2 2 0 012 2v9a2 2 0 01-2 2h-15a2 2 0 01-2-2z M3 11h18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<text x="242" y="39.235" text-anchor="start" font-size="15" font-weight="550" fill="${c.ink}">多层膜分析</text>
<path data-name="icon-chev" transform="translate(329.5 26.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path data-name="icon-ok" transform="translate(368 26) scale(0.667)" d="M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M8 12l3 3 5-6" fill="none" stroke="${c.green}" stroke-width="1.85"/>
<text x="390" y="38.537" text-anchor="start" font-size="13" font-weight="450" fill="${c.mute}">已保存</text>
<path d="M455 23L455 45" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path data-name="icon-back" transform="translate(472 25) scale(0.75)" d="M5 8h10a6 6 0 0 1 0 12h-3M9 3 4 8l5 5" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path data-name="icon-save" transform="translate(511 25) scale(0.75)" d="M4 3h13l4 4v14H3V3h1M8 3v6h8V3M7 21v-8h10v8" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<g data-name="tabs">
<rect x="685" y="18" width="230" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="688" y="21" width="112" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="744" y="38.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">独立拟合</text>
<text x="856" y="38.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">联合拟合</text>
</g>
<path data-name="icon-help" transform="translate(1176 24) scale(0.833)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0M9 9a3 3 0 1 1 4 3c-1 .4-1 1-1 1.6M12 17v.1" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
${c.dark ? `<path data-name="icon-sun" transform="translate(1220.5 24.5) scale(0.792)" d="M17 12a5 5 0 1 0-10 0 5 5 0 1 0 10 0M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5M17.5 17.5 19 19M5 19l1.5-1.5M17.5 6.5 19 5" fill="none" stroke="#acc2d2" stroke-width="1.85"/>` : `<path data-name="icon-moon" transform="translate(1220.5 24.5) scale(0.792)" d="M21 14a9 9 0 0 1-11-11 9 9 0 1 0 11 11Z" fill="none" stroke="#4c6576" stroke-width="1.85"/>`}
<path d="M1258 21L1258 47" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="btn · 导出">
<rect x="1280" y="15" width="108" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-down" transform="translate(1306.5 25.5) scale(0.708)" d="M12 3v12m-5-5 5 5 5-5M3 15v4q0 2 2 2h14q2 0 2-2v-4" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1346" y="38.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">导出</text>
</g>
<g data-name="btn · 重新拟合">
<rect x="1401" y="15" width="174" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-play" transform="translate(1444.5 25.5) scale(0.708)" d="M6 4l13 8-13 8z" fill="${c.primary}" stroke="${c.primary}" stroke-width="2"/>
<text x="1500" y="39.235" text-anchor="middle" font-size="15" font-weight="550" fill="${c.primary}">重新拟合</text>
</g>
<text x="22" y="111.584" text-anchor="start" font-size="16" font-weight="600" fill="${c.ink}">数据集</text>
<rect x="84" y="95.5" width="24" height="21" rx="10.5" fill="${c.soft}"/>
<text x="96" y="110.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.mute}">2</text>
<path data-name="icon-folder" transform="translate(180 97) scale(0.75)" d="M2.5 6a2 2 0 012-2h5l2 3h8a2 2 0 012 2v9a2 2 0 01-2 2h-15a2 2 0 01-2-2z M3 11h18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<rect x="209" y="92" width="28" height="28" rx="7" fill="${c.tint}"/>
<path data-name="icon-plus" transform="translate(214.5 97.5) scale(0.708)" d="M5 12h14M12 5v14" fill="none" stroke="${c.accent}" stroke-width="2.2"/>
<rect x="13" y="130" width="228" height="62" rx="9" fill="${c.tint}" stroke="${c.accent}" stroke-opacity="0.26" stroke-width="1"/>
<circle cx="31" cy="152" r="4" fill="${c.blue}"/>
<text x="45" y="155.886" text-anchor="start" font-size="14" font-weight="600" fill="${c.ink}">mo-si-periodic</text>
<text x="45" y="177.188" text-anchor="start" font-size="12" font-weight="450" fill="${c.mute}">1,800 点</text>
<g data-name="spark">
<defs><linearGradient id="xf-common-shell-5-1" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="148" y2="172">
<stop offset="0" stop-color="${c.blue}" stop-opacity="0.18"/>
<stop offset="1" stop-color="${c.blue}" stop-opacity="0.015"/>
</linearGradient></defs>
<polygon points="{{p1}}" fill="url(#xf-common-shell-5-1)"/>
<polyline points="{{p2}}" fill="none" stroke="${c.blue}" stroke-width="1.3"/>
</g>
<circle cx="31" cy="224" r="4" fill="${c.lav}"/>
<text x="45" y="227.886" text-anchor="start" font-size="14" font-weight="600" fill="${c.ink}">single-layer</text>
<text x="45" y="249.188" text-anchor="start" font-size="12" font-weight="450" fill="${c.mute}">1,200 点</text>
<g data-name="spark">
<defs><linearGradient id="xf-common-shell-5-2" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="220" y2="244">
<stop offset="0" stop-color="${c.lav}" stop-opacity="0.18"/>
<stop offset="1" stop-color="${c.lav}" stop-opacity="0.015"/>
</linearGradient></defs>
<polygon points="{{p3}}" fill="url(#xf-common-shell-5-2)"/>
<polyline points="{{p4}}" fill="none" stroke="${c.lav}" stroke-width="1.3"/>
</g>
<path d="M22 282L232 282" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="22" y="320.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.mute}">分析流程</text>
<path data-name="icon-database" transform="translate(27 355) scale(0.833)" d="M4 6a8 3 0 1 0 16 0 8 3 0 1 0-16 0 M4 6v12a8 3 0 0 0 16 0V6M4 12a8 3 0 0 0 16 0" fill="none" stroke="${c.body}" stroke-width="1.85"/>
<text x="60" y="370.235" text-anchor="start" font-size="15" font-weight="500" fill="${c.body}">测量数据</text>
<path data-name="icon-check" transform="translate(211.5 357.5) scale(0.625)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.accent}" stroke-width="2.2"/>
<path data-name="icon-stack" transform="translate(27 406) scale(0.833)" d="m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5" fill="none" stroke="${c.body}" stroke-width="1.85"/>
<text x="60" y="421.235" text-anchor="start" font-size="15" font-weight="500" fill="${c.body}">样品结构</text>
<path data-name="icon-check" transform="translate(211.5 408.5) scale(0.625)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.accent}" stroke-width="2.2"/>
<path data-name="icon-setting" transform="translate(27 457) scale(0.833)" d="M3 7h5M12 7h9M3 17h10M17 17h4 M12 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0M17 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0" fill="none" stroke="${c.body}" stroke-width="1.85"/>
<text x="60" y="472.235" text-anchor="start" font-size="15" font-weight="500" fill="${c.body}">参数与约束</text>
<path data-name="icon-check" transform="translate(211.5 459.5) scale(0.625)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.accent}" stroke-width="2.2"/>
<path data-name="icon-activity" transform="translate(27 508) scale(0.833)" d="M2 12h5l3-8 4 16 3-8h5" fill="none" stroke="${c.body}" stroke-width="1.85"/>
<text x="60" y="523.235" text-anchor="start" font-size="15" font-weight="500" fill="${c.body}">拟合进度</text>
<path data-name="icon-check" transform="translate(211.5 510.5) scale(0.625)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.accent}" stroke-width="2.2"/>
<path data-name="icon-chart" transform="translate(27 559) scale(0.833)" d="M3 4v16h18 M6 15l5-6 4 3 6-8" fill="none" stroke="${c.body}" stroke-width="1.85"/>
<text x="60" y="574.235" text-anchor="start" font-size="15" font-weight="500" fill="${c.body}">拟合结果</text>
<path data-name="icon-check" transform="translate(211.5 561.5) scale(0.625)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.accent}" stroke-width="2.2"/>
<rect x="13" y="598" width="228" height="44" rx="8" fill="${c.tint}"/>
<rect x="13" y="608" width="3" height="24" rx="1.5" fill="${c.accent}"/>
<path data-name="icon-bell" transform="translate(27 610) scale(0.833)" d="M2 19c7 0 5-15 10-15s3 15 10 15M12 8v2m0 3v2m0 3v2" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="625.235" text-anchor="start" font-size="15" font-weight="600" fill="${c.accent}">不确定度</text>
<path data-name="icon-right" transform="translate(211 612) scale(0.667)" d="m9 6 6 6-6 6" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<path d="M22 673L232 673" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="22" y="711.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.mute}">测量条件</text>
<path data-name="icon-setting" transform="translate(211.5 698.5) scale(0.708)" d="M3 7h5M12 7h9M3 17h10M17 17h4 M12 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0M17 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<text x="22" y="752.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">光源</text>
<text x="230" y="752.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">单色 X 射线</text>
<text x="22" y="786.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">波长 λ</text>
<text x="230" y="786.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">1.5406 Å</text>
<text x="22" y="820.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">扫描轴</text>
<text x="230" y="820.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">2θ</text>
<text x="22" y="854.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">数据点</text>
<text x="230" y="854.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">1,800 / 1,800</text>
<rect x="16" y="901" width="222" height="43" rx="8" fill="${c.soft}"/>
<path data-name="icon-help" transform="translate(28.5 914.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0M9 9a3 3 0 1 1 4 3c-1 .4-1 1-1 1.6M12 17v.1" fill="none" stroke="${c.mute}" stroke-width="1.85"/>
<text x="56" y="927.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.body}">操作引导</text>
<path data-name="icon-right" transform="translate(212.5 915.5) scale(0.625)" d="m9 6 6 6-6 6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path data-name="icon-shield" transform="translate(15.5 976.5) scale(0.625)" d="M12 2 4 5v6q0 7 8 11 8-4 8-11V5zM8 12l3 3 5-6" fill="none" stroke="${c.green}" stroke-width="1.85"/>
<text x="38" y="988.188" text-anchor="start" font-size="12" font-weight="450" fill="${c.mute}">源文件已校验</text>
<path d="M144 978L144 990" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="164" y="988.188" text-anchor="start" font-size="12" font-weight="500" fill="${c.mute}">mo-si-periodic.xy</text>
<text x="1578" y="988.188" text-anchor="end" font-size="12" font-weight="450" fill="${c.mute}">XRR Fitter    /    设计示例</text>
<circle cx="1206" cy="984" r="3" fill="${c.green}"/>
<text x="1218" y="988.188" text-anchor="start" font-size="12" font-weight="450" fill="${c.mute}">已完成</text>
<path d="M1280 978L1280 990" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="1302" y="988.188" text-anchor="start" font-size="12" font-weight="450" fill="${c.mute}">稳健对数损失</text>
</g>
`;

sheets["common-shell-6"] = c => `
<g data-name="shell">
<rect x="0" y="0" width="1600" height="68" fill="${c.base}"/>
<rect x="0" y="68" width="254" height="900" fill="${c.base}"/>
<rect x="1250" y="68" width="350" height="900" fill="${c.base}"/>
<rect x="0" y="968" width="1600" height="32" fill="${c.base}"/>
<path d="M254 68L254 968" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M1250 68L1250 968" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M0 68L1600 68" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M0 968L1600 968" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="logo">
<g transform="translate(23 18)">
<g transform="scale(1 1)">
<polygon points="0 22 16 14 32 22 16 30" fill="${c.dark ? `#086e73` : `#145762`}"/>
<polygon points="0 16 16 8 32 16 16 24" fill="#10968b"/>
<polygon points="0 10 16 2 32 10 16 18" fill="#39c1ae"/>
<polyline points="6 4 16 11 31 0" fill="none" stroke="#f4aa57" stroke-width="2.4"/>
</g></g>
</g>
<text x="65" y="42.329" text-anchor="start" font-size="21" font-weight="700" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">XRR Fitter</text>
<path d="M193 21L193 47" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path data-name="icon-folder" transform="translate(212 24) scale(0.833)" d="M2.5 6a2 2 0 012-2h5l2 3h8a2 2 0 012 2v9a2 2 0 01-2 2h-15a2 2 0 01-2-2z M3 11h18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<text x="242" y="39.235" text-anchor="start" font-size="15" font-weight="550" fill="${c.ink}">多层膜分析</text>
<path data-name="icon-chev" transform="translate(329.5 26.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path data-name="icon-ok" transform="translate(368 26) scale(0.667)" d="M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M8 12l3 3 5-6" fill="none" stroke="${c.green}" stroke-width="1.85"/>
<text x="390" y="38.537" text-anchor="start" font-size="13" font-weight="450" fill="${c.mute}">已保存</text>
<path d="M455 23L455 45" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path data-name="icon-back" transform="translate(472 25) scale(0.75)" d="M5 8h10a6 6 0 0 1 0 12h-3M9 3 4 8l5 5" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path data-name="icon-save" transform="translate(511 25) scale(0.75)" d="M4 3h13l4 4v14H3V3h1M8 3v6h8V3M7 21v-8h10v8" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<g data-name="tabs">
<rect x="685" y="18" width="230" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="688" y="21" width="112" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="744" y="38.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">独立拟合</text>
<text x="856" y="38.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">联合拟合</text>
</g>
<path data-name="icon-help" transform="translate(1176 24) scale(0.833)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0M9 9a3 3 0 1 1 4 3c-1 .4-1 1-1 1.6M12 17v.1" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
${c.dark ? `<path data-name="icon-sun" transform="translate(1220.5 24.5) scale(0.792)" d="M17 12a5 5 0 1 0-10 0 5 5 0 1 0 10 0M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5M17.5 17.5 19 19M5 19l1.5-1.5M17.5 6.5 19 5" fill="none" stroke="#acc2d2" stroke-width="1.85"/>` : `<path data-name="icon-moon" transform="translate(1220.5 24.5) scale(0.792)" d="M21 14a9 9 0 0 1-11-11 9 9 0 1 0 11 11Z" fill="none" stroke="#4c6576" stroke-width="1.85"/>`}
<path d="M1258 21L1258 47" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="btn · 导出">
<rect x="1280" y="15" width="108" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-down" transform="translate(1306.5 25.5) scale(0.708)" d="M12 3v12m-5-5 5 5 5-5M3 15v4q0 2 2 2h14q2 0 2-2v-4" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1346" y="38.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">导出</text>
</g>
<g data-name="btn · 开始拟合">
<rect x="1401" y="15" width="174" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-play" transform="translate(1444.5 25.5) scale(0.708)" d="M6 4l13 8-13 8z" fill="${c.primary}" stroke="${c.primary}" stroke-width="2"/>
<text x="1500" y="39.235" text-anchor="middle" font-size="15" font-weight="550" fill="${c.primary}">开始拟合</text>
</g>
<text x="22" y="111.584" text-anchor="start" font-size="16" font-weight="600" fill="${c.ink}">数据集</text>
<rect x="84" y="95.5" width="24" height="21" rx="10.5" fill="${c.soft}"/>
<text x="96" y="110.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.mute}">2</text>
<path data-name="icon-folder" transform="translate(180 97) scale(0.75)" d="M2.5 6a2 2 0 012-2h5l2 3h8a2 2 0 012 2v9a2 2 0 01-2 2h-15a2 2 0 01-2-2z M3 11h18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<rect x="209" y="92" width="28" height="28" rx="7" fill="${c.tint}"/>
<path data-name="icon-plus" transform="translate(214.5 97.5) scale(0.708)" d="M5 12h14M12 5v14" fill="none" stroke="${c.accent}" stroke-width="2.2"/>
<rect x="13" y="130" width="228" height="62" rx="9" fill="${c.tint}" stroke="${c.accent}" stroke-opacity="0.26" stroke-width="1"/>
<circle cx="31" cy="152" r="4" fill="${c.blue}"/>
<text x="45" y="155.886" text-anchor="start" font-size="14" font-weight="600" fill="${c.ink}">mo-si-periodic</text>
<text x="45" y="177.188" text-anchor="start" font-size="12" font-weight="450" fill="${c.mute}">1,800 点</text>
<g data-name="spark">
<defs><linearGradient id="xf-common-shell-6-1" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="148" y2="172">
<stop offset="0" stop-color="${c.blue}" stop-opacity="0.18"/>
<stop offset="1" stop-color="${c.blue}" stop-opacity="0.015"/>
</linearGradient></defs>
<polygon points="{{p1}}" fill="url(#xf-common-shell-6-1)"/>
<polyline points="{{p2}}" fill="none" stroke="${c.blue}" stroke-width="1.3"/>
</g>
<circle cx="31" cy="224" r="4" fill="${c.lav}"/>
<text x="45" y="227.886" text-anchor="start" font-size="14" font-weight="600" fill="${c.ink}">single-layer</text>
<text x="45" y="249.188" text-anchor="start" font-size="12" font-weight="450" fill="${c.mute}">1,200 点</text>
<g data-name="spark">
<defs><linearGradient id="xf-common-shell-6-2" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="220" y2="244">
<stop offset="0" stop-color="${c.lav}" stop-opacity="0.18"/>
<stop offset="1" stop-color="${c.lav}" stop-opacity="0.015"/>
</linearGradient></defs>
<polygon points="{{p3}}" fill="url(#xf-common-shell-6-2)"/>
<polyline points="{{p4}}" fill="none" stroke="${c.lav}" stroke-width="1.3"/>
</g>
<path d="M22 282L232 282" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="22" y="320.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.mute}">分析流程</text>
<rect x="13" y="343" width="228" height="44" rx="8" fill="${c.tint}"/>
<rect x="13" y="353" width="3" height="24" rx="1.5" fill="${c.accent}"/>
<path data-name="icon-database" transform="translate(27 355) scale(0.833)" d="M4 6a8 3 0 1 0 16 0 8 3 0 1 0-16 0 M4 6v12a8 3 0 0 0 16 0V6M4 12a8 3 0 0 0 16 0" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="370.235" text-anchor="start" font-size="15" font-weight="600" fill="${c.accent}">测量数据</text>
<path data-name="icon-right" transform="translate(211 357) scale(0.667)" d="m9 6 6 6-6 6" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<path data-name="icon-stack" transform="translate(27 406) scale(0.833)" d="m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5" fill="none" stroke="${c.body}" stroke-width="1.85"/>
<text x="60" y="421.235" text-anchor="start" font-size="15" font-weight="500" fill="${c.body}">样品结构</text>
<path data-name="icon-setting" transform="translate(27 457) scale(0.833)" d="M3 7h5M12 7h9M3 17h10M17 17h4 M12 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0M17 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0" fill="none" stroke="${c.body}" stroke-width="1.85"/>
<text x="60" y="472.235" text-anchor="start" font-size="15" font-weight="500" fill="${c.body}">参数与约束</text>
<path data-name="icon-activity" transform="translate(27 508) scale(0.833)" d="M2 12h5l3-8 4 16 3-8h5" fill="none" stroke="${c.subtle}" stroke-width="1.85"/>
<text x="60" y="523.235" text-anchor="start" font-size="15" font-weight="500" fill="${c.subtle}">拟合进度</text>
<path data-name="icon-chart" transform="translate(27 559) scale(0.833)" d="M3 4v16h18 M6 15l5-6 4 3 6-8" fill="none" stroke="${c.subtle}" stroke-width="1.85"/>
<text x="60" y="574.235" text-anchor="start" font-size="15" font-weight="500" fill="${c.subtle}">拟合结果</text>
<path data-name="icon-bell" transform="translate(27 610) scale(0.833)" d="M2 19c7 0 5-15 10-15s3 15 10 15M12 8v2m0 3v2m0 3v2" fill="none" stroke="${c.subtle}" stroke-width="1.85"/>
<text x="60" y="625.235" text-anchor="start" font-size="15" font-weight="500" fill="${c.subtle}">不确定度</text>
<path d="M22 673L232 673" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="22" y="711.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.mute}">测量条件</text>
<path data-name="icon-setting" transform="translate(211.5 698.5) scale(0.708)" d="M3 7h5M12 7h9M3 17h10M17 17h4 M12 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0M17 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<text x="22" y="752.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">光源</text>
<text x="230" y="752.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">单色 X 射线</text>
<text x="22" y="786.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">波长 λ</text>
<text x="230" y="786.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">1.5406 Å</text>
<text x="22" y="820.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">扫描轴</text>
<text x="230" y="820.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">2θ</text>
<text x="22" y="854.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">数据点</text>
<text x="230" y="854.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">1,800 / 1,800</text>
<rect x="16" y="901" width="222" height="43" rx="8" fill="${c.soft}"/>
<path data-name="icon-help" transform="translate(28.5 914.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0M9 9a3 3 0 1 1 4 3c-1 .4-1 1-1 1.6M12 17v.1" fill="none" stroke="${c.mute}" stroke-width="1.85"/>
<text x="56" y="927.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.body}">操作引导</text>
<path data-name="icon-right" transform="translate(212.5 915.5) scale(0.625)" d="m9 6 6 6-6 6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path data-name="icon-shield" transform="translate(15.5 976.5) scale(0.625)" d="M12 2 4 5v6q0 7 8 11 8-4 8-11V5zM8 12l3 3 5-6" fill="none" stroke="${c.green}" stroke-width="1.85"/>
<text x="38" y="988.188" text-anchor="start" font-size="12" font-weight="450" fill="${c.mute}">源文件已校验</text>
<path d="M144 978L144 990" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="164" y="988.188" text-anchor="start" font-size="12" font-weight="500" fill="${c.mute}">mo-si-periodic.xy</text>
<text x="1578" y="988.188" text-anchor="end" font-size="12" font-weight="450" fill="${c.mute}">XRR Fitter    /    设计示例</text>
<circle cx="1206" cy="984" r="3" fill="${c.green}"/>
<text x="1218" y="988.188" text-anchor="start" font-size="12" font-weight="450" fill="${c.mute}">就绪</text>
<path d="M1280 978L1280 990" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="1302" y="988.188" text-anchor="start" font-size="12" font-weight="450" fill="${c.mute}">稳健对数损失</text>
</g>
`;

sheets["common-graph-7"] = c => `
<g data-name="graph">
${c.dark ? `` : `<rect x="273" y="90" width="958" height="545" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="545" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="545" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="298" y="128.631" text-anchor="start" font-size="19" font-weight="630" fill="${c.ink}">反射率曲线</text>
<path d="M417 112L417 132" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="435" y="127.235" text-anchor="start" font-size="15" font-weight="500" fill="${c.mute}">mo-si-periodic</text>
<rect x="976" y="107" width="30" height="30" rx="6" fill="${c.tint}"/>
<path data-name="icon-aim" transform="translate(982 113) scale(0.75)" d="M20 12a8 8 0 1 1-16 0 8 8 0 1 1 16 0M12 1v6M12 17v6M1 12h6M17 12h6M12 12h.1" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<path data-name="icon-move" transform="translate(1020 113) scale(0.75)" d="M12 2v20M2 12h20M9 5l3-3 3 3M9 19l3 3 3-3M5 9l-3 3 3 3M19 9l3 3-3 3" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path data-name="icon-zoom" transform="translate(1058 113) scale(0.75)" d="M17 10.5a6.8 6.8 0 1 1-13.6 0 6.8 6.8 0 1 1 13.6 0M15.5 15.5 21 21M7 10.5h6.4M10.2 7.3v6.4" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path data-name="icon-range" transform="translate(1096 113) scale(0.75)" d="M6 3H3v18h3M18 3h3v18h-3M8 12h8" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path data-name="icon-reset" transform="translate(1134 113) scale(0.75)" d="M3 5v6h6 M3.5 10a8.5 8.5 0 1 1 1.4 7" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M1170 112L1170 132" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path data-name="icon-box" transform="translate(1186 113) scale(0.75)" d="M8 3H3v5M16 3h5v5M3 16v5h5M16 21h5v-5" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M274 153L1230 153" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<circle cx="304" cy="185" r="3.7" fill="${c.blue}"/>
<text x="316" y="189.537" text-anchor="start" font-size="13" font-weight="500" fill="${c.body}">观测数据</text>
<path d="M396 185L417 185" fill="none" stroke="${c.orange}" stroke-width="2.4"/>
<text x="425" y="189.537" text-anchor="start" font-size="13" font-weight="500" fill="${c.body}">参考模型</text>
<path data-name="icon-eye" transform="translate(506.5 176.5) scale(0.708)" d="M2 12q10-16 20 0-10 16-20 0ZM15 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0" fill="none" stroke="${c.subtle}" stroke-width="1.85"/>
<g data-name="tabs">
<rect x="975" y="169" width="230" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="978" y="172" width="74.667" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1015.333" y="189.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">对数 R</text>
<text x="1090" y="189.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">原始强度</text>
<text x="1164.667" y="189.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">qz⁴ · R</text>
</g>
<path d="M356 235.22L1198 235.22" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="239.757" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁰</text>
<path d="M356 273.408L1198 273.408" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="277.945" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻¹</text>
<path d="M356 311.596L1198 311.596" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="316.133" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻²</text>
<path d="M356 349.784L1198 349.784" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="354.321" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻³</text>
<path d="M356 387.972L1198 387.972" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="392.509" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻⁴</text>
<path d="M356 426.161L1198 426.161" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="430.698" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻⁵</text>
<path d="M356 464.349L1198 464.349" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="468.886" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻⁶</text>
<path d="M356 502.537L1198 502.537" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="507.074" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻⁷</text>
<path d="M356 540.725L1198 540.725" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="545.262" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻⁸</text>
<path d="M356 223L356 556" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="356" y="581.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">0</text>
<path d="M426.167 223L426.167 556" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="426.167" y="581.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">1</text>
<path d="M496.333 223L496.333 556" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="496.333" y="581.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">2</text>
<path d="M566.5 223L566.5 556" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="566.5" y="581.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">3</text>
<path d="M636.667 223L636.667 556" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="636.667" y="581.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">4</text>
<path d="M706.833 223L706.833 556" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="706.833" y="581.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">5</text>
<path d="M777 223L777 556" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="777" y="581.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">6</text>
<path d="M847.167 223L847.167 556" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="847.167" y="581.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">7</text>
<path d="M917.333 223L917.333 556" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="917.333" y="581.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">8</text>
<path d="M987.5 223L987.5 556" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="987.5" y="581.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">9</text>
<path d="M1057.667 223L1057.667 556" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="1057.667" y="581.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">10</text>
<path d="M1127.833 223L1127.833 556" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="1127.833" y="581.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">11</text>
<path d="M1198 223L1198 556" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="1198" y="581.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">12</text>
<path d="M356 223L356 556" fill="none" stroke="${c.edge}" stroke-width="1.15"/>
<path d="M356 556L1198 556" fill="none" stroke="${c.edge}" stroke-width="1.15"/>
<g transform="translate(302 389.5)">
<g transform="rotate(-90)">
<text x="0" y="4.886" text-anchor="middle" font-size="14" font-weight="520" fill="${c.body}">反射率 R</text>
</g></g>
<text x="777" y="612.886" text-anchor="middle" font-size="14" font-weight="520" fill="${c.body}">散射角 2θ  (°)</text>
<defs><clipPath id="xf-common-graph-7-3"><rect x="354" y="223" width="846" height="333" rx="0"/></clipPath></defs>
<g clip-path="url(#xf-common-graph-7-3)">
<path data-name="观测点" d="{{p59}}" fill="none" stroke="${c.blue}" stroke-opacity="0.85" stroke-width="4.8"/>
<polyline points="{{p60}}" fill="none" stroke="${c.orange}" stroke-width="1.75"/>
</g>
</g>
`;

sheets["common-graph-8"] = c => `
<g data-name="graph">
${c.dark ? `` : `<rect x="273" y="90" width="958" height="385" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="385" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="385" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="298" y="128.631" text-anchor="start" font-size="19" font-weight="630" fill="${c.ink}">反射率曲线</text>
<path d="M417 112L417 132" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="435" y="127.235" text-anchor="start" font-size="15" font-weight="500" fill="${c.mute}">mo-si-periodic</text>
<rect x="976" y="107" width="30" height="30" rx="6" fill="${c.tint}"/>
<path data-name="icon-aim" transform="translate(982 113) scale(0.75)" d="M20 12a8 8 0 1 1-16 0 8 8 0 1 1 16 0M12 1v6M12 17v6M1 12h6M17 12h6M12 12h.1" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<path data-name="icon-move" transform="translate(1020 113) scale(0.75)" d="M12 2v20M2 12h20M9 5l3-3 3 3M9 19l3 3 3-3M5 9l-3 3 3 3M19 9l3 3-3 3" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path data-name="icon-zoom" transform="translate(1058 113) scale(0.75)" d="M17 10.5a6.8 6.8 0 1 1-13.6 0 6.8 6.8 0 1 1 13.6 0M15.5 15.5 21 21M7 10.5h6.4M10.2 7.3v6.4" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path data-name="icon-range" transform="translate(1096 113) scale(0.75)" d="M6 3H3v18h3M18 3h3v18h-3M8 12h8" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path data-name="icon-reset" transform="translate(1134 113) scale(0.75)" d="M3 5v6h6 M3.5 10a8.5 8.5 0 1 1 1.4 7" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M1170 112L1170 132" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path data-name="icon-box" transform="translate(1186 113) scale(0.75)" d="M8 3H3v5M16 3h5v5M3 16v5h5M16 21h5v-5" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M274 153L1230 153" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<circle cx="304" cy="185" r="3.7" fill="${c.blue}"/>
<text x="316" y="189.537" text-anchor="start" font-size="13" font-weight="500" fill="${c.body}">观测数据</text>
<path d="M396 185L417 185" fill="none" stroke="${c.orange}" stroke-width="2.4"/>
<text x="425" y="189.537" text-anchor="start" font-size="13" font-weight="500" fill="${c.body}">参考模型</text>
<path data-name="icon-eye" transform="translate(506.5 176.5) scale(0.708)" d="M2 12q10-16 20 0-10 16-20 0ZM15 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0" fill="none" stroke="${c.subtle}" stroke-width="1.85"/>
<g data-name="tabs">
<rect x="975" y="169" width="230" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="978" y="172" width="74.667" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1015.333" y="189.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">对数 R</text>
<text x="1090" y="189.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">原始强度</text>
<text x="1164.667" y="189.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">qz⁴ · R</text>
</g>
<path d="M356 229.349L1198 229.349" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="233.886" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁰</text>
<path d="M356 249.188L1198 249.188" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="253.725" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻¹</text>
<path d="M356 269.028L1198 269.028" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="273.565" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻²</text>
<path d="M356 288.867L1198 288.867" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="293.404" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻³</text>
<path d="M356 308.706L1198 308.706" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="313.243" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻⁴</text>
<path d="M356 328.546L1198 328.546" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="333.083" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻⁵</text>
<path d="M356 348.385L1198 348.385" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="352.922" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻⁶</text>
<path d="M356 368.225L1198 368.225" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="372.762" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻⁷</text>
<path d="M356 388.064L1198 388.064" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="392.601" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻⁸</text>
<path d="M356 223L356 396" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="356" y="421.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">0</text>
<path d="M426.167 223L426.167 396" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="426.167" y="421.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">1</text>
<path d="M496.333 223L496.333 396" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="496.333" y="421.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">2</text>
<path d="M566.5 223L566.5 396" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="566.5" y="421.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">3</text>
<path d="M636.667 223L636.667 396" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="636.667" y="421.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">4</text>
<path d="M706.833 223L706.833 396" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="706.833" y="421.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">5</text>
<path d="M777 223L777 396" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="777" y="421.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">6</text>
<path d="M847.167 223L847.167 396" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="847.167" y="421.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">7</text>
<path d="M917.333 223L917.333 396" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="917.333" y="421.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">8</text>
<path d="M987.5 223L987.5 396" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="987.5" y="421.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">9</text>
<path d="M1057.667 223L1057.667 396" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="1057.667" y="421.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">10</text>
<path d="M1127.833 223L1127.833 396" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="1127.833" y="421.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">11</text>
<path d="M1198 223L1198 396" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="1198" y="421.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">12</text>
<path d="M356 223L356 396" fill="none" stroke="${c.edge}" stroke-width="1.15"/>
<path d="M356 396L1198 396" fill="none" stroke="${c.edge}" stroke-width="1.15"/>
<g transform="translate(302 309.5)">
<g transform="rotate(-90)">
<text x="0" y="4.886" text-anchor="middle" font-size="14" font-weight="520" fill="${c.body}">反射率 R</text>
</g></g>
<text x="777" y="452.886" text-anchor="middle" font-size="14" font-weight="520" fill="${c.body}">散射角 2θ  (°)</text>
<defs><clipPath id="xf-common-graph-8-6"><rect x="354" y="223" width="846" height="173" rx="0"/></clipPath></defs>
<g clip-path="url(#xf-common-graph-8-6)">
<path data-name="观测点" d="{{p37}}" fill="none" stroke="${c.blue}" stroke-opacity="0.85" stroke-width="4.8"/>
<polyline points="{{p38}}" fill="none" stroke="${c.orange}" stroke-width="1.75"/>
</g>
</g>
`;

sheets["common-batch-9"] = c => `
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
<rect x="13" y="129" width="228" height="42" rx="8" fill="${c.tint}"/>
<circle cx="30" cy="150" r="4" fill="${c.blue}"/>
<text x="44" y="154.886" text-anchor="start" font-size="14" font-weight="540" fill="${c.ink}">P01  ·  Mo / Si</text>
<g data-name="spark">
<defs><linearGradient id="xf-common-batch-9-3" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="138" y2="160">
<stop offset="0" stop-color="${c.blue}" stop-opacity="0.18"/>
<stop offset="1" stop-color="${c.blue}" stop-opacity="0.015"/>
</linearGradient></defs>
<polygon points="{{p31}}" fill="url(#xf-common-batch-9-3)"/>
<polyline points="{{p32}}" fill="none" stroke="${c.blue}" stroke-width="1.3"/>
</g>
<circle cx="30" cy="199" r="4" fill="${c.lav}"/>
<text x="44" y="203.886" text-anchor="start" font-size="14" font-weight="540" fill="${c.ink}">P02  ·  Mo / Si</text>
<g data-name="spark">
<defs><linearGradient id="xf-common-batch-9-4" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="187" y2="209">
<stop offset="0" stop-color="${c.lav}" stop-opacity="0.18"/>
<stop offset="1" stop-color="${c.lav}" stop-opacity="0.015"/>
</linearGradient></defs>
<polygon points="{{p33}}" fill="url(#xf-common-batch-9-4)"/>
<polyline points="{{p34}}" fill="none" stroke="${c.lav}" stroke-width="1.3"/>
</g>
<circle cx="30" cy="248" r="4" fill="${c.orange}"/>
<text x="44" y="252.886" text-anchor="start" font-size="14" font-weight="540" fill="${c.ink}">P03  ·  Mo / Si</text>
<g data-name="spark">
<defs><linearGradient id="xf-common-batch-9-5" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="236" y2="258">
<stop offset="0" stop-color="${c.orange}" stop-opacity="0.18"/>
<stop offset="1" stop-color="${c.orange}" stop-opacity="0.015"/>
</linearGradient></defs>
<polygon points="{{p35}}" fill="url(#xf-common-batch-9-5)"/>
<polyline points="{{p36}}" fill="none" stroke="${c.orange}" stroke-width="1.3"/>
</g>
<rect x="150" y="972" width="230" height="26" fill="${c.base}"/>
<text x="163" y="988.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">P01  ·  Mo / Si</text>
</g>
`;

sheets["common-inspector-10"] = c => `
<g data-name="inspector">
<text x="1273" y="111.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">样品模型</text>
<path data-name="icon-more" transform="translate(1556 94) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.3"/>
<text x="1273" y="147.235" text-anchor="start" font-size="15" font-weight="520" fill="${c.body}">Mo / Si  周期多层膜</text>
<rect x="1525" y="130.5" width="52" height="23" rx="11.5" fill="${c.tint}"/>
<text x="1551" y="146.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">× 20</text>
<g data-name="sample">
<rect x="1272" y="165" width="306" height="154" rx="10" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<defs><clipPath id="xf-common-inspector-10-4"><rect x="1272" y="165" width="306" height="154" rx="10"/></clipPath></defs>
<g clip-path="url(#xf-common-inspector-10-4)">
<circle cx="1284" cy="179" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1284" cy="199" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1284" cy="219" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1284" cy="239" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1284" cy="259" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1284" cy="279" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1284" cy="299" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1304" cy="179" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1304" cy="199" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1304" cy="219" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1304" cy="239" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1304" cy="259" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1304" cy="279" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1304" cy="299" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1324" cy="179" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1324" cy="199" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1324" cy="219" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1324" cy="239" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1324" cy="259" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1324" cy="279" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1324" cy="299" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1344" cy="179" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1344" cy="199" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1344" cy="219" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1344" cy="239" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1344" cy="259" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1344" cy="279" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1344" cy="299" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1364" cy="179" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1364" cy="199" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1364" cy="219" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1364" cy="239" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1364" cy="259" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1364" cy="279" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1364" cy="299" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1384" cy="179" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1384" cy="199" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1384" cy="219" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1384" cy="239" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1384" cy="259" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1384" cy="279" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1384" cy="299" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1404" cy="179" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1404" cy="199" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1404" cy="219" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1404" cy="239" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1404" cy="259" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1404" cy="279" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1404" cy="299" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1424" cy="179" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1424" cy="199" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1424" cy="219" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1424" cy="239" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1424" cy="259" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1424" cy="279" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1424" cy="299" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1444" cy="179" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1444" cy="199" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1444" cy="219" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1444" cy="239" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1444" cy="259" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1444" cy="279" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1444" cy="299" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1464" cy="179" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1464" cy="199" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1464" cy="219" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1464" cy="239" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1464" cy="259" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1464" cy="279" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1464" cy="299" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1484" cy="179" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1484" cy="199" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1484" cy="219" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1484" cy="239" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1484" cy="259" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1484" cy="279" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1484" cy="299" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1504" cy="179" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1504" cy="199" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1504" cy="219" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1504" cy="239" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1504" cy="259" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1504" cy="279" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1504" cy="299" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1524" cy="179" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1524" cy="199" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1524" cy="219" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1524" cy="239" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1524" cy="259" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1524" cy="279" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1524" cy="299" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1544" cy="179" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1544" cy="199" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1544" cy="219" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1544" cy="239" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1544" cy="259" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1544" cy="279" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1544" cy="299" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1564" cy="179" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1564" cy="199" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1564" cy="219" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1564" cy="239" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1564" cy="259" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1564" cy="279" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<circle cx="1564" cy="299" r="1" fill="${c.subtle}" fill-opacity="0.22"/>
<g data-name="cube">
<g transform="translate(1375 216)">
<g transform="scale(1.03 1.03)">
<defs><linearGradient id="xf-common-inspector-10-5" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="44" y2="44">
<stop offset="0" stop-color="#657f96"/>
<stop offset="1" stop-color="#91a7b9"/>
</linearGradient></defs>
<polygon points="-80 44 0 69 0 83 -80 58" fill="url(#xf-common-inspector-10-5)" stroke="#425d75" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-common-inspector-10-6" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="44" y2="44">
<stop offset="0" stop-color="#425d75"/>
<stop offset="1" stop-color="#657f96"/>
</linearGradient></defs>
<polygon points="80 44 0 69 0 83 80 58" fill="url(#xf-common-inspector-10-6)" stroke="#425d75" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-common-inspector-10-7" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="28" y2="71">
<stop offset="0" stop-color="#acc0ce"/>
<stop offset="0.5" stop-color="#91a7b9"/>
<stop offset="1" stop-color="#acc0ce"/>
</linearGradient></defs>
<polygon points="0 19 80 44 0 69 -80 44" fill="url(#xf-common-inspector-10-7)" stroke="#acc0ce" stroke-opacity="0.96" stroke-width="0.8"/>
<polyline points="-80 44 0 69 80 44" fill="none" stroke="#f0fffd" stroke-opacity="0.74" stroke-width="0.85"/>
<path d="M0 69L0 83" fill="none" stroke="#ffffff" stroke-opacity="0.38" stroke-width="0.8"/>
<defs><linearGradient id="xf-common-inspector-10-8" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="33" y2="33">
<stop offset="0" stop-color="#679fc7"/>
<stop offset="1" stop-color="#87bad9"/>
</linearGradient></defs>
<polygon points="-80 33 0 58 0 66 -80 41" fill="url(#xf-common-inspector-10-8)" stroke="#477aa6" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-common-inspector-10-9" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="33" y2="33">
<stop offset="0" stop-color="#477aa6"/>
<stop offset="1" stop-color="#679fc7"/>
</linearGradient></defs>
<polygon points="80 33 0 58 0 66 80 41" fill="url(#xf-common-inspector-10-9)" stroke="#477aa6" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-common-inspector-10-10" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="17" y2="60">
<stop offset="0" stop-color="#c0ddf3"/>
<stop offset="0.5" stop-color="#87bad9"/>
<stop offset="1" stop-color="#c0ddf3"/>
</linearGradient></defs>
<polygon points="0 8 80 33 0 58 -80 33" fill="url(#xf-common-inspector-10-10)" stroke="#c0ddf3" stroke-opacity="0.96" stroke-width="0.8"/>
<polyline points="-80 33 0 58 80 33" fill="none" stroke="#f0fffd" stroke-opacity="0.74" stroke-width="0.85"/>
<path d="M0 58L0 66" fill="none" stroke="#ffffff" stroke-opacity="0.38" stroke-width="0.8"/>
<defs><linearGradient id="xf-common-inspector-10-11" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="22" y2="22">
<stop offset="0" stop-color="#168986"/>
<stop offset="1" stop-color="#21adab"/>
</linearGradient></defs>
<polygon points="-80 22 0 47 0 55 -80 30" fill="url(#xf-common-inspector-10-11)" stroke="#076c76" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-common-inspector-10-12" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="22" y2="22">
<stop offset="0" stop-color="#076c76"/>
<stop offset="1" stop-color="#168986"/>
</linearGradient></defs>
<polygon points="80 22 0 47 0 55 80 30" fill="url(#xf-common-inspector-10-12)" stroke="#076c76" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-common-inspector-10-13" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="6" y2="49">
<stop offset="0" stop-color="#7de2d2"/>
<stop offset="0.5" stop-color="#21adab"/>
<stop offset="1" stop-color="#7de2d2"/>
</linearGradient></defs>
<polygon points="0 -3 80 22 0 47 -80 22" fill="url(#xf-common-inspector-10-13)" stroke="#7de2d2" stroke-opacity="0.96" stroke-width="0.8"/>
<polyline points="-80 22 0 47 80 22" fill="none" stroke="#f0fffd" stroke-opacity="0.74" stroke-width="0.85"/>
<path d="M0 47L0 55" fill="none" stroke="#ffffff" stroke-opacity="0.38" stroke-width="0.8"/>
<defs><linearGradient id="xf-common-inspector-10-14" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="11" y2="11">
<stop offset="0" stop-color="#679fc7"/>
<stop offset="1" stop-color="#87bad9"/>
</linearGradient></defs>
<polygon points="-80 11 0 36 0 44 -80 19" fill="url(#xf-common-inspector-10-14)" stroke="#477aa6" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-common-inspector-10-15" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="11" y2="11">
<stop offset="0" stop-color="#477aa6"/>
<stop offset="1" stop-color="#679fc7"/>
</linearGradient></defs>
<polygon points="80 11 0 36 0 44 80 19" fill="url(#xf-common-inspector-10-15)" stroke="#477aa6" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-common-inspector-10-16" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="-5" y2="38">
<stop offset="0" stop-color="#c0ddf3"/>
<stop offset="0.5" stop-color="#87bad9"/>
<stop offset="1" stop-color="#c0ddf3"/>
</linearGradient></defs>
<polygon points="0 -14 80 11 0 36 -80 11" fill="url(#xf-common-inspector-10-16)" stroke="#c0ddf3" stroke-opacity="0.96" stroke-width="0.8"/>
<polyline points="-80 11 0 36 80 11" fill="none" stroke="#f0fffd" stroke-opacity="0.74" stroke-width="0.85"/>
<path d="M0 36L0 44" fill="none" stroke="#ffffff" stroke-opacity="0.38" stroke-width="0.8"/>
<defs><linearGradient id="xf-common-inspector-10-17" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="0" y2="0">
<stop offset="0" stop-color="#168986"/>
<stop offset="1" stop-color="#21adab"/>
</linearGradient></defs>
<polygon points="-80 0 0 25 0 33 -80 8" fill="url(#xf-common-inspector-10-17)" stroke="#076c76" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-common-inspector-10-18" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="0" y2="0">
<stop offset="0" stop-color="#076c76"/>
<stop offset="1" stop-color="#168986"/>
</linearGradient></defs>
<polygon points="80 0 0 25 0 33 80 8" fill="url(#xf-common-inspector-10-18)" stroke="#076c76" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-common-inspector-10-19" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="-16" y2="27">
<stop offset="0" stop-color="#7de2d2"/>
<stop offset="0.5" stop-color="#21adab"/>
<stop offset="1" stop-color="#7de2d2"/>
</linearGradient></defs>
<polygon points="0 -25 80 0 0 25 -80 0" fill="url(#xf-common-inspector-10-19)" stroke="#7de2d2" stroke-opacity="0.96" stroke-width="0.8"/>
<polyline points="-80 0 0 25 80 0" fill="none" stroke="#f0fffd" stroke-opacity="0.74" stroke-width="0.85"/>
<path d="M0 25L0 33" fill="none" stroke="#ffffff" stroke-opacity="0.38" stroke-width="0.8"/>
<path d="M-70 3.125L10 -21.875" fill="none" stroke="#ffffff" stroke-opacity="0.22" stroke-width="0.6"/>
<path d="M-60 6.25L20 -18.75" fill="none" stroke="#ffffff" stroke-opacity="0.22" stroke-width="0.6"/>
<path d="M-50 9.375L30 -15.625" fill="none" stroke="#ffffff" stroke-opacity="0.22" stroke-width="0.6"/>
<path d="M-40 12.5L40 -12.5" fill="none" stroke="#ffffff" stroke-opacity="0.22" stroke-width="0.6"/>
<path d="M-30 15.625L50 -9.375" fill="none" stroke="#ffffff" stroke-opacity="0.22" stroke-width="0.6"/>
<path d="M-20 18.75L60 -6.25" fill="none" stroke="#ffffff" stroke-opacity="0.22" stroke-width="0.6"/>
<path d="M-10 21.875L70 -3.125" fill="none" stroke="#ffffff" stroke-opacity="0.22" stroke-width="0.6"/>
</g></g>
</g>
<polyline points="1445 219 1470 219 1481 207 1493 207" fill="none" stroke="${c.subtle}" stroke-width="0.95"/>
<circle cx="1445" cy="219" r="2.5" fill="${c.base}" stroke="${c.accent}" stroke-width="1.4"/>
<text x="1501" y="211.537" text-anchor="start" font-size="13" font-weight="600" fill="${c.body}">Mo</text>
<polyline points="1435 240 1470 240 1481 239 1493 239" fill="none" stroke="${c.subtle}" stroke-width="0.95"/>
<circle cx="1435" cy="240" r="2.5" fill="${c.base}" stroke="${c.blue}" stroke-width="1.4"/>
<text x="1501" y="243.537" text-anchor="start" font-size="13" font-weight="600" fill="${c.body}">Si</text>
<polyline points="1425 261 1470 261 1481 271 1493 271" fill="none" stroke="${c.subtle}" stroke-width="0.95"/>
<circle cx="1425" cy="261" r="2.5" fill="${c.base}" stroke="${c.mute}" stroke-width="1.4"/>
<text x="1501" y="275.537" text-anchor="start" font-size="13" font-weight="600" fill="${c.body}">Si 基底</text>
</g>
</g>
<text x="1274" y="348.537" text-anchor="start" font-size="13" font-weight="450" fill="${c.mute}">单周期厚度</text>
<text x="1274" y="376.282" text-anchor="start" font-size="18" font-weight="600" fill="${c.ink}">7.00 nm</text>
<text x="1429" y="348.537" text-anchor="start" font-size="13" font-weight="450" fill="${c.mute}">薄膜总厚度</text>
<text x="1429" y="376.282" text-anchor="start" font-size="18" font-weight="600" fill="${c.ink}">140.00 nm</text>
<path d="M1415 340L1415 379" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M1250 402L1600 402" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="1273" y="440.933" text-anchor="start" font-size="17" font-weight="620" fill="${c.ink}">拟合设置</text>
<text x="1273" y="480.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.body}">噪声模型</text>
<path data-name="icon-info" transform="translate(1340.5 468.5) scale(0.625)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.subtle}" stroke-width="1.85"/>
<g data-name="field">
<rect x="1273" y="493" width="304" height="36" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1285" y="515.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.ink}">稳健对数（探索）</text>
<path data-name="icon-chev" transform="translate(1552.5 503.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<text x="1273" y="569.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.body}">拟合区间  2θ</text>
<g data-name="field">
<rect x="1273" y="584" width="136" height="36" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1285" y="606.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.ink}">0.08</text>
<text x="1398" y="606.537" text-anchor="end" font-size="13" font-weight="450" fill="${c.mute}">°</text>
</g>
<path d="M1419 602L1432 602" fill="none" stroke="${c.subtle}" stroke-width="1"/>
<g data-name="field">
<rect x="1442" y="584" width="135" height="36" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1454" y="606.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.ink}">12.00</text>
<text x="1566" y="606.537" text-anchor="end" font-size="13" font-weight="450" fill="${c.mute}">°</text>
</g>
<g data-name="slider">
<rect x="1277" y="644" width="296" height="4" rx="2" fill="${c.stroke}"/>
<rect x="1277" y="644" width="296" height="4" rx="2" fill="${c.accent}"/>
<circle cx="1573" cy="646" r="6" fill="${c.base}" stroke="${c.accent}" stroke-width="2.1"/>
</g>
<circle cx="1277" cy="646" r="6" fill="${c.base}" stroke="${c.accent}" stroke-width="2.2"/>
<text x="1273" y="695.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">高级模式</text>
<g data-name="switch">
<rect x="1544" y="682" width="32" height="18" rx="9" fill="${c.accent}"/>
<circle cx="1567" cy="691" r="6.8" fill="${c.base}"/>
</g>
<text x="1273" y="723.537" text-anchor="start" font-size="13" font-weight="450" fill="${c.mute}">可调整仪器参数、约束及采样选项</text>
<path d="M1250 752L1600 752" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="1273" y="792.584" text-anchor="start" font-size="16" font-weight="600" fill="${c.ink}">参数状态</text>
<text x="1273" y="831.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">自由参数</text>
<text x="1576" y="832.235" text-anchor="end" font-size="15" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">13</text>
<text x="1273" y="863.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">跨数据集共享</text>
<text x="1576" y="863.886" text-anchor="end" font-size="14" font-weight="450" fill="${c.mute}">未启用</text>
<g data-name="btn · 编辑样品结构">
<rect x="1273" y="899" width="304" height="40" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-stack" transform="translate(1369.5 910.5) scale(0.708)" d="m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1437" y="923.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">编辑样品结构</text>
</g>
</g>
`;

sheets["common-cube-11"] = c => `
<g data-name="cube">
<g transform="translate(1112 284)">
<g transform="scale(0.94 0.94)">
<defs><linearGradient id="xf-common-cube-11-3" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="76" y2="76">
<stop offset="0" stop-color="#657f96"/>
<stop offset="1" stop-color="#91a7b9"/>
</linearGradient></defs>
<polygon points="-80 76 0 101 0 115 -80 90" fill="url(#xf-common-cube-11-3)" stroke="#425d75" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-common-cube-11-4" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="76" y2="76">
<stop offset="0" stop-color="#425d75"/>
<stop offset="1" stop-color="#657f96"/>
</linearGradient></defs>
<polygon points="80 76 0 101 0 115 80 90" fill="url(#xf-common-cube-11-4)" stroke="#425d75" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-common-cube-11-5" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="60" y2="103">
<stop offset="0" stop-color="#acc0ce"/>
<stop offset="0.5" stop-color="#91a7b9"/>
<stop offset="1" stop-color="#acc0ce"/>
</linearGradient></defs>
<polygon points="0 51 80 76 0 101 -80 76" fill="url(#xf-common-cube-11-5)" stroke="#acc0ce" stroke-opacity="0.96" stroke-width="0.8"/>
<polyline points="-80 76 0 101 80 76" fill="none" stroke="#f0fffd" stroke-opacity="0.74" stroke-width="0.85"/>
<path d="M0 101L0 115" fill="none" stroke="#ffffff" stroke-opacity="0.38" stroke-width="0.8"/>
<defs><linearGradient id="xf-common-cube-11-6" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="57" y2="57">
<stop offset="0" stop-color="#679fc7"/>
<stop offset="1" stop-color="#87bad9"/>
</linearGradient></defs>
<polygon points="-80 57 0 82 0 90 -80 65" fill="url(#xf-common-cube-11-6)" stroke="#477aa6" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-common-cube-11-7" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="57" y2="57">
<stop offset="0" stop-color="#477aa6"/>
<stop offset="1" stop-color="#679fc7"/>
</linearGradient></defs>
<polygon points="80 57 0 82 0 90 80 65" fill="url(#xf-common-cube-11-7)" stroke="#477aa6" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-common-cube-11-8" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="41" y2="84">
<stop offset="0" stop-color="#c0ddf3"/>
<stop offset="0.5" stop-color="#87bad9"/>
<stop offset="1" stop-color="#c0ddf3"/>
</linearGradient></defs>
<polygon points="0 32 80 57 0 82 -80 57" fill="url(#xf-common-cube-11-8)" stroke="#c0ddf3" stroke-opacity="0.96" stroke-width="0.8"/>
<polyline points="-80 57 0 82 80 57" fill="none" stroke="#f0fffd" stroke-opacity="0.74" stroke-width="0.85"/>
<path d="M0 82L0 90" fill="none" stroke="#ffffff" stroke-opacity="0.38" stroke-width="0.8"/>
<defs><linearGradient id="xf-common-cube-11-9" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="38" y2="38">
<stop offset="0" stop-color="#168986"/>
<stop offset="1" stop-color="#21adab"/>
</linearGradient></defs>
<polygon points="-80 38 0 63 0 71 -80 46" fill="url(#xf-common-cube-11-9)" stroke="#076c76" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-common-cube-11-10" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="38" y2="38">
<stop offset="0" stop-color="#076c76"/>
<stop offset="1" stop-color="#168986"/>
</linearGradient></defs>
<polygon points="80 38 0 63 0 71 80 46" fill="url(#xf-common-cube-11-10)" stroke="#076c76" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-common-cube-11-11" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="22" y2="65">
<stop offset="0" stop-color="#7de2d2"/>
<stop offset="0.5" stop-color="#21adab"/>
<stop offset="1" stop-color="#7de2d2"/>
</linearGradient></defs>
<polygon points="0 13 80 38 0 63 -80 38" fill="url(#xf-common-cube-11-11)" stroke="#7de2d2" stroke-opacity="0.96" stroke-width="0.8"/>
<polyline points="-80 38 0 63 80 38" fill="none" stroke="#f0fffd" stroke-opacity="0.74" stroke-width="0.85"/>
<path d="M0 63L0 71" fill="none" stroke="#ffffff" stroke-opacity="0.38" stroke-width="0.8"/>
<defs><linearGradient id="xf-common-cube-11-12" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="19" y2="19">
<stop offset="0" stop-color="#679fc7"/>
<stop offset="1" stop-color="#87bad9"/>
</linearGradient></defs>
<polygon points="-80 19 0 44 0 52 -80 27" fill="url(#xf-common-cube-11-12)" stroke="#477aa6" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-common-cube-11-13" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="19" y2="19">
<stop offset="0" stop-color="#477aa6"/>
<stop offset="1" stop-color="#679fc7"/>
</linearGradient></defs>
<polygon points="80 19 0 44 0 52 80 27" fill="url(#xf-common-cube-11-13)" stroke="#477aa6" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-common-cube-11-14" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="3" y2="46">
<stop offset="0" stop-color="#c0ddf3"/>
<stop offset="0.5" stop-color="#87bad9"/>
<stop offset="1" stop-color="#c0ddf3"/>
</linearGradient></defs>
<polygon points="0 -6 80 19 0 44 -80 19" fill="url(#xf-common-cube-11-14)" stroke="#c0ddf3" stroke-opacity="0.96" stroke-width="0.8"/>
<polyline points="-80 19 0 44 80 19" fill="none" stroke="#f0fffd" stroke-opacity="0.74" stroke-width="0.85"/>
<path d="M0 44L0 52" fill="none" stroke="#ffffff" stroke-opacity="0.38" stroke-width="0.8"/>
<defs><linearGradient id="xf-common-cube-11-15" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="0" y2="0">
<stop offset="0" stop-color="#168986"/>
<stop offset="1" stop-color="#21adab"/>
</linearGradient></defs>
<polygon points="-80 0 0 25 0 33 -80 8" fill="url(#xf-common-cube-11-15)" stroke="#076c76" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-common-cube-11-16" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="0" y2="0">
<stop offset="0" stop-color="#076c76"/>
<stop offset="1" stop-color="#168986"/>
</linearGradient></defs>
<polygon points="80 0 0 25 0 33 80 8" fill="url(#xf-common-cube-11-16)" stroke="#076c76" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-common-cube-11-17" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="-16" y2="27">
<stop offset="0" stop-color="#7de2d2"/>
<stop offset="0.5" stop-color="#21adab"/>
<stop offset="1" stop-color="#7de2d2"/>
</linearGradient></defs>
<polygon points="0 -25 80 0 0 25 -80 0" fill="url(#xf-common-cube-11-17)" stroke="#7de2d2" stroke-opacity="0.96" stroke-width="0.8"/>
<polyline points="-80 0 0 25 80 0" fill="none" stroke="#f0fffd" stroke-opacity="0.74" stroke-width="0.85"/>
<path d="M0 25L0 33" fill="none" stroke="#ffffff" stroke-opacity="0.38" stroke-width="0.8"/>
<path d="M-70 3.125L10 -21.875" fill="none" stroke="#ffffff" stroke-opacity="0.22" stroke-width="0.6"/>
<path d="M-60 6.25L20 -18.75" fill="none" stroke="#ffffff" stroke-opacity="0.22" stroke-width="0.6"/>
<path d="M-50 9.375L30 -15.625" fill="none" stroke="#ffffff" stroke-opacity="0.22" stroke-width="0.6"/>
<path d="M-40 12.5L40 -12.5" fill="none" stroke="#ffffff" stroke-opacity="0.22" stroke-width="0.6"/>
<path d="M-30 15.625L50 -9.375" fill="none" stroke="#ffffff" stroke-opacity="0.22" stroke-width="0.6"/>
<path d="M-20 18.75L60 -6.25" fill="none" stroke="#ffffff" stroke-opacity="0.22" stroke-width="0.6"/>
<path d="M-10 21.875L70 -3.125" fill="none" stroke="#ffffff" stroke-opacity="0.22" stroke-width="0.6"/>
</g></g>
</g>
`;
