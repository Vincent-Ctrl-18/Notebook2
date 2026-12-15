(() => {
  const figure = document.getElementById("ml02-threshold");
  if (!figure) return;
  const find = selector => figure.querySelector(selector);
  const slider = find("input");
  const raise = find("[data-raise]");
  const lower = find("[data-lower]");
  // Distinct cutoffs keep tied scores together. Above the highest score the
  // predicted positive set is empty; the precision denominator is then zero.
  const samples = [...figure.querySelectorAll("[data-score]")].map(node => ({
    node, score: Number(node.dataset.score), positive: node.hasAttribute("data-positive"),
  }));
  const thresholds = [Infinity, ...new Set(samples.map(s => s.score).sort((a,b) => b-a))];
  const asNumber = n => String(Number(n.toFixed(3)));
  function render() {
    const step = slider.valueAsNumber;
    const threshold = thresholds[step];
    const label = step ? threshold.toFixed(2) : "高于 " + thresholds[1].toFixed(2);
    let TP = 0, FP = 0, FN = 0, TN = 0;
    for (const {node,score,positive} of samples) {
      const detected = score >= threshold;
      const group = positive ? (detected ? "TP" : "FN") : (detected ? "FP" : "TN");
      if (positive) detected ? TP++ : FN++;
      else detected ? FP++ : TN++;
      node.toggleAttribute("data-detected", detected);
      node.toggleAttribute("data-error", detected !== positive);
      node.querySelector("em").textContent = group;
    }
    for (const [cell, count] of Object.entries({TP, FP, FN, TN})) {
      find("[data-count=" + cell + "]").textContent = cell + " " + count;
    }
    const recall = asNumber(TP / (TP + FN));
    const fpr = asNumber(FP / (FP + TN));
    const precision = TP + FP ? asNumber(TP / (TP + FP)) : "未定义";
    slider.setAttribute("aria-valuetext", "阈值" + label);
    find("output").textContent = label;
    find("[data-selection]").textContent = "阈值" + (step ? "为 " : "") + label +
      "，送检 " + (TP + FP) + " 台，漏报 " + FN + " 台，误报 " + FP + " 台。";
    find("[data-roc]").textContent = "ROC (" + fpr + ", " + recall + ")";
    find("[data-pr]").textContent = "P–R (" + recall + ", " + precision + ")";
    find("[data-precision]").textContent = TP + FP
      ? "查准率看送检的 " + (TP + FP) + " 台，其中 " + TP + " 台确实故障。"
      : "没有送检设备，查准率的分母为零。";
    raise.disabled = step === 0;
    lower.disabled = step === thresholds.length - 1;
  }
  slider.max = String(thresholds.length - 1);
  slider.addEventListener("input", render);
  raise.addEventListener("click", () => { slider.stepDown(); render(); });
  lower.addEventListener("click", () => { slider.stepUp(); render(); });
  find("[data-reset]").addEventListener("click", () => {
    slider.value = slider.defaultValue;
    render();
  });
  window.addEventListener("pageshow", render);
  render();
  find(".ml-controls").hidden = false;
})();
