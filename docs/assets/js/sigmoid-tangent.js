(() => {
  const figure = document.getElementById("sigmoid-tangent");
  if (!figure) return;
  const slider = figure.querySelector("#sigmoid-z");
  const dot = figure.querySelector("[data-sigmoid-point]");
  const tangent = figure.querySelector("[data-sigmoid-tangent]");
  const guide = figure.querySelector("[data-sigmoid-guide]");
  function render() {
    const z = slider.valueAsNumber;
    const y = 1 / (1 + Math.exp(-z));
    const slope = y * (1 - y);
    // Map data to SVG coordinates. Clip the local tangent to the plot domain.
    const px = x => 320 + 44 * x;
    const py = value => 211 - 180 * value;
    dot.setAttribute("cx", px(z));
    dot.setAttribute("cy", py(y));
    guide.setAttribute("d", "M56 " + py(y) + "H" + px(z) + "V211");
    const left = Math.max(-2, -6 - z, -y / slope);
    const right = Math.min(2, 6 - z, (1 - y) / slope);
    tangent.setAttribute("x1", px(z + left));
    tangent.setAttribute("y1", py(y + left * slope));
    tangent.setAttribute("x2", px(z + right));
    tangent.setAttribute("y2", py(y + right * slope));
    const value = z.toFixed(1).replace("-", "−");
    figure.querySelector("output").value = value;
    figure.querySelector(".plot-readout").textContent = "当 z = " + value +
      " 时，输出为 " + y.toFixed(4) + "，切线斜率为 " + slope.toFixed(4) + "。";
  }
  slider.addEventListener("input", render);
  figure.querySelector("button").addEventListener("click", () => {
    slider.value = "0";
    render();
  });
  render();
  figure.querySelector(".plot-controls").hidden = false;
})();
