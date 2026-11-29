document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".arithmatex").forEach((node) => {
    const source = node.textContent.trim();
    katex.render(source.slice(2, -2), node, {
      displayMode: source.startsWith("\\["),
      throwOnError: false,
      output: "htmlAndMathml",
    });
  });

  const diagrams = Array.from(document.querySelectorAll("pre.mermaid"), (node) => ({
    node,
    source: node.textContent.trim(),
  }));
  if (!diagrams.length) return;

  let drawnScheme;
  let redraw = Promise.resolve();
  function drawDiagrams() {
    const scheme = document.body.dataset.mdColorScheme;
    if (drawnScheme === scheme) return;
    drawnScheme = scheme;
    redraw = redraw.then(async () => {
      mermaid.initialize({
        startOnLoad: false,
        securityLevel: "strict",
        theme: scheme === "slate" ? "dark" : "neutral",
        fontFamily: "system-ui, sans-serif",
      });

      for (const [index, { node, source }] of diagrams.entries()) {
        try {
          const { svg } = await mermaid.render(`notes-${scheme || "default"}-${index}`, source);
          node.innerHTML = svg;
        } catch (error) {
          node.textContent = source;
          console.error("Mermaid 图渲染失败", error);
        }
      }
    });
  }

  drawDiagrams();
  new MutationObserver(drawDiagrams).observe(document.body, {
    attributeFilter: ["data-md-color-scheme"],
  });
});
