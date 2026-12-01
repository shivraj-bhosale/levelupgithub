// Demo generator: two themed, animated README banners as pure SVG.
// Output works inside a GitHub README (no scripts, no external refs, system fonts only).
const fs = require('fs');
const path = require('path');
const OUT = __dirname;

// Seeded random so output is stable between runs
let seed = 42;
const rnd = () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;
const ri = (a, b) => Math.floor(a + rnd() * (b - a + 1));

/* ------------------------------------------------------------------ */
/* 1. SYNTHWAVE banner                                                 */
/* ------------------------------------------------------------------ */
function synthwave() {
  const W = 1200, H = 400, HZ = 262; // horizon
  const cx = 600;

  // perspective grid: vertical lines from vanishing point
  let vlines = '';
  for (let i = -14; i <= 14; i++) {
    vlines += `<line x1="${cx + i * 10}" y1="${HZ}" x2="${cx + i * 170}" y2="${H}"/>`;
  }
  // horizontal lines that slide toward viewer (ease-in fakes perspective)
  let hlines = '';
  const N = 8, DUR = 3.2;
  for (let i = 0; i < N; i++) {
    hlines += `<line class="hl" x1="0" y1="${HZ}" x2="${W}" y2="${HZ}" style="animation-delay:-${((DUR / N) * i).toFixed(2)}s"/>`;
  }

  // sun stripes mask (gaps grow toward bottom)
  let stripes = '';
  let y = 215, h = 3;
  while (y < 330) { stripes += `<rect x="0" y="${y}" width="${W}" height="${h}" fill="#000"/>`; y += 14; h += 1.6; }

  // stars
  let stars = '';
  for (let i = 0; i < 70; i++) {
    const r = rnd() < 0.15 ? 1.8 : 1;
    stars += `<circle cx="${ri(0, W)}" cy="${ri(0, 210)}" r="${r}" class="tw" style="animation-delay:-${(rnd() * 4).toFixed(2)}s;animation-duration:${(2 + rnd() * 3).toFixed(2)}s"/>`;
  }

  // mountains
  const mtn = (pts, fill, stroke) =>
    `<polygon points="${pts}" fill="${fill}" stroke="${stroke}" stroke-width="2" stroke-linejoin="round"/>`;

  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="Synthwave banner: Hello, I'm Alex — Java Developer">
<style>
  .hl{stroke:#ff3df2;stroke-width:2;animation:slide ${DUR}s linear infinite}
  @keyframes slide{0%{transform:translateY(0);opacity:0}15%{opacity:.9}100%{transform:translateY(${H - HZ}px);opacity:1}}
  .hl{animation-timing-function:cubic-bezier(.55,0,1,.45)}
  .tw{fill:#fff;animation:tw 3s ease-in-out infinite}
  @keyframes tw{0%,100%{opacity:.15}50%{opacity:1}}
  .title{animation:flick 6s infinite}
  @keyframes flick{0%,18%,22%,25%,53%,57%,100%{opacity:1}20%,24%,55%{opacity:.55}}
  .sun{animation:pulse 5s ease-in-out infinite;transform-origin:600px 240px}
  @keyframes pulse{0%,100%{transform:scale(1)}50%{transform:scale(1.03)}}
  .tag{animation:hue 8s linear infinite}
  @keyframes hue{0%,100%{fill:#7df9ff}50%{fill:#ff8bf5}}
</style>
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#0d0221"/><stop offset=".55" stop-color="#2a0b4f"/><stop offset="1" stop-color="#8c1e7a"/>
  </linearGradient>
  <linearGradient id="sunG" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#ffe66d"/><stop offset=".5" stop-color="#ff8a3d"/><stop offset="1" stop-color="#ff2e93"/>
  </linearGradient>
  <linearGradient id="floor" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#1a0433"/><stop offset="1" stop-color="#05010d"/>
  </linearGradient>
  <mask id="sunMask"><rect width="${W}" height="${H}" fill="#fff"/>${stripes}</mask>
  <clipPath id="aboveHz"><rect width="${W}" height="${HZ}"/></clipPath>
  <clipPath id="belowHz"><rect y="${HZ}" width="${W}" height="${H - HZ}"/></clipPath>
  <filter id="neon" x="-20%" y="-50%" width="140%" height="200%">
    <feGaussianBlur in="SourceGraphic" stdDeviation="6" result="b1"/>
    <feGaussianBlur in="SourceGraphic" stdDeviation="2" result="b2"/>
    <feMerge><feMergeNode in="b1"/><feMergeNode in="b2"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <filter id="soft"><feGaussianBlur stdDeviation="18"/></filter>
</defs>

<rect width="${W}" height="${H}" fill="url(#sky)"/>
${stars}

<g clip-path="url(#aboveHz)">
  <circle cx="600" cy="240" r="125" fill="#ff2e93" opacity=".45" filter="url(#soft)"/>
  <circle class="sun" cx="600" cy="240" r="110" fill="url(#sunG)" mask="url(#sunMask)"/>
  ${mtn(`0,${HZ} 70,200 150,232 240,170 330,226 410,196 470,${HZ}`, '#160530', '#ff3df2')}
  ${mtn(`730,${HZ} 800,205 870,230 960,160 1050,215 1120,185 1200,220 1200,${HZ}`, '#160530', '#ff3df2')}
</g>

<rect y="${HZ}" width="${W}" height="${H - HZ}" fill="url(#floor)"/>
<g clip-path="url(#belowHz)" stroke="#ff3df2" stroke-width="1.6" opacity=".85">${vlines}</g>
<g clip-path="url(#belowHz)">${hlines}</g>
<line x1="0" y1="${HZ}" x2="${W}" y2="${HZ}" stroke="#ff9ef7" stroke-width="2.5" filter="url(#neon)"/>

<g class="title" filter="url(#neon)" text-anchor="middle">
  <text x="600" y="92" font-family="'Trebuchet MS',Verdana,Arial,sans-serif" font-size="68" font-weight="900" letter-spacing="6" fill="#fff" stroke="#ff3df2" stroke-width="1.5">HELLO, I'M ALEX</text>
</g>
<text x="600" y="140" text-anchor="middle" font-family="'Brush Script MT','Segoe Script',cursive" font-size="40" fill="#ff8bf5" filter="url(#neon)">Java Developer</text>

<rect x="300" y="352" width="600" height="34" rx="6" fill="#0d0221" opacity=".75"/>
<text class="tag" x="600" y="375" text-anchor="middle" font-family="Consolas,'Courier New',monospace" font-size="17" letter-spacing="4" fill="#7df9ff">SPRING BOOT · DATA STRUCTURES · CLOUD</text>
</svg>`;
}

/* ------------------------------------------------------------------ */
/* 2. PIXEL-ART night city banner                                      */
/* ------------------------------------------------------------------ */
const FONT = {
  A: ['.###.', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'],
  D: ['####.', '#...#', '#...#', '#...#', '#...#', '#...#', '####.'],
  E: ['#####', '#....', '#....', '####.', '#....', '#....', '#####'],
  H: ['#...#', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'],
  I: ['#####', '..#..', '..#..', '..#..', '..#..', '..#..', '#####'],
  L: ['#....', '#....', '#....', '#....', '#....', '#....', '#####'],
  M: ['#...#', '##.##', '#.#.#', '#.#.#', '#...#', '#...#', '#...#'],
  O: ['.###.', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.'],
  R: ['####.', '#...#', '#...#', '####.', '#.#..', '#..#.', '#...#'],
  W: ['#...#', '#...#', '#...#', '#.#.#', '#.#.#', '##.##', '#...#'],
  X: ['#...#', '#...#', '.#.#.', '..#..', '.#.#.', '#...#', '#...#'],
  ',': ['.....', '.....', '.....', '.....', '.##..', '..#..', '.#...'],
  "'": ['..#..', '..#..', '.#...', '.....', '.....', '.....', '.....'],
  '!': ['..#..', '..#..', '..#..', '..#..', '..#..', '.....', '..#..'],
};
// returns {d, width} — one path for all pixels of a string
function pixelText(str, x0, y0, px) {
  let d = '', x = x0;
  for (const ch of str) {
    if (ch === ' ') { x += px * 4; continue; }
    const g = FONT[ch];
    g.forEach((row, ry) => [...row].forEach((c, rx) => {
      if (c === '#') d += `M${x + rx * px} ${y0 + ry * px}h${px}v${px}h-${px}z`;
    }));
    x += px * 6;
  }
  return { d, width: x - x0 - px };
}

// sprite: rows of chars -> rects, palette maps char->color
function sprite(rows, pal, x0, y0, px) {
  let out = '';
  rows.forEach((row, ry) => [...row].forEach((c, rx) => {
    if (pal[c]) out += `<rect x="${x0 + rx * px}" y="${y0 + ry * px}" width="${px}" height="${px}" fill="${pal[c]}"/>`;
  }));
  return out;
}

function pixelCity() {
  const W = 1200, H = 400, P = 4; // P = base pixel size

  // banded sky (pixel-art style, no smooth gradient)
  const bands = ['#06111f', '#08172a', '#0a1d34', '#0c243f', '#0f2c4a', '#123656', '#164163', '#1a4d70'];
  let sky = '';
  bands.forEach((c, i) => { sky += `<rect y="${i * 34}" width="${W}" height="${i === bands.length - 1 ? H : 34}" fill="${c}"/>`; });

  // stars: small squares + a few plus-shaped sparkles
  let stars = '';
  for (let i = 0; i < 60; i++) {
    const x = ri(0, W / P) * P, y = ri(0, 170 / P) * P;
    stars += `<rect class="tw" x="${x}" y="${y}" width="${P}" height="${P}" fill="#cfe9ff" style="animation-delay:-${(rnd() * 4).toFixed(2)}s"/>`;
  }
  const plus = (x, y, d) => `<g class="tw2" style="animation-delay:-${d}s" fill="#fff"><rect x="${x}" y="${y - 8}" width="4" height="20"/><rect x="${x - 8}" y="${y}" width="20" height="4"/><rect x="${x - 4}" y="${y - 4}" width="12" height="12" opacity=".6"/></g>`;
  stars += plus(160, 40, 0) + plus(540, 70, 1.3) + plus(900, 30, 2.1) + plus(1120, 110, 0.7) + plus(380, 130, 2.8);

  // moon (pixel circle)
  let moon = '';
  const mx = 1040, my = 60, mr = 26;
  for (let y = -mr; y < mr; y += P) for (let x = -mr; x < mr; x += P) {
    if (x * x + y * y < mr * mr) {
      const shade = (x + 10) * (x + 10) + (y - 6) * (y - 6) < 120 ? '#d9d2b5' : '#f4eccc';
      moon += `<rect x="${mx + x}" y="${my + y}" width="${P}" height="${P}" fill="${shade}"/>`;
    }
  }

  // far skyline
  let far = '';
  for (let x = 0; x < W;) {
    const w = ri(6, 14) * P, h = ri(20, 45) * P;
    far += `<rect x="${x}" y="${250 - h}" width="${w}" height="${h + 10}" fill="#173a58"/>`;
    if (rnd() < 0.3) far += `<rect x="${x + Math.floor(w / 2 / P) * P}" y="${250 - h - 6 * P}" width="${P}" height="${6 * P}" fill="#173a58"/><rect class="blink" x="${x + Math.floor(w / 2 / P) * P}" y="${250 - h - 7 * P}" width="${P}" height="${P}" fill="#ff5a5a"/>`;
    x += w + ri(0, 2) * P;
  }

  // near buildings with lit windows (some flicker)
  let near = '';
  for (let x = -P * 4; x < W;) {
    const w = ri(14, 26) * P, h = ri(22, 52) * P, top = 280 - h;
    near += `<rect x="${x}" y="${top}" width="${w}" height="${h + 20}" fill="#0c2236"/>`;
    near += `<rect x="${x}" y="${top}" width="${w}" height="${P}" fill="#1f4a6e"/>`;
    for (let wy = top + 3 * P; wy < 270; wy += 4 * P) {
      for (let wx = x + 2 * P; wx < x + w - 2 * P; wx += 3 * P) {
        const r = rnd();
        if (r < 0.32) {
          const col = rnd() < 0.8 ? '#ffd77a' : '#8fe3ff';
          const cls = rnd() < 0.08 ? ` class="flick" style="animation-delay:-${(rnd() * 7).toFixed(1)}s"` : '';
          near += `<rect${cls} x="${wx}" y="${wy}" width="${P * 2}" height="${P * 2}" fill="${col}"/>`;
        }
      }
    }
    x += w + ri(1, 3) * P;
  }

  // distant bridge with a car light travelling across
  const bridge = `<rect y="286" width="${W}" height="${P * 2}" fill="#0a1a2b"/>` +
    Array.from({ length: 16 }, (_, i) => `<rect x="${i * 80}" y="276" width="${P}" height="${P * 3}" fill="#0a1a2b"/>`).join('') +
    `<rect class="car" x="-20" y="282" width="${P * 3}" height="${P}" fill="#fff6c2"/><rect class="car2" x="-20" y="282" width="${P * 3}" height="${P}" fill="#ff6b6b"/>`;

  // water reflection strip
  let water = `<rect y="294" width="${W}" height="40" fill="#0b2033"/>`;
  for (let i = 0; i < 40; i++) {
    water += `<rect class="ripple" x="${ri(0, W / P) * P}" y="${ri(296, 330)}" width="${ri(3, 10) * P}" height="${P}" fill="${rnd() < 0.7 ? '#ffd77a' : '#8fe3ff'}" opacity=".35" style="animation-delay:-${(rnd() * 3).toFixed(1)}s"/>`;
  }

  // railing in foreground
  let rail = `<rect y="330" width="${W}" height="${H - 330}" fill="#07121d"/>`;
  rail += `<rect y="318" width="${W}" height="${P * 3}" fill="#152b40"/><rect y="318" width="${W}" height="${P}" fill="#24476a"/>`;
  for (let x = 0; x < W; x += 28) rail += `<rect x="${x}" y="330" width="${P * 2}" height="40" fill="#10233a"/>`;
  rail += `<rect y="370" width="${W}" height="${H - 370}" fill="#050c14"/>`;

  // street lamp with glow
  const lx = 120;
  let lamp = `<rect x="${lx - P}" y="116" width="${P * 4}" height="254" fill="#02070d"/>` +
    `<rect x="${lx}" y="120" width="${P * 2}" height="250" fill="#2b4c6b"/>` +
    `<rect x="${lx}" y="116" width="${P * 10}" height="${P * 2}" fill="#2b4c6b"/>` +
    `<rect x="${lx + P * 7}" y="124" width="${P * 6}" height="${P * 2}" fill="#2b4c6b"/>` +
    `<rect x="${lx - P * 2}" y="360" width="${P * 6}" height="${P * 3}" fill="#2b4c6b"/>` +
    `<rect x="${lx + P * 8}" y="132" width="${P * 4}" height="${P * 2}" fill="#fff6c2"/>`;
  let glow = '';
  [60, 44, 30, 18].forEach((r, i) => {
    glow += `<rect x="${lx + P * 10 - r}" y="${134 - r}" width="${r * 2}" height="${r * 2}" fill="#ffe9a3" opacity="${0.05 + i * 0.05}"/>`;
  });
  lamp += `<g class="lampglow">${glow}</g>`;

  // characters (seen from behind, leaning on the railing)
  const man = [
    '...kkkk...',
    '...kkkk...',
    '.kkkkkkkk.',
    '...hhhh...',
    '...hssh...',
    '..cccccc..',
    '.cccccccc.',
    '.ccdccdcc.',
    '.ccdccdcc.',
    'cccdccdccc',
    'cc.dccd.cc',
    'cc.dccd.cc',
    'ss.dccd.ss',
    '...dccd...',
    '...cccc...',
    '...cccc...',
    '...cc.cc..',
    '...pp.pp..',
    '...pp.pp..',
    '...pp.pp..',
    '..bbb.bbb.',
  ];
  const manPal = { k: '#1b1410', h: '#2a1a12', s: '#c98d6a', c: '#5b3f2a', d: '#3d2a1c', p: '#1d2633', b: '#0d0d0d' };
  const dog = [
    '.e...e...',
    '.ee.ee...',
    '.bbbbb...',
    '.bbbbb...',
    '..bbb....',
    '.bbbbbb..',
    'bbbbbbbb.',
    'bbbbbbbbt',
    'bbbbbbbbt',
    'bbbbbbb.t',
    '.bb..bbtt',
  ];
  const dogPal = { e: '#5a4330', b: '#8a6a4a', t: '#7a5a3c' };
  const PX = 6;
  const chars = sprite(man, manPal, 300, 370 - man.length * PX, PX) +
    `<g class="tail">${sprite(dog, dogPal, 372, 370 - dog.length * PX, PX)}</g>`;

  // pixel-font title with warm glow
  const l1 = pixelText("HELLO WORLD,", 0, 0, 7);
  const l2 = pixelText("I'M ALEX!", 0, 0, 7);
  const tx = 560;
  const title = `<rect x="${tx - 30}" y="95" width="${l1.width + 60}" height="170" fill="#06111f" opacity=".75" filter="url(#haze)"/>
  <g filter="url(#glow)" fill="#ffe08a">
    <path transform="translate(${tx} 120)" d="${l1.d}"/>
    <path transform="translate(${tx + 56} 190)" d="${l2.d}"/>
  </g>
  <rect class="cursor" x="${tx + 56 + l2.width + 14}" y="190" width="21" height="49" fill="#ffe08a" filter="url(#glow)"/>`;

  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" shape-rendering="crispEdges" role="img" aria-label="Pixel-art night city banner: Hello world, I'm Alex">
<style>
  .tw{animation:tw 3s steps(2) infinite}
  @keyframes tw{0%,100%{opacity:.25}50%{opacity:1}}
  .tw2{animation:tw2 2.4s steps(3) infinite}
  @keyframes tw2{0%,100%{opacity:.3}50%{opacity:1}}
  .blink{animation:blink 1.6s steps(1) infinite}
  @keyframes blink{50%{opacity:0}}
  .flick{animation:fl 7s steps(1) infinite}
  @keyframes fl{0%,40%{opacity:1}41%,60%{opacity:0}61%{opacity:1}}
  .car{animation:car 9s linear infinite}
  .car2{animation:car 9s linear infinite;animation-delay:-4.5s}
  @keyframes car{from{transform:translateX(0)}to{transform:translateX(1240px)}}
  .ripple{animation:rp 3s steps(3) infinite}
  @keyframes rp{0%,100%{opacity:.15}50%{opacity:.5}}
  .lampglow{animation:lg 4s steps(2) infinite}
  @keyframes lg{0%,100%{opacity:1}50%{opacity:.75}}
  .cursor{animation:blink 1s steps(1) infinite}
  .tail{animation:wag .8s steps(1) infinite}
  @keyframes wag{50%{transform:translateY(-2px)}}
</style>
<defs>
  <filter id="haze" x="-20%" y="-30%" width="140%" height="160%"><feGaussianBlur stdDeviation="16"/></filter>
  <filter id="glow" x="-10%" y="-40%" width="120%" height="180%">
    <feGaussianBlur in="SourceGraphic" stdDeviation="7" result="b"/>
    <feColorMatrix in="b" type="matrix" values="1 0 0 0 0.2  0 .8 0 0 0.1  0 0 .3 0 0  0 0 0 1.4 0" result="g"/>
    <feMerge><feMergeNode in="g"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
</defs>
${sky}
${stars}
${moon}
${far}
${near}
${bridge}
${water}
${lamp}
${rail}
${chars}
${title}
</svg>`;
}

fs.writeFileSync(path.join(OUT, 'synthwave.svg'), synthwave());
fs.writeFileSync(path.join(OUT, 'pixel-city.svg'), pixelCity());

// preview page that mimics a GitHub README frame in dark mode
fs.writeFileSync(path.join(OUT, 'index.html'), `<!doctype html><html><head><meta charset="utf-8"><title>GitSkin demo banners</title>
<style>
body{background:#0d1117;color:#e6edf3;font-family:-apple-system,Segoe UI,Helvetica,Arial,sans-serif;margin:0;padding:24px}
.frame{max-width:860px;margin:0 auto 32px;border:1px solid #30363d;border-radius:6px;padding:16px 24px}
.path{font:12px Consolas,monospace;color:#8b949e;margin-bottom:12px}
img{width:100%;display:block;border-radius:6px}
h2{font-size:16px;color:#8b949e;font-weight:600;max-width:860px;margin:0 auto 8px}
</style></head><body>
<h2>Demo 1 — "synthwave neon" theme</h2>
<div class="frame"><div class="path">alex / README.md</div><img src="synthwave.svg" alt=""></div>
<h2>Demo 2 — "pixel-art night city" theme</h2>
<div class="frame"><div class="path">alex / README.md</div><img src="pixel-city.svg" alt=""></div>
</body></html>`);

for (const f of ['synthwave.svg', 'pixel-city.svg']) {
  console.log(f, (fs.statSync(path.join(OUT, f)).size / 1024).toFixed(1) + ' KB');
}
