(() => {
  const figure = document.getElementById("ml03-residuals");
  if (!figure) return;
  const find = selector => figure.querySelector(selector);
  const slider = find("input");
  const gaps = [...figure.querySelectorAll("[data-gap]")];
  const samples = [[-1, 2], [0, 2], [1, 5]];
  const format = number => String(number).replace("-", "−");
  const yPixel = y => 197 - 23 * y;
  function render() {
    const slope = slider.valueAsNumber;
    const prediction = x => 3 + slope * x;
    const errors = samples.map(([x, y], i) => {
      const estimate = prediction(x);
      gaps[i].setAttribute("y2", yPixel(estimate));
      return estimate - y;
    });
    const sum = errors.reduce((total, e) => total + e ** 2, 0);
    find("[data-line]").setAttribute("y1", yPixel(prediction(-1)));
    find("[data-line]").setAttribute("y2", yPixel(prediction(1)));
    // The loss graph has a different horizontal variable and vertical unit.
    const cx = 365 + 70 * slope;
    const cy = 197 - 16 * sum;
    find("[data-loss]").setAttribute("cx", cx);
    find("[data-loss]").setAttribute("cy", cy);
    find("[data-guide]").setAttribute("d", "M" + cx + " " + cy + "V197");
    find("output").textContent = format(slope);
    find("[aria-live]").textContent = "斜率为 " + format(slope) + "，三个残差依次是 " +
      errors.map(format).join("、") + "，平方和为 " + sum + "。";
  }
  slider.addEventListener("input", render);
  find("[data-reset]").addEventListener("click", () => {
    slider.value = slider.defaultValue;
    render();
  });
  find("[data-best]").addEventListener("click", () => {
    slider.value = "1.5";
    render();
  });
  window.addEventListener("pageshow", render);
  render();
  find(".ml-controls").hidden = false;
})();
