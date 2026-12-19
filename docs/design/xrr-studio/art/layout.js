// 菜单与布局

// 文件菜单
sheets["file"] = c => `
<g data-layer="backdrop" transform="translate(0 30) scale(1 0.97)">
{{work}}
</g>
<rect x="0" y="0" width="1600" height="29" fill="${c.soft}"/>
<path d="M0 29L1600 29" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="22" y="19.886" text-anchor="start" font-size="14" font-weight="620" fill="${c.ink}">XRR Fitter</text>
<rect x="128" y="1" width="48" height="27" rx="5" fill="${c.tint}"/>
<text x="136" y="19.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.accent}">文件</text>
<text x="196" y="19.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">编辑</text>
<text x="256" y="19.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">视图</text>
<text x="316" y="19.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">拟合</text>
<text x="376" y="19.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">帮助</text>
<g data-name="menu">
<rect x="110" y="27.3" width="335" height="415.2" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="111" y="27.85" width="333" height="413.9" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="112" y="28.4" width="331" height="412.6" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="113" y="28.95" width="329" height="411.3" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="114" y="29.5" width="327" height="410" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="115" y="30.05" width="325" height="408.7" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="116" y="30.6" width="323" height="407.4" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="117" y="31.15" width="321" height="406.1" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="118" y="31.7" width="319" height="404.8" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="119" y="32.25" width="317" height="403.5" rx="15" fill="#000e20" fill-opacity="0.005"/>
<rect x="120" y="32.8" width="315" height="402.2" rx="14" fill="#000e20" fill-opacity="0.005"/>
<rect x="121" y="33.35" width="313" height="400.9" rx="13" fill="#000e20" fill-opacity="0.005"/>
<rect x="122" y="33.9" width="311" height="399.6" rx="12" fill="#000e20" fill-opacity="0.005"/>
<rect x="123" y="34.45" width="309" height="398.3" rx="11" fill="#000e20" fill-opacity="0.005"/>
<rect x="124" y="30" width="307" height="397" rx="10" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="158" y="60.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">新建项目</text>
<text x="415" y="60.537" text-anchor="end" font-size="13" font-weight="460" fill="${c.mute}">⌘N</text>
<text x="158" y="97.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">打开项目…</text>
<text x="415" y="97.537" text-anchor="end" font-size="13" font-weight="460" fill="${c.mute}">⌘O</text>
<path d="M136 118L419 118" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="158" y="146.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">保存</text>
<text x="415" y="146.537" text-anchor="end" font-size="13" font-weight="460" fill="${c.mute}">⌘S</text>
<text x="158" y="183.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">另存为…</text>
<text x="415" y="183.537" text-anchor="end" font-size="13" font-weight="460" fill="${c.mute}">⇧⌘S</text>
<path d="M136 204L419 204" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<rect x="130" y="212" width="295" height="33" rx="6" fill="${c.tint}"/>
<text x="158" y="232.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.accent}">导入文件…</text>
<text x="415" y="232.537" text-anchor="end" font-size="13" font-weight="460" fill="${c.mute}">⌘I</text>
<text x="158" y="269.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">导入文件夹…</text>
<text x="415" y="269.537" text-anchor="end" font-size="13" font-weight="460" fill="${c.mute}">⇧⌘I</text>
<path d="M136 290L419 290" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="158" y="318.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">重新加载数据源</text>
<text x="158" y="355.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">重新链接数据源…</text>
<path d="M136 376L419 376" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="158" y="404.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.subtle}">导出结果…</text>
<text x="415" y="404.537" text-anchor="end" font-size="13" font-weight="460" fill="${c.mute}">⇧⌘E</text>
</g>
`;

// 编辑菜单
sheets["edit"] = c => `
<g data-layer="backdrop" transform="translate(0 30) scale(1 0.97)">
{{work}}
</g>
<rect x="0" y="0" width="1600" height="29" fill="${c.soft}"/>
<path d="M0 29L1600 29" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="22" y="19.886" text-anchor="start" font-size="14" font-weight="620" fill="${c.ink}">XRR Fitter</text>
<text x="136" y="19.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">文件</text>
<rect x="188" y="1" width="48" height="27" rx="5" fill="${c.tint}"/>
<text x="196" y="19.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.accent}">编辑</text>
<text x="256" y="19.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">视图</text>
<text x="316" y="19.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">拟合</text>
<text x="376" y="19.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">帮助</text>
<g data-name="menu">
<rect x="170" y="27.3" width="335" height="108.2" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="171" y="27.85" width="333" height="106.9" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="172" y="28.4" width="331" height="105.6" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="173" y="28.95" width="329" height="104.3" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="174" y="29.5" width="327" height="103" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="175" y="30.05" width="325" height="101.7" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="176" y="30.6" width="323" height="100.4" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="177" y="31.15" width="321" height="99.1" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="178" y="31.7" width="319" height="97.8" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="179" y="32.25" width="317" height="96.5" rx="15" fill="#000e20" fill-opacity="0.005"/>
<rect x="180" y="32.8" width="315" height="95.2" rx="14" fill="#000e20" fill-opacity="0.005"/>
<rect x="181" y="33.35" width="313" height="93.9" rx="13" fill="#000e20" fill-opacity="0.005"/>
<rect x="182" y="33.9" width="311" height="92.6" rx="12" fill="#000e20" fill-opacity="0.005"/>
<rect x="183" y="34.45" width="309" height="91.3" rx="11" fill="#000e20" fill-opacity="0.005"/>
<rect x="184" y="30" width="307" height="90" rx="10" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="190" y="40" width="295" height="33" rx="6" fill="${c.tint}"/>
<text x="218" y="60.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.accent}">撤销</text>
<text x="475" y="60.537" text-anchor="end" font-size="13" font-weight="460" fill="${c.mute}">⌘Z</text>
<text x="218" y="97.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.subtle}">重做</text>
<text x="475" y="97.537" text-anchor="end" font-size="13" font-weight="460" fill="${c.mute}">⇧⌘Z</text>
</g>
`;

