// "Saiyan power-up" theme — demo asset generator.
// Every SVG: CSS keyframes only, no <script>, no external refs, system fonts.
const fs = require('fs');
const path = require('path');
const OUT = path.join(__dirname, 'out');
fs.mkdirSync(path.join(OUT, 'assets'), { recursive: true });

let seed = 7;
const rnd = () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;
const rr = (a, b) => a + rnd() * (b - a);
const f = (n) => n.toFixed(1);

const USER = { name: 'ALEX', role: 'Java Developer', skills: ['Java', 'Spring Boot', 'Docker', 'Kubernetes', 'PostgreSQL', 'React', 'AWS'] };
const C = { gi: '#FF7A00', blue: '#1E3A8A', gold: '#FFD700', aura: '#FFF3A0', beam: '#4FC3F7', ball: '#FFA726', star: '#D32F2F', navy: '#0B1026' };
const TITLE_FONT = `Impact,'Arial Black','Arial Narrow Bold',sans-serif`;

function star(cx, cy, R, fill) {
  const r = R * 0.45; let pts = [];
  for (let i = 0; i < 10; i++) {
    const a = -Math.PI / 2 + (i * Math.PI) / 5, rad = i % 2 ? r : R;
    pts.push(`${f(cx + rad * Math.cos(a))},${f(cy + rad * Math.sin(a))}`);
  }
  return `<polygon points="${pts.join(' ')}" fill="${fill}"/>`;
}

