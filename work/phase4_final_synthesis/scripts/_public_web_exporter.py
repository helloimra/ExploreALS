"""Export zero-CDN, WCAG Light/Dark GitHub Pages bundle to reports/github_pages/ (README.md + .gitignore + docs/index.html + docs/monographs/*.html)."""
from __future__ import annotations

import html as _html
from pathlib import Path
import re

from _public_web_css import compile_public_css

CLASS_ATTR_RE = re.compile(r"""class(?:Name)?\s*=\s*['"]([^'"]+)['"]""")
JS_QUOTED_STR_RE = re.compile(r"""['"]([A-Za-z0-9_:\-\[\]\(\)\./%]+(?:\s+[A-Za-z0-9_:\-\[\]\(\)\./%]+)*)['"]""")
TAILWIND_LIKE_RE = re.compile(
    r"^(?:(?:sm|md|lg|xl|hover|focus|last):)?(?:"
    r"kpi-btn|tab-btn|rep-mode-btn|sr-only|sr-skip|sec-toc|auto-hide-bar|sl-trunc|tbl-region|tr-table-cap|tr-detail-cap|mwg-tip|mwg-tip-inner|mwg-hc|mwg-pop|target-current|truncated|r5-prose|r5-audit|r5-sum|r5-tri|r5-card|r5-kpi-val|prose-body|kpi-val|audit-drawer|audit-sum|audit-tri|cq-pane|cq-2|cq-2-wide|cq-3|cq-4|cq-6|cq-date-3|antialiased|block|inline|inline-block|flex|inline-flex|grid|table-cell|hidden|relative|absolute|sticky|fixed|"
    r"top-\d+|bottom-\d+|left-0|right-\d+|inset-0|z-\d+|flex-1|flex-col|flex-wrap|flex-nowrap|shrink-0|"
    r"items-(?:start|center|baseline)|justify-(?:between|center|start)|grid-cols-[^\s]+|col-span-\d+|"
    r"(?:w|h)-(?:full|auto|px|0\.5|1|1\.5|2|2\.5|3|4)|min-[wh]-[^\s]+|max-[wh]-[^\s]+|overflow-[^\s]+|truncate|line-clamp-2|break-words|break-all|whitespace-nowrap|list-disc|"
    r"(?:p|m)(?:x|y|t|r|b|l)?-(?:0|0\.5|1|1\.5|2|2\.5|3|3\.5|4|6|auto)|gap(?:-[xy])?-(?:0\.5|1|1\.5|2|2\.5|3)|"
    r"space-y-(?:0\.5|1|1\.5|2|2\.5|3|3\.5)|rounded(?:-(?:sm|lg|full))?|border(?:-(?:2|t|r|b|b-0|l-2|l-4|l-transparent|dashed|collapse))?|"
    r"(?:bg|text|border|border-l|divide|accent|ring)-\[var\(--[a-z-]+\)\]|divide-y|"
    r"font-(?:mono|normal|medium|semibold|bold)|italic|text-(?:xs|sm|base|lg|left|center|right)|"
    r"leading-(?:snug|normal|relaxed)|tabular-nums|align-(?:top|middle)|underline|decoration-(?:dotted|solid)|underline-offset-2|"
    r"opacity-\d+|shadow-(?:sm|md)|ring-2|outline-none|transition|rotate-45|cursor-(?:pointer|help)|select-none|pointer-events-none"
    r")$"
)

def _build_theme_head_init(n_port: int = 58, n_cis: int = 35, n_trials_total: int = 292, description: str | None = None) -> str:
    desc_val = _html.escape(
        description
        if description
        else (
            f"ExploreALS: Unified {n_port}-Hypothesis ALS Therapeutic & Biomarker Triage, "
            f"18 Subunit Dissections, {n_cis} GRCh38 Cis-Regulatory Target Windows, {n_trials_total} Verified Clinical Trials, and Open Computational Replication Package."
        ),
        quote=True,
    )
    return (
        '<meta name="viewport" content="width=device-width, initial-scale=1.0" />\n'
        '  <meta name="text-scale" content="scale" />\n'
        '  <meta name="color-scheme" content="light dark" />\n'
        '  <meta name="referrer" content="strict-origin-when-cross-origin" />\n'
        '  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 32 32\'%3E%3Crect width=\'32\' height=\'32\' rx=\'6\' fill=\'%231d4ed8\'/%3E%3Ctext x=\'16\' y=\'22\' text-anchor=\'middle\' font-family=\'sans-serif\' font-weight=\'700\' font-size=\'16\' fill=\'%23fff\'%3EE%3C/text%3E%3C/svg%3E" />\n'
        '  <meta name="author" content="Ricardo Agoga" />\n'
        f'  <meta name="description" content="{desc_val}" />\n'
        "  <script>window.PUBLIC_WEB_EXPORT=true;(function(){try{var t=localStorage.getItem('exploreals-theme');"
        "var m=document.querySelector('meta[name=\"color-scheme\"]');"
        "if(t==='light'||t==='dark'){document.documentElement.setAttribute('data-theme',t);if(m)m.content=t;}}catch(_e){}})();</script>"
    )

THEME_BTN_HTML = (
    '<button id="mwg-guide-btn" type="button" popovertarget="explorer-guide-pop" '
    'title="Reading tools, keyboard shortcuts &amp; navigation tips" '
    'class="px-2.5 py-1.5 rounded border border-[var(--border)] hover:border-[var(--primary)] '
    'bg-[var(--background)] text-[var(--muted-foreground)] hover:text-[var(--foreground)] font-mono text-xs cursor-pointer">'
    'Shortcuts</button>'
    '<div id="explorer-guide-pop" popover="auto" role="dialog" aria-modal="false" aria-labelledby="explorer-guide-title" class="mwg-pop">'
    '<div class="p-3 space-y-2 text-xs leading-relaxed">'
    '<div id="explorer-guide-title" class="font-mono font-semibold text-[var(--foreground)]">Reading &amp; Navigation Shortcuts</div>'
    '<ul class="space-y-1 text-[var(--muted-foreground)]">'
    '<li><kbd>[</kbd> / <kbd>]</kbd> Previous / next candidate report</li>'
    '<li><kbd>&larr;</kbd> / <kbd>&rarr;</kbd> Switch Explorer tabs when tab bar is focused</li>'
    '<li><kbd>&uarr;</kbd> / <kbd>&darr;</kbd> Step through table rows and research log entries</li>'
    '<li><kbd>Ctrl</kbd>+<kbd>F</kbd> Native find-in-page searches open sections and previously visited tabs</li>'
    '<li><kbd>Tap</kbd> / <kbd>Focus</kbd> Glossary terms &amp; candidate pills open accessible definitions and previews</li>'
    '</ul>'
    '<div class="pt-1.5 border-t border-[var(--card-border)] font-mono text-xs text-[var(--muted-foreground)]">'
    'Progressive web reading tools active &middot; Press Esc or click outside to close'
    '</div></div></div>'
    '<button id="theme-toggle-btn" type="button" data-cycle-theme="1" aria-label="Color theme: Auto" '
    'title="Switch color theme (System / Light / Dark)" '
    'class="px-2.5 py-1.5 rounded border border-[var(--border)] hover:border-[var(--primary)] '
    'bg-[var(--background)] text-[var(--muted-foreground)] hover:text-[var(--foreground)] font-mono text-xs cursor-pointer">'
    "Theme: Auto</button>"
)

