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

function addStudyActions(article) {
  const meta = article.querySelector(".chapter-meta");
  const selfTest = [...article.querySelectorAll("h2[id]")]
    .find((heading) => heading.firstChild?.textContent.trim() === "自测题");
  const answers = [...article.querySelectorAll(".admonition.example > details.success")];
  if (!meta || !selfTest || answers.length === 0) return;

  const actions = document.createElement("div");
  actions.className = "study-reading-actions";
  actions.setAttribute("role", "group");
  actions.setAttribute("aria-label", "本章阅读操作");

  const toggle = document.createElement("button");
  toggle.type = "button";
  const updateToggle = () => {
    const allOpen = answers.every((answer) => answer.open);
    toggle.textContent = allOpen ? "收起例题解答" : "展开例题解答";
    toggle.setAttribute("aria-expanded", String(allOpen));
  };
  toggle.addEventListener("click", () => {
    const open = answers.some((answer) => !answer.open);
    for (const answer of answers) answer.open = open;
    updateToggle();
  });
  for (const answer of answers) answer.addEventListener("toggle", updateToggle);
  updateToggle();

  const jump = document.createElement("a");
  jump.href = "#" + encodeURIComponent(selfTest.id);
  jump.textContent = "前往自测";

  actions.append(toggle, jump);
  meta.after(actions);
}

document.addEventListener("DOMContentLoaded", () => {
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
  }
});
