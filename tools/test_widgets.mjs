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

console.log("离线工具用例全部通过。");
