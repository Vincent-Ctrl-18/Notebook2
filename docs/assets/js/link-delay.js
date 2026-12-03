(() => {
  const figure = document.getElementById("link-delay");
  if (!figure) return;
  const rate = figure.querySelector("[data-rate]");
  const length = figure.querySelector("[data-length]");
  const coordinate = ms => 110 + 137 * ms;
  function render() {
    const send = 12 / Number(rate.value); // 12 kbit / (Mbit/s) gives ms.
    const travel = Number(length.value) / 200; // This link carries signals 200 km per ms.
    const head = coordinate(travel);
    const tail = coordinate(send);
    const end = coordinate(travel + send);
    const set = (name, attribute, value) => figure.querySelector("[data-" + name + "]").setAttribute(attribute, value);
    set("band", "points", "110,65 " + tail + ",65 " + end + ",151 " + head + ",151");
    set("send", "d", "M110 65H" + tail);
    set("receive", "d", "M" + head + " 151H" + end);
    set("first", "d", "M110 65L" + head + " 151");
    set("last", "d", "M" + tail + " 65L" + end + " 151");
    set("first-end", "cx", head);
    set("last-start", "cx", tail);
    set("last-end", "cx", end);
    set("send-label", "x", coordinate(send / 2));
    set("head-label", "x", coordinate(travel / 2));
    set("tail-label", "x", coordinate(send + travel / 2));
    figure.querySelector("[data-send-label]").textContent = "发送 " + send.toFixed(1) + " ms";
    figure.querySelector(".plot-readout").textContent = "首比特 " + travel.toFixed(1) + " ms 到达，末比特 " +
      send.toFixed(1) + " ms 发完、" + (travel + send).toFixed(1) + " ms 到达。";
  }
  rate.addEventListener("change", render);
  length.addEventListener("change", render);
  figure.querySelector(".plot-controls").hidden = false;
  render();
})();
