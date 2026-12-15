(() => {
  const lab = document.getElementById("db02-division");
  const inputs = [...lab.querySelectorAll('input[type="checkbox"]')];
  const scope = lab.querySelector("select");
  const heads = lab.querySelector("thead tr").cells;
  // Read the static worksheet once. Switching requirements only changes its annotations.
  const students = [...lab.querySelectorAll("tbody tr")].map(row => ({
    row, id: row.cells[0].textContent.split(" ")[0],
    taken: inputs.map((_, i) => row.cells[i + 1].textContent === "已选"),
  }));

  function render() {
    const required = inputs.filter(box => box.checked).map(box => box.value);
    const qualified = [];
    let count = 0;
    inputs.forEach((box, i) => heads[i + 1].classList.toggle("db-key", box.checked));
    for (const { row, id, taken } of students) {
      row.hidden = scope.value === "R" && !taken.some(Boolean);
      if (row.hidden) continue;
      count += 1;
      const missing = [];
      inputs.forEach((box, i) => {
        const cell = row.cells[i + 1];
        const absent = box.checked && !taken[i];
        if (absent) missing.push(box.value);
        cell.textContent = taken[i] ? "已选" : absent ? "缺" : "—";
        cell.className = box.checked ? (absent ? "db-miss" : "db-hit") : "";
      });
      const result = row.cells[inputs.length + 1];
      result.textContent = missing.length ? "缺 " + missing.join("、") : "通过";
      result.className = missing.length ? "" : "db-hit";
      if (!missing.length) qualified.push(id);
    }
    const target = required.length ? "要求 " + required.join("、") + "。" : "没有必修课，候选中无人缺课。";
    const list = scope.value === "R" ? "选课记录" : "全校名册";
    lab.querySelector(".db-result").textContent =
      target + list + "中的 " + count + " 人，符合条件的是 " + qualified.join("、") + "。";
  }

  lab.querySelector("[data-reset]").addEventListener("click", () => {
    inputs.forEach(box => box.checked = box.defaultChecked);
    scope.selectedIndex = 0;
    render();
  });
  lab.addEventListener("change", render);
  lab.querySelector(".db-controls").hidden = false;
  render();
})();
