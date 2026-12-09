import { JSDOM } from "jsdom";
import { Graph } from "dagre-d3-es/src/graphlib/index.js";
import { layout } from "dagre-d3-es/src/dagre/index.js";

const { window } = new JSDOM();
globalThis.window = window;
globalThis.document = window.document;
const { default: mermaid } = await import("mermaid");
mermaid.initialize({ startOnLoad: false, securityLevel: "strict" });
const decoder = document.createElement("textarea");
const words = new Intl.Segmenter("zh-CN", { granularity: "word" });
const xml = value => String(value).replaceAll("&", "&amp;").replaceAll("<", "&lt;")
  .replaceAll(">", "&gt;").replaceAll('"', "&quot;");
const round = number => Number(number.toFixed(1));

function plain(value) {
  decoder.innerHTML = String(value ?? "").replace(/<br\s*\/?>/gi, "\n");
  return decoder.value;
}

// Measure in ems. Lay out each explicit line independently and keep Latin words together.
function units(text) {
  return [...text].reduce((sum, char) => sum + (/\s/u.test(char) ? .34
    : /[A-ZMW@]/.test(char) ? .78 : /[\x20-\x7e]/.test(char) ? .58 : 1), 0);
}
function linesFor(label, limit) {
  return label.split("\n").flatMap(paragraph => {
    const lines = [];
    let current = "";
    for (const { segment } of words.segment(paragraph)) {
      if (current.trim() && units(current + segment) > limit && segment.trim()
          && !/^[，。；：、？！）》」』.,:;!?)]/u.test(segment)) {
        lines.push(current.trim());
        current = "";
      }
      current += segment;
    }
    lines.push(current.trim());
    return lines;
  });
}

function nodeBox(vertex, entry) {
  const label = plain(vertex.text ?? vertex.id);
  if (entry) return { id: vertex.id, type: "entry", label: "初态箭头", width: 5, height: 5 };
  const type = vertex.type ?? "square";
  const lines = linesFor(label, type === "diamond" ? 8 : 10);
  const longest = Math.max(...lines.map(units)) * 16;
  let width = Math.max(57, longest + 32);
  let height = Math.max(47, lines.length * 23 + 18);
  if (type === "diamond") {
    width = Math.max(78, longest * 1.65 + 34);
    height = Math.max(62, height * 1.57);
  } else if (["circle", "doublecircle"].includes(type)) {
    height = width = Math.max(53, Math.hypot(longest, lines.length * 23) + 17);
  } else if (type === "cylinder") height += 15;
  return { id: vertex.id, type, label, lines, width, height };
}

