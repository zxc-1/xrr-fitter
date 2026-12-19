// 确认与恢复

// 保存当前项目的更改
sheets["dirty"] = c => `
<g data-layer="backdrop">
{{work}}
</g>
<rect x="355" y="12" width="96" height="42" fill="${c.base}"/>
<circle cx="369" cy="34" r="4" fill="${c.orange}"/>
<text x="382" y="38.537" text-anchor="start" font-size="13" font-weight="450" fill="${c.warn}">未保存</text>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="464" y="317.3" width="672" height="378.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="465" y="317.85" width="670" height="376.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="466" y="318.4" width="668" height="375.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="467" y="318.95" width="666" height="374.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="468" y="319.5" width="664" height="373" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="469" y="320.05" width="662" height="371.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="470" y="320.6" width="660" height="370.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="471" y="321.15" width="658" height="369.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="472" y="321.7" width="656" height="367.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="473" y="322.25" width="654" height="366.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="474" y="322.8" width="652" height="365.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="475" y="323.35" width="650" height="363.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="476" y="323.9" width="648" height="362.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="477" y="324.45" width="646" height="361.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="478" y="320" width="644" height="360" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(510 320)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-doc" transform="translate(10.5 36.5) scale(0.958)" d="M5 3h9l5 5v13H5z M14 3v5h5M8 13h8M8 17h5" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">保存当前项目的更改？</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">多层膜分析   /   关闭项目</text>
<path data-name="icon-x" transform="translate(551 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L612 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 284L612 284" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 保存">
<g data-name="btn · 保存">
<rect x="472" y="303" width="108" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="526" y="326.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">保存</text>
</g>
</g>
<g data-name="action · 取消">
<g data-name="btn · 取消">
<rect x="369" y="303" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="414.5" y="326.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
</g>
<text x="1" y="147.584" text-anchor="start" font-size="16" font-weight="570" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">本次更改还没有保存。</text>
<text x="1" y="183.584" text-anchor="start" font-size="16" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">选择“不保存”会放弃本次修改。</text>
<text x="1" y="219.584" text-anchor="start" font-size="16" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">选择“取消”可留在当前工作区。</text>
<g data-name="action · 不保存">
<g data-name="btn · 不保存">
<rect x="0" y="303" width="99" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="49.5" y="326.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">不保存</text>
</g>
</g>
</g>
</g>
`;

// 恢复自动保存草稿
sheets["draft"] = c => `
<g data-layer="backdrop">
{{start}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="464" y="317.3" width="672" height="378.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="465" y="317.85" width="670" height="376.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="466" y="318.4" width="668" height="375.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="467" y="318.95" width="666" height="374.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="468" y="319.5" width="664" height="373" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="469" y="320.05" width="662" height="371.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="470" y="320.6" width="660" height="370.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="471" y="321.15" width="658" height="369.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="472" y="321.7" width="656" height="367.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="473" y="322.25" width="654" height="366.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="474" y="322.8" width="652" height="365.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="475" y="323.35" width="650" height="363.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="476" y="323.9" width="648" height="362.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="477" y="324.45" width="646" height="361.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="478" y="320" width="644" height="360" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(510 320)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-doc" transform="translate(10.5 36.5) scale(0.958)" d="M5 3h9l5 5v13H5z M14 3v5h5M8 13h8M8 17h5" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">恢复自动保存草稿？</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">上次会话   /   多层膜分析</text>
<path data-name="icon-x" transform="translate(551 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L612 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 284L612 284" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 恢复草稿">
<g data-name="btn · 恢复草稿">
<rect x="472" y="303" width="108" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="526" y="326.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">恢复草稿</text>
</g>
</g>
<g data-name="action · 暂不恢复">
<g data-name="btn · 暂不恢复">
<rect x="369" y="303" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="414.5" y="326.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">暂不恢复</text>
</g>
</g>
<text x="1" y="147.584" text-anchor="start" font-size="16" font-weight="570" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">发现一份未保存的草稿。</text>
<text x="1" y="183.584" text-anchor="start" font-size="16" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">恢复后可继续检查膜层和参数。</text>
<text x="1" y="219.584" text-anchor="start" font-size="16" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">保存前，磁盘上的原项目保持不变。</text>
</g>
</g>
`;

