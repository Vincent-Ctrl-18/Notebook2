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
    addExampleRecalls(article, questions);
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
    addFigureIndex(article, actions);
  }

  const examSolutions = [...article.querySelectorAll(":scope > details.success")]
    .filter((block) => block.querySelector("summary")?.textContent.trim() === "解答与评分");
  if (examSolutions.length) {
    const actions = actionGroup("模拟卷操作");
    actions.append(disclosureButton(examSolutions, "全部解答与评分"));
    for (const solution of examSolutions) solution.classList.add("study-mock-answer");
    for (const [label, withKey] of [["只打印题目", false], ["打印题目和解析", true]]) {
      const print = document.createElement("button");
      print.type = "button";
      print.textContent = label;
      print.addEventListener("click", () => {
        article.toggleAttribute("data-print-key", withKey);
        window.print();
      });
      actions.append(print);
    }
    window.addEventListener("afterprint", () => article.removeAttribute("data-print-key"));
    article.querySelector("h2").before(actions);
  }
}

// Bring only the original problem into a variant exercise. A previous visit may
// have left the original solution open, so never copy a solution subtree.
function addExampleRecalls(article, questions) {
  const examples = new Map();
  for (const example of article.querySelectorAll(".admonition.example")) {
    const title = example.querySelector(":scope > .admonition-title");
    const id = title?.textContent.match(/^例题\s*(\d+\.\d+)/u)?.[1];
    if (!id) continue;
    examples.set(id, examples.has(id) ? null : example);
  }

  for (const [index, question] of questions.entries()) {
    const answer = question.querySelector(":scope > details.success");
    if (!answer) continue;
    const prompt = [...question.children].filter(node => node.tagName !== "DETAILS")
      .map(node => node.textContent).join(" ");
    const references = new Set();
    for (const match of prompt.matchAll(/例题\s*(\d+\.\d+)(?:\s*[、和与]\s*(\d+\.\d+))?/gu)) {
      references.add(match[1]);
      if (match[2]) references.add(match[2]);
    }
    for (const id of references) {
      const example = examples.get(id);
      if (!example) continue;
      const recall = document.createElement("details");
      recall.className = "study-recall";
      const summary = document.createElement("summary");
      summary.textContent = "回看例题 " + id + " 的题面";
      recall.append(summary);
      recall.addEventListener("toggle", () => {
        if (!recall.open || recall.childElementCount > 1) return;
        const fragment = document.createDocumentFragment();
        for (const child of example.children) {
          if (child.matches("details.success")) break;
          if (!child.matches(".admonition-title, script, style, link")) fragment.append(child.cloneNode(true));
        }
        fragment.querySelectorAll("details, button, script, .cg-toolbar").forEach(node => node.remove());
        fragment.querySelectorAll(".study-zoomable").forEach(node => node.classList.remove("study-zoomable"));
        // Graphs can carry SVG markers and accessible titles. Rebase those
        // references so the copy remains valid even if several questions open.
        const prefix = "recall-" + index + "-" + id.replace(".", "-") + "-";
        const ids = new Set([...fragment.querySelectorAll("[id]")].map(node => node.id));
        if (ids.size) {
          for (const node of fragment.querySelectorAll("*")) {
            if (node.id) node.id = prefix + node.id;
            for (const attr of ["aria-labelledby", "aria-describedby", "for"]) {
              if (!node.hasAttribute(attr)) continue;
              node.setAttribute(attr, node.getAttribute(attr).split(/\s+/)
                .map(key => ids.has(key) ? prefix + key : key).join(" "));
            }
            for (const attr of ["marker-start", "marker-end", "clip-path", "href", "fill"]) {
              if (!node.hasAttribute(attr)) continue;
              node.setAttribute(attr, node.getAttribute(attr).replace(/#([\w.-]+)/g,
                (text, key) => ids.has(key) ? "#" + prefix + key : text));
            }
          }
        }
        recall.append(fragment);
      });
      answer.before(recall);
    }
  }
}

