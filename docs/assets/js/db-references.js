(() => {
  const lab = document.getElementById("db05-references");
  const action = lab.querySelector("[data-action]");
  const policy = lab.querySelector("[data-policy]");
  const body = lab.querySelector("tbody");
  const initial = [...body.rows];
  const empty = document.createElement("tr");
  empty.insertCell().colSpan = 4;
  empty.cells[0].textContent = "没有剩余选课记录";

  function render() {
    const verb = action.value;
    let parent = "230001、230002";
    let child = "230001";
    let explanation;
    if (verb === "duplicate") {
      explanation = "更改失败。230002 已存在，学生表的主码不能重复，两张表都不变。";
    } else if (verb === "unused") {
      parent = "230001";
      explanation = "删除成功。没有选课引用 230002，四条选课都属于另一位学生。";
    } else if (policy.value === "SET NULL") {
      explanation = "置空失败。SC 的学号是组合主码的一部分，不能写入 NULL，两张表都不变。";
    } else if (policy.value === "RESTRICT") {
      explanation = "操作被拒绝。四条选课仍引用 230001，两张表都不变。";
    } else if (verb === "delete") {
      parent = "230002";
      child = null;
      explanation = "级联删除成功。删除一名学生和四条选课，四门课程本身仍在。";
    } else {
      parent = "230123、230002";
      child = "230123";
      explanation = "级联更新成功。四处学号跟着改，四门课和成绩都保留。";
    }
    body.replaceChildren(...(child ? initial : [empty]));
    for (const row of initial) {
      row.cells[1].textContent = child || "";
      row.cells[1].className = child === "230123" ? "db-hit" : "";
    }
    lab.querySelector("[data-students]").textContent = "Student 保留 " + parent + "。";
    lab.querySelector(".db-result").textContent = explanation;
  }

  lab.addEventListener("change", render);
  lab.querySelector("[data-reset]").addEventListener("click", () => {
    action.selectedIndex = policy.selectedIndex = 0;
    render();
  });
  lab.querySelector(".db-controls").hidden = false;
  render();
})();
