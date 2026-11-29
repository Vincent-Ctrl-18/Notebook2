(() => {
  function entropy(counts) {
    const total = counts.reduce((sum, count) => sum + count, 0);
    return counts.reduce((sum, count) => {
      if (!count) return sum;
      const p = count / total;
      return p > 0 ? sum - p * Math.log2(p) : sum;
    }, 0);
  }

  function gini(counts) {
    const total = counts.reduce((sum, count) => sum + count, 0);
    return 1 - counts.reduce((sum, count) => sum + (count / total) ** 2, 0);
  }

  function treeSplit(rows) {
    const groups = new Map();
    const parentCounts = new Map();
    let total = 0;
    for (const { group, label, count } of rows) {
      if (!group || !label || !Number.isFinite(count) || count < 0) {
        throw new Error("分支和标签必须有值，频数必须是非负有限数。");
      }
      if (count === 0) continue;
      if (!groups.has(group)) groups.set(group, new Map());
      const counts = groups.get(group);
      counts.set(label, (counts.get(label) ?? 0) + count);
      parentCounts.set(label, (parentCounts.get(label) ?? 0) + count);
      total += count;
    }
    if (!Number.isFinite(total) || total <= 0) throw new Error("总频数应为有限正数。");

    const labels = Array.from(parentCounts.keys());
    const summarize = (name, countMap) => {
      const counts = labels.map((label) => countMap.get(label) ?? 0);
      const size = counts.reduce((sum, count) => sum + count, 0);
      return { name, counts, size, weight: size / total, entropy: entropy(counts), gini: gini(counts) };
    };
    const parent = summarize("全体", parentCounts);
    const branches = Array.from(groups, ([name, counts]) => summarize(name, counts));
    const conditionalEntropy = branches.reduce((sum, group) => sum + group.weight * group.entropy, 0);
    const splitEntropy = entropy(branches.map((group) => group.size));
    const gain = Math.max(0, parent.entropy - conditionalEntropy);
    const gainRatio = splitEntropy > 0 ? gain / splitEntropy : null;
    const weightedGini = branches.reduce((sum, group) => sum + group.weight * group.gini, 0);
    return { labels, parent, branches, conditionalEntropy, splitEntropy, gain, gainRatio, weightedGini };
  }

  function parseTreeRows(text) {
    return text.split(/\r?\n/u).flatMap((line, index) => {
      if (!line.trim()) return [];
      const fields = line.trim().split(/[\s,，]+/u);
      if (fields.length !== 3) throw new Error("第 " + (index + 1) + " 行应有分支、标签、频数三项。");
      const [group, label, countText] = fields;
      const count = Number(countText);
      if (!/^(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?$/iu.test(countText) || !Number.isFinite(count)) {
        throw new Error("第 " + (index + 1) + " 行的频数应为非负有限数。");
      }
      return [{ group, label, count }];
    });
  }

  if (typeof module !== "undefined") module.exports = { entropy, gini, treeSplit, parseTreeRows };
  if (typeof document === "undefined") return;

  const form = document.getElementById("tree-split-form");
  if (!form) return;
  const result = document.getElementById("tree-split-results");
  const status = document.getElementById("tree-split-status");

  function table(headers, rows) {
    const top = document.createElement("div");
    top.className = "md-typeset__table";
    const table = top.appendChild(document.createElement("table"));
    const columns = table.createTHead().insertRow();
    for (const header of headers) {
      const cell = columns.appendChild(document.createElement("th"));
      cell.scope = "col";
      cell.textContent = header;
    }
    const body = table.createTBody();
    for (const row of rows) {
      const entry = body.insertRow();
      for (const value of row) entry.insertCell().textContent = value;
    }
    return top;
  }

  const format = (value) => value === null ? "无定义（分支熵为 0）" : value.toFixed(6);
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    result.replaceChildren();
    try {
      const input = document.getElementById("tree-split-rows").value;
      const score = treeSplit(parseTreeRows(input));
      const entries = [score.parent, ...score.branches];
      const headers = ["节点", ...score.labels.map((label) => label + " 频数"), "合计", "权重", "信息熵", "基尼", "权重 × 熵", "权重 × 基尼"];
      const rows = entries.map((group, index) => [
        group.name, ...group.counts, group.size, format(group.weight),
        format(group.entropy), format(group.gini),
        index ? format(group.weight * group.entropy) : "—",
        index ? format(group.weight * group.gini) : "—",
      ]);
      const metrics = [
        ["1", "子节点条件熵", "求和（权重 × 熵）", score.conditionalEntropy],
        ["2", "信息增益", "父熵 − 条件熵", score.gain],
        ["3", "分支大小的熵", "对各分支权重求熵", score.splitEntropy],
        ["4", "增益率", "信息增益 ÷ 分支大小的熵", score.gainRatio],
        ["5", "划分的加权基尼", "求和（权重 × 基尼）", score.weightedGini],
      ];
      result.append(table(headers, rows), table(["步", "指标", "计算", "结果"],
        metrics.map(([step, metric, calculation, value]) => [step, metric, calculation, format(value)])));
      status.textContent = "已计算 " + score.branches.length + " 个分支。";
    } catch (error) {
      status.textContent = error.message;
    }
  });
})();
