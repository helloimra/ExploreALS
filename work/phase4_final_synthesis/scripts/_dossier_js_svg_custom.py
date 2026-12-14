"""Client-side pure inline SVG generators (Part B: Exact 2-Panel EALS-030 MWC & EALS-031 IL-2 Stratification)."""
from __future__ import annotations

DOSSIER_JS_SVG_CUSTOM = """
function renderMwcSarm1Svg(){
  const xL = 52, xR = 446, W = xR - xL;
  const mapX = lg => xL + ((lg + 2.0) / 4.0) * W;
  const yAT = 63, yAB = 155, HA = yAB - yAT;
  const mapYA = mult => yAB - ((Math.log10(Math.max(1e-6, Math.min(55, mult))) - Math.log10(0.05)) / (Math.log10(55) - Math.log10(0.05))) * HA;
  const yBT = 210, yBB = 296, HB = yBB - yBT;
  const mapYB = pct => yBB - ((Math.log10(Math.max(1e-6, Math.min(100, pct))) - Math.log10(0.15)) / (Math.log10(100) - Math.log10(0.15))) * HB;
  const cBexi = 0.01, dLock = 6.5, binom8 = [1, 8, 28, 56, 70, 56, 28, 8, 1];
  const bexiRel = (u, L) => (Math.pow(1 + u, 7) / (Math.pow(1 + u, 8) + L * Math.pow(1 + cBexi * u, 8))) * (1 + L);
  const tlockAbs = (u, L) => Math.pow(1 + u/dLock, 8) / (L * Math.pow(1 + u, 8) + Math.pow(1 + u/dLock, 8));
  const heteroOctGoF = u => {
    const r = (1 + u) / (1 + u / dLock);
    let s = 0;
    for(let k=0; k<=8; k++) s += (binom8[k] / 256) / (1 + 8 * Math.pow(0.16, 8 - k) * Math.pow(r, k));
    return s;
  };
  let ptsH = [], ptsA = [], ptsNull = [], ptsTL = [], ptsDep = [], ptsRes = [], ptsGoF = [];
  for(let i=0; i<=96; i++){
    const lg = -2.0 + (i/96)*4.0, u = Math.pow(10, lg), xp = mapX(lg).toFixed(1);
    ptsH.push(`${xp},${mapYA(bexiRel(u, 120)).toFixed(1)}`);
    ptsA.push(`${xp},${mapYA(bexiRel(u, 8)).toFixed(1)}`);
    ptsNull.push(`${xp},${mapYA(bexiRel(u, 0)).toFixed(1)}`);
    ptsTL.push(`${xp},${mapYA(tlockAbs(u, 8)*(1+8)).toFixed(1)}`);
    ptsDep.push(`${xp},${mapYB(100*tlockAbs(u, 8)).toFixed(1)}`);
    ptsRes.push(`${xp},${mapYB(100*tlockAbs(u, 65)).toFixed(1)}`);
    ptsGoF.push(`${xp},${mapYB(100*heteroOctGoF(u)).toFixed(1)}`);
  }
  const y1x = mapYA(1.0).toFixed(1), yFlr = mapYB(1.0).toFixed(1), yGoFTop = mapYB(95.2).toFixed(1), yGoFEnd = mapYB(100*heteroOctGoF(100)).toFixed(1);
  const tl03Val = tlockAbs(0.30, 8) * (1 + 8);
  const tl03Inhib = Math.round((1 - tl03Val) * 100);
  const xTL03 = mapX(Math.log10(0.30)).toFixed(1), yTL03 = mapYA(tl03Val).toFixed(1);
  const xIc50 = mapX(Math.log10(17.0)).toFixed(1), yIc50 = mapYA(0.50).toFixed(1);
  const xDepCross = mapX(Math.log10(0.4682)).toFixed(1), xResCross = mapX(Math.log10(0.06445)).toFixed(1);
  const xSpanMid = ((Number(xResCross) + Number(xDepCross)) / 2).toFixed(1);
  return `<svg viewBox="0 0 460 344" class="w-full h-auto block select-none" role="img" aria-label="Stylized single-Kd 8-protomer SARM1 MWC washout sensitivity curves">
    <defs>
      <clipPath id="mwc-clip-a"><rect x="${xL}" y="${yAT-4}" width="${W}" height="${HA+4}"/></clipPath>
      <clipPath id="mwc-clip-b"><rect x="${xL}" y="${yBT-4}" width="${W}" height="${HB+4}"/></clipPath>
    </defs>
    <text x="12" y="16" font-size="12.5" font-weight="700" fill="var(--foreground)">A. Single-Kd 8-Mer BEXi vs. T-Lock</text>
    <text x="${xR}" y="16" text-anchor="end" font-size="12.2" font-family="monospace" fill="var(--warning)">Modeled Prior</text>
    <line x1="12" y1="31" x2="24" y2="31" stroke="var(--error)" stroke-width="1.8" stroke-dasharray="2,2"/><text x="28" y="35" font-size="12.0" fill="var(--error)">WT L0=120 (45.0x)</text>
    <line x1="176" y1="31" x2="188" y2="31" stroke="var(--primary)" stroke-width="2.1"/><text x="192" y="35" font-size="12.0" fill="var(--primary)">ALS L0=8 (4.73x)</text>
    <line x1="12" y1="47" x2="24" y2="47" stroke="var(--muted-foreground)" stroke-width="1.6" stroke-dasharray="4,3"/><text x="28" y="51" font-size="12.0" fill="var(--muted-foreground)">L0=0 Control (1.0x)</text>
    <line x1="176" y1="47" x2="188" y2="47" stroke="var(--success)" stroke-width="2.3"/><text x="192" y="51" font-size="12.0" fill="var(--success)">T-Lock (&le;1x)</text>
    <line x1="${xL}" y1="${yAT}" x2="${xL}" y2="${yAB}" stroke="var(--border)" stroke-width="1.2"/>
    <line x1="${xL}" y1="${yAB}" x2="${xR}" y2="${yAB}" stroke="var(--border)" stroke-width="1.2"/>
    <line x1="${xL}" y1="${y1x}" x2="${xR}" y2="${y1x}" stroke="var(--muted-foreground)" stroke-width="1" stroke-dasharray="3,3"/>
    <text x="${xL-5}" y="${mapYA(45.02).toFixed(1)}" dominant-baseline="middle" text-anchor="end" font-size="12.0" font-family="monospace" fill="var(--error)">45x</text>
    <text x="${xL-5}" y="${mapYA(4.73).toFixed(1)}" dominant-baseline="middle" text-anchor="end" font-size="12.0" font-family="monospace" fill="var(--primary)">4.7x</text>
    <text x="${xL-5}" y="${y1x}" dominant-baseline="middle" text-anchor="end" font-size="12.0" font-family="monospace" fill="var(--muted-foreground)">1x</text>
    <text x="${xL-5}" y="${mapYA(0.1).toFixed(1)}" dominant-baseline="middle" text-anchor="end" font-size="12.0" font-family="monospace" fill="var(--success)">0.1x</text>
    <g clip-path="url(#mwc-clip-a)">
      <polyline fill="none" stroke="var(--error)" stroke-width="1.6" stroke-dasharray="2,2" points="${ptsH.join(' ')}"/>
      <polyline fill="none" stroke="var(--primary)" stroke-width="2.1" points="${ptsA.join(' ')}"/>
      <polyline fill="none" stroke="var(--muted-foreground)" stroke-width="1.5" stroke-dasharray="4,3" points="${ptsNull.join(' ')}"/>
      <polyline fill="none" stroke="var(--success)" stroke-width="2.3" points="${ptsTL.join(' ')}"/>
    </g>
    <circle cx="${xTL03}" cy="${yTL03}" r="3.8" fill="var(--success)"/>
    <text x="${(Number(xTL03)+8).toFixed(1)}" y="${(Number(yTL03)+14).toFixed(1)}" font-size="12.0" font-family="monospace" font-weight="600" fill="var(--success)">~-${tl03Inhib}% @ 0.3x</text>
    <circle cx="${xIc50}" cy="${yIc50}" r="3.5" fill="var(--primary)"/>
    <text x="${(Number(xIc50)+6).toFixed(1)}" y="${(Number(yIc50)-7).toFixed(1)}" font-size="12.0" font-family="monospace" font-weight="600" fill="var(--primary)">IC50 17x</text>
    <text x="12" y="176" font-size="12.4" font-weight="700" fill="var(--foreground)">B. Absolute NADase (%): Default L0=8 vs +NMNAT2 (L0=65)</text>
    <line x1="12" y1="192" x2="25" y2="192" stroke="var(--success)" stroke-width="2.1"/><text x="29" y="196" font-size="12.0" fill="var(--success)">Default L0=8</text>
    <line x1="128" y1="192" x2="141" y2="192" stroke="var(--primary)" stroke-width="2.1" stroke-dasharray="4,2"/><text x="145" y="196" font-size="12.0" fill="var(--primary)">+NMNAT2 L0=65</text>
    <line x1="262" y1="192" x2="275" y2="192" stroke="var(--warning)" stroke-width="1.8" stroke-dasharray="3,2"/><text x="279" y="196" font-size="12.0" fill="var(--warning)">ARM-GoF (~0.08% pop.)</text>
    <line x1="${xL}" y1="${yBT}" x2="${xL}" y2="${yBB}" stroke="var(--border)" stroke-width="1.2"/>
    <line x1="${xL}" y1="${yBB}" x2="${xR}" y2="${yBB}" stroke="var(--border)" stroke-width="1.2"/>
    <line x1="${xL}" y1="${yFlr}" x2="${xR}" y2="${yFlr}" stroke="var(--error)" stroke-width="1" stroke-dasharray="3,2"/>
    <text x="${xL-5}" y="${yGoFTop}" dominant-baseline="middle" text-anchor="end" font-size="12.4" font-family="monospace" fill="var(--warning)">95%</text>
    <text x="${xL-5}" y="${mapYB(11.1).toFixed(1)}" dominant-baseline="middle" text-anchor="end" font-size="12.4" font-family="monospace" fill="var(--foreground)">11%</text>
    <text x="${xL-5}" y="${yFlr}" dominant-baseline="middle" text-anchor="end" font-size="12.4" font-family="monospace" fill="var(--error)">1%</text>
    <text x="${xL-5}" y="${mapYB(0.2).toFixed(1)}" dominant-baseline="middle" text-anchor="end" font-size="12.4" font-family="monospace" fill="var(--muted-foreground)">0.2%</text>
    <g clip-path="url(#mwc-clip-b)">
      <polyline fill="none" stroke="var(--warning)" stroke-width="1.8" stroke-dasharray="3,2" points="${ptsGoF.join(' ')}"/>
      <polyline fill="none" stroke="var(--success)" stroke-width="2.1" points="${ptsDep.join(' ')}"/>
      <polyline fill="none" stroke="var(--primary)" stroke-width="2.1" stroke-dasharray="4,2" points="${ptsRes.join(' ')}"/>
    </g>
    <text x="${xR-2}" y="${(Number(yGoFEnd)+16).toFixed(1)}" text-anchor="end" font-size="12.2" font-family="monospace" fill="var(--warning)">&ge;36% GoF floor</text>
    <circle cx="${xDepCross}" cy="${yFlr}" r="3.5" fill="var(--success)"/>
    <circle cx="${xResCross}" cy="${yFlr}" r="3.5" fill="var(--primary)"/>
    <line x1="${xResCross}" y1="${Number(yFlr)+5}" x2="${xDepCross}" y2="${Number(yFlr)+5}" stroke="var(--primary)" stroke-width="1.6"/>
    <line x1="${xResCross}" y1="${Number(yFlr)+2}" x2="${xResCross}" y2="${Number(yFlr)+8}" stroke="var(--primary)" stroke-width="1.5"/>
    <line x1="${xDepCross}" y1="${Number(yFlr)+2}" x2="${xDepCross}" y2="${Number(yFlr)+8}" stroke="var(--primary)" stroke-width="1.5"/>
    <rect x="${(Number(xSpanMid)-52).toFixed(1)}" y="${Number(yFlr)+9}" width="104" height="14" rx="3" fill="var(--card)" fill-opacity="0.94"/>
    <text x="${xSpanMid}" y="${Number(yFlr)+20}" text-anchor="middle" font-size="12.0" font-family="monospace" font-weight="700" fill="var(--primary)">~2-7x if &alpha;&gt;0</text>
    <text x="${xR-2}" y="${(Number(yFlr)-6).toFixed(1)}" text-anchor="end" font-size="12.2" font-family="monospace" fill="var(--error)">&lt;1% floor</text>
    ${[-2,-1,0,1,2].map(g=>`<text x="${mapX(g).toFixed(1)}" y="${yBB+16}" text-anchor="middle" font-size="12.2" font-family="monospace" fill="var(--muted-foreground)">${Math.pow(10,g)}x</text>`).join('')}
    <text x="230" y="336" text-anchor="middle" font-size="12.0" fill="var(--muted-foreground)">Unbound CNS [I]/Kd (Single-Kd c=0.01 &middot; Default L0=8 &middot; WT L0=120)</text>
  </svg>`;
}

function renderIl2StratSvg(){
  const hrs = [
    {lbl:'Unadjusted ITT', hr:0.81, lo:0.54, hi:1.22, col:'var(--muted-foreground)', modelDiamond:false},
    {lbl:'&le;3.7k (n=173)', hr:0.57, lo:0.33, hi:0.97, col:'var(--success)', modelDiamond:false},
    {lbl:'750-3.7k (n=154)', hr:0.52, lo:0.30, hi:0.89, col:'var(--success)', modelDiamond:false},
    {lbl:'Model @ 0 (N=220)', hr:0.32, lo:0.14, hi:0.73, col:'var(--primary)', modelDiamond:true},
    {lbl:'&gt;3.7k (n=47, NS)', hr:1.37, lo:0.68, hi:2.75, col:'var(--warning)', modelDiamond:false},
  ];
  const xMap = v => 132 + ((Math.log10(v) - Math.log10(0.12)) / (Math.log10(3.0) - Math.log10(0.12))) * 90;
  const x025 = xMap(0.25).toFixed(1), x1 = xMap(1.0).toFixed(1), x25 = xMap(2.5).toFixed(1);
  const hrSvg = hrs.map((d, i) => {
    const y = 46 + i * 38;
    const cx = xMap(d.hr);
    const mark = d.modelDiamond
      ? `<rect x="${(cx-3.6).toFixed(1)}" y="${(y-3.6).toFixed(1)}" width="7.2" height="7.2" transform="rotate(45 ${cx.toFixed(1)} ${y})" fill="var(--card)" stroke="${d.col}" stroke-width="1.9"/>`
      : `<circle cx="${cx.toFixed(1)}" cy="${y}" r="4.0" fill="${d.col}"/>`;
    return `<text x="6" y="${y+4}" font-size="12.1" fill="var(--foreground)">${d.lbl}</text>
      <line x1="${xMap(d.lo).toFixed(1)}" y1="${y}" x2="${xMap(d.hi).toFixed(1)}" y2="${y}" stroke="${d.col}" stroke-width="2.1"/>
      ${mark}
      <text x="${cx.toFixed(1)}" y="${y-7}" text-anchor="middle" font-size="12.2" font-family="monospace" font-weight="700" fill="${d.col}">${d.hr.toFixed(2)}</text>`;
  }).join('');
  return `<svg viewBox="0 0 460 264" class="w-full h-auto block select-none" role="img" aria-label="MIROCALS survival and tryptic CSF MS NEFH vs NEFL discordance">
    <text x="6" y="18" font-size="12.8" font-weight="700" fill="var(--foreground)">A. MIROCALS 21-Mo HR</text>
    <line x1="${x025}" y1="28" x2="${x025}" y2="212" stroke="var(--card-border)" stroke-width="1" stroke-dasharray="2,3"/>
    <line x1="${x1}" y1="28" x2="${x1}" y2="212" stroke="var(--border)" stroke-width="1.3" stroke-dasharray="3,3"/>
    <line x1="${x25}" y1="28" x2="${x25}" y2="212" stroke="var(--card-border)" stroke-width="1" stroke-dasharray="2,3"/>
    <text x="${x025}" y="228" text-anchor="middle" font-size="12.3" font-family="monospace" fill="var(--muted-foreground)">0.25</text>
    <text x="${x1}" y="228" text-anchor="middle" font-size="12.3" font-family="monospace" font-weight="600" fill="var(--foreground)">1.0</text>
    <text x="${x25}" y="228" text-anchor="middle" font-size="12.3" font-family="monospace" fill="var(--muted-foreground)">2.5</text>
    <text x="166" y="250" text-anchor="middle" font-size="12.0" fill="var(--muted-foreground)">Log HR (&#9671; Model)</text>
    ${hrSvg}
    <line x1="239" y1="10" x2="239" y2="256" stroke="var(--card-border)" stroke-width="1"/>
    <text x="247" y="18" font-size="12.8" font-weight="700" fill="var(--foreground)">B. Tryptic CSF MS (n=77)</text>
    <text x="247" y="36" font-size="12.2" fill="var(--muted-foreground)">NEFL vs NEFH r=0.278 (p=0.014)</text>
    <rect x="247" y="48" width="100" height="76" rx="6" fill="var(--background)" stroke="var(--error)" stroke-width="1.6"/>
    <text x="297" y="70" text-anchor="middle" font-size="12.4" font-weight="700" fill="var(--error)">Missed NEFL</text>
    <text x="297" y="92" text-anchor="middle" font-size="12.6" font-family="monospace" font-weight="700" fill="var(--error)">12/16 (75%)</text>
    <text x="297" y="112" text-anchor="middle" font-size="12.0" fill="var(--muted-foreground)">High MS NEFH</text>
    <rect x="353" y="48" width="100" height="76" rx="6" fill="var(--background)" stroke="var(--border)" stroke-width="1"/>
    <text x="403" y="78" text-anchor="middle" font-size="12.4" font-weight="600" fill="var(--foreground)">Concordant</text>
    <text x="403" y="100" text-anchor="middle" font-size="12.4" font-family="monospace" fill="var(--muted-foreground)">4/16 &gt;p80</text>
    <rect x="247" y="132" width="100" height="76" rx="6" fill="var(--background)" stroke="var(--success)" stroke-width="1.5"/>
    <text x="297" y="162" text-anchor="middle" font-size="12.4" font-weight="700" fill="var(--success)">Both &le;p80</text>
    <text x="297" y="184" text-anchor="middle" font-size="12.4" font-family="monospace" fill="var(--muted-foreground)">49/77 DIA</text>
    <rect x="353" y="132" width="100" height="76" rx="6" fill="var(--background)" stroke="var(--warning)" stroke-width="1.2" stroke-dasharray="3,2"/>
    <text x="403" y="162" text-anchor="middle" font-size="12.2" font-weight="600" fill="var(--warning)">NEFL Only</text>
    <text x="403" y="184" text-anchor="middle" font-size="12.4" font-family="monospace" fill="var(--muted-foreground)">12/77 DIA</text>
    <text x="350" y="232" text-anchor="middle" font-size="12.0" fill="var(--muted-foreground)">31.2% P80 discordance (tryptic MS)</text>
    <text x="350" y="250" text-anchor="middle" font-size="12.0" fill="var(--muted-foreground)">Immunoassay rho=0.64-0.71</text>
  </svg>`;
}

function renderSignatureSvg(candId, sig){
  if(sig.kind === 'mwc_sarm1') return renderMwcSarm1Svg();
  if(sig.kind === 'il2_strat') return renderIl2StratSvg();
  return renderLocusSsoSvg(candId, sig);
}
"""
