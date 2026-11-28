// Dessine les 12 constellations du zodiaque (étoiles principales, coordonnées RA/Dec approximatives)
// en fond 1080x1350 : medias/candidats/constellations/<signe>.jpg. Usage : node outils/constellations.js
const { chromium } = require('playwright');
const path = require('path');
const C = {
  belier: { s: { a: [2.12, 23.5, 2], b: [1.91, 20.8, 2.6], g: [1.89, 19.3, 4], d: [2.83, 27.3, 3.6] }, l: ['d-a-b-g'] },
  lion: { s: { reg: [10.14, 12.0, 1.4], eta: [10.12, 16.8, 3.5], alg: [10.33, 19.8, 2], adh: [10.28, 23.4, 3.4], ras: [9.88, 26.0, 3.9], eps: [9.76, 23.8, 3], zos: [11.24, 20.5, 2.6], den: [11.82, 14.6, 2.1], che: [11.24, 15.4, 3.3] }, l: ['reg-eta-alg-adh-ras-eps', 'alg-zos-den-che-reg', 'zos-che'] },
  sagittaire: { s: { ka: [18.40, -34.4, 1.8], km: [18.35, -29.8, 2.7], kb: [18.47, -25.4, 2.8], al: [18.10, -30.4, 3], ph: [18.76, -27.0, 3.2], nu: [18.92, -26.3, 2], ta: [19.12, -27.7, 3.3], as: [19.04, -29.9, 2.6] }, l: ['al-km-ka-as-ph-km', 'km-kb-ph-nu-ta-as', 'al-ka'] },
  cancer: { s: { acu: [8.97, 11.9, 4.2], aus: [8.74, 18.2, 3.9], bor: [8.72, 21.5, 4.7], iot: [8.78, 28.8, 4], tarf: [8.28, 9.2, 3.5] }, l: ['acu-aus-bor-iot', 'tarf-aus'] },
  scorpion: { s: { gra: [16.09, -19.8, 2.6], dsc: [16.01, -22.6, 2.3], pi: [15.98, -26.1, 2.9], sig: [16.35, -25.6, 2.9], ant: [16.49, -26.4, 1], tau: [16.60, -28.2, 2.8], eps: [16.84, -34.3, 2.3], mu: [16.86, -38.0, 3], zet: [16.90, -42.4, 3.6], eta: [17.20, -43.2, 3.3], the: [17.62, -43.0, 1.9], iot: [17.79, -40.1, 3], kap: [17.71, -39.0, 2.4], sha: [17.56, -37.1, 1.6], les: [17.51, -37.3, 2.7] }, l: ['gra-dsc-pi', 'dsc-sig-ant-tau-eps-mu-zet-eta-the-iot-kap-sha-les'] },
  poissons: { s: { alr: [2.03, 2.8, 3.8], eta: [1.52, 15.3, 3.6], omi: [1.76, 9.2, 4.3], ome: [-0.01, 6.9, 4], iot: [-0.33, 5.6, 4.1], the: [-0.53, 6.4, 4.3], gam: [-0.71, 3.3, 3.7], kap: [-0.55, 1.3, 4.9], lam: [-0.30, 1.8, 4.5], del: [0.81, 7.6, 4.4], eps: [1.05, 7.9, 4.3], phi: [1.23, 24.6, 4.6], tau: [1.19, 30.1, 4.5] }, l: ['gam-the-iot-lam-kap-gam', 'iot-ome-del-eps-alr-omi-eta-phi-tau'] },
  taureau: { s: { ald: [4.60, 16.5, 0.9], th: [4.48, 15.9, 3.4], gam: [4.33, 15.6, 3.6], del: [4.38, 17.5, 3.8], eps: [4.48, 19.2, 3.5], eln: [5.44, 28.6, 1.7], zet: [5.63, 21.1, 3], lam: [4.01, 12.5, 3.4], p1: [3.79, 24.1, 2.9], p2: [3.75, 24.4, 3.7], p3: [3.82, 23.9, 3.6], p4: [3.77, 23.9, 4.2] }, l: ['lam-gam-th-ald-zet', 'gam-del-eps-eln'] },
  vierge: { s: { spi: [13.42, -11.2, 1], por: [12.69, -1.4, 2.7], vin: [13.04, 11.0, 2.8], zav: [11.84, 1.8, 3.6], zan: [12.33, -0.7, 3.9], auv: [12.93, 3.4, 3.4], hez: [13.58, -0.6, 3.4], syr: [14.27, -6.0, 4.1], mu: [14.72, -5.7, 3.9], tau: [14.03, 1.5, 4.3], v109: [14.77, 1.9, 3.7] }, l: ['zav-zan-por-auv-vin', 'por-spi', 'auv-hez-tau-v109', 'hez-syr-mu'] },
  capricorne: { s: { alg: [20.30, -12.5, 3.6], dab: [20.35, -14.8, 3.1], psi: [20.77, -25.3, 4.1], ome: [20.86, -26.9, 4.1], zet: [21.44, -22.4, 3.7], gam: [21.67, -16.7, 3.7], den: [21.78, -16.1, 2.9], the: [21.10, -17.2, 4.1], iot: [21.37, -16.8, 4.3] }, l: ['alg-dab-psi-ome-zet-den-gam-iot-the-dab'] },
  gemeaux: { s: { cas: [7.58, 31.9, 1.6], pol: [7.76, 28.0, 1.2], alh: [6.63, 16.4, 1.9], meb: [6.73, 25.1, 3], tej: [6.38, 22.5, 2.9], pro: [6.25, 22.5, 3.3], was: [7.34, 22.0, 3.5], mek: [7.07, 20.6, 3.8], tau: [7.19, 30.2, 4.4], ups: [7.60, 26.9, 4.1], kap: [7.74, 24.4, 3.6] }, l: ['cas-tau-meb-tej-pro', 'pol-ups-was-mek-alh', 'tau-ups', 'pol-kap'] },
  balance: { s: { a: [14.85, -16.0, 2.8], b: [15.28, -9.4, 2.6], g: [15.59, -14.8, 3.9], s: [15.07, -25.3, 3.3], u: [15.62, -28.1, 3.6] }, l: ['a-b-g-s-a', 'g-u'] },
  verseau: { s: { alb: [20.79, -9.5, 3.8], sud: [21.53, -5.6, 2.9], mel: [22.10, -0.3, 2.9], sad: [22.36, -1.4, 3.8], zet: [22.48, 0.0, 3.6], eta: [22.59, -0.1, 4], pi: [22.42, 1.4, 4.7], the: [22.28, -7.8, 4.2], iot: [22.11, -13.9, 4.3], lam: [22.88, -7.6, 3.7], tau: [22.83, -13.6, 4], ska: [22.91, -15.8, 3.3] }, l: ['alb-sud-mel-sad-zet-eta', 'zet-pi', 'mel-the-lam-tau-ska', 'the-iot'] },
};
function rnd(seed) { return () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; }; }
function svg(nom, c) {
  const pts = Object.entries(c.s);
  const dec0 = pts.reduce((t, [, p]) => t + p[1], 0) / pts.length * Math.PI / 180;
  const xy = Object.fromEntries(pts.map(([k, [ra, de, m]]) => [k, [-ra * 15 * Math.cos(dec0), -de, m]]));
  const xs = Object.values(xy).map(p => p[0]), ys = Object.values(xy).map(p => p[1]);
  const [x0, x1, y0, y1] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
  // Zone de dessin : bas de la slide (le texte occupe le haut).
  const W = 820, H = 420, k = Math.min(W / Math.max(x1 - x0, 1), H / Math.max(y1 - y0, 1));
  const ox = 540 - (x0 + x1) / 2 * k, oy = 980 - (y0 + y1) / 2 * k;
  const P = Object.fromEntries(Object.entries(xy).map(([n, [x, y, m]]) => [n, [ox + x * k, oy + y * k, m]]));
  const r = rnd(nom.length * 7919 + nom.charCodeAt(0));
  let fond = '';
  for (let i = 0; i < 420; i++) fond += `<circle cx="${r() * 1080}" cy="${r() * 1350}" r="${(r() * 1.6 + 0.3).toFixed(2)}" fill="#fff" opacity="${(r() * 0.6 + 0.15).toFixed(2)}"/>`;
  let lignes = '';
  for (const l of c.l) { const n = l.split('-'); for (let i = 0; i < n.length - 1; i++) { const [a, b] = [P[n[i]], P[n[i + 1]]]; lignes += `<line x1="${a[0]}" y1="${a[1]}" x2="${b[0]}" y2="${b[1]}"/>`; } }
  let etoiles = '';
  for (const [x, y, m] of Object.values(P)) { const rr = Math.max(8, 20 - m * 2.8); etoiles += `<circle cx="${x}" cy="${y}" r="${rr * 3}" fill="url(#halo)"/><circle cx="${x}" cy="${y}" r="${rr}" fill="#fff"/>`; }
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1350"><defs>
<radialGradient id="bg" cx="50%" cy="70%" r="80%"><stop offset="0" stop-color="#1a2340"/><stop offset="1" stop-color="#05070d"/></radialGradient>
<radialGradient id="halo"><stop offset="0" stop-color="#F5E3B8" stop-opacity=".8"/><stop offset="1" stop-color="#E8A33D" stop-opacity="0"/></radialGradient></defs>
<rect width="1080" height="1350" fill="url(#bg)"/>${fond}<g stroke="#E8A33D" stroke-width="7" stroke-linecap="round">${lignes}</g>${etoiles}</svg>`;
}
(async () => {
  const b = await chromium.launch();
  const page = await b.newPage({ viewport: { width: 1080, height: 1350 } });
  for (const [nom, c] of Object.entries(C)) {
    await page.setContent(`<html><body style="margin:0">${svg(nom, c)}</body></html>`);
    await page.screenshot({ path: path.join(path.dirname(__dirname), 'medias', 'candidats', 'constellations', nom + '.jpg'), type: 'jpeg', quality: 90 });
  }
  await b.close();
  console.log(Object.keys(C).length + ' constellations');
})();
