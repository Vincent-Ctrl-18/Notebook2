(() => {
  const board = document.getElementById("chase-tableau");
  if (!board) return;
  const rows = Array.from(board.querySelectorAll("tbody tr"));
  const cells = rows.map(row => Array.from(row.querySelectorAll("td")));
  const initial = cells.map(row => row.map(cell => cell.textContent));
  const select = board.querySelector("select");
  const previous = board.querySelector("[data-chase-prev]");
  const next = board.querySelector("[data-chase-next]");
  const status = board.querySelector(".chase-status");
  const columns = "ABCDE";
  const explanations = [
    "在每一列中，所有 a 符号相同；带不同行号的 b 暂时各自独立。先用 A → C 找到 A 相同的行。",
    "第 1、2、5 行的 A 都是 a₁，三行的 C 也应相等。三个旧值都是 b，保留下标最小的 b₁₃。",
    "第 2、3 行在 B 列相遇。第 2 行已有 b₁₃，于是 BE 行的 C 也变为 b₁₃。",
    "四行的 C 现在同为 b₁₃。第 1 行在 D 列已有 a₄，其他三行的 D 都取这个值。",
    "第 3、4、5 行的 D、E 同时相同。用第 4 行的 a₃ 代替 b₁₃。第 1、2 行也持有同一个 b₁₃，所以这次共替换四格。",
    "第 3、4、5 行在 C、E 两列相同。用第 5 行的 a₁ 补齐 A 后，BE 行的五列全部为 a，分解无损。",
  ];

  // Apply each dependency to the preceding matrix. A merged symbol must
  // change throughout the RHS column, including rows outside the matching group.
  const frames = [{values: initial, keys: new Set(), changed: new Set()}];
  for (const option of Array.from(select.options).slice(1)) {
    const [left, right] = option.text.split(" → ");
    const determinant = Array.from(left, name => columns.indexOf(name));
    const target = columns.indexOf(right);
    const before = frames.at(-1).values;
    const values = before.map(row => row.slice());
    const groups = new Map();
    before.forEach((row, index) => {
      const key = determinant.map(col => row[col]).join("/");
      if (!groups.has(key)) groups.set(key, []);
      groups.get(key).push(index);
    });
    const keys = new Set();
    const changed = new Set();
    for (const members of groups.values()) {
      const symbols = new Set(members.map(index => values[index][target]));
      if (symbols.size < 2) continue;
      const kept = [...symbols].sort()[0]; // a precedes b; row subscripts run from 1 to 5.
      members.forEach(r => determinant.forEach(c => keys.add(r + ":" + c)));
      values.forEach((row, r) => {
        if (row[target] !== kept && symbols.has(row[target])) {
          row[target] = kept;
          changed.add(r + ":" + target);
        }
      });
    }
    frames.push({values, keys, changed});
  }

  function render(index) {
    const frame = frames[index];
    cells.forEach((row, r) => {
      rows[r].classList.toggle("chase-complete", frame.values[r].every(value => value.startsWith("a")));
      row.forEach((cell, c) => {
        const key = r + ":" + c;
        const changed = frame.changed.has(key);
        const value = frame.values[r][c];
        cell.classList.toggle("chase-match", frame.keys.has(key));
        cell.classList.toggle("chase-change", changed);
        cell.replaceChildren();
        if (changed) {
          const old = document.createElement("small");
          old.textContent = frames[index - 1].values[r][c] + " → ";
          cell.append(old);
        }
        cell.append(value);
      });
    });
    const heading = document.createElement("strong");
    heading.textContent = index ? "第 " + index + " 步　" + select.options[index].text : "初始表";
    status.replaceChildren(heading, "　" + explanations[index]);
    select.selectedIndex = index;
    previous.disabled = index === 0;
    next.disabled = index === frames.length - 1;
  }
  previous.addEventListener("click", () => render(select.selectedIndex - 1));
  next.addEventListener("click", () => render(select.selectedIndex + 1));
  select.addEventListener("change", () => render(select.selectedIndex));
  board.querySelector(".chase-actions").hidden = false;
  board.querySelector(".chase-key").hidden = false;
  render(0);
})();