/* ================================================================ */
/* 1. HERO BANNER (dark + light)                                     */
/* ================================================================ */
function banner(mode) {
  const dark = mode === 'dark';
  const P = dark
    ? { sky: ['#03050f', '#0B1026', '#2a1450'], mesa: '#1b2045', ground: '#11152e', rock: '#262c58', edge: '#3d4690', body: '#07070f', sub: C.beam, line: '#ffffff' }
    : { sky: ['#ffe2b0', '#ffab5c', '#ff7a3d'], mesa: '#b5603a', ground: '#7a4a30', rock: '#8f5a3a', edge: '#4a2a18', body: '#1a0d08', sub: C.blue, line: '#ffffff' };
  const W = 1200, H = 400, FX = 260, FEET = 372;

  // speed lines radiating from fighter
  let speed = '';
  for (let i = 0; i < 28; i++) {
    const a = (i / 28) * Math.PI * 2 + rr(-0.05, 0.05);
    const x1 = FX + Math.cos(a) * 150, y1 = 220 + Math.sin(a) * 150;
    const x2 = FX + Math.cos(a) * 900, y2 = 220 + Math.sin(a) * 900;
    speed += `<line x1="${f(x1)}" y1="${f(y1)}" x2="${f(x2)}" y2="${f(y2)}" class="sp" style="animation-delay:-${f(rr(0, 1.2))}s"/>`;
  }

  // stars (dark) or big sun (light)
  let skyFx = '';
  if (dark) {
    for (let i = 0; i < 60; i++) skyFx += `<circle cx="${f(rr(0, W))}" cy="${f(rr(0, 230))}" r="${f(rr(0.6, 1.6))}" fill="#fff" class="tw" style="animation-delay:-${f(rr(0, 3))}s"/>`;
  } else {
    skyFx = `<circle cx="1010" cy="300" r="120" fill="#fff1c9" opacity=".55"/><circle cx="1010" cy="300" r="85" fill="#fff6dc" opacity=".8"/>`;
  }

  // storm clouds
  const cloud = (x, y, s, o) => `<g opacity="${o}" fill="${dark ? '#1a1f45' : '#ffd29a'}" transform="translate(${x} ${y}) scale(${s})"><ellipse cx="0" cy="0" rx="90" ry="22"/><ellipse cx="-40" cy="-10" rx="50" ry="24"/><ellipse cx="35" cy="-14" rx="55" ry="26"/></g>`;
  const clouds = `<g class="drift">${cloud(560, 60, 1.2, 0.8)}${cloud(900, 110, 0.9, 0.7)}${cloud(120, 50, 1, 0.6)}</g>`;

  // distant mesas + ground with jagged edge + craters
  const mesas = `<polygon fill="${P.mesa}" points="0,330 0,285 60,285 75,265 140,265 150,300 340,300 360,270 420,270 440,300 640,300 655,250 740,250 760,300 980,300 1000,275 1080,275 1095,300 1200,300 1200,330"/>`;
  let gpts = '0,400 0,330'; for (let x = 0; x <= W; x += 40) gpts += ` ${x},${f(330 + rr(-6, 6))}`; gpts += ' 1200,400';
  const ground = `<polygon fill="${P.ground}" stroke="${P.edge}" stroke-width="2" points="${gpts}"/>` +
    `<ellipse cx="${FX}" cy="${FEET + 4}" rx="120" ry="14" fill="#000" opacity=".45"/>` +
    `<ellipse cx="${FX}" cy="${FEET + 4}" rx="95" ry="10" fill="none" stroke="${P.edge}" stroke-width="3"/>` +
    `<ellipse cx="760" cy="360" rx="60" ry="8" fill="#000" opacity=".3"/><ellipse cx="1080" cy="385" rx="45" ry="6" fill="#000" opacity=".3"/>`;

  // floating rocks lifted by the power-up
  const rock = (x, y, s, d) => `<g class="float" style="animation-delay:-${d}s"><polygon transform="translate(${x} ${y}) scale(${s})" points="-18,-6 -6,-16 14,-12 20,2 8,14 -14,10" fill="${P.rock}" stroke="#000" stroke-width="3" stroke-linejoin="round"/></g>`;
  const rocks = rock(120, 250, 1, 0) + rock(400, 220, 0.8, 1.2) + rock(70, 140, 0.6, 2.1) + rock(450, 330, 0.7, 0.6) + rock(1150, 220, 0.9, 1.6);

  // aura: 3 flame layers flickering
  const flame = 'M170,385 C140,300 165,250 152,185 L180,215 C172,150 198,118 192,62 L222,108 C226,66 244,42 260,0 C276,42 294,66 298,108 L328,62 C322,118 348,150 340,215 L368,185 C355,250 380,300 350,385 Z';
  const aura = `<g class="aura a1"><path d="${flame}" fill="${C.gold}" opacity=".35"/></g>
  <g class="aura a2"><path d="${flame}" fill="${C.gold}" opacity=".55" transform="translate(${FX} ${FEET}) scale(.86 .9) translate(-${FX} -${FEET})"/></g>
  <g class="aura a3"><path d="${flame}" fill="${C.aura}" opacity=".75" transform="translate(${FX} ${FEET}) scale(.66 .78) translate(-${FX} -${FEET})"/></g>`;

  // rising energy particles
  let parts = '';
  for (let i = 0; i < 34; i++) {
    const x = rr(150, 370), s = rr(2, 5), big = rnd() < 0.3;
    parts += big
      ? `<polygon class="rise" style="animation-delay:-${f(rr(0, 3))}s;animation-duration:${f(rr(2, 3.5))}s" points="${f(x)},${FEET} ${f(x + 6)},${FEET - 4} ${f(x + 3)},${FEET + 4}" fill="${P.rock}"/>`
      : `<rect class="rise" style="animation-delay:-${f(rr(0, 3))}s;animation-duration:${f(rr(1.5, 3))}s" x="${f(x)}" y="${FEET}" width="${f(s)}" height="${f(s * 2.5)}" fill="${C.aura}"/>`;
  }

  // fighter silhouette (powering up, fists clenched)
  const body = `<g stroke="#000" stroke-width="4" stroke-linejoin="round" fill="${P.body}">
    <polygon points="238,280 220,340 212,${FEET} 246,${FEET} 254,322 260,292 266,322 274,${FEET} 308,${FEET} 300,340 282,280"/>
    <polygon points="205,186 188,200 176,262 196,268 212,212 238,276 282,276 308,212 324,268 344,262 332,200 315,186 272,180 248,180"/>
    <circle cx="187" cy="278" r="14"/><circle cx="333" cy="278" r="14"/>
    <rect x="236" y="268" width="48" height="12"/>
    <rect x="251" y="168" width="18" height="16"/>
    <path d="M234,150 C234,128 286,128 286,150 C286,172 272,178 260,178 C248,178 234,172 234,150 Z"/>
  </g>
  <g stroke="${C.gold}" stroke-width="2" fill="none" opacity=".75">
    <polyline points="205,186 188,200 176,262"/><polyline points="315,186 332,200 344,262"/>
    <polyline points="238,280 220,340 212,${FEET}"/><polyline points="282,280 300,340 308,${FEET}"/>
  </g>
  <g fill="${C.beam}" class="eyes"><polygon points="244,150 256,153 245,155"/><polygon points="276,150 264,153 275,155"/></g>`;
  const hair = `<path class="hair" filter="url(#glow)" stroke="#000" stroke-width="4" stroke-linejoin="round"
    d="M232,152 L210,112 L236,126 L222,74 L250,114 L262,46 L274,112 L302,72 L290,126 L316,110 L290,152 C286,134 236,134 232,152 Z"/>`;

  // crackling lightning
  const bolt = (pts, col, d) => `<polyline class="bolt" style="animation-delay:-${d}s" points="${pts}" fill="none" stroke="${col}" stroke-width="3" stroke-linejoin="miter" filter="url(#glow)"/>`;
  const bolts = bolt('190,120 205,150 192,160 210,195 198,205 214,232', C.aura, 0) +
    bolt('330,110 318,140 334,152 316,186 328,196 312,226', '#ffffff', 0.7) +
    bolt('225,300 210,318 226,326 206,350', C.beam, 1.3) +
    bolt('300,60 290,84 304,92 288,116', C.aura, 1.9);

  // title card
  const title = `<g transform="translate(470 0) skewX(-12)">
    <text class="ttl" x="40" y="170" font-family="${TITLE_FONT}" font-size="104" letter-spacing="2" fill="url(#goldG)" stroke="#1a0800" stroke-width="10" paint-order="stroke" stroke-linejoin="round" filter="url(#glowSoft)">HI, I'M ${USER.name}</text>
    <text x="44" y="228" font-family="'Arial Black',Arial,sans-serif" font-size="34" fill="${P.sub}" stroke="${dark ? '#000' : '#fff3e0'}" stroke-width="6" paint-order="stroke">${USER.role.toUpperCase()}</text>
    <text x="46" y="270" font-family="'Arial Black',Arial,sans-serif" font-size="19" letter-spacing="3" fill="${dark ? C.gi : '#7a1f00'}" stroke="${dark ? '#000' : '#fff3e0'}" stroke-width="4" paint-order="stroke">POWER LEVEL: OVER 9000 COMMITS</text>
  </g>`;

  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="Anime power-up banner: Hi, I'm ${USER.name}, ${USER.role}">
<style>
  .sp{stroke:${P.line};stroke-width:2;stroke-dasharray:40 260;opacity:${dark ? 0.1 : 0.22};animation:sp 1.2s linear infinite}
  @keyframes sp{to{stroke-dashoffset:-300}}
  .tw{animation:tw 3s ease-in-out infinite}@keyframes tw{0%,100%{opacity:.2}50%{opacity:1}}
  .drift{animation:drift 30s ease-in-out infinite alternate}@keyframes drift{to{transform:translateX(-40px)}}
  .aura{transform-origin:${FX}px ${FEET}px}
  .a1{animation:fl1 .45s ease-in-out infinite alternate}
  .a2{animation:fl2 .35s ease-in-out infinite alternate}
  .a3{animation:fl1 .28s ease-in-out infinite alternate-reverse}
  @keyframes fl1{from{transform:scale(1,1) skewX(0)}to{transform:scale(1.05,1.1) skewX(2deg)}}
  @keyframes fl2{from{transform:scale(1.03,1.06) skewX(-2deg)}to{transform:scale(.98,1) skewX(1deg)}}
  .rise{animation:rise 2.5s linear infinite}
  @keyframes rise{0%{transform:translateY(0);opacity:0}10%{opacity:1}100%{transform:translateY(-300px);opacity:0}}
  .float{animation:float 3s ease-in-out infinite alternate}@keyframes float{to{transform:translateY(-14px)}}
  .hair{fill:${C.gold};animation:hair .3s steps(2) infinite}@keyframes hair{50%{fill:${C.aura}}}
  .eyes{animation:eyes 4s infinite}@keyframes eyes{0%,90%,100%{opacity:1}93%{opacity:.2}}
  .bolt{opacity:0;animation:bolt 2.4s steps(1) infinite}
  @keyframes bolt{0%{opacity:1}6%{opacity:0}9%{opacity:1}12%,100%{opacity:0}}
  .shake{animation:shake 3s infinite}
  @keyframes shake{0%,70%,100%{transform:translate(0,0)}72%{transform:translate(-2px,1px)}74%{transform:translate(2px,-1px)}76%{transform:translate(-1px,-1px)}78%{transform:translate(1px,1px)}}
</style>
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${P.sky[0]}"/><stop offset=".6" stop-color="${P.sky[1]}"/><stop offset="1" stop-color="${P.sky[2]}"/></linearGradient>
  <linearGradient id="goldG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFBE0"/><stop offset=".45" stop-color="${C.gold}"/><stop offset="1" stop-color="${C.gi}"/></linearGradient>
  <radialGradient id="burst" cx="${FX}" cy="230" r="260" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="${C.aura}" stop-opacity=".55"/><stop offset="1" stop-color="${C.gold}" stop-opacity="0"/></radialGradient>
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <filter id="glowSoft" x="-10%" y="-30%" width="120%" height="160%"><feGaussianBlur in="SourceAlpha" stdDeviation="10" result="a"/><feFlood flood-color="${C.gold}" flood-opacity="${dark ? 0.55 : 0.4}"/><feComposite in2="a" operator="in" result="g"/><feMerge><feMergeNode in="g"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>
<rect width="${W}" height="${H}" fill="url(#sky)"/>
${skyFx}
${clouds}
${speed}
${mesas}
${ground}
<circle cx="${FX}" cy="230" r="260" fill="url(#burst)"/>
${rocks}
<g class="shake">
${aura}
${parts}
${body}
${hair}
${bolts}
</g>
${title}
</svg>`;
}

/* ================================================================ */
/* 2. ENERGY-BEAM DIVIDER                                            */
/* ================================================================ */
function divider() {
  const W = 1200, Y = 16;
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} 32" width="${W}" height="32" role="img" aria-label="Energy beam divider">
<style>
  .beam{transform-origin:14px ${Y}px;animation:beam 3.2s cubic-bezier(.6,0,.9,1) infinite}
  @keyframes beam{0%{transform:scaleX(0);opacity:1}55%{transform:scaleX(1);opacity:1}80%,100%{transform:scaleX(1);opacity:0}}
  .head{animation:head 3.2s cubic-bezier(.6,0,.9,1) infinite}
  @keyframes head{0%{transform:translateX(0);opacity:1}55%{transform:translateX(${W - 28}px);opacity:1}56%,100%{transform:translateX(${W - 28}px);opacity:0}}
  .charge{transform-origin:14px ${Y}px;animation:charge .25s ease-in-out infinite alternate}
  @keyframes charge{to{transform:scale(1.35)}}
</style>
<defs>
  <linearGradient id="bg" x1="0" x2="1"><stop offset="0" stop-color="${C.beam}"/><stop offset=".7" stop-color="#c9f0ff"/><stop offset="1" stop-color="#fff"/></linearGradient>
  <filter id="g" x="-5%" y="-200%" width="110%" height="500%"><feGaussianBlur stdDeviation="3.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>
<line x1="14" y1="${Y}" x2="${W - 14}" y2="${Y}" stroke="${C.blue}" stroke-width="2" stroke-dasharray="2 6" opacity=".6"/>
<g filter="url(#g)">
  <rect class="beam" x="14" y="${Y - 4}" width="${W - 28}" height="8" rx="4" fill="url(#bg)"/>
  <circle class="head" cx="14" cy="${Y}" r="8" fill="#fff"/>
  <circle class="charge" cx="14" cy="${Y}" r="9" fill="${C.beam}"/>
  <circle cx="14" cy="${Y}" r="4" fill="#fff"/>
</g>
</svg>`;
}

