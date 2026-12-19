// A board may reuse a shared panel or another board as its background.
// Resolve references before serialization so exported art is self-contained.
const art = (() => {
  const byKey = new Map(scenes.map((scene, i) => [scene.id, {...scene, number: String(i + 1).padStart(3, "0")}]));
  const cache = new Map();
  const escape = value => value.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;");
  function compose(key, theme, chain = []) {
    if (Object.hasOwn(curves, key)) return curves[key];
    const ref = theme + ":" + key;
    if (cache.has(ref)) return cache.get(ref);
    if (!sheets[key] || chain.includes(key)) throw Error("图层引用异常 " + [...chain,key].join(" / "));
    const markup = sheets[key](palette[theme]).replace(/\{\{([\w-]+)\}\}/g,
      (_, child) => compose(child, theme, [...chain, key]));
    if (!byKey.has(key) || ["work","structure","results","progress","start"].includes(key)) cache.set(ref,markup);
    return markup;
  }

  function dimensions(key, isolated) {
    const box = byKey.get(key).dialog;
    if (isolated && box) return [box[0]-16,box[1]-16,box[2]+32,box[3]+32];
    return [0,0,1600,1000];
  }

  function svg(key, theme, isolated = false, instance = "canvas") {
    const s = byKey.get(key);
    const box = dimensions(key,isolated);
    const name = s.number + "  " + s.label + " · " + (theme==="dark"?"深色":"浅色");
    let body = compose(key,theme);
    // Nested confirmations can sit above another dialog. Keep only the topmost one.
    if (isolated && s.dialog) {
      const index = body.lastIndexOf('<g data-layer="dialog">');
      if (index < 0) throw Error("找不到弹窗图层 " + key);
      body = body.slice(index);
    }
    const prefix = instance + "-" + theme + "-" + key;
    body = body.replaceAll('id="xf-', 'id="' + prefix + '-').replaceAll('url(#xf-', 'url(#' + prefix + '-');
    let seq = 0;
    body = body.replace(/<g data-(name|layer)="([^"]+)"/g, (all, kind, value) =>
      all + ' id="' + prefix + '-' + value.split(" ")[0].replace(/[^a-z0-9_-]/gi,"") + '-' + (++seq) + '"');
    return '<svg xmlns="http://www.w3.org/2000/svg" data-key="'+key+'" data-theme="'+theme+
      '" width="'+box[2]+'" height="'+box[3]+'" viewBox="'+box.join(" ")+
      '" font-family="Helvetica Neue, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif"'+
      ' stroke-linecap="round" stroke-linejoin="round" xml:space="preserve" role="img" aria-label="'+escape(name)+'">'+
      '<title>'+escape(name)+'</title><desc>'+escape(s.note)+'</desc>\n'+body.trim()+'\n</svg>';
  }
  return {byKey, dimensions, svg};
})();
