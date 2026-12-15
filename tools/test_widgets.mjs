import assert from "node:assert/strict";

import ipv4Assert from "node:assert/strict";
import ipv4 from "../docs/assets/tools/ipv4-subnets.js";

{
  const sample = ipv4.subnet("172.16.2.160/26");
  ipv4Assert.deepEqual([sample.mask, sample.network, sample.broadcast, sample.firstUsable, sample.lastUsable, sample.usableCount],
    ["255.255.255.192", "172.16.2.128", "172.16.2.191", "172.16.2.129", "172.16.2.190", 62]);
  const other = ipv4.subnet("192.168.20.70/27");
  ipv4Assert.deepEqual([other.mask, other.network, other.broadcast, other.firstUsable, other.lastUsable, other.usableCount],
    ["255.255.255.224", "192.168.20.64", "192.168.20.95", "192.168.20.65", "192.168.20.94", 30]);
  ipv4Assert.equal(ipv4.subnet("172.16.0.0/12").broadcast, "172.31.255.255");
  ipv4Assert.equal(ipv4.subnet("198.51.100.5/0").lastUsable, "255.255.255.254");
  ipv4Assert.equal(ipv4.subnet("10.0.0.1/31").usableCount, 2);
  ipv4Assert.equal(ipv4.subnet("10.0.0.1/32").usableCount, 1);

  const campus = ipv4.allocateVlsm("206.0.68.0/22", "400, 200, 100, 100");
  ipv4Assert.deepEqual(campus.rows.map(row => row.cidr), [
    "206.0.68.0/23", "206.0.70.0/24", "206.0.71.0/25", "206.0.71.128/25",
  ]);
  ipv4Assert.deepEqual(campus.rows.map(row => row.usableCount), [510, 254, 126, 126]);
  ipv4Assert.equal(campus.remaining, 0);
  ipv4Assert.throws(() => ipv4.allocateVlsm("192.0.2.0/30", "2,2"), /不足/);

  const summary = ipv4.aggregate("202.114.96.0 - 202.114.127.255");
  ipv4Assert.deepEqual(summary.blocks.map(row => [row.cidr, row.size]), [["202.114.96.0/19", 8192]]);
  const split = ipv4.splitSubnets("202.114.96.0/19", 24);
  ipv4Assert.equal(split.total, 32);
  ipv4Assert.equal(split.rows.at(-1).cidr, "202.114.127.0/24");
  ipv4Assert.deepEqual(ipv4.aggregate("10.0.0.0/25\n10.0.0.128/25\n10.0.2.0/24").blocks.map(row => row.cidr),
    ["10.0.0.0/24", "10.0.2.0/24"]);
  ipv4Assert.equal(ipv4.splitSubnets("0.0.0.0/0", 32, 4294967296).rows[0].cidr, "255.255.255.255/32");

  const slideRoutes = "200.23.16.0/21 0\n200.23.24.0/24 1\n200.23.24.0/21 2\n0.0.0.0/0 3";
  ipv4Assert.deepEqual(["200.23.22.161", "200.23.24.170"]
    .map(address => ipv4.longestPrefix(address, slideRoutes).best[0].nextHop), ["0", "1"]);
  const examRoutes = "2.128.0.0/9 1\n2.192.0.0/10 2\n2.0.0.0/8 3\n2.2.3.0/24 4\n0.0.0.0/0 5";
  ipv4Assert.deepEqual(["2.5.1.2", "2.200.1.2", "2.150.1.2", "3.150.1.2", "2.2.3.99"]
    .map(address => ipv4.longestPrefix(address, examRoutes).best[0].nextHop), ["3", "2", "1", "5", "4"]);
  ipv4Assert.equal(ipv4.longestPrefix("128.1.24.1", "128.1.24.0/22 0\n128.1.24.0/24 1").best[0].nextHop, "1");
  ipv4Assert.deepEqual(ipv4.longestPrefix("10.0.0.2", "11.0.0.0/8 X").best, []);
  ipv4Assert.throws(() => ipv4.subnet("300.0.0.1/24"), /IPv4/);
  ipv4Assert.throws(() => ipv4.subnet("10.0.0.1/33"), /前缀/);
  ipv4Assert.throws(() => ipv4.splitSubnets("10.0.0.1/24", 16), /新前缀/);
}

