(() => {
  "use strict";

  const EPSILON = "ε";
  const tokens = (source) => source.trim().split(/[\s,，]+/u).filter(Boolean);
  const unique = (values) => [...new Set(values)];
  const subsetText = (states) => states.length ? "{"+ states.join(", ") + "}" : "∅";

  function parseNfa({ states, alphabet, starts, finals, transitions }) {
    const defined = unique(tokens(states));
    const letters = unique(tokens(alphabet));
    const initial = unique(tokens(starts));
    const accepting = unique(tokens(finals));
    if (!defined.length || !initial.length) throw new Error("请输入状态集和至少一个初态。");
    if (defined.includes("∅")) throw new Error("∅ 保留给空状态集，请更换状态名。");
    if (letters.includes(EPSILON)) throw new Error("字母表不含 ε，请只在空转移中使用 ε。");
    const stateSet = new Set(defined);
    const letterSet = new Set(letters);
    for (const state of [...initial, ...accepting]) {
      if (!stateSet.has(state)) throw new Error("状态集未声明状态 " + state + "。");
    }
    const edges = [];
    transitions.split(/\r?\n/u).forEach((line, index) => {
      if (!line.trim()) return;
      const halves = line.split(/→|->/u);
      const left = tokens(halves[0]);
      const right = halves.length === 2 ? tokens(halves[1]) : [];
      const prefix = "转移第 " + (index + 1) + " 行";
      if (left.length !== 2 || !right.length) {
        throw new Error(prefix + "应写为「源状态 字母 → 目标状态」。");
      }
      const [from, letter] = left;
      if (!stateSet.has(from) || right.some((to) => !stateSet.has(to))) {
        throw new Error(prefix + "使用了未声明的状态。");
      }
      if (letter !== EPSILON && !letterSet.has(letter)) {
        throw new Error(prefix + "使用了字母表以外的符号 " + letter + "。");
      }
      for (const to of right) edges.push([from, letter, to]);
    });
    return { alphabet: letters, starts: initial, finals: accepting, edges };
  }

  function determinize({ alphabet, starts, finals, edges }) {
    const outgoing = new Map();
    const key = (values) => JSON.stringify(values);
    for (const [from, letter, to] of edges) {
      const edge = key([from, letter]);
      if (!outgoing.has(edge)) outgoing.set(edge, []);
      outgoing.get(edge).push(to);
    }
    const move = (states, letter) =>
      unique(states.flatMap((state) => outgoing.get(key([state, letter])) ?? [])).sort();
    function closure(seeds) {
      const queue = unique(seeds);
      const seen = new Set(queue);
      for (let i = 0; i < queue.length; i += 1) {
        for (const target of move([queue[i]], EPSILON)) {
          if (seen.has(target)) continue;
          seen.add(target);
          queue.push(target);
        }
      }
      return queue.sort();
    }

    const initial = closure(starts);
    const known = new Map([[key(initial), 0]]);
    const subsets = [initial];
    const steps = [];
    const rows = [];
    const accepting = new Set(finals);
    for (let index = 0; index < subsets.length; index += 1) {
      const subset = subsets[index];
      const targets = [];
      for (const letter of alphabet) {
        if (steps.length >= 5000) throw new Error("可达转移超过 5000 步，请缩小算例后重试。");
        const direct = move(subset, letter);
        const closed = closure(direct);
        const closedKey = key(closed);
        const added = !known.has(closedKey);
        if (added) {
          known.set(closedKey, subsets.length);
          subsets.push(closed);
        }
        const target = known.get(closedKey);
        steps.push({ index, letter, direct, closed, target, added });
        targets.push(target);
      }
      rows.push({ index, subset, targets, accepting: subset.some((state) => accepting.has(state)) });
    }
    return { initial, steps, rows };
  }

  if (typeof module !== "undefined") module.exports = { determinize, parseNfa };
  if (typeof document === "undefined") return;
  const root = document.getElementById("nfa-to-dfa");
  if (!root) return;
  const form = root.querySelector("form");
  const summary = root.querySelector("[data-summary]");
  const result = root.querySelector("[data-result]");
  const indexText = (index) => "I" + index;

  function showTable(heading, headers, rows) {
    const title = document.createElement("h2");
    title.textContent = heading;
    const wrapper = document.createElement("div");
    wrapper.style.overflowX = "auto";
    const table = document.createElement("table");
    const header = table.createTHead().insertRow();
    for (const text of headers) {
      const cell = document.createElement("th");
      cell.scope = "col";
      cell.textContent = text;
      header.append(cell);
    }
    const body = table.createTBody();
    for (const values of rows) {
      const row = body.insertRow();
      for (const value of values) row.insertCell().textContent = value;
    }
    wrapper.append(table);
    result.append(title, wrapper);
  }

  function render() {
    result.replaceChildren();
    try {
      const nfa = parseNfa(Object.fromEntries(new FormData(form)));
      const { initial, steps, rows } = determinize(nfa);
      summary.textContent = "初态 I0 = ε-CLOSURE(" + subsetText(nfa.starts) + ") = " +
        subsetText(initial) + "，共找到 " + rows.length + " 个可达子集。";
      showTable("逐步构造", ["当前 I", "字符", "直接目标 J", "ε-CLOSURE(J)", "操作"],
        steps.map(({ index, letter, direct, closed, target, added }) => [
          indexText(index), letter, subsetText(direct), subsetText(closed),
          (added ? "追加 " : "复用 ") + indexText(target),
        ]));
      showTable("DFA 状态转换表", ["I 与 NFA 子集", ...nfa.alphabet.map((a) => "读 " + a), "标记"],
        rows.map(({ index, subset, targets, accepting }) => [
          indexText(index) + " = " + subsetText(subset), ...targets.map(indexText),
          (index === 0 ? "初态、" : "") + (accepting ? "终态" : "非终态"),
        ]));
    } catch (error) {
      summary.textContent = error.message;
    }
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    render();
  });
  render();
})();
