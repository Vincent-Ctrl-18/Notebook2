(() => {
  const figure = document.getElementById("disk-head-scan");
  if (!figure) return;
  const slider = figure.querySelector('input[type="range"]');
  const boards = [...figure.querySelectorAll("[data-head-route]")];
  const previous = figure.querySelector("[data-head-prev]");
  const next = figure.querySelector("[data-head-next]");
  const stepLabel = figure.querySelector("[data-head-step]");

  function render(step) {
    slider.value = String(step);
    stepLabel.textContent = step ? "第 " + step + " 次移动" : "起点";
    slider.setAttribute("aria-valuetext", stepLabel.textContent);
    previous.disabled = step === 0;
    next.disabled = step === Number(slider.max);
    for (const board of boards) {
      const moves = [...board.querySelectorAll("[data-track]")];
      const current = Math.min(step, moves.length - 1);
      let distance = 0;
      let served = 0;
      for (const [i, move] of moves.entries()) {
        move.classList.toggle("head-future", i > current);
        move.classList.toggle("head-current", i === current);
        if (i && i <= current) {
          distance += Math.abs(Number(move.dataset.track) - Number(moves[i-1].dataset.track));
          if (move.dataset.action === "service") served++;
        }
      }
      const point = moves[current];
      let description;
      if (step > current) description = "已在磁道 " + point.dataset.track + " 完成，本步停留";
      else if (current === 0) description = "磁头从 53 出发，朝大号扫描";
      else {
        const from = moves[current-1].dataset.track;
        const to = point.dataset.track;
        const action = {service: "服务请求", end: "到达端点", wrap: "回绕到起点"}[point.dataset.action];
        description = from + " → " + to + "，" + action + "，移动 " + Math.abs(to - from) + " 格";
      }
      board.querySelector("[data-head-detail]").textContent = description;
      board.querySelector("[data-head-total]").textContent = "累计 " + distance + " 格 · 已服务 " + served + "/5";
    }
  }

  slider.addEventListener("input", () => render(Number(slider.value)));
  previous.addEventListener("click", () => render(Number(slider.value) - 1));
  next.addEventListener("click", () => render(Number(slider.value) + 1));
  figure.querySelector("[data-head-controls]").hidden = false;
  render(Number(slider.value));
})();