import crcAssert from "node:assert/strict";
import crc from "../docs/assets/tools/crc.js";

{
  const lesson = crc.encode("1010001101", "110101");
  crcAssert.equal(lesson.dividend, "101000110100000");
  crcAssert.equal(lesson.remainder, "01110");
  crcAssert.equal(lesson.codeword, "101000110101110");
  crcAssert.deepEqual(lesson.steps.map(({ window, result }) => [window, result]), [
    ["101000", "011101"], ["111011", "001110"], ["011101", "011101"], ["111010", "001111"],
    ["011111", "011111"], ["111110", "001011"], ["010110", "010110"], ["101100", "011001"],
    ["110010", "000111"], ["001110", "001110"],
  ]);
  crcAssert.equal(crc.verify(lesson.codeword, "110101").remainder, "00000");
  crcAssert.equal(crc.encode("110101", "1011").remainder, "111");
  crcAssert.equal(crc.verify("110101111", "1011").valid, true);
  crcAssert.equal(crc.verify("110101110", "1011").remainder, "001");
  crcAssert.equal(crc.verify("110101110", "1011").valid, false);
  crcAssert.equal(crc.encode("10110011", "x^4+x+1").codeword, "101100110100");
  crcAssert.equal(crc.verify("101100110100", "10011").remainder, "0000");
  crcAssert.throws(() => crc.encode("102", "1011"), /包含/);
  crcAssert.throws(() => crc.encode("101", "1010"), /最高位/);
  crcAssert.throws(() => crc.verify("01", "1011"), /完整码字/);
}

import nfaWidget from "../docs/assets/tools/nfa-to-dfa.js";

{
  const { parseNfa, determinize } = nfaWidget;
  const slide = parseNfa({
    states: "S A B C D Z",
    starts: "S",
    finals: "Z",
    alphabet: "a b",
    transitions: "S ε → A\nA ε → B C\nC ε → A\nA a → D\nD a → A\nC a → C\nC b → C\nB b → Z",
  });
  // ch03_finite_automata.py: Example 3.5 and Q5.
  const dfa = determinize(slide);
  assert.deepEqual(dfa.initial, [..."ABCS"]);
  assert.deepEqual(dfa.rows.map((row) => row.subset.join("")), ["ABCS", "ABCD", "ABCZ"]);
  assert.deepEqual(dfa.steps.map((step) => step.direct.join("")), ["CD", "CZ", "ACD", "CZ", "CD", "CZ"]);
  assert.deepEqual(dfa.rows.map((row) => row.targets), [[1, 2], [1, 2], [1, 2]]);
  const accepts = (word) => dfa.rows[[...word].reduce(
    (state, letter) => dfa.rows[state].targets[slide.alphabet.indexOf(letter)], 0)].accepting;
  assert.deepEqual(["bba", "bb", "bab", ""].map(accepts), [false, true, true, false]);
  const incomplete = determinize({ ...slide, edges: slide.edges.filter(
    ([from, letter]) => from !== "C" || letter !== "b",
  ) });
  assert.deepEqual(incomplete.steps[1].direct, ["Z"]);

  // Q6: a missing path becomes an explicit rejecting sink.
  const sink = determinize(parseNfa({
    states: "S F", starts: "S", finals: "F", alphabet: "a,b", transitions: "S a -> F",
  }));
  assert.deepEqual(sink.rows.map((row) => row.subset), [["S"], ["F"], []]);
  assert.deepEqual(sink.rows.map((row) => row.targets), [[1, 2], [2, 2], [2, 2]]);
  assert.deepEqual(sink.rows.map((row) => row.accepting), [false, true, false]);

  // Example 3.4: six states reachable from [0], four accepting.
  const ordinary = determinize(parseNfa({
    states: "0 1 2 3", starts: "0", finals: "1", alphabet: "x y",
    transitions: "0 x -> 1 2\n0 y -> 0\n1 x -> 0\n1 y -> 1 2\n2 x -> 3\n2 y -> 3\n3 x -> 1 3\n3 y -> 3",
  }));
  assert.deepEqual(ordinary.rows.map((row) => row.subset.join("")).sort(),
    ["0", "03", "0123", "013", "12", "123"].sort());
  assert.equal(ordinary.rows.filter((row) => row.accepting).length, 4);
  assert.throws(() => parseNfa({ ...slide, states: "S", alphabet: "a", starts: "S", finals: "X", transitions: "" }),
    /未声明状态 X/);
}

