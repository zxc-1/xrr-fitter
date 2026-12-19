"use strict";
const $ = id => document.getElementById(id);
const all = [...art.byKey.values()];
const stage = $("stage"), canvas = $("canvas"), body = document.body;
const narrow = matchMedia("(max-width: 1170px)");
let page = all[0], theme = "light", list = all, scope = "all";
let comparing = false, isolated = false, overview = false, zoom = 0;
const pressed = (id, value) => $(id).setAttribute("aria-pressed", String(value));
const closeNav = () => body.classList.remove("drawer");
const thumbnails = new IntersectionObserver(entries => {
  for (const {target, isIntersecting} of entries) {
    const key = target.parentElement?.dataset.tile;
    if (!key) continue;
    if (isIntersecting) target.innerHTML = art.svg(key, theme, false, "thumb");
    else target.replaceChildren();
  }
}, {root:stage,rootMargin:"240px"});

function gallery() {
  thumbnails.disconnect();
  const panel = $("gallery");
  panel.replaceChildren();
  for (const row of list) {
    const button = document.createElement("button");
    button.dataset.tile = row.id;
    button.className = "tile";
    button.innerHTML = '<div class="thumb"></div><h3><span>'+row.number+'</span>'+row.label+'</h3>';
    button.onclick = () => select(row);
    panel.append(button);
    thumbnails.observe(button.firstChild);
  }
}

function directory() {
  const q = $("search").value.toLowerCase().trim();
  list = all.filter(row => (scope==="all" || !!row.dialog===(scope==="dialog")) &&
    [row.number,row.label,row.group,row.id,row.note].join(" ").toLowerCase().includes(q));
  $("catalog").replaceChildren();
  for (const b of $("scope").children) b.setAttribute("aria-pressed",String(b.dataset.filter===scope));
  for (const group of new Set(list.map(row=>row.group))) {
    const rows = list.filter(r=>r.group===group);
    const section = document.createElement("details");
    section.open = group===page.group || !!q || scope!=="all";
    section.innerHTML = "<summary>"+group+"<span>"+rows.length+"</span></summary>";
    for (const row of rows) {
      const b = document.createElement("button");
      b.dataset.key = row.id;
      b.innerHTML = "<span>"+row.number+"</span>"+row.label;
      b.onclick = ()=>select(row);
      section.append(b);
    }
    $("catalog").append(section);
  }
  if (!list.length) $("catalog").textContent = "没有匹配项，请更换关键词或筛选条件。";
  if (list.length && !list.includes(page)) {
    page = list[0];
    isolated = false;
    zoom = 0;
  }
  draw();
}

function resize() {
  if (overview) return;
  const [, , width,height] = art.dimensions(page.id,isolated);
  const stacked = comparing && innerWidth<=690;
  canvas.classList.toggle("stacked",stacked);
  const padding = parseFloat(getComputedStyle(stage).paddingLeft)*2;
  const cols = comparing&&!stacked ? 2 : 1, rows = stacked ? 2 : 1;
  const fit = Math.min((stage.clientWidth-padding-(cols-1)*14)/(cols*width),
    (stage.clientHeight-padding-(rows-1)*14)/(rows*height));
  const scale = zoom || Math.min(1.6,fit);
  canvas.style.width = Math.floor(scale*cols*width+(cols-1)*14)+"px";
  canvas.dataset.scale = scale;
  $("zoom").textContent = zoom ? Math.round(scale*100)+"%" : "适应";
  canvas.classList.toggle("zoomable", !zoom);
  if (zoom) {
    stage.scrollLeft = (stage.scrollWidth-stage.clientWidth)/2;
    stage.scrollTop = (stage.scrollHeight-stage.clientHeight)/2;
  }
}

