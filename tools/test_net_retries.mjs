// Exercise the live controls and the static text in the network chapter.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { JSDOM } from "jsdom";

const read = file => readFileSync(new URL("../docs/" + file, import.meta.url), "utf8");
const chapter = read("networks/ch03-data-link-layer.md");
const markup = chapter.match(/<figure [^>]*id="net03-retries"[\s\S]*?<\/figure>/)?.[0];
assert(markup && chapter.includes("../assets/js/net-retries.js"));
const {window} = new JSDOM(markup, {runScripts: "outside-only"});
try {
  const query = selector => window.document.querySelector(selector);
  const control = key => query("[data-" + key + "]");
  const set = (key, value, event) => {
    control(key).value = String(value);
    control(key).dispatchEvent(new window.Event(event, {bubbles: true}));
  };
  assert(control("live").hidden);
  assert.match(query(".net-retry-fallback").textContent, /重发 2 至 6 号/);
  window.eval(read("assets/js/net-retries.js"));
  assert(!control("live").hidden);
  for (const lost of [2, 4, 3, 2]) {
    set("loss", lost, "change");
    assert.equal(control("step").value, "7");
    const state = key => [...control(key).children].map(cell => cell.dataset.state);
    const end = 8 + 7 - lost;
    for (let step = 0; step <= end; step++) {
      set("step", step, "input");
      const seen = Math.min(step, 7);
      const resends = Math.max(0, step - 8);
      const shared = i => i >= seen ? "未到" : i < lost ? "交付" : i === lost ? "丢失" : null;
      const ids = [0, 1, 2, 3, 4, 5, 6];
      const gbn = ids.map(i => resends && i < lost + resends ? "交付" : shared(i) ?? "丢弃");
      const sr = ids.map(i => resends ? "交付" : shared(i) ?? "暂存");
      assert.deepEqual(state("gbn"), gbn);
      assert.deepEqual(state("sr"), sr);
      assert.equal(control("prev").disabled, !step);
      assert.equal(control("next").disabled, step === end);
      const delivered = row => row.filter(value => value === "交付").length;
      assert.equal(control("counts").textContent,
        "GBN 已交付 " + delivered(gbn) + " 帧，重发 " + resends + " 帧。SR 已交付 " +
        delivered(sr) + " 帧，重发 " + Math.min(resends, 1) + " 帧。");
    }
    control("start").click();
    assert.equal(control("step").value, "0");
    control("next").click();
    assert.equal(control("step").value, "1");
    control("prev").click();
    assert.equal(control("step").value, "0");
  }
} finally {
  window.close();
}
