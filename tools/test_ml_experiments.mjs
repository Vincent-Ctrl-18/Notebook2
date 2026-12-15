// Exercise the actual ML examples, including the no-script fallback.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { JSDOM } from "jsdom";

const read = name => readFileSync(new URL("../docs/" + name, import.meta.url), "utf8");

function checkLab(file, id, script, test) {
  const article = read("ml/" + file + ".md");
  const anchor = article.indexOf('id="' + id + '"');
  const start = article.lastIndexOf("<figure", anchor);
  const end = article.indexOf("</figure>", anchor);
  assert(anchor > start && start >= 0 && end > anchor);
  assert(article.includes("../assets/js/" + script + ".js"));
  const { window } = new JSDOM(article.slice(start, end + 9), { runScripts: "outside-only" });
  try {
    const root = window.document.getElementById(id);
    const find = selector => root.querySelector(selector);
    const all = selector => [...root.querySelectorAll(selector)];
    assert(find(".ml-controls").hidden);
    for (const slider of all('input[type="range"]')) {
      assert(slider.id && slider.labels.length === 1);
      assert(find('output[for="' + slider.id + '"]'));
    }
    const initial = root.querySelector("[aria-live]").textContent;
    window.eval(read("assets/js/" + script + ".js"));
    assert(!find(".ml-controls").hidden);
    assert.equal(root.querySelector("[aria-live]").textContent, initial);
    const input = (selector, value) => {
      const control = find(selector);
      control.value = String(value);
      const event = control.tagName === "SELECT" ? "change" : "input";
      control.dispatchEvent(new window.Event(event, { bubbles: true }));
    };
    test({ find, all, input });
  } finally {
    window.close();
  }
}

checkLab("ch02-model-evaluation", "ml02-threshold", "ml-roc", ({ find, all, input }) => {
  const states = [
    [0, 0, "0", "0", "未定义"], [1, 0, "0", "0.25", "1"],
    [1, 1, "0.25", "0.25", "0.5"], [2, 2, "0.5", "0.5", "0.5"],
    [3, 2, "0.5", "0.75", "0.6"], [4, 2, "0.5", "1", "0.667"],
    [4, 3, "0.75", "1", "0.571"], [4, 4, "1", "1", "0.5"],
  ];
  const group = name => find('[data-count="' + name + '"]').textContent;
  states.forEach(([tp, fp, fpr, recall, precision], step) => {
    input("input", step);
    assert.equal(group("TP"), "TP " + tp);
    assert.equal(group("FP"), "FP " + fp);
    assert.equal(group("TN"), "TN " + (4 - fp));
    assert.equal(group("FN"), "FN " + (4 - tp));
    assert.equal(all("[data-detected]").length, tp + fp);
    assert.equal(all("[data-error]").length, 4 - tp + fp);
    assert.equal(find("[data-roc]").textContent, "ROC (" + fpr + ", " + recall + ")");
    assert.equal(find("[data-pr]").textContent, "P–R (" + recall + ", " + precision + ")");
    assert.equal(find("[data-raise]").disabled, step === 0);
    assert.equal(find("[data-lower]").disabled, step === 7);
  });
  find("[data-reset]").click();
  assert.equal(find("output").textContent, "0.56");
  find("[data-raise]").click();
  assert.equal(find("output").textContent, "0.65");
  assert.equal(all("[data-detected]").length, 2);
  find("[data-lower]").click();
  assert.deepEqual(all("[data-score] em").map(e => e.textContent),
    ["TP", "FP", "TP", "FP", "FN", "FN", "TN", "TN"]);
});

checkLab("ch03-linear-models", "ml03-residuals", "ml-residuals", ({ find, all, input }) => {
  for (let a = -0.5; a <= 3.5; a += 0.25) {
    input("input", a);
    const sse = 2 * (a - 1.5) ** 2 + 1.5;
    const y = all("[data-gap]").map(gap => (197 - Number(gap.getAttribute("y2"))) / 23);
    assert.deepEqual(y, [3 - a, 3, 3 + a]);
    assert.equal(Number(find("[data-loss]").getAttribute("cx")), 365 + 70 * a);
    assert.equal(Number(find("[data-loss]").getAttribute("cy")), 197 - 16 * sse);
    assert(find("[aria-live]").textContent.endsWith("平方和为 " + sse + "。"));
  }
  find("[data-best]").click();
  assert.equal(find("output").textContent, "1.5");
  assert(find("[aria-live]").textContent.includes("−0.5、1、−0.5"));
  find("[data-reset]").click();
  assert.equal(find("output").textContent, "0");
});

checkLab("ch09-clustering", "ml09-border", "ml-border", ({ find, all, input }) => {
  // Cells are named by position, independent of the order of cluster discovery.
  const byCoordinate = all("[data-coordinate]");
  const expected = [
    ["111102222", "000000000", "000000000"],
    ["111111111", "111112222", "000000000"],
    ["111111111", "111111111", "111111111"],
  ];
  for (let eps = 1; eps <= 3; eps++) {
    input("[data-radius]", eps);
    for (let min = 3; min <= 5; min++) {
      input("[data-min]", min);
      for (const reverse of [false, true]) {
        const groups = reverse && eps === 2 && min === 4 ? "111122222" : expected[eps-1][min-3];
        assert.equal(byCoordinate.map(el => el.dataset.cluster).join(""), groups);
        assert.equal(find("[data-reverse]").textContent, reverse ? "改从左侧开始" : "改从右侧开始");
        byCoordinate.forEach((cell, idx) => {
          const x = Number(cell.dataset.coordinate);
          const count = byCoordinate.filter(c => Math.abs(Number(c.dataset.coordinate)-x) <= eps).length;
          assert.equal(cell.querySelector("i").textContent, String(count));
          assert.equal(cell.hasAttribute("data-near"), Math.abs(x-5) <= eps);
          assert.equal(cell.querySelector("em").textContent,
            count >= min ? "核心" : (groups[idx] === "0" ? "噪声" : "边界"));
        });
        find("[data-reverse]").click();
      }
    }
  }
  find("[data-reset]").click();
  assert.equal(find("[data-eps]").textContent, "2");
  assert.equal(find("[data-limit]").textContent, "4");
  assert(find("[data-neighborhood]").textContent.includes("甲簇的边界点"));
});

checkLab("ch10-reinforcement-learning", "ml10-step", "ml-step", ({ find, all, input }) => {
  assert(all(".ml-controls").every(group => !group.hidden));
  for (const [caseName, values] of [
    ["explore", [1, 4]], ["greedy", [4, 4]], ["terminal", [0, 0]],
  ]) {
    input("select", caseName);
    for (let discount = 0; discount < 10; discount++) {
      input("[data-gamma]", discount / 10);
      for (let rate = 0; rate <= 10; rate++) {
        input("[data-alpha]", rate / 10);
        const actual = all(".ml-td strong").map(node => Number(node.textContent));
        const expected = values.map(future =>
          (200 + rate * (discount * future - 10)) / 100);
        assert.deepEqual(actual, expected);
        all(".ml-td i").forEach((bar, idx) => {
          assert(Math.abs(parseFloat(bar.style.width) - 20 * expected[idx]) < 1e-8);
        });
      }
    }
  }
  find("[data-reset]").click();
  assert.equal(find("select").value, "explore");
  assert.equal(find("[data-gap]").textContent, "两种新值相差 1.2。");
});
