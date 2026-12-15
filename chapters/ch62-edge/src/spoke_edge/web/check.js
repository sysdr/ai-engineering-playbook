// node check.js router.json < tickets.json  ->  predictions as JSON lines, plus timing
const fs = require("fs"), { load } = require("./router.js");
const route = load(JSON.parse(fs.readFileSync(process.argv[2], "utf8")));
const tickets = JSON.parse(fs.readFileSync(0, "utf8"));
route(tickets[0]);  // warm up
const t0 = process.hrtime.bigint(), out = tickets.map((t) => route(t));
const ms = Number(process.hrtime.bigint() - t0) / 1e6 / tickets.length;
console.log(JSON.stringify({ ms, results: out }));