// Index the visible teaching figures, never a worked answer or self-test.
function addFigureIndex(article, actions) {
  const figures = [...article.querySelectorAll("[data-figure-title][id]")]
    .filter(item => !item.closest("details") && item.dataset.figureTitle.trim());
  if (!figures.length) return;
  const nav = document.createElement("nav");
  nav.className = "study-figure-index";
  nav.id = "study-figure-index";
  nav.hidden = true;
  nav.setAttribute("aria-label", "本章图解目录");
  const toggle = document.createElement("button");
  toggle.type = "button";
  toggle.setAttribute("aria-controls", nav.id);
  toggle.setAttribute("aria-expanded", "false");
  toggle.textContent = "图解目录（" + figures.length + "）";
  toggle.addEventListener("click", () => {
    nav.hidden = !nav.hidden;
    toggle.setAttribute("aria-expanded", String(!nav.hidden));
    if (nav.childElementCount) return;
    for (const item of figures) {
      const link = document.createElement("a");
      const image = item.querySelector("img");
      link.href = "#" + encodeURIComponent(item.id);
      if (image) {
        const thumb = document.createElement("img");
        thumb.alt = "";
        thumb.loading = "lazy";
        thumb.src = image.src;
        link.append(thumb);
      } else {
        const type = document.createElement("span");
        type.textContent = !item.matches("figure") || item.querySelector("input, select, button") ? "动手试" : "图解";
        link.append(type);
      }
      link.append(item.dataset.figureTitle);
      nav.append(link);
    }
  });
  actions.append(toggle);
  actions.after(nav);
}

function addFigurePreviews(article) {
  const figures = article.querySelectorAll('.source-figure img, img[src*="/assets/figs/"][src$=".svg"]');
  if (!figures.length || !window.HTMLDialogElement?.prototype.showModal) return;

  const dialog = document.createElement("dialog");
  dialog.className = "study-figure-dialog";
  dialog.setAttribute("aria-labelledby", "study-figure-caption");
  dialog.innerHTML = '<div class="study-figure-dialog-bar">' +
    '<p id="study-figure-caption"></p><button type="button" data-zoom>放大细节</button>' +
    '<button type="button" data-close>关闭大图</button></div>' +
    '<div class="study-figure-window" tabindex="0" role="region" aria-label="图片，可放大后滚动查看">' +
    '<img alt=""></div>';
  const viewport = dialog.querySelector(".study-figure-window");
  const preview = dialog.querySelector("img");
  const caption = dialog.querySelector("p");
  const close = dialog.querySelector("[data-close]");
  const zoom = dialog.querySelector("[data-zoom]");
  let opener;
  let enlarged = false;

  // Keep the selected part in view, including when the fitted image is a
  // narrow portrait centered in a much wider dialog.
  function resizePreview(x = 0.5, y = 0.5) {
    if (!dialog.open || !preview.naturalWidth) return;
    const room = Math.max(100, window.innerHeight - caption.parentElement.offsetHeight - 96);
    const fit = Math.min(viewport.clientWidth, room * preview.naturalWidth / preview.naturalHeight);
    const width = enlarged ? Math.max(2 * fit, Math.min(1250, preview.naturalWidth)) : fit;
    viewport.style.maxHeight = room + "px";
    preview.style.width = width + "px";
    viewport.scrollLeft = preview.offsetWidth * x - viewport.clientWidth / 2;
    viewport.scrollTop = preview.offsetHeight * y - viewport.clientHeight / 2;
  }

  function setZoom(active, x, y) {
    enlarged = active;
    zoom.textContent = enlarged ? "适合窗口" : "放大细节";
    viewport.classList.toggle("is-enlarged", enlarged);
    resizePreview(x, y);
  }

  const onResize = () => resizePreview();
  preview.addEventListener("load", onResize);
  zoom.addEventListener("click", () => setZoom(!enlarged));
  preview.addEventListener("click", event => {
    const rect = preview.getBoundingClientRect();
    setZoom(!enlarged, (event.clientX - rect.left) / rect.width, (event.clientY - rect.top) / rect.height);
  });

  close.addEventListener("click", () => dialog.close());
  dialog.addEventListener("click", event => {
    if (event.target !== dialog) return;
    const box = dialog.getBoundingClientRect();
    if (event.clientX < box.left || event.clientX > box.right ||
        event.clientY < box.top || event.clientY > box.bottom) dialog.close();
  });
  dialog.addEventListener("close", () => {
    window.removeEventListener("resize", onResize);
    opener?.focus({ preventScroll: true });
  });

  for (const figure of figures) {
    if (figure.closest("a, button")) continue;
    const button = document.createElement("button");
    button.type = "button";
    button.className = "study-figure-enlarge";
    button.textContent = "查看大图";
    button.setAttribute("aria-label", "查看大图，" + figure.alt);
    button.setAttribute("aria-haspopup", "dialog");
    const open = () => {
      opener = button;
      caption.textContent = figure.closest(".source-figure")?.querySelector("figcaption")?.textContent.trim() || figure.alt;
      preview.alt = figure.alt;
      preview.src = figure.currentSrc || figure.src;
      dialog.showModal();
      setZoom(false);
      window.addEventListener("resize", onResize);
      close.focus();
    };
    button.addEventListener("click", open);
    figure.addEventListener("click", open);
    figure.classList.add("study-zoomable");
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