// 切换到联合拟合
sheets["mode-change"] = c => `
<g data-layer="backdrop">
{{results}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="464" y="317.3" width="672" height="378.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="465" y="317.85" width="670" height="376.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="466" y="318.4" width="668" height="375.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="467" y="318.95" width="666" height="374.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="468" y="319.5" width="664" height="373" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="469" y="320.05" width="662" height="371.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="470" y="320.6" width="660" height="370.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="471" y="321.15" width="658" height="369.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="472" y="321.7" width="656" height="367.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="473" y="322.25" width="654" height="366.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="474" y="322.8" width="652" height="365.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="475" y="323.35" width="650" height="363.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="476" y="323.9" width="648" height="362.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="477" y="324.45" width="646" height="361.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="478" y="320" width="644" height="360" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(510 320)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-info" transform="translate(10.5 36.5) scale(0.958)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">切换到联合拟合？</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">批量模式   /   独立 → 联合</text>
<path data-name="icon-x" transform="translate(551 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L612 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 284L612 284" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 清除并切换">
<rect x="470" y="303" width="110" height="38" rx="8" fill="${c.danger}"/>
<text x="525" y="326.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.primary}">清除并切换</text>
</g>
<g data-name="action · 取消">
<g data-name="btn · 取消">
<rect x="367" y="303" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="412.5" y="326.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
</g>
<text x="0" y="326.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">按 Esc 返回</text>
<text x="1" y="147.584" text-anchor="start" font-size="16" font-weight="570" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.danger}">将清除 2 个数据集的结果和检查点。</text>
<text x="1" y="183.584" text-anchor="start" font-size="16" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">切换后需要配置共享规则并重新拟合。</text>
<text x="1" y="219.584" text-anchor="start" font-size="16" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">可通过“编辑 › 撤销”恢复。</text>
<rect x="364" y="300" width="97" height="44" rx="9" fill="none" stroke="${c.accent}" stroke-opacity="0.25" stroke-width="3"/>
<rect x="367" y="303" width="91" height="38" rx="7" fill="none" stroke="${c.accent}" stroke-width="1.5"/>
</g>
</g>
`;

// 切换噪声模型
sheets["noise-change"] = c => `
<g data-layer="backdrop">
{{results}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="464" y="317.3" width="672" height="378.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="465" y="317.85" width="670" height="376.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="466" y="318.4" width="668" height="375.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="467" y="318.95" width="666" height="374.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="468" y="319.5" width="664" height="373" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="469" y="320.05" width="662" height="371.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="470" y="320.6" width="660" height="370.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="471" y="321.15" width="658" height="369.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="472" y="321.7" width="656" height="367.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="473" y="322.25" width="654" height="366.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="474" y="322.8" width="652" height="365.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="475" y="323.35" width="650" height="363.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="476" y="323.9" width="648" height="362.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="477" y="324.45" width="646" height="361.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="478" y="320" width="644" height="360" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(510 320)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-info" transform="translate(10.5 36.5) scale(0.958)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">切换噪声模型？</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">测量配置   /   稳健对数 → 高斯</text>
<path data-name="icon-x" transform="translate(551 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L612 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 284L612 284" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 清除并切换">
<rect x="470" y="303" width="110" height="38" rx="8" fill="${c.danger}"/>
<text x="525" y="326.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.primary}">清除并切换</text>
</g>
<g data-name="action · 取消">
<g data-name="btn · 取消">
<rect x="367" y="303" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="412.5" y="326.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
</g>
<text x="0" y="326.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">按 Esc 返回</text>
<text x="1" y="147.584" text-anchor="start" font-size="16" font-weight="570" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.danger}">将清除全部 2 个数据集的结果和检查点。</text>
<text x="1" y="183.584" text-anchor="start" font-size="16" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">请确认强度标准差来源，切换后重新拟合。</text>
<text x="1" y="219.584" text-anchor="start" font-size="16" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">可通过“编辑 › 撤销”恢复。</text>
<rect x="364" y="300" width="97" height="44" rx="9" fill="none" stroke="${c.accent}" stroke-opacity="0.25" stroke-width="3"/>
<rect x="367" y="303" width="91" height="38" rx="7" fill="none" stroke="${c.accent}" stroke-width="1.5"/>
</g>
</g>
`;

