(() => {
  "use strict";

  const EPSILON = "ε";
  const END = "#";
  const normalize = (text) => text.replace(/['’]/gu, "′");
  const byLength = (a, b) => b.length - a.length;
  const wordCharacter = /[\p{L}\p{M}\p{N}_]/u;

  function tokenizeRight(source, nonterminals) {
    const parts = [];
    let rest = source.trim();
    while (rest) {
      const head = nonterminals.find((label) => rest.startsWith(label));
      if (head) {
        parts.push(head);
        rest = rest.slice(head.length).trimStart();
        continue;
      }
      const characters = [...rest];
      let size = characters[0].length;
      if (wordCharacter.test(characters[0])) {
        for (const next of characters.slice(1)) {
          if (!wordCharacter.test(next) || nonterminals.some((label) =>
            rest.startsWith(label, size))) break;
          size += next.length;
        }
      }
      parts.push(rest.slice(0, size));
      rest = rest.slice(size).trimStart();
    }
    return parts;
  }

  function parseGrammar(source, requestedStart = "") {
    const heads = new Set();
    const lines = [];
    normalize(source).split(/\r?\n/u).forEach((raw, index) => {
      if (!raw.trim()) return;
      const pieces = raw.split(/→|->/u);
      const head = pieces[0].trim();
      const line = index + 1;
      if (pieces.length !== 2 || !/^[\p{L}_][\p{L}\p{M}\p{N}_′]*$/u.test(head) ||
          head.includes(EPSILON)) {
        throw new Error("文法第 " + line + " 行应写为「非终结符 → 右部」。");
      }
      heads.add(head);
      lines.push({ head, right: pieces[1], line });
    });
    if (!heads.size) throw new Error("请输入至少一条产生式。");
    const nonterminals = [...heads];
    const start = normalize(requestedStart.trim()) || nonterminals[0];
    if (!heads.has(start)) throw new Error("开始符号 " + start + " 没有产生式。");
    const terminals = new Set();
    const productions = [];
    const seen = new Set();
    const names = [...nonterminals].sort(byLength);
    for (const { head, right, line } of lines) {
      for (const alternative of right.split(/[|｜]/u)) {
        const text = alternative.trim();
        if (text.includes(END) || (text.includes(EPSILON) && text !== EPSILON)) {
          throw new Error("文法第 " + line + " 行的 ε 必须独占一个候选，# 只用于结束标记。");
        }
        const body = text === EPSILON ? [] : tokenizeRight(text, names);
        const key = JSON.stringify([head, body]);
        if (seen.has(key)) continue;
        seen.add(key);
        body.filter((symbol) => !heads.has(symbol)).forEach((symbol) => terminals.add(symbol));
        productions.push({ head, body });
      }
    }
    return { start, nonterminals, terminals: [...terminals], productions };
  }

  function firstOf(body, first) {
    const result = new Set();
    for (const symbol of body) {
      const set = first.get(symbol) ?? new Set([symbol]);
      for (const element of set) if (element !== EPSILON) result.add(element);
      if (!set.has(EPSILON)) return result;
    }
    result.add(EPSILON);
    return result;
  }

  function analyzeGrammar({ start, nonterminals, terminals, productions }) {
    const first = new Map(nonterminals.map((head) => [head, new Set()]));
    const follow = new Map(nonterminals.map((head) => [head, new Set()]));
    follow.get(start).add(END);
    const steps = [{ stage: "FOLLOW", round: 0, rule: null, head: start, added: [END] }];
    function add(set, values, stage, round, rule, head) {
      const added = [...values].filter((value) => !set.has(value));
      if (!added.length) return false;
      for (const value of added) set.add(value);
      steps.push({ stage, round, rule, head, added });
      return true;
    }
    function scanUntilStable(stage, visit) {
      for (let round = 1; ; round += 1) {
        let changed = false;
        for (const rule of productions) if (visit(rule, round)) changed = true;
        if (!changed) {
          steps.push({ stage, round, rule: null, head: null, added: [] });
          return;
        }
      }
    }
    scanUntilStable("FIRST", (rule, round) =>
      add(first.get(rule.head), firstOf(rule.body, first), "FIRST", round, rule, rule.head));
    scanUntilStable("FOLLOW", (rule, round) => {
      let changed = false;
      rule.body.forEach((symbol, index) => {
        if (!follow.has(symbol)) return;
        const suffixFirst = firstOf(rule.body.slice(index + 1), first);
        const nullable = suffixFirst.delete(EPSILON);
        if (nullable) for (const element of follow.get(rule.head)) suffixFirst.add(element);
        if (add(follow.get(symbol), suffixFirst, "FOLLOW", round, rule, symbol)) changed = true;
      });
      return changed;
    });

    const columns = [...terminals, END];
    const table = new Map(nonterminals.map((head) =>
      [head, new Map(columns.map((lookahead) => [lookahead, []]))]));
    const selections = productions.map((rule) => {
      const rightFirst = firstOf(rule.body, first);
      const select = new Set(rightFirst);
      if (select.delete(EPSILON)) for (const value of follow.get(rule.head)) select.add(value);
      for (const lookahead of select) table.get(rule.head).get(lookahead).push(rule);
      return { rule, rightFirst, select };
    });
    const conflicts = [];
    for (const [head, row] of table) {
      for (const [lookahead, rules] of row) {
        if (rules.length > 1) conflicts.push({ head, lookahead, rules });
      }
    }
    return { start, first, follow, columns, steps, selections, table, conflicts };
  }

  function tokenizeInput(source, terminals) {
    let text = normalize(source).trim();
    if (text.endsWith(END)) text = text.slice(0, -1).trim();
    if (text.includes(END)) throw new Error("输入串只可在末尾放一个 #。");
    if (!text) return [];
    const letters = [...terminals].sort(byLength);
    if (/\s/u.test(text)) {
      const word = text.split(/\s+/u);
      const unknown = word.find((token) => !terminals.includes(token));
      if (unknown) throw new Error("输入串含未声明终结符 " + unknown + "。");
      return word;
    }
    const word = [];
    while (text) {
      const terminal = letters.find((label) => text.startsWith(label));
      if (!terminal) throw new Error("无法识别输入串中从「" + text + "」开始的符号。");
      word.push(terminal);
      text = text.slice(terminal.length);
    }
    return word;
  }

  function traceInput(analysis, input) {
    const stack = [END, analysis.start];
    const word = [...input, END];
    const steps = [];
    let index = 0;
    for (let count = 0; count < 1000; count += 1) {
      const top = stack.at(-1);
      const lookahead = word[index];
      const step = { stack: [...stack].reverse(), rest: word.slice(index), top, lookahead };
      steps.push(step);
      if (top === END && lookahead === END) {
        step.action = "accept";
        return steps;
      }
      if (analysis.table.has(top)) {
        const rules = analysis.table.get(top).get(lookahead) ?? [];
        if (rules.length !== 1) {
          step.action = rules.length ? "conflict" : "empty";
          return steps;
        }
        const [rule] = rules;
        step.action = "expand";
        step.rule = rule;
        stack.pop();
        stack.push(...[...rule.body].reverse());
      } else if (top === lookahead) {
        step.action = "match";
        stack.pop();
        index += 1;
      } else {
        step.action = "mismatch";
        return steps;
      }
    }
    throw new Error("分析超过 1000 步，请检查递归或缩短输入串。");
  }

  if (typeof module !== "undefined") module.exports = {
    parseGrammar, firstOf, analyzeGrammar, tokenizeInput, traceInput,
  };
  if (typeof document === "undefined") return;
  const root = document.getElementById("ll1");
  if (!root) return;
  const form = root.querySelector("form");
  const summary = root.querySelector("[data-summary]");
  const result = root.querySelector("[data-result]");
  const setText = (set) => set.size ? "{" + [...set].join(", ") + "}" : "∅";
  const ruleText = ({ head, body }) => head + " → " + (body.join(" ") || EPSILON);
  const address = (head, token) => "M[" + head + ", " + token + "]";

  function showTable(heading, headers, rows) {
    const title = document.createElement("h2");
    title.textContent = heading;
    const wrapper = document.createElement("div");
    wrapper.style.overflowX = "auto";
    const table = document.createElement("table");
    const header = table.createTHead().insertRow();
    for (const text of headers) {
      const cell = document.createElement("th");
      cell.scope = "col";
      cell.textContent = text;
      header.append(cell);
    }
    const body = table.createTBody();
    for (const values of rows) {
      const row = body.insertRow();
      for (const value of values) row.insertCell().textContent = value;
    }
    wrapper.append(table);
    result.append(title, wrapper);
  }

  function render() {
    result.replaceChildren();
    try {
      const input = Object.fromEntries(new FormData(form));
      const grammar = parseGrammar(input.grammar, input.start);
      const { first, follow, columns, steps, selections, table, conflicts } = analyzeGrammar(grammar);
      summary.textContent = conflicts.length
        ? "不是 LL(1) 文法。冲突格：" + conflicts.map(({ head, lookahead }) =>
          address(head, lookahead)).join("、") + "。"
        : "各 SELECT 对同一左部互不相交，分析表无冲突。";
      showTable("FIRST 与 FOLLOW", ["非终结符", "FIRST", "FOLLOW"], grammar.nonterminals.map((head) =>
        [head, setText(first.get(head)), setText(follow.get(head))]));
      showTable("集合推导过程", ["集合", "轮次", "依据", "进入的集合", "新增值"],
        steps.map(({ stage, round, rule, head, added }) => [
          stage, round, rule ? ruleText(rule) : (round === 0 ? "开始符号" : "无新增，停止"),
          head ? stage + "(" + head + ")" : "—", setText(new Set(added)),
        ]));
      showTable("SELECT", ["产生式", "右部 FIRST", "SELECT"],
        selections.map(({ rule, rightFirst, select }) =>
          [ruleText(rule), setText(rightFirst), setText(select)]));
      showTable("LL(1) 分析表", ["非终结符", ...columns], [...table].map(([head, row]) =>
        [head, ...columns.map((letter) => {
          const rules = row.get(letter);
          if (rules.length > 1) return "冲突：" + rules.map(ruleText).join(" / ");
          return rules.length ? ruleText(rules[0]) : "ERROR";
        })]));
      if (input.trace && !conflicts.length) {
        const trace = traceInput({ start: grammar.start, table }, tokenizeInput(input.word, grammar.terminals));
        showTable("输入串分析（栈顶在左）", ["步", "符号栈", "剩余输入", "动作"],
          trace.map(({ stack, rest, action, rule, top, lookahead }, index) => [
            index + 1, stack.join(" "), rest.join(" "), {
              accept: "接受", expand: rule && ruleText(rule),
              match: "匹配 " + lookahead, mismatch: "期望 " + top + "，遇到 " + lookahead,
              empty: address(top, lookahead) + " 为空，拒绝",
            }[action],
          ]));
      }
    } catch (error) {
      summary.textContent = error.message;
    }
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    render();
  });
  render();
})();
