(() => {
  const figure = document.getElementById("ml09-border");
  if (!figure) return;
  const find = selector => figure.querySelector(selector);
  const cells = [...figure.querySelectorAll("[data-coordinate]")];
  const points = cells.map(cell => Number(cell.dataset.coordinate));
  const radius = find("[data-radius]");
  const minimum = find("[data-min]");
  const reverse = find("[data-reverse]");
  const focus = 5;
  const names = ["甲", "乙", "丙"];
  let fromRight = false;

  function render() {
    const eps = radius.valueAsNumber;
    const minPts = minimum.valueAsNumber;
    const neighbors = new Map(points.map(x => [x, points.filter(y => Math.abs(x-y) <= eps)]));
    const isCore = x => neighbors.get(x).length >= minPts;
    const unvisited = new Set(points);
    const groups = [];
    // Each point is claimed once. Only core points can extend a queue.
    for (const seed of fromRight ? [...points].reverse() : points) {
      if (!isCore(seed) || !unvisited.has(seed)) continue;
      unvisited.delete(seed);
      const queue = [seed];
      for (let i = 0; i < queue.length; ++i) {
        if (!isCore(queue[i])) continue;
        for (const next of neighbors.get(queue[i])) {
          if (unvisited.delete(next)) queue.push(next);
        }
      }
      groups.push(queue);
    }
    // Keep names stable by position, even if the right group was found first.
    groups.sort((a, b) => Math.min(...a) - Math.min(...b));
    const byPosition = new Map();
    groups.forEach((group, idx) => group.forEach(x => byPosition.set(x, idx)));
    for (const [i, x] of points.entries()) {
      const cell = cells[i];
      const group = byPosition.get(x);
      const noise = unvisited.has(x);
      const type = noise ? "噪声" : (isCore(x) ? "核心" : "边界");
      cell.dataset.cluster = noise ? "0" : String(group+1);
      cell.toggleAttribute("data-near", neighbors.get(focus).includes(x));
      cell.querySelector("i").textContent = neighbors.get(x).length;
      cell.querySelector("strong").textContent = noise ? "—" : names[group];
      cell.querySelector("em").textContent = type;
      if (x === focus) {
        const local = neighbors.get(x);
        const label = noise ? "" : names[group] + "簇的";
        find("[data-neighborhood]").textContent = "位置 5 的邻域为 {" +
          local.join(", ") + "}，共 " + local.length + " 点。它是" + label + type + "点。";
      }
    }
    find("[data-eps]").textContent = eps;
    find("[data-limit]").textContent = minPts;
    find("[data-outcome]").textContent = "从" + (fromRight ? "右" : "左") +
      "侧开始扩张，得到 " + groups.length + " 个簇，" + unvisited.size + " 个噪声点。";
    reverse.textContent = "改从" + (fromRight ? "左" : "右") + "侧开始";
  }

  radius.addEventListener("input", render);
  minimum.addEventListener("input", render);
  reverse.addEventListener("click", () => { fromRight = !fromRight; render(); });
  find("[data-reset]").addEventListener("click", () => {
    radius.value = radius.defaultValue;
    minimum.value = minimum.defaultValue;
    fromRight = false;
    render();
  });
  window.addEventListener("pageshow", render);
  render();
  find(".ml-controls").hidden = false;
})();