/* ================================================================ */
/* 3. SKILLS AS SEVEN ORBS                                           */
/* ================================================================ */
function skills() {
  const W = 1200, H = 210, R = 50, gap = W / 7;
  const layouts = {
    1: [[0, 0]], 2: [[-12, -8], [12, 8]], 3: [[0, -14], [-13, 9], [13, 9]],
    4: [[-12, -12], [12, -12], [-12, 12], [12, 12]],
    5: [[0, 0], [-15, -15], [15, -15], [-15, 15], [15, 15]],
    6: [[-12, -18], [12, -18], [-20, 0], [20, 0], [-12, 18], [12, 18]],
    7: [[0, 0], [-12, -18], [12, -18], [-21, 0], [21, 0], [-12, 18], [12, 18]],
  };
  let orbs = '';
  USER.skills.slice(0, 7).forEach((s, i) => {
    const cx = gap / 2 + i * gap, cy = 82, n = i + 1, sz = n === 1 ? 14 : n <= 3 ? 10 : 8;
    const stars = layouts[n].map(([dx, dy]) => star(cx + dx, cy + dy + 2, sz, C.star)).join('');
    orbs += `<g class="orb" style="animation-delay:-${(i * 0.35).toFixed(2)}s">
      <circle cx="${cx}" cy="${cy}" r="${R + 10}" fill="${C.ball}" opacity=".25" class="halo" style="animation-delay:-${(i * 0.5).toFixed(1)}s"/>
      <circle cx="${cx}" cy="${cy}" r="${R}" fill="url(#orbG)" stroke="#2a1300" stroke-width="4"/>
      ${stars}
      <ellipse cx="${cx - 18}" cy="${cy - 22}" rx="14" ry="8" fill="#fff" opacity=".75" transform="rotate(-30 ${cx - 18} ${cy - 22})"/>
      <circle cx="${cx + 22}" cy="${cy + 20}" r="4" fill="#fff" opacity=".35"/>
    </g>
    <text x="${cx}" y="${cy + R + 42}" text-anchor="middle" font-family="${TITLE_FONT}" font-size="24" letter-spacing="1" fill="${C.ball}" stroke="#1a0800" stroke-width="5" paint-order="stroke" transform="skewX(-8)" style="transform-box:fill-box;transform-origin:center">${s}</text>`;
  });
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="Skills: ${USER.skills.join(', ')}">
<style>
  .orb{animation:bob 2.8s ease-in-out infinite alternate}
  @keyframes bob{to{transform:translateY(-8px)}}
  .halo{animation:halo 1.8s ease-in-out infinite alternate}
  @keyframes halo{from{opacity:.1}to{opacity:.45}}
</style>
<defs>
  <radialGradient id="orbG" cx=".38" cy=".35" r=".75"><stop offset="0" stop-color="#FFE9B8"/><stop offset=".45" stop-color="${C.ball}"/><stop offset="1" stop-color="#D35400"/></radialGradient>
</defs>
${orbs}
</svg>`;
}

/* ================================================================ */
/* 4. SCOUTER STATS CARD                                             */
/* ================================================================ */
function scouter(stats) {
  const W = 760, H = 300, G = '#39FF14', GD = '#1fa30c';
  const max = Math.max(...stats.map((s) => s.v));
  let rows = '';
  stats.forEach((s, i) => {
    const y = 96 + i * 44, bw = Math.max(18, (s.v / max) * 230);
    rows += `<text x="300" y="${y}" class="lbl">${s.k}</text>
      <rect x="300" y="${y + 8}" width="230" height="8" fill="${G}" opacity=".12"/>
      <rect class="bar" style="animation-delay:${(i * 0.15).toFixed(2)}s" x="300" y="${y + 8}" width="${f(bw)}" height="8" fill="${G}"/>
      <text x="720" y="${y + 14}" text-anchor="end" class="val">${s.v.toLocaleString('en-US')}${s.unit || ''}</text>`;
  });
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="Scouter power-level stats card">
<style>
  text{font-family:Consolas,'Courier New',monospace}
  .lbl{fill:${G};font-size:15px;letter-spacing:3px;opacity:.85}
  .val{fill:#d8ffd0;font-size:26px;font-weight:700}
  .bar{transform-box:fill-box;transform-origin:left;animation:bar 6s ease-out infinite}
  @keyframes bar{0%{transform:scaleX(0)}25%,100%{transform:scaleX(1)}}
  .scan{animation:scan 3s linear infinite}@keyframes scan{from{transform:translateY(0)}to{transform:translateY(${H}px)}}
  .ring{transform-origin:150px 160px;animation:spin 6s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}
  .ring2{transform-origin:150px 160px;animation:spin 3.5s linear infinite reverse}
  .lock{animation:lock 1s steps(1) infinite}@keyframes lock{50%{opacity:0}}
  .over{animation:over 2s steps(1) infinite}@keyframes over{0%,60%{fill:${G}}61%,80%{fill:#ff3b3b}81%,100%{fill:${G}}}
  .glitch{animation:gl 5s steps(1) infinite}@keyframes gl{0%,92%,100%{transform:translate(0)}93%{transform:translate(3px,0)}95%{transform:translate(-3px,1px)}}
</style>
<defs>
  <pattern id="lines" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="${G}" opacity=".07"/></pattern>
  <linearGradient id="glass" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0d3b12" stop-opacity=".95"/><stop offset="1" stop-color="#03150a" stop-opacity=".97"/></linearGradient>
  <filter id="g"><feGaussianBlur stdDeviation="2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <clipPath id="card"><polygon points="24,2 ${W - 2},2 ${W - 2},${H - 26} ${W - 26},${H - 2} 2,${H - 2} 2,26"/></clipPath>
</defs>
<g class="glitch">
<polygon points="24,2 ${W - 2},2 ${W - 2},${H - 26} ${W - 26},${H - 2} 2,${H - 2} 2,26" fill="url(#glass)" stroke="${G}" stroke-width="2.5"/>
<g clip-path="url(#card)">
  <rect width="${W}" height="${H}" fill="url(#lines)"/>
  <rect class="scan" y="-6" width="${W}" height="6" fill="${G}" opacity=".18"/>
</g>
<text x="28" y="36" fill="${G}" font-size="16" letter-spacing="4" filter="url(#g)">◢ SCOUTER // POWER LEVEL ANALYSIS</text>
<text x="${W - 28}" y="36" text-anchor="end" fill="${G}" font-size="13" letter-spacing="2" opacity=".7">TGT: ${USER.name}</text>
<line x1="28" y1="50" x2="${W - 28}" y2="50" stroke="${G}" stroke-width="1" opacity=".5"/>

<g stroke="${G}" fill="none" filter="url(#g)">
  <circle cx="150" cy="160" r="86" stroke-width="1" opacity=".4"/>
  <circle class="ring" cx="150" cy="160" r="76" stroke-width="3" stroke-dasharray="40 20 8 20"/>
  <circle class="ring2" cx="150" cy="160" r="58" stroke-width="2" stroke-dasharray="4 8" opacity=".8"/>
  <line x1="150" y1="64" x2="150" y2="104" stroke-width="1.5"/><line x1="150" y1="216" x2="150" y2="256" stroke-width="1.5"/>
  <line x1="54" y1="160" x2="94" y2="160" stroke-width="1.5"/><line x1="206" y1="160" x2="246" y2="160" stroke-width="1.5"/>
  <polygon points="150,140 168,170 132,170" stroke-width="2.5"/>
</g>
<text class="lock" x="150" y="276" text-anchor="middle" fill="${G}" font-size="13" letter-spacing="3">TARGET LOCKED</text>
${rows}
<line x1="300" y1="262" x2="720" y2="262" stroke="${G}" stroke-width="1" opacity=".5"/>
<text class="over" x="720" y="288" text-anchor="end" font-size="20" font-weight="700" letter-spacing="2" filter="url(#g)">TOTAL POWER: IT'S OVER 9000!</text>
</g>
</svg>`;
}

