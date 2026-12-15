(() => {
  const lab = document.getElementById("db06-rejoin");
  const names = lab.querySelector("[data-names]");
  const column = lab.querySelector("[data-column]");
  const table = lab.querySelector("tbody");

  function render() {
    const employees = [
      { id: "57766", name: "Kim", street: "Main", salary: 75000 },
      { id: "98776", name: names.value === "same" ? "Kim" : "Lee", street: "North", salary: 67000 },
    ];
    const key = column.value;
    const joinOn = key === "name" ? "姓名" : "工号";
    const left = employees.map(r => ({ id: r.id, name: r.name }));
    const right = employees.map(r => ({ shared: r[key], street: r.street, salary: r.salary }));
    lab.querySelector("[data-left]").textContent =
      "左表（工号，姓名）有 " + left.map(row => "(" + row.id + ", " + row.name + ")").join("、") + "。";
    lab.querySelector("[data-right]").textContent =
      "右表（" + joinOn + "，街道，工资）有 " +
      right.map(row => "(" + row.shared + ", " + row.street + ", " + row.salary + ")").join("、") + "。";

    table.replaceChildren();
    let extra = 0;
    for (const a of left) {
      for (const b of right) {
        if (a[key] !== b.shared) continue;
        const row = table.insertRow();
        const original = employees.some(emp => emp.id === a.id && emp.name === a.name &&
          emp.street === b.street && emp.salary === b.salary);
        for (const text of [a.id, a.name, b.street, b.salary]) row.insertCell().textContent = text;
        const status = row.insertCell();
        status.textContent = original ? "原有" : "多出";
        status.className = original ? "db-hit" : "db-miss";
        if (!original) extra++;
      }
    }
    const reason = extra ? "姓名相同，无法分清两名员工。" : key === "id" ?
      "工号唯一，每人只会配到自己的资料。" : "本次姓名不同，碰巧接对。业务仍允许重名。";
    lab.querySelector(".db-result").textContent =
      "2 行接成 " + table.rows.length + " 行，多出 " + extra + " 行。" + reason;
  }

  lab.addEventListener("change", render);
  lab.querySelector("[data-reset]").addEventListener("click", () => {
    names.selectedIndex = column.selectedIndex = 0;
    render();
  });
  lab.querySelector(".db-controls").hidden = false;
  render();
})();
