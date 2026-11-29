(function () {
  "use strict";

  function bits(value, label) {
    const result = String(value).replace(/\s+/g, "");
    if (!/^[01]+$/.test(result)) throw new Error(label + "只能包含 0 和 1。");
    return result;
  }

  function generatorBits(value) {
    const input = String(value).replace(/\s+/g, "").toLowerCase();
    let result = input;
    if (!/^[01]+$/.test(input)) {
      const powers = new Set();
      for (const term of input.split("+")) {
        const match = /^x(?:\^(\d{1,4}))?$/.exec(term);
        if (term !== "1" && !match) {
          throw new Error("生成式请输入 1011 或 x^3+x+1 这样的格式。");
        }
        const power = term === "1" ? 0 : Number(match[1] ?? 1);
        if (power > 1024) throw new Error("请使用次数不超过 1024 的生成式。");
        if (powers.has(power)) powers.delete(power);
        else powers.add(power);
      }
      const degree = Math.max(...powers);
      result = Array.from({ length: degree + 1 }, (_, index) =>
        powers.has(degree - index) ? "1" : "0").join("");
    }
    if (!/^1[01]*1$/.test(result)) {
      throw new Error("生成式至少有两位，最高位和常数位须都为 1。");
    }
    return result;
  }

  function divide(dividendValue, generatorValue) {
    const dividend = bits(dividendValue, "被除串");
    const generator = generatorBits(generatorValue);
    const width = generator.length;
    const degree = width - 1;
    const working = dividend.split("");
    const steps = [];
    for (let index = 0; index + width <= working.length; index += 1) {
      const window = working.slice(index, index + width).join("");
      const xor = working[index] === "1";
      if (xor) {
        for (let offset = 0; offset < width; offset += 1) {
          working[index + offset] = working[index + offset] === generator[offset] ? "0" : "1";
        }
      }
      steps.push({
        position: index + 1,
        window,
        xor,
        result: working.slice(index, index + width).join(""),
      });
    }
    return {
      dividend, generator, degree, steps,
      remainder: working.slice(-degree).join("").padStart(degree, "0"),
    };
  }

  function encode(messageValue, generatorValue) {
    const message = bits(messageValue, "原始数据");
    const generator = generatorBits(generatorValue);
    const result = divide(message + "0".repeat(generator.length - 1), generator);
    return { ...result, message, codeword: message + result.remainder };
  }

  function verify(codewordValue, generatorValue) {
    const codeword = bits(codewordValue, "接收码字");
    const generator = generatorBits(generatorValue);
    if (codeword.length < generator.length) {
      throw new Error("完整码字应包含至少一位数据和全部校验位。");
    }
    const result = divide(codeword, generator);
    return { ...result, codeword, valid: !result.remainder.includes("1") };
  }

  if (typeof module !== "undefined") module.exports = { generatorBits, divide, encode, verify };
  if (typeof document === "undefined") return;

  const form = document.querySelector("#crc-form");
  if (!form) return;
  const output = document.querySelector("#crc-output");
  const status = document.querySelector("#crc-status");

  function appendRow(body, cells, tag) {
    const row = body.insertRow();
    for (const content of cells) {
      const cell = document.createElement(tag);
      cell.textContent = content;
      if (tag === "th") cell.scope = "col";
      row.append(cell);
    }
  }

  function render(event) {
    event?.preventDefault();
    output.replaceChildren();
    status.textContent = "";
    try {
      const fields = new FormData(form);
      const encoding = fields.get("mode") === "encode";
      const input = fields.get("input");
      const generator = fields.get("generator");
      if (bits(input, "数据").length > 1024 || generatorBits(generator).length > 1025) {
        throw new Error("逐步表支持最多 1024 位输入和次数不超过 1024 的生成式。");
      }
      const result = (encoding ? encode : verify)(input, generator);
      const summary = document.createElement("p");
      summary.textContent = encoding
        ? "生成式 " + result.generator + "，数据右补 " + result.degree + " 位 0 得 " + result.dividend
          + "。余数 " + result.remainder + "，发送码字 " + result.codeword + "。"
        : "将完整码字 " + result.codeword + " 直接除以 " + result.generator + "，余数 "
          + result.remainder + "。" + (result.valid ? "本次未检出差错。" : "检出差错。");
      const table = document.createElement("table");
      appendRow(table.createTHead(), ["起始位", "当前 " + result.generator.length + " 位", "操作后", "操作"], "th");
      const body = table.createTBody();
      for (const step of result.steps) {
        appendRow(body, [step.position, step.window, step.result, step.xor ? "异或 " + result.generator : "跳过"], "td");
      }
      output.append(summary, table);
      status.textContent = "计算完成，共 " + result.steps.length + " 步。";
    } catch (error) {
      status.textContent = error.message;
    }
  }

  form.addEventListener("submit", render);
  render();
})();