/* ================================================================ */
/* 5. DRAGON FOOTER                                                  */
/* ================================================================ */
function footer() {
  const W = 1200, H = 270;
  const spine = 'M60,140 C140,60 220,60 300,140 S480,220 560,140 S740,60 820,140 S960,200 1010,120';
  const cloud = (x, y, s) => `<g transform="translate(${x} ${y}) scale(${s})" fill="#9fb3c8" opacity=".35"><ellipse rx="60" ry="14"/><ellipse cx="-24" cy="-8" rx="30" ry="14"/><ellipse cx="22" cy="-10" rx="34" ry="16"/></g>`;
  const leg = (x, y, flip) => `<g transform="translate(${x} ${y}) scale(${flip} 1)"><path d="M0,0 L-10,32 L-22,38 M-10,32 L-8,44 M-10,32 L2,40" fill="none" stroke="#0b2a17" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/><path d="M0,0 L-10,32 L-22,38 M-10,32 L-8,44 M-10,32 L2,40" fill="none" stroke="#3FA66B" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></g>`;
  const head = `<g transform="translate(1010 120) rotate(-12)">
    <polygon points="-6,-16 -40,-44 -14,-30 -30,-62 2,-26 6,-18" fill="${C.star}" stroke="#000" stroke-width="3" stroke-linejoin="round"/>
    <polygon points="-6,18 -36,40 -10,26 -2,22" fill="${C.star}" stroke="#000" stroke-width="3" stroke-linejoin="round"/>
    <polygon points="0,-22 34,-26 64,-16 84,-4 80,6 60,10 40,22 0,24" fill="#2E8B57" stroke="#000" stroke-width="4" stroke-linejoin="round"/>
    <polyline points="40,22 60,10 80,6" fill="none" stroke="#000" stroke-width="3"/>
    <polygon points="16,-20 2,-58 26,-24" fill="#E8D8A8" stroke="#000" stroke-width="3" stroke-linejoin="round"/>
    <polygon points="28,-22 22,-52 38,-24" fill="#E8D8A8" stroke="#000" stroke-width="3" stroke-linejoin="round"/>
    <polygon class="eye" points="38,-12 54,-10 40,-4" fill="#ff2a2a" filter="url(#g)"/>
    <g class="wh1"><path d="M80,0 C120,20 140,-30 190,-10" fill="none" stroke="#1d5e3a" stroke-width="3" stroke-linecap="round"/></g>
    <g class="wh2"><path d="M72,10 C110,50 150,20 180,40" fill="none" stroke="#1d5e3a" stroke-width="3" stroke-linecap="round"/></g>
  </g>`;
  const tail = `<polygon points="60,140 18,176 34,146 6,128 40,134" fill="${C.star}" stroke="#000" stroke-width="3" stroke-linejoin="round"/>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="Green dragon footer: Thanks for visiting, keep training!">
<style>
  .dragon{animation:bob 4s ease-in-out infinite alternate}@keyframes bob{to{transform:translateY(-8px)}}
  .belly{animation:slide 1.6s linear infinite}@keyframes slide{to{stroke-dashoffset:-36}}
  .fins{animation:slide 1.6s linear infinite}
  .wh1{transform-origin:80px 0;animation:wh 2s ease-in-out infinite alternate}
  .wh2{transform-origin:72px 10px;animation:wh 2.6s ease-in-out infinite alternate-reverse}
  @keyframes wh{from{transform:rotate(-8deg)}to{transform:rotate(10deg)}}
  .eye{animation:eye 3s infinite}@keyframes eye{0%,100%{opacity:1}50%{opacity:.5}}
  .cl{animation:cl 20s ease-in-out infinite alternate}@keyframes cl{to{transform:translateX(30px)}}
</style>
<defs><filter id="g" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<linearGradient id="tg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFBE0"/><stop offset=".5" stop-color="${C.gold}"/><stop offset="1" stop-color="${C.gi}"/></linearGradient></defs>
<g class="cl">${cloud(180, 50, 1)}${cloud(640, 230, 1.3)}${cloud(1080, 230, 0.9)}${cloud(470, 40, 0.8)}</g>
<g class="dragon">
  ${leg(300, 150, 1)}${leg(560, 150, -1)}${leg(820, 150, 1)}
  <path class="fins" d="${spine}" fill="none" stroke="${C.star}" stroke-width="56" stroke-dasharray="6 30" stroke-linecap="butt"/>
  <path d="${spine}" fill="none" stroke="#000" stroke-width="44" stroke-linecap="round"/>
  <path d="${spine}" fill="none" stroke="#2E8B57" stroke-width="35" stroke-linecap="round"/>
  <path d="${spine}" fill="none" stroke="#1F6B42" stroke-width="12" stroke-linecap="round" transform="translate(0 -9)" opacity=".6"/>
  <path class="belly" d="${spine}" fill="none" stroke="#E8F5C8" stroke-width="11" stroke-dasharray="14 4" transform="translate(0 7)"/>
  ${tail}
  ${head}
</g>
<text x="600" y="252" text-anchor="middle" font-family="${TITLE_FONT}" font-size="36" letter-spacing="2" fill="url(#tg)" stroke="#1a0800" stroke-width="7" paint-order="stroke" transform="skewX(-10)" style="transform-box:fill-box;transform-origin:center">THANKS FOR VISITING — KEEP TRAINING!</text>
</svg>`;
}

