import { readdir, readFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { JSDOM } from "jsdom";

const site = path.resolve(process.argv[2] ?? fileURLToPath(new URL("../site/", import.meta.url)));
const { window } = new JSDOM();
globalThis.window = window;
globalThis.document = window.document;
const { default: mermaid } = await import("mermaid");
const decoder = document.createElement("textarea");
const diagramBlock = /<pre class="mermaid"><code>([\s\S]*?)<\/code><\/pre>/g;

let pageCount = 0;
let diagramCount = 0;
let errors = 0;
try {
  for (const entry of await readdir(site, { withFileTypes: true, recursive: true })) {
    if (!entry.isFile() || !entry.name.endsWith(".html")) continue;
    const filename = path.join(entry.parentPath, entry.name);
    const html = await readFile(filename, "utf8");
    pageCount += 1;
    for (const match of html.matchAll(diagramBlock)) {
      diagramCount += 1;
      decoder.innerHTML = match[1];
      try {
        await mermaid.parse(decoder.value.trim());
      } catch (error) {
        const line = html.slice(0, match.index).split("\n").length;
        console.error(path.relative(site, filename) + ":" + line + "｜" + error.message);
        errors += 1;
      }
    }
  }
} finally {
  window.close();
}

console.log("Mermaid 检查｜" + pageCount + " 个页面，" + diagramCount + " 张图，" + errors + " 个错误");
if (!pageCount || !diagramCount || errors) process.exitCode = 1;