import ll1Widget from "../docs/assets/tools/ll1.js";

{
  const { parseGrammar, firstOf, analyzeGrammar, tokenizeInput, traceInput } = ll1Widget;
  const grammar = parseGrammar("E->TE'\nE'->+TE'|ε\nT->FT'\nT'->*FT'|ε\nF->(E)|i");
  const arithmetic = analyzeGrammar(grammar);
  const compareSets = (map, expected) => {
    assert.deepEqual(Object.fromEntries(map), Object.fromEntries(
      Object.entries(expected).map(([key, values]) => [key, new Set(values)]),
    ));
  };
  // ch05_top_down.py: Examples 5.6 and 5.9, including compact slide notation.
  compareSets(arithmetic.first, {
    E: ["(", "i"], "E′": ["+", "ε"], T: ["(", "i"], "T′": ["*", "ε"], F: ["(", "i"],
  });
  compareSets(arithmetic.follow, {
    E: [")", "#"], "E′": [")", "#"], T: ["+", ")", "#"], "T′": ["+", ")", "#"],
    F: ["*", "+", ")", "#"],
  });
  assert.deepEqual(firstOf(["F", "T′"], arithmetic.first), new Set(["(", "i"]));
  assert.deepEqual(firstOf(["T′", "+", "T"], arithmetic.first), new Set(["*", "+"]));
  assert.deepEqual(arithmetic.selections.map(({ select }) => select), [
    new Set(["(", "i"]), new Set(["+"]), new Set([")", "#"]), new Set(["(", "i"]),
    new Set(["*"]), new Set(["+", ")", "#"]), new Set(["("]), new Set(["i"]),
  ]);
  assert.equal([...arithmetic.table.values()].flatMap((row) => [...row.values()]).flat().length, 13);
  assert.deepEqual(arithmetic.conflicts, []);
  const actionTrace = (analysis, input) => traceInput(analysis, input).map(({
    stack, rest, action, rule, top, lookahead,
  }) => [
    stack.join(""), rest.join(""),
    ({
      expand: rule && rule.head+"→"+(rule.body.join("") || "ε"),
      match: "match "+lookahead,
      empty: "error M["+top+","+lookahead+"]",
    })[action] ?? action,
  ]);
  const opening = (word) => [
    ["E#", word, "E→TE′"], ["TE′#", word, "T→FT′"],
    ["FT′E′#", word, "F→i"], ["iT′E′#", word, "match i"],
  ];
  assert.deepEqual(actionTrace(arithmetic, tokenizeInput("i*i#", grammar.terminals)), [
    ...opening("i*i#"), ["T′E′#", "*i#", "T′→*FT′"], ["*FT′E′#", "*i#", "match *"],
    ["FT′E′#", "i#", "F→i"], ["iT′E′#", "i#", "match i"],
    ["T′E′#", "#", "T′→ε"], ["E′#", "#", "E′→ε"], ["#", "#", "accept"],
  ]);
  assert.deepEqual(actionTrace(arithmetic, tokenizeInput("i*)", grammar.terminals)).at(-1),
    ["FT′E′#", ")#", "error M[F,)]"]);
  assert.deepEqual(actionTrace(arithmetic, tokenizeInput("i + * i", grammar.terminals)).at(-1),
    ["TE′#", "*i#", "error M[T,*]"]);
  assert.throws(() => tokenizeInput("i##", grammar.terminals), /末尾/);

  // Example 5.8: keep both alternatives in the dangling-else conflict.
  const dangling = analyzeGrammar(parseGrammar("S → if E then S S′ | a\nE → b\nS′ → else S | ε"));
  assert.deepEqual(dangling.follow.get("S"), new Set(["else", "#"]));
  assert.deepEqual(dangling.follow.get("S′"), new Set(["else", "#"]));
  assert.deepEqual(dangling.table.get("S′").get("else").map((rule) => rule.body), [["else", "S"], []]);
  assert.equal(dangling.conflicts.length, 1);

  // Q5–Q8: propagate through nullable suffixes and retain FIRST/FOLLOW conflicts.
  const prefix = analyzeGrammar(parseGrammar("S→A B C\nA→a|ε\nB→b|ε\nC→c"));
  assert.deepEqual(firstOf(["A", "B"], prefix.first), new Set(["a", "b", "ε"]));
  assert.deepEqual(firstOf(["A", "B", "C"], prefix.first), new Set(["a", "b", "c"]));
  const nullable = analyzeGrammar(parseGrammar("S→A B\nA→a A|\nB→b B|"));
  compareSets(nullable.follow, { S: ["#"], A: ["b", "#"], B: ["#"] });
  assert.deepEqual(actionTrace(nullable, ["a", "b"]), [
    ["S#", "ab#", "S→AB"], ["AB#", "ab#", "A→aA"],
    ["aAB#", "ab#", "match a"], ["AB#", "b#", "A→ε"],
    ["B#", "b#", "B→bB"], ["bB#", "b#", "match b"], ["B#", "#", "B→ε"], ["#", "#", "accept"],
  ]);
  assert.equal(traceInput(nullable, []).at(-1).action, "accept");
  const conflict = analyzeGrammar(parseGrammar("S→A c\nA→c|ε"));
  assert.deepEqual(conflict.table.get("A").get("c").map((rule) => rule.body), [["c"], []]);
  assert.throws(() => parseGrammar("S→ε x"), /独占/);
}

