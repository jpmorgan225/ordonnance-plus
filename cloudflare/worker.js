// Sert les pages préparées par outils/construire.py. La semaine est choisie à chaque visite : une garde finie ne peut pas s'afficher.
const H = 36e5, JOUR = 24 * H;
// La garde change le samedi à 8 h (Abidjan = UTC).
export function semaine(t) {
  const d = new Date(t - 8 * H), recul = (d.getUTCDay() + 1) % 7;
  const debut = Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate() - recul);
  return { cle: new Date(debut).toISOString().slice(0, 10), reste: Math.max(1, Math.floor((debut + 7 * JOUR + 8 * H - t) / 1000)) };
}
const TYPES = { html: "text/html; charset=utf-8", json: "application/json", xml: "application/xml; charset=utf-8", webmanifest: "application/manifest+json" };
const FIXES = { "/": "accueil.html", "/sources": "sources.html", "/donnees.json": "donnees.json", "/sitemap.xml": "sitemap.xml" };

export default {
  async fetch(req, env) {
    const u = new URL(req.url), p = u.pathname;
    if (req.method !== "GET" && req.method !== "HEAD") return new Response("Méthode refusée", { status: 405, headers: { Allow: "GET, HEAD" } });
    if (p === "/robots.txt") return new Response(`User-agent: *\nAllow: /\n\nSitemap: ${env.SITE_URL}/sitemap.xml\n`, { headers: { "Content-Type": "text/plain" } });
    // Preuve de propriété demandée par Google Search Console : ne pas retirer.
    if (p === "/google63876f9d3001dd5c.html") return new Response("google-site-verification: google63876f9d3001dd5c.html", { headers: { "Content-Type": "text/html; charset=utf-8" } });
    if (p === "/pharmacie-de-garde" || p === "/pharmacie-de-garde/") return Response.redirect(u.origin + "/", 301);
    if (p.length > 1 && p.endsWith("/")) return Response.redirect(u.origin + "/" + p.replace(/^\/+|\/+$/g, "") + u.search, 301);
    const lire = f => env.ASSETS.fetch(new Request(u.origin + f));
    const envoi = (r, f, statut, duree) => new Response(req.method === "HEAD" ? null : r.body, { status: statut, headers: {
      "Content-Type": TYPES[f.split(".").pop()], "Cache-Control": `public, max-age=${duree}`, "X-Content-Type-Options": "nosniff", "Referrer-Policy": "strict-origin-when-cross-origin",
      ...(f === "/slides.html" ? { "X-Robots-Tag": "noindex" } : {}) } });
    if (p === "/slides" || p === "/manifest.webmanifest") { const f = p === "/slides" ? "/slides.html" : "/static" + p; return envoi(await lire(f), f, 200, 3600); }
    if (p === "/favicon.ico") return Response.redirect(u.origin + "/static/icone.png", 302);
    const { cle, reste } = semaine(Date.now()), duree = Math.min(60, reste);
    const m = p.match(/^\/pharmacie-de-garde\/([a-z0-9-]+)$/), f = FIXES[p] || (m && `pharmacie-de-garde/${m[1]}.html`);
    for (const s of [cle, "attente"]) {
      if (f) { const r = await lire(`/semaines/${s}/${f}`); if (r.ok) return envoi(r, f, 200, duree); }
      const r = f && s === cle ? null : await lire(`/semaines/${s}/404.html`);
      if (r && r.ok) return envoi(r, "404.html", 404, duree);
    }
    return new Response("Page introuvable", { status: 404 });
  }
};
