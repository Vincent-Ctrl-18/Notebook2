const sidebarPreferencePrefix = new URL("../../", document.currentScript.src).pathname + "study-sidebar:";

function addSidebarControls() {
  const title = document.querySelector("[data-md-component='header-title']");
  if (!title) return;

  const controls = document.createElement("div");
  controls.className = "study-sidebar-controls";
  controls.setAttribute("role", "group");
  controls.setAttribute("aria-label", "目录显示");

  for (const [side, name] of [["primary", "课程目录"], ["secondary", "本页目录"]]) {
    const panel = document.querySelector(".md-sidebar--" + side);
    if (!panel?.querySelector(".md-nav__link")) continue;
    panel.id = "study-sidebar-" + side;

    const key = sidebarPreferencePrefix + side;
    let collapsed = false;
    try {
      collapsed = localStorage.getItem(key) === "collapsed";
    } catch {}

    const button = document.createElement("button");
    button.type = "button";
    button.className = "study-sidebar-toggle study-sidebar-toggle--" + side;
    button.setAttribute("aria-controls", panel.id);

    function update() {
      panel.toggleAttribute("data-study-collapsed", collapsed);
      button.setAttribute("aria-expanded", String(!collapsed));
      button.textContent = (collapsed ? "展开" : "收起") + name;
    }

    button.addEventListener("click", () => {
      collapsed = !collapsed;
      update();
      try {
        if (collapsed) localStorage.setItem(key, "collapsed");
        else localStorage.removeItem(key);
      } catch {}
    });
    update();
    controls.append(button);
  }
  if (controls.childElementCount) title.after(controls);
}

function styleAnnotations(article) {
  for (const paragraph of article.querySelectorAll("p")) {
    const lead = paragraph.firstElementChild;
    if (lead?.tagName !== "STRONG" || paragraph.firstChild !== lead) continue;

    const label = lead.textContent.trim();
    const source = /^(读课件|对照课件)/u.test(label);
    const explanation = /^(读图|图旁|表旁|公式旁|公式|解题|推导)批注/u.test(label);
    if (source || explanation) paragraph.classList.add("study-annotation");
    if (source) paragraph.classList.add("study-annotation--source");
  }
}

function actionGroup(label) {
  const actions = document.createElement("div");
  actions.className = "study-reading-actions";
  actions.setAttribute("role", "group");
  actions.setAttribute("aria-label", label);
  return actions;
}

function disclosureButton(blocks, label, containers = []) {
  const toggle = document.createElement("button");
  toggle.type = "button";
  const allOpen = () => blocks.every((block) => block.open) &&
    containers.every((container) => container.open);
  const updateToggle = () => {
    const opened = allOpen();
    toggle.textContent = (opened ? "收起" : "展开") + label;
    toggle.setAttribute("aria-expanded", String(opened));
  };
  toggle.addEventListener("click", () => {
    const open = !allOpen();
    if (open) for (const container of containers) container.open = true;
    for (const block of blocks) {
      block.open = open;
      if (!open) {
        for (const nested of block.querySelectorAll("details[open]")) nested.open = false;
      }
    }
    updateToggle();
  });
  for (const block of [...blocks, ...containers]) block.addEventListener("toggle", updateToggle);
  updateToggle();
  return toggle;
}

function addStudyActions(article) {
  const meta = article.querySelector(".chapter-meta");
  const selfTest = [...article.querySelectorAll("h2[id]")]
    .find((heading) => heading.firstChild?.textContent.trim() === "自测题");
  const questions = [...article.querySelectorAll(":scope > details.question")];
  if (selfTest && questions.length) {
    const quizActions = actionGroup("自测题操作");
    const solutions = questions.flatMap((question) => [...question.querySelectorAll(":scope > details.success")]);
    quizActions.append(disclosureButton(questions, "全部题面"));
    if (solutions.length) quizActions.append(disclosureButton(solutions, "全部答案", questions));
    selfTest.after(quizActions);
  }

  if (meta && selfTest) {
    const actions = actionGroup("本章阅读操作");
    const examples = [...article.querySelectorAll(".admonition.example > details.success")];
    if (examples.length) actions.append(disclosureButton(examples, "例题解答"));
    const jump = document.createElement("a");
    jump.href = "#" + encodeURIComponent(selfTest.id);
    jump.textContent = "前往自测";
    actions.append(jump);
    meta.after(actions);
  }

  const examSolutions = [...article.querySelectorAll(":scope > details.success")]
    .filter((block) => block.querySelector("summary")?.textContent.trim() === "解答与评分");
  if (examSolutions.length) {
    const actions = actionGroup("模拟卷操作");
    actions.append(disclosureButton(examSolutions, "全部解答与评分"));
    article.querySelector("h2").before(actions);
  }
}

function addFigurePreviews(article) {
  const figures = [...article.querySelectorAll('img[src*="/assets/figs/"][src$=".svg"]')];
  if (!figures.length) return;

  const dialog = document.createElement("dialog");
  dialog.className = "study-figure-dialog";
  dialog.setAttribute("aria-labelledby", "study-figure-caption");
  dialog.innerHTML = '<div class="study-figure-dialog-bar">' +
    '<p id="study-figure-caption"></p><button type="button">关闭大图</button></div>' +
    '<img alt="">';
  const preview = dialog.querySelector("img");
  const caption = dialog.querySelector("p");
  const close = dialog.querySelector("button");
  let opener;

  close.addEventListener("click", () => dialog.close());
  dialog.addEventListener("close", () => opener?.focus({ preventScroll: true }));

  for (const figure of figures) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "study-figure-enlarge";
    button.textContent = "查看大图";
    button.setAttribute("aria-label", "查看大图，" + figure.alt);
    button.setAttribute("aria-haspopup", "dialog");
    button.addEventListener("click", () => {
      opener = button;
      caption.textContent = figure.alt;
      preview.src = figure.currentSrc || figure.src;
      dialog.showModal();
      close.focus();
    });
    figure.after(button);
  }
  document.body.append(dialog);
}

document.addEventListener("DOMContentLoaded", () => {
  addSidebarControls();
  document.querySelectorAll(".arithmatex").forEach((node) => {
    const source = node.textContent.trim();
    katex.render(source.slice(2, -2), node, {
      displayMode: source.startsWith("\\["),
      throwOnError: false,
      output: "htmlAndMathml",
    });
  });

  const article = document.querySelector("article.md-typeset");
  if (article) {
    styleAnnotations(article);
    addStudyActions(article);
    addFigurePreviews(article);
  }
});