// 清除当前拟合结果
sheets["clear"] = c => `
<g data-layer="backdrop">
{{results}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="464" y="317.3" width="672" height="378.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="465" y="317.85" width="670" height="376.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="466" y="318.4" width="668" height="375.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="467" y="318.95" width="666" height="374.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="468" y="319.5" width="664" height="373" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="469" y="320.05" width="662" height="371.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="470" y="320.6" width="660" height="370.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="471" y="321.15" width="658" height="369.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="472" y="321.7" width="656" height="367.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="473" y="322.25" width="654" height="366.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="474" y="322.8" width="652" height="365.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="475" y="323.35" width="650" height="363.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="476" y="323.9" width="648" height="362.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="477" y="324.45" width="646" height="361.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="478" y="320" width="644" height="360" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(510 320)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-info" transform="translate(10.5 36.5) scale(0.958)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">清除当前拟合结果？</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">mo-si-periodic   /   当前数据集</text>
<path data-name="icon-x" transform="translate(551 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L612 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 284L612 284" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 清除结果">
<rect x="472" y="303" width="108" height="38" rx="8" fill="${c.danger}"/>
<text x="526" y="326.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.primary}">清除结果</text>
</g>
<g data-name="action · 取消">
<g data-name="btn · 取消">
<rect x="369" y="303" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="414.5" y="326.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
</g>
<text x="0" y="326.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">按 Esc 返回</text>
<text x="1" y="147.584" text-anchor="start" font-size="16" font-weight="570" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.danger}">将清除当前结果、候选解和不确定度证据。</text>
<text x="1" y="183.584" text-anchor="start" font-size="16" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">其他数据集保持不变。</text>
<text x="1" y="219.584" text-anchor="start" font-size="16" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">可通过“编辑 › 撤销”恢复。</text>
<rect x="366" y="300" width="97" height="44" rx="9" fill="none" stroke="${c.accent}" stroke-opacity="0.25" stroke-width="3"/>
<rect x="369" y="303" width="91" height="38" rx="7" fill="none" stroke="${c.accent}" stroke-width="1.5"/>
</g>
</g>
`;

// 采用已归档的候选解
sheets["accept-archive"] = c => `
<g data-layer="backdrop">
{{archive}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="464" y="317.3" width="672" height="378.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="465" y="317.85" width="670" height="376.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="466" y="318.4" width="668" height="375.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="467" y="318.95" width="666" height="374.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="468" y="319.5" width="664" height="373" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="469" y="320.05" width="662" height="371.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="470" y="320.6" width="660" height="370.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="471" y="321.15" width="658" height="369.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="472" y="321.7" width="656" height="367.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="473" y="322.25" width="654" height="366.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="474" y="322.8" width="652" height="365.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="475" y="323.35" width="650" height="363.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="476" y="323.9" width="648" height="362.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="477" y="324.45" width="646" height="361.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="478" y="320" width="644" height="360" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(510 320)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-info" transform="translate(10.5 36.5) scale(0.958)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">采用已归档的候选解？</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">mo-si-periodic   /   候选解 03</text>
<path data-name="icon-x" transform="translate(551 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L612 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 284L612 284" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 仍然采用">
<g data-name="btn · 仍然采用">
<rect x="472" y="303" width="108" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="526" y="326.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">仍然采用</text>
</g>
</g>
<g data-name="action · 取消">
<g data-name="btn · 取消">
<rect x="369" y="303" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="414.5" y="326.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
</g>
<text x="0" y="326.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">按 Esc 返回</text>
<text x="1" y="147.584" text-anchor="start" font-size="16" font-weight="570" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.warn}">该候选在搜索早期已被淘汰。</text>
<text x="1" y="183.584" text-anchor="start" font-size="16" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">采用后项目保存与导出将使用候选 03。</text>
<text x="1" y="219.584" text-anchor="start" font-size="16" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">自动推荐的候选和原置信度判定保持不变。</text>
<rect x="366" y="300" width="97" height="44" rx="9" fill="none" stroke="${c.accent}" stroke-opacity="0.25" stroke-width="3"/>
<rect x="369" y="303" width="91" height="38" rx="7" fill="none" stroke="${c.accent}" stroke-width="1.5"/>
</g>
</g>
`;

