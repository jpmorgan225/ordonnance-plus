import assert from "node:assert"; import { semaine } from "./worker.js";
const s = t => semaine(Date.parse(t + "Z"));
assert.equal(s("2026-12-26T07:59:50").cle, "2026-12-19"); assert.equal(s("2026-12-26T07:59:50").reste, 10);
assert.equal(s("2026-12-26T08:00:00").cle, "2026-12-26"); assert.equal(s("2026-12-31T23:59:00").cle, "2026-12-26");
assert.equal(s("2027-01-02T07:59:00").cle, "2026-12-26"); assert.equal(s("2027-01-02T08:00:00").cle, "2027-01-02"); console.log("semaines : OK");
