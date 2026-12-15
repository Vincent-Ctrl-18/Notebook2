import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { JSDOM } from "jsdom";

const read = file => readFileSync(new URL("../docs/" + file, import.meta.url), "utf8");
const markdown = read("compilers/ch12-code-generation.md");
const panel = '<div class="cmp-acc"' + markdown.split('<div class="cmp-acc"')[1].split("<script")[0];
const { window } = new JSDOM(panel, { runScripts: "outside-only" });
const find = selector => window.document.querySelector(".cmp-acc " + selector);
const element = name => find("[data-" + name + "]");
const select = (name, value) => {
  element(name).value = String(value);
  element(name).dispatchEvent(new window.Event("change"));
};
const click = name => element(name).click();
const current = () => [...find('tr[aria-current="step"]').cells].map(cell => cell.textContent);
const explain = () => element("explain").textContent;
const rows = () => [...find("tbody").rows];
assert.ok(window.document.querySelector(".cmp-acc").hidden);
window.eval(read("assets/js/cmp-acc.js"));
assert.ok(!window.document.querySelector(".cmp-acc").hidden);
assert.deepEqual(current(), ["初始", "—", "1", "4", "3"]);
assert.equal(element("prev").disabled, true);
assert.equal(rows()[1].cells[1].textContent, "·");
for (const [op, acc, m2, m3] of [
  ["LD A", 2, 1, 4], ["MULT B", 6, 1, 4], ["ADD C", 10, 1, 4], ["ST T2", 10, 10, 4],
  ["LD C", 4, 10, 4], ["MULT D", 4, 10, 4], ["ST T3", 4, 10, 4], ["LD T2", 10, 10, 4],
  ["SUB T3", 6, 10, 4], ["MULT A", 12, 10, 4],
]) {
  click("next");
  assert.deepEqual(current(), [op, acc, m2, m3, 3].map(String));
}
assert.ok(element("next").disabled);
click("prev");
assert.equal(current()[0], "SUB T3");
select("factor", 2);
assert.deepEqual(current(), ["SUB T3", "2", "10", "8", "3"]);
click("reset");
assert.ok(element("reset").disabled);
assert.deepEqual(current(), ["初始", "—", "1", "4", "3"]);

// verify/compilers/ch12_code_generation.py executes the same instruction sequences.
const results = {
  original: [10, "", "12", "4"],
  drop2: [9, "! LD C", "−6", "−14"],
  drop3: [9, "! LD T2", "12", "12"],
  reverse: [8, "! SUB T2", "−12", "−4"],
  reload: [11, "! LD A", "6", "6"],
};
assert.deepEqual([...element("program").options].map(option => option.value), Object.keys(results));
for (const [mode, [count, error, first, second]] of Object.entries(results)) {
  select("program", mode);
  assert.ok(element("prev").disabled);
  assert.equal(rows().length, count + 1);
  assert.equal(find("tbody [aria-label]"), null);
  select("factor", 1);
  click("end");
  assert.equal(current()[1], first);
  assert.ok(explain().startsWith("目标值 12，实际值 " + first));
  if (mode === "drop3") assert.match(explain(), /碰巧答对/);
  assert.equal(find("tbody [aria-label]")?.textContent ?? "", error);
  select("factor", 2);
  assert.ok(element("next").disabled);
  assert.equal(current()[1], second);
  assert.ok(explain().startsWith("目标值 4，实际值 " + second));
  if (mode !== "original") assert.match(explain(), /第一处失误/);
  while (!element("prev").disabled) click("prev");
  assert.deepEqual(current(), ["初始", "—", "1", "4", "3"]);
}
window.close();
console.log("编译 ACC 纠错通过 5 组指令与两组输入的数值、错误定位和前后跳转检查");