// 视图菜单
sheets["view"] = c => `
<g data-layer="backdrop" transform="translate(0 30) scale(1 0.97)">
{{work}}
</g>
<rect x="0" y="0" width="1600" height="29" fill="${c.soft}"/>
<path d="M0 29L1600 29" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="22" y="19.886" text-anchor="start" font-size="14" font-weight="620" fill="${c.ink}">XRR Fitter</text>
<text x="136" y="19.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">文件</text>
<text x="196" y="19.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">编辑</text>
<rect x="248" y="1" width="48" height="27" rx="5" fill="${c.tint}"/>
<text x="256" y="19.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.accent}">视图</text>
<text x="316" y="19.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">拟合</text>
<text x="376" y="19.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">帮助</text>
<g data-name="menu">
<rect x="230" y="27.3" width="335" height="588.2" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="231" y="27.85" width="333" height="586.9" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="232" y="28.4" width="331" height="585.6" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="233" y="28.95" width="329" height="584.3" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="234" y="29.5" width="327" height="583" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="235" y="30.05" width="325" height="581.7" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="236" y="30.6" width="323" height="580.4" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="237" y="31.15" width="321" height="579.1" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="238" y="31.7" width="319" height="577.8" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="239" y="32.25" width="317" height="576.5" rx="15" fill="#000e20" fill-opacity="0.005"/>
<rect x="240" y="32.8" width="315" height="575.2" rx="14" fill="#000e20" fill-opacity="0.005"/>
<rect x="241" y="33.35" width="313" height="573.9" rx="13" fill="#000e20" fill-opacity="0.005"/>
<rect x="242" y="33.9" width="311" height="572.6" rx="12" fill="#000e20" fill-opacity="0.005"/>
<rect x="243" y="34.45" width="309" height="571.3" rx="11" fill="#000e20" fill-opacity="0.005"/>
<rect x="244" y="30" width="307" height="570" rx="10" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="278" y="60.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">引导模式</text>
<path data-name="icon-check" transform="translate(257 86) scale(0.583)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="278" y="97.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">显示高级选项</text>
<path d="M256 118L539 118" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(257 135) scale(0.583)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="278" y="146.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">对数反射率</text>
<text x="278" y="183.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">原始数据与模型</text>
<rect x="250" y="200" width="295" height="33" rx="6" fill="${c.tint}"/>
<text x="278" y="220.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.accent}">qz⁴ · R</text>
<text x="278" y="257.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">加权残差</text>
<path d="M256 278L539 278" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="278" y="306.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">候选解比较</text>
<text x="278" y="343.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">残差热图</text>
<text x="278" y="380.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">参数热图</text>
<text x="278" y="417.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">不确定度</text>
<text x="278" y="454.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">批量趋势</text>
<path d="M256 475L539 475" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="278" y="503.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">缩放图形</text>
<text x="278" y="540.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">重置视图</text>
<text x="278" y="577.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">重置面板布局</text>
</g>
`;

// 拟合菜单
sheets["fit"] = c => `
<g data-layer="backdrop" transform="translate(0 30) scale(1 0.97)">
{{results}}
</g>
<rect x="0" y="0" width="1600" height="29" fill="${c.soft}"/>
<path d="M0 29L1600 29" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="22" y="19.886" text-anchor="start" font-size="14" font-weight="620" fill="${c.ink}">XRR Fitter</text>
<text x="136" y="19.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">文件</text>
<text x="196" y="19.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">编辑</text>
<text x="256" y="19.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">视图</text>
<rect x="308" y="1" width="48" height="27" rx="5" fill="${c.tint}"/>
<text x="316" y="19.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.accent}">拟合</text>
<text x="376" y="19.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">帮助</text>
<g data-name="menu">
<rect x="290" y="27.3" width="335" height="268.2" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="291" y="27.85" width="333" height="266.9" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="292" y="28.4" width="331" height="265.6" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="293" y="28.95" width="329" height="264.3" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="294" y="29.5" width="327" height="263" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="295" y="30.05" width="325" height="261.7" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="296" y="30.6" width="323" height="260.4" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="297" y="31.15" width="321" height="259.1" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="298" y="31.7" width="319" height="257.8" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="299" y="32.25" width="317" height="256.5" rx="15" fill="#000e20" fill-opacity="0.005"/>
<rect x="300" y="32.8" width="315" height="255.2" rx="14" fill="#000e20" fill-opacity="0.005"/>
<rect x="301" y="33.35" width="313" height="253.9" rx="13" fill="#000e20" fill-opacity="0.005"/>
<rect x="302" y="33.9" width="311" height="252.6" rx="12" fill="#000e20" fill-opacity="0.005"/>
<rect x="303" y="34.45" width="309" height="251.3" rx="11" fill="#000e20" fill-opacity="0.005"/>
<rect x="304" y="30" width="307" height="250" rx="10" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="338" y="60.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">一键拟合</text>
<text x="595" y="60.537" text-anchor="end" font-size="13" font-weight="460" fill="${c.mute}">⌘↵</text>
<text x="338" y="97.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.subtle}">取消拟合</text>
<text x="595" y="97.537" text-anchor="end" font-size="13" font-weight="460" fill="${c.mute}">Esc</text>
<text x="338" y="134.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.subtle}">强制停止拟合</text>
<path d="M316 155L599 155" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="338" y="183.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">清除拟合结果…</text>
<text x="338" y="220.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">推断证据…</text>
<rect x="310" y="237" width="295" height="33" rx="6" fill="${c.tint}"/>
<text x="338" y="257.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.accent}">不确定度分析…</text>
</g>
`;

// 帮助菜单
sheets["help"] = c => `
<g data-layer="backdrop" transform="translate(0 30) scale(1 0.97)">
{{work}}
</g>
<rect x="0" y="0" width="1600" height="29" fill="${c.soft}"/>
<path d="M0 29L1600 29" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="22" y="19.886" text-anchor="start" font-size="14" font-weight="620" fill="${c.ink}">XRR Fitter</text>
<text x="136" y="19.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">文件</text>
<text x="196" y="19.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">编辑</text>
<text x="256" y="19.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">视图</text>
<text x="316" y="19.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">拟合</text>
<rect x="368" y="1" width="48" height="27" rx="5" fill="${c.tint}"/>
<text x="376" y="19.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.accent}">帮助</text>
<g data-name="menu">
<rect x="350" y="27.3" width="335" height="108.2" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="351" y="27.85" width="333" height="106.9" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="352" y="28.4" width="331" height="105.6" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="353" y="28.95" width="329" height="104.3" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="354" y="29.5" width="327" height="103" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="355" y="30.05" width="325" height="101.7" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="356" y="30.6" width="323" height="100.4" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="357" y="31.15" width="321" height="99.1" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="358" y="31.7" width="319" height="97.8" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="359" y="32.25" width="317" height="96.5" rx="15" fill="#000e20" fill-opacity="0.005"/>
<rect x="360" y="32.8" width="315" height="95.2" rx="14" fill="#000e20" fill-opacity="0.005"/>
<rect x="361" y="33.35" width="313" height="93.9" rx="13" fill="#000e20" fill-opacity="0.005"/>
<rect x="362" y="33.9" width="311" height="92.6" rx="12" fill="#000e20" fill-opacity="0.005"/>
<rect x="363" y="34.45" width="309" height="91.3" rx="11" fill="#000e20" fill-opacity="0.005"/>
<rect x="364" y="30" width="307" height="90" rx="10" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="398" y="60.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.body}">用户手册（在线）</text>
<rect x="370" y="77" width="295" height="33" rx="6" fill="${c.tint}"/>
<text x="398" y="97.886" text-anchor="start" font-size="14" font-weight="520" fill="${c.accent}">关于 XRR Fitter</text>
</g>
`;

