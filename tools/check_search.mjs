// Run the real Material worker against the generated index, without a server.
import assert from "node:assert/strict";
import { readdir, readFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import vm from "node:vm";

const site = path.resolve(process.argv[2] ?? fileURLToPath(new URL("../site/", import.meta.url)));
const dir = path.join(site, "assets/javascripts/workers");
const files = (await readdir(dir)).filter(name => /^search\..*\.js$/.test(name));
assert.equal(files.length, 1, "找不到唯一的 Material 搜索脚本");
const index = JSON.parse(await readFile(path.join(site, "search/search_index.json"), "utf8"));

let onMessage, reply;
const worker = {
  console,
  addEventListener(type, handler) {
    if (type === "message") onMessage = handler;
  },
  postMessage(message) { reply = message; }
};
worker.self = worker;
vm.runInNewContext(await readFile(path.join(dir, files[0]), "utf8"), worker, { filename: files[0] });
await onMessage({ data: { type: 0, data: { ...index, options: { suggest: false } } } });
assert.equal(reply.type, 1, "搜索索引未就绪");

async function locations(term) {
  reply = null;
  await onMessage({ data: { type: 2, data: term } });
  assert.equal(reply.type, 3);
  return Array.from(reply.data.items, group => group[0].location);
}

const contact = "databases/ch01-introduction.html#er-cardinality";
const relation = "databases/ch02-relational-model.html#relation-size";
const both = await locations("基数");
assert.deepEqual(both.slice(0, 2).sort(), [contact, relation], "基数应能区分联系上限与关系行数");
const first = [
  ["联系的基数", contact],
  ["关系的基数", relation],
  ["外码", "databases/ch05-"],
  ["选择重传", "networks/ch03-"],
  ["词法分析", "compilers/ch04-"],
  ["预剪枝", "ml/ch06-"],
  ["反向传播", "ml/ch11-"]
];
for (const [term, prefix] of first) {
  const hits = await locations(term);
  assert.ok(hits[0]?.startsWith(prefix), term + " 的首项不符，实际为 " + hits[0]);
  const tokens = Object.entries(reply.data.items[0][0].terms);
  assert.ok(tokens.length && tokens.every(([key, found]) => found && !key.includes("*")),
    term + " 的匹配词标记有误 " + JSON.stringify(tokens));
}
assert.ok((await locations("TCP")).some(ref => ref.startsWith("networks/ch06-")));
assert.ok((await locations("LR(1)")).some(ref => ref.startsWith("compilers/ch07b-")));
assert.equal((await locations("")).length, 0);
console.log("搜索检查｜四门课中文术语、英文缩写、带符号查询和空查询通过");
