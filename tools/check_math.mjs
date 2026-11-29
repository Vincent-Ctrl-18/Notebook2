import { readdir, readFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import katex from "katex";

const defaultSite = fileURLToPath(new URL("../site/", import.meta.url));
const site = path.resolve(process.argv[2] ?? defaultSite);
const mathWrapper = /<(span|div)\b[^>]*\bclass\s*=\s*["'][^"']*\barithmatex\b[^"']*["'][^>]*>([\s\S]*?)<\/\1>/gi;
const entities = { amp: "&", lt: "<", gt: ">", quot: '"', apos: "'", nbsp: "\u00a0" };

function decodeHtml(value) {
  return value.replace(/&(#x[\da-f]+|#\d+|[a-z]+);/gi, (entity, name) => {
    if (name.startsWith("#x") || name.startsWith("#X")) {
      return String.fromCodePoint(Number.parseInt(name.slice(2), 16));
    }
    if (name.startsWith("#")) {
      return String.fromCodePoint(Number.parseInt(name.slice(1), 10));
    }
    return entities[name] ?? entity;
  });
}

async function* htmlFiles(directory) {
  for (const entry of await readdir(directory, { withFileTypes: true })) {
    const filename = path.join(directory, entry.name);
    if (entry.isDirectory()) {
      yield* htmlFiles(filename);
    } else if (entry.isFile() && entry.name.endsWith(".html")) {
      yield filename;
    }
  }
}

let fileCount = 0;
let formulaCount = 0;
let errors = 0;
for await (const filename of htmlFiles(site)) {
  fileCount += 1;
  const html = await readFile(filename, "utf8");
  for (const match of html.matchAll(mathWrapper)) {
    formulaCount += 1;
    const displayMode = match[1].toLowerCase() === "div";
    const [opening, closing] = displayMode ? ["\\[", "\\]"] : ["\\(", "\\)"];
    const math = decodeHtml(match[2]).trim();
    try {
      if (!math.startsWith(opening) || !math.endsWith(closing)) {
        throw new Error("公式缺少通用 Arithmatex 分隔符");
      }
      katex.renderToString(math.slice(2, -2), {
        displayMode,
        throwOnError: true,
      });
    } catch (error) {
      errors += 1;
      const line = html.slice(0, match.index).split("\n").length;
      const formula = math.replace(/\s+/g, " ").slice(0, 120);
      console.error(`${path.relative(site, filename)}:${line}｜${error.message}｜${formula}`);
    }
  }
}

console.log(`公式检查｜${fileCount} 个 HTML 页面，${formulaCount} 条公式，${errors} 个错误`);
if (!fileCount || errors) process.exitCode = 1;