// 取消 MCMC 采样
sheets["cancel-chain"] = c => `
<g data-layer="backdrop">
{{sampling}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="464" y="317.3" width="672" height="378.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="465" y="317.85" width="670" height="376.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="466" y="318.4" width="668" height="375.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="467" y="318.95" width="666" height="374.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="468" y="319.5" width="664" height="373" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="469" y="320.05" width="662" height="371.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="470" y="320.6" width="660" height="370.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="471" y="321.15" width="658" height="369.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="472" y="321.7" width="656" height="367.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="473" y="322.25" width="654" height="366.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="474" y="322.8" width="652" height="365.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="475" y="323.35" width="650" height="363.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="476" y="323.9" width="648" height="362.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="477" y="324.45" width="646" height="361.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="478" y="320" width="644" height="360" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(510 320)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-info" transform="translate(10.5 36.5) scale(0.958)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">取消 MCMC 采样？</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">mo-si-periodic   /   候选解 01</text>
<path data-name="icon-x" transform="translate(551 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L612 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 284L612 284" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 取消采样">
<rect x="472" y="303" width="108" height="38" rx="8" fill="${c.danger}"/>
<text x="526" y="326.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.primary}">取消采样</text>
</g>
<g data-name="action · 继续采样">
<g data-name="btn · 继续采样">
<rect x="369" y="303" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="414.5" y="326.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">继续采样</text>
</g>
</g>
<text x="0" y="326.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">按 Esc 返回</text>
<text x="1" y="147.584" text-anchor="start" font-size="16" font-weight="570" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.danger}">本次采样已经运行约 18 分钟。</text>
<text x="1" y="183.584" text-anchor="start" font-size="16" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">取消会丢弃整条链，不会留下部分样本。</text>
<text x="1" y="219.584" text-anchor="start" font-size="16" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">工作区将恢复至本次采样开始前的状态。</text>
<rect x="366" y="300" width="97" height="44" rx="9" fill="none" stroke="${c.accent}" stroke-opacity="0.25" stroke-width="3"/>
<rect x="369" y="303" width="91" height="38" rx="7" fill="none" stroke="${c.accent}" stroke-width="1.5"/>
</g>
</g>
`;

// 停止计算并退出
sheets["quit"] = c => `
<g data-layer="backdrop">
{{progress}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="464" y="317.3" width="672" height="378.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="465" y="317.85" width="670" height="376.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="466" y="318.4" width="668" height="375.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="467" y="318.95" width="666" height="374.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="468" y="319.5" width="664" height="373" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="469" y="320.05" width="662" height="371.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="470" y="320.6" width="660" height="370.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="471" y="321.15" width="658" height="369.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="472" y="321.7" width="656" height="367.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="473" y="322.25" width="654" height="366.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="474" y="322.8" width="652" height="365.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="475" y="323.35" width="650" height="363.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="476" y="323.9" width="648" height="362.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="477" y="324.45" width="646" height="361.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="478" y="320" width="644" height="360" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(510 320)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-info" transform="translate(10.5 36.5) scale(0.958)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">停止计算并退出？</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">多层膜分析   /   正在拟合</text>
<path data-name="icon-x" transform="translate(551 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L612 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 284L612 284" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 停止并退出">
<rect x="470" y="303" width="110" height="38" rx="8" fill="${c.danger}"/>
<text x="525" y="326.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.primary}">停止并退出</text>
</g>
<g data-name="action · 继续运行">
<g data-name="btn · 继续运行">
<rect x="367" y="303" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="412.5" y="326.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">继续运行</text>
</g>
</g>
<text x="0" y="326.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">按 Esc 返回</text>
<text x="1" y="147.584" text-anchor="start" font-size="16" font-weight="570" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.danger}">当前仍有拟合任务运行。</text>
<text x="1" y="183.584" text-anchor="start" font-size="16" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">退出会先请求停止，并保留已经发布的检查点。</text>
<text x="1" y="219.584" text-anchor="start" font-size="16" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">未完成的数据集不会产生新结果。</text>
<rect x="364" y="300" width="97" height="44" rx="9" fill="none" stroke="${c.accent}" stroke-opacity="0.25" stroke-width="3"/>
<rect x="367" y="303" width="91" height="38" rx="7" fill="none" stroke="${c.accent}" stroke-width="1.5"/>
</g>
</g>
`;

