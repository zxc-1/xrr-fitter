// 总览

// 主工作台
sheets["work"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-1}}
<g data-name="graph">
${c.dark ? `` : `<rect x="273" y="90" width="958" height="515" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="515" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="515" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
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
<path d="M356 234.119L1198 234.119" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="238.656" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁰</text>
<path d="M356 268.867L1198 268.867" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="273.404" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻¹</text>
<path d="M356 303.615L1198 303.615" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="308.152" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻²</text>
<path d="M356 338.362L1198 338.362" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="342.899" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻³</text>
<path d="M356 373.11L1198 373.11" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="377.647" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻⁴</text>
<path d="M356 407.858L1198 407.858" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="412.395" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻⁵</text>
<path d="M356 442.606L1198 442.606" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="447.143" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻⁶</text>
<path d="M356 477.353L1198 477.353" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="481.89" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻⁷</text>
<path d="M356 512.101L1198 512.101" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="516.638" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻⁸</text>
<path d="M356 223L356 526" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="356" y="551.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">0</text>
<path d="M426.167 223L426.167 526" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="426.167" y="551.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">1</text>
<path d="M496.333 223L496.333 526" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="496.333" y="551.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">2</text>
<path d="M566.5 223L566.5 526" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="566.5" y="551.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">3</text>
<path d="M636.667 223L636.667 526" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="636.667" y="551.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">4</text>
<path d="M706.833 223L706.833 526" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="706.833" y="551.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">5</text>
<path d="M777 223L777 526" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="777" y="551.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">6</text>
<path d="M847.167 223L847.167 526" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="847.167" y="551.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">7</text>
<path d="M917.333 223L917.333 526" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="917.333" y="551.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">8</text>
<path d="M987.5 223L987.5 526" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="987.5" y="551.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">9</text>
<path d="M1057.667 223L1057.667 526" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="1057.667" y="551.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">10</text>
<path d="M1127.833 223L1127.833 526" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="1127.833" y="551.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">11</text>
<path d="M1198 223L1198 526" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="1198" y="551.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">12</text>
<path d="M356 223L356 526" fill="none" stroke="${c.edge}" stroke-width="1.15"/>
<path d="M356 526L1198 526" fill="none" stroke="${c.edge}" stroke-width="1.15"/>
<g transform="translate(302 374.5)">
<g transform="rotate(-90)">
<text x="0" y="4.886" text-anchor="middle" font-size="14" font-weight="520" fill="${c.body}">反射率 R</text>
</g></g>
<text x="777" y="582.886" text-anchor="middle" font-size="14" font-weight="520" fill="${c.body}">散射角 2θ  (°)</text>
<defs><clipPath id="xf-work-3"><rect x="354" y="223" width="846" height="303" rx="0"/></clipPath></defs>
<g clip-path="url(#xf-work-3)">
<path data-name="观测点" d="{{p5}}" fill="none" stroke="${c.blue}" stroke-opacity="0.85" stroke-width="4.8"/>
<polyline points="{{p6}}" fill="none" stroke="${c.orange}" stroke-width="1.75"/>
</g>
<path d="M718.205 223L718.205 526" fill="none" stroke="${c.body}" stroke-opacity="0.57" stroke-width="1" stroke-dasharray="4 4"/>
<path d="M356 363.11L1198 363.11" fill="none" stroke="${c.body}" stroke-opacity="0.42" stroke-width="1" stroke-dasharray="4 4"/>
<circle cx="718.205" cy="363.11" r="10" fill="${c.blue}" fill-opacity="0.14"/>
<circle cx="718.205" cy="363.11" r="4.5" fill="${c.blue}" stroke="${c.base}" stroke-width="2"/>
<rect x="732.205" y="233.3" width="220" height="118.2" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="733.205" y="233.85" width="218" height="116.9" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="734.205" y="234.4" width="216" height="115.6" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="735.205" y="234.95" width="214" height="114.3" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="736.205" y="235.5" width="212" height="113" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="737.205" y="236.05" width="210" height="111.7" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="738.205" y="236.6" width="208" height="110.4" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="739.205" y="237.15" width="206" height="109.1" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="740.205" y="237.7" width="204" height="107.8" rx="15" fill="#000e20" fill-opacity="0.005"/>
<rect x="741.205" y="238.25" width="202" height="106.5" rx="14" fill="#000e20" fill-opacity="0.005"/>
<rect x="742.205" y="238.8" width="200" height="105.2" rx="13" fill="#000e20" fill-opacity="0.005"/>
<rect x="743.205" y="239.35" width="198" height="103.9" rx="12" fill="#000e20" fill-opacity="0.005"/>
<rect x="744.205" y="239.9" width="196" height="102.6" rx="11" fill="#000e20" fill-opacity="0.005"/>
<rect x="745.205" y="240.45" width="194" height="101.3" rx="10" fill="#000e20" fill-opacity="0.005"/>
<rect x="746.205" y="236" width="192" height="100" rx="9" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="761.205" y="261.537" text-anchor="start" font-size="13" font-weight="550" fill="${c.mute}">2θ</text>
<text x="923.205" y="261.886" text-anchor="end" font-size="14" font-weight="570" font-family="Menlo, Consolas, monospace" fill="${c.ink}">5.1621°</text>
<path d="M758.205 275L926.205 275" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<circle cx="765.205" cy="293" r="3" fill="${c.blue}"/>
<text x="777.205" y="297.537" text-anchor="start" font-size="13" font-weight="450" fill="${c.mute}">观测</text>
<text x="923.205" y="297.537" text-anchor="end" font-size="13" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.body}">1.9400e-04</text>
<circle cx="765.205" cy="318" r="3" fill="${c.orange}"/>
<text x="777.205" y="322.537" text-anchor="start" font-size="13" font-weight="450" fill="${c.mute}">模型</text>
<text x="923.205" y="322.537" text-anchor="end" font-size="13" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.body}">1.9682e-04</text>
</g>
<g data-name="parameter_table">
${c.dark ? `` : `<rect x="273" y="622" width="958" height="328" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="621" width="956" height="328" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="620" width="956" height="328" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="298" y="659.282" text-anchor="start" font-size="18" font-weight="635" fill="${c.ink}">参数表</text>
<g data-name="tabs">
<rect x="407" y="637" width="276" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="410" y="640" width="90" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="455" y="657.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">初值与界限</text>
<text x="545" y="657.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">共享</text>
<text x="635" y="657.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">约束</text>
</g>
<path data-name="icon-filter" transform="translate(1052 645) scale(0.667)" d="M3 5h18l-7 8v6l-4 2v-8z" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<text x="1077" y="657.537" text-anchor="start" font-size="13" font-weight="500" fill="${c.mute}">全部参数</text>
<path data-name="icon-chev" transform="translate(1141 646) scale(0.583)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M1170 643L1170 663" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path data-name="icon-search" transform="translate(1189 644) scale(0.75)" d="M17 10.5a6.8 6.8 0 1 1-13.6 0 6.8 6.8 0 1 1 13.6 0M15.5 15.5 21 21" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<rect x="275" y="684" width="954" height="36" fill="${c.soft}"/>
<text x="298" y="706.537" text-anchor="start" font-size="13" font-weight="500" fill="${c.mute}">膜层</text>
<text x="429" y="706.537" text-anchor="start" font-size="13" font-weight="500" fill="${c.mute}">物理量</text>
<text x="655" y="706.537" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">初值</text>
<text x="764" y="706.537" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">下限</text>
<text x="865" y="706.537" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">上限</text>
<text x="914" y="706.537" text-anchor="start" font-size="13" font-weight="500" fill="${c.mute}">相对位置</text>
<text x="1140" y="706.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">参与拟合</text>
<rect x="300" y="737" width="10" height="10" rx="3" fill="${c.accent}"/>
<text x="321" y="746.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">Mo</text>
<text x="429" y="746.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.body}">厚度  d  (nm)</text>
<text x="655" y="746.886" text-anchor="end" font-size="14" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.ink}">2.800</text>
<text x="764" y="746.886" text-anchor="end" font-size="14" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.mute}">0.200</text>
<text x="865" y="746.886" text-anchor="end" font-size="14" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.mute}">1334.05</text>
<g data-name="slider">
<rect x="915" y="740" width="121" height="4" rx="2" fill="${c.stroke}"/>
<rect x="915" y="740" width="0.236" height="4" rx="2" fill="${c.accent}"/>
<circle cx="915.236" cy="742" r="6" fill="${c.base}" stroke="${c.accent}" stroke-width="2.1"/>
</g>
<g data-name="check">
<rect x="1134" y="735" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(1135 736) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
<path d="M296 764.5L1207 764.5" fill="none" stroke="${c.grid}" stroke-width="1"/>
<rect x="300" y="782" width="10" height="10" rx="3" fill="${c.accent}"/>
<text x="321" y="791.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">Mo</text>
<text x="429" y="791.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.body}">粗糙度  σ  (nm)</text>
<text x="655" y="791.886" text-anchor="end" font-size="14" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.300</text>
<text x="764" y="791.886" text-anchor="end" font-size="14" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.mute}">0.000</text>
<text x="865" y="791.886" text-anchor="end" font-size="14" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.mute}">5.000</text>
<g data-name="slider">
<rect x="915" y="785" width="121" height="4" rx="2" fill="${c.stroke}"/>
<rect x="915" y="785" width="7.26" height="4" rx="2" fill="${c.accent}"/>
<circle cx="922.26" cy="787" r="6" fill="${c.base}" stroke="${c.accent}" stroke-width="2.1"/>
</g>
<g data-name="check">
<rect x="1134" y="780" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(1135 781) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
<rect x="275" y="810" width="954" height="44" fill="${c.tint}" fill-opacity="0.77"/>
<rect x="274" y="810" width="3" height="44" rx="1.5" fill="${c.accent}"/>
<path d="M296 809.5L1207 809.5" fill="none" stroke="${c.grid}" stroke-width="1"/>
<rect x="300" y="827" width="10" height="10" rx="3" fill="${c.accent}"/>
<text x="321" y="836.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">Mo</text>
<text x="429" y="836.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.body}">密度  ρ  (g/cm³)</text>
<text x="655" y="836.886" text-anchor="end" font-size="14" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.ink}">9.869</text>
<text x="764" y="836.886" text-anchor="end" font-size="14" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.mute}">5.140</text>
<text x="865" y="836.886" text-anchor="end" font-size="14" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.mute}">11.308</text>
<g data-name="slider">
<rect x="915" y="830" width="121" height="4" rx="2" fill="${c.stroke}"/>
<rect x="915" y="830" width="92.771" height="4" rx="2" fill="${c.accent}"/>
<circle cx="1007.771" cy="832" r="6" fill="${c.base}" stroke="${c.accent}" stroke-width="2.1"/>
</g>
<g data-name="check">
<rect x="1134" y="825" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(1135 826) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
<path d="M296 854.5L1207 854.5" fill="none" stroke="${c.grid}" stroke-width="1"/>
<rect x="300" y="872" width="10" height="10" rx="3" fill="${c.blue}"/>
<text x="321" y="881.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">Si</text>
<text x="429" y="881.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.body}">厚度  d  (nm)</text>
<text x="655" y="881.886" text-anchor="end" font-size="14" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.ink}">4.200</text>
<text x="764" y="881.886" text-anchor="end" font-size="14" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.mute}">0.200</text>
<text x="865" y="881.886" text-anchor="end" font-size="14" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.mute}">1334.05</text>
<g data-name="slider">
<rect x="915" y="875" width="121" height="4" rx="2" fill="${c.stroke}"/>
<rect x="915" y="875" width="0.363" height="4" rx="2" fill="${c.accent}"/>
<circle cx="915.363" cy="877" r="6" fill="${c.base}" stroke="${c.accent}" stroke-width="2.1"/>
</g>
<g data-name="check">
<rect x="1134" y="870" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(1135 871) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
<path d="M296 899.5L1207 899.5" fill="none" stroke="${c.grid}" stroke-width="1"/>
<rect x="300" y="917" width="10" height="10" rx="3" fill="${c.blue}"/>
<text x="321" y="926.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">Si</text>
<text x="429" y="926.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.body}">粗糙度  σ  (nm)</text>
<text x="655" y="926.886" text-anchor="end" font-size="14" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.400</text>
<text x="764" y="926.886" text-anchor="end" font-size="14" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.mute}">0.000</text>
<text x="865" y="926.886" text-anchor="end" font-size="14" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.mute}">5.000</text>
<g data-name="slider">
<rect x="915" y="920" width="121" height="4" rx="2" fill="${c.stroke}"/>
<rect x="915" y="920" width="9.68" height="4" rx="2" fill="${c.accent}"/>
<circle cx="924.68" cy="922" r="6" fill="${c.base}" stroke="${c.accent}" stroke-width="2.1"/>
</g>
<g data-name="check">
<rect x="1134" y="915" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(1135 916) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
<rect x="1220" y="726" width="4" height="58" rx="2" fill="${c.edge}"/>
</g>
{{common-inspector-10}}
`;

// 开始分析
sheets["start"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#0a131d"/>` : `<defs><linearGradient id="xf-start-1" gradientUnits="userSpaceOnUse" x1="0" x2="1600" y1="0" y2="1000">
<stop offset="0" stop-color="#eff6f7"/>
<stop offset="0.5" stop-color="#f5f8fb"/>
<stop offset="1" stop-color="#e9f2f4"/>
</linearGradient></defs>
<rect x="0" y="0" width="1600" height="1000" fill="url(#xf-start-1)"/>`}
<rect x="0" y="0" width="1600" height="68" fill="${c.base}"/>
<path d="M0 68L1600 68" fill="none" stroke="${c.stroke}" stroke-width="1"/>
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
${c.dark ? `<path data-name="icon-sun" transform="translate(1397 24) scale(0.833)" d="M17 12a5 5 0 1 0-10 0 5 5 0 1 0 10 0M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5M17.5 17.5 19 19M5 19l1.5-1.5M17.5 6.5 19 5" fill="none" stroke="#acc2d2" stroke-width="1.85"/>` : `<path data-name="icon-moon" transform="translate(1397 24) scale(0.833)" d="M21 14a9 9 0 0 1-11-11 9 9 0 1 0 11 11Z" fill="none" stroke="#4c6576" stroke-width="1.85"/>`}
<path d="M1436 23L1436 46" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path data-name="icon-help" transform="translate(1457 25) scale(0.75)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0M9 9a3 3 0 1 1 4 3c-1 .4-1 1-1 1.6M12 17v.1" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<text x="1485" y="39.235" text-anchor="start" font-size="15" font-weight="500" fill="${c.body}">操作引导</text>
<rect x="170" y="187" width="1260" height="661.5" rx="45" fill="#1d4e5a" fill-opacity="0.002"/>
<rect x="171" y="187.44" width="1258" height="660.64" rx="44" fill="#1d4e5a" fill-opacity="0.002"/>
<rect x="172" y="187.88" width="1256" height="659.78" rx="43" fill="#1d4e5a" fill-opacity="0.002"/>
<rect x="173" y="188.32" width="1254" height="658.92" rx="42" fill="#1d4e5a" fill-opacity="0.002"/>
<rect x="174" y="188.76" width="1252" height="658.06" rx="41" fill="#1d4e5a" fill-opacity="0.002"/>
<rect x="175" y="189.2" width="1250" height="657.2" rx="40" fill="#1d4e5a" fill-opacity="0.002"/>
<rect x="176" y="189.64" width="1248" height="656.34" rx="39" fill="#1d4e5a" fill-opacity="0.002"/>
<rect x="177" y="190.08" width="1246" height="655.48" rx="38" fill="#1d4e5a" fill-opacity="0.002"/>
<rect x="178" y="190.52" width="1244" height="654.62" rx="37" fill="#1d4e5a" fill-opacity="0.002"/>
<rect x="179" y="190.96" width="1242" height="653.76" rx="36" fill="#1d4e5a" fill-opacity="0.002"/>
<rect x="180" y="191.4" width="1240" height="652.9" rx="35" fill="#1d4e5a" fill-opacity="0.002"/>
<rect x="181" y="191.84" width="1238" height="652.04" rx="34" fill="#1d4e5a" fill-opacity="0.002"/>
<rect x="182" y="192.28" width="1236" height="651.18" rx="33" fill="#1d4e5a" fill-opacity="0.002"/>
<rect x="183" y="192.72" width="1234" height="650.32" rx="32" fill="#1d4e5a" fill-opacity="0.002"/>
<rect x="184" y="193.16" width="1232" height="649.46" rx="31" fill="#1d4e5a" fill-opacity="0.002"/>
<rect x="185" y="193.6" width="1230" height="648.6" rx="30" fill="#1d4e5a" fill-opacity="0.002"/>
<rect x="186" y="194.04" width="1228" height="647.74" rx="29" fill="#1d4e5a" fill-opacity="0.002"/>
<rect x="187" y="194.48" width="1226" height="646.88" rx="28" fill="#1d4e5a" fill-opacity="0.002"/>
<rect x="188" y="194.92" width="1224" height="646.02" rx="27" fill="#1d4e5a" fill-opacity="0.002"/>
<rect x="189" y="195.36" width="1222" height="645.16" rx="26" fill="#1d4e5a" fill-opacity="0.002"/>
<rect x="190" y="195.8" width="1220" height="644.3" rx="25" fill="#1d4e5a" fill-opacity="0.002"/>
<rect x="191" y="196.24" width="1218" height="643.44" rx="24" fill="#1d4e5a" fill-opacity="0.002"/>
<rect x="192" y="196.68" width="1216" height="642.58" rx="23" fill="#1d4e5a" fill-opacity="0.002"/>
<rect x="193" y="197.12" width="1214" height="641.72" rx="22" fill="#1d4e5a" fill-opacity="0.002"/>
<rect x="194" y="197.56" width="1212" height="640.86" rx="21" fill="#1d4e5a" fill-opacity="0.002"/>
<rect x="195" y="180" width="1210" height="640" rx="20" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
${c.dark ? `<defs><clipPath id="xf-start-1"><rect x="195" y="180" width="1210" height="640" rx="20"/></clipPath></defs>
<g clip-path="url(#xf-start-1)">
<defs><clipPath id="xf-start-2"><rect x="195" y="180" width="557" height="640" rx="0"/></clipPath></defs>` : `<defs><clipPath id="xf-start-2"><rect x="195" y="180" width="1210" height="640" rx="20"/></clipPath></defs>`}
<g clip-path="url(#xf-start-2)">
${c.dark ? `<defs><linearGradient id="xf-start-3" gradientUnits="userSpaceOnUse" x1="195" x2="740" y1="210" y2="810">` : `<defs><clipPath id="xf-start-3"><rect x="195" y="180" width="557" height="640" rx="0"/></clipPath></defs>
<g clip-path="url(#xf-start-3)">
<defs><linearGradient id="xf-start-4" gradientUnits="userSpaceOnUse" x1="195" x2="740" y1="210" y2="810">`}
<stop offset="0" stop-color="#0b2133"/>
<stop offset="0.5" stop-color="#103649"/>
<stop offset="1" stop-color="#0b2335"/>
</linearGradient></defs>
${c.dark ? `<rect x="195" y="180" width="557" height="640" fill="url(#xf-start-3)"/>
<defs><radialGradient id="xf-start-4"><stop offset="0" stop-color="#1eaaac" stop-opacity="0.19"/><stop offset="1" stop-color="#1eaaac" stop-opacity="0"/></radialGradient></defs>
<circle cx="430" cy="504" r="308" fill="url(#xf-start-4)"/>` : `<rect x="195" y="180" width="557" height="640" fill="url(#xf-start-4)"/>
<defs><radialGradient id="xf-start-5"><stop offset="0" stop-color="#1eaaac" stop-opacity="0.19"/><stop offset="1" stop-color="#1eaaac" stop-opacity="0"/></radialGradient></defs>
<circle cx="430" cy="504" r="308" fill="url(#xf-start-5)"/>`}
<path d="M195 -116L752 58" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 58L752 -116" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 -91L752 83" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 83L752 -91" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 -66L752 108" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 108L752 -66" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 -41L752 133" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 133L752 -41" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 -16L752 158" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 158L752 -16" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 9L752 183" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 183L752 9" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 34L752 208" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 208L752 34" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 59L752 233" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 233L752 59" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 84L752 258" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 258L752 84" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 109L752 283" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 283L752 109" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 134L752 308" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 308L752 134" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 159L752 333" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 333L752 159" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 184L752 358" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 358L752 184" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 209L752 383" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 383L752 209" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 234L752 408" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 408L752 234" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 259L752 433" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 433L752 259" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 284L752 458" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 458L752 284" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 309L752 483" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 483L752 309" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 334L752 508" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 508L752 334" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 359L752 533" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 533L752 359" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 384L752 558" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 558L752 384" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 409L752 583" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 583L752 409" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 434L752 608" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 608L752 434" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 459L752 633" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 633L752 459" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 484L752 658" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 658L752 484" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 509L752 683" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 683L752 509" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 534L752 708" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 708L752 534" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 559L752 733" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 733L752 559" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 584L752 758" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 758L752 584" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 609L752 783" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 783L752 609" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 634L752 808" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 808L752 634" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 659L752 833" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 833L752 659" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 684L752 858" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 858L752 684" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 709L752 883" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 883L752 709" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 734L752 908" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 908L752 734" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 759L752 933" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 933L752 759" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 784L752 958" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 958L752 784" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 809L752 983" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 983L752 809" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 834L752 1008" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 1008L752 834" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 859L752 1033" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 1033L752 859" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 884L752 1058" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M195 1058L752 884" fill="none" stroke="#b5faf7" stroke-opacity="0.078" stroke-width="0.9"/>
<path d="M224 215L232 215" fill="none" stroke="#69909b" stroke-width="1.1"/>
<path d="M228 211L228 219" fill="none" stroke="#69909b" stroke-width="1.1"/>
<path d="M224 783L232 783" fill="none" stroke="#69909b" stroke-width="1.1"/>
<path d="M228 779L228 787" fill="none" stroke="#69909b" stroke-width="1.1"/>
<path d="M714 215L722 215" fill="none" stroke="#69909b" stroke-width="1.1"/>
<path d="M718 211L718 219" fill="none" stroke="#69909b" stroke-width="1.1"/>
<path d="M714 783L722 783" fill="none" stroke="#69909b" stroke-width="1.1"/>
<path d="M718 779L718 787" fill="none" stroke="#69909b" stroke-width="1.1"/>
<text x="251" y="291.007" text-anchor="start" font-size="43" font-weight="650" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="#ffffff">XRR Fitter</text>
<text x="254" y="332.329" text-anchor="start" font-size="21" font-weight="500" fill="#b2d9df">X 射线反射率分析</text>
<g data-name="cube">
<g transform="translate(474 508)">
<g transform="scale(2.62 2.62)">
${c.dark ? `<defs><linearGradient id="xf-start-5" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="58.4" y2="58.4">` : `<defs><linearGradient id="xf-start-6" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="58.4" y2="58.4">`}
<stop offset="0" stop-color="#657f96"/>
<stop offset="1" stop-color="#91a7b9"/>
</linearGradient></defs>
${c.dark ? `<polygon points="-80 58.4 0 83.4 0 97.4 -80 72.4" fill="url(#xf-start-5)" stroke="#425d75" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-start-6" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="58.4" y2="58.4">` : `<polygon points="-80 58.4 0 83.4 0 97.4 -80 72.4" fill="url(#xf-start-6)" stroke="#425d75" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-start-7" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="58.4" y2="58.4">`}
<stop offset="0" stop-color="#425d75"/>
<stop offset="1" stop-color="#657f96"/>
</linearGradient></defs>
${c.dark ? `<polygon points="80 58.4 0 83.4 0 97.4 80 72.4" fill="url(#xf-start-6)" stroke="#425d75" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-start-7" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="42.4" y2="85.4">` : `<polygon points="80 58.4 0 83.4 0 97.4 80 72.4" fill="url(#xf-start-7)" stroke="#425d75" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-start-8" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="42.4" y2="85.4">`}
<stop offset="0" stop-color="#acc0ce"/>
<stop offset="0.5" stop-color="#91a7b9"/>
<stop offset="1" stop-color="#acc0ce"/>
</linearGradient></defs>
${c.dark ? `<polygon points="0 33.4 80 58.4 0 83.4 -80 58.4" fill="url(#xf-start-7)" stroke="#acc0ce" stroke-opacity="0.96" stroke-width="0.8"/>` : `<polygon points="0 33.4 80 58.4 0 83.4 -80 58.4" fill="url(#xf-start-8)" stroke="#acc0ce" stroke-opacity="0.96" stroke-width="0.8"/>`}
<polyline points="-80 58.4 0 83.4 80 58.4" fill="none" stroke="#f0fffd" stroke-opacity="0.74" stroke-width="0.85"/>
<path d="M0 83.4L0 97.4" fill="none" stroke="#ffffff" stroke-opacity="0.38" stroke-width="0.8"/>
${c.dark ? `<defs><linearGradient id="xf-start-8" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="43.8" y2="43.8">` : `<defs><linearGradient id="xf-start-9" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="43.8" y2="43.8">`}
<stop offset="0" stop-color="#679fc7"/>
<stop offset="1" stop-color="#87bad9"/>
</linearGradient></defs>
${c.dark ? `<polygon points="-80 43.8 0 68.8 0 76.8 -80 51.8" fill="url(#xf-start-8)" stroke="#477aa6" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-start-9" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="43.8" y2="43.8">` : `<polygon points="-80 43.8 0 68.8 0 76.8 -80 51.8" fill="url(#xf-start-9)" stroke="#477aa6" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-start-10" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="43.8" y2="43.8">`}
<stop offset="0" stop-color="#477aa6"/>
<stop offset="1" stop-color="#679fc7"/>
</linearGradient></defs>
${c.dark ? `<polygon points="80 43.8 0 68.8 0 76.8 80 51.8" fill="url(#xf-start-9)" stroke="#477aa6" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-start-10" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="27.8" y2="70.8">` : `<polygon points="80 43.8 0 68.8 0 76.8 80 51.8" fill="url(#xf-start-10)" stroke="#477aa6" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-start-11" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="27.8" y2="70.8">`}
<stop offset="0" stop-color="#c0ddf3"/>
<stop offset="0.5" stop-color="#87bad9"/>
<stop offset="1" stop-color="#c0ddf3"/>
</linearGradient></defs>
${c.dark ? `<polygon points="0 18.8 80 43.8 0 68.8 -80 43.8" fill="url(#xf-start-10)" stroke="#c0ddf3" stroke-opacity="0.96" stroke-width="0.8"/>` : `<polygon points="0 18.8 80 43.8 0 68.8 -80 43.8" fill="url(#xf-start-11)" stroke="#c0ddf3" stroke-opacity="0.96" stroke-width="0.8"/>`}
<polyline points="-80 43.8 0 68.8 80 43.8" fill="none" stroke="#f0fffd" stroke-opacity="0.74" stroke-width="0.85"/>
<path d="M0 68.8L0 76.8" fill="none" stroke="#ffffff" stroke-opacity="0.38" stroke-width="0.8"/>
${c.dark ? `<defs><linearGradient id="xf-start-11" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="29.2" y2="29.2">` : `<defs><linearGradient id="xf-start-12" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="29.2" y2="29.2">`}
<stop offset="0" stop-color="#168986"/>
<stop offset="1" stop-color="#21adab"/>
</linearGradient></defs>
${c.dark ? `<polygon points="-80 29.2 0 54.2 0 62.2 -80 37.2" fill="url(#xf-start-11)" stroke="#076c76" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-start-12" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="29.2" y2="29.2">` : `<polygon points="-80 29.2 0 54.2 0 62.2 -80 37.2" fill="url(#xf-start-12)" stroke="#076c76" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-start-13" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="29.2" y2="29.2">`}
<stop offset="0" stop-color="#076c76"/>
<stop offset="1" stop-color="#168986"/>
</linearGradient></defs>
${c.dark ? `<polygon points="80 29.2 0 54.2 0 62.2 80 37.2" fill="url(#xf-start-12)" stroke="#076c76" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-start-13" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="13.2" y2="56.2">` : `<polygon points="80 29.2 0 54.2 0 62.2 80 37.2" fill="url(#xf-start-13)" stroke="#076c76" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-start-14" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="13.2" y2="56.2">`}
<stop offset="0" stop-color="#7de2d2"/>
<stop offset="0.5" stop-color="#21adab"/>
<stop offset="1" stop-color="#7de2d2"/>
</linearGradient></defs>
${c.dark ? `<polygon points="0 4.2 80 29.2 0 54.2 -80 29.2" fill="url(#xf-start-13)" stroke="#7de2d2" stroke-opacity="0.96" stroke-width="0.8"/>` : `<polygon points="0 4.2 80 29.2 0 54.2 -80 29.2" fill="url(#xf-start-14)" stroke="#7de2d2" stroke-opacity="0.96" stroke-width="0.8"/>`}
<polyline points="-80 29.2 0 54.2 80 29.2" fill="none" stroke="#f0fffd" stroke-opacity="0.74" stroke-width="0.85"/>
<path d="M0 54.2L0 62.2" fill="none" stroke="#ffffff" stroke-opacity="0.38" stroke-width="0.8"/>
${c.dark ? `<defs><linearGradient id="xf-start-14" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="14.6" y2="14.6">` : `<defs><linearGradient id="xf-start-15" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="14.6" y2="14.6">`}
<stop offset="0" stop-color="#679fc7"/>
<stop offset="1" stop-color="#87bad9"/>
</linearGradient></defs>
${c.dark ? `<polygon points="-80 14.6 0 39.6 0 47.6 -80 22.6" fill="url(#xf-start-14)" stroke="#477aa6" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-start-15" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="14.6" y2="14.6">` : `<polygon points="-80 14.6 0 39.6 0 47.6 -80 22.6" fill="url(#xf-start-15)" stroke="#477aa6" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-start-16" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="14.6" y2="14.6">`}
<stop offset="0" stop-color="#477aa6"/>
<stop offset="1" stop-color="#679fc7"/>
</linearGradient></defs>
${c.dark ? `<polygon points="80 14.6 0 39.6 0 47.6 80 22.6" fill="url(#xf-start-15)" stroke="#477aa6" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-start-16" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="-1.4" y2="41.6">` : `<polygon points="80 14.6 0 39.6 0 47.6 80 22.6" fill="url(#xf-start-16)" stroke="#477aa6" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-start-17" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="-1.4" y2="41.6">`}
<stop offset="0" stop-color="#c0ddf3"/>
<stop offset="0.5" stop-color="#87bad9"/>
<stop offset="1" stop-color="#c0ddf3"/>
</linearGradient></defs>
${c.dark ? `<polygon points="0 -10.4 80 14.6 0 39.6 -80 14.6" fill="url(#xf-start-16)" stroke="#c0ddf3" stroke-opacity="0.96" stroke-width="0.8"/>` : `<polygon points="0 -10.4 80 14.6 0 39.6 -80 14.6" fill="url(#xf-start-17)" stroke="#c0ddf3" stroke-opacity="0.96" stroke-width="0.8"/>`}
<polyline points="-80 14.6 0 39.6 80 14.6" fill="none" stroke="#f0fffd" stroke-opacity="0.74" stroke-width="0.85"/>
<path d="M0 39.6L0 47.6" fill="none" stroke="#ffffff" stroke-opacity="0.38" stroke-width="0.8"/>
${c.dark ? `<defs><linearGradient id="xf-start-17" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="0" y2="0">` : `<defs><linearGradient id="xf-start-18" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="0" y2="0">`}
<stop offset="0" stop-color="#168986"/>
<stop offset="1" stop-color="#21adab"/>
</linearGradient></defs>
${c.dark ? `<polygon points="-80 0 0 25 0 33 -80 8" fill="url(#xf-start-17)" stroke="#076c76" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-start-18" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="0" y2="0">` : `<polygon points="-80 0 0 25 0 33 -80 8" fill="url(#xf-start-18)" stroke="#076c76" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-start-19" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="0" y2="0">`}
<stop offset="0" stop-color="#076c76"/>
<stop offset="1" stop-color="#168986"/>
</linearGradient></defs>
${c.dark ? `<polygon points="80 0 0 25 0 33 80 8" fill="url(#xf-start-18)" stroke="#076c76" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-start-19" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="-16" y2="27">` : `<polygon points="80 0 0 25 0 33 80 8" fill="url(#xf-start-19)" stroke="#076c76" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-start-20" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="-16" y2="27">`}
<stop offset="0" stop-color="#7de2d2"/>
<stop offset="0.5" stop-color="#21adab"/>
<stop offset="1" stop-color="#7de2d2"/>
</linearGradient></defs>
${c.dark ? `<polygon points="0 -25 80 0 0 25 -80 0" fill="url(#xf-start-19)" stroke="#7de2d2" stroke-opacity="0.96" stroke-width="0.8"/>` : `<polygon points="0 -25 80 0 0 25 -80 0" fill="url(#xf-start-20)" stroke="#7de2d2" stroke-opacity="0.96" stroke-width="0.8"/>`}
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
<path d="M474 368L474 508" fill="none" stroke="#a6daeb" stroke-width="1" stroke-dasharray="5 5"/>
<path d="M234 508L714 508" fill="none" stroke="#b7e8ed" stroke-width="1" stroke-dasharray="5 5"/>
<polyline points="189 380 474 508 759 380" fill="none" stroke="#ffde96" stroke-opacity="0.035" stroke-width="24"/>
<polyline points="189 380 474 508 759 380" fill="none" stroke="#ffde96" stroke-opacity="0.07" stroke-width="13"/>
<polyline points="189 380 474 508 759 380" fill="none" stroke="#ffde96" stroke-opacity="0.15" stroke-width="7"/>
<polyline points="189 380 474 508 759 380" fill="none" stroke="#ffde96" stroke-opacity="0.55" stroke-width="3.8"/>
<polyline points="189 380 474 508 759 380" fill="none" stroke="#ffde96" stroke-width="2.3"/>
${c.dark ? `<defs><radialGradient id="xf-start-20"><stop offset="0" stop-color="#fff6bc" stop-opacity="0.6"/><stop offset="1" stop-color="#fff6bc" stop-opacity="0"/></radialGradient></defs>
<circle cx="474" cy="508" r="51" fill="url(#xf-start-20)"/>` : `<defs><radialGradient id="xf-start-21"><stop offset="0" stop-color="#fff6bc" stop-opacity="0.6"/><stop offset="1" stop-color="#fff6bc" stop-opacity="0"/></radialGradient></defs>
<circle cx="474" cy="508" r="51" fill="url(#xf-start-21)"/>`}
<circle cx="474" cy="508" r="4.8" fill="#fffef3"/>
<path d="M546 508A72 72 0 0 0 539.775 478.715" fill="none" stroke="#fff1ca" stroke-width="1.5"/>
<path d="M408.225 478.715A72 72 0 0 0 402 508" fill="none" stroke="#fff1ca" stroke-width="1.5"/>
<text x="380" y="496.631" text-anchor="start" font-size="19" font-weight="500" fill="#fff1ca">θ</text>
<text x="557" y="496.631" text-anchor="start" font-size="19" font-weight="500" fill="#fff1ca">θ</text>
<text x="251" y="787.188" text-anchor="start" font-size="12" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="#a2c8d4" letter-spacing="2">X-RAY REFLECTOMETRY</text>
</g></g>
<text x="813" y="271.47" text-anchor="start" font-size="30" font-weight="620" fill="${c.ink}">开始分析</text>
<text x="813" y="309.584" text-anchor="start" font-size="16" font-weight="450" fill="${c.mute}">导入测量曲线，或打开项目继续分析。</text>
<rect x="813" y="349" width="529" height="240" rx="13" fill="${c.tint}" fill-opacity="0.35" stroke="${c.accent}" stroke-opacity="0.49" stroke-width="1.35" stroke-dasharray="6.75 5.4"/>
<rect x="1054" y="375" width="48" height="48" rx="13" fill="${c.tint}"/>
<path data-name="icon-up" transform="translate(1065.5 386.5) scale(1.042)" d="M12 16V3M6 9l6-6 6 6M3 15v4q0 2 2 2h14q2 0 2-2v-4" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1078" y="460.631" text-anchor="middle" font-size="19" font-weight="600" fill="${c.ink}">拖入测量文件或文件夹</text>
<text x="1078" y="491.886" text-anchor="middle" font-size="14" font-weight="450" fill="${c.mute}">支持 .xy、.dat 和 .txt 格式</text>
<g data-name="btn · 选择文件">
<rect x="903" y="519" width="165" height="42" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-doc" transform="translate(942 531.5) scale(0.708)" d="M5 3h9l5 5v13H5z M14 3v5h5M8 13h8M8 17h5" fill="none" stroke="${c.primary}" stroke-width="2"/>
<text x="997.5" y="545.235" text-anchor="middle" font-size="15" font-weight="550" fill="${c.primary}">选择文件</text>
</g>
<g data-name="btn · 导入文件夹">
<rect x="1082" y="519" width="171" height="42" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-folder" transform="translate(1116.5 531.5) scale(0.708)" d="M2.5 6a2 2 0 012-2h5l2 3h8a2 2 0 012 2v9a2 2 0 01-2 2h-15a2 2 0 01-2-2z M3 11h18" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1179.5" y="545.235" text-anchor="middle" font-size="15" font-weight="550" fill="${c.body}">导入文件夹</text>
</g>
<path data-name="icon-folder" transform="translate(822.5 628.5) scale(0.875)" d="M2.5 6a2 2 0 012-2h5l2 3h8a2 2 0 012 2v9a2 2 0 01-2 2h-15a2 2 0 01-2-2z M3 11h18" fill="none" stroke="${c.icongray}" stroke-width="1.8"/>
<text x="860" y="644.584" text-anchor="start" font-size="16" font-weight="550" fill="${c.ink}">打开已有项目</text>
<path data-name="icon-right" transform="translate(1317 630) scale(0.75)" d="m9 6 6 6-6 6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M813 674L1342 674" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="813" y="713.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.mute}">示例项目</text>
<rect x="813" y="735" width="258" height="55" rx="9" fill="${c.soft}"/>
<g data-name="spark">
${c.dark ? `<defs><linearGradient id="xf-start-21" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="751" y2="773">` : `<defs><linearGradient id="xf-start-22" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="751" y2="773">`}
<stop offset="0" stop-color="${c.lav}" stop-opacity="0.18"/>
<stop offset="1" stop-color="${c.lav}" stop-opacity="0.015"/>
</linearGradient></defs>
${c.dark ? `<polygon points="{{p7}}" fill="url(#xf-start-21)"/>` : `<polygon points="{{p7}}" fill="url(#xf-start-22)"/>`}
<polyline points="{{p8}}" fill="none" stroke="${c.lav}" stroke-width="1.3"/>
</g>
<text x="894" y="767.235" text-anchor="start" font-size="15" font-weight="550" fill="${c.body}">SiO₂ 单层膜</text>
<path data-name="icon-right" transform="translate(1041 754) scale(0.667)" d="m9 6 6 6-6 6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<rect x="1084" y="735" width="258" height="55" rx="9" fill="${c.soft}"/>
<g data-name="spark">
${c.dark ? `<defs><linearGradient id="xf-start-22" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="751" y2="773">` : `<defs><linearGradient id="xf-start-23" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="751" y2="773">`}
<stop offset="0" stop-color="${c.blue}" stop-opacity="0.18"/>
<stop offset="1" stop-color="${c.blue}" stop-opacity="0.015"/>
</linearGradient></defs>
${c.dark ? `<polygon points="{{p9}}" fill="url(#xf-start-22)"/>` : `<polygon points="{{p9}}" fill="url(#xf-start-23)"/>`}
<polyline points="{{p10}}" fill="none" stroke="${c.blue}" stroke-width="1.3"/>
</g>
<text x="1165" y="767.235" text-anchor="start" font-size="15" font-weight="550" fill="${c.body}">Mo / Si 周期膜</text>
<path data-name="icon-right" transform="translate(1312 754) scale(0.667)" d="m9 6 6 6-6 6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
`;

// 样品结构与剖面
sheets["structure"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-2}}
${c.dark ? `` : `<rect x="273" y="90" width="958" height="444" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="444" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="444" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="298" y="128.631" text-anchor="start" font-size="19" font-weight="630" fill="${c.ink}">样品结构</text>
<path d="M394 112L394 132" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="415" y="126.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">从入射介质到基底</text>
<g data-name="btn · 添加周期块">
<rect x="944" y="105" width="124" height="34" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-stack" transform="translate(957.5 113.5) scale(0.708)" d="m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1018" y="126.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">添加周期块</text>
</g>
<g data-name="btn · 添加膜层">
<rect x="1080" y="105" width="126" height="34" rx="8" fill="${c.tint}"/>
<path data-name="icon-plus" transform="translate(1101.5 113.5) scale(0.708)" d="M5 12h14M12 5v14" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1155" y="126.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.accent}">添加膜层</text>
</g>
<path d="M274 155L1230 155" fill="none" stroke="${c.stroke}" stroke-width="1"/>
${c.dark ? `<rect x="298" y="178" width="320" height="329" rx="10" fill="#1c2c3c" stroke="#2d4050" stroke-width="1"/>
<defs><clipPath id="xf-structure-3"><rect x="298" y="178" width="320" height="329" rx="10"/></clipPath></defs>
<g clip-path="url(#xf-structure-3)">` : `<defs><linearGradient id="xf-structure-3" gradientUnits="userSpaceOnUse" x1="298" x2="600" y1="178" y2="520">
<stop offset="0" stop-color="#f4f9fd"/>
<stop offset="1" stop-color="#e3f0f1"/>
</linearGradient></defs>
<rect x="298" y="178" width="320" height="329" rx="10" fill="url(#xf-structure-3)" stroke="#dce4eb" stroke-width="1"/>
<defs><clipPath id="xf-structure-4"><rect x="298" y="178" width="320" height="329" rx="10"/></clipPath></defs>
<g clip-path="url(#xf-structure-4)">`}
<path d="M298 16L618 120" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 120L618 16" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 39L618 143" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 143L618 39" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 62L618 166" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 166L618 62" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 85L618 189" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 189L618 85" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 108L618 212" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 212L618 108" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 131L618 235" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 235L618 131" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 154L618 258" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 258L618 154" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 177L618 281" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 281L618 177" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 200L618 304" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 304L618 200" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 223L618 327" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 327L618 223" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 246L618 350" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 350L618 246" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 269L618 373" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 373L618 269" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 292L618 396" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 396L618 292" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 315L618 419" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 419L618 315" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 338L618 442" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 442L618 338" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 361L618 465" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 465L618 361" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 384L618 488" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 488L618 384" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 407L618 511" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 511L618 407" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 430L618 534" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 534L618 430" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 453L618 557" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 557L618 453" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 476L618 580" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 580L618 476" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 499L618 603" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 603L618 499" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 522L618 626" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 626L618 522" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 545L618 649" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 649L618 545" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 568L618 672" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<path d="M298 672L618 568" fill="none" stroke="${c.mute}" stroke-opacity="0.1" stroke-width="0.7"/>
<g data-name="cube">
<g transform="translate(458 277)">
<g transform="scale(1.56 1.56)">
${c.dark ? `<defs><linearGradient id="xf-structure-4" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="70" y2="70">` : `<defs><linearGradient id="xf-structure-5" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="70" y2="70">`}
<stop offset="0" stop-color="#657f96"/>
<stop offset="1" stop-color="#91a7b9"/>
</linearGradient></defs>
${c.dark ? `<polygon points="-80 70 0 95 0 109 -80 84" fill="url(#xf-structure-4)" stroke="#425d75" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-structure-5" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="70" y2="70">` : `<polygon points="-80 70 0 95 0 109 -80 84" fill="url(#xf-structure-5)" stroke="#425d75" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-structure-6" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="70" y2="70">`}
<stop offset="0" stop-color="#425d75"/>
<stop offset="1" stop-color="#657f96"/>
</linearGradient></defs>
${c.dark ? `<polygon points="80 70 0 95 0 109 80 84" fill="url(#xf-structure-5)" stroke="#425d75" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-structure-6" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="54" y2="97">` : `<polygon points="80 70 0 95 0 109 80 84" fill="url(#xf-structure-6)" stroke="#425d75" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-structure-7" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="54" y2="97">`}
<stop offset="0" stop-color="#acc0ce"/>
<stop offset="0.5" stop-color="#91a7b9"/>
<stop offset="1" stop-color="#acc0ce"/>
</linearGradient></defs>
${c.dark ? `<polygon points="0 45 80 70 0 95 -80 70" fill="url(#xf-structure-6)" stroke="#acc0ce" stroke-opacity="0.96" stroke-width="0.8"/>` : `<polygon points="0 45 80 70 0 95 -80 70" fill="url(#xf-structure-7)" stroke="#acc0ce" stroke-opacity="0.96" stroke-width="0.8"/>`}
<polyline points="-80 70 0 95 80 70" fill="none" stroke="#f0fffd" stroke-opacity="0.74" stroke-width="0.85"/>
<path d="M0 95L0 109" fill="none" stroke="#ffffff" stroke-opacity="0.38" stroke-width="0.8"/>
${c.dark ? `<defs><linearGradient id="xf-structure-7" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="52.5" y2="52.5">` : `<defs><linearGradient id="xf-structure-8" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="52.5" y2="52.5">`}
<stop offset="0" stop-color="#679fc7"/>
<stop offset="1" stop-color="#87bad9"/>
</linearGradient></defs>
${c.dark ? `<polygon points="-80 52.5 0 77.5 0 85.5 -80 60.5" fill="url(#xf-structure-7)" stroke="#477aa6" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-structure-8" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="52.5" y2="52.5">` : `<polygon points="-80 52.5 0 77.5 0 85.5 -80 60.5" fill="url(#xf-structure-8)" stroke="#477aa6" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-structure-9" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="52.5" y2="52.5">`}
<stop offset="0" stop-color="#477aa6"/>
<stop offset="1" stop-color="#679fc7"/>
</linearGradient></defs>
${c.dark ? `<polygon points="80 52.5 0 77.5 0 85.5 80 60.5" fill="url(#xf-structure-8)" stroke="#477aa6" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-structure-9" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="36.5" y2="79.5">` : `<polygon points="80 52.5 0 77.5 0 85.5 80 60.5" fill="url(#xf-structure-9)" stroke="#477aa6" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-structure-10" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="36.5" y2="79.5">`}
<stop offset="0" stop-color="#c0ddf3"/>
<stop offset="0.5" stop-color="#87bad9"/>
<stop offset="1" stop-color="#c0ddf3"/>
</linearGradient></defs>
${c.dark ? `<polygon points="0 27.5 80 52.5 0 77.5 -80 52.5" fill="url(#xf-structure-9)" stroke="#c0ddf3" stroke-opacity="0.96" stroke-width="0.8"/>` : `<polygon points="0 27.5 80 52.5 0 77.5 -80 52.5" fill="url(#xf-structure-10)" stroke="#c0ddf3" stroke-opacity="0.96" stroke-width="0.8"/>`}
<polyline points="-80 52.5 0 77.5 80 52.5" fill="none" stroke="#f0fffd" stroke-opacity="0.74" stroke-width="0.85"/>
<path d="M0 77.5L0 85.5" fill="none" stroke="#ffffff" stroke-opacity="0.38" stroke-width="0.8"/>
${c.dark ? `<defs><linearGradient id="xf-structure-10" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="35" y2="35">` : `<defs><linearGradient id="xf-structure-11" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="35" y2="35">`}
<stop offset="0" stop-color="#168986"/>
<stop offset="1" stop-color="#21adab"/>
</linearGradient></defs>
${c.dark ? `<polygon points="-80 35 0 60 0 68 -80 43" fill="url(#xf-structure-10)" stroke="#076c76" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-structure-11" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="35" y2="35">` : `<polygon points="-80 35 0 60 0 68 -80 43" fill="url(#xf-structure-11)" stroke="#076c76" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-structure-12" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="35" y2="35">`}
<stop offset="0" stop-color="#076c76"/>
<stop offset="1" stop-color="#168986"/>
</linearGradient></defs>
${c.dark ? `<polygon points="80 35 0 60 0 68 80 43" fill="url(#xf-structure-11)" stroke="#076c76" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-structure-12" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="19" y2="62">` : `<polygon points="80 35 0 60 0 68 80 43" fill="url(#xf-structure-12)" stroke="#076c76" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-structure-13" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="19" y2="62">`}
<stop offset="0" stop-color="#7de2d2"/>
<stop offset="0.5" stop-color="#21adab"/>
<stop offset="1" stop-color="#7de2d2"/>
</linearGradient></defs>
${c.dark ? `<polygon points="0 10 80 35 0 60 -80 35" fill="url(#xf-structure-12)" stroke="#7de2d2" stroke-opacity="0.96" stroke-width="0.8"/>` : `<polygon points="0 10 80 35 0 60 -80 35" fill="url(#xf-structure-13)" stroke="#7de2d2" stroke-opacity="0.96" stroke-width="0.8"/>`}
<polyline points="-80 35 0 60 80 35" fill="none" stroke="#f0fffd" stroke-opacity="0.74" stroke-width="0.85"/>
<path d="M0 60L0 68" fill="none" stroke="#ffffff" stroke-opacity="0.38" stroke-width="0.8"/>
${c.dark ? `<defs><linearGradient id="xf-structure-13" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="17.5" y2="17.5">` : `<defs><linearGradient id="xf-structure-14" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="17.5" y2="17.5">`}
<stop offset="0" stop-color="#679fc7"/>
<stop offset="1" stop-color="#87bad9"/>
</linearGradient></defs>
${c.dark ? `<polygon points="-80 17.5 0 42.5 0 50.5 -80 25.5" fill="url(#xf-structure-13)" stroke="#477aa6" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-structure-14" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="17.5" y2="17.5">` : `<polygon points="-80 17.5 0 42.5 0 50.5 -80 25.5" fill="url(#xf-structure-14)" stroke="#477aa6" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-structure-15" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="17.5" y2="17.5">`}
<stop offset="0" stop-color="#477aa6"/>
<stop offset="1" stop-color="#679fc7"/>
</linearGradient></defs>
${c.dark ? `<polygon points="80 17.5 0 42.5 0 50.5 80 25.5" fill="url(#xf-structure-14)" stroke="#477aa6" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-structure-15" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="1.5" y2="44.5">` : `<polygon points="80 17.5 0 42.5 0 50.5 80 25.5" fill="url(#xf-structure-15)" stroke="#477aa6" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-structure-16" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="1.5" y2="44.5">`}
<stop offset="0" stop-color="#c0ddf3"/>
<stop offset="0.5" stop-color="#87bad9"/>
<stop offset="1" stop-color="#c0ddf3"/>
</linearGradient></defs>
${c.dark ? `<polygon points="0 -7.5 80 17.5 0 42.5 -80 17.5" fill="url(#xf-structure-15)" stroke="#c0ddf3" stroke-opacity="0.96" stroke-width="0.8"/>` : `<polygon points="0 -7.5 80 17.5 0 42.5 -80 17.5" fill="url(#xf-structure-16)" stroke="#c0ddf3" stroke-opacity="0.96" stroke-width="0.8"/>`}
<polyline points="-80 17.5 0 42.5 80 17.5" fill="none" stroke="#f0fffd" stroke-opacity="0.74" stroke-width="0.85"/>
<path d="M0 42.5L0 50.5" fill="none" stroke="#ffffff" stroke-opacity="0.38" stroke-width="0.8"/>
${c.dark ? `<defs><linearGradient id="xf-structure-16" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="0" y2="0">` : `<defs><linearGradient id="xf-structure-17" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="0" y2="0">`}
<stop offset="0" stop-color="#168986"/>
<stop offset="1" stop-color="#21adab"/>
</linearGradient></defs>
${c.dark ? `<polygon points="-80 0 0 25 0 33 -80 8" fill="url(#xf-structure-16)" stroke="#076c76" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-structure-17" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="0" y2="0">` : `<polygon points="-80 0 0 25 0 33 -80 8" fill="url(#xf-structure-17)" stroke="#076c76" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-structure-18" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="0" y2="0">`}
<stop offset="0" stop-color="#076c76"/>
<stop offset="1" stop-color="#168986"/>
</linearGradient></defs>
${c.dark ? `<polygon points="80 0 0 25 0 33 80 8" fill="url(#xf-structure-17)" stroke="#076c76" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-structure-18" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="-16" y2="27">` : `<polygon points="80 0 0 25 0 33 80 8" fill="url(#xf-structure-18)" stroke="#076c76" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-structure-19" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="-16" y2="27">`}
<stop offset="0" stop-color="#7de2d2"/>
<stop offset="0.5" stop-color="#21adab"/>
<stop offset="1" stop-color="#7de2d2"/>
</linearGradient></defs>
${c.dark ? `<polygon points="0 -25 80 0 0 25 -80 0" fill="url(#xf-structure-18)" stroke="#7de2d2" stroke-opacity="0.96" stroke-width="0.8"/>` : `<polygon points="0 -25 80 0 0 25 -80 0" fill="url(#xf-structure-19)" stroke="#7de2d2" stroke-opacity="0.96" stroke-width="0.8"/>`}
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
<polyline points="291 210 458 277 625 210" fill="none" stroke="${c.orange}" stroke-width="2.5"/>
<path d="M458 277L458 194" fill="none" stroke="${c.icongray}" stroke-width="1" stroke-dasharray="4 4"/>
<circle cx="458" cy="277" r="4.5" fill="${c.base}" stroke="${c.orange}" stroke-width="2"/>
<polyline points="373 244 381 247 374 253" fill="none" stroke="${c.orange}" stroke-width="2"/>
<polyline points="527 250 535 247 528 241" fill="none" stroke="${c.orange}" stroke-width="2"/>
<text x="458" y="483.886" text-anchor="middle" font-size="14" font-weight="600" fill="${c.body}">Mo / Si    × 20    ·    140.00 nm</text>
</g>
<text x="652" y="193.537" text-anchor="start" font-size="13" font-weight="500" fill="${c.mute}">材料</text>
<text x="955" y="193.537" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">厚度 (nm)</text>
<text x="1075" y="193.537" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">密度 (g/cm³)</text>
<text x="1204" y="193.537" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">粗糙度 (nm)</text>
<path d="M642 211L1206 211" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M642 268L1206 268" fill="none" stroke="${c.grid}" stroke-width="1"/>
<rect x="655" y="234" width="12" height="12" rx="3" fill="${c.subtle}"/>
<text x="679" y="245.235" text-anchor="start" font-size="15" font-weight="600" fill="${c.ink}">Air</text>
<text x="707.875" y="244.537" text-anchor="start" font-size="13" font-weight="450" fill="${c.icongray}">入射介质</text>
<text x="955" y="244.886" text-anchor="end" font-size="14" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.body}">∞</text>
<text x="1075" y="244.886" text-anchor="end" font-size="14" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.body}">—</text>
<text x="1204" y="244.886" text-anchor="end" font-size="14" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.body}">—</text>
<path data-name="icon-chev" transform="translate(653 290) scale(0.667)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<rect x="680" y="292" width="12" height="12" rx="3" fill="${c.accent}"/>
<text x="704" y="303.235" text-anchor="start" font-size="15" font-weight="600" fill="${c.ink}">Mo / Si</text>
<text x="763.125" y="302.537" text-anchor="start" font-size="13" font-weight="450" fill="${c.icongray}">20 个周期</text>
<text x="955" y="302.886" text-anchor="end" font-size="14" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.body}">7.000</text>
<text x="1075" y="302.886" text-anchor="end" font-size="14" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.body}">—</text>
<text x="1204" y="302.886" text-anchor="end" font-size="14" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.200</text>
<rect x="642" y="329" width="565" height="54" rx="7" fill="${c.tint}"/>
<rect x="642" y="338" width="3" height="36" rx="1.5" fill="${c.accent}"/>
<path d="M662 327L662 385" fill="none" stroke="${c.edge}" stroke-width="1"/>
<path d="M662 356L678 356" fill="none" stroke="${c.edge}" stroke-width="1"/>
<rect x="689" y="350" width="12" height="12" rx="3" fill="${c.accent}"/>
<text x="713" y="361.235" text-anchor="start" font-size="15" font-weight="600" fill="${c.ink}">Mo</text>
<text x="745.219" y="360.537" text-anchor="start" font-size="13" font-weight="450" fill="${c.icongray}">钼</text>
<text x="955" y="360.886" text-anchor="end" font-size="14" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.800</text>
<text x="1075" y="360.886" text-anchor="end" font-size="14" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.body}">9.869</text>
<text x="1204" y="360.886" text-anchor="end" font-size="14" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.300</text>
<path d="M662 385L662 414" fill="none" stroke="${c.edge}" stroke-width="1"/>
<path d="M662 414L678 414" fill="none" stroke="${c.edge}" stroke-width="1"/>
<rect x="689" y="408" width="12" height="12" rx="3" fill="${c.blue}"/>
<text x="713" y="419.235" text-anchor="start" font-size="15" font-weight="600" fill="${c.ink}">Si</text>
<text x="736.328" y="418.537" text-anchor="start" font-size="13" font-weight="450" fill="${c.icongray}">硅</text>
<text x="955" y="418.886" text-anchor="end" font-size="14" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.body}">4.200</text>
<text x="1075" y="418.886" text-anchor="end" font-size="14" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.282</text>
<text x="1204" y="418.886" text-anchor="end" font-size="14" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.400</text>
<path d="M642 444L1206 444" fill="none" stroke="${c.grid}" stroke-width="1"/>
<rect x="655" y="466" width="12" height="12" rx="3" fill="${c.mute}"/>
<text x="679" y="477.235" text-anchor="start" font-size="15" font-weight="600" fill="${c.ink}">Si</text>
<text x="702.328" y="476.537" text-anchor="start" font-size="13" font-weight="450" fill="${c.icongray}">基底</text>
<text x="955" y="476.886" text-anchor="end" font-size="14" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.body}">∞</text>
<text x="1075" y="476.886" text-anchor="end" font-size="14" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.329</text>
<text x="1204" y="476.886" text-anchor="end" font-size="14" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.500</text>
<g data-name="sldplot">
${c.dark ? `` : `<rect x="273" y="551" width="958" height="399" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="550" width="956" height="399" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="549" width="956" height="399" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="298" y="589.282" text-anchor="start" font-size="18" font-weight="630" fill="${c.ink}">SLD 深度剖面</text>
<path d="M460 574L460 592" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M483 583L503 583" fill="none" stroke="${c.accent}" stroke-width="2.4"/>
<text x="512" y="587.537" text-anchor="start" font-size="13" font-weight="450" fill="${c.mute}">当前结构</text>
<text x="1053" y="587.537" text-anchor="start" font-size="13" font-weight="500" fill="${c.body}">显示界面</text>
<g data-name="switch">
<rect x="1121" y="574" width="32" height="18" rx="9" fill="${c.accent}"/>
<circle cx="1144" cy="583" r="6.8" fill="${c.base}"/>
</g>
<path d="M1171 573L1171 593" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path data-name="icon-box" transform="translate(1189 574) scale(0.75)" d="M8 3H3v5M16 3h5v5M3 16v5h5M16 21h5v-5" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M274 617L1230 617" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M356 871L1198 871" fill="none" stroke="${c.grid}" stroke-width="1"/>
<path d="M356 817.75L1198 817.75" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="340" y="821.938" text-anchor="end" font-size="12" font-weight="470" font-family="Menlo, Consolas, monospace" fill="${c.mute}">20</text>
<path d="M356 764.5L1198 764.5" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="340" y="768.688" text-anchor="end" font-size="12" font-weight="470" font-family="Menlo, Consolas, monospace" fill="${c.mute}">40</text>
<path d="M356 711.25L1198 711.25" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="340" y="715.438" text-anchor="end" font-size="12" font-weight="470" font-family="Menlo, Consolas, monospace" fill="${c.mute}">60</text>
<path d="M356 658L1198 658" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="340" y="662.188" text-anchor="end" font-size="12" font-weight="470" font-family="Menlo, Consolas, monospace" fill="${c.mute}">80</text>
<path d="M367.694 658L367.694 871" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="367.694" y="894.188" text-anchor="middle" font-size="12" font-weight="470" font-family="Menlo, Consolas, monospace" fill="${c.mute}">0</text>
<path d="M484.639 658L484.639 871" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="484.639" y="894.188" text-anchor="middle" font-size="12" font-weight="470" font-family="Menlo, Consolas, monospace" fill="${c.mute}">20</text>
<path d="M601.583 658L601.583 871" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="601.583" y="894.188" text-anchor="middle" font-size="12" font-weight="470" font-family="Menlo, Consolas, monospace" fill="${c.mute}">40</text>
<path d="M718.528 658L718.528 871" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="718.528" y="894.188" text-anchor="middle" font-size="12" font-weight="470" font-family="Menlo, Consolas, monospace" fill="${c.mute}">60</text>
<path d="M835.472 658L835.472 871" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="835.472" y="894.188" text-anchor="middle" font-size="12" font-weight="470" font-family="Menlo, Consolas, monospace" fill="${c.mute}">80</text>
<path d="M952.417 658L952.417 871" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="952.417" y="894.188" text-anchor="middle" font-size="12" font-weight="470" font-family="Menlo, Consolas, monospace" fill="${c.mute}">100</text>
<path d="M1069.361 658L1069.361 871" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="1069.361" y="894.188" text-anchor="middle" font-size="12" font-weight="470" font-family="Menlo, Consolas, monospace" fill="${c.mute}">120</text>
<path d="M1186.306 658L1186.306 871" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="1186.306" y="894.188" text-anchor="middle" font-size="12" font-weight="470" font-family="Menlo, Consolas, monospace" fill="${c.mute}">140</text>
<rect x="367.694" y="658" width="16.372" height="213" fill="${c.accent}" fill-opacity="0.06"/>
<path d="M367.694 644L367.694 871" fill="none" stroke="${c.accent}" stroke-width="1.2" stroke-dasharray="3.6 3.6"/>
<circle cx="367.694" cy="646" r="4" fill="${c.base}" stroke="${c.accent}" stroke-width="1.8"/>
<path d="M384.067 644L384.067 871" fill="none" stroke="${c.accent}" stroke-width="1.2" stroke-dasharray="3.6 3.6"/>
<circle cx="384.067" cy="646" r="4" fill="${c.base}" stroke="${c.accent}" stroke-width="1.8"/>
<rect x="408.625" y="658" width="16.372" height="213" fill="${c.accent}" fill-opacity="0.06"/>
<rect x="449.556" y="658" width="16.372" height="213" fill="${c.accent}" fill-opacity="0.06"/>
<rect x="490.486" y="658" width="16.372" height="213" fill="${c.accent}" fill-opacity="0.06"/>
<rect x="531.417" y="658" width="16.372" height="213" fill="${c.accent}" fill-opacity="0.06"/>
<rect x="572.347" y="658" width="16.372" height="213" fill="${c.accent}" fill-opacity="0.06"/>
<rect x="613.278" y="658" width="16.372" height="213" fill="${c.accent}" fill-opacity="0.06"/>
<rect x="654.208" y="658" width="16.372" height="213" fill="${c.accent}" fill-opacity="0.06"/>
<rect x="695.139" y="658" width="16.372" height="213" fill="${c.accent}" fill-opacity="0.06"/>
<rect x="736.069" y="658" width="16.372" height="213" fill="${c.accent}" fill-opacity="0.06"/>
<rect x="777" y="658" width="16.372" height="213" fill="${c.accent}" fill-opacity="0.06"/>
<rect x="817.931" y="658" width="16.372" height="213" fill="${c.accent}" fill-opacity="0.06"/>
<rect x="858.861" y="658" width="16.372" height="213" fill="${c.accent}" fill-opacity="0.06"/>
<rect x="899.792" y="658" width="16.372" height="213" fill="${c.accent}" fill-opacity="0.06"/>
<rect x="940.722" y="658" width="16.372" height="213" fill="${c.accent}" fill-opacity="0.06"/>
<rect x="981.653" y="658" width="16.372" height="213" fill="${c.accent}" fill-opacity="0.06"/>
<rect x="1022.583" y="658" width="16.372" height="213" fill="${c.accent}" fill-opacity="0.06"/>
<rect x="1063.514" y="658" width="16.372" height="213" fill="${c.accent}" fill-opacity="0.06"/>
<rect x="1104.444" y="658" width="16.372" height="213" fill="${c.accent}" fill-opacity="0.06"/>
<rect x="1145.375" y="658" width="16.372" height="213" fill="${c.accent}" fill-opacity="0.06"/>
${c.dark ? `<defs><clipPath id="xf-structure-19"><rect x="356" y="657" width="842" height="215" rx="0"/></clipPath></defs>
<g clip-path="url(#xf-structure-19)">
<defs><linearGradient id="xf-structure-20" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="658" y2="871">` : `<defs><clipPath id="xf-structure-20"><rect x="356" y="657" width="842" height="215" rx="0"/></clipPath></defs>
<g clip-path="url(#xf-structure-20)">
<defs><linearGradient id="xf-structure-21" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="658" y2="871">`}
<stop offset="0" stop-color="${c.accent}" stop-opacity="0.18"/>
<stop offset="1" stop-color="${c.accent}" stop-opacity="0.01"/>
</linearGradient></defs>
${c.dark ? `<polygon points="{{p11}}" fill="url(#xf-structure-20)"/>` : `<polygon points="{{p11}}" fill="url(#xf-structure-21)"/>`}
<polyline points="{{p12}}" fill="none" stroke="${c.accent}" stroke-width="2.05"/>
</g>
<path d="M356 658L356 871" fill="none" stroke="${c.edge}" stroke-width="1"/>
<path d="M356 871L1198 871" fill="none" stroke="${c.edge}" stroke-width="1"/>
<g transform="translate(301 764.5)">
<g transform="rotate(-90)">
<text x="0" y="4.886" text-anchor="middle" font-size="14" font-weight="500" fill="${c.body}">SLD  (10⁻⁶ Å⁻²)</text>
</g></g>
<text x="777" y="924.886" text-anchor="middle" font-size="14" font-weight="500" fill="${c.body}">深度 z  (nm)</text>
</g>
<text x="1273" y="113.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">膜层属性</text>
<path data-name="icon-more" transform="translate(1553.5 96.5) scale(0.875)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3"/>
<rect x="1273" y="145" width="55" height="55" rx="10" fill="${c.accent}"/>
<text x="1300" y="179.678" text-anchor="middle" font-size="22" font-weight="600" fill="${c.primary}">Mo</text>
<text x="1344" y="163.282" text-anchor="start" font-size="18" font-weight="600" fill="${c.ink}">钼  ·  Mo</text>
<text x="1344" y="190.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">Mo / Si 周期块   /   第 1 层</text>
<path d="M1250 225L1600 225" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="1273" y="262.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">材料</text>
<g data-name="field">
<rect x="1273" y="278" width="304" height="36" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1285" y="300.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.ink}">Mo</text>
<path data-name="icon-chev" transform="translate(1552.5 288.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<text x="1273" y="363.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">厚度  d</text>
<g data-name="field">
<rect x="1415" y="341" width="162" height="36" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1427" y="363.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.ink}">2.800</text>
<text x="1566" y="363.537" text-anchor="end" font-size="13" font-weight="450" fill="${c.mute}">nm</text>
</g>
<g data-name="slider">
<rect x="1278" y="397" width="293" height="4" rx="2" fill="${c.stroke}"/>
<rect x="1278" y="397" width="90.83" height="4" rx="2" fill="${c.accent}"/>
<circle cx="1368.83" cy="399" r="6" fill="${c.base}" stroke="${c.accent}" stroke-width="2.1"/>
</g>
<text x="1273" y="462.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">粗糙度  σ</text>
<g data-name="field">
<rect x="1415" y="440" width="162" height="36" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1427" y="462.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.ink}">0.300</text>
<text x="1566" y="462.537" text-anchor="end" font-size="13" font-weight="450" fill="${c.mute}">nm</text>
</g>
<g data-name="slider">
<rect x="1278" y="496" width="293" height="4" rx="2" fill="${c.stroke}"/>
<rect x="1278" y="496" width="52.74" height="4" rx="2" fill="${c.accent}"/>
<circle cx="1330.74" cy="498" r="6" fill="${c.base}" stroke="${c.accent}" stroke-width="2.1"/>
</g>
<text x="1273" y="561.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">密度  ρ</text>
<g data-name="field">
<rect x="1415" y="539" width="162" height="36" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1427" y="561.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.ink}">9.869</text>
<text x="1566" y="561.537" text-anchor="end" font-size="13" font-weight="450" fill="${c.mute}">g/cm³</text>
</g>
<g data-name="slider">
<rect x="1278" y="595" width="293" height="4" rx="2" fill="${c.stroke}"/>
<rect x="1278" y="595" width="228.54" height="4" rx="2" fill="${c.accent}"/>
<circle cx="1506.54" cy="597" r="6" fill="${c.base}" stroke="${c.accent}" stroke-width="2.1"/>
</g>
<path d="M1250 635L1600 635" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="1273" y="680.584" text-anchor="start" font-size="16" font-weight="590" fill="${c.ink}">界面设置</text>
<text x="1273" y="720.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">过渡层</text>
<g data-name="switch">
<rect x="1544" y="707" width="32" height="18" rx="9" fill="${c.edge}"/>
<circle cx="1553" cy="716" r="6.8" fill="${c.base}"/>
</g>
<text x="1273" y="767.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">周期漂移</text>
<g data-name="switch">
<rect x="1544" y="754" width="32" height="18" rx="9" fill="${c.edge}"/>
<circle cx="1553" cy="763" r="6.8" fill="${c.base}"/>
</g>
<rect x="1273" y="818" width="304" height="70" rx="8" fill="${c.soft}"/>
<path data-name="icon-info" transform="translate(1286 832) scale(0.667)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.mute}" stroke-width="1.85"/>
<text x="1310" y="844.537" text-anchor="start" font-size="13" font-weight="450" fill="${c.mute}">修改周期块内的膜层会同步影响</text>
<text x="1310" y="867.537" text-anchor="start" font-size="13" font-weight="450" fill="${c.mute}">全部 20 个周期。</text>
<g data-name="btn · 查看参数与约束">
<rect x="1273" y="902" width="304" height="38" rx="8" fill="${c.tint}"/>
<path data-name="icon-setting" transform="translate(1362.5 912.5) scale(0.708)" d="M3 7h5M12 7h9M3 17h10M17 17h4 M12 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0M17 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1437" y="925.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.accent}">查看参数与约束</text>
</g>
`;

// 拟合结果
sheets["results"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-3}}
<g data-name="graph">
${c.dark ? `` : `<rect x="273" y="90" width="958" height="590" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="590" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="590" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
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
<text x="425" y="189.537" text-anchor="start" font-size="13" font-weight="500" fill="${c.body}">拟合曲线</text>
<path data-name="icon-eye" transform="translate(506.5 176.5) scale(0.708)" d="M2 12q10-16 20 0-10 16-20 0ZM15 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0" fill="none" stroke="${c.subtle}" stroke-width="1.85"/>
<g data-name="tabs">
<rect x="975" y="169" width="230" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="978" y="172" width="74.667" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1015.333" y="189.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">对数 R</text>
<text x="1090" y="189.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">原始强度</text>
<text x="1164.667" y="189.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">qz⁴ · R</text>
</g>
<path d="M356 232.284L1198 232.284" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="236.821" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁰</text>
<path d="M356 261.298L1198 261.298" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="265.835" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻¹</text>
<path d="M356 290.312L1198 290.312" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="294.849" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻²</text>
<path d="M356 319.326L1198 319.326" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="323.863" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻³</text>
<path d="M356 348.339L1198 348.339" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="352.876" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻⁴</text>
<path d="M356 377.353L1198 377.353" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="381.89" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻⁵</text>
<path d="M356 406.367L1198 406.367" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="410.904" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻⁶</text>
<path d="M356 435.381L1198 435.381" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="439.918" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻⁷</text>
<path d="M356 464.394L1198 464.394" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="468.931" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻⁸</text>
<path d="M356 223L356 476" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<path d="M356 502L356 601" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="356" y="626.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">0</text>
<path d="M426.167 223L426.167 476" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<path d="M426.167 502L426.167 601" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="426.167" y="626.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">1</text>
<path d="M496.333 223L496.333 476" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<path d="M496.333 502L496.333 601" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="496.333" y="626.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">2</text>
<path d="M566.5 223L566.5 476" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<path d="M566.5 502L566.5 601" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="566.5" y="626.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">3</text>
<path d="M636.667 223L636.667 476" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<path d="M636.667 502L636.667 601" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="636.667" y="626.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">4</text>
<path d="M706.833 223L706.833 476" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<path d="M706.833 502L706.833 601" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="706.833" y="626.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">5</text>
<path d="M777 223L777 476" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<path d="M777 502L777 601" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="777" y="626.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">6</text>
<path d="M847.167 223L847.167 476" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<path d="M847.167 502L847.167 601" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="847.167" y="626.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">7</text>
<path d="M917.333 223L917.333 476" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<path d="M917.333 502L917.333 601" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="917.333" y="626.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">8</text>
<path d="M987.5 223L987.5 476" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<path d="M987.5 502L987.5 601" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="987.5" y="626.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">9</text>
<path d="M1057.667 223L1057.667 476" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<path d="M1057.667 502L1057.667 601" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="1057.667" y="626.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">10</text>
<path d="M1127.833 223L1127.833 476" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<path d="M1127.833 502L1127.833 601" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="1127.833" y="626.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">11</text>
<path d="M1198 223L1198 476" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<path d="M1198 502L1198 601" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="1198" y="626.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">12</text>
<path d="M356 223L356 476" fill="none" stroke="${c.edge}" stroke-width="1.15"/>
<path d="M356 476L1198 476" fill="none" stroke="${c.edge}" stroke-width="1.15"/>
<g transform="translate(302 349.5)">
<g transform="rotate(-90)">
<text x="0" y="4.886" text-anchor="middle" font-size="14" font-weight="520" fill="${c.body}">反射率 R</text>
</g></g>
<text x="777" y="657.886" text-anchor="middle" font-size="14" font-weight="520" fill="${c.body}">散射角 2θ  (°)</text>
<defs><clipPath id="xf-results-3"><rect x="354" y="223" width="846" height="253" rx="0"/></clipPath></defs>
<g clip-path="url(#xf-results-3)">
<path data-name="观测点" d="{{p13}}" fill="none" stroke="${c.blue}" stroke-opacity="0.85" stroke-width="4.8"/>
<polyline points="{{p14}}" fill="none" stroke="${c.orange}" stroke-width="1.75"/>
</g>
<path d="M356 502L1198 502" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M356 601L1198 601" fill="none" stroke="${c.edge}" stroke-width="1"/>
<path d="M356 551L1198 551" fill="none" stroke="${c.subtle}" stroke-width="0.9" stroke-dasharray="3.6 2.7"/>
<g transform="translate(301 551)">
<g transform="rotate(-90)">
<text x="0" y="4.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.body}">Δlog₁₀ R</text>
</g></g>
<text x="346" y="588.188" text-anchor="end" font-size="12" font-weight="450" fill="${c.mute}">-0.01</text>
<text x="346" y="555.188" text-anchor="end" font-size="12" font-weight="450" fill="${c.mute}">0</text>
<text x="346" y="522.188" text-anchor="end" font-size="12" font-weight="450" fill="${c.mute}">0.01</text>
<polyline points="{{p15}}" fill="none" stroke="${c.blue}" stroke-opacity="0.75" stroke-width="1"/>
</g>
${c.dark ? `` : `<rect x="273" y="698" width="958" height="252" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="697" width="956" height="252" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="696" width="956" height="252" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="298" y="735.282" text-anchor="start" font-size="18" font-weight="630" fill="${c.ink}">参数结果</text>
<rect x="394" y="717.5" width="79" height="23" rx="11.5" fill="${c.tint}"/>
<text x="433.5" y="733.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">候选解 01</text>
<text x="1204" y="733.886" text-anchor="end" font-size="14" font-weight="550" fill="${c.accent}">查看全部参数  →</text>
<rect x="275" y="759" width="954" height="36" fill="${c.soft}"/>
<text x="300" y="781.537" text-anchor="start" font-size="13" font-weight="500" fill="${c.mute}">膜层</text>
<text x="507" y="781.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">厚度 d (nm)</text>
<text x="723" y="781.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">密度 ρ (g/cm³)</text>
<text x="947" y="781.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">粗糙度 σ (nm)</text>
<text x="1160" y="781.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">状态</text>
<rect x="300" y="813" width="10" height="10" rx="3" fill="${c.accent}"/>
<text x="323" y="823.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">Mo</text>
<text x="507" y="822.886" text-anchor="middle" font-size="14" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.800</text>
<text x="723" y="822.886" text-anchor="middle" font-size="14" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.body}">9.869</text>
<text x="947" y="822.886" text-anchor="middle" font-size="14" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.300</text>
<rect x="1125" y="806.5" width="70" height="23" rx="11.5" fill="${c.greenbg}"/>
<text x="1160" y="822.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">范围内</text>
<path d="M299 843L1206 843" fill="none" stroke="${c.grid}" stroke-width="1"/>
<rect x="300" y="863" width="10" height="10" rx="3" fill="${c.blue}"/>
<text x="323" y="873.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">Si</text>
<text x="507" y="872.886" text-anchor="middle" font-size="14" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.body}">4.200</text>
<text x="723" y="872.886" text-anchor="middle" font-size="14" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.282</text>
<text x="947" y="872.886" text-anchor="middle" font-size="14" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.400</text>
<rect x="1125" y="856.5" width="70" height="23" rx="11.5" fill="${c.greenbg}"/>
<text x="1160" y="872.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">范围内</text>
<path d="M299 893L1206 893" fill="none" stroke="${c.grid}" stroke-width="1"/>
<rect x="300" y="913" width="10" height="10" rx="3" fill="${c.subtle}"/>
<text x="323" y="923.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">Si 基底</text>
<text x="507" y="922.886" text-anchor="middle" font-size="14" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.body}">∞</text>
<text x="723" y="922.886" text-anchor="middle" font-size="14" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.329</text>
<text x="947" y="922.886" text-anchor="middle" font-size="14" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.500</text>
<rect x="1125" y="906.5" width="70" height="23" rx="11.5" fill="${c.soft}"/>
<text x="1160" y="922.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.mute}">固定</text>
<text x="1273" y="112.282" text-anchor="start" font-size="18" font-weight="630" fill="${c.ink}">拟合判定</text>
<rect x="1496" y="94.5" width="80" height="23" rx="11.5" fill="${c.soft}"/>
<text x="1536" y="110.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.mute}">判定示意</text>
<rect x="1273" y="143" width="304" height="123" rx="10" fill="${c.greenbg}"/>
<path data-name="icon-ok" transform="translate(1292 164) scale(1)" d="M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M8 12l3 3 5-6" fill="none" stroke="${c.green}" stroke-width="2.2"/>
<text x="1327" y="183.678" text-anchor="start" font-size="22" font-weight="650" fill="${c.green}">可信</text>
<text x="1293" y="216.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">当前解的参数均在设定范围内。</text>
<text x="1293" y="242.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">建议继续检查残差分布与参数相关性。</text>
<text x="1273" y="306.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">目标函数 J</text>
<text x="1576" y="307.235" text-anchor="end" font-size="15" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.0834</text>
<text x="1273" y="346.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">对数残差 RMS</text>
<text x="1576" y="347.235" text-anchor="end" font-size="15" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.00436</text>
<text x="1273" y="386.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">参与拟合的数据点</text>
<text x="1576" y="387.235" text-anchor="end" font-size="15" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.ink}">1,800</text>
<text x="1273" y="426.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">自由参数</text>
<text x="1576" y="427.235" text-anchor="end" font-size="15" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.ink}">13</text>
<path d="M1250 455L1600 455" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="1273" y="497.933" text-anchor="start" font-size="17" font-weight="620" fill="${c.ink}">候选解</text>
<text x="1577" y="496.537" text-anchor="end" font-size="13" font-weight="450" fill="${c.mute}">按目标函数排序</text>
<rect x="1273" y="522" width="304" height="62" rx="9" fill="${c.tint}" stroke="${c.accent}" stroke-opacity="0.53" stroke-width="1"/>
<circle cx="1296" cy="553" r="7" fill="${c.base}" stroke="${c.accent}" stroke-width="1.5"/>
<circle cx="1296" cy="553" r="4" fill="${c.accent}"/>
<text x="1316" y="548.235" text-anchor="start" font-size="15" font-weight="580" fill="${c.ink}">候选解 01</text>
<text x="1316" y="569.537" text-anchor="start" font-size="13" font-weight="450" fill="${c.mute}">ΔJ  0.0000</text>
<rect x="1493" y="541.5" width="64" height="23" rx="11.5" fill="${c.base}"/>
<text x="1525" y="557.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.green}">当前解</text>
<rect x="1273" y="598" width="304" height="62" rx="9" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<circle cx="1296" cy="629" r="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1.5"/>
<text x="1316" y="624.235" text-anchor="start" font-size="15" font-weight="580" fill="${c.ink}">候选解 02</text>
<text x="1316" y="645.537" text-anchor="start" font-size="13" font-weight="450" fill="${c.mute}">ΔJ  0.0021</text>
<path data-name="icon-eye" transform="translate(1537 620) scale(0.75)" d="M2 12q10-16 20 0-10 16-20 0ZM15 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0" fill="none" stroke="${c.subtle}" stroke-width="1.85"/>
<rect x="1273" y="674" width="304" height="62" rx="9" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<circle cx="1296" cy="705" r="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1.5"/>
<text x="1316" y="700.235" text-anchor="start" font-size="15" font-weight="580" fill="${c.ink}">候选解 03</text>
<text x="1316" y="721.537" text-anchor="start" font-size="13" font-weight="450" fill="${c.mute}">ΔJ  0.0073</text>
<path data-name="icon-eye" transform="translate(1537 696) scale(0.75)" d="M2 12q10-16 20 0-10 16-20 0ZM15 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0" fill="none" stroke="${c.subtle}" stroke-width="1.85"/>
<path d="M1250 757L1600 757" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="1273" y="803.584" text-anchor="start" font-size="16" font-weight="600" fill="${c.ink}">不确定度</text>
<text x="1273" y="840.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">尚未运行后验采样</text>
<text x="1273" y="867.537" text-anchor="start" font-size="13" font-weight="450" fill="${c.mute}">可查看轮廓似然、相关性或 MCMC 诊断。</text>
<g data-name="btn · 进入不确定度分析">
<rect x="1273" y="899" width="304" height="40" rx="8" fill="${c.tint}"/>
<path data-name="icon-bell" transform="translate(1355.5 910.5) scale(0.708)" d="M2 19c7 0 5-15 10-15s3 15 10 15M12 8v2m0 3v2m0 3v2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="1437" y="923.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.accent}">进入不确定度分析</text>
</g>
`;

// 拟合运行中
sheets["progress"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-4}}
${c.dark ? `` : `<rect x="273" y="90" width="958" height="300" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="300" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="300" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="298" y="130.631" text-anchor="start" font-size="19" font-weight="630" fill="${c.ink}">拟合进度</text>
<rect x="402" y="112.5" width="72" height="23" rx="11.5" fill="${c.tint}"/>
<text x="438" y="128.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">运行中</text>
<text x="1204" y="128.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.mute}">mo-si-periodic  ·  1,800 点</text>
<path d="M274 155L1230 155" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="302" y="197.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">总体进度</text>
<text x="302" y="243.423" text-anchor="start" font-size="27" font-weight="540" font-family="Menlo, Consolas, monospace" fill="${c.accent}">62.4 %</text>
<text x="533" y="197.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">最优目标函数 J</text>
<text x="533" y="243.423" text-anchor="start" font-size="27" font-weight="540" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.0938</text>
<path d="M503 186L503 248" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="764" y="197.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">已用时间</text>
<text x="764" y="243.423" text-anchor="start" font-size="27" font-weight="540" font-family="Menlo, Consolas, monospace" fill="${c.ink}">02:46</text>
<path d="M734 186L734 248" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="995" y="197.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">预计剩余</text>
<text x="995" y="243.423" text-anchor="start" font-size="27" font-weight="540" font-family="Menlo, Consolas, monospace" fill="${c.ink}">01:40</text>
<path d="M965 186L965 248" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<rect x="302" y="275" width="898" height="8" rx="4" fill="${c.stroke}"/>
<rect x="302" y="275" width="560.352" height="8" rx="4" fill="${c.accent}"/>
<text x="302" y="326.933" text-anchor="start" font-size="17" font-weight="600" fill="${c.ink}">粗糙度与仪器精修</text>
<text x="302" y="356.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">阶段 D    /    正在优化界面粗糙度与仪器参数</text>
<g data-name="btn · 跳过本阶段">
<rect x="1038" y="316" width="164" height="37" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-arrow" transform="translate(1071.5 326) scale(0.708)" d="M4 12h16M14 6l6 6-6 6" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1132" y="339.386" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">跳过本阶段</text>
</g>
<g data-name="graph">
${c.dark ? `` : `<rect x="273" y="409" width="958" height="541" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="408" width="956" height="541" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="407" width="956" height="541" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="298" y="447.631" text-anchor="start" font-size="19" font-weight="630" fill="${c.ink}">反射率曲线</text>
<path d="M417 431L417 451" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="435" y="446.235" text-anchor="start" font-size="15" font-weight="500" fill="${c.mute}">mo-si-periodic</text>
<rect x="976" y="426" width="30" height="30" rx="6" fill="${c.tint}"/>
<path data-name="icon-aim" transform="translate(982 432) scale(0.75)" d="M20 12a8 8 0 1 1-16 0 8 8 0 1 1 16 0M12 1v6M12 17v6M1 12h6M17 12h6M12 12h.1" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<path data-name="icon-move" transform="translate(1020 432) scale(0.75)" d="M12 2v20M2 12h20M9 5l3-3 3 3M9 19l3 3 3-3M5 9l-3 3 3 3M19 9l3 3-3 3" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path data-name="icon-zoom" transform="translate(1058 432) scale(0.75)" d="M17 10.5a6.8 6.8 0 1 1-13.6 0 6.8 6.8 0 1 1 13.6 0M15.5 15.5 21 21M7 10.5h6.4M10.2 7.3v6.4" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path data-name="icon-range" transform="translate(1096 432) scale(0.75)" d="M6 3H3v18h3M18 3h3v18h-3M8 12h8" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path data-name="icon-reset" transform="translate(1134 432) scale(0.75)" d="M3 5v6h6 M3.5 10a8.5 8.5 0 1 1 1.4 7" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M1170 431L1170 451" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path data-name="icon-box" transform="translate(1186 432) scale(0.75)" d="M8 3H3v5M16 3h5v5M3 16v5h5M16 21h5v-5" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M274 472L1230 472" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<circle cx="304" cy="504" r="3.7" fill="${c.blue}"/>
<text x="316" y="508.537" text-anchor="start" font-size="13" font-weight="500" fill="${c.body}">观测数据</text>
<path d="M396 504L417 504" fill="none" stroke="${c.orange}" stroke-width="2.4"/>
<text x="425" y="508.537" text-anchor="start" font-size="13" font-weight="500" fill="${c.body}">参考模型</text>
<path data-name="icon-eye" transform="translate(506.5 495.5) scale(0.708)" d="M2 12q10-16 20 0-10 16-20 0ZM15 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0" fill="none" stroke="${c.subtle}" stroke-width="1.85"/>
<g data-name="tabs">
<rect x="975" y="488" width="230" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="978" y="491" width="74.667" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1015.333" y="508.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">对数 R</text>
<text x="1090" y="508.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">原始强度</text>
<text x="1164.667" y="508.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">qz⁴ · R</text>
</g>
<path d="M356 554.073L1198 554.073" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="558.61" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁰</text>
<path d="M356 591.803L1198 591.803" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="596.34" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻¹</text>
<path d="M356 629.532L1198 629.532" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="634.069" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻²</text>
<path d="M356 667.261L1198 667.261" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="671.798" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻³</text>
<path d="M356 704.991L1198 704.991" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="709.528" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻⁴</text>
<path d="M356 742.72L1198 742.72" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="747.257" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻⁵</text>
<path d="M356 780.45L1198 780.45" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="784.987" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻⁶</text>
<path d="M356 818.179L1198 818.179" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="822.716" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻⁷</text>
<path d="M356 855.908L1198 855.908" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="860.445" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻⁸</text>
<path d="M356 542L356 871" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="356" y="896.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">0</text>
<path d="M426.167 542L426.167 871" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="426.167" y="896.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">1</text>
<path d="M496.333 542L496.333 871" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="496.333" y="896.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">2</text>
<path d="M566.5 542L566.5 871" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="566.5" y="896.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">3</text>
<path d="M636.667 542L636.667 871" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="636.667" y="896.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">4</text>
<path d="M706.833 542L706.833 871" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="706.833" y="896.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">5</text>
<path d="M777 542L777 871" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="777" y="896.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">6</text>
<path d="M847.167 542L847.167 871" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="847.167" y="896.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">7</text>
<path d="M917.333 542L917.333 871" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="917.333" y="896.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">8</text>
<path d="M987.5 542L987.5 871" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="987.5" y="896.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">9</text>
<path d="M1057.667 542L1057.667 871" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="1057.667" y="896.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">10</text>
<path d="M1127.833 542L1127.833 871" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="1127.833" y="896.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">11</text>
<path d="M1198 542L1198 871" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="1198" y="896.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">12</text>
<path d="M356 542L356 871" fill="none" stroke="${c.edge}" stroke-width="1.15"/>
<path d="M356 871L1198 871" fill="none" stroke="${c.edge}" stroke-width="1.15"/>
<g transform="translate(302 706.5)">
<g transform="rotate(-90)">
<text x="0" y="4.886" text-anchor="middle" font-size="14" font-weight="520" fill="${c.body}">反射率 R</text>
</g></g>
<text x="777" y="927.886" text-anchor="middle" font-size="14" font-weight="520" fill="${c.body}">散射角 2θ  (°)</text>
<defs><clipPath id="xf-progress-3"><rect x="354" y="542" width="846" height="329" rx="0"/></clipPath></defs>
<g clip-path="url(#xf-progress-3)">
<path data-name="观测点" d="{{p16}}" fill="none" stroke="${c.blue}" stroke-opacity="0.85" stroke-width="4.8"/>
<polyline points="{{p17}}" fill="none" stroke="${c.orange}" stroke-width="1.75"/>
</g>
</g>
<text x="1273" y="112.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">计算阶段</text>
<rect x="1514" y="94.5" width="62" height="23" rx="11.5" fill="${c.tint}"/>
<text x="1545" y="110.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">4 / 9</text>
<path d="M1291 186L1291 217" fill="none" stroke="${c.accent}" stroke-width="1.5"/>
<circle cx="1291" cy="171" r="11" fill="${c.tint}"/>
<path data-name="icon-check" transform="translate(1283.5 163.5) scale(0.625)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.accent}" stroke-width="2.3"/>
<text x="1318" y="175.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">初筛候选</text>
<text x="1572" y="175.537" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">00:06</text>
<path d="M1291 247L1291 278" fill="none" stroke="${c.accent}" stroke-width="1.5"/>
<circle cx="1291" cy="232" r="11" fill="${c.tint}"/>
<path data-name="icon-check" transform="translate(1283.5 224.5) scale(0.625)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.accent}" stroke-width="2.3"/>
<text x="1318" y="236.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">全局搜索</text>
<text x="1572" y="236.537" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">01:19</text>
<path d="M1291 308L1291 339" fill="none" stroke="${c.accent}" stroke-width="1.5"/>
<circle cx="1291" cy="293" r="11" fill="${c.tint}"/>
<path data-name="icon-check" transform="translate(1283.5 285.5) scale(0.625)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.accent}" stroke-width="2.3"/>
<text x="1318" y="297.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">密度精修</text>
<text x="1572" y="297.537" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">00:24</text>
<rect x="1265" y="328" width="320" height="52" rx="8" fill="${c.tint}"/>
<path d="M1291 369L1291 400" fill="none" stroke="${c.edge}" stroke-width="1.5"/>
<circle cx="1291" cy="354" r="10" fill="none" stroke="${c.accent}" stroke-width="1.6"/>
<circle cx="1291" cy="354" r="5" fill="${c.accent}"/>
<text x="1318" y="358.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.accent}">粗糙度与仪器精修</text>
<text x="1572" y="358.537" text-anchor="end" font-size="13" font-weight="500" fill="${c.accent}">进行中</text>
<path d="M1291 430L1291 461" fill="none" stroke="${c.edge}" stroke-width="1.5"/>
<circle cx="1291" cy="415" r="10" fill="none" stroke="${c.edge}" stroke-width="1.6"/>
<text x="1318" y="419.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">最终种子搜索</text>
<text x="1572" y="419.537" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">等待</text>
<path d="M1291 491L1291 522" fill="none" stroke="${c.edge}" stroke-width="1.5"/>
<circle cx="1291" cy="476" r="10" fill="none" stroke="${c.edge}" stroke-width="1.6"/>
<text x="1318" y="480.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">基态复核</text>
<text x="1572" y="480.537" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">等待</text>
<path d="M1291 552L1291 583" fill="none" stroke="${c.edge}" stroke-width="1.5"/>
<circle cx="1291" cy="537" r="10" fill="none" stroke="${c.edge}" stroke-width="1.6"/>
<text x="1318" y="541.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">自助抽样</text>
<text x="1572" y="541.537" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">等待</text>
<path d="M1291 613L1291 644" fill="none" stroke="${c.edge}" stroke-width="1.5"/>
<circle cx="1291" cy="598" r="10" fill="none" stroke="${c.edge}" stroke-width="1.6"/>
<text x="1318" y="602.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">轮廓分析</text>
<text x="1572" y="602.537" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">等待</text>
<circle cx="1291" cy="659" r="10" fill="none" stroke="${c.edge}" stroke-width="1.6"/>
<text x="1318" y="663.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">汇总与判定</text>
<text x="1572" y="663.537" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">等待</text>
<path d="M1250 714L1600 714" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="1273" y="758.584" text-anchor="start" font-size="16" font-weight="600" fill="${c.ink}">运行设置</text>
<text x="1273" y="794.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">拟合方式</text>
<text x="1576" y="794.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">独立拟合</text>
<text x="1273" y="829.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">噪声模型</text>
<text x="1576" y="829.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">稳健对数</text>
<text x="1273" y="868.537" text-anchor="start" font-size="13" font-weight="450" fill="${c.mute}">停止后可从检查点继续计算。</text>
<rect x="1273" y="898" width="304" height="41" rx="8" fill="none" stroke="${c.danger}" stroke-width="1"/>
<path data-name="icon-stop" transform="translate(1337 910) scale(0.667)" d="M5 5h14v14H5z" fill="none" stroke="${c.danger}" stroke-width="1.85"/>
<text x="1432" y="923.235" text-anchor="middle" font-size="15" font-weight="550" fill="${c.danger}">停止并保留进度</text>
`;

// 参数相关矩阵
sheets["correlation"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-5}}
${c.dark ? `` : `<rect x="273" y="90" width="958" height="860" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="860" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="860" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="300" y="131.631" text-anchor="start" font-size="19" font-weight="630" fill="${c.ink}">不确定度分析</text>
<rect x="455" y="113.5" width="84" height="23" rx="11.5" fill="${c.tint}"/>
<text x="497" y="129.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">候选解 01</text>
<g data-name="tabs">
<rect x="752" y="109" width="453" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="755" y="112" width="111.75" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="810.875" y="129.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">相关矩阵</text>
<text x="922.625" y="129.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">参数剖面</text>
<text x="1034.375" y="129.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">SLD 可信带</text>
<text x="1146.125" y="129.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">MCMC 后验</text>
</g>
<path d="M274 160L1230 160" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="301" y="205.933" text-anchor="start" font-size="17" font-weight="600" fill="${c.ink}">参数相关矩阵</text>
<text x="1204" y="204.537" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">协方差估计    /    示意数据</text>
<text x="435" y="319.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">Mo 厚度</text>
<text x="494" y="258.188" text-anchor="middle" font-size="12" font-weight="500" fill="${c.body}">Mo 厚度</text>
<rect x="458" y="279" width="72" height="72" rx="6" fill="${c.accent}"/>
<text x="494" y="319.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.base}">1</text>
<rect x="534" y="279" width="72" height="72" rx="6" fill="${c.dark ? `#db8f6e` : `#bb6847`}"/>
<text x="570" y="319.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.base}">-0.89</text>
<rect x="610" y="279" width="72" height="72" rx="6" fill="${c.dark ? `#2d6166` : `#add3d2`}"/>
<text x="646" y="319.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.30</text>
<rect x="686" y="279" width="72" height="72" rx="6" fill="${c.dark ? `#b57b64` : `#c7856b`}"/>
<text x="722" y="319.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.base}">-0.71</text>
<rect x="762" y="279" width="72" height="72" rx="6" fill="${c.dark ? `#30696d` : `#a1cdcc`}"/>
<text x="798" y="319.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.34</text>
<rect x="838" y="279" width="72" height="72" rx="6" fill="${c.dark ? `#1f3644` : `#e7f1f2`}"/>
<text x="874" y="319.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.06</text>
<rect x="914" y="279" width="72" height="72" rx="6" fill="${c.soft}"/>
<text x="950" y="319.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.00</text>
<rect x="990" y="279" width="72" height="72" rx="6" fill="${c.dark ? `#398784` : `#78b8b5`}"/>
<text x="1026" y="319.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.dark ? `#162330` : `#132c3c`}">0.51</text>
<text x="435" y="395.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">Mo 密度</text>
<text x="570" y="258.188" text-anchor="middle" font-size="12" font-weight="500" fill="${c.body}">Mo 密度</text>
<rect x="458" y="355" width="72" height="72" rx="6" fill="${c.dark ? `#db8f6e` : `#bb6847`}"/>
<text x="494" y="395.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.base}">-0.89</text>
<rect x="534" y="355" width="72" height="72" rx="6" fill="${c.accent}"/>
<text x="570" y="395.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.base}">1</text>
<rect x="610" y="355" width="72" height="72" rx="6" fill="${c.dark ? `#715852` : `#dbb8ab`}"/>
<text x="646" y="395.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">-0.39</text>
<rect x="686" y="355" width="72" height="72" rx="6" fill="${c.dark ? `#48b3a7` : `#3d9a94`}"/>
<text x="722" y="395.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.base}">0.75</text>
<rect x="762" y="355" width="72" height="72" rx="6" fill="${c.dark ? `#705852` : `#dcb8ab`}"/>
<text x="798" y="395.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">-0.39</text>
<rect x="838" y="355" width="72" height="72" rx="6" fill="${c.dark ? `#223e4b` : `#dcebec`}"/>
<text x="874" y="395.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.10</text>
<rect x="914" y="355" width="72" height="72" rx="6" fill="${c.dark ? `#3e3e45` : `#ebdeda`}"/>
<text x="950" y="395.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">-0.16</text>
<rect x="990" y="355" width="72" height="72" rx="6" fill="${c.dark ? `#715852` : `#dbb8ab`}"/>
<text x="1026" y="395.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">-0.39</text>
<text x="435" y="471.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">Mo 粗糙度</text>
<text x="646" y="258.188" text-anchor="middle" font-size="12" font-weight="500" fill="${c.body}">Mo 粗糙度</text>
<rect x="458" y="431" width="72" height="72" rx="6" fill="${c.dark ? `#2d6166` : `#add3d2`}"/>
<text x="494" y="471.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.30</text>
<rect x="534" y="431" width="72" height="72" rx="6" fill="${c.dark ? `#715852` : `#dbb8ab`}"/>
<text x="570" y="471.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">-0.39</text>
<rect x="610" y="431" width="72" height="72" rx="6" fill="${c.accent}"/>
<text x="646" y="471.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.base}">1</text>
<rect x="686" y="431" width="72" height="72" rx="6" fill="${c.dark ? `#ab7661` : `#ca8c74`}"/>
<text x="722" y="471.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.dark ? `#162330` : `#132c3c`}">-0.66</text>
<rect x="762" y="431" width="72" height="72" rx="6" fill="${c.dark ? `#46ada3` : `#449e98`}"/>
<text x="798" y="471.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.base}">0.72</text>
<rect x="838" y="431" width="72" height="72" rx="6" fill="${c.dark ? `#9c6f5d` : `#ce9782`}"/>
<text x="874" y="471.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.dark ? `#162330` : `#132c3c`}">-0.59</text>
<rect x="914" y="431" width="72" height="72" rx="6" fill="${c.dark ? `#3d938e` : `#68b0ac`}"/>
<text x="950" y="471.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.dark ? `#162330` : `#132c3c`}">0.58</text>
<rect x="990" y="431" width="72" height="72" rx="6" fill="${c.dark ? `#203745` : `#e6f0f2`}"/>
<text x="1026" y="471.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.06</text>
<text x="435" y="547.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">Si 厚度</text>
<text x="722" y="258.188" text-anchor="middle" font-size="12" font-weight="500" fill="${c.body}">Si 厚度</text>
<rect x="458" y="507" width="72" height="72" rx="6" fill="${c.dark ? `#b57b64` : `#c7856b`}"/>
<text x="494" y="547.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.base}">-0.71</text>
<rect x="534" y="507" width="72" height="72" rx="6" fill="${c.dark ? `#48b3a7` : `#3d9a94`}"/>
<text x="570" y="547.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.base}">0.75</text>
<rect x="610" y="507" width="72" height="72" rx="6" fill="${c.dark ? `#ab7661` : `#ca8c74`}"/>
<text x="646" y="547.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.dark ? `#162330` : `#132c3c`}">-0.66</text>
<rect x="686" y="507" width="72" height="72" rx="6" fill="${c.accent}"/>
<text x="722" y="547.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.base}">1</text>
<rect x="762" y="507" width="72" height="72" rx="6" fill="${c.dark ? `#bf8166` : `#c47d61`}"/>
<text x="798" y="547.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.base}">-0.76</text>
<rect x="838" y="507" width="72" height="72" rx="6" fill="${c.dark ? `#2e6469` : `#a8d1d0`}"/>
<text x="874" y="547.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.31</text>
<rect x="914" y="507" width="72" height="72" rx="6" fill="${c.dark ? `#574b4b` : `#e3cbc3`}"/>
<text x="950" y="547.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">-0.27</text>
<rect x="990" y="507" width="72" height="72" rx="6" fill="${c.dark ? `#604f4e` : `#e0c4ba`}"/>
<text x="1026" y="547.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">-0.32</text>
<text x="435" y="623.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">Si 密度</text>
<text x="798" y="258.188" text-anchor="middle" font-size="12" font-weight="500" fill="${c.body}">Si 密度</text>
<rect x="458" y="583" width="72" height="72" rx="6" fill="${c.dark ? `#30696d` : `#a1cdcc`}"/>
<text x="494" y="623.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.34</text>
<rect x="534" y="583" width="72" height="72" rx="6" fill="${c.dark ? `#705852` : `#dcb8ab`}"/>
<text x="570" y="623.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">-0.39</text>
<rect x="610" y="583" width="72" height="72" rx="6" fill="${c.dark ? `#46ada3` : `#449e98`}"/>
<text x="646" y="623.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.base}">0.72</text>
<rect x="686" y="583" width="72" height="72" rx="6" fill="${c.dark ? `#bf8166` : `#c47d61`}"/>
<text x="722" y="623.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.base}">-0.76</text>
<rect x="762" y="583" width="72" height="72" rx="6" fill="${c.accent}"/>
<text x="798" y="623.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.base}">1</text>
<rect x="838" y="583" width="72" height="72" rx="6" fill="${c.dark ? `#6b5550` : `#ddbcb0`}"/>
<text x="874" y="623.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">-0.37</text>
<rect x="914" y="583" width="72" height="72" rx="6" fill="${c.dark ? `#2a585f` : `#b9d9d9`}"/>
<text x="950" y="623.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.25</text>
<rect x="990" y="583" width="72" height="72" rx="6" fill="${c.dark ? `#29535b` : `#bfdddc`}"/>
<text x="1026" y="623.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.22</text>
<text x="435" y="699.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">Si 粗糙度</text>
<text x="874" y="258.188" text-anchor="middle" font-size="12" font-weight="500" fill="${c.body}">Si 粗糙度</text>
<rect x="458" y="659" width="72" height="72" rx="6" fill="${c.dark ? `#1f3644` : `#e7f1f2`}"/>
<text x="494" y="699.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.06</text>
<rect x="534" y="659" width="72" height="72" rx="6" fill="${c.dark ? `#223e4b` : `#dcebec`}"/>
<text x="570" y="699.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.10</text>
<rect x="610" y="659" width="72" height="72" rx="6" fill="${c.dark ? `#9c6f5d` : `#ce9782`}"/>
<text x="646" y="699.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.dark ? `#162330` : `#132c3c`}">-0.59</text>
<rect x="686" y="659" width="72" height="72" rx="6" fill="${c.dark ? `#2e6469` : `#a8d1d0`}"/>
<text x="722" y="699.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.31</text>
<rect x="762" y="659" width="72" height="72" rx="6" fill="${c.dark ? `#6b5550` : `#ddbcb0`}"/>
<text x="798" y="699.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">-0.37</text>
<rect x="838" y="659" width="72" height="72" rx="6" fill="${c.accent}"/>
<text x="874" y="699.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.base}">1</text>
<rect x="914" y="659" width="72" height="72" rx="6" fill="${c.dark ? `#d38b6c` : `#be6e4e`}"/>
<text x="950" y="699.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.base}">-0.85</text>
<rect x="990" y="659" width="72" height="72" rx="6" fill="${c.dark ? `#3e948f` : `#67afac`}"/>
<text x="1026" y="699.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.dark ? `#162330` : `#132c3c`}">0.58</text>
<text x="435" y="775.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">仪器分辨率</text>
<text x="950" y="258.188" text-anchor="middle" font-size="12" font-weight="500" fill="${c.body}">仪器分辨率</text>
<rect x="458" y="735" width="72" height="72" rx="6" fill="${c.soft}"/>
<text x="494" y="775.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.00</text>
<rect x="534" y="735" width="72" height="72" rx="6" fill="${c.dark ? `#3e3e45` : `#ebdeda`}"/>
<text x="570" y="775.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">-0.16</text>
<rect x="610" y="735" width="72" height="72" rx="6" fill="${c.dark ? `#3d938e` : `#68b0ac`}"/>
<text x="646" y="775.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.dark ? `#162330` : `#132c3c`}">0.58</text>
<rect x="686" y="735" width="72" height="72" rx="6" fill="${c.dark ? `#574b4b` : `#e3cbc3`}"/>
<text x="722" y="775.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">-0.27</text>
<rect x="762" y="735" width="72" height="72" rx="6" fill="${c.dark ? `#2a585f` : `#b9d9d9`}"/>
<text x="798" y="775.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.25</text>
<rect x="838" y="735" width="72" height="72" rx="6" fill="${c.dark ? `#d38b6c` : `#be6e4e`}"/>
<text x="874" y="775.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.base}">-0.85</text>
<rect x="914" y="735" width="72" height="72" rx="6" fill="${c.accent}"/>
<text x="950" y="775.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.base}">1</text>
<rect x="990" y="735" width="72" height="72" rx="6" fill="${c.dark ? `#8c6659` : `#d3a391`}"/>
<text x="1026" y="775.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.dark ? `#162330` : `#132c3c`}">-0.52</text>
<text x="435" y="851.886" text-anchor="end" font-size="14" font-weight="500" fill="${c.body}">强度标度</text>
<text x="1026" y="258.188" text-anchor="middle" font-size="12" font-weight="500" fill="${c.body}">强度标度</text>
<rect x="458" y="811" width="72" height="72" rx="6" fill="${c.dark ? `#398784` : `#78b8b5`}"/>
<text x="494" y="851.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.dark ? `#162330` : `#132c3c`}">0.51</text>
<rect x="534" y="811" width="72" height="72" rx="6" fill="${c.dark ? `#715852` : `#dbb8ab`}"/>
<text x="570" y="851.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">-0.39</text>
<rect x="610" y="811" width="72" height="72" rx="6" fill="${c.dark ? `#203745` : `#e6f0f2`}"/>
<text x="646" y="851.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.06</text>
<rect x="686" y="811" width="72" height="72" rx="6" fill="${c.dark ? `#604f4e` : `#e0c4ba`}"/>
<text x="722" y="851.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">-0.32</text>
<rect x="762" y="811" width="72" height="72" rx="6" fill="${c.dark ? `#29535b` : `#bfdddc`}"/>
<text x="798" y="851.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.22</text>
<rect x="838" y="811" width="72" height="72" rx="6" fill="${c.dark ? `#3e948f` : `#67afac`}"/>
<text x="874" y="851.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.dark ? `#162330` : `#132c3c`}">0.58</text>
<rect x="914" y="811" width="72" height="72" rx="6" fill="${c.dark ? `#8c6659` : `#d3a391`}"/>
<text x="950" y="851.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.dark ? `#162330` : `#132c3c`}">-0.52</text>
<rect x="990" y="811" width="72" height="72" rx="6" fill="${c.accent}"/>
<text x="1026" y="851.886" text-anchor="middle" font-size="14" font-weight="550" font-family="Menlo, Consolas, monospace" fill="${c.base}">1</text>
<rect x="531" y="278" width="78" height="74" rx="8" fill="none" stroke="${c.ink}" stroke-width="2.3"/>
<defs><linearGradient id="xf-correlation-3" gradientUnits="userSpaceOnUse" x1="1120" x2="1120" y1="281" y2="881">
<stop offset="0" stop-color="${c.accent}"/>
<stop offset="0.5" stop-color="${c.soft}"/>
<stop offset="1" stop-color="${c.dark ? `#f49c74` : `#b45530`}"/>
</linearGradient></defs>
<rect x="1120" y="281" width="13" height="600" rx="5" fill="url(#xf-correlation-3)"/>
<text x="1146" y="290.188" text-anchor="start" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">+1.0</text>
<text x="1146" y="437.188" text-anchor="start" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">+0.5</text>
<text x="1146" y="584.188" text-anchor="start" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">0</text>
<text x="1146" y="731.188" text-anchor="start" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">−0.5</text>
<text x="1146" y="878.188" text-anchor="start" font-size="12" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.mute}">−1.0</text>
<text x="301" y="922.537" text-anchor="start" font-size="13" font-weight="450" fill="${c.mute}">矩阵数值为相关系数 r，颜色表示方向和强度。</text>
<text x="1273" y="112.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">相关性诊断</text>
${c.dark ? `<rect x="1273" y="144" width="304" height="137" rx="10" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="1273" y="144" width="304" height="137" rx="10" fill="#a15312" fill-opacity="0.079"/>`}
<text x="1291" y="182.584" text-anchor="start" font-size="16" font-weight="600" fill="${c.warn}">Mo 厚度  ×  Mo 密度</text>
<text x="1291" y="219.98" text-anchor="start" font-size="20" font-weight="600" font-family="Menlo, Consolas, monospace" fill="${c.warn}">r = -0.89</text>
<text x="1291" y="257.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">两项参数存在较强负相关。</text>
<text x="1273" y="331.235" text-anchor="start" font-size="15" font-weight="580" fill="${c.ink}">相关性较强的参数对</text>
<text x="1273" y="379.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.body}">Mo 厚度  /  Mo 密度</text>
<text x="1576" y="379.886" text-anchor="end" font-size="14" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.ink}">-0.89</text>
<rect x="1273" y="393" width="304" height="5" rx="2.5" fill="${c.stroke}"/>
<rect x="1273" y="393" width="269.259" height="5" rx="2.5" fill="${c.dark ? `#db8f6e` : `#bb6847`}"/>
<text x="1273" y="443.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.body}">Si 粗糙度  /  仪器分辨率</text>
<text x="1576" y="443.886" text-anchor="end" font-size="14" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.ink}">-0.85</text>
<rect x="1273" y="457" width="304" height="5" rx="2.5" fill="${c.stroke}"/>
<rect x="1273" y="457" width="258.157" height="5" rx="2.5" fill="${c.dark ? `#d38b6c` : `#be6e4e`}"/>
<text x="1273" y="507.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.body}">Si 厚度  /  Si 密度</text>
<text x="1576" y="507.886" text-anchor="end" font-size="14" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.ink}">-0.76</text>
<rect x="1273" y="521" width="304" height="5" rx="2.5" fill="${c.stroke}"/>
<rect x="1273" y="521" width="229.691" height="5" rx="2.5" fill="${c.dark ? `#bf8166` : `#c47d61`}"/>
<text x="1273" y="571.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.body}">Mo 密度  /  Si 厚度</text>
<text x="1576" y="571.886" text-anchor="end" font-size="14" font-weight="500" font-family="Menlo, Consolas, monospace" fill="${c.ink}">0.75</text>
<rect x="1273" y="585" width="304" height="5" rx="2.5" fill="${c.stroke}"/>
<rect x="1273" y="585" width="228.564" height="5" rx="2.5" fill="${c.dark ? `#48b3a7` : `#3d9a94`}"/>
<path d="M1250 648L1600 648" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="1273" y="693.584" text-anchor="start" font-size="16" font-weight="600" fill="${c.ink}">检查参数耦合</text>
<text x="1273" y="733.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">结合轮廓似然或后验分布，判断厚度</text>
<text x="1273" y="759.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">和密度能否分别确定。</text>
<g data-name="btn · 查看轮廓似然">
<rect x="1273" y="844" width="304" height="40" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-curve" transform="translate(1369.5 855.5) scale(0.708)" d="M3 3v17h18M6 7c2-3 3 9 6 4s3 5 6 4l3-3" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1437" y="868.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">查看轮廓似然</text>
</g>
<g data-name="btn · 运行 MCMC">
<rect x="1273" y="900" width="304" height="40" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-play" transform="translate(1373.023 911.5) scale(0.708)" d="M6 4l13 8-13 8z" fill="${c.primary}" stroke="${c.primary}" stroke-width="2"/>
<text x="1437" y="924.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">运行 MCMC</text>
</g>
`;

// 导入预览
sheets["import"] = c => `
<g data-layer="backdrop">
{{start}}
</g>
<g data-layer="scrim">
<rect x="0" y="0" width="1600" height="1000" fill="#071b2d" fill-opacity="0.42"/>
</g>
<g data-layer="dialog">
<rect x="293" y="115.3" width="1014" height="782.2" rx="32" fill="#000e20" fill-opacity="0.005"/>
<rect x="294" y="115.85" width="1012" height="780.9" rx="31" fill="#000e20" fill-opacity="0.005"/>
<rect x="295" y="116.4" width="1010" height="779.6" rx="30" fill="#000e20" fill-opacity="0.005"/>
<rect x="296" y="116.95" width="1008" height="778.3" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="297" y="117.5" width="1006" height="777" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="298" y="118.05" width="1004" height="775.7" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="299" y="118.6" width="1002" height="774.4" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="300" y="119.15" width="1000" height="773.1" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="301" y="119.7" width="998" height="771.8" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="302" y="120.25" width="996" height="770.5" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="303" y="120.8" width="994" height="769.2" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="304" y="121.35" width="992" height="767.9" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="305" y="121.9" width="990" height="766.6" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="306" y="122.45" width="988" height="765.3" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="307" y="118" width="986" height="764" rx="18" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="343" y="168.678" text-anchor="start" font-size="22" font-weight="630" fill="${c.ink}">导入测量数据</text>
<path data-name="icon-x" transform="translate(1238.5 150.5) scale(0.875)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M307 202L1293 202" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="343" y="248.933" text-anchor="start" font-size="17" font-weight="600" fill="${c.ink}">文件预览</text>
<rect x="439" y="231.5" width="91" height="23" rx="11.5" fill="${c.tint}"/>
<text x="484.5" y="247.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">2 个文件</text>
<g data-name="btn · 列映射">
<rect x="1130" y="225" width="126" height="35" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-setting" transform="translate(1158.5 234) scale(0.708)" d="M3 7h5M12 7h9M3 17h10M17 17h4 M12 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0M17 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1205" y="247.386" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">列映射</text>
</g>
<rect x="343" y="278" width="913" height="148" rx="9" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="344" y="279" width="911" height="39" rx="8" fill="${c.soft}"/>
<text x="390" y="303.537" text-anchor="start" font-size="13" font-weight="550" fill="${c.mute}">文件名</text>
<text x="638" y="303.537" text-anchor="start" font-size="13" font-weight="550" fill="${c.mute}">数据点</text>
<text x="759" y="303.537" text-anchor="start" font-size="13" font-weight="550" fill="${c.mute}">角度范围  2θ</text>
<text x="945" y="303.537" text-anchor="start" font-size="13" font-weight="550" fill="${c.mute}">强度列</text>
<text x="1120" y="303.537" text-anchor="start" font-size="13" font-weight="550" fill="${c.mute}">状态</text>
<g data-name="check">
<rect x="359" y="291" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(360 292) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
<path d="M344 318L1255 318" fill="none" stroke="${c.grid}" stroke-width="1"/>
<g data-name="check">
<rect x="359" y="338" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(360 339) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
<text x="390" y="349.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">mo-si-periodic.xy</text>
<text x="638" y="349.886" text-anchor="start" font-size="14" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.body}">1,800</text>
<text x="759" y="349.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">0.08° – 12.00°</text>
<text x="945" y="349.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">第 2 列</text>
<path data-name="icon-ok" transform="translate(1119.5 336.5) scale(0.708)" d="M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M8 12l3 3 5-6" fill="none" stroke="${c.green}" stroke-width="1.85"/>
<text x="1146" y="349.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.green}">可导入</text>
<path d="M344 372L1255 372" fill="none" stroke="${c.grid}" stroke-width="1"/>
<g data-name="check">
<rect x="359" y="392" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(360 393) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
<text x="390" y="403.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">single-layer.xy</text>
<text x="638" y="403.886" text-anchor="start" font-size="14" font-weight="450" font-family="Menlo, Consolas, monospace" fill="${c.body}">1,200</text>
<text x="759" y="403.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">0.08° – 8.00°</text>
<text x="945" y="403.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">第 2 列</text>
<path data-name="icon-ok" transform="translate(1119.5 390.5) scale(0.708)" d="M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M8 12l3 3 5-6" fill="none" stroke="${c.green}" stroke-width="1.85"/>
<text x="1146" y="403.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.green}">可导入</text>
<text x="343" y="479.933" text-anchor="start" font-size="17" font-weight="600" fill="${c.ink}">测量条件</text>
<text x="343" y="520.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">角度约定</text>
<g data-name="field">
<rect x="343" y="533" width="447" height="36" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="355" y="555.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.ink}">散射角 2θ</text>
<path data-name="icon-chev" transform="translate(765.5 543.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<text x="809" y="520.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">光束类型</text>
<g data-name="field">
<rect x="809" y="533" width="447" height="36" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="821" y="555.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.ink}">单色 X 射线</text>
<path data-name="icon-chev" transform="translate(1231.5 543.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<text x="343" y="608.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">波长 λ</text>
<g data-name="field">
<rect x="343" y="621" width="447" height="36" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="355" y="643.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.ink}">1.5406</text>
<text x="779" y="643.537" text-anchor="end" font-size="13" font-weight="450" fill="${c.mute}">Å</text>
</g>
<text x="809" y="608.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">噪声模型</text>
<g data-name="field">
<rect x="809" y="621" width="447" height="36" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="821" y="643.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.ink}">稳健对数（探索）</text>
<path data-name="icon-chev" transform="translate(1231.5 631.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<path data-name="icon-right" transform="translate(344.5 691.5) scale(0.708)" d="m9 6 6 6-6 6" fill="none" stroke="${c.mute}" stroke-width="1.85"/>
<text x="373" y="705.235" text-anchor="start" font-size="15" font-weight="550" fill="${c.body}">仪器与分辨率设置</text>
<rect x="343" y="738" width="913" height="48" rx="7" fill="${c.soft}"/>
<path data-name="icon-info" transform="translate(355.5 753.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.mute}" stroke-width="1.85"/>
<text x="382" y="766.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.mute}">导入后可检查膜层顺序、初值和界限，再启动拟合。</text>
<path d="M307 810L1293 810" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="343" y="849.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.mute}">已选 2 个文件，共 3,000 个数据点</text>
<g data-name="btn · 取消">
<rect x="985" y="825" width="92" height="40" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1031" y="849.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
<g data-name="btn · 确认导入 (2)">
<rect x="1090" y="825" width="166" height="40" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-up" transform="translate(1121.773 836.5) scale(0.708)" d="M12 16V3M6 9l6-6 6 6M3 15v4q0 2 2 2h14q2 0 2-2v-4" fill="none" stroke="${c.primary}" stroke-width="2"/>
<text x="1185" y="849.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">确认导入 (2)</text>
</g>
</g>
`;

// 导出选项与区间证据
sheets["export-with"] = c => `
<g data-layer="backdrop">
{{results}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="297" y="113.3" width="1006" height="786.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="298" y="113.85" width="1004" height="784.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="299" y="114.4" width="1002" height="783.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="300" y="114.95" width="1000" height="782.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="301" y="115.5" width="998" height="781" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="302" y="116.05" width="996" height="779.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="303" y="116.6" width="994" height="778.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="304" y="117.15" width="992" height="777.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="305" y="117.7" width="990" height="775.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="306" y="118.25" width="988" height="774.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="307" y="118.8" width="986" height="773.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="308" y="119.35" width="984" height="771.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="309" y="119.9" width="982" height="770.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="310" y="120.45" width="980" height="769.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="311" y="116" width="978" height="768" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(343 116)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-down" transform="translate(10.5 36.5) scale(0.958)" d="M12 3v12m-5-5 5 5 5-5M3 15v4q0 2 2 2h14q2 0 2-2v-4" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">导出拟合结果</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">mo-si-periodic   /   已采用候选 01</text>
<path data-name="icon-x" transform="translate(885 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L946 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 692L946 692" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 选择导出目录">
<g data-name="btn · 选择导出目录">
<rect x="790" y="711" width="124" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="852" y="734.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">选择导出目录</text>
</g>
</g>
<g data-name="action · 取消">
<g data-name="btn · 取消">
<rect x="687" y="711" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="732.5" y="734.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
</g>
<text x="0" y="734.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">带锁内容随结果一同发布</text>
<text x="0" y="138.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">导出内容</text>
<text x="449" y="138.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">清单预览</text>
<text x="753" y="137.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">export_manifest.json</text>
<g data-name="check">
<rect x="3" y="184" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(4 185) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
<text x="33" y="196.235" text-anchor="start" font-size="15" font-weight="510" fill="${c.body}">Excel 参数表与数据</text>
<path data-name="icon-lock" transform="translate(376 183) scale(0.667)" d="M6 10h12v11H6zM8 10V7a4 4 0 0 1 8 0v3M12 14v3" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<g data-name="check">
<rect x="3" y="237" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(4 238) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
<text x="33" y="249.235" text-anchor="start" font-size="15" font-weight="510" fill="${c.body}">参数表与 16–84% 区间</text>
<path data-name="icon-lock" transform="translate(376 236) scale(0.667)" d="M6 10h12v11H6zM8 10V7a4 4 0 0 1 8 0v3M12 14v3" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<g data-name="check">
<rect x="3" y="290" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(4 291) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
<text x="33" y="302.235" text-anchor="start" font-size="15" font-weight="510" fill="${c.body}">反射率图、加权残差与 SLD 图 PNG</text>
<path data-name="icon-lock" transform="translate(376 289) scale(0.667)" d="M6 10h12v11H6zM8 10V7a4 4 0 0 1 8 0v3M12 14v3" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<g data-name="check">
<rect x="3" y="343" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(4 344) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
<text x="33" y="355.235" text-anchor="start" font-size="15" font-weight="510" fill="${c.body}">拟合记录和导出清单</text>
<path data-name="icon-lock" transform="translate(376 342) scale(0.667)" d="M6 10h12v11H6zM8 10V7a4 4 0 0 1 8 0v3M12 14v3" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<g data-name="check">
<rect x="3" y="450" width="14" height="14" rx="3.5" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
</g>
<text x="33" y="462.235" text-anchor="start" font-size="15" font-weight="510" fill="${c.body}">ORSO 反射率文件  .ort</text>
<g data-name="check">
<rect x="3" y="503" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(4 504) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
<text x="33" y="515.235" text-anchor="start" font-size="15" font-weight="510" fill="${c.body}">参数表  .csv</text>
<g data-name="check">
<rect x="3" y="556" width="14" height="14" rx="3.5" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
</g>
<text x="33" y="568.235" text-anchor="start" font-size="15" font-weight="510" fill="${c.body}">SLD 深度剖面  .svg</text>
<path d="M0 383L396 383" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="0" y="418.886" text-anchor="start" font-size="14" font-weight="570" fill="${c.mute}">可选格式</text>
<rect x="446" y="167" width="468" height="405" rx="10" fill="#102638"/>
<text x="480" y="194.537" text-anchor="end" font-size="13" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#94adbf">1</text>
<text x="508" y="195.235" text-anchor="start" font-size="15" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#8aebd7">{</text>
<text x="480" y="221.537" text-anchor="end" font-size="13" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#94adbf">2</text>
<text x="508" y="222.235" text-anchor="start" font-size="15" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#a8ddff">  "app": "xrr-fitter",</text>
<text x="480" y="248.537" text-anchor="end" font-size="13" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#94adbf">3</text>
<text x="508" y="249.235" text-anchor="start" font-size="15" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#a8ddff">  "master_seed": 2301,</text>
<text x="480" y="275.537" text-anchor="end" font-size="13" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#94adbf">4</text>
<text x="508" y="276.235" text-anchor="start" font-size="15" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#a8ddff">  "datasets": 1,</text>
<text x="480" y="302.537" text-anchor="end" font-size="13" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#94adbf">5</text>
<text x="508" y="303.235" text-anchor="start" font-size="15" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#a8ddff">  "mode": "independent",</text>
<text x="480" y="329.537" text-anchor="end" font-size="13" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#94adbf">6</text>
<text x="508" y="330.235" text-anchor="start" font-size="15" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#a8ddff">  "formats": [</text>
<text x="480" y="356.537" text-anchor="end" font-size="13" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#94adbf">7</text>
<text x="508" y="357.235" text-anchor="start" font-size="15" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#8aebd7">    "xlsx",</text>
<text x="480" y="383.537" text-anchor="end" font-size="13" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#94adbf">8</text>
<text x="508" y="384.235" text-anchor="start" font-size="15" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#8aebd7">    "json",</text>
<text x="480" y="410.537" text-anchor="end" font-size="13" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#94adbf">9</text>
<text x="508" y="411.235" text-anchor="start" font-size="15" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#8aebd7">    "png",</text>
<text x="480" y="437.537" text-anchor="end" font-size="13" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#94adbf">10</text>
<text x="508" y="438.235" text-anchor="start" font-size="15" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#8aebd7">    "csv"</text>
<text x="480" y="464.537" text-anchor="end" font-size="13" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#94adbf">11</text>
<text x="508" y="465.235" text-anchor="start" font-size="15" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#8aebd7">  ]</text>
<text x="480" y="491.537" text-anchor="end" font-size="13" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#94adbf">12</text>
<text x="508" y="492.235" text-anchor="start" font-size="15" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#8aebd7">}</text>
<g data-name="info">
${c.dark ? `<rect x="0" y="610" width="914" height="50" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="0" y="610" width="914" height="50" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 622.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="39" y="639.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">导出仅使用项目正式采用的候选解。将新建运行目录并保留历史导出。</text>
</g>
</g>
</g>
`;
