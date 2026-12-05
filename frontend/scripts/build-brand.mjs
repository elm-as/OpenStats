// Génère les images de marque à partir d'un seul dessin : icône Windows,
// favicon, images de l'installateur Inno Setup.
// Usage : node scripts/build-brand.mjs  (depuis frontend/)
import { chromium } from 'playwright';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const FRONT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const ROOT = resolve(FRONT, '..');
// Une page chargée en mémoire ne peut pas lire de fichier local : polices intégrées.
const font = name => `data:font/woff2;base64,${readFileSync(resolve(FRONT, 'src/assets/fonts', name)).toString('base64')}`;

const INK = '#171b2b';
const PAPER = '#f4f1ea';
const BLUE = '#8ea3ff';

// Le trait s'épaissit aux petites tailles pour rester lisible à 16 px.
function mark(size) {
  const s = size <= 24 ? 1.9 : size <= 48 ? 1.4 : 1;
  return `<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
  <rect width="64" height="64" rx="14" fill="${INK}"/>
  <rect x="0.75" y="0.75" width="62.5" height="62.5" rx="13.25" fill="none" stroke="#fff" stroke-opacity="0.14" stroke-width="1.5"/>
  <path d="M12 44c9 0 11-24 20-24s11 18 20 18" fill="none" stroke="${PAPER}" stroke-width="${5 * s}" stroke-linecap="round"/>
  <circle cx="52" cy="38" r="${(5.5 * Math.sqrt(s)).toFixed(2)}" fill="${BLUE}"/>
</svg>`;
}

const page = body => `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:Plex;font-weight:400;src:url(${font('ibm-plex-sans-latin-400-normal.woff2')})}
@font-face{font-family:Plex;font-weight:600;src:url(${font('ibm-plex-sans-latin-600-normal.woff2')})}
@font-face{font-family:Plex;font-weight:400;src:url(${font('ibm-plex-sans-latin-ext-400-normal.woff2')});unicode-range:U+0100-024F}
html,body{margin:0;background:transparent}svg{display:block;width:100%;height:100%}
</style></head><body>${body}</body></html>`;

// Panneau gauche de l'assistant : la marque, une phrase, une échelle de mesure.
const wizardPanel = page(`<div style="width:164px;height:314px;background:${INK};color:${PAPER};font-family:Plex;position:relative;overflow:hidden">
  <div style="position:absolute;left:22px;top:28px;width:44px;height:44px">${mark(64)}</div>
  <div style="position:absolute;left:22px;top:90px;font-size:21px;font-weight:600;letter-spacing:-0.01em">OpenStats</div>
  <div style="position:absolute;left:22px;top:120px;width:122px;font-size:11.5px;line-height:1.45;color:#a9afc4">Des données au rapport, sur votre poste.</div>
  <svg viewBox="0 0 164 110" style="position:absolute;left:0;bottom:0;width:164px;height:110px">
    <path d="M-4 84c40 0 46-52 74-52s38 40 98 44" fill="none" stroke="${BLUE}" stroke-opacity="0.55" stroke-width="2"/>
    <path d="M-4 84c40 0 46-52 74-52s38 40 98 44V110H-4Z" fill="${BLUE}" fill-opacity="0.07"/>
    <g stroke="#fff" stroke-opacity="0.22">${Array.from({ length: 17 }, (_, i) => `<line x1="${10 + i * 9}" x2="${10 + i * 9}" y1="96" y2="${i % 4 === 0 ? 88 : 92}"/>`).join('')}</g>
    <line x1="0" x2="164" y1="96.5" y2="96.5" stroke="#fff" stroke-opacity="0.22"/>
    <circle cx="70" cy="32" r="3.5" fill="${BLUE}"/>
  </svg>
</div>`);

const iconPage = size => page(`<div style="width:${size}px;height:${size}px">${mark(size)}</div>`);
const smallPage = page(`<div style="width:55px;height:55px;display:grid;place-items:center"><div style="width:44px;height:44px">${mark(64)}</div></div>`);

/** Assemble un .ico à partir d'images PNG (format accepté depuis Windows Vista). */
function ico(pngs) {
  const head = Buffer.alloc(6 + 16 * pngs.length);
  head.writeUInt16LE(0, 0);
  head.writeUInt16LE(1, 2);
  head.writeUInt16LE(pngs.length, 4);
  let offset = head.length;
  pngs.forEach(({ size, data }, i) => {
    const e = 6 + 16 * i;
    head.writeUInt8(size >= 256 ? 0 : size, e);
    head.writeUInt8(size >= 256 ? 0 : size, e + 1);
    head.writeUInt16LE(1, e + 4);
    head.writeUInt16LE(32, e + 6);
    head.writeUInt32LE(data.length, e + 8);
    head.writeUInt32LE(offset, e + 12);
    offset += data.length;
  });
  return Buffer.concat([head, ...pngs.map(p => p.data)]);
}

const browser = await chromium.launch({ channel: 'chrome' });
async function shoot(html, width, height, scale = 1) {
  const tab = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: scale });
  await tab.setContent(html, { waitUntil: 'load' });
  await tab.evaluate(() => document.fonts.ready);
  const data = await tab.screenshot({ omitBackground: true, clip: { x: 0, y: 0, width, height } });
  await tab.close();
  return data;
}

const sizes = [16, 20, 24, 32, 40, 48, 64, 96, 128, 256];
const icons = [];
for (const size of sizes) icons.push({ size, data: await shoot(iconPage(size), size, size) });
const icon = ico(icons);
writeFileSync(resolve(FRONT, 'electron/icon.ico'), icon);
writeFileSync(resolve(FRONT, 'build/icon.ico'), icon);
writeFileSync(resolve(FRONT, 'electron/icon.png'), await shoot(iconPage(512), 512, 512));
writeFileSync(resolve(FRONT, 'src/assets/logoOS.png'), await shoot(iconPage(128), 128, 128));
writeFileSync(resolve(FRONT, 'src/assets/mark.svg'), mark(64));

const out = resolve(ROOT, 'installer');
mkdirSync(out, { recursive: true });
for (const [scale, tag] of [[1, '100'], [1.5, '150'], [2, '200']]) {
  writeFileSync(resolve(out, `wizard-${tag}.png`), await shoot(wizardPanel, 164, 314, scale));
  writeFileSync(resolve(out, `small-${tag}.png`), await shoot(smallPage, 55, 55, scale));
}
await browser.close();
console.log(`Icône : ${sizes.join(', ')} px · installateur : ${out}`);