THEME_BODY_JS = """
(function(){
  let memTheme = 'auto';
  try {
    const saved = localStorage.getItem('exploreals-theme');
    if(saved === 'light' || saved === 'dark') memTheme = saved;
  } catch(_e) {}
  function syncThemeDom(mode, persist){
    memTheme = (mode === 'light' || mode === 'dark') ? mode : 'auto';
    if(memTheme === 'light' || memTheme === 'dark') document.documentElement.setAttribute('data-theme', memTheme);
    else document.documentElement.removeAttribute('data-theme');
    const csMeta = document.querySelector('meta[name="color-scheme"]');
    if(csMeta) csMeta.content = memTheme === 'auto' ? 'light dark' : memTheme;
    if(persist){
      try {
        if(memTheme === 'auto') localStorage.removeItem('exploreals-theme');
        else localStorage.setItem('exploreals-theme', memTheme);
      } catch(_e) {}
    }
    const btn = document.getElementById('theme-toggle-btn');
    if(btn){
      const lbl = memTheme === 'light' ? 'Light' : (memTheme === 'dark' ? 'Dark' : 'Auto');
      btn.textContent = 'Theme: ' + lbl;
      btn.setAttribute('aria-label', 'Color theme: ' + lbl);
    }
  }
  function applyTheme(mode){ syncThemeDom(mode, true); }
  syncThemeDom(memTheme, false);
  window.addEventListener('storage', function(ev){
    if(ev.key === 'exploreals-theme'){
      const next = (ev.newValue === 'light' || ev.newValue === 'dark') ? ev.newValue : 'auto';
      syncThemeDom(next, false);
    }
  });
  document.addEventListener('click', function(ev){
    const raw = ev.target;
    const el = raw && raw.closest ? raw : (raw && raw.parentElement ? raw.parentElement : null);
    if(el && el.closest && el.closest('[data-cycle-theme]')){
      ev.preventDefault();
      applyTheme(memTheme === 'auto' ? 'light' : (memTheme === 'light' ? 'dark' : 'auto'));
    }
  });
})();

(function(){
  /* Modern Web Guidance progressive enhancements: scroll progress fallback, auto-hide mobile bar fallback,
     anchored popover="hint" glossary tooltips & candidate hovercards, and single-line overflow detection. */
  if(typeof document === 'undefined' || typeof window === 'undefined') return;
  const supportsCSS = (p, v) => { try { return Boolean(window.CSS && CSS.supports && CSS.supports(p, v)); } catch(_e) { return false; } };

  // 1. Scroll progress bar fallback (when scroll-driven animations are unsupported)
  const progEl = document.getElementById('reading-progress');
  const reduceMot = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if(progEl && !reduceMot && !supportsCSS('animation-timeline', 'scroll()')){
    let pRaf = 0;
    const updProg = () => {
      pRaf = 0;
      const denom = document.documentElement.scrollHeight - window.innerHeight;
      const pct = denom > 0 ? Math.max(0, Math.min(1, (window.scrollY || 0) / denom)) : 0;
      progEl.style.transform = 'scaleX(' + pct.toFixed(4) + ')';
    };
    window.addEventListener('scroll', () => { if(!pRaf) pRaf = requestAnimationFrame(updProg); }, { passive: true });
    updProg();
  }

  // 2. Auto-hide sticky mobile bar fallback (when container-type: scroll-state is unsupported)
  if(!supportsCSS('container-type', 'scroll-state')){
    let lastY = window.scrollY || 0;
    window.addEventListener('scroll', () => {
      const bars = document.querySelectorAll('.auto-hide-bar');
      if(!bars.length) return;
      const maxY = Math.max(0, document.documentElement.scrollHeight - window.innerHeight);
      const y = Math.max(0, Math.min(window.scrollY || 0, maxY));
      if(y === lastY) return;
      const down = y > lastY;
      bars.forEach(bar => bar.classList.toggle('is-hidden', down && y > (bar.offsetHeight || 48)));
      lastY = y;
    }, { passive: true });
  }

  // 3. Single-line overflow fallback (ResizeObserver when scroll-driven animations / style queries unsupported)
  if(typeof ResizeObserver !== 'undefined' && !supportsCSS('animation-timeline', 'scroll()')){
    const ro = new ResizeObserver(entries => {
      for(const ent of entries){
        const el = ent.target;
        el.classList.toggle('truncated', el.scrollWidth > el.clientWidth + 1);
      }
    });
    const scanSl = () => document.querySelectorAll('.sl-trunc').forEach(el => {
      if(!el.dataset.slObs){ el.dataset.slObs = '1'; ro.observe(el); }
      el.classList.toggle('truncated', el.scrollWidth > el.clientWidth + 1);
    });
    scanSl();
    const moSl = new MutationObserver(scanSl);
    moSl.observe(document.body, { childList: true, subtree: true });
  }

  // 4. Safari popover="hint" fallback: downgrade toggletip/hint popovers to auto only when unsupported
  try {
    const probe = document.createElement('div');
    probe.popover = 'hint';
    if(probe.popover !== 'hint'){
      document.addEventListener('beforetoggle', ev => {
        if(ev.newState === 'open' && ev.target && ev.target.getAttribute && ev.target.getAttribute('popover') === 'hint'){
          ev.target.popover = 'auto';
        }
      }, true);
    }
  } catch(_e) {}

  // 5. Anchored Candidate Hovercard (#cand-hovercard)
  const hcPop = document.getElementById('cand-hovercard');
  const hcInner = document.getElementById('cand-hovercard-inner');
  const hasPopover = Boolean(typeof HTMLElement !== 'undefined' && Object.hasOwn(HTMLElement.prototype, 'popover'));
  const hasAnchorCss = supportsCSS('position-area', 'block-start');
  let activeAnchorEl = null;
  let activePop = null;
  let showTimer = 0;
  let hideTimer = 0;
  let clearAnchorTimer = 0;

  function setAnchor(el, pop){
    clearTimeout(clearAnchorTimer);
    if(activeAnchorEl && activeAnchorEl !== el){
      try { activeAnchorEl.style.removeProperty('anchor-name'); } catch(_e) {}
      if(activeAnchorEl.getAttribute('aria-describedby') === 'cand-hovercard'){
        activeAnchorEl.removeAttribute('aria-describedby');
      }
    }
    activeAnchorEl = el;
    if(el && hasAnchorCss){
      try { el.style.setProperty('anchor-name', '--mwg-anchor'); } catch(_e) {}
    } else if(el && pop && !hasAnchorCss){
      const rect = el.getBoundingClientRect();
      pop.style.position = 'fixed';
      pop.style.margin = '0';
      pop.style.left = Math.max(8, Math.min(window.innerWidth - 320, rect.left)) + 'px';
      pop.style.top = (rect.top > 120 ? Math.max(8, rect.top - 84) : Math.min(window.innerHeight - 90, rect.bottom + 8)) + 'px';
    }
  }

  function hideOverlays(){
    clearTimeout(showTimer);
    clearTimeout(hideTimer);
    clearTimeout(clearAnchorTimer);
    if(activePop && hasPopover){
      try { if(activePop.matches(':popover-open')) activePop.hidePopover(); } catch(_e) {}
    }
    const prevAnchor = activeAnchorEl;
    activeAnchorEl = null;
    activePop = null;
    if(prevAnchor){
      const d = prevAnchor.getAttribute('aria-describedby');
      if(d === 'cand-hovercard') prevAnchor.removeAttribute('aria-describedby');
      clearAnchorTimer = setTimeout(() => {
        if(prevAnchor !== activeAnchorEl){
          try { prevAnchor.style.removeProperty('anchor-name'); } catch(_e) {}
        }
      }, 180);
    }
  }

  function showCandHovercard(btn){
    if(!hcPop || !hcInner || !hasPopover || typeof DATA_PORT === 'undefined') return;
    const rawId = btn.getAttribute('data-open-dossier') || '';
    const baseId = rawId.replace(/\\.[0-9]+$/, '');
    const p = DATA_PORT.find(x => x.id === baseId);
    if(!p) return;
    setAnchor(btn, hcPop);
    const s = (typeof DATA_SUM !== 'undefined' && DATA_SUM[p.id]) ? DATA_SUM[p.id] : null;
    const verdict = s ? (s.edge_text || s.verdict || '') : '';
    const shortV = (typeof firstGateSummary === 'function') ? firstGateSummary(verdict, 200) : (verdict.length > 200 ? verdict.slice(0, 197) + '...' : verdict);
    const escFn = (typeof esc === 'function') ? esc : (v => String(v||''));
    const decHtml = (typeof decBadge === 'function') ? decBadge(p.dec, p.id, p.epi) : escFn(p.dec);
    const tierTxt = (typeof humanizeEnum === 'function') ? humanizeEnum(p.tier) : p.tier;
    const modTxt = (typeof formatModality === 'function') ? formatModality(p.mod) : (p.mod || '');
    const hcRank = (p.tier==='TIER_1_ACTIONABLE_NOW'||p.tier==='TIER_2_FOCUSED_GATE_FIRST')
      ? (p.rkt ? ('=' + p.rkc) : ('#' + p.rk))
      : (p.tier==='TIER_3_EXPLORATORY_DISCOVERY' ? 'T3 ·' : (p.tier==='TIER_4_PARKED_INSUFFICIENT_EVIDENCE' ? 'T4 ·' : (p.tier==='COMPANION_PROTOCOL_ONLY' ? 'PD ·' : (p.tier==='BIOMARKER_BENCHMARK_ONLY' ? 'BM ·' : 'EX ·'))));
    hcInner.innerHTML = `<div class="space-y-1.5">
      <div class="flex flex-wrap items-center justify-between gap-1.5"><span class="font-mono font-bold text-[var(--foreground)]">${escFn(hcRank)} ${escFn(p.id)}</span>${decHtml}</div>
      <div class="font-semibold text-[var(--foreground)]">${escFn(p.name)}</div>
      <div class="font-mono text-[var(--muted-foreground)]">${escFn(tierTxt)} &middot; ${escFn(modTxt)}</div>
      ${shortV ? `<div class="text-[var(--muted-foreground)] leading-snug pt-1 border-t border-[var(--card-border)]">${escFn(shortV)}</div>` : ''}
      <div class="pt-0.5"><button type="button" data-hc-open="${escFn(rawId || p.id)}" class="font-mono font-semibold text-[var(--link)] hover:underline cursor-pointer">Open full report &rarr;</button></div>
    </div>`;
    if(!btn.hasAttribute('aria-describedby')) btn.setAttribute('aria-describedby', 'cand-hovercard');
    try { hcPop.showPopover(); activePop = hcPop; } catch(_e) {}
  }

  function scheduleShow(fn){
    clearTimeout(hideTimer);
    clearTimeout(showTimer);
    const delay = activePop ? 0 : 180;
    showTimer = setTimeout(fn, delay);
  }
  function scheduleHide(){
    clearTimeout(showTimer);
    clearTimeout(hideTimer);
    hideTimer = setTimeout(hideOverlays, 240);
  }

  function findHoverTarget(raw){
    const el = raw && raw.closest ? raw : (raw && raw.parentElement ? raw.parentElement : null);
    if(!el) return null;
    const hc = el.closest('button[data-open-dossier]');
    if(hc && !hc.closest('#d-nav') && !hc.closest('#p-tbody') && hc.id !== 'd-mobile-prev' && hc.id !== 'd-mobile-next'){
      return { kind: 'cand', el: hc };
    }
    return null;
  }

  document.addEventListener('pointerenter', ev => {
    const t = findHoverTarget(ev.target);
    if(!t) return;
    scheduleShow(() => showCandHovercard(t.el));
  }, true);
  document.addEventListener('pointerleave', ev => {
    const t = findHoverTarget(ev.target);
    if(t && t.el === activeAnchorEl) scheduleHide();
  }, true);
  document.addEventListener('focusin', ev => {
    if(hcPop && ev.target && hcPop.contains(ev.target)){ clearTimeout(hideTimer); return; }
    const t = findHoverTarget(ev.target);
    if(!t) return;
    scheduleShow(() => showCandHovercard(t.el));
  });
  document.addEventListener('focusout', ev => {
    const t = findHoverTarget(ev.target);
    if(t && t.el === activeAnchorEl){
      if(hcPop && ev.relatedTarget && hcPop.contains(ev.relatedTarget)) return;
      scheduleHide();
    } else if(hcPop && ev.target && hcPop.contains(ev.target)){
      if(!ev.relatedTarget || (!hcPop.contains(ev.relatedTarget) && ev.relatedTarget !== activeAnchorEl)) scheduleHide();
    }
  });
  document.addEventListener('click', ev => {
    const raw = ev.target;
    const el = raw && raw.closest ? raw : (raw && raw.parentElement ? raw.parentElement : null);
    const hcOpen = el ? el.closest('[data-hc-open]') : null;
    if(hcOpen){
      ev.preventDefault();
      ev.stopPropagation();
      const targetId = hcOpen.getAttribute('data-hc-open') || '';
      hideOverlays();
      if(targetId && typeof openDossier === 'function') openDossier(targetId);
      return;
    }
    if(el && el.closest('button[data-open-dossier]')){
      hideOverlays();
    }
  });
  if(hcPop){
    hcPop.addEventListener('pointerenter', () => clearTimeout(hideTimer));
    hcPop.addEventListener('pointerleave', scheduleHide);
  }
  document.addEventListener('keydown', ev => {
    if(ev.key === 'Escape' && activePop) hideOverlays();
  });

  // 6. Touch- & Keyboard-Accessible Glossary Popover (#glossary-tip) for <abbr title="...">
  const glPop = document.getElementById('glossary-tip');
  const glInner = document.getElementById('glossary-tip-inner');
  let activeGlossEl = null;
  function enhanceAbbrFocusable(){
    document.querySelectorAll('abbr[title]').forEach(el => {
      if(!el.hasAttribute('tabindex')) el.setAttribute('tabindex', '0');
    });
  }
  function hideGlossary(){
    if(glPop && hasPopover){
      try { if(glPop.matches(':popover-open')) glPop.hidePopover(); } catch(_e) {}
    }
    if(activeGlossEl){
      if(activeGlossEl.getAttribute('aria-describedby') === 'glossary-tip') activeGlossEl.removeAttribute('aria-describedby');
      try { activeGlossEl.style.removeProperty('anchor-name'); } catch(_e) {}
      activeGlossEl = null;
    }
  }
  function showGlossary(abbrEl){
    if(!glPop || !glInner || !hasPopover || !abbrEl) return;
    const tip = abbrEl.getAttribute('title') || '';
    if(!tip) return;
    hideOverlays();
    if(activeGlossEl && activeGlossEl !== abbrEl) hideGlossary();
    activeGlossEl = abbrEl;
    if(hasAnchorCss){
      try { abbrEl.style.setProperty('anchor-name', '--mwg-anchor'); } catch(_e) {}
    } else {
      const rect = abbrEl.getBoundingClientRect();
      glPop.style.position = 'fixed';
      glPop.style.margin = '0';
      glPop.style.left = Math.max(8, Math.min(window.innerWidth - 300, rect.left)) + 'px';
      glPop.style.top = (rect.top > 90 ? Math.max(8, rect.top - 58) : Math.min(window.innerHeight - 70, rect.bottom + 6)) + 'px';
    }
    const escFn = (typeof esc === 'function') ? esc : (v => String(v||''));
    glInner.innerHTML = `<div class="space-y-0.5"><div class="font-mono font-semibold text-[var(--foreground)]">${escFn(abbrEl.textContent || '')}</div><div class="text-[var(--muted-foreground)] leading-snug">${escFn(tip)}</div></div>`;
    abbrEl.setAttribute('aria-describedby', 'glossary-tip');
    try { glPop.showPopover(); } catch(_e) {}
  }
  enhanceAbbrFocusable();
  if(typeof MutationObserver !== 'undefined'){
    const moAbbr = new MutationObserver(enhanceAbbrFocusable);
    moAbbr.observe(document.body, { childList: true, subtree: true });
  }
  document.addEventListener('click', ev => {
    const raw = ev.target;
    const el = raw && raw.closest ? raw : (raw && raw.parentElement ? raw.parentElement : null);
    const ab = el ? el.closest('abbr[title]') : null;
    if(ab){
      ev.preventDefault();
      ev.stopPropagation();
      if(activeGlossEl === ab && glPop && glPop.matches(':popover-open')) hideGlossary();
      else showGlossary(ab);
    }
  });
  document.addEventListener('focusin', ev => {
    const ab = ev.target && ev.target.closest ? ev.target.closest('abbr[title]') : null;
    if(ab && ab.matches && ab.matches(':focus-visible')) showGlossary(ab);
  });
  document.addEventListener('focusout', ev => {
    if(activeGlossEl && ev.target === activeGlossEl) hideGlossary();
  });
  document.addEventListener('keydown', ev => {
    if(ev.key === 'Escape' && activeGlossEl){ hideGlossary(); return; }
    if((ev.key === 'Enter' || ev.key === ' ') && ev.target && ev.target.matches && ev.target.matches('abbr[title]')){
      ev.preventDefault();
      showGlossary(ev.target);
    }
  });
})();
"""