// 强制结束后台计算
sheets["force"] = c => `
<g data-layer="backdrop">
{{stopping}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="464" y="317.3" width="672" height="378.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="465" y="317.85" width="670" height="376.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="466" y="318.4" width="668" height="375.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="467" y="318.95" width="666" height="374.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="468" y="319.5" width="664" height="373" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="469" y="320.05" width="662" height="371.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="470" y="320.6" width="660" height="370.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="471" y="321.15" width="658" height="369.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="472" y="321.7" width="656" height="367.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="473" y="322.25" width="654" height="366.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="474" y="322.8" width="652" height="365.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="475" y="323.35" width="650" height="363.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="476" y="323.9" width="648" height="362.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="477" y="324.45" width="646" height="361.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="478" y="320" width="644" height="360" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(510 320)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-info" transform="translate(10.5 36.5) scale(0.958)" d="M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5 M12 7.5v.2" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">强制结束后台计算？</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">关停超时   /   已等待 5 秒</text>
<path data-name="icon-x" transform="translate(551 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L612 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 284L612 284" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 强制结束">
<rect x="472" y="303" width="108" height="38" rx="8" fill="${c.danger}"/>
<text x="526" y="326.886" text-anchor="middle" font-size="14" font-weight="580" fill="${c.primary}">强制结束</text>
</g>
<g data-name="action · 继续等待">
<g data-name="btn · 继续等待">
<rect x="369" y="303" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="414.5" y="326.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">继续等待</text>
</g>
</g>
<text x="0" y="326.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">按 Esc 返回</text>
<text x="1" y="147.584" text-anchor="start" font-size="16" font-weight="570" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.danger}">后台计算未能在 5 秒内停止。</text>
<text x="1" y="183.584" text-anchor="start" font-size="16" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">强制结束可能丢失尚未写入的检查点，</text>
<text x="1" y="219.584" text-anchor="start" font-size="16" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">也可能损坏未完成的工作状态。</text>
<rect x="366" y="300" width="97" height="44" rx="9" fill="none" stroke="${c.accent}" stroke-opacity="0.25" stroke-width="3"/>
<rect x="369" y="303" width="91" height="38" rx="7" fill="none" stroke="${c.accent}" stroke-width="1.5"/>
</g>
</g>
`;

// 重新链接失败
sheets["source-error"] = c => `
<g data-layer="backdrop">
{{changed}}
</g>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="464" y="317.3" width="672" height="378.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="465" y="317.85" width="670" height="376.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="466" y="318.4" width="668" height="375.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="467" y="318.95" width="666" height="374.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="468" y="319.5" width="664" height="373" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="469" y="320.05" width="662" height="371.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="470" y="320.6" width="660" height="370.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="471" y="321.15" width="658" height="369.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="472" y="321.7" width="656" height="367.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="473" y="322.25" width="654" height="366.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="474" y="322.8" width="652" height="365.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="475" y="323.35" width="650" height="363.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="476" y="323.9" width="648" height="362.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="477" y="324.45" width="646" height="361.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="478" y="320" width="644" height="360" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(510 320)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-doc" transform="translate(10.5 36.5) scale(0.958)" d="M5 3h9l5 5v13H5z M14 3v5h5M8 13h8M8 17h5" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">重新链接失败</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">来源文件   /   Archive / Wafer 03 / mo-si-periodic.xy</text>
<path data-name="icon-x" transform="translate(551 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L612 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 284L612 284" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 重新选择">
<g data-name="btn · 重新选择">
<rect x="472" y="303" width="108" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="526" y="326.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">重新选择</text>
</g>
</g>
<g data-name="action · 取消">
<g data-name="btn · 取消">
<rect x="369" y="303" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="414.5" y="326.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
</g>
<text x="0" y="326.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">按 Esc 返回</text>
<text x="1" y="147.584" text-anchor="start" font-size="16" font-weight="570" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">FileNotFoundError · No such file or directory</text>
<text x="1" y="183.584" text-anchor="start" font-size="16" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">文件在确认前已移动。原工作区与源声明已保留。</text>
<text x="1" y="219.584" text-anchor="start" font-size="16" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">请重新选择存在且可读取的测量文件。</text>
</g>
</g>
`;

