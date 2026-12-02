(() => {
  const demo = document.querySelector("[data-tcp-window-demo]");
  const fallback = demo?.nextElementSibling;
  if (!demo || !fallback?.classList.contains("tcp-window-fallback")) return;

  const blockSize = 100;
  const firstByte = 1001;
  const steps = [
    { label: "首次通告", ack: 1001, window: 400, nextUnsent: 1201 },
    { label: "窗口前推", ack: 1101, window: 500, nextUnsent: 1201 },
    { label: "剩余一格", ack: 1501, window: 100, nextUnsent: 1501 },
    { label: "零窗口", ack: 1601, window: 0, nextUnsent: 1601 },
  ];
  const labels = {
    acked: "已确认",
    sent: "已发未确认",
    available: "可新发",
    outside: "窗口外",
  };
  const controls = document.createElement("div");
  controls.className = "tcp-window-steps";
  controls.setAttribute("role", "group");
  controls.setAttribute("aria-label", "选择 TCP 窗口状态");
  const scale = document.createElement("div");
  scale.className = "tcp-window-scale";
  const cells = Array.from({ length: 6 }, (_, index) => {
    const start = firstByte + index * blockSize;
    const end = start + blockSize - 1;
    const cell = document.createElement("div");
    const range = document.createElement("span");
    range.className = "tcp-window-range";
    range.textContent = start + "–" + end;
    const state = document.createElement("span");
    state.className = "tcp-window-cell";
    cell.append(range, state);
    scale.append(cell);
    return { start, end, state };
  });
  const status = document.createElement("p");
  status.className = "tcp-window-status";
  status.setAttribute("role", "status");

  const buttons = steps.map(({ label }, index) => {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = label;
    button.addEventListener("click", () => render(index));
    controls.append(button);
    return button;
  });
  function render(activeIndex) {
    const { ack, window, nextUnsent } = steps[activeIndex];
    const right = ack + window - 1;
    buttons.forEach((button, index) => button.setAttribute("aria-pressed", String(index === activeIndex)));
    for (const { start, end, state } of cells) {
      const inWindow = start >= ack && end <= right;
      let kind = "outside";
      if (end < ack) kind = "acked";
      else if (inWindow) kind = start < nextUnsent ? "sent" : "available";
      state.dataset.kind = kind;
      state.toggleAttribute("data-window", inWindow);
      state.toggleAttribute("data-window-start", inWindow && start === ack);
      state.toggleAttribute("data-window-end", inWindow && end === right);
      state.textContent = labels[kind];
    }
    const rangeLabel = window ? "允许序号 " + ack + "–" + right : "当前没有可发送区间";
    status.textContent = "ACK " + ack + "　·　通告 " + window + " B　·　" + rangeLabel +
      "　·　可新发 " + (right + 1 - nextUnsent) + " B";
  }
  demo.append(controls, scale, status);
  render(0);
  fallback.hidden = true;
  demo.hidden = false;
})();
