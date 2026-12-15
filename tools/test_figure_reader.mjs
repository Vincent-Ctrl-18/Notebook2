// Exercise the same controls as the chapter reader with a DOM-only dialog shim.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { JSDOM } from "jsdom";

const code = readFileSync(new URL("../docs/assets/js/notes.js", import.meta.url), "utf8");
const panel = id => `<figure class="lesson-visual source-figure" id="${id}" data-figure-title="怎样从一班找到两个人？">
  <img alt="选择一个班" src="../assets/slides/databases/db01-match-one.webp">
  <figcaption>按住左边读。教材出处。</figcaption></figure>`;
const { window } = new JSDOM(`<article class="md-typeset">
  <div class="chapter-meta">第一章</div>${panel("visible")}
  <figure class="lesson-visual" id="widget" data-figure-title="怎样改变规则？"><figcaption><strong>改规则</strong></figcaption><select></select></figure>
  <h3 id="walk" data-figure-title="查表">一步步查表</h3>
  <figure id="unlisted"><figcaption>无独立入口</figcaption></figure>
  <img src="../assets/figs/fallback.svg" alt="向量图">
  <h2 id="quiz">自测题</h2>
  <details class="question"><summary>题目</summary><details class="success"><summary>答案</summary>${panel("answer")}</details></details>
</article>`, { url: "file:///D:/site/databases/test.html", runScripts: "outside-only" });

try {
  const { document, HTMLDialogElement, Event } = window;
  HTMLDialogElement.prototype.showModal = function () { this.open = true; };
  HTMLDialogElement.prototype.close = function () { this.open = false; this.dispatchEvent(new Event("close")); };
  Object.defineProperty(document, "currentScript", { value: { src: "file:///D:/site/assets/js/notes.js" } });
  window.eval(code);
  await new Promise(resolve => window.addEventListener("load", resolve, { once: true }));
  const find = selector => document.querySelector(selector);
  const toggle = find('[aria-controls="study-figure-index"]');
  const nav = find("#study-figure-index");
  assert(nav.hidden && !nav.children.length);
  toggle.click();
  assert(!nav.hidden);
  assert.deepEqual([...nav.children].map(link => link.hash), ["#visible", "#widget", "#walk"]);
  assert.equal(nav.firstElementChild.textContent, "怎样从一班找到两个人？");
  assert.equal(nav.querySelector('[href="#walk"] span').textContent, "动手试");
  assert.equal(nav.querySelector("img").alt, "");
  toggle.click();
  toggle.click();
  assert.equal(nav.children.length, 3);
  const dialog = find("dialog");
  const button = find("#visible .study-figure-enlarge");
  for (const item of [find("#visible img"), button, find('img[src$=".svg"]')]) {
    item.click();
    assert(dialog.open);
    assert.equal(find("dialog img").alt, item === button ? "选择一个班" : item.alt);
    assert.equal(find("dialog p").textContent, item.alt === "向量图" ? "向量图" : "按住左边读。教材出处。");
    assert.equal(find("[data-zoom]").textContent, "放大细节");
    find("[data-zoom]").click();
    assert.equal(find("[data-zoom]").textContent, "适合窗口");
    find("[data-close]").click();
    assert(!dialog.open);
    assert.equal(document.activeElement, item === button ? button : item.nextElementSibling);
  }
  console.log("Figure reader: index, hidden answers, captions, reopen, zoom, focus passed");
} finally {
  window.close();
}