GITHUB_README_MD = """# ExploreALS v2.19: Unified ALS Therapeutic & Genetic Target Portfolio Explorer + Computational Replication Package

**Live Interactive Explorer (7 Views):** [https://helloimra.github.io/ExploreALS/](https://helloimra.github.io/ExploreALS/)
**Author:** Ricardo Agoga · [ricardo.agoga@proton.me](mailto:ricardo.agoga@proton.me) · [github.com/helloimra/ExploreALS](https://github.com/helloimra/ExploreALS)

## Overview
`ExploreALS v2.19` (current: `v2.19.4`) is an independent computational triage resource for amyotrophic lateral sclerosis (ALS) that links human genetics, postmortem pathology, biofluid proteomics, and clinical-trial evidence into machine-readable registries. It spans four core layers:
- **62 ALS therapeutic and biomarker hypotheses** (`EALS-001`–`EALS-062`) across Mendelian/GWAS genetics, TDP-43 cryptic splicing and polyadenylation, human CNS spatial/single-nucleus/subcellular omics, antemortem CSF proteomics and physiology, clinical trial subgroups, and patient iPSC motor-neuron phenotypic screening.
- **18 subunit and selectivity dissections** (`EALS-014.1`–`EALS-023.6`) decomposing 5 multi-gene loci and protein complexes (`EALS-014`, `EALS-015`, `EALS-017`, `EALS-018`, `EALS-023`).
- **35 1-based GRCh38 cis-regulatory target windows** screened against `254,070` GENCODE v46 transcripts under harmonized 18-mer sub-core, RNase H1 gapmer, AlphaGenome, and neuronal TDP-43 CLIP off-target criteria (12 promoted Clean/Caution leads).
- **319 verified ClinicalTrials.gov records** ([`clinical_trials_ledger.csv`](registries/clinical_trials_ledger.csv)) synchronized to ClinicalTrials.gov v2 as of Dec 2026 (plus 28 international trials tracked outside the 319-NCT ClinicalTrials.gov ledger, 347 registry records / 344 unique clinical protocols after deduplicating 3 dual-registered EUCT/NCT pairs: UNITE-ALS `NCT07023835` / `EUCT:2025-522580-15-00`, AB23005 `NCT07174492` / `EUCT:2024-511244-12-01`, and AB19001 `NCT03127267` / `EUCT:2024-516671-33-00`).

**Evidence base:** `72` SHA-256-locked core replication datasets and reference maps (`70` external accessions plus `2` bundled reference maps: `49` open/redistributable Tier A, `21` direct publisher/Zenodo/GEO/PRIDE Tier B, and `2` registered-access Synapse Tier C), spanning `39` human tissue/CSF/genetics/iPSC/in-vitro cohort and assay files, `26` 3D structure entries, and `7` genome/feature/constraint references from published tables and counts with zero new wet-lab data. These are supplemented by external 2025–2026 validation cohorts cross-checked in the `181`-entry Living Research Log ([`living_evidence_updates.csv`](registries/living_evidence_updates.csv)), resolving into **`23` participant-overlap and donor-accounting groups** ([`cohort_overlap_map.csv`](registries/cohort_overlap_map.csv)):
- **Postmortem tissue & genetics:** NYGC ALS Consortium (`GSE153960`, incl. Tam 2019, O'Neill 2025, Ma 2022, Bryce-Smith 2025, 9-Region QTL Zenodo 2026, `GSE315972` BA46 Iso-Seq, `GSE116622` Conlon cerebellum, Zhou 2026 `PMID:41986690`, `GSE313918` spatial, `GSE308462` CSF/CNS RNA reconciliation, and secondary reanalyses in Dattilo/Talukder/Saravanan/Zhao 2026) · Project MinE WGS/exome pool (Zussa 2026 ZFHX3, 7,552 genotypes; Hop 2026; van Rheenen 2021) · Pineda 2024 BA4/BA9 snRNA-seq (+ Liao 2026 & van Dijk 2026 cortical reanalyses) · Edinburgh `GSE290359` snRNA-seq & `GSE313918` BA44/BA46 Visium spatial (incl. Zenodo 18370646 multi-center M1 multiome link) · NIH cervical spinal cord snRNA (`GSE287257` Zelic 2025 + Liao 2026 spinal reanalysis) · Barretto lumbar spinal cord and motor cortex multiome plus spatial Visium (`GSE330130` & `GSE330224`, 22 shared donors) · Yadav 2023 healthy adult spinal cord snRNA atlas (`GSE190442`) & Black 2023 lumbar cord TMT proteomics (`PXD031964`) · Prudencio 2015 paired regions + Zhang 2026 spinal-cord spatial · Spillman 2026 C9-FTD subcellular-fraction data-independent acquisition (DIA) proteomics · ROSMAP/Banner DLPFC QTLs · Guise 2024 single-motor-neuron nanoPOTS proteomics
- **Antemortem biofluids & clinical trials:** Trautwig 2025 multi-center CSF proteomics (+ Oh 2023 independent external CSF cohort, 40/61 discovery-protein overlap) · NEALS CSF biorepository overlap (`PXD035026` longitudinal immunodepleted DIA + Oh 2023 parallel reaction monitoring [PRM]) · UCSF/ALLFTD CSF pool (`NCT04363684`, Saloner 2026 N=566 + Oh 2023 ARTFL-UCSF) · UK Biobank Pharma Proteomics Project (UKB-PPP) EDTA-plasma Olink pool (Pan 2026, Chia 2025, Klimovski 2026 UKB) · UK AMBRoSIA/Oxford biofluid network (Sheffield `PXD053927` + Oxford CSF `PXD044274` / `PXD051859` + Klimovski 2026 Oxford serum & Strange 2026 Sheffield/Oxford Olink HT) · UNC/Duke PBMC CyTOF pool (Dhawka 2025/2026 v2 & Zenodo 21287609) · CReATe/Pre-fALS, Ulm/DZNE & Nagoya/Bologna/BioFINDER (`NCT03174938`) biomarker pools · MIROCALS `N=220` single-cohort publications · HEALEY platform shared-placebo pool (Regimens A-G, N=1,373 unique; Regimens F/G 126/139 = 90.65% overlap)
- **Patient-derived and in-vitro models:** Australian ID-MND (`Bye 2025`) sALS iPSC-MN drug screen & Day-49 splicing + US Answer ALS (`N=594` + `GSE255606` organ-chip SuperSeries) · TDP-43 knockdown/eCLIP/SLAM-seq neuron series (Brown 2022, Zeng 2025, Bryce-Smith 2025 `GSE296716`, Sinha 2025, Rhine 2025, `GSE310723`, Shibata 2026 SETD5 source data) + Konig 2026 CRISPRko (`PXD043641`), Scialo 2025 seeded DIA (`PXD058981`), Boyden-chamber neurite proteomics (`PXD054548`), cytoplasmic TDP-43 (delta-NLS) fractionation (`PXD063188`), and Zenodo 3D Hi-C/DRIP-seq sets

Agreement *within* a group is treated as cross-platform or multi-assay validation, not independent donor replication.

## 3-Level Independent Computational Replication Quickstart

```bash
# Level 1 (<10s, 0 MB extra data): Verify all 21 CSV schemas, foreign keys, citations, decision rules & 222 recorded 64-char SHA-256s (55 unique source files; 83/222 bundled in clean checkout)
uv sync --frozen
uv run python scripts/verify_explore_als.py --mode cached

# Level 2 (~5s cached / full with staged data/): Run all 8 single-command Flagship Monograph Reproducers (executable assertions)
uv run python scripts/reproduce_all.py --flagship-only

# Stage open datasets (Tier A release bundle + automated Tier B HTTPS recipes + SHA-256 verification; prints direct URLs for manual Tier B publisher supplements & Zenodo QTL slices)
uv run python scripts/fetch_open_datasets.py --list
uv run python scripts/fetch_open_datasets.py --source release

# Level 3 (~2s): Rebuild self-contained 7-view Explorer & 8 Monographs into docs/
uv run python scripts/build_explorer.py --public-docs-only
```

### Standalone Translational Monographs (6 Tier 2 Leads + 2 Tier 3 Deep-Dive Monographs)
- **Portfolio Partition (`58` Hypotheses):** `0` Tier 1 · `6` Tier 2 Validation Leads (`4` Core + `2` Exploratory) · `20` Tier 3 Exploratory Discovery · `8` Tier 4 Parked Watchlist (`Keep · Exploratory`, `0` Drops) · `1` Companion Protocol · `7` Benchmarks & Candidate Biomarkers (`3` Established Benchmarks + `4` Pre-Validation Candidate Biomarkers) · `16` Excluded / Deprioritized Regimens (`6` Clinical + `6` PK/Safety + `4` Deprioritized Tested Regimens)
- **Tier 1 (`Translational Lead`):** `0` programs qualify as of Dec 2026 (all active leads require prospective validation or assay bridging prior to clinical commitment)
- **Tier 2 (`Preclinical / PD Validation`, `6` Leads):** [#1 UNC13A · EALS-001](https://helloimra.github.io/ExploreALS/monographs/EALS-001.html) · [#2 STMN2 · EALS-002](https://helloimra.github.io/ExploreALS/monographs/EALS-002.html) · [#3 KCNQ2 · EALS-006](https://helloimra.github.io/ExploreALS/monographs/EALS-006.html) · [#4 SARM1 · EALS-030](https://helloimra.github.io/ExploreALS/monographs/EALS-030.html) · [#5 Aldesleukin · EALS-031](https://helloimra.github.io/ExploreALS/monographs/EALS-031.html) · [#6 ATG4B · EALS-034](https://helloimra.github.io/ExploreALS/monographs/EALS-034.html)
- **Tier 3 Deep-Dive Monographs (`2`):** [Tier 3 · IL1RL1 / sST2 · EALS-007](https://helloimra.github.io/ExploreALS/monographs/EALS-007.html) · [Tier 3 · CELF5 · EALS-037](https://helloimra.github.io/ExploreALS/monographs/EALS-037.html)

## Licensing, Disclaimers & Open-Data Provenance
- **Dual Non-Commercial Research License:** Python source code (`src/`, `scripts/`, `pipelines/`, `work/**/*.py`) is licensed under **PolyForm Noncommercial License 1.0.0** ([LICENSE](./LICENSE)); original curated registries (`registries/*.csv`), schemas, dossiers, and monographs are licensed under **CC BY-NC 4.0** ([LICENSE-DATA.md](./LICENSE-DATA.md), including third-party non-commercial notices in Sections 3–6). Academic, nonprofit, patient-foundation, and public research use is freely permitted; for separate commercial or translational licensing inquiries, contact `ricardo.agoga@proton.me`. Non-`CC-BY` publisher supplements, non-commercial research datasets (`Tier B`, including Zussa 2026 ZFHX3 `DS_ZENODO_18931240_ZFHX3` `CC BY-NC 4.0` and Shibata 2026 SETD5 `DS_SHIBATA2026_SETD5_ESM` `CC BY-NC-ND 4.0`), non-commercial preprints, and unspecified-license companion files (Takeuchi Figshare `DOI:10.6084/m9.figshare.29628653.v1`) are never re-hosted; registered Tier B sets are fetched directly from canonical upstream HTTPS endpoints.
- **Preclinical Research Only (Not Medical Advice):** `ExploreALS` is an independent preclinical and translational research resource intended solely for scientific hypothesis generation. Nothing in this repository or explorer constitutes medical advice, clinical trial recruitment, or a treatment recommendation; individuals with ALS and caregivers should always consult their neurologist or ALS care team before starting, stopping, or modifying any therapy.
- **AI-Assisted Workflow Disclosure:** Curated via human-directed AI synthesis workflows paired with deterministic Python statistical pipelines across 72 SHA-256-locked human ALS and preclinical resources (49 open/redistributable, 21 direct publisher/Zenodo/GEO/PRIDE downloads, 2 registered-access Synapse; published tables, raw counts, and structures; zero new wet-lab data) and primary-source verification (`PubMed`, `Europe PMC`, `ClinicalTrials.gov`). Quantitative contrasts (`222/222` 64-char SHA-256 anchored) are programmatically verified and separated from modeled biophysical and PK-PD estimates, though synthesis prose may contain residual errors; always verify against linked primary sources before experimental use.
- **Archival Stage-Ledger Errata Policy:** The `10` pre-living historical stage CSVs (`candidate_intake_ledger.csv`, `subnode_dissection.csv`, `candidate_decisions.csv`, `evidence_ledger.csv`, `phase2_multiplex_intervals.csv`, `phase3_sso_offtarget_audit.csv`, `phase3_execution_readiness.csv`, `phase3b_denovo_candidates.csv`, `phase3b_denovo_sso_intervals.csv`, and `phase3b_denovo_evidence.csv`) are preserved verbatim as immutable stage provenance snapshots; all verified corrections and living updates are maintained canonically in `phase4_unified_portfolio.csv`, `clinical_trials_ledger.csv`, `living_evidence_*.csv`, `datasets_manifest.csv`, and all rendered Explorer views and monographs (see [`schemas/SCHEMAS.md`](schemas/SCHEMAS.md) §9).
- **Data & Tool Attributions:** Google DeepMind AlphaGenome (`v1`/`v2` API & Atlas `AVI`; non-commercial research use only; `LICENSE-DATA.md` Section 3), EMBL-EBI / Google DeepMind AlphaFold Kinome (`CC BY-NC 4.0`; non-commercial research use only, raw payloads never re-hosted; `LICENSE-DATA.md` Section 4), Google DeepMind HAI-DEF (`CellGemma`/`TxGemma`), AlphaMissense (`CC BY-NC 4.0`), and AlphaFold 3 (non-commercial research use only, raw payloads never re-hosted; `LICENSE-DATA.md` Section 5), direct-fetch non-commercial datasets, preprints, and unspecified-license companion files (Zussa 2026 ZFHX3 `DS_ZENODO_18931240_ZFHX3` `CC BY-NC 4.0`, Shibata 2026 SETD5 `DS_SHIBATA2026_SETD5_ESM` `CC BY-NC-ND 4.0`, non-commercial preprints, and Takeuchi Figshare `DOI:10.6084/m9.figshare.29628653.v1`, never re-hosted; `LICENSE-DATA.md` Section 6), NIH GTEx (`v8 / v10`), Open Targets (`v4`), gnomAD (`v4.1 / v4.1.1`), Ensembl/GENCODE (`v46`), ChEMBL (`v34`), UniProt, RCSB PDB, ClinicalTrials.gov, and open empirical databases (`hu.MAP 3.0`, `OmniPath`, `AlphaFill`, `MobiDB`, `3D-Beacons`, `SpliceAI`, `OpenCRAVAT`, `ENCORI`, `FinnGen r12`, `GenCC`/`ClinGen`, `IMPC`, `Genebass`, `SwissADME`, `Pharos`, `L1000FWD`).
"""