function draw() {
  const idx = list.indexOf(page);
  if (!page.dialog) isolated=false;
  document.documentElement.dataset.skin = theme;
  const hash = "#"+page.id+"/"+theme;
  if (location.hash!==hash) history.replaceState(null,"",hash);
  document.title = page.label+" · XRR Fitter";
  $("name").textContent = overview ? "画板总览" : page.label;
  $("crumb").textContent = overview ? "XRR Fitter  /  "+list.length+" 个场景" : page.group+"　/　"+page.number;
  $("note").textContent = overview ? "选择缩略图打开对应设计稿。" : page.note;
  const [, , w,h] = art.dimensions(page.id,isolated);
  $("size").textContent = (overview ? "明暗双主题" : w+" × "+h+(isolated?"　独立弹窗":""))+"　·　静态设计稿，拟合与统计读数仅供演示";
  $("isolate").hidden = !page.dialog || overview;
  $("isolate").lastElementChild.textContent = isolated ? "显示背景" : "单看弹窗";
  for (const id of ["saveSvg","savePng"]) $(id).hidden = overview || comparing;
  $("compare").hidden = overview;
  pressed("overview",overview);
  pressed("isolate",isolated);
  pressed("compare",comparing);
  for (const t of ["light","dark"]) pressed(t,!comparing && theme===t);
  $("overview").lastElementChild.textContent = overview ? "返回" : list.length;
  $("position").textContent = (idx<0?"—":idx+1)+" / "+list.length;
  $("prev").disabled = idx<=0;
  $("next").disabled = idx<0 || idx===list.length-1;
  document.querySelector(".controller").hidden = overview;
  const selected = $("catalog").querySelector(".current");
  if (selected) {selected.classList.remove("current"); selected.removeAttribute("aria-current")}
  const item = $("catalog").querySelector('[data-key="'+page.id+'"]');
  if (item) {
    item.classList.add("current");
    item.setAttribute("aria-current","page");
    item.closest("details").open = true;
    item.scrollIntoView({block:"nearest"});
  }
  canvas.hidden = overview;
  $("gallery").hidden = !overview;
  if (overview) {
    canvas.replaceChildren();
    gallery();
  } else {
    thumbnails.disconnect();
    $("gallery").replaceChildren();
    canvas.classList.toggle("solo",isolated);
    canvas.innerHTML = (comparing ? ["light","dark"] : [theme]).map(t=>art.svg(page.id,t,isolated)).join("");
    resize();
  }
}

function select(row) {
  if (!row) return;
  page = row;
  overview = false;
  zoom = 0;
  isolated = false;
  closeNav();
  if (!list.includes(row)) {
    scope = "all"; $("search").value = "";
    directory();
  } else draw();
}
function fromHash() {
  const [key,skin] = location.hash.slice(1).split("/");
  theme = skin==="dark"?"dark":"light";
  comparing=false;
  select(art.byKey.get(key)||all[0]);
}
function step(offset) {
  const i = list.indexOf(page);
  if (i>=0) select(list[i+offset]);
}
function toggleZoom() {zoom = zoom ? 0 : 1;resize()}
function changeZoom(factor) {
  zoom = Math.max(.15,Math.min(4,Number(canvas.dataset.scale)*factor));
  resize();
}
function setTheme(value) {theme=value;comparing=false;draw()}

function save(blob,ext) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = [page.number,page.id,theme,isolated?"dialog":""].filter(Boolean).join("-")+"."+ext;
  a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),30000);
}
const vector = () => new Blob([art.svg(page.id,theme,isolated,"design")],{type:"image/svg+xml;charset=utf-8"});
$("saveSvg").onclick = ()=>save(vector(),"svg");
$("savePng").onclick = async () => {
  const image = new Image(), surface = document.createElement("canvas");
  image.src = URL.createObjectURL(vector());
  try {
    await image.decode();
    surface.width = image.naturalWidth*2;
    surface.height = image.naturalHeight*2;
    surface.getContext("2d").drawImage(image,0,0,surface.width,surface.height);
    const png = await new Promise(resolve=>surface.toBlob(resolve));
    if (!png) throw Error("浏览器未能生成 PNG，请改用 SVG。");
    save(png,"png");
  } finally {URL.revokeObjectURL(image.src)}
};
$("search").oninput = directory;
$("scope").onclick = e => {
  const filter = e.target.closest("button")?.dataset.filter;
  if (filter) {scope=filter;directory()}
};
for (const skin of ["light","dark"]) $(skin).onclick=()=>setTheme(skin);
$("compare").onclick=()=>{comparing=!comparing;zoom=0;draw()};
$("isolate").onclick=()=>{isolated=!isolated;zoom=0;draw()};
$("overview").onclick=()=>{
  overview=!overview;isolated=comparing=false;zoom=0;closeNav();stage.scrollTop=0;draw();
};
$("toggle").onclick=()=>body.classList.toggle(narrow.matches?"drawer":"folded");
$("closeNav").onclick=$("shade").onclick=closeNav;
$("prev").onclick=()=>step(-1);
$("next").onclick=()=>step(1);
$("zoom").onclick=toggleZoom;
canvas.ondblclick=()=>{if(!window.getSelection().toString())toggleZoom()};
$("minus").onclick=()=>changeZoom(.8);
$("plus").onclick=()=>changeZoom(1.25);
$("present").onclick=()=>{zoom=0;body.classList.add("focus")};
$("exitFocus").onclick=()=>{body.classList.remove("focus");zoom=0;resize()};
narrow.onchange=()=>body.classList.remove("folded","drawer");
new ResizeObserver(resize).observe(stage);

