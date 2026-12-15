// Exercise the real page tables, controls and no-script answers.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { JSDOM } from "jsdom";

function withLab(page, id, run) {
  const read = path => readFileSync(new URL("../docs/" + path, import.meta.url), "utf8");
  const source = read("databases/" + page + ".md");
  const at = source.indexOf('id="' + id + '"');
  assert(at >= 0, id);
  const section = source.slice(source.lastIndexOf("<figure", at), source.indexOf("</script>", at));
  const script = section.match(/<script defer src="\.\.\/(assets\/js\/db-[\w-]+\.js)"/)?.[1];
  assert(script);
  const { window } = new JSDOM(section.split("<script")[0], { runScripts: "outside-only" });
  try {
    const root = window.document.getElementById(id);
    const find = selector => root.querySelector(selector);
    const all = selector => [...root.querySelectorAll(selector)];
    const change = (item, value) => {
      if (item.type === "checkbox") item.checked = value;
      else item.value = value;
      item.dispatchEvent(new window.Event("change", { bubbles: true }));
    };
    assert(find(".db-controls").hidden);
    const initial = find(".db-result").textContent;
    assert(initial.trim());
    window.eval(read(script));
    assert(!find(".db-controls").hidden);
    assert.equal(find(".db-result").textContent, initial);
    run(find, all, change);
    find("[data-reset]").click();
    assert.equal(find(".db-result").textContent, initial);
  } finally {
    window.close();
  }
}

withLab("ch01-introduction", "db01-follow", (find, all, change) => {
  const extra = find("[data-extra]");
  const active = () => find('[aria-pressed="true"]').textContent;
  for (const adding of [false, true]) {
    change(extra, adding);
    assert.equal(active(), "张春");
    const listings = {
      c1: ["胡伟", "张春"], c2: adding ? ["张春", "程军"] : ["程军"],
      s1: ["一班"], s2: adding ? ["一班", "二班"] : ["一班"], s3: ["二班"],
    };
    for (const [id, names] of Object.entries(listings)) {
      const button = find('[data-id="' + id + '"]');
      button.click();
      assert.equal(active(), button.textContent);
      assert.deepEqual(all(".db-connected").map(e => e.textContent), names);
      assert.equal(all("path.db-path").length, names.length);
      assert.equal(find(".db-count").dataset.side, id[0] === "c" ? "student" : "class");
      assert(find(".db-result").textContent.includes(names.join("、") + "，共 " + names.length));
      assert.equal(find("[data-decision]").textContent.includes("不能通过"), adding);
    }
  }
  find("[data-reset]").click();
  assert(!extra.checked && active() === "一班");
});

withLab("ch02-relational-model", "db02-division", (find, all, change) => {
  const taken = ["1234", "12", "2", "24", ""];
  const inputs = all("input");
  for (const scope of ["all", "R"]) {
    change(find("select"), scope);
    for (let mask = 0; mask <= 15; mask++) {
      inputs.forEach((box, i) => change(box, Boolean(mask & (1 << i))));
      const ids = [];
      const rows = all("tbody tr:not([hidden])");
      assert.equal(rows.length, scope === "R" ? 4 : 5);
      rows.forEach((row, i) => {
        const missing = [1, 2, 3, 4].filter(n => (mask & (1 << (n - 1))) && !taken[i].includes(n));
        if (!missing.length) ids.push("S" + (i + 1));
        assert.equal(row.cells[5].textContent, missing.length ? "缺 C" + missing.join("、C") : "通过");
        assert.equal(row.querySelectorAll(".db-miss").length, missing.length);
      });
      assert(find(".db-result").textContent.endsWith(ids.join("、") + "。"));
    }
  }
});

withLab("ch08-recovery", "db08-crash", (find, all, change) => {
  const back = find("[data-back]"), next = find("[data-next]");
  for (const [mode, aAt, bAt, commitAt] of [["confirm", 3, 4, 2], ["pages", 1, 2, 4], ["split", 1, 4, 3]]) {
    change(find("select"), mode);
    for (let n = 0; n < 5; n++) back.click();
    assert(back.disabled);
    for (let i = 0; i <= 4; i++) {
      const row = find('[aria-current="step"]');
      assert.equal(all("tbody tr").length, i + 1);
      assert.equal(row.cells[2].textContent, i >= aAt ? "19,000" : "20,000");
      assert.equal(row.cells[3].textContent, i >= bAt ? "14,000" : "13,000");
      assert.equal(row.cells[4].textContent, i >= commitAt ? "有" : "无");
      assert(find(".db-result").textContent.includes(i >= commitAt ? "REDO，恢复为 19,000 和 14,000" : "UNDO，恢复为 20,000 和 13,000"));
      next.click();
    }
    assert(next.disabled);
  }
});