import functionalDependencies from "../docs/assets/tools/functional-dependencies.js";

{
  const { parseFunctionalDependencies, attributeClosure, candidateKeys, minimalCover } = functionalDependencies;
  const rulesOf = (universe, rules) => parseFunctionalDependencies(universe, rules).dependencies;
  const compact = (attributes) => attributes.join("");
  const ruleText = ({ left, right }) => compact(left) + ">" + compact(right);
  const entails = (rules, { left, right }) => {
    const { value } = attributeClosure(left, rules);
    return right.every((attribute) => value.includes(attribute));
  };

  // verify/databases/ch06_relational_design_theory.py: closure_examples and all key examples.
  const simple = rulesOf("ABCD", "A>B;B>C");
  for (const [seed, expected] of [["A", "ABC"], ["B", "BC"], ["C", "C"], ["AD", "ABCD"]]) {
    assert.equal(compact(attributeClosure([...seed], simple).value), expected);
  }
  const ae = parseFunctionalDependencies("ABCDEI", "A>D;E>C;CD>I;AB>E;BI>E", "AE");
  assert.deepEqual(attributeClosure(ae.seed, ae.dependencies).steps.map(({ value }) => compact(value)), [
    "AE", "ADE", "ACDE", "ACDEI",
  ]);
  const proof = rulesOf("ABCDEG", "AB>C;C>A;BC>D;ACD>B;D>EG;BE>C;CG>BD;CE>AG");
  for (const [seed, expected] of [["D", "DEG"], ["BD", "ABCDEG"], ["B", "B"]]) {
    assert.equal(compact(attributeClosure([...seed], proof).value), expected);
  }
  assert.equal(compact(attributeClosure(["B", "D"], rulesOf("ABCDEG", "D>EG;BE>C;C>A")).value), "ABCDEG");

  for (const [universe, rules, expected] of [
    ["ABCD", "A>B;AC>D", ["AC"]],
    ["ABCD", "AB>C;AC>D;C>B", ["AB", "AC"]],
    ["ABCD", "AB>C;C>D;BD>A", ["AB", "BC", "BD"]],
    ["ABC", "A>B;B>C", ["A"]],
    ["ABCD", "AB>CD;C>A;D>B", ["AB", "AD", "BC", "CD"]],
    ["ABCD", "AB>CD;C>AB", ["AB", "C"]],
    ["ABCDE", "B>D;DE>C;EC>B", ["ABE", "ACE", "ADE"]],
    ["SNBC", "S>NBC", ["S"]],
    ["CMDHY", "C>MDHY;DMY>C", ["C", "DMY"]],
    ["DNOHS", "D>NOHS", ["D"]],
    ["NFTH", "N>FTH", ["N"]],
    ["SNY", "SN>Y", ["NS"]],
  ]) {
    const data = parseFunctionalDependencies(universe, rules);
    const result = candidateKeys(data.attributes, data.dependencies);
    assert.deepEqual(result.keys.map(compact).sort(), expected);
    assert.equal(result.steps.filter(({ decision }) => decision === "记录候选码").length, expected.length);
  }

  // The chapter's four minimal-cover examples allow equivalent alternative outputs.
  for (const [universe, rules, expected] of [
    ["ABC", "B>C;C>AB;A>BC;BC>A", ["A>C", "B>A", "C>B"]],
    ["ABCD", "AB>D;A>B;D>BC;C>B", ["A>D", "C>B", "D>C"]],
    ["ABC", "A>B;B>C;A>C;B>A", null],
    ["ABCD", "A>C;C>A;B>AC;D>AC", null],
  ]) {
    const source = rulesOf(universe, rules);
    const result = minimalCover(source);
    assert.ok(result.rules.every((rule) => entails(source, rule)));
    assert.ok(source.every((rule) => entails(result.rules, rule)));
    for (const [i, rule] of result.rules.entries()) {
      assert.equal(rule.right.length, 1);
      assert.ok(!entails(result.rules.filter((_, j) => i !== j), rule));
      for (const attribute of rule.left) {
        assert.ok(!entails(result.rules, { ...rule, left: rule.left.filter((item) => item !== attribute) }));
      }
    }
    if (expected) assert.deepEqual(result.rules.map(ruleText).sort(), expected);
  }

  const named = parseFunctionalDependencies("学号，课程号、成绩", "学号 课程号 → 成绩", "课程号, 学号");
  assert.deepEqual(attributeClosure(named.seed, named.dependencies).value, named.attributes);
  assert.deepEqual(candidateKeys(named.attributes, named.dependencies).keys, [named.seed]);
  const cycleAttributes = [..."ABCDEFGHIJKLMNOPQRSTUVWXYZ"];
  const cycleRules = cycleAttributes.map((value, index) => value + " → " +
    cycleAttributes[(index + 1) % cycleAttributes.length]).join("\n");
  const cycle = parseFunctionalDependencies(cycleAttributes.join(""), cycleRules);
  assert.equal(candidateKeys(cycle.attributes, cycle.dependencies).keys.length, cycleAttributes.length);
  const empty = parseFunctionalDependencies("AB", "∅ → A； A -> B");
  assert.deepEqual(attributeClosure(empty.seed, empty.dependencies).value, ["A", "B"]);
  assert.deepEqual(candidateKeys(empty.attributes, empty.dependencies).keys, [[]]);
  assert.deepEqual(minimalCover(rulesOf("AB", "A→A;B→∅")).rules, []);
  assert.deepEqual(parseFunctionalDependencies("{ID}", "").attributes, ["ID"]);
  assert.throws(() => parseFunctionalDependencies("AB", "A → C"), /未在 U 声明/);
  assert.throws(() => parseFunctionalDependencies("AB", "A → B → A"), /格式不正确/);
  assert.throws(() => parseFunctionalDependencies("∅", ""), /至少一个关系属性/);
  assert.throws(() => parseFunctionalDependencies("AB", "", "Z"), /闭包种子/);
}