GITIGNORE_TXT = """.venv/
__pycache__/
*.pyc
*.egg-info/
.env
.licenses/
.tmp/
releases/
work/.live_api_check/
/data/*
!/data/genomics_splicing/
/data/genomics_splicing/*
!/data/genomics_splicing/eligibility_v1.0/
!/data/genomics_splicing/eligibility_v1.0/**
!/data/transcriptomics/
/data/transcriptomics/*
!/data/transcriptomics/nygc_d001/
/data/transcriptomics/nygc_d001/*
!/data/transcriptomics/nygc_d001/provisional_unique_feature_map.csv
"""


def collect_all_utility_tokens(blobs: list[str]) -> set[str]:
    tokens: set[str] = {"ring-2", "ring-[var(--primary)]", "border-2", "border-l-2", "flex", "flex-col", "hidden"}
    for blob in blobs:
        clean_blob = re.sub(r"\$\{[^}]+\}", " ", blob)
        for m in CLASS_ATTR_RE.finditer(clean_blob):
            for tok in m.group(1).split():
                if "${" not in tok and "'" not in tok and '"' not in tok:
                    tokens.add(tok)
        for m in JS_QUOTED_STR_RE.finditer(blob):
            for tok in m.group(1).split():
                if TAILWIND_LIKE_RE.match(tok):
                    tokens.add(tok)
    return tokens


