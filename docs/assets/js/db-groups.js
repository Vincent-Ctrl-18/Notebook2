(() => {
  const lab = document.getElementById("db03-groups");
  const group = lab.querySelector("[data-key]");
  const filter = lab.querySelector("[data-filter]");
  const body = lab.querySelector("tbody");
  const records = [
    ["000101", "c1", 90], ["000101", "c2", 85], ["000101", "c3", 80],
    ["010101", "c1", 85], ["010101", "c2", 75], ["020101", "c3", 80],
  ];

  function render() {
    const index = group.value === "sno" ? 0 : 1;
    const where = filter.value === "where", having = filter.value === "having";
    let count = 0, groups = 0, output = 0;
    body.replaceChildren();
    for (const key of new Set(records.map(row => row[index]))) {
      const row = body.insertRow();
      const heading = document.createElement("th");
      heading.scope = "row";
      heading.textContent = key;
      row.append(heading);
      const data = row.insertCell();
      const kept = [];
      for (const record of records.filter(entry => entry[index] === key)) {
        const grade = record[2];
        const skip = where && grade <= 88;
        const item = document.createElement(skip ? "del" : "span");
        item.textContent = record[1 - index] + " · " + grade;
        if (data.childElementCount) data.append("　");
        data.append(item);
        if (!skip) kept.push(grade);
      }

      const sum = kept.reduce((total, grade) => total + grade, 0);
      const average = kept.length ? sum / kept.length : null;
      const qualifies = kept.length > 0 && (!having || average > 88);
      row.insertCell().textContent = kept.length ? sum + " ÷ " + kept.length + " = " + average : "无行进组";
      const result = row.insertCell();
      result.className = qualifies ? "db-hit" : "db-miss";
      result.textContent = qualifies ? "保留" : kept.length ? "均分未过线" : "无此组";
      count += kept.length;
      if (kept.length) groups++;
      if (qualifies) output++;
    }
    lab.querySelector(".db-query code").textContent = [
      "SELECT " + group.value + ", AVG(grade) FROM SC",
      where ? "WHERE grade > 88" : "",
      "GROUP BY " + group.value,
      having ? "HAVING AVG(grade) > 88" : "",
      "ORDER BY " + group.value,
    ].filter(Boolean).join("\n");
    lab.querySelector(".db-result").textContent =
      count + " 行参与分组，形成 " + groups + " 组，最终输出 " + output + " 行。";
  }

  lab.addEventListener("change", render);
  lab.querySelector("[data-reset]").addEventListener("click", () => {
    group.selectedIndex = filter.selectedIndex = 0;
    render();
  });
  lab.querySelector(".db-controls").hidden = false;
  render();
})();
