(() => {
  function parseAddresses(text) {
    const tokens = text.trim().split(/[\s,，、]+/u).filter(Boolean);
    if (tokens.length < 1 || tokens.length > 24 || tokens.some((token) => !/^(?:0x[0-9a-f]+|\d+)$/iu.test(token))) {
      throw new Error("请输入 1 至 24 个非负地址，用逗号、顿号或空格分开。");
    }
    const addresses = tokens.map(Number);
    if (addresses.some((address) => !Number.isInteger(address) || address > 0xffffffff)) {
      throw new Error("地址须在 0 到 0xFFFFFFFF 之间。");
    }
    return addresses;
  }

  function simulate(addresses, blockSize, setCount, ways) {
    const cache = Array.from({ length: setCount }, () => []);
    return addresses.map((address) => {
      const block = Math.floor(address / blockSize);
      const tag = Math.floor(block / setCount);
      const index = block % setCount;
      const offset = address % blockSize;
      const lines = cache[index];
      const existing = lines.indexOf(block);
      const hit = existing !== -1;
      let evicted = null;
      if (hit) {
        lines.splice(existing, 1);
      } else if (lines.length === ways) {
        evicted = lines.shift();
      }
      lines.push(block);
      return { address, block, index, tag, offset, hit, evicted, group: lines.slice() };
    });
  }

  if (typeof module !== "undefined") module.exports = { parseAddresses, simulate };
  if (typeof document === "undefined") return;

  function renderAddress(row, blockSize, setCount, target) {
    target.replaceChildren();
    if (!row) return;
    const offsetBits = Math.log2(blockSize);
    const indexBits = Math.log2(setCount);
    const fields = [
      ["标记", row.tag, 32 - offsetBits - indexBits, "0x" + row.tag.toString(16).toUpperCase()],
      ["组索引", row.index, indexBits, indexBits ? row.index.toString(2).padStart(indexBits, "0") : "—"],
      ["块内偏移", row.offset, offsetBits, row.offset.toString(2).padStart(offsetBits, "0")],
    ];
    const title = document.createElement("p");
    title.textContent = "拆开地址 0x" + row.address.toString(16).toUpperCase() + "（32 位）";
    const strip = document.createElement("div");
    strip.className = "cache-address-strip";
    for (const [name, value, bits, representation] of fields) {
      const field = document.createElement("div");
      const label = document.createElement("span");
      label.textContent = name + " · " + bits + " 位";
      const binary = document.createElement("strong");
      binary.textContent = representation;
      const meaning = document.createElement("small");
      meaning.textContent = name === "标记" ? "与组中各行比较" :
        name === "组索引" ? "选择第 " + value + " 组" : "取第 " + value + " 字节（从 0 起）";
      field.append(label, binary, meaning);
      strip.append(field);
    }
    target.append(title, strip);
  }

  function renderTrace(rows, target) {
    target.replaceChildren();
    if (!rows.length) return;
    const table = document.createElement("table");
    table.className = "cache-lab-table";
    const header = table.createTHead().insertRow();
    for (const label of ["步", "地址", "块号", "组", "Tag", "偏移", "结果", "组内块（旧→新）"]) {
      const cell = document.createElement("th");
      cell.scope = "col";
      cell.textContent = label;
      header.append(cell);
    }
    const body = table.createTBody();
    for (const [position, row] of rows.entries()) {
      const outcome = row.hit ? "命中" : row.evicted === null ? "缺失 · 装入空路" : "缺失 · 换出块 " + row.evicted;
      const values = [position + 1, "0x" + row.address.toString(16), row.block, row.index, row.tag, row.offset, outcome, row.group.join("、")];
      const rendered = body.insertRow();
      rendered.dataset.result = row.hit ? "hit" : "miss";
      for (const value of values) rendered.insertCell().textContent = value;
    }
    target.append(table);
  }

  document.addEventListener("DOMContentLoaded", () => {
    const form = document.querySelector("[data-cache-lab]");
    if (!form) return;
    const output = form.querySelector("[data-cache-trace]");
    const status = form.querySelector("[data-cache-status]");
    const previous = form.querySelector("[data-cache-prev]");
    const next = form.querySelector("[data-cache-next]");
    let entries = [];
    let position = 0;
    let layout = "";
    let blockSize;
    let setCount;

    function display() {
      const seen = entries.slice(0, position);
      const hits = seen.filter((row) => row.hit).length;
      previous.disabled = position === 0;
      next.disabled = position === entries.length;
      status.textContent = layout + " ｜ " + position + " / " + entries.length + " 次访问 ｜ 命中 " + hits + "，缺失 " + (position - hits);
      renderAddress(seen.at(-1), blockSize, setCount, form.querySelector("[data-cache-address]"));
      renderTrace(seen, output);
    }

    function start() {
      try {
        const data = new FormData(form);
        const block = Number(data.get("block"));
        const ways = Number(data.get("ways"));
        const sets = Number(data.get("capacity")) / (block * ways);
        if (sets < 1 || !Number.isInteger(sets)) {
          throw new Error("容量须能被块长 × 路数整除，至少容纳一组。");
        }
        entries = simulate(parseAddresses(data.get("addresses")), block, sets, ways);
        blockSize = block;
        setCount = sets;
        position = 0;
        layout = sets + " 组，每组 " + ways + " 路，每块 " + block + " B";
        display();
      } catch (error) {
        entries = [];
        position = 0;
        previous.disabled = true;
        next.disabled = true;
        form.querySelector("[data-cache-address]").replaceChildren();
        output.replaceChildren();
        status.textContent = error.message;
      }
    }

    form.querySelector("[data-cache-loop]").addEventListener("click", () => {
      form.elements.capacity.value = "32";
      form.elements.block.value = "16";
      form.elements.ways.value = "1";
      form.elements.addresses.value = "0x1000, 0x1008, 0x1010, 0x1018";
      start();
    });
    form.addEventListener("submit", (event) => { event.preventDefault(); start(); });
    previous.addEventListener("click", () => { position--; display(); });
    next.addEventListener("click", () => { position++; display(); });
    start();
  });
})();
