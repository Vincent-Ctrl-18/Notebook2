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
let vectorCount = 0;
let sequenceCount = 0;
let errors = 0;
try {
  for (const entry of await readdir(site, { withFileTypes: true, recursive: true })) {
    if (!entry.isFile() || !entry.name.endsWith(".html")) continue;
    const filename = path.join(entry.parentPath, entry.name);
    const html = await readFile(filename, "utf8");
    pageCount += 1;
    for (const match of html.matchAll(/<figure class="course-sequence"[^>]*>([\s\S]*?)<\/figure>/g)) {
      sequenceCount++;
      const svg = JSDOM.fragment(match[1]).querySelector("svg");
      const events = [...svg.querySelectorAll(".sq-event")];
      if (!svg.querySelector("desc")?.textContent || !events.length ||
          events.some(event => !event.dataset.description || !event.querySelector("text"))) {
        console.error(path.relative(site, filename) + "｜SVG 时序图缺少消息或注记");
        errors++;
      }
    }
    for (const match of html.matchAll(/<figure class="course-graph"[^>]*>([\s\S]*?)<\/figure>/g)) {
      vectorCount++;
      const svg = JSDOM.fragment(match[1]).querySelector("svg");
      const nodes = [...svg.querySelectorAll("[data-node]")];
      const ids = new Set(nodes.map(node => node.dataset.node));
      const edges = [...svg.querySelectorAll(".cg-edge")];
      if (!svg.querySelector("title")?.textContent || !nodes.length || ids.size !== nodes.length ||
          nodes.some(node => !node.getAttribute("aria-label") ||
            !(node.matches(".cg-entry") ? node.querySelector("circle") : node.querySelector("text"))) ||
          edges.some(edge => !ids.has(edge.dataset.from) || !ids.has(edge.dataset.to) ||
            !edge.querySelector(".cg-line")?.getAttribute("d")?.startsWith("M")) ||
          /(?:NaN|Infinity)[ ,"]/.test(svg.outerHTML)) {
        console.error(path.relative(site, filename) + "｜SVG 关系图有缺失标签、端点或坐标");
        errors++;
      }
    }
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

console.log("关系图检查｜" + pageCount + " 个页面，" + vectorCount + " 幅静态 SVG 关系图，" +
  sequenceCount + " 幅静态 SVG 时序图，" +
  diagramCount + " 幅使用原生 Mermaid 的图，" + errors + " 个错误");
if (!pageCount || !(diagramCount + vectorCount + sequenceCount) || errors) process.exitCode = 1;
