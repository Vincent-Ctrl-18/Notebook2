(() => {
  const walkthrough = document.querySelector("[data-ll1-walkthrough]");
  const table = document.querySelector(".ll1-trace-source table");
  if (!walkthrough || !table) return;

  const rows = Array.from(table.tBodies[0].rows, row =>
    Array.from(row.cells, cell => cell.textContent.trim()));
  if (!rows.length) return;

  const previous = walkthrough.querySelector("[data-ll1-previous]");
  const next = walkthrough.querySelector("[data-ll1-next]");
  const range = walkthrough.querySelector("input[type=range]");
  const stepNumber = walkthrough.querySelector("[data-ll1-step]");
  const stack = walkthrough.querySelector("[data-ll1-stack]");
  const input = walkthrough.querySelector("[data-ll1-input]");
  const action = walkthrough.querySelector("[data-ll1-action]");
  const status = walkthrough.querySelector("[data-ll1-status]");
  const firstSymbol = /^.[′]?/u;
  let index = 0;

  function showSymbols(container, symbols) {
    const active = document.createElement("strong");
    active.textContent = symbols.match(firstSymbol)[0];
    container.replaceChildren(active, symbols.slice(active.textContent.length));
  }

  function showStep() {
    const [step, stackText, inputText, actionText] = rows[index];
    const following = rows[index + 1];
    const stepLabel = "第 " + step + " 步，共 " + rows.length + " 步";
    previous.disabled = index === 0;
    next.disabled = !following;
    range.value = step;
    range.setAttribute("aria-valuetext", stepLabel);
    stepNumber.textContent = stepLabel;
    showSymbols(stack, stackText);
    showSymbols(input, inputText);
    action.textContent = actionText;
    status.textContent = !following ? "两端都到达结束标 #。"
      : following[2] === inputText ? "本步只改符号栈，输入不动。"
      : "匹配后输入前进一步。";
  }

  previous.addEventListener("click", () => { index -= 1; showStep(); });
  next.addEventListener("click", () => { index += 1; showStep(); });
  range.addEventListener("input", () => { index = Number(range.value) - 1; showStep(); });
  range.max = String(rows.length);
  showStep();
  walkthrough.hidden = false;
})();
