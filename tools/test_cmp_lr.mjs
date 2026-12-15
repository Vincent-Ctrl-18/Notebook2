import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { JSDOM } from "jsdom";

const read = file => readFileSync(new URL("../docs/" + file, import.meta.url), "utf8");
const markdown = read("compilers/ch07-lr-parsing.md");
const panel = markdown.split('<div class="cmp-lr"')[1].split("<script")[0];
const source = markdown.split('<div class="cmp-lr-source"')[1].split("</div>")[0];
const rows = source.split("\n").filter(row => /^\s*\| \d+ \|/.test(row)).map(row =>
  row.trim().slice(1, -1).split("|").map(cell => cell.replaceAll("`", "").trim())
);
assert.equal(rows.length, 12);
const markup = rows.map(row => "<tr><td>" + row.join("</td><td>") + "</td></tr>").join("");
const { window } = new JSDOM(
  '<div class="cmp-lr-source"><table>' + markup + '</table></div><div class="cmp-lr"' + panel,
  { runScripts: "outside-only" }
);
const find = selector => window.document.querySelector(".cmp-lr " + selector);
const show = name => find("[data-" + name + "]").textContent.trim();
const click = name => find("[data-" + name + "]").click();
assert.equal(window.document.querySelector(".cmp-lr").hidden, true);
window.eval(read("assets/js/cmp-lr.js"));
assert.equal(window.document.querySelector(".cmp-lr").hidden, false);
assert.ok(find("[data-prev]").disabled);
assert.equal(show("step"), "第 1 步，共 14 步");
const seek = number => {
  find("input").value = number;
  find("input").dispatchEvent(new window.Event("input"));
};
seek(6);
assert.match(show("explain"), /ACTION\(5, \+\) = r6.*GOTO\(7, F\) = 10/);
click("next");
assert.equal(show("input"), "+i#");
assert.equal(show("states"), "0 2 7 10");
assert.equal(show("symbols"), "# T * F");
assert.match(show("explain"), /ACTION\(10, \+\) = r3.*10、7、2.*GOTO\(0, T\) = 2/);
assert.equal(find("[data-action] strong").textContent, "+r3");
assert.equal(find("[data-goto] strong").textContent, "T2");
click("next");
assert.equal(show("input"), "+i#");
assert.match(show("explain"), /GOTO\(0, E\) = 1/);
click("next");
assert.equal(show("input"), "+i#");
assert.match(show("explain"), /ACTION\(1, \+\) = S6/);
click("next");
assert.equal(show("input"), "i#");
click("prev");
assert.equal(show("input"), "+i#");
click("reset");
assert.equal(show("states"), "0");
assert.equal(show("symbols"), "#");

// The expected actions are also derived by verify/compilers/ch07_lr_parsing.py.
const expected = {
  "i*i+i": "S5 r6 r4 S7 S5 r6 r3 r2 S6 S5 r6 r4 r1 acc",
  "i+i*i": "S5 r6 r4 r2 S6 S5 r6 r4 S7 S5 r6 r3 r1 acc",
  "(i+i)*i": "S4 S5 r6 r4 r2 S6 S5 r6 r4 r1 S11 r5 r4 S7 S5 r6 r3 r2 acc",
  i: "S5 r6 r4 r2 acc",
  "i+*i": "S5 r6 r4 r2 S6 ERROR",
  "(i+i": "S4 S5 r6 r4 r2 S6 S5 r6 r4 r1 ERROR",
};
const select = find("select");
assert.deepEqual([...select.options].map(option => option.value), Object.keys(expected));
for (const [word, path] of Object.entries(expected)) {
  select.value = word;
  select.dispatchEvent(new window.Event("change"));
  const actions = path.split(" ");
  assert.equal(find("input").value, "1");
  assert.equal(Number(find("input").max), actions.length);
  for (const action of actions) {
    assert.equal(show("explain").match(/ = (\w+)/)[1], action);
    const before = show("input");
    const done = action === "acc" || action === "ERROR";
    assert.equal(find("[data-next]").disabled, done);
    assert.equal(Boolean(find("[data-goto] strong")), action.startsWith("r"));
    click("next");
    assert.equal(show("input"), action.startsWith("S") ? before.slice(1) : before);
  }
  if (word === "i+*i") assert.match(show("explain"), /标识符或左括号/);
  if (word === "(i+i") assert.match(show("explain"), /加号或右括号/);
}
window.close();
console.log("编译 LR 步进查表通过 6 个输入串、归约双查表与前后跳转检查");
