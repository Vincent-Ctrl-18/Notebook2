(() => {
  const lab = document.getElementById("db01-follow");
  const chart = lab.querySelector(".db-roster");
  const extra = lab.querySelector("[data-extra]");
  const nodes = [...chart.querySelectorAll("[data-id]")];
  const paths = [...chart.querySelectorAll("[data-edge]")];

  function startAt(id) {
    const fromClass = id.startsWith("c");
    const endpoints = new Set();
    chart.toggleAttribute("data-testing", extra.checked);
    for (const path of paths) {
      const [left, right] = path.dataset.edge.split(" ");
      const enabled = extra.checked || !path.classList.contains("db-trial");
      const follow = enabled && (left === id || right === id);
      path.classList.toggle("db-path", follow);
      if (follow) endpoints.add(fromClass ? right : left);
    }
    let start;
    const names = [];
    for (const node of nodes) {
      const current = node.dataset.id === id;
      const counted = endpoints.has(node.dataset.id);
      node.setAttribute("aria-pressed", String(current));
      node.classList.toggle("db-connected", counted);
      if (current) start = node.textContent;
      if (counted) names.push(node.textContent);
    }
    chart.querySelector('[data-side="class"]').classList.toggle("db-count", !fromClass);
    chart.querySelector('[data-side="student"]').classList.toggle("db-count", fromClass);

    const reading = fromClass ? " 名学生。校规允许一个班有多名学生，在学生旁读 n。" :
      " 个班。校规只允许一名学生属于一个班，在班级旁读 1。";
    lab.querySelector(".db-result").textContent =
      "固定" + start + "，能找到" + names.join("、") + "，共 " + names.length + reading;
    let reason;
    if (extra.checked) {
      reason = "虚线是拟增加的登记。张春会同时属于一班和二班，超过上限。这条登记不能通过。";
    } else if (fromClass) {
      reason = names.length === 1 ?
        "程军是目前唯一的学生。二班还能接收其他同学，n 不会因为今天只有一人就变成 1。" :
        "现在从张春出发，只能回到一班。一名学生至多属于一个班，所以班级旁写 1。";
    } else {
      reason = "反过来看，" + names[0] + "可以接收多名学生，所以学生旁写 n。";
    }
    lab.querySelector("[data-decision]").textContent = reason;
  }

  for (const node of nodes) {
    node.disabled = false;
    node.addEventListener("click", () => startAt(node.dataset.id));
  }
  extra.addEventListener("change", () => startAt("s2"));
  lab.querySelector("[data-reset]").addEventListener("click", () => {
    extra.checked = false;
    startAt("c1");
  });
  lab.querySelector(".db-controls").hidden = false;
  startAt("c1");
})();
