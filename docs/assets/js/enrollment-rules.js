(() => {
  const panel = document.getElementById("enrollment-rules");
  const courses = panel.querySelector("#rules-courses");
  const students = panel.querySelector("#rules-students");
  const names = { "1:1": "一对一", "1:n": "一对多", "m:1": "多对一", "m:n": "多对多" };
  function render() {
    const pair = students.value + ":" + courses.value;
    panel.querySelector("[data-students]").textContent = students.value;
    panel.querySelector("[data-courses]").textContent = courses.value;
    panel.querySelector("[data-result]").textContent = "学生对课程为 " + pair + "（" + names[pair] + "）。";
    panel.querySelector("[data-course-reason]").textContent = courses.value === "1"
      ? "胡伟不能再选数学。一人至多选一门课，课程旁写 1。"
      : "胡伟还能选数学。一人能选多门课，课程旁写 n。";
    panel.querySelector("[data-student-reason]").textContent = students.value === "1"
      ? "张春不能再选数据库。一门课至多收一人，学生旁写 1。"
      : "张春也能选数据库。一门课能收多人，学生旁写 m。";
  }
  panel.addEventListener("change", render);
  window.addEventListener("pageshow", render);
  render();
  panel.querySelector(".db-rule-inputs").hidden = false;
})();