withLab("ch07-database-design", "db07-cardinality", (find, all, change) => {
  for (const who of ["teacher", "student"]) {
    change(find("[data-who]"), who);
    for (const rule of ["1..1", "0..1", "1..2"]) {
      change(find("[data-rule]"), rule);
      const label = rule.endsWith("2") ? "m" : "1";
      const teacher = who === "teacher";
      assert.equal(find(".db-fixed").textContent, teacher ? "导师" : "学生");
      assert.deepEqual(all(".db-read").map(el => el.textContent), teacher ? ["n", "0..*"] : [label, rule]);
      assert.equal(find("[data-lower-right]").textContent, rule);
      assert(find("[data-policy]").textContent.includes(label + ":n"));
    }
  }
});

withLab("ch06-relational-design-theory", "db06-rejoin", (find, all, change) => {
  for (const names of ["different", "same"]) {
    change(find("[data-names]"), names);
    for (const key of ["name", "id"]) {
      change(find("[data-column]"), key);
      const extra = names === "same" && key === "name" ? 2 : 0;
      assert.equal(all(".db-miss").length, extra);
      assert.equal(all("tbody tr").length, extra + 2);
      assert.deepEqual(all(".db-hit").map(cell => cell.previousElementSibling.textContent), ["75000", "67000"]);
      assert(find("[data-right]").textContent.includes(key === "id" ? "98776" : names === "same" ? "Kim" : "Lee"));
    }
  }
});

withLab("ch05-integrity", "db05-references", (find, all, change) => {
  for (const policy of ["SET NULL", "RESTRICT", "CASCADE"]) {
    change(find("[data-policy]"), policy);
    for (const action of ["delete", "rename", "unused", "duplicate"]) {
      change(find("[data-action]"), action);
      const erased = action === "delete" && policy === "CASCADE";
      const changed = action === "rename" && policy === "CASCADE";
      const students = find("[data-students]").textContent.match(/\d+/g);
      assert.deepEqual(students, erased ? ["230002"] : changed ? ["230123", "230002"] :
        action === "unused" ? ["230001"] : ["230001", "230002"]);
      const rows = all("tbody tr").filter(row => row.cells.length === 4);
      assert.equal(rows.length, erased ? 0 : 4);
      rows.forEach((row, index) => {
        assert.equal(row.cells[1].textContent, changed ? "230123" : "230001");
        assert.equal(row.cells[2].textContent, String(index + 1));
        assert.equal(row.cells[3].textContent, ["90", "80", "75", "86"][index]);
      });
    }
  }
});

withLab("ch03b-sql-updates-views", "db03b-fetch", (find, all, change) => {
  const open = find("[data-open]"), fetch = find("[data-fetch]"), close = find("[data-close]");
  const output = () => all("tbody tr").at(-1).cells[2].textContent;
  for (const [term, ids] of [["F2023", ["1111111111", "2222222222"]], ["F2024", ["5555555555"]], ["F2025", []]]) {
    change(find("select"), term);
    assert(!open.disabled && fetch.disabled && close.disabled);
    open.click();
    assert(open.disabled && !fetch.disabled && !close.disabled);
    assert.equal(output(), "—");
    for (const id of ids) {
      fetch.click();
      assert.equal(output(), id + "，B");
    }
    fetch.click();
    assert.equal(output(), "—");
    assert.equal(all("tbody tr").length, ids.length + 3);
    assert(find(".db-result").textContent.includes("NOT FOUND"));
    assert(fetch.disabled && !close.disabled);
    close.click();
    assert(!open.disabled && fetch.disabled && close.disabled);
    open.click();
    assert.equal(all("tbody tr").length, 2);
    close.click();
    assert.equal(all("tbody tr").length, 3);
  }
});

withLab("ch03-sql", "db03-groups", (find, all, change) => {
  for (const key of ["sno", "cno"]) {
    change(find("[data-key]"), key);
    for (const mode of ["none", "where", "having"]) {
      change(find("[data-filter]"), mode);
      const sql = find("code").textContent;
      assert(sql.includes("GROUP BY " + key));
      assert.equal(sql.includes("WHERE grade > 88"), mode === "where");
      assert.equal(sql.includes("HAVING AVG(grade) > 88"), mode === "having");
      assert.equal(all("del").length, mode === "where" ? 5 : 0);
      assert.equal(all(".db-hit").length, {none: 3, where: 1, having: 0}[mode]);
      const average = all("tbody tr").map(row => row.cells[2].textContent);
      assert.deepEqual(average, mode === "where" ? ["90 ÷ 1 = 90", "无行进组", "无行进组"] :
        key === "cno" ? ["175 ÷ 2 = 87.5", "160 ÷ 2 = 80", "160 ÷ 2 = 80"] :
          ["255 ÷ 3 = 85", "160 ÷ 2 = 80", "80 ÷ 1 = 80"]);
    }
  }
});
