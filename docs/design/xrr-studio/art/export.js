// 结果导出

// 缺少区间证据
sheets["export-without"] = c => `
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
<text x="33" y="249.235" text-anchor="start" font-size="15" font-weight="510" fill="${c.body}">参数表（无置信区间）</text>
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
<rect x="3" y="503" width="14" height="14" rx="3.5" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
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
<text x="508" y="411.235" text-anchor="start" font-size="15" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#8aebd7">    "png"</text>
<text x="480" y="437.537" text-anchor="end" font-size="13" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#94adbf">10</text>
<text x="508" y="438.235" text-anchor="start" font-size="15" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#8aebd7">  ]</text>
<text x="480" y="464.537" text-anchor="end" font-size="13" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#94adbf">11</text>
<text x="508" y="465.235" text-anchor="start" font-size="15" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#8aebd7">}</text>
<g data-name="info">
${c.dark ? `<rect x="0" y="610" width="914" height="50" rx="8" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="0" y="610" width="914" height="50" rx="8" fill="#a15312" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 622.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.warn}" stroke-width="2"/>
<text x="39" y="639.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.warn}">该候选缺少区间证据。参数表保留数值，并在 sigma_unavailable_reason 列写明原因。</text>
</g>
</g>
</g>
`;

// 格式与清单联动
sheets["formats"] = c => `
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
<rect x="3" y="450" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(4 451) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
<text x="33" y="462.235" text-anchor="start" font-size="15" font-weight="510" fill="${c.body}">ORSO 反射率文件  .ort</text>
<g data-name="check">
<rect x="3" y="503" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(4 504) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
</g>
<text x="33" y="515.235" text-anchor="start" font-size="15" font-weight="510" fill="${c.body}">参数表  .csv</text>
<g data-name="check">
<rect x="3" y="556" width="14" height="14" rx="3.5" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<path data-name="icon-check" transform="translate(4 557) scale(0.5)" d="m4.5 12 5 5 10-11" fill="none" stroke="${c.primary}" stroke-width="2.8"/>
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
<text x="508" y="438.235" text-anchor="start" font-size="15" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#8aebd7">    "ort",</text>
<text x="480" y="464.537" text-anchor="end" font-size="13" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#94adbf">11</text>
<text x="508" y="465.235" text-anchor="start" font-size="15" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#8aebd7">    "csv",</text>
<text x="480" y="491.537" text-anchor="end" font-size="13" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#94adbf">12</text>
<text x="508" y="492.235" text-anchor="start" font-size="15" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#8aebd7">    "svg"</text>
<text x="480" y="518.537" text-anchor="end" font-size="13" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#94adbf">13</text>
<text x="508" y="519.235" text-anchor="start" font-size="15" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#8aebd7">  ]</text>
<text x="480" y="545.537" text-anchor="end" font-size="13" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#94adbf">14</text>
<text x="508" y="546.235" text-anchor="start" font-size="15" font-weight="450" font-family="Menlo, Consolas, monospace" fill="#8aebd7">}</text>
<g data-name="info">
${c.dark ? `<rect x="0" y="610" width="914" height="50" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="0" y="610" width="914" height="50" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 622.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="39" y="639.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">已增加 ORSO、CSV 与 SLD 矢量图。清单预览随格式选择同步更新。</text>
</g>
</g>
</g>
`;

// 不可导出
sheets["blocked"] = c => `
<g data-layer="backdrop">
{{invalid}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="451" y="295.3" width="698" height="422.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="452" y="295.85" width="696" height="420.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="453" y="296.4" width="694" height="419.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="454" y="296.95" width="692" height="418.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="455" y="297.5" width="690" height="417" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="456" y="298.05" width="688" height="415.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="457" y="298.6" width="686" height="414.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="458" y="299.15" width="684" height="413.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="459" y="299.7" width="682" height="411.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="460" y="300.25" width="680" height="410.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="461" y="300.8" width="678" height="409.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="462" y="301.35" width="676" height="407.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="463" y="301.9" width="674" height="406.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="464" y="302.45" width="672" height="405.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="465" y="298" width="670" height="404" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(497 298)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-info" transform="translate(10.5 36.5) scale(0.958)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">暂时无法导出</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">mo-si-periodic   /   候选选择</text>
<path data-name="icon-x" transform="translate(577 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L638 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 328L638 328" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 返回拟合结果">
<g data-name="btn · 返回拟合结果">
<rect x="482" y="347" width="124" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="544" y="370.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">返回拟合结果</text>
</g>
</g>
<g data-name="action · 关闭">
<g data-name="btn · 关闭">
<rect x="379" y="347" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="424.5" y="370.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">关闭</text>
</g>
</g>
<text x="0" y="150.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">缺少可用于导出的有效候选解</text>
<g data-name="info">
${c.dark ? `<rect x="0" y="186" width="606" height="82" rx="8" fill="#ffbd71" fill-opacity="0.13"/>` : `<rect x="0" y="186" width="606" height="82" rx="8" fill="#a15312" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 198.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.warn}" stroke-width="2"/>
<text x="39" y="220.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.warn}">当前选择的候选已失效。</text>
<text x="39" y="242.886" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.warn}">请检查结构和参数后重新拟合，再选择有效候选。</text>
</g>
</g>
</g>
`;

// 导出进度
sheets["exporting"] = c => `
<g data-layer="backdrop">
{{results}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="448" y="319.8" width="704" height="373.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="449" y="320.35" width="702" height="371.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="450" y="320.9" width="700" height="370.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="451" y="321.45" width="698" height="369.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="452" y="322" width="696" height="368" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="453" y="322.55" width="694" height="366.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="454" y="323.1" width="692" height="365.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="455" y="323.65" width="690" height="364.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="456" y="324.2" width="688" height="362.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="457" y="324.75" width="686" height="361.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="458" y="325.3" width="684" height="360.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="459" y="325.85" width="682" height="358.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="460" y="326.4" width="680" height="357.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="461" y="326.95" width="678" height="356.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="462" y="322.5" width="676" height="355" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(494 322.5)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-down" transform="translate(10.5 36.5) scale(0.958)" d="M12 3v12m-5-5 5 5 5-5M3 15v4q0 2 2 2h14q2 0 2-2v-4" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">正在导出结果</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">mo-si-periodic   /   候选解 01</text>
<path data-name="icon-x" transform="translate(583 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L644 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 279L644 279" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<text x="0" y="321.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">正在写入新目录，请稍候。</text>
<text x="0" y="151.584" text-anchor="start" font-size="16" font-weight="560" fill="${c.body}">正在导出 1 个数据集…</text>
<rect x="492" y="18" width="139" height="54" fill="${c.base}"/>
<rect x="0" y="185" width="612" height="7" rx="3" fill="${c.stroke}"/>
<rect x="133" y="185" width="188" height="7" rx="3" fill="${c.accent}"/>
<text x="0" y="234.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">Exports  /  run_003</text>
</g>
</g>
`;

// 导出失败
sheets["export-failed"] = c => `
<g data-layer="backdrop">
{{results}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="429" y="285.3" width="742" height="442.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="430" y="285.85" width="740" height="440.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="431" y="286.4" width="738" height="439.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="432" y="286.95" width="736" height="438.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="433" y="287.5" width="734" height="437" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="434" y="288.05" width="732" height="435.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="435" y="288.6" width="730" height="434.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="436" y="289.15" width="728" height="433.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="437" y="289.7" width="726" height="431.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="438" y="290.25" width="724" height="430.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="439" y="290.8" width="722" height="429.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="440" y="291.35" width="720" height="427.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="441" y="291.9" width="718" height="426.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="442" y="292.45" width="716" height="425.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="443" y="288" width="714" height="424" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(475 288)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-info" transform="translate(10.5 36.5) scale(0.958)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">导出失败</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">Exports  /  run_003  /  fit_result.xlsx</text>
<path data-name="icon-x" transform="translate(621 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L682 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 348L682 348" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 更换目录">
<g data-name="btn · 更换目录">
<rect x="542" y="367" width="108" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="596" y="390.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">更换目录</text>
</g>
</g>
<g data-name="action · 关闭">
<g data-name="btn · 关闭">
<rect x="439" y="367" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="484.5" y="390.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">关闭</text>
</g>
</g>
<g data-name="info">
${c.dark ? `<rect x="0" y="135" width="650" height="55" rx="8" fill="#ff9d98" fill-opacity="0.13"/>` : `<rect x="0" y="135" width="650" height="55" rx="8" fill="#b93e43" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 147.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.danger}" stroke-width="2"/>
<text x="39" y="167.386" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.danger}">PermissionError · [Errno 13] Permission denied</text>
</g>
<text x="0" y="243.235" text-anchor="start" font-size="15" font-weight="450" fill="${c.body}">无法写入目标文件，请检查目录权限或更换导出位置。</text>
<text x="0" y="293.537" text-anchor="start" font-size="13" font-weight="460" fill="${c.mute}">之前已发布的运行目录保持不变。</text>
</g>
</g>
`;

// 导出完成摘要
sheets["receipt"] = c => `
<g data-layer="backdrop">
{{results}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="331" y="123.3" width="938" height="766.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="332" y="123.85" width="936" height="764.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="333" y="124.4" width="934" height="763.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="334" y="124.95" width="932" height="762.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="335" y="125.5" width="930" height="761" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="336" y="126.05" width="928" height="759.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="337" y="126.6" width="926" height="758.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="338" y="127.15" width="924" height="757.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="339" y="127.7" width="922" height="755.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="340" y="128.25" width="920" height="754.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="341" y="128.8" width="918" height="753.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="342" y="129.35" width="916" height="751.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="343" y="129.9" width="914" height="750.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="344" y="130.45" width="912" height="749.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="345" y="126" width="910" height="748" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(377 126)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-ok" transform="translate(10.5 36.5) scale(0.958)" d="M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M8 12l3 3 5-6" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">导出完成</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">1 个数据集   /   已写入 11 个文件</text>
<path data-name="icon-x" transform="translate(817 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L878 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 672L878 672" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 打开目录">
<g data-name="btn · 打开目录">
<rect x="738" y="691" width="108" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="792" y="714.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">打开目录</text>
</g>
</g>
<g data-name="action · 关闭">
<g data-name="btn · 关闭">
<rect x="635" y="691" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="680.5" y="714.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">关闭</text>
</g>
</g>
<text x="0" y="714.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">清单记录选中的候选和运行配置</text>
<rect x="0" y="124" width="846" height="61" rx="9" fill="${c.tint}"/>
<path data-name="icon-folder" transform="translate(15.5 144.5) scale(0.792)" d="M2.5 6a2 2 0 012-2h5l2 3h8a2 2 0 012 2v9a2 2 0 01-2 2h-15a2 2 0 01-2-2z M3 11h18" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="50" y="159.584" text-anchor="start" font-size="16" font-weight="580" fill="${c.accent}">Exports   /   run_003</text>
<text x="0" y="231.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">运行目录</text>
${c.dark ? `<g data-name="badge · #A9BDCD">` : `<g data-name="badge · #597080">`}
${c.dark ? `<rect x="227" y="214" width="84" height="24" rx="12" fill="#a9bdcd" fill-opacity="0.13"/>` : `<rect x="227" y="214" width="84" height="24" rx="12" fill="#597080" fill-opacity="0.079"/>`}
<text x="269" y="230.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.mute}">2 个文件</text>
</g>
<path data-name="icon-doc" transform="translate(3.5 269.5) scale(0.708)" d="M5 3h9l5 5v13H5z M14 3v5h5M8 13h8M8 17h5" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="34" y="282.886" text-anchor="start" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">export_manifest.json</text>
<path data-name="icon-doc" transform="translate(428.5 269.5) scale(0.708)" d="M5 3h9l5 5v13H5z M14 3v5h5M8 13h8M8 17h5" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="459" y="282.886" text-anchor="start" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">compatibility_summary.xlsx</text>
<text x="0" y="347.933" text-anchor="start" font-size="17" font-weight="610" fill="${c.ink}">mo-si-periodic</text>
${c.dark ? `<g data-name="badge · #A9BDCD">` : `<g data-name="badge · #597080">`}
${c.dark ? `<rect x="227" y="330" width="84" height="24" rx="12" fill="#a9bdcd" fill-opacity="0.13"/>` : `<rect x="227" y="330" width="84" height="24" rx="12" fill="#597080" fill-opacity="0.079"/>`}
<text x="269" y="346.188" text-anchor="middle" font-size="12" font-weight="550" fill="${c.mute}">9 个文件</text>
</g>
<path data-name="icon-doc" transform="translate(3.5 385.5) scale(0.708)" d="M5 3h9l5 5v13H5z M14 3v5h5M8 13h8M8 17h5" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="34" y="398.886" text-anchor="start" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">fit_result.xlsx</text>
<path data-name="icon-doc" transform="translate(428.5 385.5) scale(0.708)" d="M5 3h9l5 5v13H5z M14 3v5h5M8 13h8M8 17h5" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="459" y="398.886" text-anchor="start" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">fit_result.json</text>
<path data-name="icon-doc" transform="translate(3.5 427.5) scale(0.708)" d="M5 3h9l5 5v13H5z M14 3v5h5M8 13h8M8 17h5" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="34" y="440.886" text-anchor="start" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">fit_overview.png</text>
<path data-name="icon-doc" transform="translate(428.5 427.5) scale(0.708)" d="M5 3h9l5 5v13H5z M14 3v5h5M8 13h8M8 17h5" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="459" y="440.886" text-anchor="start" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">residuals.png</text>
<path data-name="icon-doc" transform="translate(3.5 469.5) scale(0.708)" d="M5 3h9l5 5v13H5z M14 3v5h5M8 13h8M8 17h5" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="34" y="482.886" text-anchor="start" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">sld_profile.png</text>
<path data-name="icon-doc" transform="translate(428.5 469.5) scale(0.708)" d="M5 3h9l5 5v13H5z M14 3v5h5M8 13h8M8 17h5" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="459" y="482.886" text-anchor="start" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">run_log.txt</text>
<path data-name="icon-doc" transform="translate(3.5 511.5) scale(0.708)" d="M5 3h9l5 5v13H5z M14 3v5h5M8 13h8M8 17h5" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="34" y="524.886" text-anchor="start" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">parameters.csv</text>
<path data-name="icon-doc" transform="translate(428.5 511.5) scale(0.708)" d="M5 3h9l5 5v13H5z M14 3v5h5M8 13h8M8 17h5" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="459" y="524.886" text-anchor="start" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">sld_profile.svg</text>
<path data-name="icon-doc" transform="translate(3.5 553.5) scale(0.708)" d="M5 3h9l5 5v13H5z M14 3v5h5M8 13h8M8 17h5" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="34" y="566.886" text-anchor="start" font-size="14" font-weight="490" font-family="Menlo, Consolas, monospace" fill="${c.body}">fit_result.ort</text>
<g data-name="info">
${c.dark ? `<rect x="0" y="595" width="846" height="49" rx="8" fill="#56dfca" fill-opacity="0.13"/>` : `<rect x="0" y="595" width="846" height="49" rx="8" fill="#007b73" fill-opacity="0.079"/>`}
<path data-name="icon-info" transform="translate(11.5 607.5) scale(0.708)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="2"/>
<text x="39" y="624.386" text-anchor="start" font-size="14" font-weight="500" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">ORSO 文件中的置信度、种子和模型数据保存在 XRR Fitter 扩展字段中。</text>
</g>
</g>
</g>
`;