// 另存为失败
sheets["save-error"] = c => `
<g data-layer="backdrop">
{{work}}
</g>
<rect x="355" y="12" width="96" height="42" fill="${c.base}"/>
<circle cx="369" cy="34" r="4" fill="${c.orange}"/>
<text x="382" y="38.537" text-anchor="start" font-size="13" font-weight="450" fill="${c.warn}">未保存</text>
<g data-layer="scrim">
${c.dark ? `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.56"/>` : `<rect x="0" y="0" width="1600" height="1000" fill="#041629" fill-opacity="0.39"/>`}
</g>
<g data-layer="dialog">
<rect x="464" y="317.3" width="672" height="378.2" rx="29" fill="#000e20" fill-opacity="0.005"/>
<rect x="465" y="317.85" width="670" height="376.9" rx="28" fill="#000e20" fill-opacity="0.005"/>
<rect x="466" y="318.4" width="668" height="375.6" rx="27" fill="#000e20" fill-opacity="0.005"/>
<rect x="467" y="318.95" width="666" height="374.3" rx="26" fill="#000e20" fill-opacity="0.005"/>
<rect x="468" y="319.5" width="664" height="373" rx="25" fill="#000e20" fill-opacity="0.005"/>
<rect x="469" y="320.05" width="662" height="371.7" rx="24" fill="#000e20" fill-opacity="0.005"/>
<rect x="470" y="320.6" width="660" height="370.4" rx="23" fill="#000e20" fill-opacity="0.005"/>
<rect x="471" y="321.15" width="658" height="369.1" rx="22" fill="#000e20" fill-opacity="0.005"/>
<rect x="472" y="321.7" width="656" height="367.8" rx="21" fill="#000e20" fill-opacity="0.005"/>
<rect x="473" y="322.25" width="654" height="366.5" rx="20" fill="#000e20" fill-opacity="0.005"/>
<rect x="474" y="322.8" width="652" height="365.2" rx="19" fill="#000e20" fill-opacity="0.005"/>
<rect x="475" y="323.35" width="650" height="363.9" rx="18" fill="#000e20" fill-opacity="0.005"/>
<rect x="476" y="323.9" width="648" height="362.6" rx="17" fill="#000e20" fill-opacity="0.005"/>
<rect x="477" y="324.45" width="646" height="361.3" rx="16" fill="#000e20" fill-opacity="0.005"/>
<rect x="478" y="320" width="644" height="360" rx="15" fill="${c.base}" stroke="${c.stroke}" stroke-width="1"/>
<g transform="translate(510 320)">
<rect x="0" y="26" width="44" height="44" rx="12" fill="${c.tint}"/>
<path data-name="icon-doc" transform="translate(10.5 36.5) scale(0.958)" d="M5 3h9l5 5v13H5z M14 3v5h5M8 13h8M8 17h5" fill="none" stroke="${c.accent}" stroke-width="1.85"/>
<text x="60" y="43.329" text-anchor="start" font-size="21" font-weight="630" fill="${c.ink}">另存为失败</text>
<text x="60" y="67.886" text-anchor="start" font-size="14" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">多层膜分析   /   Archive / sample.xrrproj.json</text>
<path data-name="icon-x" transform="translate(551 30) scale(0.833)" d="M6 6l12 12M18 6 6 18" fill="none" stroke="${c.icongray}" stroke-width="1.85"/>
<path d="M-32 93L612 93" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<path d="M-32 284L612 284" fill="none" stroke="${c.stroke}" stroke-width="1"/>
<g data-name="action · 更换目录">
<g data-name="btn · 更换目录">
<rect x="472" y="303" width="108" height="38" rx="8" fill="${c.accent}" stroke="${c.accent}" stroke-width="1"/>
<text x="526" y="326.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.primary}">更换目录</text>
</g>
</g>
<g data-name="action · 取消">
<g data-name="btn · 取消">
<rect x="369" y="303" width="91" height="38" rx="8" fill="${c.base}" stroke="${c.edge}" stroke-width="1"/>
<text x="414.5" y="326.886" text-anchor="middle" font-size="14" font-weight="550" fill="${c.body}">取消</text>
</g>
</g>
<text x="0" y="326.537" text-anchor="start" font-size="13" font-weight="480" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.mute}">按 Esc 返回</text>
<text x="1" y="147.584" text-anchor="start" font-size="16" font-weight="570" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.ink}">PermissionError · Permission denied</text>
<text x="1" y="183.584" text-anchor="start" font-size="16" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">原项目路径、拟合结果和未保存修改已保留。</text>
<text x="1" y="219.584" text-anchor="start" font-size="16" font-weight="460" font-family="Avenir Next, Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="${c.body}">请检查目标文件夹的写入权限。</text>
</g>
</g>
`;
