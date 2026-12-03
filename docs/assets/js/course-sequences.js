(() => {
  for (const figure of document.querySelectorAll(".course-sequence")) {
    const events = [...figure.querySelectorAll(".sq-event")];
    if (events.length < 2) continue;
    const bar = document.createElement("div");
    bar.className = "sq-controls";
    bar.setAttribute("role", "group");
    bar.setAttribute("aria-label", "时序图逐步阅读");
    const status = document.createElement("span");
    status.setAttribute("role", "status");
    const [previous, next, overview] = ["上一步", "下一步", "看全图"].map(name => {
      const button = document.createElement("button");
      button.type = "button";
      button.textContent = name;
      return button;
    });
    let active = -1;
    function select(index) {
      active = index;
      for (const [i, event] of events.entries()) {
        event.classList.toggle("sq-muted", index >= 0 && i !== index);
        event.classList.toggle("sq-active", i === index);
      }
      previous.disabled = index <= 0;
      next.disabled = index === events.length - 1;
      overview.disabled = index < 0;
      status.textContent = index < 0 ? "按时间自上而下阅读" :
        (index + 1) + " / " + events.length + "　" + events[index].dataset.description;
    }
    previous.addEventListener("click", () => select(active - 1));
    next.addEventListener("click", () => select(active + 1));
    overview.addEventListener("click", () => select(-1));
    select(-1);
    bar.append(previous, next, overview, status);
    figure.append(bar);
  }
})();
