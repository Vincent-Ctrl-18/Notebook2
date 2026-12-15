(() => {
  const lab = document.getElementById("db03b-fetch");
  const semester = lab.querySelector("select");
  const open = lab.querySelector("[data-open]");
  const fetch = lab.querySelector("[data-fetch]");
  const close = lab.querySelector("[data-close]");
  const body = lab.querySelector("tbody");
  const declaration = body.rows[0];
  const log = lab.querySelector(".db-result");
  const offerings = { F2023: ["1111111111", "2222222222"], F2024: ["5555555555"], F2025: [] };
  let position = 0;

  function message(text) {
    log.textContent = "CS315，" + semester.value + "。" + text;
  }

  function record(action, point, value, state) {
    const row = body.insertRow();
    const heading = document.createElement("th");
    heading.scope = "row";
    heading.textContent = action;
    row.append(heading);
    for (const text of [point, value, state]) row.insertCell().textContent = text;
    row.cells[3].className = state === "无数据" ? "db-miss" : "db-hit";
  }

  function restart() {
    body.replaceChildren(declaration);
    position = 0;
    open.disabled = false;
    fetch.disabled = close.disabled = true;
    message("先 OPEN，程序还没收到任何成绩。");
  }

  open.addEventListener("click", () => {
    restart();
    open.disabled = true;
    fetch.disabled = close.disabled = false;
    record("OPEN", "首行之前", "—", "已打开");
    message("打开成功。FETCH 才能知道有没有第一行。");
    fetch.focus({ preventScroll: true });
  });

  fetch.addEventListener("click", () => {
    const student = offerings[semester.value][position];
    if (student) {
      position++;
      record("FETCH " + position, "第 " + position + " 行", student + "，B", "成功");
      message("可以输出 " + student + " 的成绩 B。接着试取下一行。");
    } else {
      record("FETCH " + (position + 1), "末尾之后", "—", "无数据");
      message("NOT FOUND。共取到 " + position + " 行。本次没有可输出的成绩，结束循环并 CLOSE。");
      fetch.disabled = true;
      close.focus({ preventScroll: true });
    }
  });

  close.addEventListener("click", () => {
    open.disabled = false;
    fetch.disabled = close.disabled = true;
    record("CLOSE", "无当前位置", "—", "已关闭");
    message("本轮读出 " + position + " 行。重新 OPEN 会从头开始，原表未改动。");
    open.focus({ preventScroll: true });
  });
  semester.addEventListener("change", restart);
  lab.querySelector("[data-reset]").addEventListener("click", () => {
    semester.selectedIndex = 0;
    restart();
  });
  lab.querySelector(".db-controls").hidden = false;
  restart();
})();
