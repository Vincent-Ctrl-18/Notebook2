document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".arithmatex").forEach((node) => {
    const source = node.textContent.trim();
    katex.render(source.slice(2, -2), node, {
      displayMode: source.startsWith("\\["),
      throwOnError: false,
      output: "htmlAndMathml",
    });
  });

});