from _public_taxonomy import MONOGRAPH_SHORT_LABELS


def render_github_readme(
    port_rows: list[dict[str, str]] | None = None,
    n_living: int | None = None,
    n_trials_ctgov: int | None = None,
    n_trials_total: int | None = None,
    n_dual_reg: int = 5,
) -> str:
    base_readme = (
        re.sub(r"`\d+`-entry Living Research Log", f"`{n_living}`-entry Living Research Log", GITHUB_README_MD, count=1)
        if n_living is not None
        else GITHUB_README_MD
    )
    if n_trials_ctgov is not None and n_trials_total is not None:
        n_intl = n_trials_total - n_trials_ctgov
        n_unique = n_trials_total - n_dual_reg
        base_readme = re.sub(
            r"\*\*\d+ verified ClinicalTrials\.gov records\*\* \(\[`clinical_trials_ledger\.csv`\]\(registries/clinical_trials_ledger\.csv\)\) synchronized to ClinicalTrials\.gov v2 as of Dec 2026 \(plus \d+ international trials tracked outside the \d+-NCT ClinicalTrials\.gov ledger, [^\n]+\)\.",
            f"**{n_trials_ctgov} verified ClinicalTrials.gov records** ([`clinical_trials_ledger.csv`](registries/clinical_trials_ledger.csv)) synchronized to ClinicalTrials.gov v2 as of Dec 2026 (plus {n_intl} international trials tracked outside the {n_trials_ctgov}-NCT ClinicalTrials.gov ledger, {n_trials_total} registry records / {n_unique} unique clinical protocols after deduplicating {n_dual_reg} dual-registered NCT/international pairs: UNITE-ALS `NCT07023835` / `EUCT:2025-522580-15-00`, AB23005 `NCT07174492` / `EUCT:2024-511244-12-01`, AB19001 `NCT03127267` / `EUCT:2024-516671-33-00`, and iDReAM `NCT04744532` / `jRCT2051190001` & `jRCT2051220002`).",
            base_readme,
            count=1,
        )
    if not port_rows:
        return base_readme
    by_tier: dict[str, list[dict[str, str]]] = {}
    for r in sorted(port_rows, key=lambda x: int(x["unified_rank"])):
        by_tier.setdefault(r["scientific_actionability_tier"], []).append(r)
    t1 = by_tier.get("TIER_1_ACTIONABLE_NOW", [])
    t2 = by_tier.get("TIER_2_FOCUSED_GATE_FIRST", [])
    t3 = by_tier.get("TIER_3_EXPLORATORY_DISCOVERY", [])
    t4 = by_tier.get("TIER_4_PARKED_INSUFFICIENT_EVIDENCE", [])
    proto = by_tier.get("COMPANION_PROTOCOL_ONLY", [])
    bench = by_tier.get("BIOMARKER_BENCHMARK_ONLY", [])
    drops = by_tier.get("DROPPED_FALSIFIED_EXCLUDED", [])
    t2_core = sum(1 for r in t2 if r["decision"] == "KEEP_CORE")
    t2_expl = len(t2) - t2_core

    bench_est = sum(1 for r in bench if r["epistemic_state"] == "ESTABLISHED_BENCHMARK")
    bench_cand = sum(1 for r in bench if r["epistemic_state"] == "CANDIDATE_BIOMARKER")
    drop_clin = sum(1 for r in drops if r["epistemic_state"] == "FALSIFIED_CLINICAL")
    drop_pk = sum(1 for r in drops if r["epistemic_state"] == "FALSIFIED_PK_SAFETY")
    drop_dep = sum(1 for r in drops if r["epistemic_state"] == "DEPRIORITIZED_TESTED_REGIMEN")
    drop_art = sum(1 for r in drops if r["epistemic_state"] == "ARTIFACT_CONFOUNDED")
    drop_bits = [f"`{drop_clin}` Clinical", f"`{drop_pk}` PK/Safety"]
    if drop_dep:
        drop_bits.append(f"`{drop_dep}` Deprioritized Tested Regimens")
    if drop_art:
        drop_bits.append(f"`{drop_art}` Confounded")

    def _mk_links(rows: list[dict[str, str]], prefix_tier: str = "") -> str:
        return " · ".join(
            f"[{prefix_tier or ('#' + r['unified_rank'])} {MONOGRAPH_SHORT_LABELS.get(r['accession_id'], r['gene_or_drug'])} · {r['accession_id']}]"
            f"(https://helloimra.github.io/ExploreALS/monographs/{r['accession_id']}.html)"
            for r in rows
        )

    t3_deep = [r for r in t3 if r["accession_id"] in {"EALS-034", "EALS-037", "EALS-007"}]
    t1_line = (
        f"- **Tier 1 (`Translational Lead`, `{len(t1)}` Leads):** {_mk_links(t1)}"
        if t1
        else "- **Tier 1 (`Translational Lead`):** `0` programs qualify as of Dec 2026 (all active leads require prospective validation or assay bridging prior to clinical commitment)"
    )
    monograph_block = "\n".join([
        f"### Standalone Translational Monographs ({len(t2)} Tier 2 Leads + {len(t3_deep)} Tier 3 Deep-Dive Monographs)",
        f"- **Portfolio Partition (`{len(port_rows)}` Hypotheses):** `{len(t1)}` Tier 1 · `{len(t2)}` Tier 2 Validation Leads (`{t2_core}` Core + `{t2_expl}` Exploratory) · `{len(t3)}` Tier 3 Exploratory Discovery · `{len(t4)}` Tier 4 Parked Watchlist (`Keep · Exploratory`, `0` Drops) · `{len(proto)}` Companion Protocol · `{len(bench)}` Benchmarks & Candidate Biomarkers (`{bench_est}` Established Benchmarks + `{bench_cand}` Pre-Validation Candidate Biomarkers) · `{len(drops)}` Excluded / Deprioritized Regimens ({' + '.join(drop_bits)})",
        t1_line,
        f"- **Tier 2 (`Preclinical / PD Validation`, `{len(t2)}` Leads):** {_mk_links(t2)}",
        f"- **Tier 3 Deep-Dive Monographs (`{len(t3_deep)}`):** {_mk_links(t3_deep, prefix_tier='Tier 3 ·')}",
    ])
    return re.sub(
        r"### Standalone Translational Monographs[\s\S]*?(?=\n\n## Licensing, Disclaimers)",
        monograph_block,
        base_readme,
        count=1,
    )


