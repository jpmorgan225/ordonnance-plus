import assert from "node:assert"; import site, { semaine } from "./worker.js";
const s = t => semaine(Date.parse(t + "Z"));
assert.equal(s("2026-12-26T07:59:50").cle, "2026-12-19"); assert.equal(s("2026-12-26T07:59:50").reste, 10);
assert.equal(s("2026-12-26T08:00:00").cle, "2026-12-26"); assert.equal(s("2026-12-31T23:59:00").cle, "2026-12-26");
assert.equal(s("2027-01-02T07:59:00").cle, "2026-12-26"); assert.equal(s("2027-01-02T08:00:00").cle, "2027-01-02"); console.log("semaines : OK");
// Chaque adresse lit son fichier, et rien d'autre.
const lus = [], env = { ASSETS: { fetch: async r => { const p = new URL(r.url).pathname; lus.push(p); return new Response("x", { status: /(lagunes|abobo|404)\.html$/.test(p) && p.includes("attente") ? 200 : 404 }); } } };
const va = async p => { lus.length = 0; const r = await site.fetch(new Request("https://x.ci" + p), env); return [r.status, lus.at(-1) ?? r.headers.get("Location")]; };
assert.deepEqual(await va("/pharmacie/lagunes"), [200, "/semaines/attente/pharmacie/lagunes.html"]);
assert.deepEqual(await va("/pharmacie-de-garde/abobo"), [200, "/semaines/attente/pharmacie-de-garde/abobo.html"]);
for (const p of ["/pharmacie/rien", "/pharmacie/a/b", "/pharmacies/lagunes"]) assert.deepEqual(await va(p), [404, "/semaines/attente/404.html"], p);
for (const p of ["/pharmacie", "/pharmacie/", "/pharmacie-de-garde", "/pharmacie-de-garde/"]) assert.deepEqual(await va(p), [301, "https://x.ci/"], p);
console.log("adresses : OK");
