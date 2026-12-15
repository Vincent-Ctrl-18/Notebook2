(() => {
  const figure = document.getElementById("ml10-step");
  if (!figure) return;
  const find = selector => figure.querySelector(selector);
  const choice = find("select");
  const alpha = find("[data-alpha]");
  const gamma = find("[data-gamma]");
  const scenarios = {
    explore: [1, 4, "实际选择价值 1 的动作。后继两项价值为 4、1。"],
    greedy: [4, 4, "实际选择价值 4 的动作。后继两项价值为 4、1。"],
    terminal: [0, 0, "这一转移到达终点。两种算法的后继值都按 0 处理。"],
  };
  const format = n => String(Number(n.toFixed(2))).replace("-", "−");
  const old = 2, reward = 1;

  function update(method, future) {
    const row = find("[data-method=" + method + "]");
    const target = reward + gamma.valueAsNumber * future;
    const delta = target - old;
    const revised = old + alpha.valueAsNumber * delta;
    row.querySelector("span").textContent = "后继值 " + future + "，目标 " + format(target) +
      "，TD 误差 " + (delta > 0 ? "+" : "") + format(delta);
    row.querySelector("i").style.width = (100 * revised / 5).toFixed(2) + "%";
    row.querySelector("strong").textContent = format(revised);
    return revised;
  }
  function render() {
    const [actual, best, line] = scenarios[choice.value];
    find("[data-choice]").textContent = line;
    find("[data-discount]").textContent = gamma.value;
    find("[data-rate]").textContent = alpha.value;
    const sarsa = update("sarsa", actual);
    const q = update("q", best);
    find("[data-gap]").textContent = "两种新值相差 " + format(q - sarsa) + "。";
  }
  choice.addEventListener("change", render);
  alpha.addEventListener("input", render);
  gamma.addEventListener("input", render);
  find("[data-reset]").addEventListener("click", () => {
    choice.selectedIndex = 0;
    alpha.value = alpha.defaultValue;
    gamma.value = gamma.defaultValue;
    render();
  });
  window.addEventListener("pageshow", render);
  render();
  figure.querySelectorAll(".ml-controls").forEach(group => { group.hidden = false; });
})();