def export_public_web_bundle(
    repo_dir: Path,
    agy_explorer_html: str,
    agy_mono_files: list[Path],
    sha_stamp: str = "",
    port_rows: list[dict[str, str]] | None = None,
    n_cis: int = 35,
    n_trials_total: int = 347,
    n_trials_ctgov: int | None = None,
    n_living: int | None = None,
    n_dual_reg: int = 3,
) -> list[Path]:
    docs_dir = repo_dir / "docs"
    mono_out = docs_dir / "monographs"
    mono_out.mkdir(parents=True, exist_ok=True)
    keep_stems = {p.stem for p in agy_mono_files}
    for stale in mono_out.glob("*.html"):
        if stale.stem not in keep_stems:
            stale.unlink()

    raw_monos = {p.stem: p.read_text(encoding="utf-8") for p in agy_mono_files}
    tokens = collect_all_utility_tokens([agy_explorer_html, THEME_BTN_HTML, *raw_monos.values()])
    compiled_css = compile_public_css(tokens)
    n_port_count = len(port_rows) if port_rows else 62
    theme_head = _build_theme_head_init(n_port_count, n_cis, n_trials_total=n_trials_total)
    head_bundle = f"{theme_head}\n  <style>\n{compiled_css}\n  </style>"
    port_by_id = {r["accession_id"]: r for r in port_rows} if port_rows else {}
    agy_head_re = re.compile(
        r"<style>:where\(\.hidden\)\{display:none\}[^<]*</style>\s*"
        r'<script src="https://www\.gstatic\.com/antigravity/web/dev/tailwindcss\.min\.js"></script>'
    )
    assert agy_head_re.search(agy_explorer_html), "Expected AGY head style+script block in Explorer HTML"

    assert "<!-- THEME_TOGGLE_SLOT -->" in agy_explorer_html, "Expected <!-- THEME_TOGGLE_SLOT --> in Explorer HTML"
    pub_index = agy_head_re.sub(lambda _: head_bundle, agy_explorer_html, count=1)
    pub_index = pub_index.replace("../CARBON_ALS_INTERACTIVE_EXPLORER.html", "./index.html")
    pub_index = pub_index.replace("CARBON_ALS_INTERACTIVE_EXPLORER.html", "index.html")
    index_pop_markup = (
        '<div id="reading-progress" class="hidden" aria-hidden="true"></div>\n'
        '  <div id="cand-hovercard" popover="hint" role="tooltip" aria-label="Candidate preview" class="mwg-hc"><div id="cand-hovercard-inner" class="mwg-tip-inner"></div></div>\n'
        '  <div id="glossary-tip" popover="auto" role="tooltip" aria-label="Glossary definition" class="mwg-hc"><div id="glossary-tip-inner" class="mwg-tip-inner"></div></div>\n'
    )
    mono_pop_markup = (
        '<div id="reading-progress" aria-hidden="true"></div>\n'
        '  <div id="cand-hovercard" popover="hint" role="tooltip" aria-label="Candidate preview" class="mwg-hc"><div id="cand-hovercard-inner" class="mwg-tip-inner"></div></div>\n'
        '  <div id="glossary-tip" popover="auto" role="tooltip" aria-label="Glossary definition" class="mwg-hc"><div id="glossary-tip-inner" class="mwg-tip-inner"></div></div>\n'
    )
    pub_index = pub_index.replace("<!-- THEME_TOGGLE_SLOT -->", THEME_BTN_HTML, 1)
    pub_index = pub_index.replace(
        '<a href="#main-content" class="sr-skip">',
        index_pop_markup + '  <a href="#main-content" class="sr-skip">',
        1,
    )
    pub_index = pub_index.replace("</script>\n</body>", THEME_BODY_JS + "</script>\n</body>", 1)
    assert "gstatic.com" not in pub_index and "onclick=" not in pub_index.lower() and "wiki" not in pub_index.lower()
    emdash_re = re.compile(r"\u2014|&mdash;|&#8212;|&#x2014;|\\u2014", re.IGNORECASE)
    assert not emdash_re.search(pub_index), "Em-dash leaked in public docs/index.html"
    readme_txt = render_github_readme(
        port_rows,
        n_living=n_living,
        n_trials_ctgov=n_trials_ctgov,
        n_trials_total=n_trials_total,
        n_dual_reg=n_dual_reg,
    )
    assert not emdash_re.search(readme_txt), "Em-dash leaked in public README.md"
    idx_fp = docs_dir / "index.html"
    idx_fp.write_text(pub_index, encoding="utf-8", newline="\n")
    nojekyll_fp = docs_dir / ".nojekyll"
    nojekyll_fp.write_text("", encoding="utf-8", newline="\n")
    readme_fp = repo_dir / "README.md"
    readme_fp.write_text(readme_txt, encoding="utf-8", newline="\n")
    gi_fp = repo_dir / ".gitignore"
    gi_fp.write_text(GITIGNORE_TXT, encoding="utf-8", newline="\n")
    ga_fp = repo_dir / ".gitattributes"
    ga_fp.write_text("* text=auto eol=lf\n", encoding="utf-8", newline="\n")
    written = [idx_fp, nojekyll_fp, readme_fp, gi_fp, ga_fp]

    for stem, mraw in sorted(raw_monos.items()):
        assert agy_head_re.search(mraw), f"Expected AGY head block in {stem}.html"
        pr = port_by_id.get(stem)
        mono_desc = (
            f"ExploreALS v2.19.4 Translational Monograph for {'#' + pr['unified_rank'] if pr['scientific_actionability_tier'] in ('TIER_1_ACTIONABLE_NOW', 'TIER_2_FOCUSED_GATE_FIRST') else 'Tier 3'} {pr['gene_or_drug']} ({stem}): "
            "human ALS genetics, CNS pathology, structural and PK-PD evidence, cis-regulatory windows, and SHA-256-locked replication ledger."
            if pr
            else f"ExploreALS v2.19.4 Translational Monograph ({stem}): human ALS genetics, CNS pathology, and SHA-256-locked replication ledger."
        )
        mono_head_bundle = f"{_build_theme_head_init(n_port_count, n_cis, description=mono_desc)}\n  <style>\n{compiled_css}\n  </style>"
        mpub = agy_head_re.sub(lambda _: mono_head_bundle, mraw, count=1)
        mpub = mpub.replace("../CARBON_ALS_INTERACTIVE_EXPLORER.html", "../index.html")
        mpub = mpub.replace(
            '<a href="#main-content" class="sr-skip">',
            mono_pop_markup + '  <a href="#main-content" class="sr-skip">',
            1,
        )
        mpub = re.sub(
            r'(<a id="explorer-back-link"[^>]+>&larr; Open in Full \d+-Hypothesis Explorer</a>)',
            r'<div class="flex flex-wrap items-center gap-2">\1 ' + THEME_BTN_HTML.replace("py-1.5", "py-1") + "</div>",
            mpub,
            count=1,
        )
        mpub = mpub.replace("  </script></body></html>", THEME_BODY_JS + "  </script></body></html>", 1)
        assert "gstatic.com" not in mpub and "CARBON_ALS_INTERACTIVE_EXPLORER" not in mpub and "onclick=" not in mpub.lower() and "wiki" not in mpub.lower()
        assert not emdash_re.search(mpub), f"Em-dash leaked in public docs/monographs/{stem}.html"
        mfp = mono_out / f"{stem}.html"
        mfp.write_text(mpub, encoding="utf-8", newline="\n")
        written.append(mfp)
    return written
