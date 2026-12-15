(() => {
  const lab = document.getElementById("db07-cardinality");
  const who = lab.querySelector("[data-who]");
  const rule = lab.querySelector("[data-rule]");
  const [teacher, student] = lab.querySelectorAll(".db-cardinality em");
  const upperLeft = lab.querySelector("[data-upper-left]");
  const upperRight = lab.querySelector("[data-upper-right]");
  const lowerLeft = lab.querySelector("[data-lower-left]");
  const lowerRight = lab.querySelector("[data-lower-right]");
  const explanations = {
    "1..1": "每名学生恰好有一位导师。",
    "0..1": "每名学生可以暂时没有导师，最多一位。",
    "1..2": "每名学生要有一至两位导师，m 表示允许多位，具体上限是 2。",
  };

  function render() {
    const fromStudent = who.value === "student";
    const label = rule.value === "1..2" ? "m" : "1";
    upperLeft.textContent = label;
    lowerRight.textContent = rule.value;
    for (const el of [student, teacher]) el.classList.toggle("db-fixed", (el === student) === fromStudent);
    for (const el of [upperLeft, lowerRight]) el.classList.toggle("db-read", fromStudent);
    for (const el of [upperRight, lowerLeft]) el.classList.toggle("db-read", !fromStudent);
    const byTeacher = "一位导师可以没有学生，也可以带多人。";
    const byStudent = explanations[rule.value];
    lab.querySelector(".db-result").textContent = fromStudent ?
      "固定一名学生。上排读导师旁的 " + label + "，下排读学生旁的 " + rule.value + "。" + byStudent :
      "固定一位导师。上排读学生旁的 n，下排读导师旁的 0..*。" + byTeacher;
    lab.querySelector("[data-policy]").textContent =
      "导师对学生为 " + label + ":n。" + (fromStudent ? byTeacher : byStudent);
  }

  lab.addEventListener("change", render);
  lab.querySelector("[data-reset]").addEventListener("click", () => {
    who.selectedIndex = rule.selectedIndex = 0;
    render();
  });
  lab.querySelector(".db-controls").hidden = false;
  render();
})();