/* ================================================================ */
/* write files                                                       */
/* ================================================================ */
const demoStats = [
  { k: 'COMMITS', v: 1248 }, { k: 'PULL REQUESTS', v: 183 }, { k: 'STARS EARNED', v: 342 }, { k: 'TRAINING STREAK', v: 47, unit: 'd' },
];
const files = {
  'banner-dark.svg': banner('dark'), 'banner-light.svg': banner('light'),
  'divider.svg': divider(), 'skills.svg': skills(), 'scouter.svg': scouter(demoStats), 'footer.svg': footer(),
};
for (const [n, c] of Object.entries(files)) {
  if (/<script/i.test(c) || /href="http/i.test(c)) throw new Error('unsafe svg: ' + n);
  fs.writeFileSync(path.join(OUT, 'assets', n), c);
  console.log(n.padEnd(18), (Buffer.byteLength(c) / 1024).toFixed(1), 'KB');
}

// themed third-party card URLs
const U = 'your-username';
const statsUrl = (u) => `https://github-readme-stats.vercel.app/api?username=${u}&show_icons=true&hide_border=true&bg_color=0B1026&title_color=FFD700&icon_color=FF7A00&text_color=FFF3A0&ring_color=FFD700`;
const langsUrl = (u) => `https://github-readme-stats.vercel.app/api/top-langs/?username=${u}&layout=compact&hide_border=true&bg_color=0B1026&title_color=FFD700&text_color=FFF3A0`;
const streakUrl = (u) => `https://streak-stats.demolab.com?user=${u}&hide_border=true&background=0B1026&ring=FFD700&fire=FF7A00&currStreakNum=FFF3A0&sideNums=4FC3F7&currStreakLabel=FFD700&sideLabels=FFA726&dates=8B949E&stroke=1E3A8A`;

const readme = `<!-- Theme: "Saiyan power-up" (anime fan-style) — generated by GitSkin -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/banner-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/banner-light.svg">
  <img alt="Hi, I'm ${USER.name} — ${USER.role}" src="./assets/banner-dark.svg" width="100%">
</picture>

<h3 align="center">⚡ Power level: <b>OVER 9000 commits</b> — and still training. ⚡</h3>

<img src="./assets/divider.svg" width="100%">

## 🥋 Training Log
- 🔥 **Current training arc:** learning Kubernetes
- 🌀 **Signature move:** turning coffee into production-ready Spring Boot services
- 🚀 **Next transformation:** Senior Engineer
- 🏆 **Rival:** yesterday's version of me
- 📡 **Reach me:** links go here

<img src="./assets/divider.svg" width="100%">

## 🟠 The Seven Skill Orbs
<p align="center"><img src="./assets/skills.svg" alt="Skills: ${USER.skills.join(', ')}" width="100%"></p>

<img src="./assets/divider.svg" width="100%">

## 📡 Scouter Reading
<p align="center"><img src="./assets/scouter.svg" alt="Power level stats" width="80%"></p>

<p align="center">
  <img src="${statsUrl(U)}" height="165">
  <img src="${langsUrl(U)}" height="165">
</p>
<p align="center"><img src="${streakUrl(U)}" height="165"></p>

<img src="./assets/divider.svg" width="100%">

<p align="center"><img src="./assets/footer.svg" alt="Thanks for visiting — keep training!" width="100%"></p>
`;
fs.writeFileSync(path.join(OUT, 'README.md'), readme);

// preview page: GitHub-like frame, dark/light toggle (toggle JS is preview-only, not part of README)
const live = 'octocat';
fs.writeFileSync(path.join(OUT, 'index.html'), `<!doctype html><html><head><meta charset="utf-8"><title>Saiyan theme preview</title>
<style>
body{margin:0;padding:20px;font-family:-apple-system,Segoe UI,Helvetica,Arial,sans-serif;transition:background .2s}
body.dark{background:#0d1117;color:#e6edf3} body.light{background:#fff;color:#1f2328}
.frame{max-width:900px;margin:0 auto;border:1px solid #30363d;border-radius:6px;padding:16px 28px}
.light .frame{border-color:#d0d7de}
.path{font:12px Consolas,monospace;color:#8b949e;margin-bottom:12px}
h2{border-bottom:1px solid #30363d;padding-bottom:6px;font-size:22px}.light h2{border-color:#d0d7de}
img{max-width:100%} .c{text-align:center} ul{line-height:1.8}
.bar{max-width:900px;margin:0 auto 12px;display:flex;gap:8px;align-items:center;font-size:13px;color:#8b949e}
button{background:#21262d;color:#e6edf3;border:1px solid #30363d;border-radius:6px;padding:4px 12px;cursor:pointer}
</style></head><body class="dark">
<div class="bar"><button onclick="setMode('dark')">Dark mode</button><button onclick="setMode('light')">Light mode</button><span>Preview of README.md as GitHub would show it. Stats cards are live for "${live}".</span></div>
<div class="frame"><div class="path">alex / README.md</div>
<img id="banner" src="assets/banner-dark.svg" width="100%">
<h3 class="c">⚡ Power level: <b>OVER 9000 commits</b> — and still training. ⚡</h3>
<img src="assets/divider.svg" width="100%">
<h2>🥋 Training Log</h2>
<ul><li>🔥 <b>Current training arc:</b> learning Kubernetes</li><li>🌀 <b>Signature move:</b> turning coffee into production-ready Spring Boot services</li><li>🚀 <b>Next transformation:</b> Senior Engineer</li><li>🏆 <b>Rival:</b> yesterday's version of me</li><li>📡 <b>Reach me:</b> links go here</li></ul>
<img src="assets/divider.svg" width="100%">
<h2>🟠 The Seven Skill Orbs</h2>
<p class="c"><img src="assets/skills.svg" width="100%"></p>
<img src="assets/divider.svg" width="100%">
<h2>📡 Scouter Reading</h2>
<p class="c"><img src="assets/scouter.svg" width="80%"></p>
<p class="c"><img src="${statsUrl(live)}" height="165"> <img src="${langsUrl(live)}" height="165"></p>
<p class="c"><img src="${streakUrl(live)}" height="165"></p>
<img src="assets/divider.svg" width="100%">
<p class="c"><img src="assets/footer.svg" width="100%"></p>
</div>
<script>function setMode(m){document.body.className=m;document.getElementById('banner').src='assets/banner-'+m+'.svg'}</script>
</body></html>`);
console.log('README.md + index.html written');