import treeWidget from "../docs/assets/tools/tree-split.js";

{
  const { entropy, gini, parseTreeRows, treeSplit } = treeWidget;
  const near = (actual, expected) => assert.ok(Math.abs(actual - expected) < 5e-7, "received " + actual + ", expected " + expected);

  // ch06_decision_trees.py: grouped SHOP age counts.
  const age = treeSplit(parseTreeRows("青年 买 128\n青年 不买 256\n中年 买 256\n老年 买 257\n老年 不买 127"));
  assert.deepEqual(age.parent.counts, [641, 383]);
  assert.deepEqual(age.branches.map((group) => group.counts), [[128, 256], [256, 0], [257, 127]]);
  near(age.parent.entropy, .95371136868);
  near(age.gain, .2659743);
  near(age.conditionalEntropy, .68773704);

  // Loan example A3 (house), then the same boundary as a binary CART split.
  const house = treeSplit(parseTreeRows("有 批准 6\n无 批准 3\n无 拒绝 6"));
  near(house.parent.entropy, .97095059);
  near(house.gainRatio, .43253807);
  near(house.weightedGini, 4 / 15);
  near(entropy([4, 4]), 1);
  near(gini([4, 4]), .5);
  near(entropy([8, 0]), 0);
  near(gini([8, 0]), 0);
  assert.equal(treeSplit(parseTreeRows("左 是 8")).gainRatio, null);
  assert.throws(() => parseTreeRows("左 是 -2"), /频数/);
}

