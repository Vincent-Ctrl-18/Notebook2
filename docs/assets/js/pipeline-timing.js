const pipelineDetails = [
  "A 进入 IF，先从指令存储器取出加载指令。",
  "A 在 ID 读出基址寄存器，B 同时进入 IF。",
  "A 在 EX 算出地址，B 在 ID 发现下一拍就需要 x5。拍末保留 PC 和 IF/ID，C 的首次取指结果未锁存。",
  "A 照常到 MEM 读数据，B 留在 ID，EX 本拍只有气泡。C 从相同地址重试取指。",
  "A 在上一拍末取到 x5，B 此时从 MEM/WB 前递到 EX。B 在本拍末得到 x7。",
  "C 从 EX/MEM 得到刚算出的 x7，直接进入 EX，所以这一对指令无需停顿。",
  "B 写回 x7，C 经过 MEM 传递计算结果。",
  "C 写回 x9。最后一条指令在第 8 拍结束时完成。",
];

function setupPipelineTiming(marker) {
  const lead = marker.closest("p");
  const tableBlock = lead.nextElementSibling;
  if (!tableBlock) return;
  const table = tableBlock.matches("table") ? tableBlock : tableBlock.querySelector("table");
  if (!table) return;

  const figure = document.createElement("figure");
  figure.className = "pipeline-study";
  figure.id = marker.id;
  figure.innerHTML = '<figcaption id="pipeline-timing-title" class="pipeline-study-title"></figcaption>' +
    '<div class="pipeline-study-chart" tabindex="0" role="region" aria-label="可横向滚动的流水线时序表"></div>' +
    '<div class="pipeline-study-controls" role="group" aria-label="逐拍查看">' +
    '<button type="button">上一拍</button><span></span><button type="button">下一拍</button></div>' +
    '<p class="pipeline-study-detail" role="status"></p>';

  const viewport = figure.querySelector(".pipeline-study-chart");
  const controls = figure.querySelector(".pipeline-study-controls");
  const [previous, counter, next] = controls.children;
  const description = figure.querySelector(".pipeline-study-detail");
  const lastCycle = table.rows[0].cells.length - 1;
  let current = 0;

  table.classList.add("pipeline-timing");
  figure.querySelector("figcaption").textContent = marker.textContent;
  table.setAttribute("aria-labelledby", "pipeline-timing-title");
  for (const row of table.tBodies[0].rows) {
    const label = document.createElement("th");
    label.scope = "row";
    label.textContent = row.cells[0].textContent;
    row.cells[0].replaceWith(label);
    for (const cell of row.cells) {
      if (/保持|未锁存|重试|空出/.test(cell.textContent)) cell.classList.add("pipeline-wait");
      if (cell.textContent.endsWith("前递")) cell.classList.add("pipeline-forward");
    }
  }
  for (const heading of table.tHead.rows[0].cells) heading.scope = "col";
  viewport.append(table);
  lead.replaceWith(figure);
  if (tableBlock !== table) tableBlock.remove();

  function show(cycle, reveal) {
    if (cycle < 1 || cycle > lastCycle) return;
    for (const row of table.rows) {
      row.cells[current].removeAttribute("data-current");
      row.cells[cycle].setAttribute("data-current", "");
    }
    table.rows[0].cells[current].removeAttribute("aria-current");
    current = cycle;
    table.rows[0].cells[cycle].setAttribute("aria-current", "step");
    counter.textContent = "第 " + cycle + " / " + lastCycle + " 拍";
    description.textContent = pipelineDetails[cycle - 1];
    previous.disabled = cycle === 1;
    next.disabled = cycle === lastCycle;

    if (reveal) {
      const cell = table.rows[0].cells[cycle];
      const bounds = viewport.getBoundingClientRect();
      const selected = cell.getBoundingClientRect();
      const labelRight = table.rows[0].cells[0].getBoundingClientRect().right;
      if (selected.left < labelRight) viewport.scrollLeft += selected.left - labelRight;
      if (selected.right > bounds.right) viewport.scrollLeft += selected.right - bounds.right;
    }
  }

  previous.addEventListener("click", () => show(current - 1, true));
  next.addEventListener("click", () => show(current + 1, true));
  show(3, false);
}

function setupPipelineBoard(board) {
  const actions = board.querySelector(".pipeline-board-actions");
  const rows = [...board.querySelectorAll("[data-pipeline-cycle]")];
  const buttons = [...actions.querySelectorAll("button")];
  const detail = board.querySelector("[data-pipeline-detail]");
  const path = detail.querySelector(".pipeline-board-path");
  const [left, right] = path.querySelectorAll("strong");
  const arrow = path.querySelector("path");
  const note = board.querySelector(".pipeline-board-note");

  function show(cycle) {
    const selected = rows.find(row => row.dataset.pipelineCycle === cycle);
    if (!selected) return;
    for (const row of rows) row.toggleAttribute("data-current", row === selected);
    for (const button of buttons) {
      button.setAttribute("aria-pressed", String(button.dataset.selectCycle === cycle));
    }

    // Keep the stage order from the table. Only the bypass goes back to EX.
    const { source, target } = selected.dataset;
    const reverse = selected.hasAttribute("data-forward");
    left.textContent = `第 ${cycle} 拍 · ${reverse ? target : source}`;
    right.textContent = reverse ? source : target;
    arrow.setAttribute("transform", reverse ? "rotate(180 60 8)" : "rotate(0)");
    path.setAttribute("aria-label", `第 ${cycle} 拍，${source}，${target}。`);
    note.textContent = selected.dataset.note;
  }

  for (const button of buttons) {
    button.addEventListener("click", () => show(button.dataset.selectCycle));
  }
  show("5");
  actions.hidden = false;
  detail.hidden = false;
}

document.addEventListener("DOMContentLoaded", () => {
  const marker = document.querySelector("[data-pipeline-study]");
  if (marker) setupPipelineTiming(marker);
  const board = document.querySelector("[data-pipeline-board]");
  if (board) setupPipelineBoard(board);
});
