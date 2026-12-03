(() => {
  const figure = document.getElementById("dijkstra-route");
  if (!figure) return;

  const edgeElements = [...figure.querySelectorAll("[data-ends]")];
  const links = edgeElements.map(edge => ({
    ends: edge.dataset.ends,
    weight: Number(edge.querySelector("text").textContent),
  }));
  const tieOrder = ["u", "x", "y", "v", "w", "z"];
  const costs = Object.fromEntries(tieOrder.map(node => [node, Infinity]));
  costs.u = 0;
  const previous = {};
  const fixed = new Set();
  const steps = [];
  while (fixed.size < tieOrder.length) {
    const unsettled = tieOrder.filter(node => !fixed.has(node));
    const current = unsettled.reduce((best, node) => costs[node] < costs[best] ? node : best);
    fixed.add(current);
    const improved = new Set();
    for (const {ends, weight} of links) {
      if (!ends.includes(current)) continue;
      const next = ends[0] === current ? ends[1] : ends[0];
      const candidate = costs[current] + weight;
      if (fixed.has(next) || candidate >= costs[next]) continue;
      costs[next] = candidate;
      previous[next] = current;
      improved.add(next);
    }
    steps.push({current, fixed: new Set(fixed), costs: {...costs}, previous: {...previous}, improved});
  }

  const explanation = [
    "确定 u。直连的 v、w、x 先得到代价 2、5、1，尚未发现到 y、z 的走法。",
    "确定 x。到 w 的代价由 5 降为 1 + 3 = 4，经 x 到 y 的代价是 2。",
    "y 和 v 的距离同为 2，这里先确定 y。到 w 再降为 2 + 1 = 3，到 z 得到 2 + 2 = 4。",
    "确定 v。经 v 到 w 要付 2 + 3 = 5，超过表中的 3，保留原前驱 y。",
    "确定 w。经 w 到 z 要付 3 + 5 = 8，超过经 y 的 4。",
    "确定 z。沿粗线 u → x → y → w 正向读，第一跳是 x。反向从 w 回溯，前驱是 y。",
  ];
  const slider = figure.querySelector("input");
  const back = figure.querySelector("[data-back]");
  const next = figure.querySelector("[data-next]");
  const distanceCells = figure.querySelectorAll("[data-distance] td");
  const predecessorCells = figure.querySelectorAll("[data-previous] td");
  const headings = [...figure.querySelectorAll("thead th")].slice(1).map(th => th.textContent);
  function render(index) {
    const step = steps[index];
    const highlighted = new Set();
    if (index === steps.length - 1) {
      for (let at = "w"; step.previous[at]; at = step.previous[at]) {
        highlighted.add([at, step.previous[at]].sort().join(""));
      }
    } else {
      for (const to of step.improved) highlighted.add([step.current, to].sort().join(""));
    }
    for (const edge of edgeElements) {
      edge.toggleAttribute("data-highlight", highlighted.has([...edge.dataset.ends].sort().join("")));
    }
    for (const element of figure.querySelectorAll("[data-node]")) {
      element.toggleAttribute("data-fixed", step.fixed.has(element.dataset.node));
      element.toggleAttribute("data-current", step.current === element.dataset.node);
    }
    headings.forEach((node, column) => {
      distanceCells[column].textContent = Number.isFinite(step.costs[node]) ? step.costs[node] : "∞";
      predecessorCells[column].textContent = step.previous[node] || "—";
      for (const cell of [distanceCells[column], predecessorCells[column]]) {
        cell.toggleAttribute("data-changed", step.improved.has(node));
      }
    });
    slider.value = index;
    slider.setAttribute("aria-valuetext", "第 " + index + " 步，确定 " + step.current);
    back.disabled = index === 0;
    next.disabled = index === steps.length - 1;
    figure.querySelector(".plot-readout").textContent = "第 " + index + " 步 · " + explanation[index];
  }
  slider.addEventListener("input", () => render(Number(slider.value)));
  back.addEventListener("click", () => render(Number(slider.value) - 1));
  next.addEventListener("click", () => render(Number(slider.value) + 1));
  figure.querySelector(".plot-controls").hidden = false;
  render(0);
})();