// 聚焦、悬停与禁用
sheets["hover"] = c => `
<g data-layer="backdrop">
{{work}}
</g>
<rect x="1270" y="490" width="310" height="42" rx="9" fill="none" stroke="${c.accent}" stroke-opacity="0.25" stroke-width="3"/>
<rect x="1273" y="493" width="304" height="36" rx="7" fill="none" stroke="${c.accent}" stroke-width="1.5"/>
<rect x="1167" y="104" width="58" height="36" fill="${c.base}"/>
<rect x="1182" y="106" width="31" height="31" rx="6" fill="${c.tint}"/>
<path data-name="icon-box" transform="translate(1189 113) scale(0.75)" d="M8 3H3v5M16 3h5v5M3 16v5h5M16 21h5v-5" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<rect x="1008" y="147.3" width="216" height="58.2" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="1009" y="147.85" width="214" height="56.9" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="1010" y="148.4" width="212" height="55.6" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="1011" y="148.95" width="210" height="54.3" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="1012" y="149.5" width="208" height="53" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="1013" y="150.05" width="206" height="51.7" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="1014" y="150.6" width="204" height="50.4" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="1015" y="151.15" width="202" height="49.1" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="1016" y="151.7" width="200" height="47.8" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="1017" y="152.25" width="198" height="46.5" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="1018" y="152.8" width="196" height="45.2" rx="15" fill="#000e20" fill-opacity="0.005"/>
<rect x="1019" y="153.35" width="194" height="43.9" rx="14" fill="#000e20" fill-opacity="0.005"/>
<rect x="1020" y="153.9" width="192" height="42.6" rx="13" fill="#000e20" fill-opacity="0.005"/>
<rect x="1021" y="154.45" width="190" height="41.3" rx="12" fill="#000e20" fill-opacity="0.005"/>
<rect x="1022" y="150" width="188" height="40" rx="11" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="1116" y="174.537" text-anchor="middle" font-size="13" font-weight="530" fill="${c.body}">放大图表   ·   再按还原</text>
<g data-name="topactions">
<rect x="1260" y="6" width="338" height="56" fill="${c.base}"/>
<g data-name="action · 导出">
<rect x="1276" y="15" width="108" height="38" rx="8" fill="${c.soft}" stroke="${c.edge}" stroke-width="1"/>
<text x="1330" y="38.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.subtle}">导出</text>
</g>
<g data-name="action · 开始拟合">
<g data-name="btn · 开始拟合">
<rect x="1397" y="15" width="178" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-play" transform="translate(1444.5 25.5) scale(0.708)" d="M6 4l13 8-13 8z" fill="${c.primary}" stroke="${c.primary}" stroke-width="2"/>
<text x="1498" y="38.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">开始拟合</text>
</g>
</g>
</g>
`;

