function installCourseGraph(figure) {
  const viewport = figure.querySelector(".cg-scroll");
  const drawing = viewport.querySelector("svg");
  const nodes = [...drawing.querySelectorAll(".cg-node[data-node]")];
  const edges = [...drawing.querySelectorAll("[data-from]")];
  const byId = new Map([...drawing.querySelectorAll("[data-node]")].map(node => [node.dataset.node,node]));
  function hint() {
    return viewport.scrollWidth > viewport.clientWidth + 2
      ? "可左右滚动或放大，点选节点查看路径" : "点选节点，查看与它相连的路径";
  }
  const bar = document.createElement("div");
  bar.className = "cg-toolbar";
  const status = document.createElement("span");
  status.setAttribute("role", "status");
  status.textContent = hint();
  const enlarge = document.createElement("button");
  enlarge.type = "button";
  enlarge.textContent = "放大图";
  enlarge.setAttribute("aria-haspopup","dialog");
  bar.append(status,enlarge);
  figure.append(bar);
  let selected;
  const resize = new ResizeObserver(() => {
    if (selected === undefined) status.textContent = hint();
  });
  resize.observe(viewport);
  function select(id) {
    selected = selected === id ? undefined : id;
    drawing.classList.toggle("cg-filtered", selected !== undefined);
    const neighbors = new Set([selected]);
    const descriptions = [];
    for (const edge of edges) {
      const { from, to, direction, label } = edge.dataset;
      const related = selected !== undefined && (from === selected || to === selected);
      edge.classList.toggle("cg-related", related);
      if (!related) continue;
      neighbors.add(from);
      neighbors.add(to);
      const glyph = direction === "both" ? " ↔ " : direction === "none" ? " — " : " → ";
      descriptions.push(byId.get(from).getAttribute("aria-label") + glyph +
        byId.get(to).getAttribute("aria-label") + (label ? `（${label}）` : ""));
    }
    for (const node of nodes) {
      node.classList.toggle("cg-related",neighbors.has(node.dataset.node));
      node.setAttribute("aria-pressed",String(node.dataset.node === selected));
    }
    status.textContent = selected === undefined ? hint() : descriptions.join("\n") || "此节点没有连线";
  }
  function tabStop(node) {
    for (const item of nodes) item.setAttribute("tabindex",item === node ? "0" : "-1");
  }
  nodes.forEach((node,index) => {
    node.setAttribute("role","button");
    node.setAttribute("tabindex",index ? "-1":"0");
    node.setAttribute("aria-pressed","false");
    node.addEventListener("click",() => {tabStop(node);select(node.dataset.node);});
    node.addEventListener("keydown", event => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        select(node.dataset.node);
      } else if (event.key.startsWith("Arrow")) {
        event.preventDefault();
        const delta = ["ArrowUp","ArrowLeft"].includes(event.key) ? -1 : 1;
        const next = nodes[(index+delta+nodes.length)%nodes.length];
        tabStop(next);
        next.focus();
      } else if (event.key === "Escape" && selected !== undefined) {
        event.preventDefault();
        select(undefined);
      }
    });
  });
  const dialog = document.createElement("dialog");
  dialog.className = "cg-dialog";
  dialog.setAttribute("aria-label",figure.getAttribute("aria-label"));
  figure.append(dialog);
  enlarge.addEventListener("click",() => {
    if (dialog.open) return dialog.close();
    dialog.append(viewport,bar);
    enlarge.textContent = "关闭大图";
    dialog.showModal();
    enlarge.focus();
  });
  dialog.addEventListener("close",() => {
    figure.insertBefore(viewport,dialog);
    figure.insertBefore(bar,dialog);
    enlarge.textContent = "放大图";
    enlarge.focus({preventScroll:true});
  });
}
document.addEventListener("DOMContentLoaded",() => {
  document.querySelectorAll("figure.course-graph").forEach(installCourseGraph);
});