function supports(db, code) {
  // Keep explicitly authored subgraphs, styles, hyperlinks and novel Mermaid shapes intact.
  const types = new Set(["square", "diamond", "circle", "doublecircle", "stadium", "cylinder", "subroutine"]);
  const arrows = new Set(["arrow_point", "double_arrow_point", "arrow_open"]);
  return !db.getSubGraphs().length && !/^\s*(?:click|style|classDef|class|linkStyle|%%\{)/m.test(code)
    && [...db.getVertices().values()].every(v => types.has(v.type ?? "square") && !v.classes?.length
       && !v.styles?.length && v.labelType !== "markdown" && !/<(?!br\b)\w+/i.test(v.text))
    && db.getEdges().every(e => arrows.has(e.type) && ["normal", "dotted", "thick"].includes(e.stroke));
}

function makeGraph(nodes, edges, direction) {
  const graph = new Graph({ multigraph: true });
  graph.setGraph({ rankdir: direction, nodesep: 27, edgesep: 17, ranksep: 37, marginx: 19, marginy: 20 });
  for (const n of nodes) graph.setNode(n.id, { ...n });
  for (const [i, edge] of edges.entries()) {
    const label = plain(edge.text);
    const lines = label ? linesFor(label, 12) : [];
    graph.setEdge(edge.start, edge.end, { type: edge.type, stroke: edge.stroke, label, lines, labelpos: "c",
      minlen: edge.length ?? 1, width: lines.length ? Math.max(...lines.map(units))*14 + 14 : 0,
      height: lines.length ? lines.length * 18 + 6 : 0 }, String(i));
  }
  layout(graph);
  return graph;
}

// A single long row otherwise shrinks 6–10 labels below reading size.
function foldChain(graph, direction) {
  const ids = graph.nodes();
  if (direction !== "LR" || ids.length < 4 || graph.graph().width < 660 || graph.edgeCount() !== ids.length - 1
    || graph.edges().some(e => graph.edge(e).label || graph.edge(e).type !== "arrow_point")
    || ids.some(id => graph.inEdges(id).length > 1 || graph.outEdges(id).length > 1)) return false;
  const starts = graph.sources();
  if (starts.length !== 1) return false;
  const path = [];
  for (let id = starts[0]; id !== undefined && !path.includes(id); id = graph.successors(id)[0]) path.push(id);
  if (path.length !== ids.length) return false;
  const cols = ids.length === 4 ? 2 : 3;
  const w = Math.max(...ids.map(id => graph.node(id).width));
  const h = Math.max(...ids.map(id => graph.node(id).height));
  const rows = Math.ceil(path.length / cols);
  path.forEach((id, i) => {
    const row = Math.floor(i / cols);
    const col = row % 2 ? cols - 1 - i % cols : i % cols;
    Object.assign(graph.node(id), { x: 20 + w / 2 + col * (w + 35), y: 20 + h / 2 + row * (h + 37) });
  });
  for (const e of graph.edges()) {
    const a = graph.node(e.v), b = graph.node(e.w);
    graph.edge(e).points = [a, b].map(n => ({ x:n.x, y:n.y }));
  }
  Object.assign(graph.graph(), { width: 40 + cols*w + (cols-1)*35, height: 40 + rows*h + (rows-1)*37 });
  return true;
}

function boundary(node, toward) {
  const dx = toward.x - node.x, dy = toward.y - node.y;
  const rx = node.width / 2, ry = node.height / 2;
  const u = Math.abs(dx) / rx, v = Math.abs(dy) / ry;
  let scale = Math.max(u, v);
  if (node.type === "diamond") scale = u + v;
  if (["circle", "doublecircle"].includes(node.type)) scale = Math.hypot(u, v);
  return scale ? { x: node.x + dx/scale, y: node.y + dy/scale } : toward;
}

// A sloping edge out of a crowded rank can cut through a sibling. In that case
// leave or enter perpendicular to the rank, in the clear channel between ranks.
function crossesNode(a, b, node) {
  let enter = 0, leave = 1;
  for (const [axis, size] of [["x", "width"], ["y", "height"]]) {
    const low = node[axis] - node[size] / 2 - 2, high = node[axis] + node[size] / 2 + 2;
    const delta = b[axis] - a[axis];
    if (!delta) {
      if (a[axis] < low || a[axis] > high) return false;
      continue;
    }
    const t1 = (low - a[axis]) / delta, t2 = (high - a[axis]) / delta;
    enter = Math.max(enter, Math.min(t1, t2));
    leave = Math.min(leave, Math.max(t1, t2));
    if (leave < enter) return false;
  }
  return true;
}

function clearRankNeighbors(graph) {
  const horizontal = ["LR", "RL"].includes(graph.graph().rankdir);
  const inChannel = (node, bend) => horizontal ? { x: bend.x, y: node.y } : { x: node.x, y: bend.y };
  for (const key of graph.edges()) {
    const edge = graph.edge(key);
    if (key.v === key.w || edge.points.length < 3) continue;
    const start = graph.node(key.v), end = graph.node(key.w);
    const neighbors = graph.nodes().filter(id => id !== key.v && id !== key.w).map(id => graph.node(id));
    const clear = points => points.slice(1).every((p, i) => neighbors.every(n => !crossesNode(points[i], p, n)));
    if (clear(edge.points)) continue;
    const middle = edge.points.slice(1, -1);
    const outgoing = inChannel(start, middle[0]), incoming = inChannel(end, middle.at(-1));
    for (const [head, tail] of [[[outgoing], []], [[], [incoming]], [[outgoing], [incoming]]]) {
      const points = [start, ...head, ...middle, ...tail, end].map(({ x,y }) => ({ x,y }));
      points[0] = boundary(start, points[1]);
      points[points.length - 1] = boundary(end, points.at(-2));
      if (clear(points)) { edge.points = points; break; }
    }
  }
}

function shape(n) {
  const x = -n.width/2, y = -n.height/2;
  if (n.type === "diamond") return `<path class="cg-shape" d="M0 ${y}L${-x} 0 0 ${-y} ${x} 0Z"/>`;
  if (["circle", "doublecircle"].includes(n.type)) {
    return `<circle class="cg-shape" r="${-x}"/>` + (n.type === "doublecircle" ? `<circle class="cg-inner" r="${-x-4}"/>` : "");
  }
  if (n.type === "cylinder") return `<path class="cg-shape" d="M${x} ${y+9}a${-x} 9 0 0 1 ${n.width} 0v${n.height-18}a${-x} 9 0 0 1 ${-n.width} 0Z"/><path class="cg-inner" d="M${x} ${y+9}a${-x} 9 0 0 0 ${n.width} 0"/>`;
  return `<rect class="cg-shape" x="${x}" y="${y}" width="${n.width}" height="${n.height}" rx="${n.type === "stadium" ? -y : 6}"/>` +
    (n.type === "subroutine" ? `<path class="cg-inner" d="M${x+6} ${y+1}v${n.height-2}m${n.width-12} 0v${2-n.height}"/>` : "");
}

function textLines(lines, leading, offset = 0) {
  const y = offset - (lines.length - 1) * leading / 2;
  return `<text text-anchor="middle">${lines.map((s,i)=>`<tspan x="0" y="${round(y+i*leading+5)}">${xml(s)}</tspan>`).join("")}</text>`;
}
function roundedPath(points) {
  const point = p => round(p.x) + " " + round(p.y);
  let path = "M" + point(points[0]);
  for (let i = 1; i < points.length - 1; i++) {
    const p = points[i], a = points[i - 1], b = points[i + 1];
    const before = Math.hypot(a.x - p.x, a.y - p.y);
    const after = Math.hypot(b.x - p.x, b.y - p.y);
    if (!before || !after) continue;
    const taper = Math.min(9, before / 2, after / 2);
    const toward = (q, distance) => ({ x: p.x + (q.x - p.x) * taper / distance,
      y: p.y + (q.y - p.y) * taper / distance });
    path += "L" + point(toward(a, before)) + "Q" + point(p) + " " + point(toward(b, after));
  }
  return path + "L" + point(points.at(-1));
}
function edgeMarkup(graph, key, id) {
  const edge = graph.edge(key);
  const pts = edge.points.map(p=>({x:p.x,y:p.y}));
  pts[0] = boundary(graph.node(key.v),pts[1]);
  pts[pts.length-1] = boundary(graph.node(key.w),pts.at(-2));
  const kind = edge.type === "double_arrow_point" ? "both" : edge.type === "arrow_open" ? "none" : "forward";
  const start = kind === "both" ? ` marker-start="url(#${id}-arrow)"` : "";
  const end = kind !== "none" ? ` marker-end="url(#${id}-arrow)"` : "";
  const label = edge.label ? `<g class="cg-link-label" transform="translate(${round(edge.x)},${round(edge.y)})"><rect x="${-edge.width/2}" y="${-edge.height/2}" width="${edge.width}" height="${edge.height}" rx="4"/>${textLines(edge.lines,18)}</g>` : "";
  return `<g class="cg-edge" data-from="${xml(key.v)}" data-to="${xml(key.w)}" data-direction="${kind}" data-label="${xml(edge.label)}"><path class="cg-line cg-${edge.stroke}" d="${roundedPath(pts)}"${start}${end}/>${label}</g>`;
}

function render(db, data) {
  const vertices = [...db.getVertices().values()];
  const edges = db.getEdges();
  const automaton = vertices.some(vertex => vertex.type === "doublecircle");
  const entry = vertex => {
    const text = plain(vertex.text).trim();
    const outgoing = edges.filter(edge => edge.start === vertex.id);
    const explicit = /^_?start$/i.test(vertex.id) && !text;
    const legacy = automaton && /^(?:开始|初态|入口)$/.test(text);
    return (explicit || legacy) && outgoing.length === 1 && !outgoing[0].text &&
      outgoing[0].type === "arrow_point" && !edges.some(edge => edge.end === vertex.id);
  };
  const nodes = vertices.map(vertex => nodeBox(vertex, entry(vertex)));
  if (!nodes.length) return null;
  const direction = db.getDirection() || "TB";
  let graph = makeGraph(nodes, edges, direction);
  if (!data.keepDirection && !foldChain(graph,direction) && direction === "LR" && graph.graph().width > 825) {
    const down = makeGraph(nodes,edges,"TB");
    if (down.graph().width < graph.graph().width * .86 && down.graph().height < 940) graph = down;
  }
  clearRankNeighbors(graph);
  // Dagre's reported size can omit the outer bend of a return edge.
  let left = 0, top = 0, right = graph.graph().width, bottom = graph.graph().height;
  for (const key of graph.edges()) {
    for (const point of graph.edge(key).points) {
      left = Math.min(left, point.x - 10);
      top = Math.min(top, point.y - 10);
      right = Math.max(right, point.x + 10);
      bottom = Math.max(bottom, point.y + 10);
    }
  }
  const width = Math.ceil(right - left), height = Math.ceil(bottom - top);
  const title = xml(data.title), id = data.id;
  const nodeGroups = graph.nodes().map(key=>{
    const n=graph.node(key);
    const position = `transform="translate(${round(n.x)},${round(n.y)})"`;
    if (n.type === "entry") {
      return `<g class="cg-entry" data-node="${xml(key)}" aria-label="初态箭头" ${position}><circle class="cg-entry-label" r="2"/></g>`;
    }
    const directed = edges.every(edge=>edge.type === "arrow_point");
    let role = "ordinary";
    if (n.type === "diamond") role = "decision";
    else if (!automaton && directed && !graph.inEdges(key).length) role = "origin";
    else if (!automaton && directed && !graph.outEdges(key).length) role = "end";
    return `<g class="cg-node cg-${role}" data-node="${xml(key)}" aria-label="${xml(n.label.replaceAll("\n"," "))}" ${position}>${shape(n)}${textLines(n.lines,23,n.type === "cylinder"?3:0)}</g>`;
  }).join("");
  return `<figure class="course-graph" aria-label="${title}">
<div class="cg-scroll"><svg class="cg-drawing" width="${width}" height="${height}" viewBox="${round(left)} ${round(top)} ${width} ${height}" role="group" aria-labelledby="${id}-title" style="--cg-width:${width}px"><title id="${id}-title">${title}</title>
<defs><marker id="${id}-arrow" markerUnits="userSpaceOnUse" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="10" markerHeight="10" orient="auto-start-reverse"><path d="M1 1L9 5 1 9" fill="none" stroke="context-stroke" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8"/></marker></defs>
${graph.edges().map(key=>edgeMarkup(graph,key,id)).join("")}${nodeGroups}</svg></div></figure>`;
}

const input = [];
for await (const chunk of process.stdin) input.push(chunk);
const diagrams = JSON.parse(Buffer.concat(input).toString("utf8"));
const rendered = [];
try {
  for (const diagram of diagrams) {
    try {
      const { db } = await mermaid.mermaidAPI.getDiagramFromText(diagram.code);
      rendered.push(supports(db,diagram.code) ? render(db,diagram) : null);
    } catch (cause) { throw new Error(diagram.location, { cause }); }
  }
  process.stdout.write(JSON.stringify(rendered));
} finally { window.close(); }