// 画布放大与还原
sheets["zoom"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-1}}
<g data-name="graph">
${c.dark ? `` : `<rect x="273" y="90" width="958" height="860" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="860" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="860" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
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
<path d="M356 246.78L1198 246.78" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="251.317" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁰</text>
<path d="M356 321.092L1198 321.092" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="325.629" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻¹</text>
<path d="M356 395.404L1198 395.404" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="399.941" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻²</text>
<path d="M356 469.716L1198 469.716" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="474.253" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻³</text>
<path d="M356 544.028L1198 544.028" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="548.565" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻⁴</text>
<path d="M356 618.339L1198 618.339" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="622.876" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻⁵</text>
<path d="M356 692.651L1198 692.651" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="697.188" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻⁶</text>
<path d="M356 766.963L1198 766.963" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="771.5" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻⁷</text>
<path d="M356 841.275L1198 841.275" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="845.812" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻⁸</text>
<path d="M356 223L356 871" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="356" y="896.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">0</text>
<path d="M426.167 223L426.167 871" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="426.167" y="896.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">1</text>
<path d="M496.333 223L496.333 871" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="496.333" y="896.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">2</text>
<path d="M566.5 223L566.5 871" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="566.5" y="896.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">3</text>
<path d="M636.667 223L636.667 871" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="636.667" y="896.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">4</text>
<path d="M706.833 223L706.833 871" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="706.833" y="896.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">5</text>
<path d="M777 223L777 871" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="777" y="896.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">6</text>
<path d="M847.167 223L847.167 871" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="847.167" y="896.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">7</text>
<path d="M917.333 223L917.333 871" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="917.333" y="896.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">8</text>
<path d="M987.5 223L987.5 871" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="987.5" y="896.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">9</text>
<path d="M1057.667 223L1057.667 871" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="1057.667" y="896.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">10</text>
<path d="M1127.833 223L1127.833 871" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="1127.833" y="896.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">11</text>
<path d="M1198 223L1198 871" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="1198" y="896.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">12</text>
<path d="M356 223L356 871" fill="none" stroke="${c.edge}" stroke-width="1.15"/>
<path d="M356 871L1198 871" fill="none" stroke="${c.edge}" stroke-width="1.15"/>
<g transform="translate(302 547)">
<g transform="rotate(-90)">
<text x="0" y="4.886" text-anchor="middle" font-size="14" font-weight="520" fill="${c.body}">反射率 R</text>
</g></g>
<text x="777" y="927.886" text-anchor="middle" font-size="14" font-weight="520" fill="${c.body}">散射角 2θ  (°)</text>
<defs><clipPath id="xf-zoom-3"><rect x="354" y="223" width="846" height="648" rx="0"/></clipPath></defs>
<g clip-path="url(#xf-zoom-3)">
<path data-name="观测点" d="{{p68}}" fill="none" stroke="${c.blue}" stroke-opacity="0.85" stroke-width="4.8"/>
<polyline points="{{p69}}" fill="none" stroke="${c.orange}" stroke-width="1.75"/>
</g>
<path d="M718.205 223L718.205 871" fill="none" stroke="${c.body}" stroke-opacity="0.57" stroke-width="1" stroke-dasharray="4 4"/>
<path d="M356 522.64L1198 522.64" fill="none" stroke="${c.body}" stroke-opacity="0.42" stroke-width="1" stroke-dasharray="4 4"/>
<circle cx="718.205" cy="522.64" r="10" fill="${c.blue}" fill-opacity="0.14"/>
<circle cx="718.205" cy="522.64" r="4.5" fill="${c.blue}" stroke="${c.base}" stroke-width="2"/>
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
{{common-inspector-10}}
<rect x="1146" y="95" width="74" height="53" fill="${c.base}"/>
<g data-name="btn · 还原">
<rect x="1143" y="105" width="72" height="34" rx="8" fill="${c.tint}"/>
<text x="1179" y="126.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.accent}">还原</text>
</g>
`;

// 最小窗口布局
sheets["compact"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
<g transform="translate(164 154)">
<rect x="-12" y="0" width="1296" height="705" rx="23" fill="#0c1d29" fill-opacity="0.005"/>
<rect x="-11" y="0.5" width="1294" height="704" rx="22" fill="#0c1d29" fill-opacity="0.005"/>
<rect x="-10" y="1" width="1292" height="703" rx="21" fill="#0c1d29" fill-opacity="0.005"/>
<rect x="-9" y="1.5" width="1290" height="702" rx="20" fill="#0c1d29" fill-opacity="0.005"/>
<rect x="-8" y="2" width="1288" height="701" rx="19" fill="#0c1d29" fill-opacity="0.005"/>
<rect x="-7" y="2.5" width="1286" height="700" rx="18" fill="#0c1d29" fill-opacity="0.005"/>
<rect x="-6" y="3" width="1284" height="699" rx="17" fill="#0c1d29" fill-opacity="0.005"/>
<rect x="-5" y="3.5" width="1282" height="698" rx="16" fill="#0c1d29" fill-opacity="0.005"/>
<rect x="-4" y="4" width="1280" height="697" rx="15" fill="#0c1d29" fill-opacity="0.005"/>
<rect x="-3" y="4.5" width="1278" height="696" rx="14" fill="#0c1d29" fill-opacity="0.005"/>
<rect x="-2" y="5" width="1276" height="695" rx="13" fill="#0c1d29" fill-opacity="0.005"/>
<rect x="-1" y="5.5" width="1274" height="694" rx="12" fill="#0c1d29" fill-opacity="0.005"/>
<defs><clipPath id="xf-compact-1"><rect x="0" y="0" width="1272" height="693" rx="10"/></clipPath></defs>
<g clip-path="url(#xf-compact-1)">
<rect x="0" y="0" width="1272" height="693" fill="${c.bg}"/>
<rect x="0" y="0" width="1272" height="55" fill="${c.base}"/>
<rect x="0" y="56" width="200" height="608" fill="${c.base}"/>
<rect x="1001" y="56" width="271" height="608" fill="${c.base}"/>
<g data-name="logo">
<g transform="translate(16 13)">
<g transform="scale(0.906 0.906)">
<polygon points="0 22 16 14 32 22 16 30" fill="${c.dark ? `#086e73` : `#145762`}"/>
<polygon points="0 16 16 8 32 16 16 24" fill="#10968b"/>
<polygon points="0 10 16 2 32 10 16 18" fill="#39c1ae"/>
<polyline points="6 4 16 11 31 0" fill="none" stroke="#f4aa57" stroke-width="2.4"/>
</g></g>
</g>
<text x="55" y="34.282" text-anchor="start" font-size="18" font-weight="650" fill="${c.ink}">XRR Fitter</text>
<text x="214" y="32.886" text-anchor="start" font-size="14" font-weight="570" fill="${c.body}">多层膜分析</text>
<g data-name="tabs">
<rect x="502" y="11" width="212" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="505" y="14" width="103" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="556.5" y="31.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">独立拟合</text>
<text x="659.5" y="31.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">联合拟合</text>
</g>
<g data-name="btn · 导出">
<rect x="1013" y="10" width="91" height="35" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-down" transform="translate(1031 19) scale(0.708)" d="M12 3v12m-5-5 5 5 5-5M3 15v4q0 2 2 2h14q2 0 2-2v-4" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1070.5" y="32.386" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">导出</text>
</g>
<g data-name="btn · 开始拟合">
<rect x="1117" y="10" width="139" height="35" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-play" transform="translate(1145 19) scale(0.708)" d="M6 4l13 8-13 8z" fill="${c.primary}" stroke="${c.primary}" stroke-width="2"/>
<text x="1198.5" y="32.386" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">开始拟合</text>
</g>
<text x="15" y="94.584" text-anchor="start" font-size="16" font-weight="580" fill="${c.ink}">数据集</text>
<path data-name="icon-plus" transform="translate(162.5 80.5) scale(0.708)" d="M5 12h14M12 5v14" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<rect x="10" y="115" width="181" height="36" rx="7" fill="${c.tint}"/>
<circle cx="25" cy="133" r="4" fill="${c.blue}"/>
<text x="40" y="137.886" text-anchor="start" font-size="14" font-weight="540" fill="${c.body}">mo-si-periodic</text>
<circle cx="25" cy="175" r="4" fill="${c.lav}"/>
<text x="40" y="179.886" text-anchor="start" font-size="14" font-weight="540" fill="${c.body}">single-layer</text>
<path d="M15 210L184 210" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path data-name="icon-database" transform="translate(20 242) scale(0.75)" d="M4 6a8 3 0 1 0 16 0 8 3 0 1 0-16 0 M4 6v12a8 3 0 0 0 16 0V6M4 12a8 3 0 0 0 16 0" fill="none" stroke="${c.mute}" stroke-width="1.85"/>
<text x="50" y="255.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">测量数据</text>
<path data-name="icon-stack" transform="translate(20 290) scale(0.75)" d="m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5" fill="none" stroke="${c.mute}" stroke-width="1.85"/>
<text x="50" y="303.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">样品结构</text>
<rect x="10" y="327" width="181" height="40" rx="7" fill="${c.tint}"/>
<path data-name="icon-setting" transform="translate(20 338) scale(0.75)" d="M3 7h5M12 7h9M3 17h10M17 17h4 M12 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0M17 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="50" y="351.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.accent}">参数与约束</text>
<path data-name="icon-activity" transform="translate(20 386) scale(0.75)" d="M2 12h5l3-8 4 16 3-8h5" fill="none" stroke="${c.mute}" stroke-width="1.85"/>
<text x="50" y="399.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">拟合进度</text>
<path data-name="icon-chart" transform="translate(20 434) scale(0.75)" d="M3 4v16h18 M6 15l5-6 4 3 6-8" fill="none" stroke="${c.mute}" stroke-width="1.85"/>
<text x="50" y="447.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">拟合结果</text>
<path data-name="icon-bell" transform="translate(20 482) scale(0.75)" d="M2 19c7 0 5-15 10-15s3 15 10 15M12 8v2m0 3v2m0 3v2" fill="none" stroke="${c.mute}" stroke-width="1.85"/>
<text x="50" y="495.886" text-anchor="start" font-size="14" font-weight="550" fill="${c.body}">不确定度</text>
${c.dark ? `` : `<rect x="211" y="70" width="779" height="329" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="212" y="69" width="777" height="329" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="212" y="68" width="777" height="329" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="230" y="101.584" text-anchor="start" font-size="16" font-weight="620" fill="${c.ink}">反射率曲线</text>
<path d="M385 96L403 96" fill="none" stroke="${c.blue}" stroke-width="2.5"/>
<text x="411" y="100.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">观测</text>
<path d="M476 96L494 96" fill="none" stroke="${c.orange}" stroke-width="2.5"/>
<text x="502" y="100.537" text-anchor="start" font-size="13" font-weight="490" fill="${c.body}">模型</text>
<g data-name="tabs">
<rect x="754" y="80" width="221" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="757" y="83" width="71.667" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="792.833" y="100.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">对数 R</text>
<text x="864.5" y="100.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">原始强度</text>
<text x="936.167" y="100.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">qz⁴ · R</text>
</g>
<g data-name="plotgrid">
<path d="M294 128L294 326" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="294" y="351.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">0</text>
<path d="M405.333 128L405.333 326" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="405.333" y="351.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">2</text>
<path d="M516.667 128L516.667 326" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="516.667" y="351.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">4</text>
<path d="M628 128L628 326" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="628" y="351.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">6</text>
<path d="M739.333 128L739.333 326" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="739.333" y="351.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">8</text>
<path d="M850.667 128L850.667 326" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="850.667" y="351.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">10</text>
<path d="M962 128L962 326" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="962" y="351.537" text-anchor="middle" font-size="13" font-weight="500" fill="${c.mute}">12</text>
<path d="M294 326L962 326" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="281" y="330.537" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">10⁻⁸</text>
<path d="M294 278.289L962 278.289" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="281" y="282.826" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">10⁻⁶</text>
<path d="M294 230.578L962 230.578" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="281" y="235.115" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">10⁻⁴</text>
<path d="M294 182.867L962 182.867" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="281" y="187.404" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">10⁻²</text>
<path d="M294 135.157L962 135.157" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="281" y="139.694" text-anchor="end" font-size="13" font-weight="480" fill="${c.mute}">10⁰</text>
<path d="M294 128L294 326" fill="none" stroke="${c.edge}" stroke-width="1"/>
<path d="M294 326L962 326" fill="none" stroke="${c.edge}" stroke-width="1"/>
<text x="628" y="385.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">散射角 2θ  (°)</text>
<g transform="translate(228 227)">
<g transform="rotate(-90)">
<text x="0" y="4.886" text-anchor="middle" font-size="14" font-weight="530" fill="${c.body}">反射率 R</text>
</g></g>
</g>
<path data-name="观测点" d="{{p70}}" fill="none" stroke="${c.blue}" stroke-opacity="0.87" stroke-width="3.3"/>
<polyline points="{{p71}}" fill="none" stroke="${c.orange}" stroke-width="1.4"/>
${c.dark ? `` : `<rect x="211" y="411" width="779" height="242" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="212" y="410" width="777" height="242" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="212" y="409" width="777" height="242" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="230" y="443.584" text-anchor="start" font-size="16" font-weight="580" fill="${c.ink}">参数表</text>
<g data-name="tabs">
<rect x="345" y="422" width="243" height="32" rx="7" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="348" y="425" width="79" height="26" rx="5" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<text x="387.5" y="442.537" text-anchor="middle" font-size="13" font-weight="600" fill="${c.accent}">初值与界限</text>
<text x="466.5" y="442.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">共享</text>
<text x="545.5" y="442.537" text-anchor="middle" font-size="13" font-weight="450" fill="${c.mute}">约束</text>
</g>
<g data-name="table">
<rect x="230" y="470" width="740" height="164" rx="8" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<rect x="231" y="471" width="738" height="37" rx="7" fill="${c.soft}"/>
<text x="244" y="493.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">膜层</text>
<text x="360" y="493.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">物理量</text>
<text x="635" y="493.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">初值</text>
<text x="753" y="493.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">下限</text>
<text x="871" y="493.537" text-anchor="end" font-size="13" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">上限</text>
<text x="899" y="493.537" text-anchor="start" font-size="13" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">拟合</text>
<path d="M231 508L969 508" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="244" y="533.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo</text>
<text x="360" y="533.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">厚度  (nm)</text>
<text x="635" y="533.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">2.800</text>
<text x="753" y="533.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.200</text>
<text x="871" y="533.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">1334.05</text>
<g data-name="check">
<rect x="920.5" y="522" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(921.5 523) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
<path d="M231 550L969 550" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="244" y="575.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo</text>
<text x="360" y="575.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">粗糙度  (nm)</text>
<text x="635" y="575.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.300</text>
<text x="753" y="575.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">0.000</text>
<text x="871" y="575.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">5.000</text>
<g data-name="check">
<rect x="920.5" y="564" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(921.5 565) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
<rect x="231" y="592" width="738" height="42" fill="${c.tint}"/>
<rect x="230" y="598" width="3" height="30" rx="1" fill="${c.accent}"/>
<path d="M231 592L969 592" fill="none" stroke="${c.grid}" stroke-width="1"/>
<text x="244" y="617.886" text-anchor="start" font-size="14" font-weight="550" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">Mo</text>
<text x="360" y="617.886" text-anchor="start" font-size="14" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">密度  (g/cm³)</text>
<text x="635" y="617.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">9.869</text>
<text x="753" y="617.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">5.140</text>
<text x="871" y="617.886" text-anchor="end" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">11.308</text>
<g data-name="check">
<rect x="920.5" y="606" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(921.5 607) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
</g>
<text x="1020" y="96.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">拟合设置</text>
<g data-name="inp · 噪声模型">
<text x="1020" y="147.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">噪声模型</text>
<rect x="1020" y="160" width="229" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1032" y="183.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">稳健对数</text>
<path data-name="icon-chev" transform="translate(1223.5 171.5) scale(0.625)" d="m6 9 6 6 6-6" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
</g>
<g data-name="inp · 下限">
<text x="1020" y="248.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">下限</text>
<rect x="1020" y="261" width="104" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1032" y="284.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">0.08</text>
<text x="1112" y="284.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">°</text>
</g>
<g data-name="inp · 上限">
<text x="1142" y="248.886" text-anchor="start" font-size="14" font-weight="525" fill="${c.body}">上限</text>
<rect x="1142" y="261" width="107" height="38" rx="7" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="1154" y="284.886" text-anchor="start" font-size="14" font-weight="490" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">12.00</text>
<text x="1237" y="284.537" text-anchor="end" font-size="13" font-weight="470" fill="${c.mute}">°</text>
</g>
<text x="1020" y="359.886" text-anchor="start" font-size="14" font-weight="450" fill="${c.body}">高级选项</text>
<g data-name="switch">
<rect x="1215" y="346" width="32" height="18" rx="9" fill="${c.accent}"/>
<circle cx="1238" cy="355" r="6.8" fill="${c.base}"/>
</g>
<path d="M1019 402L1250 402" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="1020" y="451.235" text-anchor="start" font-size="15" font-weight="560" fill="${c.ink}">Mo / Si   ·   20 周期</text>
<text x="1020" y="489.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">140.00 nm   ·   13 个自由参数</text>
<g data-name="action · 编辑结构">
<g data-name="btn · 编辑结构">
<rect x="1020" y="592" width="230" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<path data-name="icon-stack" transform="translate(1093.5 602.5) scale(0.708)" d="m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5" fill="none" stroke="${c.body}" stroke-width="2"/>
<text x="1147" y="615.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">编辑结构</text>
</g>
</g>
<rect x="0" y="665" width="1272" height="28" fill="${c.base}"/>
<path data-name="icon-shield" transform="translate(12 673) scale(0.583)" d="M12 2 4 5v6q0 7 8 11 8-4 8-11V5zM8 12l3 3 5-6" fill="none" stroke="${c.green}" stroke-width="1.85"/>
<text x="34" y="684.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">源文件已校验</text>
<text x="1204" y="684.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">就绪</text>
</g>
</g>
<text x="800" y="905.235" text-anchor="middle" font-size="15" font-weight="500" fill="${c.mute}">1272 × 693    /    最小窗口</text>
`;

// 反射率与 SLD 同屏
sheets["dual"] = c => `
${c.dark ? `<rect width="1600" height="1000" fill="#0A131D"/>` : `<rect width="1600" height="1000" fill="#F0F4F7"/>`}
{{common-shell-1}}
<g data-name="graph">
${c.dark ? `` : `<rect x="273" y="90" width="958" height="444" rx="13" fill="#183d54" fill-opacity="0.027"/>
<rect x="274" y="89" width="956" height="444" rx="12" fill="#163854" fill-opacity="0.03"/>`}
<rect x="274" y="88" width="956" height="444" rx="12" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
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
<path d="M356 231.514L1198 231.514" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="236.051" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁰</text>
<path d="M356 258.119L1198 258.119" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="262.656" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻¹</text>
<path d="M356 284.725L1198 284.725" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="289.262" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻²</text>
<path d="M356 311.33L1198 311.33" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="315.867" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻³</text>
<path d="M356 337.936L1198 337.936" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="342.473" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻⁴</text>
<path d="M356 364.541L1198 364.541" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="369.078" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻⁵</text>
<path d="M356 391.147L1198 391.147" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="395.684" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻⁶</text>
<path d="M356 417.752L1198 417.752" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="422.289" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻⁷</text>
<path d="M356 444.358L1198 444.358" fill="none" stroke="${c.grid}" stroke-width="0.95"/>
<text x="343" y="448.895" text-anchor="end" font-size="13" font-weight="500" fill="${c.mute}">10⁻⁸</text>
<path d="M356 223L356 455" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="356" y="480.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">0</text>
<path d="M426.167 223L426.167 455" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="426.167" y="480.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">1</text>
<path d="M496.333 223L496.333 455" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="496.333" y="480.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">2</text>
<path d="M566.5 223L566.5 455" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="566.5" y="480.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">3</text>
<path d="M636.667 223L636.667 455" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="636.667" y="480.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">4</text>
<path d="M706.833 223L706.833 455" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="706.833" y="480.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">5</text>
<path d="M777 223L777 455" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="777" y="480.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">6</text>
<path d="M847.167 223L847.167 455" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="847.167" y="480.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">7</text>
<path d="M917.333 223L917.333 455" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="917.333" y="480.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">8</text>
<path d="M987.5 223L987.5 455" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="987.5" y="480.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">9</text>
<path d="M1057.667 223L1057.667 455" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="1057.667" y="480.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">10</text>
<path d="M1127.833 223L1127.833 455" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="1127.833" y="480.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">11</text>
<path d="M1198 223L1198 455" fill="none" stroke="${c.grid}" stroke-width="0.9"/>
<text x="1198" y="480.537" text-anchor="middle" font-size="13" font-weight="480" fill="${c.mute}">12</text>
<path d="M356 223L356 455" fill="none" stroke="${c.edge}" stroke-width="1.15"/>
<path d="M356 455L1198 455" fill="none" stroke="${c.edge}" stroke-width="1.15"/>
<g transform="translate(302 339)">
<g transform="rotate(-90)">
<text x="0" y="4.886" text-anchor="middle" font-size="14" font-weight="520" fill="${c.body}">反射率 R</text>
</g></g>
<text x="777" y="511.886" text-anchor="middle" font-size="14" font-weight="520" fill="${c.body}">散射角 2θ  (°)</text>
<defs><clipPath id="xf-dual-3"><rect x="354" y="223" width="846" height="232" rx="0"/></clipPath></defs>
<g clip-path="url(#xf-dual-3)">
<path data-name="观测点" d="{{p72}}" fill="none" stroke="${c.blue}" stroke-opacity="0.85" stroke-width="4.8"/>
<polyline points="{{p73}}" fill="none" stroke="${c.orange}" stroke-width="1.75"/>
</g>
</g>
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
<defs><clipPath id="xf-dual-4"><rect x="356" y="657" width="842" height="215" rx="0"/></clipPath></defs>
<g clip-path="url(#xf-dual-4)">
<defs><linearGradient id="xf-dual-5" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="658" y2="871">
<stop offset="0" stop-color="${c.accent}" stop-opacity="0.18"/>
<stop offset="1" stop-color="${c.accent}" stop-opacity="0.01"/>
</linearGradient></defs>
<polygon points="{{p11}}" fill="url(#xf-dual-5)"/>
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
<g data-name="inspector">
<text x="1273" y="111.282" text-anchor="start" font-size="18" font-weight="620" fill="${c.ink}">样品模型</text>
<path data-name="icon-more" transform="translate(1556 94) scale(0.833)" d="M5 12h.1M12 12h.1M19 12h.1" fill="none" stroke="${c.mute}" stroke-width="3.3"/>
<text x="1273" y="147.235" text-anchor="start" font-size="15" font-weight="520" fill="${c.body}">Mo / Si  周期多层膜</text>
<rect x="1525" y="130.5" width="52" height="23" rx="11.5" fill="${c.tint}"/>
<text x="1551" y="146.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.accent}">× 20</text>
<g data-name="sample">
<rect x="1272" y="165" width="306" height="154" rx="10" fill="${c.soft}" stroke="${c.stroke}" stroke-width="1"/>
<defs><clipPath id="xf-dual-6"><rect x="1272" y="165" width="306" height="154" rx="10"/></clipPath></defs>
<g clip-path="url(#xf-dual-6)">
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
<defs><linearGradient id="xf-dual-7" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="44" y2="44">
<stop offset="0" stop-color="#657f96"/>
<stop offset="1" stop-color="#91a7b9"/>
</linearGradient></defs>
<polygon points="-80 44 0 69 0 83 -80 58" fill="url(#xf-dual-7)" stroke="#425d75" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-dual-8" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="44" y2="44">
<stop offset="0" stop-color="#425d75"/>
<stop offset="1" stop-color="#657f96"/>
</linearGradient></defs>
<polygon points="80 44 0 69 0 83 80 58" fill="url(#xf-dual-8)" stroke="#425d75" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-dual-9" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="28" y2="71">
<stop offset="0" stop-color="#acc0ce"/>
<stop offset="0.5" stop-color="#91a7b9"/>
<stop offset="1" stop-color="#acc0ce"/>
</linearGradient></defs>
<polygon points="0 19 80 44 0 69 -80 44" fill="url(#xf-dual-9)" stroke="#acc0ce" stroke-opacity="0.96" stroke-width="0.8"/>
<polyline points="-80 44 0 69 80 44" fill="none" stroke="#f0fffd" stroke-opacity="0.74" stroke-width="0.85"/>
<path d="M0 69L0 83" fill="none" stroke="#ffffff" stroke-opacity="0.38" stroke-width="0.8"/>
<defs><linearGradient id="xf-dual-10" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="33" y2="33">
<stop offset="0" stop-color="#679fc7"/>
<stop offset="1" stop-color="#87bad9"/>
</linearGradient></defs>
<polygon points="-80 33 0 58 0 66 -80 41" fill="url(#xf-dual-10)" stroke="#477aa6" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-dual-11" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="33" y2="33">
<stop offset="0" stop-color="#477aa6"/>
<stop offset="1" stop-color="#679fc7"/>
</linearGradient></defs>
<polygon points="80 33 0 58 0 66 80 41" fill="url(#xf-dual-11)" stroke="#477aa6" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-dual-12" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="17" y2="60">
<stop offset="0" stop-color="#c0ddf3"/>
<stop offset="0.5" stop-color="#87bad9"/>
<stop offset="1" stop-color="#c0ddf3"/>
</linearGradient></defs>
<polygon points="0 8 80 33 0 58 -80 33" fill="url(#xf-dual-12)" stroke="#c0ddf3" stroke-opacity="0.96" stroke-width="0.8"/>
<polyline points="-80 33 0 58 80 33" fill="none" stroke="#f0fffd" stroke-opacity="0.74" stroke-width="0.85"/>
<path d="M0 58L0 66" fill="none" stroke="#ffffff" stroke-opacity="0.38" stroke-width="0.8"/>
<defs><linearGradient id="xf-dual-13" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="22" y2="22">
<stop offset="0" stop-color="#168986"/>
<stop offset="1" stop-color="#21adab"/>
</linearGradient></defs>
<polygon points="-80 22 0 47 0 55 -80 30" fill="url(#xf-dual-13)" stroke="#076c76" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-dual-14" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="22" y2="22">
<stop offset="0" stop-color="#076c76"/>
<stop offset="1" stop-color="#168986"/>
</linearGradient></defs>
<polygon points="80 22 0 47 0 55 80 30" fill="url(#xf-dual-14)" stroke="#076c76" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-dual-15" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="6" y2="49">
<stop offset="0" stop-color="#7de2d2"/>
<stop offset="0.5" stop-color="#21adab"/>
<stop offset="1" stop-color="#7de2d2"/>
</linearGradient></defs>
<polygon points="0 -3 80 22 0 47 -80 22" fill="url(#xf-dual-15)" stroke="#7de2d2" stroke-opacity="0.96" stroke-width="0.8"/>
<polyline points="-80 22 0 47 80 22" fill="none" stroke="#f0fffd" stroke-opacity="0.74" stroke-width="0.85"/>
<path d="M0 47L0 55" fill="none" stroke="#ffffff" stroke-opacity="0.38" stroke-width="0.8"/>
<defs><linearGradient id="xf-dual-16" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="11" y2="11">
<stop offset="0" stop-color="#679fc7"/>
<stop offset="1" stop-color="#87bad9"/>
</linearGradient></defs>
<polygon points="-80 11 0 36 0 44 -80 19" fill="url(#xf-dual-16)" stroke="#477aa6" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-dual-17" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="11" y2="11">
<stop offset="0" stop-color="#477aa6"/>
<stop offset="1" stop-color="#679fc7"/>
</linearGradient></defs>
<polygon points="80 11 0 36 0 44 80 19" fill="url(#xf-dual-17)" stroke="#477aa6" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-dual-18" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="-5" y2="38">
<stop offset="0" stop-color="#c0ddf3"/>
<stop offset="0.5" stop-color="#87bad9"/>
<stop offset="1" stop-color="#c0ddf3"/>
</linearGradient></defs>
<polygon points="0 -14 80 11 0 36 -80 11" fill="url(#xf-dual-18)" stroke="#c0ddf3" stroke-opacity="0.96" stroke-width="0.8"/>
<polyline points="-80 11 0 36 80 11" fill="none" stroke="#f0fffd" stroke-opacity="0.74" stroke-width="0.85"/>
<path d="M0 36L0 44" fill="none" stroke="#ffffff" stroke-opacity="0.38" stroke-width="0.8"/>
<defs><linearGradient id="xf-dual-19" gradientUnits="userSpaceOnUse" x1="-80" x2="0" y1="0" y2="0">
<stop offset="0" stop-color="#168986"/>
<stop offset="1" stop-color="#21adab"/>
</linearGradient></defs>
<polygon points="-80 0 0 25 0 33 -80 8" fill="url(#xf-dual-19)" stroke="#076c76" stroke-opacity="0.55" stroke-width="0.6"/>
<defs><linearGradient id="xf-dual-20" gradientUnits="userSpaceOnUse" x1="0" x2="80" y1="0" y2="0">
<stop offset="0" stop-color="#076c76"/>
<stop offset="1" stop-color="#168986"/>
</linearGradient></defs>
<polygon points="80 0 0 25 0 33 80 8" fill="url(#xf-dual-20)" stroke="#076c76" stroke-opacity="0.5" stroke-width="0.6"/>
<defs><linearGradient id="xf-dual-21" gradientUnits="userSpaceOnUse" x1="-60" x2="40" y1="-16" y2="27">
<stop offset="0" stop-color="#7de2d2"/>
<stop offset="0.5" stop-color="#21adab"/>
<stop offset="1" stop-color="#7de2d2"/>
</linearGradient></defs>
<polygon points="0 -25 80 0 0 25 -80 0" fill="url(#xf-dual-21)" stroke="#7de2d2" stroke-opacity="0.96" stroke-width="0.8"/>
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
<rect x="735" y="537" width="34" height="5" rx="2" fill="${c.edge}"/>
<rect x="1261" y="765" width="328" height="192" fill="${c.base}"/>
<text x="1273" y="799.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">画布布局</text>
<text x="1273" y="842.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.body}">反射率曲线</text>
<g data-name="switch">
<rect x="1542" y="829" width="32" height="18" rx="9" fill="${c.accent}"/>
<circle cx="1565" cy="838" r="6.8" fill="${c.base}"/>
</g>
<text x="1273" y="883.886" text-anchor="start" font-size="14" font-weight="500" fill="${c.body}">SLD 深度剖面</text>
<g data-name="switch">
<rect x="1542" y="870" width="32" height="18" rx="9" fill="${c.accent}"/>
<circle cx="1565" cy="879" r="6.8" fill="${c.base}"/>
</g>
<text x="1273" y="932.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">拖动中间的分隔条可调整图形高度。</text>
`;

// 关于 XRR Fitter
sheets["about"] = c => `
<g data-layer="backdrop">
{{work}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="442" y="235.3" width="716" height="542.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="443" y="235.85" width="714" height="540.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="444" y="236.4" width="712" height="539.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="445" y="236.95" width="710" height="538.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="446" y="237.5" width="708" height="537" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="447" y="238.05" width="706" height="535.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="448" y="238.6" width="704" height="534.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="449" y="239.15" width="702" height="533.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="450" y="239.7" width="700" height="531.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="451" y="240.25" width="698" height="530.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="452" y="240.8" width="696" height="529.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="453" y="241.35" width="694" height="527.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="454" y="241.9" width="692" height="526.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="455" y="242.45" width="690" height="525.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="456" y="238" width="688" height="524" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(488 238)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-info" transform="translate(10.5 36.5) scale(0.958)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">关于 XRR Fitter</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">X 射线反射率分析</text>
<path data-name="icon-x" transform="translate(595 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L656 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 448L656 448" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 关闭">
<g data-name="btn · 关闭">
<rect x="516" y="467" width="108" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="570" y="490.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">关闭</text>
</g>
</g>
<g data-name="logo">
<g transform="translate(15 137)">
<g transform="scale(2 2)">
<polygon points="0 22 16 14 32 22 16 30" fill="${c.dark ? `#086e73` : `#145762`}"/>
<polygon points="0 16 16 8 32 16 16 24" fill="#10968b"/>
<polygon points="0 10 16 2 32 10 16 18" fill="#39c1ae"/>
<polyline points="6 4 16 11 31 0" fill="none" stroke="#f4aa57" stroke-width="2.4"/>
</g></g>
</g>
<text x="105" y="164.772" text-anchor="start" font-size="28" font-weight="670" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">XRR Fitter</text>
<text x="106" y="195.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">版本 0.2.5</text>
<path d="M0 232L624 232" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="0" y="282.235" text-anchor="start" font-size="15" font-weight="490" fill="${c.body}">导入 .xy、.dat 或 .txt 测量数据，建立样品结构，拟合并导出结果。</text>
<text x="0" y="324.235" text-anchor="start" font-size="15" font-weight="490" fill="${c.body}">批量处理可在 Python 脚本中调用 xrr_fitter.api。</text>
<g data-name="btn · 用户手册（在线）">
<rect x="0" y="368" width="174" height="38" rx="8" fill="${c.tint}"/>
<path data-name="icon-doc" transform="translate(17.5 378.5) scale(0.708)" d="M5 3h9l5 5v13H5z M14 3v5h5M8 13h8M8 17h5" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="99" y="391.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.accent}">用户手册（在线）</text>
</g>
</g>
</g>
`;
