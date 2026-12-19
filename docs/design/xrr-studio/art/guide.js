// 启动与引导

// 冷启动
sheets["loading"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
${c.dark ? `<defs><linearGradient id="xf-loading-1" gradientUnits="userSpaceOnUse" x1="0" x2="1520" y1="0" y2="930">` : `<defs><linearGradient id="xf-loading-1" gradientUnits="userSpaceOnUse" x1="0" x2="1500" y1="0" y2="970">`}
<stop offset="0" stop-color="${c.dark ? `#0a2132` : `#eefafa`}"/>
${c.dark ? `<stop offset="0.5" stop-color="#103846"/>` : ``}
<stop offset="1" stop-color="${c.dark ? `#0a192c` : `#e8f0f6`}"/>
</linearGradient></defs>
<rect x="0" y="0" width="1600" height="1000" fill="url(#xf-loading-1)"/>
<defs><radialGradient id="xf-loading-2"><stop offset="0" stop-color="#2aaeac" stop-opacity="0.16"/><stop offset="1" stop-color="#2aaeac" stop-opacity="0"/></radialGradient></defs>
<circle cx="823" cy="451" r="385" fill="url(#xf-loading-2)"/>
<g data-name="cube">
<g transform="translate(800 314)">
<g transform="scale(1.55 1.55)">
<defs><linearGradient id="xf-loading-3" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="56" y2="56">
<stop offset="0" stop-color="#657f96"/>
<stop offset="1" stop-color="#91a7b9"/>
</linearGradient></defs>
<polygon points="-80 56 0 81 0 95 -80 70" fill="url(#xf-loading-3)" stroke="#425d75" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-loading-4" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="56" y2="56">
<stop offset="0" stop-color="#425d75"/>
<stop offset="1" stop-color="#657f96"/>
</linearGradient></defs>
<polygon points="80 56 0 81 0 95 80 70" fill="url(#xf-loading-4)" stroke="#425d75" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-loading-5" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="40" y2="83">
<stop offset="0" stop-color="#acc0ce"/>
<stop offset="0.5" stop-color="#91a7b9"/>
<stop offset="1" stop-color="#acc0ce"/>
</linearGradient></defs>
<polygon points="0 31 80 56 0 81 -80 56" fill="url(#xf-loading-5)" stroke="#acc0ce" stroke-opacity="0.96" stroke-width="0.8"/>
<polyline points="-80 56 0 81 80 56" fill="none" stroke="#f0fffd" stroke-opacity="0.74" stroke-width="0.85"/>
<path d="M0 81L0 95" fill="none" stroke="#ffffff" stroke-opacity="0.38" stroke-width="0.8"/>
<defs><linearGradient id="xf-loading-6" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="42" y2="42">
<stop offset="0" stop-color="#679fc7"/>
<stop offset="1" stop-color="#87bad9"/>
</linearGradient></defs>
<polygon points="-80 42 0 67 0 75 -80 50" fill="url(#xf-loading-6)" stroke="#477aa6" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-loading-7" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="42" y2="42">
<stop offset="0" stop-color="#477aa6"/>
<stop offset="1" stop-color="#679fc7"/>
</linearGradient></defs>
<polygon points="80 42 0 67 0 75 80 50" fill="url(#xf-loading-7)" stroke="#477aa6" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-loading-8" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="26" y2="69">
<stop offset="0" stop-color="#c0ddf3"/>
<stop offset="0.5" stop-color="#87bad9"/>
<stop offset="1" stop-color="#c0ddf3"/>
</linearGradient></defs>
<polygon points="0 17 80 42 0 67 -80 42" fill="url(#xf-loading-8)" stroke="#c0ddf3" stroke-opacity="0.96" stroke-width="0.8"/>
<polyline points="-80 42 0 67 80 42" fill="none" stroke="#f0fffd" stroke-opacity="0.74" stroke-width="0.85"/>
<path d="M0 67L0 75" fill="none" stroke="#ffffff" stroke-opacity="0.38" stroke-width="0.8"/>
<defs><linearGradient id="xf-loading-9" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="28" y2="28">
<stop offset="0" stop-color="#168986"/>
<stop offset="1" stop-color="#21adab"/>
</linearGradient></defs>
<polygon points="-80 28 0 53 0 61 -80 36" fill="url(#xf-loading-9)" stroke="#076c76" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-loading-10" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="28" y2="28">
<stop offset="0" stop-color="#076c76"/>
<stop offset="1" stop-color="#168986"/>
</linearGradient></defs>
<polygon points="80 28 0 53 0 61 80 36" fill="url(#xf-loading-10)" stroke="#076c76" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-loading-11" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="12" y2="55">
<stop offset="0" stop-color="#7de2d2"/>
<stop offset="0.5" stop-color="#21adab"/>
<stop offset="1" stop-color="#7de2d2"/>
</linearGradient></defs>
<polygon points="0 3 80 28 0 53 -80 28" fill="url(#xf-loading-11)" stroke="#7de2d2" stroke-opacity="0.96" stroke-width="0.8"/>
<polyline points="-80 28 0 53 80 28" fill="none" stroke="#f0fffd" stroke-opacity="0.74" stroke-width="0.85"/>
<path d="M0 53L0 61" fill="none" stroke="#ffffff" stroke-opacity="0.38" stroke-width="0.8"/>
<defs><linearGradient id="xf-loading-12" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="14" y2="14">
<stop offset="0" stop-color="#679fc7"/>
<stop offset="1" stop-color="#87bad9"/>
</linearGradient></defs>
<polygon points="-80 14 0 39 0 47 -80 22" fill="url(#xf-loading-12)" stroke="#477aa6" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-loading-13" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="14" y2="14">
<stop offset="0" stop-color="#477aa6"/>
<stop offset="1" stop-color="#679fc7"/>
</linearGradient></defs>
<polygon points="80 14 0 39 0 47 80 22" fill="url(#xf-loading-13)" stroke="#477aa6" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-loading-14" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="-2" y2="41">
<stop offset="0" stop-color="#c0ddf3"/>
<stop offset="0.5" stop-color="#87bad9"/>
<stop offset="1" stop-color="#c0ddf3"/>
</linearGradient></defs>
<polygon points="0 -11 80 14 0 39 -80 14" fill="url(#xf-loading-14)" stroke="#c0ddf3" stroke-opacity="0.96" stroke-width="0.8"/>
<polyline points="-80 14 0 39 80 14" fill="none" stroke="#f0fffd" stroke-opacity="0.74" stroke-width="0.85"/>
<path d="M0 39L0 47" fill="none" stroke="#ffffff" stroke-opacity="0.38" stroke-width="0.8"/>
<defs><linearGradient id="xf-loading-15" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="0" y2="0">
<stop offset="0" stop-color="#168986"/>
<stop offset="1" stop-color="#21adab"/>
</linearGradient></defs>
<polygon points="-80 0 0 25 0 33 -80 8" fill="url(#xf-loading-15)" stroke="#076c76" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-loading-16" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="0" y2="0">
<stop offset="0" stop-color="#076c76"/>
<stop offset="1" stop-color="#168986"/>
</linearGradient></defs>
<polygon points="80 0 0 25 0 33 80 8" fill="url(#xf-loading-16)" stroke="#076c76" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-loading-17" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="-16" y2="27">
<stop offset="0" stop-color="#7de2d2"/>
<stop offset="0.5" stop-color="#21adab"/>
<stop offset="1" stop-color="#7de2d2"/>
</linearGradient></defs>
<polygon points="0 -25 80 0 0 25 -80 0" fill="url(#xf-loading-17)" stroke="#7de2d2" stroke-opacity="0.96" stroke-width="0.8"/>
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
<text x="800" y="534.356" text-anchor="middle" font-size="44" font-weight="670" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">XRR Fitter</text>
<text x="800" y="587.631" text-anchor="middle" font-size="19" font-weight="510" fill="${c.mute}">X 射线反射率分析</text>
<rect x="637" y="655" width="326" height="5" rx="3" fill="${c.edge}"/>
<rect x="713" y="655" width="114" height="5" rx="3" fill="${c.accent}"/>
<text x="800" y="708.886" text-anchor="middle" font-size="14" font-weight="480" fill="${c.mute}">正在加载分析工作区…</text>
`;

// 引导 01 · 导入
sheets["guide1"] = c => `
<g data-layer="backdrop">
{{start}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="281" y="142.3" width="1038" height="728.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="282" y="142.85" width="1036" height="726.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="283" y="143.4" width="1034" height="725.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="284" y="143.95" width="1032" height="724.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="285" y="144.5" width="1030" height="723" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="286" y="145.05" width="1028" height="721.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="287" y="145.6" width="1026" height="720.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="288" y="146.15" width="1024" height="719.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="289" y="146.7" width="1022" height="717.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="290" y="147.25" width="1020" height="716.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="291" y="147.8" width="1018" height="715.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="292" y="148.35" width="1016" height="713.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="293" y="148.9" width="1014" height="712.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="294" y="149.45" width="1012" height="711.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="295" y="145" width="1010" height="710" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(327 145)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-help" transform="translate(10.5 36.5) scale(0.958)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0M9 9a3 3 0 1 1 4 3c-1 .4-1 1-1 1.6M12 17v.1" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">操作引导</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">仅供预览   /   不会导入数据或启动计算</text>
<path data-name="icon-x" transform="translate(917 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L978 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 634L978 634" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 下一步">
<g data-name="btn · 下一步">
<rect x="838" y="653" width="108" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="892" y="676.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">下一步</text>
</g>
</g>
<g data-name="action · 跳过引导">
<g data-name="btn · 跳过引导">
<rect x="735" y="653" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="780.5" y="676.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">跳过引导</text>
</g>
</g>
<text x="0" y="676.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">第 1 步，共 4 步</text>
<g data-name="stages">
<circle cx="12" cy="139" r="12" fill="${c.accent}"/>
<text x="12" y="143.188" text-anchor="middle" font-size="12" font-weight="600" fill="${c.primary}">1</text>
<text x="35" y="143.886" text-anchor="start" font-size="14" font-weight="570" fill="${c.accent}">导入数据</text>
<path d="M190.5 139L224.5 139" fill="none" stroke="${c.edge}" stroke-width="1"/>
${c.dark ? `<circle cx="248.5" cy="139" r="12" fill="#93a9bd" fill-opacity="0.13"/>` : `<circle cx="248.5" cy="139" r="12" fill="#718695" fill-opacity="0.079"/>`}
<text x="248.5" y="143.188" text-anchor="middle" font-size="12" font-weight="600" fill="${c.subtle}">2</text>
<text x="271.5" y="143.886" text-anchor="start" font-size="14" font-weight="480" fill="${c.subtle}">样品结构</text>
<path d="M427 139L461 139" fill="none" stroke="${c.edge}" stroke-width="1"/>
${c.dark ? `<circle cx="485" cy="139" r="12" fill="#93a9bd" fill-opacity="0.13"/>` : `<circle cx="485" cy="139" r="12" fill="#718695" fill-opacity="0.079"/>`}
<text x="485" y="143.188" text-anchor="middle" font-size="12" font-weight="600" fill="${c.subtle}">3</text>
<text x="508" y="143.886" text-anchor="start" font-size="14" font-weight="480" fill="${c.subtle}">开始拟合</text>
<path d="M663.5 139L697.5 139" fill="none" stroke="${c.edge}" stroke-width="1"/>
${c.dark ? `<circle cx="721.5" cy="139" r="12" fill="#93a9bd" fill-opacity="0.13"/>` : `<circle cx="721.5" cy="139" r="12" fill="#718695" fill-opacity="0.079"/>`}
<text x="721.5" y="143.188" text-anchor="middle" font-size="12" font-weight="600" fill="${c.subtle}">4</text>
<text x="744.5" y="143.886" text-anchor="start" font-size="14" font-weight="480" fill="${c.subtle}">复核结果</text>
</g>
<rect x="0" y="198" width="494" height="366" rx="12" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<defs><clipPath id="xf-guide1-1"><rect x="0" y="198" width="494" height="366" rx="12"/></clipPath></defs>
<g clip-path="url(#xf-guide1-1)">
${c.dark ? `` : `<rect x="46" y="269" width="402" height="105" rx="11" fill="#183d54" fill-opacity="0.027"/>
<rect x="47" y="268" width="400" height="105" rx="10" fill="#163854" fill-opacity="0.03"/>`}
<rect x="47" y="267" width="400" height="105" rx="10" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<path data-name="icon-doc" transform="translate(69.5 294.5) scale(0.958)" d="M5 3h9l5 5v13H5z M14 3v5h5M8 13h8M8 17h5" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="108" y="311.584" text-anchor="start" font-size="16" font-weight="570" fill="${c.ink}">mo-si-periodic.xy</text>
<text x="108" y="340.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">1,800 点</text>
<g data-name="spark">
<defs><linearGradient id="xf-guide1-2" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="300" y2="339">
<stop offset="0" stop-color="${c.blue}" stop-opacity="0.18"/>
<stop offset="1" stop-color="${c.blue}" stop-opacity="0.015"/>
</linearGradient></defs>
<polygon points="{{p61}}" fill="url(#xf-guide1-2)"/>
<polyline points="{{p62}}" fill="none" stroke="${c.blue}" stroke-width="1.3"/>
</g>
${c.dark ? `` : `<rect x="46" y="393" width="402" height="105" rx="11" fill="#183d54" fill-opacity="0.027"/>
<rect x="47" y="392" width="400" height="105" rx="10" fill="#163854" fill-opacity="0.03"/>`}
<rect x="47" y="391" width="400" height="105" rx="10" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<path data-name="icon-doc" transform="translate(69.5 418.5) scale(0.958)" d="M5 3h9l5 5v13H5z M14 3v5h5M8 13h8M8 17h5" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="108" y="435.584" text-anchor="start" font-size="16" font-weight="570" fill="${c.ink}">single-layer.xy</text>
<text x="108" y="464.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">1,200 点</text>
<g data-name="spark">
<defs><linearGradient id="xf-guide1-3" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="424" y2="463">
<stop offset="0" stop-color="${c.lav}" stop-opacity="0.18"/>
<stop offset="1" stop-color="${c.lav}" stop-opacity="0.015"/>
</linearGradient></defs>
<polygon points="{{p63}}" fill="url(#xf-guide1-3)"/>
<polyline points="{{p64}}" fill="none" stroke="${c.lav}" stroke-width="1.3"/>
</g>
</g>
<text x="545" y="255.725" text-anchor="start" font-size="25" font-weight="630" fill="${c.ink}">先核对测量条件</text>
<circle cx="554" cy="323" r="4" fill="${c.accent}"/>
<text x="571" y="328.235" text-anchor="start" font-size="15" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">选择测量文件或文件夹。</text>
<circle cx="554" cy="387" r="4" fill="${c.accent}"/>
<text x="571" y="392.235" text-anchor="start" font-size="15" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">第一次导入时，按实际光路选择单色或混合 Kα。</text>
<circle cx="554" cy="451" r="4" fill="${c.accent}"/>
<text x="571" y="456.235" text-anchor="start" font-size="15" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">若文件含额外列，请先核对列映射。</text>
</g>
</g>
`;

// 引导 02 · 结构
sheets["guide2"] = c => `
<g data-layer="backdrop">
{{structure}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="281" y="142.3" width="1038" height="728.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="282" y="142.85" width="1036" height="726.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="283" y="143.4" width="1034" height="725.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="284" y="143.95" width="1032" height="724.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="285" y="144.5" width="1030" height="723" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="286" y="145.05" width="1028" height="721.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="287" y="145.6" width="1026" height="720.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="288" y="146.15" width="1024" height="719.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="289" y="146.7" width="1022" height="717.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="290" y="147.25" width="1020" height="716.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="291" y="147.8" width="1018" height="715.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="292" y="148.35" width="1016" height="713.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="293" y="148.9" width="1014" height="712.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="294" y="149.45" width="1012" height="711.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="295" y="145" width="1010" height="710" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(327 145)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-help" transform="translate(10.5 36.5) scale(0.958)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0M9 9a3 3 0 1 1 4 3c-1 .4-1 1-1 1.6M12 17v.1" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">操作引导</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">仅供预览   /   不会导入数据或启动计算</text>
<path data-name="icon-x" transform="translate(917 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L978 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 634L978 634" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 下一步">
<g data-name="btn · 下一步">
<rect x="838" y="653" width="108" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="892" y="676.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">下一步</text>
</g>
</g>
<g data-name="action · 上一步">
<g data-name="btn · 上一步">
<rect x="735" y="653" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="780.5" y="676.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">上一步</text>
</g>
</g>
<text x="0" y="676.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">第 2 步，共 4 步</text>
<g data-name="stages">
${c.dark ? `<circle cx="12" cy="139" r="12" fill="#56dfca" fill-opacity="0.13"/>` : `<circle cx="12" cy="139" r="12" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-check" transform="translate(5 132) scale(0.583)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="35" y="143.886" text-anchor="start" font-size="14" font-weight="480" fill="${c.accent}">导入数据</text>
<path d="M190.5 139L224.5 139" fill="none" stroke="${c.edge}" stroke-width="1"/>
<circle cx="248.5" cy="139" r="12" fill="${c.accent}"/>
<text x="248.5" y="143.188" text-anchor="middle" font-size="12" font-weight="600" fill="${c.primary}">2</text>
<text x="271.5" y="143.886" text-anchor="start" font-size="14" font-weight="570" fill="${c.accent}">样品结构</text>
<path d="M427 139L461 139" fill="none" stroke="${c.edge}" stroke-width="1"/>
${c.dark ? `<circle cx="485" cy="139" r="12" fill="#93a9bd" fill-opacity="0.13"/>` : `<circle cx="485" cy="139" r="12" fill="#718695" fill-opacity="0.079"/>`}
<text x="485" y="143.188" text-anchor="middle" font-size="12" font-weight="600" fill="${c.subtle}">3</text>
<text x="508" y="143.886" text-anchor="start" font-size="14" font-weight="480" fill="${c.subtle}">开始拟合</text>
<path d="M663.5 139L697.5 139" fill="none" stroke="${c.edge}" stroke-width="1"/>
${c.dark ? `<circle cx="721.5" cy="139" r="12" fill="#93a9bd" fill-opacity="0.13"/>` : `<circle cx="721.5" cy="139" r="12" fill="#718695" fill-opacity="0.079"/>`}
<text x="721.5" y="143.188" text-anchor="middle" font-size="12" font-weight="600" fill="${c.subtle}">4</text>
<text x="744.5" y="143.886" text-anchor="start" font-size="14" font-weight="480" fill="${c.subtle}">复核结果</text>
</g>
<rect x="0" y="198" width="494" height="366" rx="12" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<defs><clipPath id="xf-guide2-1"><rect x="0" y="198" width="494" height="366" rx="12"/></clipPath></defs>
<g clip-path="url(#xf-guide2-1)">
<path d="M0 -39L494 111" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 111L494 -39" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 -12L494 138" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 138L494 -12" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 15L494 165" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 165L494 15" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 42L494 192" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 192L494 42" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 69L494 219" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 219L494 69" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 96L494 246" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 246L494 96" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 123L494 273" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 273L494 123" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 150L494 300" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 300L494 150" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 177L494 327" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 327L494 177" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 204L494 354" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 354L494 204" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 231L494 381" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 381L494 231" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 258L494 408" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 408L494 258" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 285L494 435" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 435L494 285" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 312L494 462" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 462L494 312" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 339L494 489" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 489L494 339" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 366L494 516" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 516L494 366" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 393L494 543" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 543L494 393" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 420L494 570" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 570L494 420" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 447L494 597" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 597L494 447" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 474L494 624" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 624L494 474" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 501L494 651" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 651L494 501" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 528L494 678" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 678L494 528" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 555L494 705" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 705L494 555" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 582L494 732" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 732L494 582" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 609L494 759" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<path d="M0 759L494 609" fill="none" stroke="${c.subtle}" stroke-opacity="0.12" stroke-width="1"/>
<g data-name="cube">
<g transform="translate(247 312)">
<g transform="scale(2.15 2.15)">
<defs><linearGradient id="xf-guide2-2" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="72" y2="72">
<stop offset="0" stop-color="#657f96"/>
<stop offset="1" stop-color="#91a7b9"/>
</linearGradient></defs>
<polygon points="-80 72 0 97 0 111 -80 86" fill="url(#xf-guide2-2)" stroke="#425d75" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-guide2-3" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="72" y2="72">
<stop offset="0" stop-color="#425d75"/>
<stop offset="1" stop-color="#657f96"/>
</linearGradient></defs>
<polygon points="80 72 0 97 0 111 80 86" fill="url(#xf-guide2-3)" stroke="#425d75" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-guide2-4" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="56" y2="99">
<stop offset="0" stop-color="#acc0ce"/>
<stop offset="0.5" stop-color="#91a7b9"/>
<stop offset="1" stop-color="#acc0ce"/>
</linearGradient></defs>
<polygon points="0 47 80 72 0 97 -80 72" fill="url(#xf-guide2-4)" stroke="#acc0ce" stroke-opacity="0.96" stroke-width="0.8"/>
<polyline points="-80 72 0 97 80 72" fill="none" stroke="#f0fffd" stroke-opacity="0.74" stroke-width="0.85"/>
<path d="M0 97L0 111" fill="none" stroke="#ffffff" stroke-opacity="0.38" stroke-width="0.8"/>
<defs><linearGradient id="xf-guide2-5" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="54" y2="54">
<stop offset="0" stop-color="#679fc7"/>
<stop offset="1" stop-color="#87bad9"/>
</linearGradient></defs>
<polygon points="-80 54 0 79 0 87 -80 62" fill="url(#xf-guide2-5)" stroke="#477aa6" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-guide2-6" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="54" y2="54">
<stop offset="0" stop-color="#477aa6"/>
<stop offset="1" stop-color="#679fc7"/>
</linearGradient></defs>
<polygon points="80 54 0 79 0 87 80 62" fill="url(#xf-guide2-6)" stroke="#477aa6" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-guide2-7" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="38" y2="81">
<stop offset="0" stop-color="#c0ddf3"/>
<stop offset="0.5" stop-color="#87bad9"/>
<stop offset="1" stop-color="#c0ddf3"/>
</linearGradient></defs>
<polygon points="0 29 80 54 0 79 -80 54" fill="url(#xf-guide2-7)" stroke="#c0ddf3" stroke-opacity="0.96" stroke-width="0.8"/>
<polyline points="-80 54 0 79 80 54" fill="none" stroke="#f0fffd" stroke-opacity="0.74" stroke-width="0.85"/>
<path d="M0 79L0 87" fill="none" stroke="#ffffff" stroke-opacity="0.38" stroke-width="0.8"/>
<defs><linearGradient id="xf-guide2-8" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="36" y2="36">
<stop offset="0" stop-color="#168986"/>
<stop offset="1" stop-color="#21adab"/>
</linearGradient></defs>
<polygon points="-80 36 0 61 0 69 -80 44" fill="url(#xf-guide2-8)" stroke="#076c76" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-guide2-9" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="36" y2="36">
<stop offset="0" stop-color="#076c76"/>
<stop offset="1" stop-color="#168986"/>
</linearGradient></defs>
<polygon points="80 36 0 61 0 69 80 44" fill="url(#xf-guide2-9)" stroke="#076c76" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-guide2-10" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="20" y2="63">
<stop offset="0" stop-color="#7de2d2"/>
<stop offset="0.5" stop-color="#21adab"/>
<stop offset="1" stop-color="#7de2d2"/>
</linearGradient></defs>
<polygon points="0 11 80 36 0 61 -80 36" fill="url(#xf-guide2-10)" stroke="#7de2d2" stroke-opacity="0.96" stroke-width="0.8"/>
<polyline points="-80 36 0 61 80 36" fill="none" stroke="#f0fffd" stroke-opacity="0.74" stroke-width="0.85"/>
<path d="M0 61L0 69" fill="none" stroke="#ffffff" stroke-opacity="0.38" stroke-width="0.8"/>
<defs><linearGradient id="xf-guide2-11" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="18" y2="18">
<stop offset="0" stop-color="#679fc7"/>
<stop offset="1" stop-color="#87bad9"/>
</linearGradient></defs>
<polygon points="-80 18 0 43 0 51 -80 26" fill="url(#xf-guide2-11)" stroke="#477aa6" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-guide2-12" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="18" y2="18">
<stop offset="0" stop-color="#477aa6"/>
<stop offset="1" stop-color="#679fc7"/>
</linearGradient></defs>
<polygon points="80 18 0 43 0 51 80 26" fill="url(#xf-guide2-12)" stroke="#477aa6" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-guide2-13" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="2" y2="45">
<stop offset="0" stop-color="#c0ddf3"/>
<stop offset="0.5" stop-color="#87bad9"/>
<stop offset="1" stop-color="#c0ddf3"/>
</linearGradient></defs>
<polygon points="0 -7 80 18 0 43 -80 18" fill="url(#xf-guide2-13)" stroke="#c0ddf3" stroke-opacity="0.96" stroke-width="0.8"/>
<polyline points="-80 18 0 43 80 18" fill="none" stroke="#f0fffd" stroke-opacity="0.74" stroke-width="0.85"/>
<path d="M0 43L0 51" fill="none" stroke="#ffffff" stroke-opacity="0.38" stroke-width="0.8"/>
<defs><linearGradient id="xf-guide2-14" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="0" y2="0">
<stop offset="0" stop-color="#168986"/>
<stop offset="1" stop-color="#21adab"/>
</linearGradient></defs>
<polygon points="-80 0 0 25 0 33 -80 8" fill="url(#xf-guide2-14)" stroke="#076c76" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-guide2-15" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="0" y2="0">
<stop offset="0" stop-color="#076c76"/>
<stop offset="1" stop-color="#168986"/>
</linearGradient></defs>
<polygon points="80 0 0 25 0 33 80 8" fill="url(#xf-guide2-15)" stroke="#076c76" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-guide2-16" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="-16" y2="27">
<stop offset="0" stop-color="#7de2d2"/>
<stop offset="0.5" stop-color="#21adab"/>
<stop offset="1" stop-color="#7de2d2"/>
</linearGradient></defs>
<polygon points="0 -25 80 0 0 25 -80 0" fill="url(#xf-guide2-16)" stroke="#7de2d2" stroke-opacity="0.96" stroke-width="0.8"/>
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
<polyline points="18 209 247 312 473 209" fill="none" stroke="${c.orange}" stroke-width="2.7"/>
<text x="247" y="535.584" text-anchor="middle" font-size="16" font-weight="580" fill="${c.body}">Mo / Si   × 20</text>
</g>
<text x="545" y="255.725" text-anchor="start" font-size="25" font-weight="630" fill="${c.ink}">从表面读到基底</text>
<circle cx="554" cy="323" r="4" fill="${c.accent}"/>
<text x="571" y="328.235" text-anchor="start" font-size="15" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">按顺序检查材料、厚度和粗糙度。</text>
<circle cx="554" cy="387" r="4" fill="${c.accent}"/>
<text x="571" y="392.235" text-anchor="start" font-size="15" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">先确认实际基底，再处理氧化层建议。</text>
<circle cx="554" cy="451" r="4" fill="${c.accent}"/>
<text x="571" y="456.235" text-anchor="start" font-size="15" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">周期块中的修改会同步到每个周期。</text>
<text x="546" y="540.886" text-anchor="start" font-size="14" font-weight="580" fill="${c.accent}">跳过引导</text>
</g>
</g>
`;

// 引导 03 · 拟合
sheets["guide3"] = c => `
<g data-layer="backdrop">
{{progress}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="281" y="142.3" width="1038" height="728.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="282" y="142.85" width="1036" height="726.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="283" y="143.4" width="1034" height="725.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="284" y="143.95" width="1032" height="724.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="285" y="144.5" width="1030" height="723" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="286" y="145.05" width="1028" height="721.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="287" y="145.6" width="1026" height="720.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="288" y="146.15" width="1024" height="719.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="289" y="146.7" width="1022" height="717.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="290" y="147.25" width="1020" height="716.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="291" y="147.8" width="1018" height="715.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="292" y="148.35" width="1016" height="713.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="293" y="148.9" width="1014" height="712.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="294" y="149.45" width="1012" height="711.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="295" y="145" width="1010" height="710" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(327 145)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-help" transform="translate(10.5 36.5) scale(0.958)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0M9 9a3 3 0 1 1 4 3c-1 .4-1 1-1 1.6M12 17v.1" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">操作引导</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">仅供预览   /   不会导入数据或启动计算</text>
<path data-name="icon-x" transform="translate(917 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L978 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 634L978 634" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 下一步">
<g data-name="btn · 下一步">
<rect x="838" y="653" width="108" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="892" y="676.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">下一步</text>
</g>
</g>
<g data-name="action · 上一步">
<g data-name="btn · 上一步">
<rect x="735" y="653" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="780.5" y="676.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">上一步</text>
</g>
</g>
<text x="0" y="676.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">第 3 步，共 4 步</text>
<g data-name="stages">
${c.dark ? `<circle cx="12" cy="139" r="12" fill="#56dfca" fill-opacity="0.13"/>` : `<circle cx="12" cy="139" r="12" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-check" transform="translate(5 132) scale(0.583)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="35" y="143.886" text-anchor="start" font-size="14" font-weight="480" fill="${c.accent}">导入数据</text>
<path d="M190.5 139L224.5 139" fill="none" stroke="${c.edge}" stroke-width="1"/>
${c.dark ? `<circle cx="248.5" cy="139" r="12" fill="#56dfca" fill-opacity="0.13"/>` : `<circle cx="248.5" cy="139" r="12" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-check" transform="translate(241.5 132) scale(0.583)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="271.5" y="143.886" text-anchor="start" font-size="14" font-weight="480" fill="${c.accent}">样品结构</text>
<path d="M427 139L461 139" fill="none" stroke="${c.edge}" stroke-width="1"/>
<circle cx="485" cy="139" r="12" fill="${c.accent}"/>
<text x="485" y="143.188" text-anchor="middle" font-size="12" font-weight="600" fill="${c.primary}">3</text>
<text x="508" y="143.886" text-anchor="start" font-size="14" font-weight="570" fill="${c.accent}">开始拟合</text>
<path d="M663.5 139L697.5 139" fill="none" stroke="${c.edge}" stroke-width="1"/>
${c.dark ? `<circle cx="721.5" cy="139" r="12" fill="#93a9bd" fill-opacity="0.13"/>` : `<circle cx="721.5" cy="139" r="12" fill="#718695" fill-opacity="0.079"/>`}
<text x="721.5" y="143.188" text-anchor="middle" font-size="12" font-weight="600" fill="${c.subtle}">4</text>
<text x="744.5" y="143.886" text-anchor="start" font-size="14" font-weight="480" fill="${c.subtle}">复核结果</text>
</g>
<rect x="0" y="198" width="494" height="366" rx="12" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<defs><clipPath id="xf-guide3-1"><rect x="0" y="198" width="494" height="366" rx="12"/></clipPath></defs>
<g clip-path="url(#xf-guide3-1)">
<path d="M42 248L455 248" fill="none" stroke="${c.edge}" stroke-width="1"/>
<path d="M42 291L455 291" fill="none" stroke="${c.edge}" stroke-width="1"/>
<path d="M42 334L455 334" fill="none" stroke="${c.edge}" stroke-width="1"/>
<path d="M42 377L455 377" fill="none" stroke="${c.edge}" stroke-width="1"/>
<path d="M42 420L455 420" fill="none" stroke="${c.edge}" stroke-width="1"/>
<path d="M42 463L455 463" fill="none" stroke="${c.edge}" stroke-width="1"/>
<g data-name="spark">
<defs><linearGradient id="xf-guide3-2" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="253" y2="448">
<stop offset="0" stop-color="${c.blue}" stop-opacity="0.18"/>
<stop offset="1" stop-color="${c.blue}" stop-opacity="0.015"/>
</linearGradient></defs>
<polygon points="{{p65}}" fill="url(#xf-guide3-2)"/>
<polyline points="{{p66}}" fill="none" stroke="${c.blue}" stroke-width="1.3"/>
</g>
<rect x="42" y="485" width="413" height="6" rx="3" fill="${c.stroke}"/>
<rect x="42" y="485" width="245" height="6" rx="3" fill="${c.accent}"/>
<text x="42" y="528.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">正在精修仪器参数</text>
<text x="455" y="529.235" text-anchor="end" font-size="15" font-weight="570" font-family="Menlo, Consolas, monospace" fill="${c.accent}">59.3%</text>
</g>
<text x="545" y="255.725" text-anchor="start" font-size="25" font-weight="630" fill="${c.ink}">先检查，再启动</text>
<circle cx="554" cy="323" r="4" fill="${c.accent}"/>
<text x="571" y="328.235" text-anchor="start" font-size="15" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">独立模式可按导入批次自动分组。</text>
<circle cx="554" cy="387" r="4" fill="${c.accent}"/>
<text x="571" y="392.235" text-anchor="start" font-size="15" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">显式联合拟合需要有效的共享规则。</text>
<circle cx="554" cy="451" r="4" fill="${c.accent}"/>
<text x="571" y="456.235" text-anchor="start" font-size="15" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">中止前可先暂停，检查最近的计算阶段。</text>
<text x="546" y="540.886" text-anchor="start" font-size="14" font-weight="580" fill="${c.accent}">跳过引导</text>
</g>
</g>
`;

// 引导 04 · 复核
sheets["guide4"] = c => `
<g data-layer="backdrop">
{{results}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="281" y="142.3" width="1038" height="728.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="282" y="142.85" width="1036" height="726.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="283" y="143.4" width="1034" height="725.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="284" y="143.95" width="1032" height="724.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="285" y="144.5" width="1030" height="723" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="286" y="145.05" width="1028" height="721.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="287" y="145.6" width="1026" height="720.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="288" y="146.15" width="1024" height="719.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="289" y="146.7" width="1022" height="717.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="290" y="147.25" width="1020" height="716.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="291" y="147.8" width="1018" height="715.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="292" y="148.35" width="1016" height="713.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="293" y="148.9" width="1014" height="712.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="294" y="149.45" width="1012" height="711.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="295" y="145" width="1010" height="710" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(327 145)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-help" transform="translate(10.5 36.5) scale(0.958)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0M9 9a3 3 0 1 1 4 3c-1 .4-1 1-1 1.6M12 17v.1" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">操作引导</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">仅供预览   /   不会导入数据或启动计算</text>
<path data-name="icon-x" transform="translate(917 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L978 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 634L978 634" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 完成引导">
<g data-name="btn · 完成引导">
<rect x="838" y="653" width="108" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="892" y="676.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">完成引导</text>
</g>
</g>
<g data-name="action · 上一步">
<g data-name="btn · 上一步">
<rect x="735" y="653" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="780.5" y="676.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">上一步</text>
</g>
</g>
<text x="0" y="676.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">第 4 步，共 4 步</text>
<g data-name="stages">
${c.dark ? `<circle cx="12" cy="139" r="12" fill="#56dfca" fill-opacity="0.13"/>` : `<circle cx="12" cy="139" r="12" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-check" transform="translate(5 132) scale(0.583)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="35" y="143.886" text-anchor="start" font-size="14" font-weight="480" fill="${c.accent}">导入数据</text>
<path d="M190.5 139L224.5 139" fill="none" stroke="${c.edge}" stroke-width="1"/>
${c.dark ? `<circle cx="248.5" cy="139" r="12" fill="#56dfca" fill-opacity="0.13"/>` : `<circle cx="248.5" cy="139" r="12" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-check" transform="translate(241.5 132) scale(0.583)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="271.5" y="143.886" text-anchor="start" font-size="14" font-weight="480" fill="${c.accent}">样品结构</text>
<path d="M427 139L461 139" fill="none" stroke="${c.edge}" stroke-width="1"/>
${c.dark ? `<circle cx="485" cy="139" r="12" fill="#56dfca" fill-opacity="0.13"/>` : `<circle cx="485" cy="139" r="12" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-check" transform="translate(478 132) scale(0.583)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="508" y="143.886" text-anchor="start" font-size="14" font-weight="480" fill="${c.accent}">开始拟合</text>
<path d="M663.5 139L697.5 139" fill="none" stroke="${c.edge}" stroke-width="1"/>
<circle cx="721.5" cy="139" r="12" fill="${c.accent}"/>
<text x="721.5" y="143.188" text-anchor="middle" font-size="12" font-weight="600" fill="${c.primary}">4</text>
<text x="744.5" y="143.886" text-anchor="start" font-size="14" font-weight="570" fill="${c.accent}">复核结果</text>
</g>
<rect x="0" y="198" width="494" height="366" rx="12" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<defs><clipPath id="xf-guide4-1"><rect x="0" y="198" width="494" height="366" rx="12"/></clipPath></defs>
<g clip-path="url(#xf-guide4-1)">
<path d="M42 248L455 248" fill="none" stroke="${c.edge}" stroke-width="1"/>
<path d="M42 291L455 291" fill="none" stroke="${c.edge}" stroke-width="1"/>
<path d="M42 334L455 334" fill="none" stroke="${c.edge}" stroke-width="1"/>
<path d="M42 377L455 377" fill="none" stroke="${c.edge}" stroke-width="1"/>
<path d="M42 420L455 420" fill="none" stroke="${c.edge}" stroke-width="1"/>
<path d="M42 463L455 463" fill="none" stroke="${c.edge}" stroke-width="1"/>
<g data-name="spark">
<defs><linearGradient id="xf-guide4-2" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="253" y2="448">
<stop offset="0" stop-color="${c.blue}" stop-opacity="0.18"/>
<stop offset="1" stop-color="${c.blue}" stop-opacity="0.015"/>
</linearGradient></defs>
<polygon points="{{p65}}" fill="url(#xf-guide4-2)"/>
<polyline points="{{p66}}" fill="none" stroke="${c.blue}" stroke-width="1.3"/>
</g>
<polyline points="{{p67}}" fill="none" stroke="${c.accent}" stroke-width="1"/>
</g>
<text x="545" y="255.725" text-anchor="start" font-size="25" font-weight="630" fill="${c.ink}">检查候选与残差</text>
<circle cx="554" cy="323" r="4" fill="${c.accent}"/>
<text x="571" y="328.235" text-anchor="start" font-size="15" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">先检查判定、残差和参数边界。</text>
<circle cx="554" cy="387" r="4" fill="${c.accent}"/>
<text x="571" y="392.235" text-anchor="start" font-size="15" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">预览多个候选后，明确采用用于保存的解。</text>
<circle cx="554" cy="451" r="4" fill="${c.accent}"/>
<text x="571" y="456.235" text-anchor="start" font-size="15" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">导出时核对清单与区间证据。</text>
<text x="546" y="540.886" text-anchor="start" font-size="14" font-weight="580" fill="${c.accent}">跳过引导</text>
</g>
</g>
`;

// 退出引导
sheets["restore"] = c => `
<g data-layer="backdrop">
{{work}}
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
<text x="553" y="919.886" text-anchor="start" font-size="14" font-weight="530" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">已退出引导，返回原工作区。项目设置已保留。</text>
<path data-name="icon-x" transform="translate(1063 907) scale(0.667)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
`;
