// Longest matches in the same dictionary used to index the pages. Consume a
// character only once: 词法分析 should yield 词法 and 分析, without 法分析.
function courseTerms(value, dictionary) {
  const terms = [];
  for (let start = 0; start < value.length;) {
    // Bound the work per character when pasting a long passage.
    let end = Math.min(value.length, start + 64);
    while (end > start + 1 && !(value.slice(start, end) in dictionary)) end--;
    terms.push(value.slice(start, end));
    start = end;
  }
  // Material adds its own trailing wildcard for each term.
  return terms.join(" ");
}

// Search within the sections returned by Lunr. Material will still group the
// hits by page, highlight terms and provide links to the matching headings.
function courseMatches(hits, sections, phrase) {
  if (!/^\p{Script=Han}{2,}$/u.test(phrase)) return hits;

  // Jieba separates words with a zero-width space. Ignore that separator and
  // inline formatting when looking for e.g. 联系的基数 across tokens.
  const contains = text => text?.replace(/\u200b|<[^>]+>/g, "").includes(phrase);
  const exact = hits.filter(({ ref }) => {
    const section = sections.get(ref);
    return contains(section?.title) || contains(section?.text);
  });
  // Keep normal token searches useful even if no section has the full phrase.
  return exact.length ? exact : hits;
}
