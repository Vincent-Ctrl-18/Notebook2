(() => {
  const panel = document.getElementById("net03-retries");
  if (!panel) return;
  const find = key => panel.querySelector("[data-" + key + "]");
  const loss = find("loss"), step = find("step");
  const frames = Array.from({length: 7}, (_, i) => i);

  // Track what one receiver can deliver after each attempt. Numbers 0–6 do not wrap.
  function receive(missing, tick, size) {
    const state = frames.map(() => "未到");
    const pending = new Set();
    let next = 0;
    function arrive(seq) {
      if (seq < next || seq >= next + size) {
        state[seq] = "丢弃";
        return;
      }
      pending.add(seq);
      state[seq] = "暂存";
      while (pending.delete(next)) state[next++] = "交付";
    }
    for (const seq of frames.slice(0, tick)) {
      if (seq === missing) state[seq] = "丢失";
      else arrive(seq);
    }
    const retries = size === 1 ? frames.slice(missing) : [missing];
    const replayed = retries.slice(0, Math.max(0, tick - 8));
    replayed.forEach(arrive);
    return {state, next, retries, count: replayed.length};
  }

  function row(key, result) {
    const cells = frames.map(i => {
      const cell = document.createElement("span");
      cell.dataset.state = result.state[i];
      const n = document.createElement("strong");
      n.textContent = String(i);
      cell.append(n, result.state[i]);
      return cell;
    });
    find(key).replaceChildren(...cells);
  }

  function render() {
    const lost = Number(loss.value);
    step.max = String(8 + frames.length - lost);
    const t = Number(step.value);
    const gbn = receive(lost, t, 1), sr = receive(lost, t, 5);
    row("gbn", gbn);
    row("sr", sr);
    find("prev").disabled = t === 0;
    find("next").disabled = t === Number(step.max);
    find("progress").textContent = t + " / " + step.max;
    let event;
    if (!t) {
      event = "准备发送 0 到 6 号帧。两端都先等 0 号帧。";
    } else if (t <= lost) {
      event = (t - 1) + " 号按序到达。两种协议都交付它，接下来期待 " + t + " 号。";
    } else if (t === lost + 1) {
      event = lost + " 号在途中丢失。接收方尚未见到它，不能跳过这个位置交付数据。";
    } else if (t <= frames.length) {
      event = (t - 1) + " 号到达。GBN 丢弃它并重复 ACK(" + lost + ")。SR 暂存它并回 ACK" +
        (t - 1) + "，仍需等待 " + lost + " 号。";
    } else if (t === 8) {
      event = lost + " 号超时。GBN 将重发 " + gbn.retries.join("、") + " 号，SR 只需重发 " + lost + " 号。";
    } else if (t === 9) {
      event = "补发的 " + lost + " 号到了。GBN 只能再交一帧，SR 连同暂存的 " + (6 - lost) +
        " 帧一起交付，已全部收齐。";
    } else if (t < Number(step.max)) {
      event = "GBN 收到补发的 " + (lost + t - 9) + " 号，按序交付。SR 无需再收。";
    } else {
      event = "两边都按序交付了 0 到 6 号。SR 多保存了 " + (6 - lost) + " 帧，恰好少重发了这么多帧。";
    }
    find("event").textContent = event;
    find("counts").textContent = "GBN 已交付 " + gbn.next + " 帧，重发 " + gbn.count +
      " 帧。SR 已交付 " + sr.next + " 帧，重发 " + sr.count + " 帧。";
  }

  loss.addEventListener("change", () => { step.value = "7"; render(); });
  step.addEventListener("input", render);
  find("prev").addEventListener("click", () => { step.stepDown(); render(); });
  find("next").addEventListener("click", () => { step.stepUp(); render(); });
  find("start").addEventListener("click", () => { step.value = "0"; render(); });
  window.addEventListener("pageshow", render);
  render();
  find("live").hidden = false;
})();
