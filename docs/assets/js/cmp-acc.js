(() => {
  const panel = document.querySelector("[data-cmp-acc]");
  if (!panel) return;
  const field = name => panel.querySelector("[data-" + name + "]");
  const body = panel.querySelector("tbody");
  const number = n => n === null ? "—" : String(n).replace("-", "−");
  const quads = ["", "(*, A, B, T1)", "(+, T1, C, T2)", "(*, C, D, T3)", "(−, T2, T3, T4)", "(*, A, T4, T5)"];

  function run(mode, d) {
    const memory = { A: 2, B: 3, C: 4, D: d, T2: 1, T3: 4, T4: 3 };
    const correct = memory.A * ((memory.A * memory.B + memory.C) - memory.C * d);
    let acc = null;
    const rows = [];
    function snapshot(group, instruction, reason, error = false) {
      rows.push({ group, instruction, reason, error, cells: [acc, memory.T2, memory.T3, memory.T4] });
    }
    snapshot(0, "初始", "先预测第一条 LD 会改变哪一列。T2、T3、T4 还没算过，内存里都是旧数。");
    function step(group, instruction, note, error) {
      const [op, name] = instruction.split(" ");
      const rhs = memory[name];
      const before = acc;
      let result;
      if (op === "ST") {
        memory[name] = acc;
        result = "把 " + number(acc) + " 写进内存 " + name + "，ACC 不变。";
      } else if (op === "LD") {
        acc = rhs;
        result = "从 " + name + " 取 " + number(rhs) + "，装入 ACC。";
      } else {
        const sign = { ADD: "+", SUB: "−", MULT: "×" }[op];
        acc = op === "MULT" ? before * rhs : op === "ADD" ? before + rhs : before - rhs;
        result = number(before) + " " + sign + " " + number(rhs) + " = " + number(acc) + "。";
      }
      snapshot(group, instruction, result + note, error);
    }
    step(1, "LD A", "只读了 A，乘法还没做。");
    step(1, "MULT B", "乘积 T1 只在 ACC 中。");
    step(2, "ADD C", "算出 T2。下一次换入 C 之前要保住这个和。");
    if (mode !== "drop2") step(3, "ST T2", "稍后要用它作减法的左操作数。");
    step(3, "LD C", mode === "drop2" ? "漏了 ST T2，原来的 10 被覆盖，内存 T2 里还是 1。" :
      "T2 已保存，可以安心计算另一个乘积。", mode === "drop2");
    step(3, "MULT D", "现在 ACC 中的是 T3，减法要用它作右操作数。");
    if (mode === "reverse") {
      step(4, "SUB T2", "直接减 T2 算成了 T3−T2，两个操作数放反了。", true);
    } else {
      if (mode !== "drop3") step(4, "ST T3", "SUB 指令稍后会到这里来取右操作数。");
      let note = "左操作数已就位。";
      if (mode === "drop2") note = "这里本应读到 10。回到 LD C 前补上 ST T2。";
      if (mode === "drop3") note = d === 1 ?
        "漏了 ST T3，内存恰巧也有 4。把 D 改成 2 再看这一行。" :
        "漏了 ST T3，刚算出的 8 被覆盖，主存 T3 还留着 4。";
      step(4, "LD T2", note, mode === "drop3");
      step(4, "SUB T3", "减数取自主存 T3，差留在 ACC，主存 T4 还没更新。");
    }
    if (mode === "reload") {
      step(5, "LD A", "刚得到的 T4 被覆盖，也没存入内存。沿用 ACC，直接乘 A 即可。", true);
      step(5, "MULT T4", "这条指令取到的是旧的 T4。");
    } else {
      step(5, "MULT A", "最后把 ACC 中的差乘以 A。");
    }
    const issue = rows.find(row => row.error);
    const summary = "目标值 " + correct + "，实际值 " + number(acc) + "。";
    rows.at(-1).reason = summary + (!issue ? "T5 留在累加器里，内存 T4 无需改变。" :
      acc === correct ? "漏存 T3 却碰巧答对。把 D 改成 2，保留当前步骤再比一次。" :
      "第一处失误在 " + issue.instruction + "。" + issue.reason);
    return rows;
  }

  let rows, index;
  function show(position) {
    index = position;
    const last = rows.length - 1;
    const item = rows[index];
    field("step").textContent = "第 " + index + " 步，共 " + last + " 步";
    field("prev").disabled = field("reset").disabled = index === 0;
    field("end").disabled = field("next").disabled = index === last;
    field("quad").textContent = index ? item.instruction + "　对应 " + quads[item.group] : "先看初始内存";
    field("explain").textContent = item.reason;
    const content = document.createDocumentFragment();
    for (const [i, row] of rows.entries()) {
      const tr = document.createElement("tr");
      if (i === index) tr.setAttribute("aria-current", "step");
      const head = document.createElement("th");
      head.scope = "row";
      const warn = row.error && i <= index;
      head.textContent = (warn ? "! " : "") + row.instruction;
      if (warn) head.setAttribute("aria-label", "第一处失误，" + row.instruction);
      tr.append(head);
      for (const cell of row.cells) {
        const td = document.createElement("td");
        td.textContent = i > index ? "·" : number(cell);
        tr.append(td);
      }
      content.append(tr);
    }
    body.replaceChildren(content);
  }

  function restart(position) {
    rows = run(field("program").value, Number(field("factor").value));
    show(position);
  }
  field("program").addEventListener("change", () => restart(0));
  field("factor").addEventListener("change", () => restart(index));
  field("prev").addEventListener("click", () => show(index - 1));
  field("next").addEventListener("click", () => show(index + 1));
  field("end").addEventListener("click", () => show(rows.length - 1));
  field("reset").addEventListener("click", () => show(0));
  restart(0);
  panel.hidden = false;
})();
