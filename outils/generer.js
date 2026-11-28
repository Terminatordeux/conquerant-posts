// Génère les slides PNG (1080x1350) et la légende d'un post à partir de contenu/post-NN.json.
// Usage : node outils/generer.js 2            -> posts/post-02/
//         node outils/generer.js 2 3 4         -> plusieurs posts
// Nécessite Playwright (require('playwright')) et Chromium.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const RACINE = path.dirname(__dirname);
const POLICE = fs.readFileSync(path.join(__dirname, 'montserrat.woff2')).toString('base64');
const HANDLE = '@conquerant.mindset';

const CTA = {
  GO: "COMMENTE <span class=a>GO</span><br>SI TU COMMENCES<br>AUJOURD'HUI.",
  IA: "COMMENTE <span class=a>IA</span><br>SI TU VEUX<br>LA SUITE.",
  'DÉCLIC': "COMMENTE <span class=a>DÉCLIC</span><br>SI TU EN AVAIS<br>BESOIN AUJOURD'HUI.",
  AMOUR: "ENVOIE-LE À<br><span class=a>LA PERSONNE</span><br>À QUI TU PENSES.",
  FUN: "ENVOIE-LE À<br><span class=a>TA TEAM</span><br>DE SORTIE.",
};

const SOUS = {
  AMOUR: "Écris <span class=a>AMOUR</span> si tu y crois encore.<br>Enregistre-le pour le relire.",
  FUN: "Écris <span class=a>FUN</span> si tu sors ce week-end.<br>Enregistre-le pour ta prochaine soirée.",
};

const CSS = `@font-face{font-family:M;src:url(data:font/woff2;base64,${POLICE}) format('woff2');font-weight:100 900}
*{margin:0;box-sizing:border-box}
body{width:1080px;height:1350px;background:#0B0B0B;font-family:M;color:#F5F5F0;position:relative;overflow:hidden}
.pg{position:absolute;top:80px;right:90px;font-size:30px;font-weight:500;color:#9A9A9A}
.h{position:absolute;bottom:80px;left:90px;font-size:32px;font-weight:500;color:#9A9A9A}
.ar{position:absolute;bottom:72px;right:90px;font-size:48px;color:#E8A33D}
.a{color:#E8A33D}
.wrap{position:absolute;left:90px;right:90px;top:0;bottom:0;display:flex;flex-direction:column;justify-content:center}
.top{justify-content:flex-start;padding-top:250px}
.hook{font-weight:800;font-size:104px;line-height:1.08;text-transform:uppercase;letter-spacing:-1px}
.num{font-weight:800;font-size:170px;color:#E8A33D;line-height:1;margin-bottom:60px}
.t{font-weight:800;font-size:76px;line-height:1.12;margin-bottom:50px;text-transform:uppercase}
.d{font-weight:500;font-size:42px;line-height:1.5;color:#9A9A9A}
.big{font-weight:800;font-size:90px;line-height:1.12;margin-bottom:56px;text-transform:uppercase}
.recit{font-weight:600;font-size:58px;line-height:1.35}
.citation{font-weight:800;font-size:86px;line-height:1.18;text-align:left}
.sign{margin-top:70px;font-weight:500;font-size:36px;color:#9A9A9A}
body.photo{background-size:cover;background-position:center}
body.photo .voile{position:absolute;inset:0;background:linear-gradient(180deg,rgba(11,11,11,.55) 0%,rgba(11,11,11,.70) 50%,rgba(11,11,11,.88) 100%)}
body.photo .d,body.photo .sign,body.photo .h,body.photo .pg{color:#D6D6D6}
body.photo .hook,body.photo .big,body.photo .citation,body.photo .recit,body.photo .t{text-shadow:0 4px 28px rgba(0,0,0,.65)}`;

const fine = t => (t || '').replace(/ ([?!:;»])/g, '&nbsp;$1').replace(/« /g, '«&nbsp;');

function corps(s0, motCle) {
  const s = Object.fromEntries(Object.entries(s0).map(([k, v]) => [k, typeof v === 'string' && k !== 'type' && k !== 'photo' ? fine(v) : v]));
  switch (s.type) {
    case 'accroche': return `<div class=wrap><div class=hook>${s.html}</div></div>`;
    case 'point': return `<div class="wrap top"><div class=num>${s.n}</div><div class=t>${s.titre}</div><div class=d>${s.texte || ''}</div></div>`;
    case 'recit': return `<div class=wrap><div class=recit>${s.html}</div></div>`;
    case 'resume': return `<div class=wrap><div class=big>${s.html}</div>${s.texte ? `<div class=d>${s.texte}</div>` : ''}</div>`;
    case 'citation': return `<div class=wrap><div class=citation>${s.html}</div><div class=sign>— ${HANDLE}</div></div>`;
    case 'cta': return `<div class=wrap><div class=big>${s.html || CTA[motCle]}</div><div class=d>${SOUS[motCle] || "Enregistre ce post pour le relire.<br>Partage à quelqu'un qui en a besoin."}<br>Abonne-toi : <span class=a>${HANDLE}</span></div></div>`;
    default: throw new Error('type de slide inconnu : ' + s.type);
  }
}

