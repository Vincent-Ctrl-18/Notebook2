// Use the actual inline figures, including the fallback content shown before JS runs.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { JSDOM } from "jsdom";

const read = path => readFileSync(new URL("../docs/" + path, import.meta.url), "utf8");

async function checkFigure(page, id, script, check) {
  const source = read(page);
  const anchor = source.indexOf('id="' + id + '"');
  assert(anchor >= 0, id);
  const start = source.lastIndexOf("<figure", anchor);
  const end = source.indexOf("</figure>", anchor) + 9;
  assert(start >= 0 && end > anchor && source.includes("../assets/js/" + script));
  const { window } = new JSDOM(source.slice(start, end), { runScripts: "outside-only" });
  try {
    const figure = window.document.getElementById(id);
    window.eval(read("assets/js/" + script));
    await new Promise(resolve => window.addEventListener("load", resolve, { once: true }));
    const find = selector => figure.querySelector(selector);
    const change = value => {
      find("input").value = String(value);
      find("input").dispatchEvent(new window.Event("input", { bubbles: true }));
    };
    check(find, change);
  } finally {
    window.close();
  }
}

await checkFigure("databases/ch01-introduction.md", "enrollment-rules", "enrollment-rules.js", find => {
  const courses = find("#rules-courses"), students = find("#rules-students");
  assert(!find(".db-rule-inputs").hidden);
  const cases = [
    ["m", "n", "多对多"], ["m", "1", "多对一"], ["1", "1", "一对一"],
    ["1", "n", "一对多"], ["m", "n", "多对多"],
  ];
  for (const [left, right, name] of cases) {
    for (const [select, value] of [[courses, right], [students, left]]) {
      select.value = value;
      select.dispatchEvent(new select.ownerDocument.defaultView.Event("change", { bubbles: true }));
    }
    assert.equal(find("[data-students]").textContent, left);
    assert.equal(find("[data-courses]").textContent, right);
    assert(find("[data-result]").textContent.includes(left + ":" + right + "（" + name + "）"));
    assert.equal(find("[data-course-reason]").textContent.includes("还能选数学"), right === "n");
    assert.equal(find("[data-student-reason]").textContent.includes("也能选数据库"), left === "m");
  }
});

await checkFigure("ml/ch00-math-foundations.md", "free-variable", "free-variable.js", (find, change) => {
  assert(!find(".solution-control").hidden);
  const point = find("[data-solution-point]");
  for (let i = -4; i <= 4; i++) {
    change(i / 2);
    assert.equal(+point.getAttribute("cx"), 192 + i * 34);
    assert.equal(+point.getAttribute("cy"), 124 - i * 17);
    assert.equal(find("[data-solution-note]").textContent.includes("零解"), i === 0);
  }
});

await checkFigure("networks/ch05b-routing-ipv6.md", "bgp-preference", "bgp-preference.js", find => {
  assert(!find(".plot-controls").hidden);
  for (const [pref, via] of [[100, "3"], [120, "2"], [100, "3"]]) {
    find('[data-preference="' + pref + '"]').click();
    assert.equal(find('[aria-pressed="true"]').dataset.preference, String(pref));
    assert.equal(find("[data-selected]").dataset.via, via);
    assert(!find("[data-selected] ~ [data-selected]"));
    assert(find(".plot-readout").textContent.split("。")[0].includes("AS" + via));
  }
});

await checkFigure("ml/ch11-neural-networks.md", "sigmoid-tangent", "sigmoid-tangent.js", (find, change) => {
  const line = find("[data-sigmoid-tangent]");
  for (let i = -50; i <= 50; i++) {
    const z = i / 10;
    change(z);
    const y = 1 / (1 + Math.exp(-z));
    const [x1, y1, x2, y2] = ["x1", "y1", "x2", "y2"].map(key => +line.getAttribute(key));
    const slope = (y1 - y2) * 44 / ((x2 - x1) * 180);
    assert(Math.abs(slope - y * (1 - y)) < 1e-10);
    assert(find(".plot-readout").textContent.includes(y.toFixed(4)));
  }
  find("button").click();
  assert.equal(find("input").value, "0");
});

await checkFigure("architecture/ch04b-pipeline.md", "pipeline-hazard", "pipeline-timing.js", find => {
  for (const cycle of [4, 5, 6, 4]) {
    find(".pipeline-board-actions button:nth-child(" + (cycle - 3) + ")").click();
    assert.equal(find("[data-current]").dataset.pipelineCycle, String(cycle));
    const direction = find(".pipeline-board-path");
    assert(direction.textContent.includes("第 " + cycle + " 拍"));
    assert.equal(direction.textContent.includes("EX 接收 9"), cycle === 6);
  }
});
