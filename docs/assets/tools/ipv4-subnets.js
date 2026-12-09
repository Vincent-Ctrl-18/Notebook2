(function () {
  "use strict";

  const addressSpace = 2 ** 32;

  function integer(value, label, min, max) {
    const raw = String(value).trim();
    const number = Number(raw);
    if (!/^\d+$/.test(raw) || !Number.isInteger(number) || number < min || number > max) {
      throw new Error(label + "须为 " + min + " 到 " + max + " 的整数。");
    }
    return number;
  }

  function parseAddress(value) {
    const parts = String(value).trim().split(".");
    if (parts.length !== 4 || parts.some(part => !/^(0|[1-9]\d{0,2})$/.test(part) || Number(part) > 255)) {
      throw new Error("IPv4 地址须由四个 0 到 255 的十进制数字组成，例如 172.16.2.160。");
    }
    return parts.reduce((address, part) => address * 256 + Number(part), 0);
  }

  function formatAddress(address) {
    return [24, 16, 8, 0].map(power => Math.floor(address / 2 ** power) % 256).join(".");
  }

  function block(address, prefix) {
    const size = 2 ** (32 - prefix);
    const first = Math.floor(address / size) * size;
    const last = first + size - 1;
    const reserved = prefix < 31;
    return {
      address, prefix, size, first, last,
      cidr: formatAddress(first) + "/" + prefix,
      network: formatAddress(first),
      mask: formatAddress(addressSpace - size),
      broadcast: reserved ? formatAddress(last) : null,
      firstUsable: formatAddress(first + Number(reserved)),
      lastUsable: formatAddress(last - Number(reserved)),
      usableCount: size - 2 * Number(reserved),
    };
  }

  function subnet(cidr) {
    const parts = String(cidr).trim().split("/");
    if (parts.length !== 2) throw new Error("请同时输入 IPv4 地址和前缀，例如 172.16.2.160/26。");
    return block(parseAddress(parts[0]), integer(parts[1], "前缀长度", 0, 32));
  }

  function splitSubnets(cidr, newPrefix, start = 1) {
    const parent = subnet(cidr);
    const prefix = integer(newPrefix, "新前缀长度", parent.prefix, 32);
    const size = 2 ** (32 - prefix);
    const total = parent.size / size;
    const firstIndex = integer(start, "起始编号", 1, total);
    const length = Math.min(32, total - firstIndex + 1);
    const rows = Array.from({ length }, (_, index) => {
      const number = firstIndex + index;
      return { number, ...block(parent.first + (number - 1) * size, prefix) };
    });
    return { total, size, prefix, rows };
  }

  function allocateVlsm(cidr, request) {
    const parent = subnet(cidr);
    const demands = String(request).trim().split(/[\s,，]+/).filter(Boolean);
    if (!demands.length) throw new Error("至少输入一项主机需求。");
    const ordered = demands.map((raw, index) => ({
      hosts: integer(raw, "主机需求", 1, addressSpace - 2),
      requestNumber: index + 1,
    })).sort((left, right) => right.hosts - left.hosts);
    let next = parent.first;
    const rows = [];
    for (const demand of ordered) {
      const bits = Math.ceil(Math.log2(demand.hosts + 2));
      const size = 2 ** bits;
      if (next + size - 1 > parent.last) {
        throw new Error("父网段地址不足，第 " + demand.requestNumber + " 项无法分配。");
      }
      const allocated = block(next, 32 - bits);
      rows.push({ ...demand, ...allocated });
      next = allocated.last + 1;
    }
    return { rows, remaining: parent.last - next + 1 };
  }

  function nonemptyLines(input) {
    return String(input).trim().split(/\r?\n/).map(line => line.trim()).filter(Boolean);
  }

  function aggregate(input) {
    const lines = nonemptyLines(input);
    if (!lines.length) throw new Error("至少输入一个 IPv4 前缀或地址区间。");
    const intervals = lines.map(line => {
      if (!line.includes("-")) return { ...subnet(line), line };
      const parts = line.split("-");
      if (parts.length !== 2) throw new Error("区间请写成 起始地址 - 结束地址。");
      const [first, last] = parts.map(parseAddress);
      if (first > last) throw new Error("区间起始地址不可大于结束地址。");
      return { first, last, line };
    }).sort((left, right) => left.first - right.first);
    const merged = [];
    const mergeSteps = [];
    for (const { first, last, line } of intervals) {
      const current = merged.at(-1);
      const adjacent = current && first <= current.last + 1;
      if (adjacent) current.last = Math.max(current.last, last);
      else merged.push({ first, last });
      mergeSteps.push({ line, adjacent: Boolean(adjacent), ...merged.at(-1) });
    }
    const blocks = [];
    for (const interval of merged) {
      for (let first = interval.first; first <= interval.last;) {
        const capacity = interval.last - first + 1;
        let size = 1;
        while (size * 2 <= capacity && first % (size * 2) === 0) size *= 2;
        blocks.push(block(first, 32 - Math.log2(size)));
        first += size;
      }
    }
    return { blocks, mergeSteps };
  }

  function longestPrefix(destinationValue, routeInput) {
    const destination = parseAddress(destinationValue);
    const lines = nonemptyLines(routeInput);
    if (!lines.length) throw new Error("至少输入一条转发表记录。");
    const rows = lines.map((line, index) => {
      const match = /^([^\s,，]+)[\s,，]+(.+)$/.exec(line);
      if (!match) throw new Error("第 " + (index + 1) + " 行须包含 CIDR 和下一跳。");
      const route = subnet(match[1]);
      const masked = Math.floor(destination / route.size) * route.size;
      return { ...route, nextHop: match[2].trim(), masked: formatAddress(masked), hit: masked === route.first };
    });
    const longest = rows.reduce((prefix, row) => row.hit ? Math.max(prefix, row.prefix) : prefix, -1);
    return { rows, best: rows.filter(row => row.hit && row.prefix === longest) };
  }

  if (typeof module !== "undefined") {
    module.exports = { parseAddress, formatAddress, subnet, splitSubnets, allocateVlsm, aggregate, longestPrefix };
  }
  if (typeof document === "undefined") return;

  function appendAddresses(cell, text) {
    const address = /\b(?:\d{1,3}\.){3}\d{1,3}(?:\/\d{1,2})?\b/g;
    let cursor = 0;
    for (const match of text.matchAll(address)) {
      cell.append(text.slice(cursor, match.index));
      const part = document.createElement("span");
      part.className = "ipv4-address";
      part.textContent = match[0];
      cell.append(part);
      cursor = match.index + match[0].length;
    }
    cell.append(text.slice(cursor));
  }

  function viewTable(headings, values) {
    const wrapper = document.createElement("div");
    wrapper.className = "steps";
    wrapper.style.overflowX = "auto";
    const table = document.createElement("table");
    function row(part, cells, tag) {
      const element = part.insertRow();
      for (const text of cells) {
        const cell = document.createElement(tag);
        if (tag === "th") cell.scope = "col";
        appendAddresses(cell, String(text));
        element.append(cell);
      }
    }
    row(table.createTHead(), headings, "th");
    const body = table.createTBody();
    for (const valuesRow of values) row(body, valuesRow, "td");
    wrapper.append(table);
    return wrapper;
  }

  function addressBits(address) {
    return address.toString(2).padStart(32, "0").match(/.{8}/g).join(" ");
  }

  function blockRange(row) {
    return [row.cidr, row.broadcast ?? "—", row.firstUsable + " 至 " + row.lastUsable, row.usableCount];
  }

  const blockHead = ["子网", "广播", "可用范围", "可用数"];
  const tasks = {
    subnet(fields) {
      const result = subnet(fields.get("cidr"));
      const note = result.prefix === 31 ? " /31 按点到点链路计算，可用两个端点。"
        : result.prefix === 32 ? " /32 指单个地址的主机路由。" : "";
      return [
        "网络号 " + result.cidr + "，地址总数 " + result.size + "。" + note,
        viewTable(["步骤", "运算", "结果"], [
          [1, "IPv4 地址转二进制", addressBits(result.address)],
          [2, "前缀 " + result.prefix + " 位全 1", addressBits(addressSpace - result.size) + "（" + result.mask + "）"],
          [3, "地址 AND 掩码", addressBits(result.first) + "（" + result.network + "）"],
          [4, "主机位全置 1", formatAddress(result.last) + (result.broadcast ? "（广播）" : "（最高地址）")],
          [5, "按子网用途取可用地址", result.firstUsable + " 至 " + result.lastUsable + "，共 " + result.usableCount + " 个"],
        ]),
      ];
    },
    split(fields) {
      const result = splitSubnets(fields.get("cidr"), fields.get("prefix"), fields.get("start"));
      return [
        "共 " + result.total + " 块，每块 " + result.size + " 个地址。显示第 "
            + result.rows[0].number + "–" + result.rows.at(-1).number + " 块，可改起始编号继续查看。",
        viewTable(["编号", "相对父网起点", ...blockHead],
          result.rows.map(row => [row.number, (row.number - 1) + " × " + result.size, ...blockRange(row)])),
      ];
    },
    vlsm(fields) {
      const result = allocateVlsm(fields.get("cidr"), fields.get("hosts"));
      return [
        "按主机需求从大到小分配。每项加 2 后向上取整到 2 的幂。父网段剩余 " + result.remaining + " 个地址。",
        viewTable(["原序号", "主机需求", "主机数 + 2 → 块大小", ...blockHead],
          result.rows.map(row => [row.requestNumber, row.hosts, (row.hosts + 2) + " → " + row.size, ...blockRange(row)])),
      ];
    },
    aggregate(fields) {
      const result = aggregate(fields.get("prefixes"));
      return [
        "精确覆盖使用 " + result.blocks.length + " 条前缀，保留区间之间的空洞。",
        viewTable(["输入", "扫描操作", "当前连续区间"], result.mergeSteps.map(step => [
          step.line, step.adjacent ? "相邻或重叠，合并" : "新建区间",
          formatAddress(step.first) + " 至 " + formatAddress(step.last),
        ])),
        viewTable(["分块次序", "每次在起点取最大对齐块", "块大小", "区间终点"],
          result.blocks.map((row, index) => [index + 1, row.cidr, row.size, formatAddress(row.last)])),
      ];
    },
    lookup(fields) {
      const result = longestPrefix(fields.get("destination"), fields.get("routes"));
      const best = result.best;
      const note = best.length
        ? "最长匹配 /" + best[0].prefix + "。下一跳 " + best.map(row => row.nextHop).join("、")
          + (best.length > 1 ? "。等长命中可由其他选路规则决定。" : "。")
        : "没有匹配项。";
      return [
        note,
        viewTable(["路由前缀", "掩码", "目的地址 AND 掩码", "匹配", "下一跳"], result.rows.map(row => [
          row.cidr, row.mask, row.masked, best.includes(row) ? "最长匹配" : row.hit ? "命中" : "否", row.nextHop,
        ])),
      ];
    },
  };

  for (const form of document.querySelectorAll("[data-ipv4-tool]")) {
    const output = form.querySelector(".ipv4-results");
    const status = form.querySelector("[role=status]");
    function render(event) {
      event?.preventDefault();
      output.replaceChildren();
      try {
        const [summary, ...tables] = tasks[form.dataset.ipv4Tool](new FormData(form));
        status.textContent = summary;
        output.append(...tables);
      } catch (error) {
        status.textContent = error.message;
      }
    }
    form.addEventListener("submit", render);
    render();
  }
})();
