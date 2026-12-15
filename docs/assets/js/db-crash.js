(() => {
  const lab = document.getElementById("db08-crash");
  const order = lab.querySelector("select");
  const back = lab.querySelector("[data-back]");
  const next = lab.querySelector("[data-next]");
  const body = lab.querySelector("tbody");
  const actions = {
    confirm: ["append", "commit", "A", "B"],
    pages: ["A", "B", "append", "commit"],
    split: ["A", "append", "commit", "B"],
  };
  const labels = {
    start: "更新日志写稳", append: "追加提交", commit: "刷出提交", A: "写回甲页", B: "写回乙页",
  };
  let stop = 2;

  function render() {
    const sequence = ["start", ...actions[order.value]];
    let a = "20,000", b = "13,000", committed = false;
    body.replaceChildren();
    for (let i = 0; i <= stop; i++) {
      const action = sequence[i];
      if (action === "A") a = "19,000";
      if (action === "B") b = "14,000";
      if (action === "commit") committed = true;
      const row = body.insertRow();
      const heading = document.createElement("th");
      heading.scope = "row";
      heading.textContent = i;
      row.append(heading);
      for (const text of [labels[action], a, b, committed ? "有" : "无"]) row.insertCell().textContent = text;
      if (i === stop) {
        row.setAttribute("aria-current", "step");
        for (const cell of row.cells) cell.className = "db-key";
      }
    }
    back.disabled = stop === 0;
    next.disabled = stop === sequence.length - 1;
    lab.querySelector(".db-result").textContent = "第 " + stop + " 步后断电。持久日志" + (committed ?
      "有提交，做 REDO，恢复为 19,000 和 14,000。" : "没有提交，做 UNDO，恢复为 20,000 和 13,000。");
    lab.querySelector("[data-explain]").textContent = committed ?
      "先把甲设为 19,000，再把乙设为 14,000。即使已有一页是新值，重复写入同一个后像也不会再扣钱。" :
      "按相反顺序先确认乙的前像 13,000，再确认甲的前像 20,000。只留在内存的提交标记会随断电消失。";
  }

  order.addEventListener("change", render);
  back.addEventListener("click", () => { stop--; render(); });
  next.addEventListener("click", () => { stop++; render(); });
  lab.querySelector("[data-reset]").addEventListener("click", () => {
    order.selectedIndex = 0;
    stop = 2;
    render();
  });
  lab.querySelector(".db-controls").hidden = false;
  render();
})();
