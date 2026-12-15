(() => {
  // Read the same table the learner uses on paper (example 7.1).
  const panel = document.querySelector("[data-cmp-lr]");
  const source = document.querySelector(".cmp-lr-source table");
  if (!panel || !source) return;

  const rules = [null, ["E", "E+T"], ["E", "T"], ["T", "T*F"], ["T", "F"], ["F", "(E)"], ["F", "i"]];
  const terminals = "i+*()#";
  const variables = "ETF";
  const table = {};
  for (const row of source.tBodies[0].rows) {
    const [state, ...cells] = Array.from(row.cells, cell => cell.textContent.trim());
    table[state] = Object.fromEntries([...terminals, ...variables].map((c, i) => [c, cells[i]]));
  }

  function trace(word) {
    const steps = [];
    const states = [0];
    const symbols = ["#"];
    let input = word + "#";
    while (steps.length < 100) {
      const top = states.at(-1);
      const look = input[0];
      const action = table[top][look];
      const step = { top, input, action, states: [...states], symbols: [...symbols] };
      steps.push(step);
      if (action === "acc") {
        step.reason = "已归约到开始符号 E，剩余输入只有 #，接受。";
        return steps;
      }
      if (action === "—") {
        const labels = { i: "标识符", "(": "左括号", ")": "右括号", "+": "加号", "*": "乘号", "#": "结束标 #" };
        const expected = [...terminals].filter(c => table[top][c] !== "—").map(c => labels[c]).join("或");
        step.reason = "这个格为空，分析停止。此处可以接 " + expected + "。";
        return steps;
      }
      if (action.startsWith("S")) {
        const target = Number(action.slice(1));
        states.push(target);
        symbols.push(look);
        input = input.slice(1);
        step.reason = "移进 " + look + "，压入状态 " + target + "。输入向右移动一位，无需查 GOTO。";
      } else {
        const [lhs, rhs] = rules[Number(action.slice(1))];
        if (!symbols.join("").endsWith(rhs)) throw new Error("归约右部与栈顶不匹配");
        const popped = states.splice(-rhs.length).reverse();
        symbols.splice(-rhs.length);
        const from = states.at(-1);
        const to = Number(table[from][lhs]);
        if (!Number.isInteger(to)) throw new Error("此归约缺少对应的 GOTO 表项");
        step.goto = { from, lhs, to };
        symbols.push(lhs);
        states.push(to);
        step.reason = "按 " + lhs + "→" + rhs + " 归约。弹出 " + rhs + " 和对应的状态 " +
          popped.join("、") + "，露出 " + from + "。查 GOTO(" + from + ", " + lhs + ") = " +
          to + "，压入 " + lhs + " 和 " + to + "。输入不动。";
      }
    }
    throw new Error("请检查例题 7.1 的分析表");
  }

  const element = name => panel.querySelector("[data-" + name + "]");
  const select = panel.querySelector("select");
  const range = panel.querySelector("input");
  let steps;
  let index;

  function lookup(container, title, row, columns, active) {
    const heading = document.createElement("div");
    heading.textContent = title + " 第 " + row + " 行";
    const strip = document.createElement("div");
    strip.className = "cmp-lr-strip";
    for (const column of columns) {
      const cell = document.createElement(column === active ? "strong" : "span");
      const value = document.createElement("b");
      value.textContent = table[row][column];
      cell.append(column, value);
      strip.append(cell);
    }
    container.replaceChildren(heading, strip);
  }

  function mark(name, before, current, after = "") {
    const item = document.createElement("strong");
    item.textContent = current;
    element(name).replaceChildren(before ? before + " " : "", item, after);
  }

  function show(position) {
    index = position;
    const { top, input, action, states, symbols, goto, reason } = steps[index];
    const label = "第 " + (index + 1) + " 步，共 " + steps.length + " 步";
    element("step").textContent = label;
    element("prev").disabled = element("reset").disabled = index === 0;
    element("next").disabled = index + 1 === steps.length;
    range.value = String(index + 1);
    range.setAttribute("aria-valuetext", label);
    mark("states", states.slice(0, -1).join(" "), top);
    mark("symbols", symbols.slice(0, -1).join(" "), symbols.at(-1));
    mark("input", "", input[0], input.slice(1));
    lookup(element("action"), "ACTION", top, terminals, input[0]);
    if (goto) {
      lookup(element("goto"), "GOTO", goto.from, variables, goto.lhs);
    } else {
      element("goto").textContent = "本步不查 GOTO";
    }
    element("explain").textContent = "ACTION(" + top + ", " + input[0] + ") = " +
      (action === "—" ? "ERROR" : action) + "。" + reason;
  }

  function restart() {
    steps = trace(select.value);
    range.max = String(steps.length);
    show(0);
  }

  select.addEventListener("change", restart);
  element("prev").addEventListener("click", () => show(index - 1));
  element("next").addEventListener("click", () => show(index + 1));
  element("reset").addEventListener("click", () => show(0));
  range.addEventListener("input", () => show(Number(range.value) - 1));
  restart();
  panel.hidden = false;
})();
