(() => {
  const figure = document.getElementById("dendrogram-cut");
  if (!figure) return;
  const slider = figure.querySelector("input");
  const leaves = [...figure.querySelectorAll("[data-leaf]")];
  const branches = [...figure.querySelectorAll("[data-squared]")];
  const bars = figure.querySelector("[data-cluster-bars]");
  function render() {
    const squared = Number(slider.value);
    const height = Math.sqrt(squared);
    const name = Number.isInteger(height) ? String(height) : "√" + squared;
    const label = "T = " + name;
    const cutY = 245 - 80 * height;
    const cut = figure.querySelector("[data-cut-line]");
    cut.setAttribute("y1", cutY);
    cut.setAttribute("y2", cutY);
    const annotation = figure.querySelector("[data-cut-label]");
    annotation.setAttribute("y", cutY + 5);
    annotation.textContent = label;
    const display = label + (Number.isInteger(height) ? "" : " ≈ " + height.toFixed(2));
    figure.querySelector("[data-threshold]").textContent = display;
    slider.setAttribute("aria-valuetext", display);

    const groupFor = new Map(leaves.map(node => [node.dataset.leaf, node.dataset.leaf]));
    for (const branch of branches) {
      const joined = Number(branch.dataset.squared) <= squared;
      branch.toggleAttribute("data-joined", joined);
      if (!joined) continue;
      const members = branch.dataset.members.split(" ");
      for (const id of members) groupFor.set(id, members[0]);
    }
    const groups = new Map();
    for (const leaf of leaves) {
      const group = groupFor.get(leaf.dataset.leaf);
      if (!groups.has(group)) groups.set(group, []);
      groups.get(group).push(leaf);
    }
    bars.replaceChildren();
    const descriptions = [];
    for (const group of groups.values()) {
      const members = group.map(leaf => Number(leaf.dataset.leaf)).sort((a,b) => a-b);
      descriptions.push("{" + members.join(", ") + "}");
      const first = Number(group[0].getAttribute("x"));
      const last = Number(group[group.length - 1].getAttribute("x"));
      const bar = document.createElementNS("http://www.w3.org/2000/svg", "rect");
      for (const [attr, value] of Object.entries({x:first-20, y:278, width:last-first+40, height:5, rx:2})) {
        bar.setAttribute(attr, value);
      }
      bars.append(bar);
    }
    figure.querySelector(".plot-readout").textContent = groups.size + " 个簇 · " + descriptions.join("　");
    figure.querySelector("desc").textContent = "叶子在距离零处。当前阈值 " + name + "，划分为 " + descriptions.join("、") + "。";
  }
  slider.addEventListener("input", render);
  figure.querySelector(".plot-controls").hidden = false;
  render();
})();
