(() => {
  "use strict";

  const sorted = (attributes) => [...new Set(attributes)].sort();
  const contains = (set, attributes) => attributes.every((attribute) => set.has(attribute));
  const format = (attributes) => attributes.length ? attributes.join(", ") : "∅";
  const formatRule = ({ left, right }) => format(left) + " → " + format(right);

  function readAttributes(text, compact) {
    let value = text.trim();
    if (value === "∅" || value === "{}") return [];
    const braced = value.startsWith("{") && value.endsWith("}");
    if (braced) value = value.slice(1, -1).trim();
    if (compact && !braced && /^[A-Z]+$/.test(value)) return sorted([...value]);
    const attributes = value.split(/[\s,，、]+/u);
    if (attributes.some((attribute) => !/^[\p{L}_][\p{L}\p{N}_]*$/u.test(attribute))) {
      throw new Error("属性写法不正确。请用空格或逗号分隔名称，空集写 ∅。");
    }
    return sorted(attributes);
  }

  function parseFunctionalDependencies(universeText, dependencyText, seedText = "") {
    const attributes = readAttributes(universeText, true);
    if (!attributes.length) throw new Error("请输入至少一个关系属性。");
    const compact = attributes.every((attribute) => /^[A-Z]$/.test(attribute));
    const universe = new Set(attributes);
    function checkedAttributes(text, context) {
      const result = readAttributes(text, compact);
      const unknown = result.find((attribute) => !universe.has(attribute));
      if (unknown !== undefined) throw new Error(context + "含未在 U 声明的属性 " + unknown + "。");
      return result;
    }
    const dependencies = dependencyText.split(/[\r\n;；]+/u)
      .map((line) => line.trim())
      .filter(Boolean)
      .map((line, i) => {
        const sides = line.split(/\s*(?:->|→|>)\s*/u);
        if (sides.length !== 2 || sides.some((side) => !side)) {
          throw new Error("第 " + (i + 1) + " 条依赖的格式不正确，示例 A → B。");
        }
        return {
          left: checkedAttributes(sides[0], "第 " + (i + 1) + " 条依赖左部"),
          right: checkedAttributes(sides[1], "第 " + (i + 1) + " 条依赖右部"),
        };
      });
    return { attributes, dependencies, seed: checkedAttributes(seedText.trim() || "∅", "闭包种子") };
  }

  function scanClosure(seed, dependencies, steps) {
    const value = new Set(seed);
    let grew;
    do {
      grew = false;
      for (const rule of dependencies) {
        if (!contains(value, rule.left)) continue;
        const added = rule.right.filter((attribute) => !value.has(attribute));
        if (added.length === 0) continue;
        for (const attribute of added) value.add(attribute);
        grew = true;
        if (steps) steps.push({ rule, added, value: sorted(value) });
      }
    } while (grew);
    return value;
  }

  function attributeClosure(seed, dependencies) {
    const steps = [{ rule: null, added: [], value: sorted(seed) }];
    const value = scanClosure(seed, dependencies, steps);
    return { value: sorted(value), steps };
  }

  function splitDependencies(dependencies, steps) {
    const rules = [];
    const seen = new Set();
    for (const rule of dependencies) {
      const added = [];
      const left = sorted(rule.left);
      for (const attribute of sorted(rule.right)) {
        if (left.includes(attribute)) continue;
        const single = { left, right: [attribute] };
        const signature = JSON.stringify(single);
        if (seen.has(signature)) continue;
        seen.add(signature);
        rules.push(single);
        added.push(single);
      }
      if (steps) {
        steps.push({
          stage: "拆右部",
          rule,
          tested: null,
          value: null,
          decision: added.length ? added.map(formatRule).join("；") : "去掉平凡项或重复项",
        });
      }
    }
    return rules;
  }

  function* combinations(values, size, skip, start = 0, prefix = []) {
    if (skip(prefix)) return;
    if (size === 0) {
      yield prefix;
      return;
    }
    for (let i = start; i <= values.length - size; i++) {
      yield* combinations(values, size - 1, skip, i + 1, [...prefix, values[i]]);
    }
  }

  function candidateKeys(universe, dependencies) {
    const rules = splitDependencies(dependencies);
    const left = new Set(rules.flatMap((rule) => rule.left));
    const right = new Set(rules.flatMap((rule) => rule.right));
    const attributes = sorted(universe);
    const leftOnly = attributes.filter((attribute) => left.has(attribute) && !right.has(attribute));
    const rightOnly = attributes.filter((attribute) => !left.has(attribute) && right.has(attribute));
    const both = attributes.filter((attribute) => left.has(attribute) && right.has(attribute));
    const neither = attributes.filter((attribute) => !left.has(attribute) && !right.has(attribute));
    const mandatory = sorted([...leftOnly, ...neither]);
    const keys = [];
    const steps = [];
    const includesKnownKey = (extra) => keys.some((key) => key.every(
      (attribute) => mandatory.includes(attribute) || extra.includes(attribute),
    ));
    for (let size = 0; size <= both.length; size++) {
      for (const extra of combinations(both, size, includesKnownKey)) {
        if (steps.length >= 8192) {
          throw new Error("试选组合超过 8192 个，本次未完成候选码枚举。仍可单独计算闭包或最小依赖集。");
        }
        const seed = sorted([...mandatory, ...extra]);
        const value = scanClosure(seed, rules);
        const isKey = contains(value, attributes);
        steps.push({ extra, seed, value: sorted(value), decision: isKey ? "记录候选码" : "未覆盖 U" });
        if (isKey) keys.push(seed);
        if (isKey && size === 0) return { leftOnly, rightOnly, both, neither, mandatory, keys, steps };
      }
    }
    return { leftOnly, rightOnly, both, neither, mandatory, keys, steps };
  }

  function minimalCover(dependencies) {
    const steps = [];
    const rules = splitDependencies(dependencies, steps);
    for (let i = 0; i < rules.length; i++) {
      let rule = rules[i];
      for (const attribute of [...rule.left].reverse()) {
        const tested = rule.left.filter((item) => item !== attribute);
        const value = scanClosure(tested, rules);
        const canShrink = contains(value, rule.right);
        steps.push({ stage: "缩左部", rule, tested, value: sorted(value),
          decision: canShrink ? "删左部属性 " + attribute : "保留左部属性 " + attribute });
        if (canShrink) {
          rule = { left: tested, right: rule.right };
          rules[i] = rule;
        }
      }
    }
    for (let i = 0; i < rules.length;) {
      const rule = rules[i];
      const remaining = rules.filter((_, index) => index !== i);
      const value = scanClosure(rule.left, remaining);
      const redundant = contains(value, rule.right);
      steps.push({ stage: "查冗余", rule, tested: rule.left, value: sorted(value),
        decision: redundant ? "删除整条" : "保留整条" });
      if (redundant) rules.splice(i, 1);
      else i++;
    }
    return { rules, steps };
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = { parseFunctionalDependencies, attributeClosure, candidateKeys, minimalCover };
  }
  if (typeof document === "undefined") return;

  const form = document.getElementById("fd-form");
  if (!form) return;
  const output = document.getElementById("fd-output");
  const status = document.getElementById("fd-status");
  const error = document.getElementById("fd-error");
  const field = (id) => document.getElementById(id);

  function element(tag, value) {
    const node = document.createElement(tag);
    node.textContent = value;
    return node;
  }

  function table(caption, headers, rows) {
    const wrapper = element("div", "");
    wrapper.className = "steps";
    wrapper.style.overflowX = "auto";
    const content = element("table", "");
    content.createCaption().textContent = caption;
    const head = content.createTHead().insertRow();
    for (const title of headers) {
      const heading = element("th", title);
      heading.scope = "col";
      head.append(heading);
    }
    const body = content.createTBody();
    for (const values of rows) {
      const row = body.insertRow();
      for (const value of values) row.insertCell().textContent = value;
    }
    wrapper.append(content);
    output.append(wrapper);
  }

  function calculate() {
    output.replaceChildren();
    status.textContent = "";
    error.textContent = "";
    try {
      const operation = field("fd-operation").value;
      const { attributes, dependencies, seed } = parseFunctionalDependencies(
        field("fd-universe").value,
        field("fd-rules").value,
        operation === "closure" ? field("fd-seed").value : "",
      );
      if (operation === "closure") {
        const { value, steps } = attributeClosure(seed, dependencies);
        status.textContent = "属性闭包为 " + (value.length ? "{" + format(value) + "}" : "∅") + "。";
        table("闭包逐步计算", ["步", "采用的依赖", "新增属性", "当前闭包"],
          [...steps.map((step, i) => [i, step.rule ? formatRule(step.rule) : "起始", format(step.added),
            format(step.value)]), [steps.length, "再次扫描无新增", "∅", format(value)]]);
      } else if (operation === "keys") {
        const result = candidateKeys(attributes, dependencies);
        status.textContent = "候选码（" + result.keys.length + " 个）为 " +
          result.keys.map((key) => key.length ? "{" + format(key) + "}" : "∅").join("、") + "。";
        table("按依赖两侧划分属性", ["L（仅左）", "R（仅右）", "LR（两侧）", "NLR（均无）", "必选"],
          [[result.leftOnly, result.rightOnly, result.both, result.neither, result.mandatory].map(format)]);
        table("候选码试选", ["步", "添加 LR 子集", "试选种子", "用 F 求闭包", "决定"],
          result.steps.map((step, i) => [i + 1, format(step.extra), format(step.seed),
            format(step.value), step.decision]));
      } else {
        const result = minimalCover(dependencies);
        status.textContent = "最小函数依赖集为 " +
          (result.rules.length ? "{" + result.rules.map(formatRule).join("；") + "}" : "∅") + "。";
        table("最小依赖集化简轨迹", ["步", "阶段", "当前依赖", "闭包种子", "闭包", "决定"],
          result.steps.map((step, i) => [i + 1, step.stage, formatRule(step.rule),
            step.tested === null ? "—" : format(step.tested), step.value === null ? "—" : format(step.value), step.decision]));
      }
    } catch (failure) {
      error.textContent = failure.message;
    }
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    calculate();
  });
  calculate();
})();