import cacheLab from "../docs/assets/js/cache-lab.js";

{
  const addresses = cacheLab.parseAddresses("0x00, 0x08，0x00 0x08, 0x04");
  assert.deepEqual(addresses, [0, 8, 0, 8, 4]);
  const loop = cacheLab.parseAddresses("0x1000、0x1008、0x1010、0x1018");
  assert.deepEqual(loop, [4096, 4104, 4112, 4120]);
  const misses = [16, 8].map(block => cacheLab.simulate(loop, block, 32 / block, 1).filter(row => !row.hit).length);
  assert.deepEqual(misses, [2, 4]);
  assert.throws(() => cacheLab.parseAddresses("0x100000000"), /地址须在/);
  const direct = cacheLab.simulate(addresses, 4, 2, 1);
  assert.deepEqual(direct.map(({ index, hit, evicted }) => [index, hit, evicted]),
    [[0, false, null], [0, false, 0], [0, false, 2], [0, false, 0], [1, false, null]]);
  const associative = cacheLab.simulate(addresses, 4, 1, 2);
  assert.deepEqual(associative.map(({ hit, group }) => [hit, group]),
    [[false, [0]], [false, [0, 2]], [true, [2, 0]], [true, [0, 2]], [false, [2, 1]]]);
  assert.equal(cacheLab.simulate([2], 4, 1, 2)[0].offset, 2);
}

await import("./test_lesson_figures.mjs");
await import("./test_figure_reader.mjs");
await import("./test_database_labs.mjs");
await import("./test_net_retries.mjs");
await import("./test_ml_experiments.mjs");
await import("./test_cmp_lr.mjs");
await import("./test_cmp_acc.mjs");
console.log("离线工具和章节交互图用例全部通过。");
