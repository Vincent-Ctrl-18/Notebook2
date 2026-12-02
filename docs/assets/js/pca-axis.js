document.addEventListener("DOMContentLoaded", () => {
  const figure = document.querySelector("[data-pca-axis]");
  if (!figure) return;

  const points = figure.dataset.samples.split(" ").map((point) => point.split(",").map(Number));
  const controls = figure.querySelector(".pca-axis-controls");
  const slider = controls.querySelector("input");
  const presets = [...controls.querySelectorAll("[data-angle]")];
  const angleDisplay = controls.querySelector("output");
  const axis = figure.querySelector("[data-pca-line]");
  const projections = [...figure.querySelectorAll(".pca-projections circle")];
  const residuals = [...figure.querySelectorAll(".pca-residuals line")];
  const retainedDisplay = figure.querySelector("[data-pca-retained]");
  const errorDisplay = figure.querySelector("[data-pca-error]");

  function screenX(x) { return 187 + 48 * x; }
  function screenY(y) { return 165 - 48 * y; }

  function update() {
    const angle = Number(slider.value);
    const radians = angle * Math.PI / 180;
    const ux = Math.cos(radians);
    const uy = Math.sin(radians);
    const reach = 2.8 / Math.max(Math.abs(ux), Math.abs(uy));
    let retained = 0;
    let error = 0;

    axis.setAttribute("x1", screenX(-reach * ux));
    axis.setAttribute("y1", screenY(-reach * uy));
    axis.setAttribute("x2", screenX(reach * ux));
    axis.setAttribute("y2", screenY(reach * uy));

    for (const [index, [x, y]] of points.entries()) {
      const coordinate = x * ux + y * uy;
      const px = coordinate * ux;
      const py = coordinate * uy;
      const sx = screenX(px);
      const sy = screenY(py);
      projections[index].setAttribute("cx", sx);
      projections[index].setAttribute("cy", sy);
      residuals[index].setAttribute("x2", sx);
      residuals[index].setAttribute("y2", sy);
      retained += coordinate ** 2;
      error += (x - px) ** 2 + (y - py) ** 2;
    }

    retainedDisplay.textContent = (retained / points.length).toFixed(2);
    errorDisplay.textContent = (error / points.length).toFixed(2);
    angleDisplay.value = angle + "°";
    slider.setAttribute("aria-valuetext", angle + " 度");
    for (const button of presets) {
      button.setAttribute("aria-pressed", String(button.dataset.angle === slider.value));
    }
  }

  slider.addEventListener("input", update);
  for (const button of presets) {
    button.addEventListener("click", () => {
      slider.value = button.dataset.angle;
      update();
    });
  }
  update();
  controls.hidden = false;
});