async function generer(page, num) {
  // Un numéro (2) -> post-02 ; un nom (ce-soir-1) -> dossier hors numérotation.
  const estNum = /^\d+$/.test(String(num));
  const nn = estNum ? String(num).padStart(2, '0') : String(num);
  const nom = estNum ? `post-${nn}` : nn;
  const prefixe = estNum ? `post${nn}` : nn;
  const src = path.join(RACINE, 'contenu', `${nom}.json`);
  const c = JSON.parse(fs.readFileSync(src, 'utf8'));
  const dossier = path.join(RACINE, 'posts', nom);
  fs.mkdirSync(dossier, { recursive: true });
  for (const f of fs.readdirSync(dossier)) if (/slide\d+\.(png|jpe?g)$/i.test(f)) fs.unlinkSync(path.join(dossier, f));
  const total = c.slides.length;
  if (total < 2 || total > 10) throw new Error(`${nom} : il faut 2 à 10 slides`);
  for (let i = 0; i < total; i++) {
    const s = c.slides[i];
    const pied = s.type === 'cta' ? '' : `<div class=h>${HANDLE}</div><div class=ar>→</div>`;
    // slide.photo = "nom-court/N" -> medias/candidats/nom-court/N.jpg en fond assombri (photos CC0 / domaine public).
    const fond = s.photo ? fs.readFileSync(path.join(RACINE, 'medias', 'candidats', s.photo + '.jpg')).toString('base64') : null;
    // Les constellations dessinées gardent un voile léger pour rester visibles.
    const voile = s.photo && s.photo.startsWith('constellations/') ? '<div class=voile style="background:rgba(11,11,11,.2)"></div>' : '<div class=voile></div>';
    const ouvre = fond ? `<body class=photo style="background-image:url(data:image/jpeg;base64,${fond})">${voile}` : '<body>';
    await page.setContent(`<html><head><style>${CSS}</style></head>${ouvre}<div class=pg>${i + 1}/${total}</div>${corps(s, c.mot_cle)}${pied}</body></html>`);
    await page.evaluate(() => document.fonts.ready);
    if (fond) await page.waitForTimeout(150);
    const deborde = await page.evaluate(() => [...document.querySelectorAll('.wrap')].some(w => w.scrollHeight > w.clientHeight + 2));
    if (deborde) throw new Error(`${nom} slide ${i + 1} : le texte déborde, raccourcis-le`);
    await page.screenshot({ path: path.join(dossier, `${prefixe}-slide${i + 1}.png`) });
  }
  // Visuel story 1080x1920 (story.png) : le 1er visuel du carrousel au centre, sur un fond flouté.
  const s1 = fs.readFileSync(path.join(dossier, `${prefixe}-slide1.png`)).toString('base64');
  await page.setViewportSize({ width: 1080, height: 1920 });
  await page.setContent(`<html><head><style>@font-face{font-family:M;src:url(data:font/woff2;base64,${POLICE}) format('woff2');font-weight:100 900}
*{margin:0}body{width:1080px;height:1920px;background:#0B0B0B;overflow:hidden;position:relative;font-family:M}
.fond{position:absolute;inset:-60px;background:url(data:image/png;base64,${s1}) center/cover;filter:blur(40px) brightness(.45)}
.carte{position:absolute;left:90px;top:330px;width:900px;height:1125px;border-radius:28px;box-shadow:0 20px 60px rgba(0,0,0,.6);background:url(data:image/png;base64,${s1}) center/cover}
.haut{position:absolute;top:210px;left:0;right:0;text-align:center;color:#E8A33D;font-weight:800;font-size:44px;letter-spacing:4px}
.bas{position:absolute;top:1520px;left:0;right:0;text-align:center;color:#F5F5F0;font-weight:600;font-size:40px;line-height:1.5}
.bas span{color:#E8A33D}</style></head><body><div class=fond></div><div class=haut>NOUVEAU POST</div><div class=carte></div>
<div class=bas>Va lire la suite sur le profil<br><span>${HANDLE}</span></div></body></html>`);
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(200);
  await page.screenshot({ path: path.join(dossier, 'story.png') });
  await page.setViewportSize({ width: 1080, height: 1350 });
  const md = `# ${estNum ? 'Post ' + num : nom} — ${c.date}\n\nFormat : ${c.format} (${total} visuels). Angle : ${c.angle}. Mot-clé : ${c.mot_cle}.\n\n## Légende\n\n${c.legende.trim()}\n\n.\n.\n${c.hashtags.trim()}\n`;
  fs.writeFileSync(path.join(dossier, 'legende-et-hashtags.md'), md);
  console.log(`${nom} : ${total} slides générées`);
}

(async () => {
  const nums = process.argv.slice(2);
  if (!nums.length) { console.error('Usage : node outils/generer.js <numéro> [...]'); process.exit(1); }
  const b = await chromium.launch();
  const page = await b.newPage({ viewport: { width: 1080, height: 1350 } });
  try { for (const n of nums) await generer(page, n); } finally { await b.close(); }
})().catch(e => { console.error(e.message); process.exit(1); });