const windows = ["import","mapping","substrate","layer","back","gradient","periodic","prior","share","constraint","evidence","export-with","receipt","about"];
const swatches = {ink:"主要文字",mute:"辅助文字",accent:"主操作",blue:"观测数据",orange:"拟合曲线",green:"通过",warn:"需复核",danger:"无效"};
const links = keys => keys.map(key=>'<button data-route="'+key+'">'+art.byKey.get(key).number+" · "+art.byKey.get(key).label+"</button>").join("");
$("spec").onclick=()=>{
  closeNav();
  $("manual").innerHTML = "<h3>版面与字号</h3><p>标准窗口 1600 × 1000。左侧 254 px 用于数据集和流程，右侧 350 px 展示所选对象。标题栏高 68 px，底部状态栏高 32 px。紧凑稿保留三栏，按 1272 × 693 设计。</p>"+
    "<p>正文 14 px，页标题 18–19 px，弹窗标题 21 px。数值使用等宽字体并按小数位对齐。图表、表格、输入框分别使用 12、8、7 px 圆角。</p>"+
    links(["work","dual","compact","hover"])+
    "<h3>颜色与图例</h3><div class='swatches'>"+
    Object.entries(swatches).map(([k,label])=>'<div><i style="background:linear-gradient(90deg,'+palette.light[k]+' 50%,'+palette.dark[k]+' 50%)"></i><p>'+label+"<small>"+palette.light[k]+" / "+palette.dark[k]+"</small></p></div>").join("")+
    "</div><p>左侧为浅色外观用色，右侧为深色。状态同时使用文字和色彩。对照图形时还需核对轴标签、量纲与噪声模型。</p>"+
    "<h3>14 类自定义窗口</h3><p>新增与编辑共用同一类窗口。推断证据与 MCMC 属于同一窗口的两种模式。</p>"+links(windows)+
    "<h3>关键状态</h3>"+links(["mode-change","relink","accept-archive","pause","force","uniform","mcmc","band","convergence","export-failed"])+
    "<h3>系统选择器</h3><p>项目打开、保存、另存为、测量数据导入、重新链接与导出目录沿用系统选择器。取消时回到原工作区。重新链接前需核对新旧路径与 SHA-256，确认后更新。</p>"+
    "<h3>审阅与来源</h3><p>左右方向键翻页，D 切换明暗，Z 切换适应比例与原始尺寸，Esc 退出专注查看。可按图号、步骤或关键词搜索。</p>"+
    "<p>以 b0324f3 为功能基线。示例曲线源于 examples/mo-si-periodic.xy 与 single-layer.xy。拟合判定、采样分布、区间和错误信息用于界面演示。</p>";
  $("guide").showModal();
};
$("manual").onclick=e=>{
  const key=e.target.closest("button")?.dataset.route;
  if(key){$("guide").close();select(art.byKey.get(key))}
};
$("dismiss").onclick=()=>$("guide").close();
document.addEventListener("keydown",e=>{
  if ($("guide").open || e.ctrlKey || e.metaKey || e.altKey) return;
  if (e.key==="Escape") {
    closeNav();$("search").blur();body.classList.remove("focus");
    overview=comparing=isolated=false;zoom=0;draw();return;
  }
  if (e.target===$("search")) return;
  if (e.key==="/") {
    e.preventDefault();
    body.classList.remove("folded","focus");
    if(narrow.matches) body.classList.add("drawer");
    $("search").focus();return;
  }
  if (e.key.toLowerCase()==="d") setTheme(theme==="dark"?"light":"dark");
  if (overview) return;
  if (e.key==="ArrowLeft"||e.key==="ArrowRight") {e.preventDefault();step(e.key==="ArrowLeft"?-1:1)}
  if (e.key.toLowerCase()==="z") toggleZoom();
});
window.addEventListener("hashchange",fromHash);
const [initialKey,initialTheme]=location.hash.slice(1).split("/");
page=art.byKey.get(initialKey)||all[0];
theme=initialTheme==="dark"?"dark":"light";
directory();
