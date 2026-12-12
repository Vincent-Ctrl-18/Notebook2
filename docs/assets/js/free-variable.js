(() => {
  const figure = document.getElementById("free-variable");
  if (!figure) return;
  const slider = figure.querySelector("#free-t");
  const point = figure.querySelector("[data-solution-point]");
  const guide = figure.querySelector("[data-solution-guide]");
  const number = value => String(value).replace("-", "−");

  function draw() {
    const t = slider.valueAsNumber;
    const x = 2 * t;
    // The origin and one grid interval in the SVG viewBox, independent of zoom.
    const cx = 192 + 34 * x;
    const cy = 124 - 34 * t;
    point.setAttribute("cx", cx);
    point.setAttribute("cy", cy);
    guide.setAttribute("d", "M192 " + cy + "H" + cx + "V124");
    figure.querySelector("output").value = "t = " + number(t);
    const pair = "(" + number(x) + ", " + number(t) + ")";
    figure.querySelector("[data-solution-pair]").textContent = "(x₁, x₂) = " + pair;
    const factor = t < 0 ? "(" + number(t) + ")" : number(t);
    figure.querySelector("[data-solution-check]").textContent = number(x) + " − 2 × " + factor + " = 0";
    const move = t > 0 ? ["右", "上"] : ["左", "下"];
    figure.querySelector("[data-solution-note]").textContent = t === 0
      ? "第二个数取 0，第一个数也只能是 0。原点就是零解。"
      : "从原点向" + move[0] + "走 " + Math.abs(x) + " 格，再向" + move[1] +
        "走 " + Math.abs(t) + " 格，就到了 " + pair + "。";
  }
  slider.addEventListener("input", draw);
  draw();
  figure.querySelector(".solution-control").hidden = false;
})();
