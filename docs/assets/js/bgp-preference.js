(() => {
  const figure = document.getElementById("bgp-preference");
  if (!figure) return;
  const controls = figure.querySelector(".plot-controls");
  const choices = controls.querySelectorAll("button");
  for (const button of choices) {
    button.addEventListener("click", () => {
      // The direct route wins the AS_PATH comparison when preferences are equal.
      const preference = Number(button.dataset.preference);
      const via = preference > 100 ? "2" : "3";
      for (const path of figure.querySelectorAll("[data-via]")) {
        path.toggleAttribute("data-selected", path.dataset.via === via);
      }
      for (const choice of choices) choice.setAttribute("aria-pressed", String(choice === button));
      figure.querySelector("[data-via-weight]").textContent = "经 AS2　偏好 " + preference;
      figure.querySelector(".plot-readout").textContent = via === "2"
        ? "先交给 AS2。120 大于 100，第一步已经选出了出口，轮不到比较路径长度。"
        : "直接交给 AS3。偏好都是 100，比较 AS_PATH，直达只有 1 个 AS，绕行有 2 个。";
    });
  }
  controls.hidden = false;
})();
