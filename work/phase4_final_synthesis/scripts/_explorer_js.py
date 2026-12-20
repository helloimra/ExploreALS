"""Client-side interactive logic for the ExploreALS Generative UI Explorer (pure semantic CSS vars + vector SVG)."""
from __future__ import annotations

EXPLORER_JS_BODY = """
const TRL_NUM = {TRL_6_PH2B_SUBGROUP_BIOLOGIC:6,TRL_5_HUMAN_ALS_PK_PD_PROVEN:5,TRL_4_ACTIVE_PH1_CLASS_OR_NCE:4,TRL_3_PRECLINICAL_SSO_COORDINATE:3,TRL_2_PRECLINICAL_MODALITY_DISCOVERY:2,TRL_1_TARGET_TOOL_PROBE_WATCHLIST:1,PROTOCOL_COMPANION_NA:0};
const NYGC_GENE_TO_ID = {ATG4B:'EALS-034',KALRN:'EALS-035',PTPRT:'EALS-036',CELF5:'EALS-037',PRUNE2:'EALS-038',PFKP:'EALS-039',TRAPPC12:'EALS-040',ELK1:'EALS-041',DLGAP1:'EALS-042'};
let selectedId = 'EALS-001';
let selectedIvOrd = 0;
let activeTab = 'home';
let activeQuick = 'ALL';
let activeEpi = 'ALL';
let activeLens = 'ALL';
let activeUpdCat = 'ALL';
let dossierFromPortfolio = false;
let pendingDossierSec = '';
let pendingScrollId = '';
let pendingScrollY = null;
let isRestoringHistory = false;
let historyInitialized = false;
let lastSelHidden = false;
let lastDetailCandId = '';
let lastDetailIvOrd = 0;
const expandedDetailGates = {};

function scrollRowInPane(boxId, itemSel){
  try {
    const box = document.getElementById(boxId);
    if(!box || !box.querySelector) return;
    const item = box.querySelector(itemSel);
    const wrap = (box.tagName && String(box.tagName).toUpperCase() === 'TBODY')
      ? ((box.closest && box.closest('.overflow-y-auto')) || (box.parentElement && box.parentElement.parentElement) || box.parentElement)
      : box;
    if(!item || !wrap || wrap.scrollHeight <= wrap.clientHeight) return;
    const wRect = wrap.getBoundingClientRect(), iRect = item.getBoundingClientRect();
    const relTop = (iRect.top - wRect.top) + wrap.scrollTop;
    wrap.scrollTop = Math.max(0, Math.round(relTop - (wrap.clientHeight - iRect.height) / 2));
  } catch(_e) {}
}

function scrollViewportTo(elId, smooth=false){
  try {
    if(typeof window === 'undefined' || !window.scrollTo) return;
    if(!elId){ window.scrollTo(0, 0); return; }
    const el = document.getElementById(elId);
    if(!el || !el.getBoundingClientRect){ window.scrollTo(0, 0); return; }
    let stickyPad = (window.innerWidth && window.innerWidth < 768) ? 68 : 14;
    if(String(elId).startsWith('sec-') && (!window.innerWidth || window.innerWidth >= 768)){
      const tocEl = document.querySelector('#view-dossiers .sec-toc, main .sec-toc');
      if(tocEl && tocEl.offsetParent){
        stickyPad = Math.ceil(tocEl.getBoundingClientRect().height + 20);
      }
    }
    const topY = Math.max(0, Math.round(el.getBoundingClientRect().top + (window.scrollY || window.pageYOffset || 0) - stickyPad));
    window.scrollTo({top: topY, left: 0, behavior: smooth ? 'smooth' : 'auto'});
  } catch(_e) {
    try { window.scrollTo(0, 0); } catch(_e2) {}
  }
}

function syncResetCta(barId, btnSelector, active){
  if(typeof document === 'undefined') return;
  const bar = document.getElementById(barId);
  if(!bar) return;
  const btn = bar.querySelector(btnSelector);
  if(!btn) return;
  btn.textContent = active ? '\u21BA Reset' : 'Reset';
  btn.setAttribute('data-filter-active', active ? 'true' : 'false');
  btn.className = active
    ? 'px-2.5 py-1.5 rounded border border-[var(--warning)] bg-[var(--content)] text-[var(--warning)] font-semibold text-xs cursor-pointer shadow-sm whitespace-nowrap'
    : 'px-2.5 py-1.5 rounded border border-[var(--border)] text-[var(--muted-foreground)] hover:text-[var(--foreground)] text-xs cursor-pointer whitespace-nowrap';
}

function valOf(id, fb=''){ const el = document.getElementById(id); const v = el ? String(el.value || '') : ''; return v || fb; }
function setValOf(id, v){ const el = document.getElementById(id); if(el && v !== undefined && v !== null) el.value = v; }

function defaultHashForCurrentState(){
  if(activeTab === 'home') return '#home';
  if(activeTab === 'portfolio') return '#portfolio';
  if(activeTab === 'dossiers') return '#dossier/' + encodeURIComponent((typeof dossierId !== 'undefined' && dossierId) ? dossierId : (selectedId || 'EALS-001'));
  if(activeTab === 'intervals'){
    const iq = valOf('iv-search').trim();
    return iq ? '#intervals/' + encodeURIComponent(iq) : '#intervals';
  }
  if(activeTab === 'trials'){
    const tq = valOf('tr-search').trim();
    if(tq) return '#trials/' + encodeURIComponent(tq);
    const tfv = valOf('tr-filter', 'ALL');
    const hasHit = Boolean(document.querySelector('#tr-tbody tr[data-trial-select]'));
    const allTr = (typeof getAllTrials === 'function') ? getAllTrials() : ((typeof DATA_TRIALS !== 'undefined') ? DATA_TRIALS : []);
    if(tfv === 'INTL'){
      const firstIntl = allTr.find(t => t && t.reg && t.reg !== 'ClinicalTrials.gov');
      if(hasHit && typeof selectedTrialNct !== 'undefined' && selectedTrialNct && (!firstIntl || selectedTrialNct !== firstIntl.nct)){
        return '#trials/' + encodeURIComponent(selectedTrialNct);
      }
      return '#trials/intl';
    }
    if(hasHit && typeof selectedTrialNct !== 'undefined' && selectedTrialNct && allTr.length && selectedTrialNct !== allTr[0].nct){
      return '#trials/' + encodeURIComponent(selectedTrialNct);
    }
    return '#trials';
  }
  if(activeTab === 'replication'){
    const rq = valOf('rep-search').trim();
    if(typeof repMode !== 'undefined' && repMode === 'evidence' && rq) return '#replication/cand/' + encodeURIComponent(rq);
    if(typeof selectedRepKey !== 'undefined' && selectedRepKey && selectedRepKey !== 'FLAGSHIP-EALS-001') return '#replication/' + encodeURIComponent(selectedRepKey);
    return '#replication';
  }
  if(activeTab === 'updates'){
    const uq = valOf('upd-search').trim();
    if(uq) return '#updates/' + encodeURIComponent(uq);
    if(typeof activeUpdScope !== 'undefined' && activeUpdScope !== 'ALL') return '#updates/scope/' + encodeURIComponent(activeUpdScope);
    if(typeof activeUpdRel !== 'undefined' && activeUpdRel !== 'ALL') return '#updates/rel/' + encodeURIComponent(activeUpdRel);
    if(typeof selectedUpdId !== 'undefined' && selectedUpdId && typeof DATA_UPDATES !== 'undefined' && DATA_UPDATES.length && selectedUpdId !== DATA_UPDATES[0].id){
      return '#updates/' + encodeURIComponent(selectedUpdId);
    }
    return '#updates';
  }
  return '#home';
}

function buildHistorySnapshot(targetHash){
  const ivL = document.getElementById('iv-leads');
  return {
    tab: activeTab, selectedId: selectedId,
    dossierId: (typeof dossierId !== 'undefined' ? dossierId : selectedId),
    dossierFromPortfolio: dossierFromPortfolio,
    dossierSlice: (typeof dossierSlice !== 'undefined' ? dossierSlice : 'ALL'),
    dossierLens: (typeof dossierLens !== 'undefined' ? dossierLens : 'ALL'),
    activeQuick: activeQuick, activeEpi: activeEpi, activeLens: activeLens,
    pSearch: valOf('p-search'), pOrigin: valOf('p-origin','ALL'), pDec: valOf('p-dec','ALL'), pTier: valOf('p-tier','ALL'), pWs: valOf('p-ws','ALL'), pSort: valOf('p-sort','rank'),
    homeContrastPage: homeContrastPage,
    homeContrastOpenIdx: homeContrastOpenIdx,
    homeDigestFilter: (typeof homeDigestFilter !== 'undefined' ? homeDigestFilter : 'ALL'),
    activeUpdCat: activeUpdCat,
    activeUpdScope: (typeof activeUpdScope !== 'undefined' ? activeUpdScope : 'ALL'),
    activeUpdRel: (typeof activeUpdRel !== 'undefined' ? activeUpdRel : 'ALL'),
    selectedUpdId: (typeof selectedUpdId !== 'undefined' ? selectedUpdId : ''),
    updReturnDossier: (typeof updReturnDossier !== 'undefined' ? updReturnDossier : ''),
    updReturnTab: (typeof updReturnTab !== 'undefined' ? updReturnTab : ''),
    updSearch: valOf('upd-search'),
    ivSearch: valOf('iv-search'), ivStatus: valOf('iv-status','ALL'), ivOrigin: valOf('iv-origin','ALL'), ivLeads: Boolean(ivL && ivL.checked), selectedIvOrd: selectedIvOrd,
    repMode: (typeof repMode !== 'undefined' ? repMode : 'runs'),
    selectedRepKey: (typeof selectedRepKey !== 'undefined' ? selectedRepKey : 'FLAGSHIP-EALS-001'),
    repSearch: valOf('rep-search'), repFilter: valOf('rep-filter','ALL'),
    repReturnDossier: (typeof repReturnDossier !== 'undefined' ? repReturnDossier : ''),
    repReturnTab: (typeof repReturnTab !== 'undefined' ? repReturnTab : 'dossiers'),
    selectedTrialNct: (typeof selectedTrialNct !== 'undefined' ? selectedTrialNct : ''),
    trialSort: (typeof trialSort !== 'undefined' ? trialSort : 'relevance'),
    trSearch: valOf('tr-search'), trFilter: valOf('tr-filter','ALL'), trScope: valOf('tr-scope','ALL'),
    trialReturnDossier: (typeof trialReturnDossier !== 'undefined' ? trialReturnDossier : ''),
    trialReturnTab: (typeof trialReturnTab !== 'undefined' ? trialReturnTab : ''),
    scrollY: (historyInitialized && typeof window !== 'undefined' ? Math.round(window.scrollY || window.pageYOffset || 0) : 0),
    hash: targetHash
  };
}

function commitHistory(mode='push', explicitHash=''){
  if(isRestoringHistory || mode === 'none') return;
  try {
    if(location.protocol !== 'http:' && location.protocol !== 'https:') return;
    const nextHash = explicitHash || defaultHashForCurrentState();
    const curHash = (!location.hash || location.hash === '#') ? '#home' : location.hash;
    const url = (nextHash === '#home' && (!location.hash || location.hash === '#'))
      ? (location.pathname + location.search)
      : nextHash;
    const snap = buildHistorySnapshot(nextHash);
    if(!historyInitialized || mode === 'replace' || curHash === nextHash){
      history.replaceState(snap, '', url);
      historyInitialized = true;
    } else {
      history.pushState(snap, '', url);
      historyInitialized = true;
    }
  } catch(_e) {}
}

function esc(s){return String(s??'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');}
function decBadge(d, id='', epi=''){
  if(d==='KEEP_CORE') return '<span class="px-1.5 py-0.5 rounded font-mono font-semibold text-[var(--success)] border border-[var(--success)] text-xs whitespace-nowrap" title="Causal human ALS genetics and/or human TDP-43 pathology + functional rescue">Keep &middot; Core</span>';
  if(d==='KEEP_EXPLORATORY_UNPROVEN') return '<span class="px-1.5 py-0.5 rounded font-mono text-[var(--warning)] border border-[var(--warning)] text-xs whitespace-nowrap" title="Untested preclinical/biofluid triage queue; prospective Go/No-Go test required">Keep &middot; Exploratory</span>';
  if(d==='RECLASSIFY_BENCHMARK_OR_BIOMARKER'){
    if(id==='EALS-013'||id==='EALS-032') return '<span class="px-1.5 py-0.5 rounded font-mono text-[var(--primary)] border border-[var(--primary)] text-xs whitespace-nowrap" title="Established clinical ALS standard-of-care & in vitro screen calibration benchmark">SOC Benchmark</span>';
    if(id==='EALS-003') return '<span class="px-1.5 py-0.5 rounded font-mono text-[var(--primary)] border border-[var(--primary)] text-xs whitespace-nowrap" title="Established human physiological Kv7.2/7.3 pharmacodynamic reference (commercially withdrawn drug)">Clinical PD Reference</span>';
    if(id==='EALS-017') return '<span class="px-1.5 py-0.5 rounded font-mono text-[var(--primary)] border border-dashed border-[var(--primary)] text-xs whitespace-nowrap" title="Pre-validation candidate CSF biomarker panel (rs3831317-genotyped; individual symptomatic associations)">Candidate CSF Panel</span>';
    if(epi==='CANDIDATE_BIOMARKER'||id==='EALS-043'||id==='EALS-044'||id==='EALS-045') return '<span class="px-1.5 py-0.5 rounded font-mono text-[var(--primary)] border border-dashed border-[var(--primary)] text-xs whitespace-nowrap" title="Pre-validation untargeted CSF proteomic candidate marker requiring targeted PRM / immunoassay bridging">Candidate CSF Marker</span>';
    return '<span class="px-1.5 py-0.5 rounded font-mono text-[var(--primary)] border border-[var(--primary)] text-xs whitespace-nowrap" title="Established clinical benchmark or fluid staging biomarker">Benchmark</span>';
  }
  if(epi==='DEPRIORITIZED_TESTED_REGIMEN') return '<span class="px-1.5 py-0.5 rounded font-mono text-[var(--error)] border border-dashed border-[var(--error)] text-xs whitespace-nowrap" title="Tested regimen deprioritized based on negative biomarker, combination, or sensitivity outcomes and exposure margins (distinct from target falsification)">Drop &middot; Deprioritized</span>';
  return '<span class="px-1.5 py-0.5 rounded font-mono text-[var(--error)] border border-[var(--error)] text-xs whitespace-nowrap" title="Deprioritized strictly for the tested population, regimen, exposure, and endpoint based on human RCT futility, CNS exposure/safety limits, or assay confounding">Drop &middot; Excluded</span>';
}
function isTopPriorityTier(t){ return t==='TIER_1_ACTIONABLE_NOW' || t==='TIER_2_FOCUSED_GATE_FIRST'; }
function tierBandPrefix(t){
  if(t==='TIER_1_ACTIONABLE_NOW') return 'T1';
  if(t==='TIER_2_FOCUSED_GATE_FIRST') return 'T2';
  if(t==='TIER_3_EXPLORATORY_DISCOVERY') return 'T3';
  if(t==='TIER_4_PARKED_INSUFFICIENT_EVIDENCE') return 'T4';
  if(t==='COMPANION_PROTOCOL_ONLY') return 'PD';
  if(t==='BIOMARKER_BENCHMARK_ONLY') return 'BM';
  return 'EX';
}
function tdlBadge(tdl){
  const col = tdl==='Tclin' ? 'text-[var(--success)] border-[var(--success)]' : (tdl==='Tchem' ? 'text-[var(--primary)] border-[var(--primary)]' : 'text-[var(--muted-foreground)] border-[var(--border)]');
  return `<span class="px-1.5 py-0.5 rounded font-mono font-semibold border ${col} text-xs whitespace-nowrap" title="NIH Illuminating the Druggable Genome Target Development Level">IDG ${esc(tdl)}</span>`;
}
function tsaSubBadge(tsa){
  if(tsa==='LOW_CONSTRAINT') return '<span class="px-1.5 py-0.5 rounded font-mono font-semibold text-[var(--success)] border border-[var(--success)] text-xs whitespace-nowrap" title="Low heterozygous pLoF constraint in gnomAD v4; distinct from biallelic recessive phenotypes">&#10003; Low Het-pLoF Constraint</span>';
  if(tsa==='SELECTIVITY_GATE') return '<span class="px-1.5 py-0.5 rounded font-mono font-semibold text-[var(--warning)] border border-[var(--warning)] text-xs whitespace-nowrap">&#9651; Selectivity / Directionality</span>';
  if(tsa==='SYSTEMIC_IMMUNE') return '<span class="px-1.5 py-0.5 rounded font-mono font-semibold text-[var(--error)] border border-[var(--error)] text-xs whitespace-nowrap">&#9888; Systemic Sepsis / SLE Risk</span>';
  return '<span class="px-1.5 py-0.5 rounded font-mono font-semibold text-[var(--error)] border border-[var(--error)] text-xs whitespace-nowrap">&#9888; Pan-Essential / Lethal</span>';
}
function shortTier(t){return t.replace('TIER_1_ACTIONABLE_NOW','T1 Lead').replace('TIER_2_FOCUSED_GATE_FIRST','T2 Validation').replace('TIER_3_EXPLORATORY_DISCOVERY','T3 Discovery').replace('TIER_4_PARKED_INSUFFICIENT_EVIDENCE','T4 Parked').replace('COMPANION_PROTOCOL_ONLY','PD Protocol').replace('BIOMARKER_BENCHMARK_ONLY','Biomarker/SOC').replace('DROPPED_FALSIFIED_EXCLUDED','Excluded');}
const SHORT_STAGE_MAP = {TRL_6_PH2B_SUBGROUP_BIOLOGIC:'Ph2b Subgrp',TRL_5_HUMAN_ALS_PK_PD_PROVEN:'ALS PK/PD',TRL_4_ACTIVE_PH1_CLASS_OR_NCE:'Ph1 / NCE',TRL_3_PRECLINICAL_SSO_COORDINATE:'Preclin SSO',TRL_2_PRECLINICAL_MODALITY_DISCOVERY:'Preclin Mod',TRL_1_TARGET_TOOL_PROBE_WATCHLIST:'Probe/Watch',PROTOCOL_COMPANION_NA:'N/A'};
function shortTrl(t){return SHORT_STAGE_MAP[t] || 'N/A';}

function resolveActiveQuickMatch(){
  if(activeQuick) return activeQuick;
  const qEl = document.getElementById('p-search');
  if((qEl && qEl.value.trim()) || activeLens !== 'ALL' || activeEpi !== 'ALL') return '';
  const orig = (document.getElementById('p-origin')||{}).value || 'ALL';
  const ws = (document.getElementById('p-ws')||{}).value || 'ALL';
  if(orig !== 'ALL' || ws !== 'ALL') return '';
  const dec = (document.getElementById('p-dec')||{}).value || 'ALL';
  const tier = (document.getElementById('p-tier')||{}).value || 'ALL';
  if(dec === 'ALL' && tier === 'ALL') return 'ALL';
  if(dec === 'ALL' && tier === 'TIER_12') return 'TIER12';
  if(tier === 'ALL' && dec === 'KEEP_CORE') return 'CORE';
  if(tier === 'ALL' && dec === 'KEEP_EXPLORATORY_UNPROVEN') return 'EXPL';
  if(tier === 'ALL' && dec === 'RECLASSIFY_BENCHMARK_OR_BIOMARKER') return 'BENCH';
  if(tier === 'ALL' && dec === 'DROP') return 'DROP';
  return '';
}

function syncKpiHighlight(){
  const qMatch = resolveActiveQuickMatch();
  document.querySelectorAll('.kpi-btn').forEach(btn => {
    const qf = btn.getAttribute('data-quick-filter');
    const st = btn.getAttribute('data-switch-tab');
    const on = (activeTab==='portfolio' && qf && qf===qMatch) || (st && activeTab===st);
    btn.classList.toggle('ring-2', Boolean(on));
    btn.classList.toggle('ring-[var(--primary)]', Boolean(on));
    btn.classList.toggle('bg-[var(--content)]', Boolean(on));
    if(qf) btn.setAttribute('aria-pressed', (activeTab==='portfolio' && qf===qMatch) ? 'true' : 'false');
  });
}

function renderLensBar(){
  const box = document.getElementById('p-lens-bar');
  if(!box || typeof DATA_LENSES === 'undefined') return;
  box.innerHTML = DATA_LENSES.map(l => {
    const on = activeLens === l.k;
    const cls = on
      ? 'bg-[var(--primary)] text-[var(--primary-foreground)] border-[var(--primary)] font-semibold'
      : 'bg-[var(--background)] text-[var(--muted-foreground)] border-[var(--border)] hover:text-[var(--foreground)] hover:border-[var(--primary)]';
    return `<button type="button" data-p-lens="${esc(l.k)}" aria-pressed="${on?'true':'false'}" class="px-2 py-0.5 rounded border font-mono text-xs shrink-0 whitespace-nowrap cursor-pointer ${cls}">${esc(l.lbl)}</button>`;
  }).join('');
}

function shortMod(s){
  const raw = String(s || '');
  const leadM = /(#\\d+)/.exec(raw);
  const tag = leadM ? (' (' + leadM[1] + ')') : '';
  let fm = formatModality(raw)
    .replace(/^Dropped \\([^)]+\\):\\s*/, 'Dropped: ')
    .replace(/^Reference Benchmark:\\s*/, '')
    .replace(/\\bchr[0-9XY]+:[0-9.\\-+()_A-Za-z]+/g, '')
    .replace(/\\([^)]*\\)/g, '');
  fm = fm.split(/\\s+(?:Promoted|Exon-5\\s+Inclusion|Promoting|skipping|blocking|pending|across|inside|in\\s+unstratified|with|at|gating|evaluating|&\\s+dendritic-loss|vs\\b|or\\s+Preiss-Handler|and\\s+Synaptic)/i)[0];
  fm = fm.replace(/\\bNAD\\b(?!\\+)/g, 'NAD+').replace(/\\s{2,}/g, ' ').replace(/^[,;:\\s-]+|[,;:\\s-]+$/g, '');
  if(tag && !fm.includes(leadM[1])) fm += tag;
  return fm;
}

let homeContrastPage = 0;
let homeContrastOpenIdx = -1;
function renderHomeContrastsPreview(){
  const box = document.getElementById('home-contrasts-strip');
  if(!box || typeof DATA_CONTRASTS === 'undefined' || !DATA_CONTRASTS.length) return;
  const total = DATA_CONTRASTS.length;
  const showAll = (homeContrastPage === 'ALL');
  const page = showAll ? 0 : Math.max(0, Math.min(Math.ceil(total / 3) - 1, Number(homeContrastPage) || 0));
  const slice = showAll ? DATA_CONTRASTS : DATA_CONTRASTS.slice(page * 3, page * 3 + 3);
  const startIdx = showAll ? 0 : (page * 3);
  const pageBtns = [
    ['0', '1–3'],
    ['1', '4–6'],
    ['2', '7–9'],
    ['ALL', 'All ' + total],
  ].map(([val, lbl]) => {
    const on = showAll ? (val === 'ALL') : (String(page) === val);
    const cls = on
      ? 'bg-[var(--primary)] text-[var(--primary-foreground)] border-[var(--primary)] font-semibold'
      : 'bg-[var(--background)] text-[var(--muted-foreground)] border-[var(--border)] hover:border-[var(--primary)] hover:text-[var(--foreground)]';
    return `<button type="button" data-home-contrast-page="${val}" aria-pressed="${on ? 'true' : 'false'}" class="px-2 py-0.5 rounded border font-mono text-xs cursor-pointer transition whitespace-nowrap">${lbl}</button>`.replace('class="', 'class="' + cls + ' ');
  }).join('');
  const splitSents = raw => {
    const s = String(raw || '').trim();
    if(!s) return [];
    const out = [];
    let depth = 0, start = 0;
    for(let j = 0; j < s.length - 1; j++){
      const ch = s[j];
      if(ch === '(' || ch === '[') depth++;
      else if((ch === ')' || ch === ']') && depth > 0) depth--;
      else if(depth === 0 && (ch === '.' || ch === '!' || ch === '?') && s[j + 1] === ' ' && (j - start) >= 22){
        const pre = s.slice(Math.max(0, j - 6), j + 1);
        if(!/(?:et al|vs|cf|Fig|Figs|Suppl|Dr|No|e\\.g|i\\.e)\\.$/.test(pre) && /[A-Z0-9]/.test(s[j + 2] || '')){
          out.push(s.slice(start, j + 1).trim());
          start = j + 2;
        }
      }
    }
    const tail = s.slice(start).trim();
    if(tail) out.push(tail);
    return out;
  };
  const renderBulletOrPara = (raw, ctx, txtCls) => {
    const sents = splitSents(raw);
    if(sents.length <= 1) return `<p class="${txtCls} leading-relaxed">${escLink(raw, ctx)}</p>`;
    return `<ul class="list-disc pl-4 space-y-1.5 ${txtCls} leading-relaxed">${sents.map(st => `<li>${escLink(st, ctx)}</li>`).join('')}</ul>`;
  };
  const mkPills = row => row.ids.map(cid => {
    const cp = DATA_PORT.find(x => x.id === cid);
    const sLbl = cp ? (cp.sym || cp.name).split(/[\\s(/]/)[0] : '';
    return `<button type="button" data-open-dossier="${esc(cid)}" title="${cp ? esc('#' + cp.rk + ' ' + cp.name + ' (' + cid + ')') : esc(cid)}" class="px-1.5 py-0.5 rounded bg-[var(--card)] border border-[var(--border)] hover:border-[var(--primary)] font-mono font-semibold text-[var(--link)] text-xs cursor-pointer whitespace-nowrap">${sLbl ? esc(sLbl) + ' &middot; ' : ''}${esc(cid)} &rarr;</button>`;
  }).join(' ');
  const rowsHtml = [];
  for(let rOff = 0; rOff < slice.length; rOff += 3){
    const chunk = slice.slice(rOff, rOff + 3);
    let trayHtml = '';
    const cardsHtml = chunk.map((row, ci) => {
      const gIdx = startIdx + rOff + ci;
      const num = gIdx + 1;
      const isOpen = (homeContrastOpenIdx === gIdx);
      const pills = mkPills(row);
      const naiveTxt = row.naive_short || row.naive;
      const findingTxt = row.finding_short || row.finding;
      const cardSurface = isOpen
        ? 'bg-[var(--content)] border-[var(--primary)]'
        : 'bg-[var(--background)] border-[var(--card-border)]';
      if(isOpen){
        const ctx = row.ids[0] || 'EALS-030';
        trayHtml = `<div id="home-contrast-tray" class="p-3.5 rounded-lg bg-[var(--background)] border border-[var(--primary)] space-y-2.5 text-xs">
          <div class="flex flex-wrap items-center justify-between gap-2 pb-2 border-b border-[var(--card-border)]">
            <div class="flex flex-wrap items-center gap-2 min-w-0">
              <span class="font-mono font-bold text-[var(--primary)]">Insight ${num}</span>
              <span class="font-semibold text-[var(--foreground)]">${esc(row.domain)}</span>
              <span class="flex flex-wrap gap-1">${pills}</span>
            </div>
            <button type="button" data-home-contrast-close="1" class="px-2 py-0.5 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs text-[var(--muted-foreground)] hover:text-[var(--foreground)] cursor-pointer whitespace-nowrap shrink-0">Close &times;</button>
          </div>
          <p class="text-xs text-[var(--muted-foreground)] leading-relaxed"><strong class="font-mono text-[var(--muted-foreground)]">${String(row.naive || '').trim().endsWith('?') ? 'Key question:' : 'Field assumption:'}</strong> ${escLink(row.naive, ctx)}</p>
          <div class="grid grid-cols-1 md:grid-cols-2 gap-3 pt-1">
            <div class="space-y-1.5">
              <div class="font-mono font-semibold text-[var(--primary)]">Verified evidence</div>
              ${renderBulletOrPara(row.finding, ctx, 'text-[var(--foreground)]')}
            </div>
            <div class="space-y-1.5 md:pl-3 md:border-l md:border-[var(--card-border)]">
              <div class="font-mono font-semibold text-[var(--success)]">Validation rule</div>
              ${renderBulletOrPara(row.gate, ctx, 'text-[var(--muted-foreground)]')}
            </div>
          </div>
        </div>`;
      }
      const cp0 = row.ids && row.ids.length ? DATA_PORT.find(x => x.id === row.ids[0]) : null;
      const leadVerdict = cp0 ? decBadge(cp0.dec, cp0.id, cp0.epi) : '';
      const qLbl = String(naiveTxt || '').trim().endsWith('?') ? 'Question:' : 'Assumed:';
      return `<article class="p-2.5 rounded-lg border ${cardSurface} flex flex-col justify-between gap-2 text-xs transition">
        <div class="space-y-1.5">
          <div class="flex flex-wrap items-center justify-between gap-1.5">
            <h3 class="font-semibold text-[var(--foreground)] leading-snug"><span class="font-mono text-[var(--primary)] mr-1">Insight ${num} &middot;</span>${esc(row.domain)}</h3>
            <div class="flex flex-wrap gap-1">${pills}</div>
          </div>
          <p class="text-xs text-[var(--muted-foreground)] leading-snug"><strong class="font-mono text-[var(--muted-foreground)]">${qLbl}</strong> ${esc(naiveTxt)}</p>
          <p class="text-xs text-[var(--foreground)] leading-snug"><strong class="font-mono text-[var(--primary)]">Verified:</strong> ${esc(findingTxt)}</p>
        </div>
        <div class="flex flex-wrap items-center justify-between gap-1.5 pt-1">
          <button type="button" data-home-contrast-toggle="${gIdx}" aria-expanded="${isOpen ? 'true' : 'false'}" class="font-mono text-xs ${isOpen ? 'text-[var(--primary)] font-semibold' : 'text-[var(--link)]'} hover:underline cursor-pointer">${isOpen ? '&#9662; Hide details' : '&#9656; Details &amp; validation rule'}</button>
          ${leadVerdict}
        </div>
      </article>`;
    }).join('');
    rowsHtml.push(`<div class="space-y-2.5"><div class="grid grid-cols-1 md:grid-cols-3 gap-2.5">${cardsHtml}</div>${trayHtml}</div>`);
  }
  box.innerHTML = `
    <div class="flex flex-wrap items-center justify-between gap-2">
      <div class="flex flex-wrap items-center gap-2 min-w-0">
        <span class="px-1.5 py-0.5 rounded bg-[var(--background)] border border-[var(--primary)] text-[var(--primary)] font-mono font-semibold text-xs shrink-0">HIGHEST-VALUE FINDINGS</span>
        <h2 class="text-sm font-semibold text-[var(--foreground)]">Field Assumptions vs. Verified Cross-Portfolio Evidence</h2>
      </div>
      <div class="flex flex-wrap items-center gap-1.5 shrink-0">
        <div class="flex items-center gap-1" role="group" aria-label="Browse highest-value findings">${pageBtns}</div>
        <button type="button" data-switch-tab="portfolio" class="px-2 py-0.5 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs text-[var(--link)] cursor-pointer whitespace-nowrap">Triage Table &rarr;</button>
      </div>
    </div>
    <div class="space-y-2.5">${rowsHtml.join('')}</div>`;
}

function renderPortfolio(){
  renderLensBar();
  const qRaw = document.getElementById('p-search').value.trim();
  const q = qRaw.toLowerCase();
  const orig = document.getElementById('p-origin').value;
  const dec = document.getElementById('p-dec').value;
  const tier = document.getElementById('p-tier').value;
  const ws = (document.getElementById('p-ws')||{}).value || 'ALL';
  const sortBy = document.getElementById('p-sort').value;
  const lensObj = (activeLens !== 'ALL' && typeof DATA_LENSES !== 'undefined') ? DATA_LENSES.find(x => x.k === activeLens) : null;
  const matchMeta = {};
  let rows = DATA_PORT.filter(r => {
    if(lensObj && !lensObj.ids.includes(r.id)) return false;
    if(orig!=='ALL' && r.sub!==orig) return false;
    if(dec==='BENCH_EST' && (r.dec!=='RECLASSIFY_BENCHMARK_OR_BIOMARKER' || r.epi!=='ESTABLISHED_BENCHMARK')) return false;
    else if(dec==='BENCH_CAND' && (r.dec!=='RECLASSIFY_BENCHMARK_OR_BIOMARKER' || r.epi!=='CANDIDATE_BIOMARKER')) return false;
    else if(dec==='DROP_CLIN' && (r.dec!=='DROP' || r.epi!=='FALSIFIED_CLINICAL')) return false;
    else if(dec==='DROP_PK' && (r.dec!=='DROP' || r.epi!=='FALSIFIED_PK_SAFETY')) return false;
    else if(dec==='DROP_DEP' && (r.dec!=='DROP' || r.epi!=='DEPRIORITIZED_TESTED_REGIMEN')) return false;
    else if(dec==='DROP_ART' && (r.dec!=='DROP' || r.epi!=='ARTIFACT_CONFOUNDED')) return false;
    else if(dec!=='ALL' && !dec.startsWith('DROP_') && !dec.startsWith('BENCH_') && r.dec!==dec) return false;
    if(activeEpi!=='ALL' && r.epi!==activeEpi) return false;
    if(tier==='TIER_12' && r.tier!=='TIER_1_ACTIONABLE_NOW' && r.tier!=='TIER_2_FOCUSED_GATE_FIRST') return false;
    if(tier==='BIO_AND_CAL' && r.tier!=='BIOMARKER_BENCHMARK_ONLY' && r.tier!=='COMPANION_PROTOCOL_ONLY') return false;
    if(tier!=='ALL' && tier!=='TIER_12' && tier!=='BIO_AND_CAL' && r.tier!==tier) return false;
    if(ws!=='ALL' && r.ws!==ws) return false;
    if(!qRaw){ matchMeta[r.id] = {tier: 9}; return true; }
    const sumObj = (typeof DATA_SUM !== 'undefined' && DATA_SUM[r.id]) ? DATA_SUM[r.id] : null;
    const sumTxt = sumObj ? ((sumObj.hyp || '') + ' ' + (sumObj.edge_text || '') + ' ' + sumObj.verdict + ' ' + sumObj.sub + ' ' + sumObj.proves + ' ' + sumObj.disproves) : '';
    const subTxt = DATA_SUB.filter(sn => sn.par === r.id).map(sn => sn.id + ' ' + sn.gene + ' ' + sn.role + ' ' + sn.vlbl + ' ' + sn.vbody).join(' ');
    const m = matchCandidateQuery(r, qRaw, humanizeEnum(r.basis||'') + ' ' + sumTxt + ' ' + subTxt);
    if(!m.ok) return false;
    matchMeta[r.id] = m;
    return true;
  });
  const hurdleKey = r => r.tier==='DROPPED_FALSIFIED_EXCLUDED'?99:(r.tier==='BIOMARKER_BENCHMARK_ONLY'?98:(r.tier==='COMPANION_PROTOCOL_ONLY'?97:r.hcnt));
  const baseCmp = (a, b) => {
    if(sortBy==='bio') return a.brk - b.brk;
    if(sortBy==='whitespace') return a.wrk - b.wrk;
    if(sortBy==='trl') return (TRL_NUM[b.trl]-TRL_NUM[a.trl])||(a.rk-b.rk);
    if(sortBy==='hurdles') return (hurdleKey(a)-hurdleKey(b))||(a.rk-b.rk);
    return a.rk - b.rk;
  };
  rows.sort((a, b) => qRaw ? (((matchMeta[a.id]||{}).tier||9) - ((matchMeta[b.id]||{}).tier||9)) || baseCmp(a, b) : baseCmp(a, b));
  const epiNote = activeEpi !== 'ALL' ? ` \u00b7 ${humanizeEnum(activeEpi)}` : '';
  const lensNote = lensObj ? ` \u00b7 ${lensObj.lbl.split(' \u00b7 ')[0]}` : '';
  const countStr = `${rows.length} / ${DATA_PORT.length}${epiNote}${lensNote}`;
  const pcMob = document.getElementById('p-count');
  if(pcMob) pcMob.textContent = countStr;
  const pcDesk = document.getElementById('p-count-desk');
  if(pcDesk) pcDesk.textContent = countStr;
  const mobFBtn = document.getElementById('p-mob-filters-btn');
  if(mobFBtn){
    const nAdv = [orig!=='ALL', dec!=='ALL', tier!=='ALL', ws!=='ALL', activeEpi!=='ALL', activeLens!=='ALL', sortBy!=='rank'].filter(Boolean).length;
    const isExp = mobFBtn.getAttribute('aria-expanded') === 'true';
    mobFBtn.innerHTML = (nAdv ? `Filters (${nAdv})` : 'Filters') + (isExp ? ' &#9652;' : ' &#9662;');
  }
  if(!DATA_PORT.some(x=>x.id===selectedId)) selectedId = DATA_PORT[0].id;
  const selHidden = !rows.some(r=>r.id===selectedId);
  document.getElementById('p-tbody').innerHTML = rows.length ? rows.map(r => {
    const active = r.id===selectedId ? 'bg-[var(--content)]' : 'hover:bg-[var(--content)]';
    const dosBtn = DATA_MONOGRAPHS[r.id]
      ? `<button type="button" data-open-dossier="${esc(r.id)}" class="px-2 py-0.5 rounded bg-[var(--primary)] text-[var(--primary-foreground)] font-mono font-semibold text-xs cursor-pointer">Monograph &rarr;</button>`
      : `<button type="button" data-open-dossier="${esc(r.id)}" class="px-2 py-0.5 rounded border border-[var(--border)] hover:border-[var(--primary)] text-[var(--link)] font-mono text-xs cursor-pointer">Dossier &rarr;</button>`;
    const topTier = isTopPriorityTier(r.tier);
    const bandTag = tierBandPrefix(r.tier);
    const wsShort = (typeof shortWhitespace === 'function') ? shortWhitespace(r.ws) : '';
    const prioDisp = r.rkt ? `=${r.rkc}` : `#${r.rk}`;
    const evidDisp = r.brkt ? `=${r.brkc}` : `#${r.brk}`;
    const rkPrimary = sortBy==='bio'
      ? `${evidDisp}`
      : (sortBy==='whitespace'
          ? (wsShort ? `<span class="font-semibold text-[var(--foreground)]">${bandTag}<span class="md:hidden"> &middot; ${esc(wsShort)}</span></span>` : `<span>${bandTag}</span>`)
          : (topTier ? `<span class="font-semibold text-[var(--foreground)]">${prioDisp}</span>` : `<span>${bandTag}</span>`));
    const rkSecondary = sortBy==='trl'
      ? `<div class="text-xs font-semibold text-[var(--primary)]">${esc(shortTrl(r.trl))}</div>`
      : (sortBy==='whitespace'
          ? (wsShort ? `<div class="text-xs font-semibold text-[var(--primary)]">Evid ${evidDisp}</div>` : '')
          : ((topTier || r.dec === 'KEEP_EXPLORATORY_UNPROVEN')
              ? `<div class="text-xs font-semibold text-[var(--primary)]">${sortBy==='bio' ? (topTier ? 'Prio '+prioDisp : bandTag) : 'Evid '+evidDisp}</div>`
              : ''));
    const wsMetaLbl = (typeof WHITESPACE_META !== 'undefined' && WHITESPACE_META[r.ws]) ? WHITESPACE_META[r.ws].label : 'Benchmarks & Excluded';
    const tieNotePrio = r.rkt ? ` (tied at competition rank =${r.rkc}; accession-ordered row ${r.rk})` : '';
    const tieNoteEvid = r.brkt ? ` (tied at Evidence =${r.brkc}; accession-ordered row ${r.brk})` : '';
    const rkTip = sortBy==='whitespace'
      ? `Whitespace band: ${wsMetaLbl} · Hybrid-1 deterministic position ${r.wrk}/${DATA_PORT.length} (active discovery Tier 2-3 before Tier 4 Parked Watchlist; evidence-first ties) · Evidence #${r.brk}${tieNoteEvid}`
      : (sortBy==='trl'
          ? `Development stage: ${humanizeEnum(r.trl)} · Priority #${r.rk}${tieNotePrio} · Evidence #${r.brk}${tieNoteEvid} · ${wsMetaLbl}`
          : (topTier
              ? `Tier 2 Validation Lead ${prioDisp}${tieNotePrio} · Evidence-First Priority · Deterministic Evidence ${evidDisp}${tieNoteEvid} · ${wsMetaLbl}`
              : `${shortTier(r.tier)} evidence band (deterministic position ${r.rk}/${DATA_PORT.length}; sorted evidence-first by tier, Keep·Core, primary evidence basis, validation steps, and ID; not a cardinal probability score) · Evidence ${evidDisp}${tieNoteEvid} · ${wsMetaLbl}`));
    const wsCell = (typeof whitespaceBadge === 'function' && whitespaceBadge(r.ws, true))
      || '<span class="font-mono text-xs text-[var(--muted-foreground)]">N/A</span>';
    const mSub = (matchMeta[r.id] && matchMeta[r.id].sub) ? matchMeta[r.id].sub : '';
    const matchedSub = q ? DATA_SUB.filter(sn => sn.par === r.id && !r.name.toLowerCase().includes(sn.gene.toLowerCase()) && (sn.id === mSub || (sn.gene+' '+sn.id+' '+sn.role).toLowerCase().includes(q))).map(sn => sn.gene) : [];
    const subCnt = DATA_SUB.filter(sn => sn.par === r.id).length;
    const hasNygc = Object.values(NYGC_GENE_TO_ID).includes(r.id);
    const metaChips = [
      matchedSub.length ? `<span class="px-1.5 py-0.5 rounded border border-[var(--primary)] text-[var(--primary)] font-mono text-xs">Includes: ${esc(matchedSub.join(', '))}</span>` : (subCnt ? `<span class="px-1 py-0.5 rounded border border-[var(--border)] text-[var(--muted-foreground)] font-mono text-xs">${subCnt} Subunits</span>` : ''),
      hasNygc ? '<span class="px-1 py-0.5 rounded border border-[var(--border)] text-[var(--muted-foreground)] font-mono text-xs">NYGC 3-Region</span>' : ''
    ].filter(Boolean).join(' ');
    const isSelCand = r.id === selectedId;
    return `<tr tabindex="${isSelCand?'0':'-1'}" data-select-cand="${esc(r.id)}"${isSelCand?' aria-current="true"':''} class="cursor-pointer focus:bg-[var(--content)] ${active}">
      <td class="py-2 px-2 font-mono tabular-nums whitespace-nowrap text-[var(--muted-foreground)]" title="${esc(rkTip)}"><div>${rkPrimary}</div>${rkSecondary}<div class="sm:hidden text-xs text-[var(--muted-foreground)]">${esc(r.id)}</div></td>
      <td class="hidden sm:table-cell py-2 px-1.5 font-mono text-xs text-[var(--muted-foreground)] whitespace-nowrap" title="ExploreALS Accession ${esc(r.id)}">${esc(r.id)}</td>
      <td class="py-2 px-2"><div class="flex flex-wrap items-center gap-1"><strong class="font-bold text-[var(--foreground)]">${esc(r.name)}</strong>${metaChips}</div><div class="text-[var(--muted-foreground)] text-xs">${esc(humanizeEnum(r.sub))}</div></td>
      <td class="py-2 px-1.5">${decBadge(r.dec, r.id, r.epi)}</td>
      <td class="hidden lg:table-cell py-2 px-1.5 text-xs whitespace-nowrap">${esc(shortTier(r.tier))}</td>
      <td class="hidden md:table-cell py-2 px-1.5 whitespace-nowrap">${wsCell}</td>
      <td class="hidden sm:table-cell py-2 px-1.5 font-mono tabular-nums text-right">${r.hcnt}</td>
      <td class="py-2 px-2 text-right whitespace-nowrap">${dosBtn}</td>
    </tr>`;
  }).join('') : `<tr><td colspan="8" class="py-6 px-4 text-center text-[var(--muted-foreground)]">No candidates match active filters. <button type="button" data-reset-filters="1" class="text-[var(--link)] underline font-mono ml-1 cursor-pointer">Reset filters</button></td></tr>`;
  renderDetail(selHidden);
  syncKpiHighlight();
  const pFiltered = Boolean(qRaw || orig !== 'ALL' || dec !== 'ALL' || tier !== 'ALL' || ws !== 'ALL' || activeEpi !== 'ALL' || activeLens !== 'ALL' || sortBy !== 'rank');
  syncResetCta('p-filter-bar', '[data-reset-filters]', pFiltered);
  syncActiveTabHighlights(activeTab);
}

function renderExpandableGate(candId, mode, titleHtml, borderCls, rawStr){
  if(!rawStr) return '';
  if(ENUM_LABELS[rawStr]) return `<div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)] ${borderCls} leading-relaxed break-words">${titleHtml} ${esc(ENUM_LABELS[rawStr])}</div>`;
  const fullHtml = (mode === 'go' || mode === 'kill')
    ? formatGateList(rawStr, candId, mode === 'kill')
    : formatProseParas(rawStr, candId, 'space-y-1.5');
  const shouldClamp = String(rawStr).trim().length >= 420;
  if(!shouldClamp){
    return `<div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)] ${borderCls} space-y-1.5 leading-relaxed break-words"><div>${titleHtml}</div>${fullHtml}</div>`;
  }
  const key = candId + ':' + mode;
  const domId = 'gate-body-' + candId + '-' + mode;
  const isOpen = Boolean(expandedDetailGates[key]);
  const itemCnt = (fullHtml.match(/<li\\b/g) || []).length;
  const moreLbl = itemCnt >= 2 ? `Read all ${itemCnt} items &darr;` : 'Read full details &darr;';
  return `<div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)] ${borderCls} space-y-1.5 leading-relaxed break-words">` +
    `<div>${titleHtml}</div>` +
    `<div id="${esc(domId)}" class="gate-clamp" data-clamped="${isOpen ? 'false' : 'true'}">${fullHtml}</div>` +
    `<button type="button" data-toggle-detail-gate="${esc(key)}" data-more-lbl="${moreLbl}" aria-expanded="${isOpen ? 'true' : 'false'}" aria-controls="${esc(domId)}" class="text-[var(--link)] hover:underline font-mono text-xs cursor-pointer">${isOpen ? 'Collapse &uarr;' : moreLbl}</button>` +
    `</div>`;
}

function syncDetailClamps(){
  if(activeTab !== 'portfolio') return;
  const det = document.getElementById('p-detail');
  if(!det) return;
  const items = [];
  det.querySelectorAll('[data-toggle-detail-gate]').forEach(btn => {
    const gk = btn.getAttribute('data-toggle-detail-gate') || '';
    const bodyEl = document.getElementById(btn.getAttribute('aria-controls') || '');
    if(!bodyEl) return;
    if(expandedDetailGates[gk]){
      bodyEl.setAttribute('data-clamped', 'false');
      btn.classList.remove('hidden');
      return;
    }
    bodyEl.setAttribute('data-clamped', 'false');
    items.push([btn, bodyEl]);
  });
  if(!items.length) return;
  const heights = items.map(([, bodyEl]) => bodyEl.scrollHeight);
  items.forEach(([btn, bodyEl], i) => {
    const naturalH = heights[i];
    if(naturalH > 0 && naturalH <= 142){
      btn.classList.add('hidden');
    } else {
      bodyEl.setAttribute('data-clamped', 'true');
      btn.classList.remove('hidden');
    }
  });
}

function renderDetail(selHidden=false){
  lastSelHidden = selHidden;
  const r = DATA_PORT.find(x=>x.id===selectedId) || DATA_PORT[0];
  const hiddenBanner = selHidden
    ? `<div class="p-2 rounded bg-[var(--background)] border border-dashed border-[var(--warning)] flex items-center justify-between gap-2 text-xs"><span class="text-[var(--warning)] font-mono">Pinned #${r.rk} ${esc(r.id)} is outside active filter</span><button type="button" data-reset-filters="1" class="text-[var(--link)] underline font-mono cursor-pointer shrink-0">Show all (${DATA_PORT.length})</button></div>`
    : '';
  const w = DATA_MONOGRAPHS[r.id];
  const s = (typeof DATA_SUM !== 'undefined' && DATA_SUM[r.id]) ? DATA_SUM[r.id] : null;
  const isDrop = r.dec === 'DROP';
  const evRows = DATA_EV[r.id] || [];
  const gPills = genePortalPills(r.id);
  const candCis = DATA_CIS.filter(c => c.pid===r.id || c.sc===r.id);
  const leadCis = r.iv!=='NONE' ? DATA_CIS.find(c => c.iv===r.iv) : (candCis[0] || null);
  const candSub = DATA_SUB.filter(x => x.par === r.id);
  const hasNygc = Object.values(NYGC_GENE_TO_ID).includes(r.id);
  let cisBox = '';
  if(leadCis){
    const loP = Math.max(1, Number(leadCis.lo)-250), hiP = Number(leadCis.hi)+250;
    const ensUrl = `https://www.ensembl.org/Homo_sapiens/Location/View?r=${leadCis.chr.replace('chr','')}:${leadCis.lo}-${leadCis.hi}`;
    const atlUrl = `https://deepmind.google.com/science/alphagenome/atlas?q=${leadCis.chr}:${loP}-${hiP}&m=locus&lItems=avi,section:RNA_SEQ,section:SPLICE_JUNCTIONS,section:DNASE`;
    const ucscUrl = `https://genome.ucsc.edu/cgi-bin/hgTracks?db=hg38&position=${leadCis.chr}:${loP}-${hiP}`;
    cisBox = `<div class="p-2 rounded border border-[var(--border)] bg-[var(--background)] space-y-1">
      <div class="flex items-center justify-between gap-1.5 flex-wrap">
        <span class="font-mono font-semibold text-[var(--foreground)]">${r.iv!=='NONE'?'Lead Window':'Target Window'} (${leadCis.len}bp &middot; ${leadCis.tm}&deg;C)</span>
        ${statusBadge(leadCis.st, leadCis)}
      </div>
      <div class="font-mono flex flex-wrap items-center justify-between gap-1.5">
        <span>${mkExtA(ensUrl, esc(leadCis.iv))} &middot; ${mkExtA(atlUrl, 'Atlas &nearr;')} &middot; ${mkExtA(ucscUrl, 'UCSC &nearr;')}</span>
        <button type="button" data-jump-intervals="${esc(r.id)}" class="text-[var(--link)] hover:underline cursor-pointer">Tab 3 (${candCis.length}) &rarr;</button>
      </div>
    </div>`;
  }
  const priorTag = r.prior && r.prior !== 'NONE'
    ? '<span class="px-1 rounded border border-[var(--warning)] text-[var(--warning)] font-mono">&#9671; Modeled Estimate</span>'
    : '<span class="px-1 rounded border border-[var(--success)] text-[var(--success)] font-mono">&#9679; Empirical Data</span>';
  const hList = (r.hurdles && r.hurdles !== 'NONE') ? r.hurdles.split(';').filter(Boolean) : [];
  const compactHurdleLabel = h => formatHurdle(h);
  const hurdles = hList.length
    ? `<div class="flex flex-wrap gap-1 mt-1">${hList.slice(0, 2).map(h => `<span title="${esc(formatHurdle(h))}" class="px-1.5 py-0.5 rounded border border-[var(--border)] bg-[var(--background)] text-xs leading-snug">${esc(compactHurdleLabel(h))}</span>`).join('')}${hList.length > 2 ? `<button type="button" data-open-dossier="${esc(r.id)}" class="px-1.5 py-0.5 rounded border border-dashed border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs text-[var(--link)] cursor-pointer">+${hList.length - 2} more in Report &rarr;</button>` : ''}</div>`
    : '<span class="text-[var(--muted-foreground)] text-xs ml-1">None (Calibration / Biomarker)</span>';
  const previewGateBox = (hdrHtml, bdrCls, txt) => {
    const snip = firstGateSummary(txt);
    if(!snip) return '';
    return `<div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)] ${bdrCls} space-y-1">
      <div class="leading-snug">${hdrHtml}</div>
      <div class="prose-body text-[var(--muted-foreground)] leading-relaxed">${escLink(snip, r.id)}</div>
    </div>`;
  };
  let gateSnap = '';
  if(isDrop){
    const dropTxt = (s && s.triage_v2 && s.triage_v2.disproves_bullets && s.triage_v2.disproves_bullets.length)
      ? (s.triage_v2.disproves_bullets[0][0] + ': ' + s.triage_v2.disproves_bullets[0][1])
      : ((s && s.disproves) ? s.disproves : humanizeEnum(r.epi));
    gateSnap = previewGateBox(`<strong class="font-mono text-[var(--error)]">&#10005; ${esc(humanizeEnum(r.epi))}</strong>`, 'border-l-4 border-l-[var(--error)]', dropTxt);
  } else if(w){
    const goSrc = (w.verdict_box && w.verdict_box.pass_short && w.verdict_box.pass_short.length) ? (w.verdict_box.pass_short[0][0] + ': ' + w.verdict_box.pass_short[0][1]) : w.verdict_box.pass_gate;
    const killSrc = (w.verdict_box && w.verdict_box.kill_short && w.verdict_box.kill_short.length) ? (w.verdict_box.kill_short[0][0] + ': ' + w.verdict_box.kill_short[0][1]) : w.verdict_box.kill_gate;
    gateSnap = `<div class="space-y-2">
      <div><span class="text-[var(--muted-foreground)] font-semibold">Open Validation Steps (${r.hcnt}):</span>${hurdles}</div>
      ${previewGateBox('<strong class="font-mono text-[var(--success)]">&#10003; Lead Go Criterion</strong>', 'border-l-4 border-l-[var(--success)]', goSrc)}
      ${previewGateBox('<strong class="font-mono text-[var(--error)]">&#10005; Lead No-Go Stop</strong>', 'border-l-4 border-l-[var(--error)]', killSrc)}
    </div>`;
  } else {
    const nxtSrc = (s && s.triage_v2 && s.triage_v2.next_short) ? s.triage_v2.next_short : r.nxt;
    gateSnap = `<div class="space-y-2">
      <div><span class="text-[var(--muted-foreground)] font-semibold">Open Validation Steps (${r.hcnt}):</span>${hurdles}</div>
      ${nxtSrc && nxtSrc !== 'NONE' && !nxtSrc.startsWith('NONE_') ? previewGateBox('<strong class="font-mono text-[var(--warning)]">&#9651; Decisive Next Test</strong>', 'border-l-4 border-l-[var(--warning)]', nxtSrc) : ''}
    </div>`;
  }
  const secLinks = [];
  if(w){
    secLinks.push(['sec-cascade', 'Pathogenic Mechanism'], ['sec-evidence-viz', 'Effect Sizes & Diagrams'], ['sec-safety', 'Safety & 3D Structure'], ['sec-5rs', 'Translational Deep Dive']);
  } else {
    secLinks.push(['sec-overview', 'Hypothesis & Verdict'], ['sec-procon', isDrop ? 'Originating Signal vs. Negative Evidence' : 'Evidence Pro / Con']);
  }
  if(candSub.length) secLinks.push(['sec-subunits', `Subunit & Selectivity (${candSub.length})`]);
  if(hasNygc) secLinks.push(['sec-nygc', 'NYGC 3-Region RNA']);
  if(candCis.length) secLinks.push(['sec-cis', `Splice Windows (${candCis.length})`]);
  if(evRows.length) secLinks.push(['sec-ledger', `Primary Evidence (${evRows.length})`]);
  const secBar = secLinks.map(([sid, lbl]) => `<button type="button" data-open-dossier-sec="${esc(r.id)}|${sid}" class="px-1.5 py-0.5 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs text-[var(--link)] cursor-pointer">${esc(lbl)} &rarr;</button>`).join(' ');
  const pubMonoLink = (typeof window !== 'undefined' && window.PUBLIC_WEB_EXPORT && w)
    ? `<a href="./monographs/${esc(r.id)}.html" class="px-2 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] text-[var(--link)] font-mono text-xs shrink-0" title="Open lightweight standalone monograph page">Page &nearr;</a>`
    : '';
  const candUpds = (typeof DATA_UPDATES !== 'undefined') ? DATA_UPDATES.filter(u => u.ids.includes(r.id) || u.ids.some(x => x.startsWith(r.id + '.'))) : [];
  const updDetailBtn = candUpds.length
    ? `<button type="button" data-jump-updates="${esc(r.id)}" aria-label="${candUpds.length} Update${candUpds.length>1?'s':''} for ${esc(r.id)} in Research Log" class="px-2 py-1 rounded border border-[var(--primary)] text-[var(--primary)] font-mono text-xs shrink-0 cursor-pointer" title="View living research updates for ${esc(r.id)}">&#8634; ${candUpds.length} Update${candUpds.length>1?'s':''}</button>`
    : '';
  const candTrials = (typeof getAllTrials === 'function') ? getAllTrials().filter(t => t.eals && t.eals !== 'NONE' && t.eals.split(';').includes(r.id)) : [];
  const trialsDetailBtn = candTrials.length
    ? `<button type="button" data-open-trials="${esc(r.id)}" aria-label="${candTrials.length} Clinical Trial${candTrials.length>1?'s':''} for ${esc(r.id)}" class="px-2 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] text-[var(--link)] font-mono text-xs shrink-0 cursor-pointer" title="Inspect ${candTrials.length} linked clinical trial${candTrials.length>1?'s':''} in Tab 4">${candTrials.length} Trial${candTrials.length>1?'s':''} &rarr;</button>`
    : '';
  const wsChip = (typeof whitespaceBadge === 'function') ? whitespaceBadge(r.ws) : '';
  const crowdChip = (r.crowd && !r.crowd.startsWith('N/A')) ? `<span class="inline-block px-1.5 py-0.5 rounded border border-[var(--border)] font-mono text-xs text-[var(--muted-foreground)] break-words">${escLink(r.crowd, r.id)}</span>` : '';
  const prevBody = document.getElementById('p-detail-body');
  const keepScroll = (prevBody && lastDetailCandId === r.id) ? prevBody.scrollTop : 0;
  lastDetailCandId = r.id;
  document.getElementById('p-detail').innerHTML = `<div class="shrink-0 p-3.5 pb-2.5 border-b border-[var(--card-border)] bg-[var(--card)] space-y-1.5">
      <div class="flex items-center justify-between gap-1.5 flex-wrap">
        <div class="flex items-center gap-1.5 flex-wrap"><span class="font-mono font-bold text-sm" title="${isTopPriorityTier(r.tier) ? `Translational Priority Rank #${r.rk} · Evidence #${r.brk}` : `${esc(shortTier(r.tier))} deterministic row #${r.rk} (not an ordinal probability rank) · Evidence #${r.brk}`}">${isTopPriorityTier(r.tier) ? `#${r.rk}` : `${tierBandPrefix(r.tier)} &middot; Row #${r.rk}`} <span class="font-normal text-xs text-[var(--muted-foreground)]">(Evid #${r.brk})</span> &middot; <span class="text-[var(--muted-foreground)] font-normal">${esc(r.id)}</span></span> ${decBadge(r.dec, r.id, r.epi)} <span class="px-1.5 py-0.5 rounded border border-[var(--border)] font-mono text-xs text-[var(--muted-foreground)] whitespace-nowrap" title="${esc(humanizeEnum(r.tier))}">${esc(shortTier(r.tier))}</span></div>
        <div class="flex items-center gap-1 shrink-0">${trialsDetailBtn}${updDetailBtn}${pubMonoLink}</div>
      </div>
      <div class="text-sm font-semibold leading-snug">${esc(r.name)}</div>
      <div class="flex items-center justify-between gap-2 flex-wrap">
        <span class="font-mono text-xs text-[var(--muted-foreground)]">${gPills || esc(trackLabel(r.trk))}</span>
        <button type="button" data-open-dossier="${esc(r.id)}" class="px-2.5 py-1 rounded bg-[var(--primary)] text-[var(--primary-foreground)] font-mono font-semibold text-xs cursor-pointer">${w?'Open Full Monograph &rarr;':`Open Full Dossier &middot; ${evRows.length} Evid &rarr;`}</button>
      </div>
    </div>
    <div id="p-detail-body" class="p-3.5 pt-2.5 space-y-2 text-xs lg:flex-1 lg:min-h-0 lg:overflow-y-auto">
      ${hiddenBanner}
      ${(wsChip || crowdChip) ? `<div class="flex flex-wrap items-center gap-1.5">${wsChip}${crowdChip}</div>` : ''}
      ${typeof renderEdgeRibbon === 'function' ? renderEdgeRibbon(s, r.id, true) : ''}
      <div class="cq-2 gap-2">
        <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)] space-y-1">
          <div class="text-[var(--muted-foreground)] font-mono">Therapeutic Modality</div>
          <div class="kpi-val font-medium break-words" title="${esc(formatModality(r.mod))}">${esc(shortMod(r.mod) || formatModality(r.mod))}</div>
        </div>
        <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)] space-y-1">
          <div class="text-[var(--muted-foreground)] font-mono">Development Stage &amp; Next Step</div>
          <div class="font-mono font-semibold">${isDrop ? 'Excluded Regimen (N/A)' : esc(humanizeEnum(r.trl))}</div>
          <div class="text-[var(--muted-foreground)] leading-relaxed">${esc(humanizeEnum(r.gate))}</div>
        </div>
        <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)] space-y-1">
          <div class="text-[var(--muted-foreground)] font-mono">Causal Role &amp; Directionality</div>
          <div class="font-medium leading-relaxed">${esc(s ? s.causal : humanizeEnum(r.epi))}</div>
        </div>
        <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)] space-y-1">
          <div class="text-[var(--muted-foreground)] font-mono">Evidence Basis &amp; Modeling</div>
          <div class="leading-relaxed">${esc(humanizeEnum(r.basis))}</div>
          <div class="pt-0.5">${priorTag}</div>
        </div>
      </div>
      ${cisBox}
      ${gateSnap}
      <div class="pt-2 border-t border-[var(--card-border)] space-y-1.5">
        <div class="flex items-center justify-between gap-1 font-mono text-[var(--muted-foreground)]">
          <span>Inside Candidate Report (Tab 2):</span>
          <button type="button" data-jump-rep-cand="${esc(r.id)}" class="text-[var(--link)] hover:underline cursor-pointer">Verify in Tab 5 &rarr;</button>
        </div>
        <div class="flex flex-wrap gap-1">${secBar}</div>
      </div>
    </div>`;
  syncDetailClamps();
  const nextBody = document.getElementById('p-detail-body');
  if(nextBody) nextBody.scrollTop = keepScroll;
}
function selectCand(id, userClick=false){
  selectedId = id;
  dossierId = id;
  renderPortfolio();
  if(userClick){
    const nextBody = document.getElementById('p-detail-body');
    if(nextBody) nextBody.scrollTop = 0;
    commitHistory('replace');
    scrollViewportTo('p-detail', true);
  }
}
function quickFilter(mode){
  const wasPortfolio = (activeTab === 'portfolio');
  const curMatch = resolveActiveQuickMatch();
  const nextMode = (wasPortfolio && mode !== 'ALL' && curMatch === mode) ? 'ALL' : mode;
  activeQuick = nextMode;
  resetPortfolioFilters(false, nextMode);
  if(nextMode==='TIER12') document.getElementById('p-tier').value='TIER_12';
  else if(nextMode==='CORE') document.getElementById('p-dec').value='KEEP_CORE';
  else if(nextMode==='EXPL') document.getElementById('p-dec').value='KEEP_EXPLORATORY_UNPROVEN';
  else if(nextMode==='BENCH') document.getElementById('p-dec').value='RECLASSIFY_BENCHMARK_OR_BIOMARKER';
  else if(nextMode==='DROP') document.getElementById('p-dec').value='DROP';
  if(!wasPortfolio){
    pendingScrollId = 'p-filter-bar';
    switchTab('portfolio', 'push');
  } else {
    renderPortfolio();
    commitHistory('replace');
  }
}
function openWhitespaceQueue(band='OPEN_WHITESPACE'){
  const wasPortfolio = (activeTab === 'portfolio');
  resetPortfolioFilters(false, '');
  const targetBand = band || 'ALL';
  const wsEl = document.getElementById('p-ws');
  if(wsEl) wsEl.value = targetBand;
  const sortEl = document.getElementById('p-sort');
  if(sortEl) sortEl.value = 'whitespace';
  const matching = DATA_PORT.filter(r => targetBand === 'ALL' || r.ws === targetBand).sort((a, b) => a.wrk - b.wrk);
  if(matching.length && !matching.some(r => r.id === selectedId)){
    selectedId = matching[0].id;
    dossierId = selectedId;
  }
  if(!wasPortfolio){
    pendingScrollId = 'p-filter-bar';
    switchTab('portfolio', 'push');
  } else {
    renderPortfolio();
    commitHistory('replace');
  }
}
function resetPortfolioFilters(redraw=true, keepQuick='ALL'){
  activeQuick = keepQuick;
  activeEpi = 'ALL';
  activeLens = 'ALL';
  document.getElementById('p-search').value='';
  document.getElementById('p-origin').value='ALL';
  document.getElementById('p-dec').value='ALL';
  document.getElementById('p-tier').value='ALL';
  const wsEl = document.getElementById('p-ws');
  if(wsEl) wsEl.value='ALL';
  document.getElementById('p-sort').value='rank';
  if(redraw) renderPortfolio();
}
"""

EXPLORER_JS_TABS234 = """
const SHORT_CIS_ROLE = {
  MULTIPLEX_CORE: 'Multiplex Core',
  SINGLE_LOCUS_LEAD: 'Single Lead',
  EXPLORATORY_LOCUS: 'Exploratory',
  EXCLUDED_ALU_REPEAT: 'Alu Excluded'
};
const SHORT_CIS_MODE = {
  INCLUDE_EXON_UPSTREAM_UG: 'Exon-5 Inclusion (UG)',
  INCLUDE_CONSTITUTIVE_EXON: 'Intron-5 (ISS/ISE)',
  INCLUDE_INTRON9_ISS_COMPETITION: 'Intron-9 (ISS/IPA)',
  SKIP_CRYPTIC_EXON: 'Cryptic Exon Skip',
  CRYPTIC_EXON2A_3SS_PAS_BLOCK: "Exon-2a 3'SS & PAS",
  CRYPTIC_CASSETTE_EXON_SKIP: 'Cryptic Cassette Skip',
  CRYPTIC_CASSETTE_MAJOR_3SS_AND_SHARED_EXON: "Major 3'SS + Exonic",
  CRYPTIC_CASSETTE_DOWNSTREAM_INTRONIC_ISE: 'Intronic ISE Block',
  CRYPTIC_A3SS_PROXIMAL_EXON_BLOCK: 'Cryptic A3SS (+8..27)',
  CRYPTIC_A3SS_ACCEPTOR_BLOCK: 'Cryptic A3SS Block',
  CRYPTIC_ALE_3SS_ACCEPTOR_BLOCK: "Cryptic ALE 3'SS",
  CRYPTIC_3EXT_ISOFORM_GAPMER_WINDOW: "3'-Ext Gapmer ASO",
  DISTAL_3UTR_EXT_PAS_WINDOW: "Distal 3'-UTR PAS"
};
function shortIvBadge(c){
  const st = String(c.st || '');
  if(st === 'PASS_CLEAN_GE2MM') return '<span class="px-1.5 py-0.5 rounded font-mono font-semibold text-[var(--success)] border border-[var(--success)] text-xs whitespace-nowrap" title="Zero 0-mm, 1-mm, wobble, 2-mm (<=25bp), bulge, or 18-nt sub-core off-target hits">Pass &middot; Clean</span>';
  if(st.startsWith('CAUTION')) return `<span class="px-1.5 py-0.5 rounded font-mono text-[var(--warning)] border border-[var(--warning)] text-xs whitespace-nowrap" title="${cautionSummary(c).tip}">Caution</span>`;
  if(st.startsWith('WARN')) return '<span class="px-1.5 py-0.5 rounded font-mono font-semibold text-[var(--error)] border border-[var(--error)] text-xs whitespace-nowrap" title="1-mm, wobble, 1-nt bulge, or RNase H1 2-mm gapmer hit on a LoF-intolerant (pLI >= 0.9) CNS gene">Warn &middot; CNS</span>';
  if(st.startsWith('FAIL')) return '<span class="px-1.5 py-0.5 rounded font-mono font-bold text-[var(--error)] border border-[var(--error)] text-xs whitespace-nowrap" title="Exact 0-mismatch full-length or protein-coding 18-nt sub-core off-target hit across GENCODE v46">Fail &middot; 0-mm</span>';
  return '<span class="text-[var(--muted-foreground)] font-mono text-xs">None</span>';
}
const CIS_HIT_LBL = {
  'spliced:0mm':'Spliced mRNA 0-mm', 'spliced:1mm':'Spliced mRNA 1-mm', 'spliced:2mm':'Spliced mRNA 2-mm',
  'premRNA:0mm':'Pre-mRNA 0-mm', 'premRNA:1mm':'Pre-mRNA 1-mm', 'premRNA:2mm':'Pre-mRNA 2-mm',
  '1nt-bulge:1mm':'1-nt bulge (1-mm)', '18nt-subcore(non-constrained)':'18-nt core (non-constrained)',
  'sub18:0mm':'18-mer 0-mm', 'WT_ISE:3/3':'WT Intron-5 enhancer hazard (3/3 alleles)',
  '0-mm deep intron':'Deep-intron 0-mm (steric-inert)', '1mm_inert_UTR3_GT50EEJ':"3'-UTR 1-mm (>50nt past EEJ, NMD-inert)"
};
const CIS_CELL_LBL = {
  Edin_Endo:'Edinburgh Endothelium', 'BA4 Oligo':'BA4 Oligodendrocytes',
  'BA4 Inh':'BA4 Inhibitory Neurons', 'BA4 Exc':'BA4 Excitatory Neurons', 'BA4 Astro':'BA4 Astrocytes'
};
function parseCisFlags(rawFlags){
  if(!rawFlags || rawFlags === 'NONE') return {items: [], extraNote: ''};
  const byGene = new Map();
  let extraNote = '';
  String(rawFlags).split(';').map(s => s.trim()).filter(Boolean).forEach(chunk => {
    if(chunk.startsWith('+')){ extraNote = chunk; return; }
    const pIdx = chunk.indexOf('(');
    if(pIdx < 0) return;
    const gene = chunk.slice(0, pIdx).trim();
    const inner = chunk.endsWith(')') ? chunk.slice(pIdx + 1, -1) : chunk.slice(pIdx + 1);
    const parts = inner.split(',').map(x => x.trim()).filter(Boolean);
    const hitLbl = CIS_HIT_LBL[parts[0]] || parts[0];
    const meta = parts.slice(1).map(p => {
      if(CIS_CELL_LBL[p]) return CIS_CELL_LBL[p];
      if(p === 'lncRNA') return 'non-coding lncRNA';
      if(p.startsWith('dSS=')) return 'splice-site distance ' + p.slice(4).replace(/bp\\b/g, 'nt');
      if(p.startsWith('dEEJ=')) return 'exon-exon junction distance ' + p.slice(5).replace(/bp\\b/g, 'nt');
      if(p.startsWith('d=')) return 'splice-site distance ' + p.slice(2).replace(/bp\\b/g, 'nt');
      if(/Ex4-6 skip/i.test(p)) return p.replace(/Ex4-6 skip/i, 'Exon 4-6 skipping').replace(/\\brel\\b/i, 'relative');
      return p;
    });
    if(!byGene.has(gene)) byGene.set(gene, {gene: gene, hits: [], meta: []});
    const rec = byGene.get(gene);
    if(hitLbl && !rec.hits.includes(hitLbl)) rec.hits.push(hitLbl);
    meta.forEach(m => { if(!rec.meta.includes(m)) rec.meta.push(m); });
  });
  return {items: Array.from(byGene.values()), extraNote: extraNote};
}
function formatCisFlagsPlain(rawFlags){
  const pf = parseCisFlags(rawFlags);
  if(!pf.items.length && !pf.extraNote) return 'None';
  const parts = pf.items.map(it => {
    const detail = [...it.hits, ...it.meta].join(', ');
    return detail ? `${it.gene} (${detail})` : it.gene;
  });
  if(pf.extraNote) parts.push(pf.extraNote);
  return parts.join('; ');
}
function ivStatusRank(st){
  const s = String(st || '');
  if(s === 'PASS_CLEAN_GE2MM') return 0;
  if(s.startsWith('CAUTION')) return 1;
  if(s.startsWith('WARN')) return 2;
  return 3;
}
function sortCisRows(arr){
  return arr.slice().sort((a, b) => (Number(b.lead) - Number(a.lead)) || (ivStatusRank(a.st) - ivStatusRank(b.st)) || (a.ord - b.ord));
}
function defaultLeadIvOrd(){
  const sorted = sortCisRows(DATA_CIS);
  return sorted.length ? sorted[0].ord : 0;
}
function findBestIvOrd(raw){
  if(!raw) return 0;
  const q = String(raw).trim();
  if(/^[1-9]\\d*$/.test(q)){
    const n = Number(q);
    if(DATA_CIS.some(x => x.ord === n)) return n;
  }
  const ql = q.toLowerCase();
  const matches = sortCisRows(DATA_CIS.filter(c => c.pid.toLowerCase() === ql || c.sc.toLowerCase() === ql || c.gene.toLowerCase() === ql));
  if(!matches.length) return 0;
  return matches[0].ord;
}
function ivCellBox(lbl, val, isExact){
  const n = Number(val);
  const tone = (isExact && n > 0) ? 'text-[var(--error)]' : ((val !== '0' && val !== 'NA') ? 'text-[var(--warning)]' : 'text-[var(--muted-foreground)]');
  return `<div class="p-1.5 rounded bg-[var(--card)] border border-[var(--card-border)]"><div class="text-[var(--muted-foreground)] leading-snug">${lbl}</div><div class="font-mono font-semibold text-sm tabular-nums mt-0.5 ${tone}">${esc(val)}</div></div>`;
}
function renderIntervalDetail(rows){
  const det = document.getElementById('iv-detail');
  if(!det) return;
  const c = DATA_CIS.find(x => x.ord === selectedIvOrd) || DATA_CIS[0];
  const loPad = Math.max(1, Number(c.lo) - 250), hiPad = Number(c.hi) + 250;
  const atlUrl = `https://deepmind.google.com/science/alphagenome/atlas?q=${c.chr}:${loPad}-${hiPad}&m=locus&lItems=avi,section:RNA_SEQ,section:SPLICE_JUNCTIONS,section:DNASE`;
  const ucscUrl = `https://genome.ucsc.edu/cgi-bin/hgTracks?db=hg38&position=${c.chr}:${loPad}-${hiPad}`;
  const ensUrl = `https://www.ensembl.org/Homo_sapiens/Location/View?r=${c.chr.replace('chr','')}:${c.lo}-${c.hi}`;
  const gid = GENE_ENSG[c.gene] || '';
  const gnomUrl = gid ? `https://gnomad.broadinstitute.org/gene/${gid}?dataset=gnomad_r4` : '';
  const linkId = (c.pid && c.pid !== 'NONE') ? c.pid : String(c.sc).replace(/\\.[0-9]+$/, '');
  const siblings = sortCisRows(DATA_CIS.filter(x => x.gene === c.gene));
  const sibBar = siblings.map(s => {
    const on = s.ord === c.ord;
    const cls = on ? 'bg-[var(--primary)] text-[var(--primary-foreground)] border-[var(--primary)] font-semibold' : 'bg-[var(--background)] text-[var(--foreground)] border-[var(--border)] hover:border-[var(--primary)]';
    return `<button type="button" data-select-iv="${s.ord}" class="px-2 py-0.5 rounded border font-mono text-xs cursor-pointer ${cls}">#${s.rk}${s.lead ? ' &#9733;' : ''} &middot; ${s.len}bp</button>`;
  }).join(' ');
  const [mExact, mOne, mWob] = String(c.sp).split('/');
  const [pExact, pOne, pWob, pTwo, pBulge, pCore] = String(c.pm).split('/');
  const pf = parseCisFlags(c.flags);
  const isWarnOrFail = String(c.st).startsWith('WARN') || String(c.st).startsWith('FAIL');
  const allConstrained = pf.items.length > 0 && pf.items.every(it => it.meta.some(m => m.includes('pLI=') || m.includes('LOEUF=')));
  const flagHdr = isWarnOrFail
    ? (allConstrained ? `Flagged LoF-Intolerant CNS Genes (${pf.items.length})` : `Off-Target &amp; Safety Flags (${pf.items.length})`)
    : `Off-Target Note (${pf.items.length} Non-Constrained / Steric-Inert)`;
  const flagsHtml = !pf.items.length
    ? `<div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)] border-l-4 border-l-[var(--success)]"><span class="font-mono font-semibold text-[var(--success)]">&#10003; Zero flagged LoF-intolerant CNS gene hits</span> <span class="text-[var(--muted-foreground)]">(gnomAD v4 pLI / LOEUF screen)</span></div>`
    : `<div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)] border-l-4 ${isWarnOrFail ? 'border-l-[var(--error)]' : 'border-l-[var(--warning)]'} space-y-1.5">
        <div class="font-mono font-semibold ${isWarnOrFail ? 'text-[var(--error)]' : 'text-[var(--warning)]'}">${flagHdr}</div>
        <div class="space-y-1">${pf.items.map(it => {
          const fgid = GENE_ENSG[it.gene] || '';
          const gLink = fgid
            ? mkExtA('https://gnomad.broadinstitute.org/gene/' + fgid + '?dataset=gnomad_r4', `<strong class="font-semibold">${esc(it.gene)}</strong>`)
            : (/^ENSG\\d{11}$/.test(it.gene) ? mkExtA('https://www.ensembl.org/Homo_sapiens/Gene/Summary?g=' + it.gene, `<strong class="font-semibold">${esc(it.gene)}</strong>`) : `<strong class="font-semibold">${esc(it.gene)}</strong>`);
          return `<div class="p-2 rounded bg-[var(--card)] border border-[var(--card-border)] space-y-0.5"><div class="flex flex-wrap items-center justify-between gap-1 font-mono"><span>${gLink}</span><span class="text-[var(--foreground)]">${esc(it.hits.join(' + '))}</span></div>${it.meta.length ? `<div class="font-mono text-[var(--muted-foreground)]">${esc(it.meta.join(' \u00b7 '))}</div>` : ''}</div>`;
        }).join('')}</div>
        ${pf.extraNote ? `<div class="font-mono text-[var(--error)] pt-0.5">${esc(pf.extraNote)}${c.role === 'EXCLUDED_ALU_REPEAT' ? ' (Alu repeat family)' : ''}</div>` : ''}
      </div>`;
  const hasLncNote = Boolean(c.flags && /lncRNA/i.test(c.flags));
  const pmFoot = c.is_gap
    ? `RNase-H1 gapmer window: total intronic sense 1-mm genes across full pre-mRNA = ${c.pm1_all} (nuclear RNase H1 cleaves deep-intronic hybrids regardless of splice-site distance; 2-mm tile and CNS flags cover all distances).`
    : (pTwo === 'NA'
      ? `Total sense 1-mm pre-mRNA genes = ${c.pm1_all}; Alu-repeat window saturates GGGenome max_mm=1 (2-mm scan = NA).`
      : `Full pre-mRNA sense 1-mm genes (including deep introns >50 bp from splice sites) = ${c.pm1_all}.${hasLncNote ? ' Non-coding deep-intronic lncRNA 18-mer hits are flagged below rather than counted in the protein-coding 18-nt Core (PC) tile.' : ''}`);
  const prevIvBody = document.getElementById('iv-detail-body');
  const keepIvScroll = (prevIvBody && lastDetailIvOrd === c.ord) ? prevIvBody.scrollTop : 0;
  lastDetailIvOrd = c.ord;
  det.innerHTML = `<div class="shrink-0 p-3.5 pb-2.5 border-b border-[var(--card-border)] bg-[var(--card)] space-y-1.5">
      <div class="flex items-center justify-between gap-1.5 flex-wrap">
        <div class="flex items-center gap-1.5 flex-wrap"><span class="font-mono font-bold text-sm">#${c.ord} &middot; ${esc(c.gene)} &middot; Window #${c.rk}</span> ${c.lead ? '<span class="px-1.5 py-0.5 rounded border border-[var(--success)] text-[var(--success)] font-mono font-semibold text-xs whitespace-nowrap">&#9733; Promoted Lead</span>' : '<span class="px-1.5 py-0.5 rounded border border-[var(--border)] text-[var(--muted-foreground)] font-mono text-xs whitespace-nowrap">Alternative</span>'}</div>
        ${statusBadge(c.st, c)}
      </div>
      <div class="flex items-center justify-between gap-2 flex-wrap">
        <span class="font-mono text-xs text-[var(--muted-foreground)]">${esc(c.sc !== linkId ? c.sc + ' (' + linkId + ')' : linkId)} &middot; ${esc(humanizeEnum(c.role))}</span>
        <button type="button" data-open-dossier="${esc(linkId)}" class="px-2.5 py-1 rounded bg-[var(--primary)] text-[var(--primary-foreground)] font-mono font-semibold text-xs cursor-pointer">Candidate Report &rarr;</button>
      </div>
      ${siblings.length > 1 ? `<div class="flex flex-wrap items-center gap-1 pt-0.5"><span class="font-mono text-xs text-[var(--muted-foreground)] mr-0.5">${esc(c.gene)} windows:</span>${sibBar}</div>` : ''}
    </div>
    <div id="iv-detail-body" class="p-3.5 pt-2.5 space-y-2 text-xs lg:min-h-0 lg:overflow-y-auto">
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-2">
        <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)] space-y-1 sm:col-span-2">
          <div class="flex items-center justify-between gap-2"><span class="text-[var(--muted-foreground)] font-mono">1-Based Closed GRCh38 Target Window</span><button type="button" data-copy-cmd="${esc(c.iv)}" class="px-1.5 py-0.5 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs text-[var(--link)] cursor-pointer">Copy</button></div>
          <div class="font-mono font-semibold text-sm break-all">${esc(c.iv)} <span class="text-xs font-normal text-[var(--muted-foreground)]">(${c.len} bp &middot; ${c.strd === '+' ? 'Plus (+)' : 'Minus (&minus;)'} strand)</span></div>
          <div class="leading-relaxed"><span class="text-[var(--muted-foreground)]">Mechanism:</span> <strong class="font-medium text-[var(--foreground)]">${esc(humanizeEnum(c.mode))}</strong></div>
        </div>
        <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)] space-y-0.5">
          <div class="text-[var(--muted-foreground)] font-mono">Modeled 2&apos;-O-MOE PO/PS</div>
          <div class="font-mono font-semibold tabular-nums">Tm ${c.tm}&deg;C &middot; &Delta;G37 ${c.dg} kcal/mol</div>
          <div class="text-[var(--muted-foreground)] font-mono tabular-nums">GC content: ${c.gc}%</div>
        </div>
        <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)] space-y-0.5">
          <div class="text-[var(--muted-foreground)] font-mono">AlphaGenome Variant Impact</div>
          <div class="font-mono font-semibold tabular-nums">max AVI = ${c.avi} Phred</div>
          <div class="text-[var(--muted-foreground)] leading-snug">DNA conservation/splicing score</div>
        </div>
      </div>
      <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)] space-y-2">
        <div class="flex items-center justify-between gap-2 flex-wrap"><span class="font-mono font-semibold text-[var(--foreground)]">GENCODE v46 Off-Target Hybridization (254,070 tx)</span></div>
        <div class="space-y-1">
          <div class="font-mono text-[var(--muted-foreground)]">Spliced mRNA (&le;200 bp of splice junction)</div>
          <div class="grid grid-cols-3 gap-1.5">${ivCellBox('Exact 0-mm', mExact, true)}${ivCellBox('1-Mismatch', mOne, false)}${ivCellBox('G:U Wobble', mWob, false)}</div>
        </div>
        <div class="space-y-1">
          <div class="font-mono text-[var(--muted-foreground)]">Nascent Pre-mRNA (Sense Strand)</div>
          <div class="grid grid-cols-3 gap-1.5">${ivCellBox('Sense 0-mm', pExact, true)}${ivCellBox('1-mm (&le;50bp SS)', pOne, false)}${ivCellBox('Wobble (&le;50bp)', pWob, false)}${ivCellBox(c.is_gap ? '2-mm (All-Dist)' : '2-mm (&le;25bp SS)', pTwo, false)}${ivCellBox('1-nt Bulge', pBulge, false)}${ivCellBox('18-nt Core (PC)', pCore, false)}</div>
          <div class="text-[var(--muted-foreground)] leading-snug pt-0.5">${esc(pmFoot)}</div>
        </div>
      </div>
      ${flagsHtml}
      <div class="pt-2 border-t border-[var(--card-border)] space-y-1.5">
        <div class="flex flex-wrap gap-1.5 font-mono">
          <span class="px-2 py-0.5 rounded border border-[var(--border)] bg-[var(--background)]">${mkExtA(ensUrl, 'Ensembl GRCh38 &nearr;')}</span>
          <span class="px-2 py-0.5 rounded border border-[var(--border)] bg-[var(--background)]">${mkExtA(atlUrl, 'AlphaGenome Atlas &nearr;')}</span>
          <span class="px-2 py-0.5 rounded border border-[var(--border)] bg-[var(--background)]">${mkExtA(ucscUrl, 'UCSC hg38 &nearr;')}</span>
          ${gnomUrl ? `<span class="px-2 py-0.5 rounded border border-[var(--border)] bg-[var(--background)]">${mkExtA(gnomUrl, 'gnomAD v4 (' + esc(c.gene) + ') &nearr;')}</span>` : ''}
        </div>
        <div class="flex items-center justify-between gap-2 font-mono text-[var(--muted-foreground)]">
          <span>${rows.length} / ${DATA_CIS.length} windows shown</span>
          <button type="button" data-jump-rep-cand="${esc(linkId)}" class="text-[var(--link)] hover:underline cursor-pointer">Verify Provenance in Tab 5 &rarr;</button>
        </div>
      </div>
    </div>`;
  const nextIvBody = document.getElementById('iv-detail-body');
  if(nextIvBody) nextIvBody.scrollTop = keepIvScroll;
}
function renderIntervals(){
  const qEl = document.getElementById('iv-search');
  const q = qEl ? qEl.value.trim() : '';
  const st = document.getElementById('iv-status').value;
  const orig = document.getElementById('iv-origin').value;
  const leadsOnly = document.getElementById('iv-leads').checked;
  const rows = sortCisRows(DATA_CIS.filter(c => {
    if(st!=='ALL' && c.st!==st) return false;
    if(orig!=='ALL' && c.o!==orig) return false;
    if(leadsOnly && !c.lead) return false;
    if(q && !queryMatchesIdOrText([c.sc], q, (c.sc===c.pid ? c.pid+' ' : '')+c.sc+' '+c.gene+' '+c.iv+' '+c.flags+' '+c.mode)) return false;
    return true;
  }));
  if(!DATA_CIS.some(x => x.ord === selectedIvOrd)) selectedIvOrd = defaultLeadIvOrd();
  if(rows.length > 0 && !rows.some(x => x.ord === selectedIvOrd)){
    selectedIvOrd = rows[0].ord;
  }
  document.getElementById('iv-count').textContent = `${rows.length} / ${DATA_CIS.length}`;
  document.getElementById('iv-tbody').innerHTML = rows.length ? rows.map(c => {
    const isSel = c.ord === selectedIvOrd;
    const activeCls = isSel ? 'bg-[var(--content)] border-l-4 border-l-[var(--primary)]' : 'hover:bg-[var(--content)]';
    const pf = parseCisFlags(c.flags);
    const isWF = String(c.st).startsWith('WARN') || String(c.st).startsWith('FAIL');
    const cShort = String(c.st).startsWith('CAUTION') ? cautionSummary(c).short.replace(/^Caution\\s*\\((.*)\\)$/, (_m, g) => g) : '';
    const mPlus = /^\\+(\\d+)/.exec(pf.extraNote || '');
    const plusTag = mPlus ? (' (+' + mPlus[1] + ')') : '';
    const allCns = pf.items.length > 0 && pf.items.every(it => it.meta.some(m => m.includes('pLI=') || m.includes('LOEUF=')));
    const pCoreN = parseInt(String(c.pm || '').split('/')[5] || '0', 10) || 0;
    const flagLine = c.st === 'PASS_CLEAN_GE2MM'
      ? '0 off-target hits'
      : (isWF
        ? (allCns
          ? (pf.items.length === 1 ? `1 CNS (${pf.items[0].gene})` : `${pf.items.length} CNS${plusTag || ' genes'}`)
          : (pCoreN > 0 ? `${pCoreN} PC 18-mer` : `${pf.items.length} safety flag${pf.items.length === 1 ? '' : 's'}${plusTag}`))
        : ((c.flags && /lncRNA/i.test(c.flags)) ? 'lncRNA 18-mer' : (pf.items.length ? `Note: ${pf.items[0].gene}` : (cShort || 'Non-CNS only'))));
    const shortMode = SHORT_CIS_MODE[c.mode] || humanizeEnum(c.mode);
    const chemSub = c.is_gap ? 'RNase-H Gapmer ASO' : "Steric 2'-MOE SSO";
    return `<tr tabindex="${isSel?'0':'-1'}" data-select-iv="${c.ord}"${isSel?' aria-current="true"':''} class="cursor-pointer focus:bg-[var(--content)] align-top ${activeCls}">
      <td class="py-1.5 px-1.5 font-mono tabular-nums text-[var(--muted-foreground)]">${c.ord}</td>
      <td class="py-1.5 px-2 whitespace-nowrap"><div class="font-mono"><strong class="font-bold text-[var(--foreground)]">${esc(c.gene)} &middot; #${c.rk}</strong> ${c.lead ? '<span class="text-[var(--success)] font-bold text-xs" title="Promoted Lead Window">&#9733; Lead</span>' : '<span class="text-[var(--muted-foreground)] text-xs">Alt</span>'}</div><div class="font-mono text-xs text-[var(--muted-foreground)]">${esc(c.sc)} &middot; ${esc(SHORT_CIS_ROLE[c.role] || humanizeEnum(c.role))}</div></td>
      <td class="py-1.5 px-2 font-mono whitespace-nowrap"><div class="text-[var(--foreground)]">${esc(c.iv)}</div><div class="text-[var(--muted-foreground)] text-xs tabular-nums">${c.len}bp &middot; ${c.tm}&deg;C &middot; AVI ${c.avi}</div></td>
      <td class="hidden xl:table-cell py-1.5 px-2 whitespace-nowrap" title="${esc(humanizeEnum(c.mode))}"><div class="font-medium text-[var(--foreground)]">${esc(shortMode)}</div><div class="font-mono text-xs text-[var(--muted-foreground)]">${esc(chemSub)}</div></td>
      <td class="py-1.5 px-2 text-right whitespace-nowrap"><div>${shortIvBadge(c)}</div><div class="font-mono text-xs text-[var(--muted-foreground)] mt-0.5">${esc(flagLine)}</div></td>
    </tr>`;
  }).join('') : `<tr><td colspan="5" class="py-6 px-4 text-center text-[var(--muted-foreground)]">No GRCh38 intervals match active filters. <button type="button" data-reset-intervals="1" class="text-[var(--link)] underline font-mono ml-1 cursor-pointer">Reset filters</button></td></tr>`;
  renderIntervalDetail(rows);
  const ivFiltered = Boolean(q || st !== 'ALL' || orig !== 'ALL' || leadsOnly);
  syncResetCta('iv-filter-bar', '[data-reset-intervals]', ivFiltered);
  if(activeTab === 'intervals') syncActiveTabHighlights('intervals');
}
function selectInterval(ord, userClick=false){
  const n = Number(ord);
  if(!n || !DATA_CIS.some(x => x.ord === n)) return;
  selectedIvOrd = n;
  renderIntervals();
  if(userClick){
    const nextIvBody = document.getElementById('iv-detail-body');
    if(nextIvBody) nextIvBody.scrollTop = 0;
    commitHistory('replace');
    scrollViewportTo('iv-detail', true);
  }
}

function resetIntervalFilters(redraw=true){
  const qEl = document.getElementById('iv-search');
  if(qEl) qEl.value = '';
  document.getElementById('iv-status').value = 'ALL';
  document.getElementById('iv-origin').value = 'ALL';
  document.getElementById('iv-leads').checked = false;
  if(redraw) renderIntervals();
}
function jumpToIntervals(pid){
  resetIntervalFilters(false);
  const qEl = document.getElementById('iv-search');
  if(qEl && pid) qEl.value = pid;
  const hitOrd = findBestIvOrd(pid);
  if(hitOrd) selectedIvOrd = hitOrd;
  const isMob = (typeof window !== 'undefined' && window.innerWidth && window.innerWidth < 1024);
  pendingScrollId = (isMob && pid) ? 'iv-detail' : 'iv-filter-bar';
  switchTab('intervals', 'push', pid ? '#intervals/' + encodeURIComponent(pid) : '#intervals');
}

const SUPPORTS_UNTIL_FOUND = Boolean(typeof HTMLElement !== 'undefined' && 'onbeforematch' in HTMLElement.prototype);

function applyCssSearchHighlights(rootIds, rawQuery){
  if(typeof CSS === 'undefined' || !CSS.highlights || typeof Highlight === 'undefined' || typeof Range === 'undefined' || typeof document === 'undefined') return;
  CSS.highlights.delete('search-results');
  const q = String(rawQuery || '').trim().toLowerCase();
  if(q.length < 2) return;
  const tokens = Array.from(new Set(q.split(/\\s+/).filter(t => t.length >= 2))).slice(0, 6);
  if(!tokens.length) return;
  const ranges = [];
  for(const rid of rootIds){
    const root = document.getElementById(rid);
    if(!root) continue;
    const tw = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    let node;
    while((node = tw.nextNode()) && ranges.length < 240){
      const txt = node.textContent;
      if(!txt || txt.length < 2) continue;
      const low = txt.toLowerCase();
      for(const tok of tokens){
        let pos = low.indexOf(tok);
        while(pos !== -1 && ranges.length < 240){
          const r = new Range();
          r.setStart(node, pos);
          r.setEnd(node, pos + tok.length);
          ranges.push(r);
          pos = low.indexOf(tok, pos + tok.length);
        }
      }
    }
  }
  if(ranges.length) CSS.highlights.set('search-results', new Highlight(...ranges));
}

function syncActiveTabHighlights(tab){
  if(tab === 'portfolio') applyCssSearchHighlights(['p-tbody', 'p-detail'], valOf('p-search'));
  else if(tab === 'intervals') applyCssSearchHighlights(['iv-tbody', 'iv-detail'], valOf('iv-search'));
  else if(tab === 'dossiers') applyCssSearchHighlights(['d-nav'], valOf('d-search'));
  else if(tab === 'trials') applyCssSearchHighlights(['tr-tbody', 'tr-detail'], valOf('tr-search'));
  else if(tab === 'replication') applyCssSearchHighlights(['rep-tbody', 'rep-detail'], valOf('rep-search'));
  else if(tab === 'updates') applyCssSearchHighlights(['upd-list'], valOf('upd-search'));
  else applyCssSearchHighlights([], '');
}

function switchTab(tab, historyMode='push', explicitHash='', fromBeforeMatch=false){
  if(!isRestoringHistory && historyMode === 'push' && historyInitialized && typeof history !== 'undefined' && history.state){
    const outgoingY = (typeof window !== 'undefined') ? Math.round(window.scrollY || window.pageYOffset || 0) : 0;
    try { history.replaceState(Object.assign({}, history.state, {scrollY: outgoingY}), ''); } catch(_e) {}
  }
  activeTab = tab;
  const TAB_TITLES = {
    home: 'ExploreALS',
    portfolio: 'Triage Table | ExploreALS',
    dossiers: 'Candidate Reports | ExploreALS',
    intervals: 'Splice Windows | ExploreALS',
    trials: 'Clinical Trials | ExploreALS',
    replication: 'Replication Workbench | ExploreALS',
    updates: 'Research Log | ExploreALS'
  };
  if(typeof document !== 'undefined' && TAB_TITLES[tab]) document.title = TAB_TITLES[tab];
  const rpEl = document.getElementById('reading-progress');
  if(rpEl) rpEl.classList.toggle('hidden', tab !== 'dossiers');
  ['home','portfolio','dossiers','intervals','trials','replication','updates'].forEach(t => {
    const el = document.getElementById('view-'+t);
    if(!el) return;
    if(SUPPORTS_UNTIL_FOUND){
      el.classList.remove('hidden');
      if(t === tab) el.removeAttribute('hidden');
      else el.setAttribute('hidden', 'until-found');
    } else {
      el.classList.toggle('hidden', t!==tab);
    }
  });
  document.querySelectorAll('.tab-btn').forEach(btn => {
    const on = btn.dataset.tab === tab;
    const isHome = btn.dataset.tab === 'home';
    const layoutCls = isHome ? 'flex items-center gap-1.5 ' : '';
    btn.setAttribute('aria-selected', on ? 'true' : 'false');
    btn.setAttribute('tabindex', on ? '0' : '-1');
    btn.className = 'tab-btn ' + layoutCls + 'px-2.5 py-1.5 rounded border font-medium text-xs whitespace-nowrap shrink-0 cursor-pointer ' + (on ? 'bg-[var(--primary)] text-[var(--primary-foreground)] border-[var(--primary)]' : 'bg-[var(--background)] text-[var(--foreground)] border-[var(--border)]');
  });
  const mobTabSel = document.getElementById('mob-tab-select');
  if(mobTabSel && mobTabSel.value !== tab) mobTabSel.value = tab;
  const hdrSub = document.getElementById('hdr-sub');
  if(hdrSub) hdrSub.classList.toggle('hidden', tab !== 'home');
  const mdEl = document.getElementById('methodology-drawer');
  if(mdEl) mdEl.classList.toggle('hidden', tab !== 'portfolio');
  const kpiEl = document.getElementById('kpi-bar');
  if(kpiEl){
    kpiEl.className = (tab === 'portfolio' || tab === 'home')
      ? 'hidden sm:grid sm:grid-cols-3 xl:grid-cols-6 gap-2.5'
      : 'hidden';
  }
  if(!fromBeforeMatch){
    if(tab==='home'){
      renderHomeContrastsPreview();
      if(typeof renderHomeReleaseDigest === 'function') renderHomeReleaseDigest();
    }
    if(tab==='portfolio'){
      renderPortfolio();
      scrollRowInPane('p-tbody', 'tr[data-select-cand="'+selectedId+'"]');
    }
    if(tab==='dossiers') renderDossierMain();
    if(tab==='intervals'){
      renderIntervals();
      scrollRowInPane('iv-tbody', 'tr[data-select-iv="'+selectedIvOrd+'"]');
    }
    if(tab==='trials' && typeof renderTrialsWorkbench === 'function'){
      if(!trialInitReady){
        trialInitReady = true;
        if(typeof populateTrialFilterOptions === 'function') populateTrialFilterOptions();
      }
      renderTrialsWorkbench();
      if(typeof selectedTrialNct !== 'undefined' && selectedTrialNct) scrollRowInPane('tr-tbody', 'tr[data-trial-select="'+selectedTrialNct+'"]');
    }
    if(tab==='replication' && typeof renderReplicationWorkbench === 'function'){
      if(!repInitReady){
        repInitReady = true;
        if(typeof renderRepDag === 'function') renderRepDag();
        if(typeof renderRepOverlap === 'function') renderRepOverlap();
        const rfEl = document.getElementById('rep-filter');
        if(typeof setRepMode === 'function' && (!rfEl || !rfEl.options.length)) setRepMode(repMode, false, true);
        if(typeof initSandboxes === 'function') initSandboxes();
      }
      renderReplicationWorkbench();
    }
    if(tab==='updates' && typeof renderUpdatesWorkbench === 'function'){
      renderUpdatesWorkbench();
      scrollRowInPane('upd-list', '[data-select-upd="'+selectedUpdId+'"]');
    }
  }
  syncKpiHighlight();
  syncActiveTabHighlights(activeTab);
  const secId = (tab === 'dossiers' && pendingDossierSec) ? pendingDossierSec : '';
  pendingDossierSec = '';
  const targetId = secId || pendingScrollId;
  pendingScrollId = '';
  const restoreY = pendingScrollY;
  pendingScrollY = null;
  if(!fromBeforeMatch){
    if(restoreY !== null){
      try { if(typeof window !== 'undefined' && window.scrollTo) window.scrollTo(0, restoreY); } catch(_e) {}
    } else if(targetId){
      scrollViewportTo(targetId, false);
    } else {
      try { if(typeof window !== 'undefined' && window.scrollTo) window.scrollTo(0, 0); } catch(_e) {}
    }
  }
  commitHistory(historyMode, explicitHash);
}

function restoreHistorySnapshot(snap){
  if(!snap || !snap.tab) return false;
  selectedId = snap.selectedId || 'EALS-001';
  if(typeof dossierId !== 'undefined') dossierId = snap.dossierId || selectedId;
  dossierFromPortfolio = Boolean(snap.dossierFromPortfolio);
  if(typeof dossierSlice !== 'undefined' && snap.dossierSlice) dossierSlice = snap.dossierSlice;
  if(typeof dossierLens !== 'undefined' && snap.dossierLens) dossierLens = snap.dossierLens;
  activeQuick = snap.activeQuick || 'ALL';
  activeEpi = snap.activeEpi || 'ALL';
  activeLens = snap.activeLens || 'ALL';
  setValOf('p-search', snap.pSearch ?? '');
  setValOf('p-origin', snap.pOrigin || 'ALL');
  setValOf('p-dec', snap.pDec || 'ALL');
  setValOf('p-tier', snap.pTier || 'ALL');
  setValOf('p-ws', snap.pWs || 'ALL');
  setValOf('p-sort', snap.pSort || 'rank');
  if(typeof snap.homeContrastPage !== 'undefined') homeContrastPage = snap.homeContrastPage;
  if(typeof snap.homeContrastOpenIdx === 'number') homeContrastOpenIdx = snap.homeContrastOpenIdx;
  if(typeof homeDigestFilter !== 'undefined'){
    homeDigestFilter = snap.homeDigestFilter || 'ALL';
    if(typeof renderHomeReleaseDigest === 'function') renderHomeReleaseDigest();
  }
  activeUpdCat = snap.activeUpdCat || 'ALL';
  if(typeof activeUpdScope !== 'undefined') activeUpdScope = snap.activeUpdScope || 'ALL';
  if(typeof activeUpdRel !== 'undefined') activeUpdRel = snap.activeUpdRel || 'ALL';
  if(typeof selectedUpdId !== 'undefined' && snap.selectedUpdId){
    selectedUpdId = snap.selectedUpdId;
    const hitU = (typeof DATA_UPDATES !== 'undefined') ? DATA_UPDATES.find(x => x.id === selectedUpdId) : null;
    if(hitU && typeof expandedUpdReleases !== 'undefined') expandedUpdReleases[hitU.tag] = true;
  }
  if(typeof updReturnDossier !== 'undefined') updReturnDossier = snap.updReturnDossier || '';
  if(typeof updReturnTab !== 'undefined') updReturnTab = snap.updReturnTab || '';
  setValOf('upd-search', snap.updSearch ?? '');
  setValOf('upd-release', snap.activeUpdRel || 'ALL');
  setValOf('upd-cat', snap.activeUpdCat || 'ALL');
  setValOf('iv-search', snap.ivSearch ?? '');
  setValOf('iv-status', snap.ivStatus || 'ALL');
  setValOf('iv-origin', snap.ivOrigin || 'ALL');
  const ivL = document.getElementById('iv-leads');
  if(ivL) ivL.checked = Boolean(snap.ivLeads);
  if(snap.selectedIvOrd) selectedIvOrd = Number(snap.selectedIvOrd) || defaultLeadIvOrd();
  if(typeof setRepMode === 'function' && snap.repMode){
    repMode = snap.repMode;
    populateRepFilterOptions();
    document.querySelectorAll('.rep-mode-btn').forEach(b => {
      const on = b.getAttribute('data-rep-mode') === repMode;
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
      b.className = 'rep-mode-btn px-2.5 py-1.5 rounded border font-mono text-xs cursor-pointer ' + (on ? 'bg-[var(--primary)] text-[var(--primary-foreground)] border-[var(--primary)]' : 'bg-[var(--background)] text-[var(--foreground)] border-[var(--border)]');
    });
  }
  if(typeof selectedRepKey !== 'undefined' && snap.selectedRepKey) selectedRepKey = snap.selectedRepKey;
  setValOf('rep-search', snap.repSearch ?? '');
  setValOf('rep-filter', snap.repFilter || 'ALL');
  if(typeof repReturnDossier !== 'undefined') repReturnDossier = snap.repReturnDossier || '';
  if(typeof repReturnTab !== 'undefined') repReturnTab = snap.repReturnTab || 'dossiers';
  if(typeof populateTrialFilterOptions === 'function'){
    const tfEl = document.getElementById('tr-filter');
    if(tfEl && !tfEl.options.length) populateTrialFilterOptions();
  }
  if(typeof selectedTrialNct !== 'undefined' && snap.selectedTrialNct) selectedTrialNct = snap.selectedTrialNct;
  if(typeof trialSort !== 'undefined') trialSort = snap.trialSort || 'relevance';
  setValOf('tr-search', snap.trSearch ?? '');
  setValOf('tr-filter', snap.trFilter || 'ALL');
  setValOf('tr-scope', snap.trScope || 'ALL');
  if(typeof trialReturnDossier !== 'undefined') trialReturnDossier = snap.trialReturnDossier || '';
  if(typeof trialReturnTab !== 'undefined') trialReturnTab = snap.trialReturnTab || '';
  pendingScrollY = (typeof snap.scrollY === 'number') ? snap.scrollY : 0;
  switchTab(snap.tab, 'none');
  return true;
}

function safeDecode(s){
  try { return decodeURIComponent(s); } catch(_e) { return String(s ?? ''); }
}

function syncFromHash(fromPop=false){
  const h = location.hash || '';
  if(fromPop && (h === '' || h === '#')){ switchTab('home', 'none'); return true; }
  if(h === '#home'){ switchTab('home', 'none'); return true; }
  if(h === '#updates'){
    if(typeof resetUpdatesFilters === 'function') resetUpdatesFilters(false);
    switchTab('updates', 'none');
    return true;
  }
  const mus = /^#updates[/]scope[/](.+)$/.exec(h);
  if(mus){
    if(typeof resetUpdatesFilters === 'function') resetUpdatesFilters(false);
    if(typeof activeUpdScope !== 'undefined') activeUpdScope = safeDecode(mus[1]);
    const ms0 = (typeof getFilteredUpdates === 'function') ? getFilteredUpdates() : [];
    if(ms0.length){ selectedUpdId = ms0[0].id; expandedUpdReleases[ms0[0].tag] = true; }
    switchTab('updates', 'none');
    return true;
  }
  const mur = /^#updates[/]rel[/](.+)$/.exec(h);
  if(mur){
    if(typeof resetUpdatesFilters === 'function') resetUpdatesFilters(false);
    const rt = safeDecode(mur[1]);
    if(typeof activeUpdRel !== 'undefined') activeUpdRel = rt;
    if(typeof expandedUpdReleases !== 'undefined') expandedUpdReleases[rt] = true;
    const mr0 = (typeof getFilteredUpdates === 'function') ? getFilteredUpdates() : [];
    if(mr0.length) selectedUpdId = mr0[0].id;
    switchTab('updates', 'none');
    return true;
  }
  const mu = /^#updates[/](.+)$/.exec(h);
  if(mu){ jumpToUpdates(safeDecode(mu[1]), false); return true; }
  if(h === '#subnodes' || h === '#analytics' || h === '#portfolio'){ switchTab('portfolio', 'none'); return true; }
  const mi = /^#intervals(?:[/](.+))?$/.exec(h);
  if(mi){
    resetIntervalFilters(false);
    if(mi[1]){
      const rawIv = safeDecode(mi[1]);
      if(/^[1-9]\\d*$/.test(rawIv) && DATA_CIS.some(x => x.ord === Number(rawIv))) selectedIvOrd = Number(rawIv);
      else { setValOf('iv-search', rawIv); const ho = findBestIvOrd(rawIv); if(ho) selectedIvOrd = ho; }
      const isMob = (typeof window !== 'undefined' && window.innerWidth && window.innerWidth < 1024);
      pendingScrollId = isMob ? 'iv-detail' : 'iv-filter-bar';
    }
    switchTab('intervals', 'none');
    return true;
  }
  const m = /^#(?:dossier|monograph)[/](.+)$/.exec(h);
  if(m){
    const res = resolveCandidateId(safeDecode(m[1]));
    if(res && DATA_PORT.some(x=>x.id===res.id)){
      if(res.sub) pendingDossierSec = 'subcard-' + res.sub;
      else pendingScrollId = 'view-dossiers';
      dossierId = res.id; selectedId = res.id;
      switchTab('dossiers', 'none');
      return true;
    }
  }
  const mt = /^#trials(?:[/](.+))?$/.exec(h);
  if(mt && typeof openTrialTarget === 'function'){
    if(mt[1]) openTrialTarget(safeDecode(mt[1]), '', '', 'none');
    else { if(typeof resetTrialFilters === 'function') resetTrialFilters(false); switchTab('trials', 'none'); }
    return true;
  }
  const mr = /^#replication(?:[/](?:cand[/]([^/]+)|trial[/]([^/]+)|([^/]+)))?$/.exec(h);
  if(mr && typeof openReplicationTarget === 'function'){
    if(mr[1]){
      const decCand = safeDecode(mr[1]);
      const rc = resolveCandidateId(decCand);
      const cKey = rc ? rc.id : decCand;
      openReplicationTarget('cand', cKey, cKey, 'dossiers', 'none');
    }
    else if(mr[2] && typeof openTrialTarget === 'function'){ openTrialTarget(safeDecode(mr[2]), '', '', 'none'); }
    else if(mr[3]){
      const decRep = safeDecode(mr[3]);
      const isLegacyTrial = decRep === 'trials' || decRep.toLowerCase() === 'intl' || /^(?:NCT\\d{8}|EUCT:|ACTRN|ISRCTN|ChiCTR|jRCT|CTR\\d)/i.test(decRep);
      if(isLegacyTrial && typeof openTrialTarget === 'function') openTrialTarget(decRep, '', '', 'none');
      else openReplicationTarget(decRep.startsWith('DS') ? 'ds' : (decRep.startsWith('EV-') ? 'ev' : 'run'), decRep, '', '', 'none');
    }
    else { switchTab('replication', 'none'); }
    return true;
  }
  return false;
}

const copyTimers = (typeof WeakMap !== 'undefined') ? new WeakMap() : null;
let lastCopyAnn = '';
function announceCopyStatus(msg){
  const el = document.getElementById('copy-live-status');
  if(!el) return;
  let out = msg;
  if(out === lastCopyAnn) out += '\\u00A0';
  lastCopyAnn = out;
  el.textContent = '';
  const setTxt = () => { el.textContent = out; };
  if(typeof requestAnimationFrame === 'function') requestAnimationFrame(setTxt);
  else setTxt();
}
function legacyCopyFallback(text){
  try {
    const prevFocus = document.activeElement;
    const ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.cssText = 'position:fixed;inset-block-start:0;opacity:0;pointer-events:none';
    document.body.appendChild(ta);
    ta.select();
    let ok = false;
    try { ok = Boolean(document.execCommand && document.execCommand('copy')); } finally {
      ta.remove();
      if(prevFocus && typeof prevFocus.focus === 'function'){
        try { prevFocus.focus({ preventScroll: true }); } catch(_e) { prevFocus.focus(); }
      }
    }
    return ok;
  } catch(_e) { return false; }
}
async function copyTextWithFeedback(btn, text){
  if(!btn || !text) return;
  let ok = false;
  try {
    if(navigator.clipboard && typeof navigator.clipboard.writeText === 'function'){
      await navigator.clipboard.writeText(text);
      ok = true;
    } else {
      ok = legacyCopyFallback(text);
    }
  } catch(_e) {
    ok = legacyCopyFallback(text);
  }
  const orig = (btn.dataset && (btn.dataset.orig || (btn.dataset.orig = btn.textContent))) || btn.textContent;
  if(copyTimers && copyTimers.has(btn)) clearTimeout(copyTimers.get(btn));
  btn.textContent = ok ? 'Copied \\u2713' : 'Copy failed';
  announceCopyStatus(ok ? 'Copied to clipboard' : 'Copy failed');
  const tid = setTimeout(() => { btn.textContent = orig; }, 1600);
  if(copyTimers) copyTimers.set(btn, tid);
}

document.querySelectorAll('.tab-btn').forEach(b => b.addEventListener('click', () => { if(b.dataset.tab === 'dossiers') dossierFromPortfolio = false; switchTab(b.dataset.tab); }));
document.addEventListener('click', e => {
  const raw = e.target;
  const tgt = raw && raw.closest ? raw : (raw && raw.parentElement && raw.parentElement.closest ? raw.parentElement : null);
  if(!tgt) return;
  const ccBtn = tgt.closest('[data-copy-cmd]');
  if(ccBtn){ e.preventDefault(); copyTextWithFeedback(ccBtn, ccBtn.getAttribute('data-copy-cmd')||''); return; }
  const tgBtn = tgt.closest('[data-toggle-detail-gate]');
  if(tgBtn){
    e.preventDefault(); e.stopPropagation();
    const gk = tgBtn.getAttribute('data-toggle-detail-gate')||'';
    const open = !expandedDetailGates[gk];
    expandedDetailGates[gk] = open;
    const bodyEl = document.getElementById(tgBtn.getAttribute('aria-controls')||'');
    if(bodyEl) bodyEl.setAttribute('data-clamped', open ? 'false' : 'true');
    tgBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    tgBtn.innerHTML = open ? 'Collapse &uarr;' : (tgBtn.getAttribute('data-more-lbl') || 'Read full details &darr;');
    if(!open){
      const db = document.getElementById('p-detail-body');
      const card = tgBtn.parentElement;
      if(db && card && db.getBoundingClientRect && card.getBoundingClientRect){
        const dTop = card.getBoundingClientRect().top - db.getBoundingClientRect().top;
        if(dTop < 0) db.scrollTop = Math.max(0, db.scrollTop + dTop - 8);
      }
    }
    return;
  }
  const omBtn = tgt.closest('[data-open-method]');
  if(omBtn){ e.preventDefault(); const md = document.getElementById('methodology-drawer'); if(md){ md.open = !md.open; if(md.open) scrollViewportTo('methodology-drawer', true); } return; }
  const oimBtn = tgt.closest('[data-open-iv-method]');
  if(oimBtn){ e.preventDefault(); const imd = document.getElementById('iv-method-drawer'); if(imd){ imd.open = !imd.open; if(imd.open) scrollViewportTo('iv-method-drawer', true); } return; }
  const csBtn = tgt.closest('[data-copy-sha]');
  if(csBtn){ e.preventDefault(); copyTextWithFeedback(csBtn, csBtn.getAttribute('data-copy-sha')||''); return; }
  const btBtn = tgt.closest('[data-back-to-top]');
  if(btBtn){ e.preventDefault(); try { window.scrollTo({top: 0, left: 0, behavior: 'smooth'}); } catch(_e) { window.scrollTo(0, 0); } return; }
  const usBtn = tgt.closest('[data-upd-scope]');
  if(usBtn){ e.preventDefault(); const nextSc = usBtn.getAttribute('data-upd-scope') || 'ALL'; activeUpdScope = (nextSc !== 'ALL' && activeUpdScope === nextSc) ? 'ALL' : nextSc; if(typeof clearClosedReleaseOverrides === 'function') clearClosedReleaseOverrides(); renderUpdatesWorkbench(); commitHistory('replace'); return; }
  const hufBtn = tgt.closest('[data-home-upd-filter]');
  if(hufBtn){
    e.preventDefault();
    const nextHf = hufBtn.getAttribute('data-home-upd-filter') || 'ALL';
    if(typeof homeDigestFilter !== 'undefined'){
      const prevHf = homeDigestFilter;
      homeDigestFilter = (nextHf !== 'ALL' && homeDigestFilter === nextHf) ? 'ALL' : nextHf;
      renderHomeReleaseDigest();
      const fTarget = (nextHf !== 'ALL') ? nextHf : (prevHf !== 'ALL' ? prevHf : 'PORTFOLIO_CHANGE');
      const nf = document.querySelector('#home-upd-digest [data-home-upd-filter="' + fTarget + '"]');
      if(nf && nf.focus) nf.focus();
      commitHistory('replace');
    }
    return;
  }
  const ousBtn = tgt.closest('[data-open-upd-scope]');
  if(ousBtn){ e.preventDefault(); resetUpdatesFilters(false); const sc = ousBtn.getAttribute('data-open-upd-scope') || 'ALL'; activeUpdScope = sc; const m0 = getFilteredUpdates(); if(m0.length){ selectedUpdId = m0[0].id; expandedUpdReleases[m0[0].tag] = true; } pendingScrollId = 'upd-filter-bar'; switchTab('updates', 'push', sc === 'ALL' ? '#updates' : ('#updates/scope/' + encodeURIComponent(sc))); return; }
  const ourBtn = tgt.closest('[data-open-upd-rel]');
  if(ourBtn){ e.preventDefault(); const relTag = ourBtn.getAttribute('data-open-upd-rel') || 'ALL'; resetUpdatesFilters(false); activeUpdRel = relTag; expandedUpdReleases[relTag] = true; const m0 = getFilteredUpdates(); if(m0.length) selectedUpdId = m0[0].id; pendingScrollId = 'upd-filter-bar'; switchTab('updates', 'push', relTag === 'ALL' ? '#updates' : ('#updates/rel/' + encodeURIComponent(relTag))); return; }
  const ouOldBtn = tgt.closest('[data-open-upd-older]');
  if(ouOldBtn){
    e.preventDefault();
    resetUpdatesFilters(false);
    if(typeof expandedUpdReleases !== 'undefined') Object.keys(expandedUpdReleases).forEach(k => delete expandedUpdReleases[k]);
    if(typeof DATA_RELEASE_META !== 'undefined'){ DATA_RELEASE_META.slice(1).forEach(r => { expandedUpdReleases[r.tag] = true; }); }
    const prevRelTag = (typeof DATA_RELEASE_META !== 'undefined' && DATA_RELEASE_META.length > 1) ? DATA_RELEASE_META[1].tag : '';
    const prevRow = prevRelTag ? (DATA_UPDATES || []).find(x => x.tag === prevRelTag) : null;
    if(prevRow) selectedUpdId = prevRow.id;
    const isMobOld = (typeof window !== 'undefined' && window.innerWidth && window.innerWidth < 1024);
    pendingScrollId = (isMobOld && prevRow) ? 'upd-detail' : 'upd-filter-bar';
    switchTab('updates', 'push', prevRow ? ('#updates/' + encodeURIComponent(prevRow.id)) : '#updates');
    return;
  }
  const ouidBtn = tgt.closest('[data-open-upd-id]');
  if(ouidBtn){ e.preventDefault(); jumpToUpdates(ouidBtn.getAttribute('data-open-upd-id') || '', true, '', 'home'); return; }
  const turBtn = tgt.closest('[data-toggle-upd-rel]');
  if(turBtn){ e.preventDefault(); const rTag = turBtn.getAttribute('data-toggle-upd-rel') || ''; const isF = Boolean(valOf('upd-search').trim() || activeUpdScope !== 'ALL' || activeUpdRel !== 'ALL' || activeUpdCat !== 'ALL'); const wasOpen = isF ? (expandedUpdReleases[rTag] !== false) : Boolean(expandedUpdReleases[rTag]); expandedUpdReleases[rTag] = !wasOpen; renderUpdatesWorkbench(); const nf = document.querySelector('[data-toggle-upd-rel="' + rTag + '"]'); if(nf && nf.focus) nf.focus(); return; }
  const uRow = tgt.closest('[data-select-upd]');
  if(uRow){
    e.preventDefault();
    const uv = uRow.getAttribute('data-select-upd') || '';
    const fromList = Boolean(uRow.closest('#upd-list'));
    const dirLbl = !fromList ? (uRow.getAttribute('aria-label') || '') : '';
    selectUpdate(uv, true);
    if(fromList){ const uf = document.querySelector('#upd-list [data-select-upd="' + uv + '"]'); if(uf && uf.focus) uf.focus(); }
    else if(dirLbl){ const df = document.querySelector('#upd-detail [aria-label="' + dirLbl + '"]'); if(df && df.focus) df.focus(); }
    return;
  }
  const utaBtn = tgt.closest('[data-upd-toggle-all]');
  if(utaBtn){ e.preventDefault(); updSubMode = utaBtn.getAttribute('data-upd-toggle-all') || 'all'; renderUpdateDetail(getFilteredUpdates()); const tf = document.querySelector('[data-upd-toggle-all]'); if(tf && tf.focus) tf.focus(); return; }
  const ruBtn = tgt.closest('[data-reset-updates]');
  if(ruBtn){ e.preventDefault(); resetUpdatesFilters(true); commitHistory('replace', '#updates'); return; }
  const juBtn = tgt.closest('[data-jump-updates]');
  if(juBtn){ e.preventDefault(); e.stopPropagation(); const fromD = activeTab === 'dossiers' ? dossierId : (activeTab === 'portfolio' ? selectedId : (activeTab === 'trials' ? selectedTrialNct : '')); jumpToUpdates(juBtn.getAttribute('data-jump-updates'), true, fromD, activeTab); return; }
  const hcpBtn = tgt.closest('[data-home-contrast-page]');
  if(hcpBtn){
    e.preventDefault();
    const rawP = hcpBtn.getAttribute('data-home-contrast-page') || '0';
    homeContrastPage = (rawP === 'ALL') ? 'ALL' : (parseInt(rawP, 10) || 0);
    homeContrastOpenIdx = -1;
    renderHomeContrastsPreview();
    return;
  }
  const hctBtn = tgt.closest('[data-home-contrast-toggle]');
  if(hctBtn){
    e.preventDefault();
    const gIdx = parseInt(hctBtn.getAttribute('data-home-contrast-toggle') || '-1', 10);
    homeContrastOpenIdx = (homeContrastOpenIdx === gIdx) ? -1 : gIdx;
    renderHomeContrastsPreview();
    const nf = document.querySelector('[data-home-contrast-toggle="' + gIdx + '"]');
    if(nf && nf.focus) nf.focus();
    return;
  }
  const hcxBtn = tgt.closest('[data-home-contrast-close]');
  if(hcxBtn){
    e.preventDefault();
    const prevIdx = homeContrastOpenIdx;
    homeContrastOpenIdx = -1;
    renderHomeContrastsPreview();
    if(prevIdx >= 0){
      const nf = document.querySelector('[data-home-contrast-toggle="' + prevIdx + '"]');
      if(nf && nf.focus) nf.focus();
    }
    return;
  }
  const owsBtn = tgt.closest('[data-open-ws]');
  if(owsBtn){
    e.preventDefault();
    openWhitespaceQueue(owsBtn.getAttribute('data-open-ws') || 'OPEN_WHITESPACE');
    return;
  }
  const hcBtn = tgt.closest('[data-home-contrasts]');
  if(hcBtn){
    e.preventDefault();
    homeContrastPage = 'ALL';
    if(activeTab !== 'home') switchTab('home', 'push');
    else renderHomeContrastsPreview();
    const strip = document.getElementById('home-contrasts-strip');
    if(strip && strip.scrollIntoView) strip.scrollIntoView({ behavior: 'smooth', block: 'start' });
    return;
  }
  const curRepFrom = () => activeTab==='dossiers' ? dossierId : (activeTab==='portfolio' ? selectedId : (activeTab==='intervals' ? ((DATA_CIS.find(x => x.ord === selectedIvOrd) || {}).pid || '') : (activeTab==='updates' ? 'Updates' : '')));
  const reBtn = tgt.closest('[data-open-rep-ev]');
  if(reBtn){ e.preventDefault(); e.stopPropagation(); openReplicationTarget('ev', reBtn.getAttribute('data-open-rep-ev'), curRepFrom(), activeTab); return; }
  const rrBtn = tgt.closest('[data-open-rep-run]');
  if(rrBtn){ e.preventDefault(); e.stopPropagation(); openReplicationTarget('run', rrBtn.getAttribute('data-open-rep-run'), curRepFrom(), activeTab); return; }
  const rtBtn = tgt.closest('[data-open-trials],[data-open-rep-trials]');
  if(rtBtn){ e.preventDefault(); e.stopPropagation(); const tk = rtBtn.getAttribute('data-open-trials') || rtBtn.getAttribute('data-open-rep-trials') || 'trials'; if(typeof openTrialTarget === 'function') openTrialTarget(tk, curRepFrom(), activeTab); return; }
  const rdBtn = tgt.closest('[data-open-rep-ds]');
  if(rdBtn){ e.preventDefault(); e.stopPropagation(); openReplicationTarget('ds', rdBtn.getAttribute('data-open-rep-ds'), curRepFrom(), activeTab); return; }
  const rcBtn = tgt.closest('[data-jump-rep-cand]');
  if(rcBtn){ e.preventDefault(); e.stopPropagation(); openReplicationTarget('cand', rcBtn.getAttribute('data-jump-rep-cand'), rcBtn.getAttribute('data-jump-rep-cand'), activeTab); return; }
  const retPBtn = tgt.closest('[data-return-portfolio]');
  if(retPBtn){ e.preventDefault(); const cid = retPBtn.getAttribute('data-return-portfolio')||''; if(cid && DATA_PORT.some(x=>x.id===cid)){ selectedId = cid; dossierId = cid; } pendingScrollId = (typeof window !== 'undefined' && window.innerWidth && window.innerWidth < 1024) ? 'p-detail' : 'p-filter-bar'; switchTab('portfolio', 'push'); return; }
  const retIvBtn = tgt.closest('[data-return-intervals]');
  if(retIvBtn){ e.preventDefault(); jumpToIntervals(retIvBtn.getAttribute('data-return-intervals')||''); return; }
  const retUpdBtn = tgt.closest('[data-return-updates]');
  if(retUpdBtn){ e.preventDefault(); if(typeof repReturnDossier !== 'undefined') repReturnDossier = ''; if(typeof repReturnTab !== 'undefined') repReturnTab = 'dossiers'; if(typeof trialReturnDossier !== 'undefined') trialReturnDossier = ''; if(typeof trialReturnTab !== 'undefined') trialReturnTab = ''; pendingScrollId = 'upd-filter-bar'; switchTab('updates', 'push'); return; }
  const retTrBtn = tgt.closest('[data-return-trials]');
  if(retTrBtn){
    e.preventDefault();
    const tid = retTrBtn.getAttribute('data-return-trials') || '';
    if(typeof updReturnDossier !== 'undefined') updReturnDossier = '';
    if(typeof updReturnTab !== 'undefined') updReturnTab = 'dossiers';
    if(tid && typeof selectedTrialNct !== 'undefined') selectedTrialNct = tid;
    pendingScrollId = (typeof window !== 'undefined' && window.innerWidth && window.innerWidth < 1024) ? 'tr-detail' : 'tr-filter-bar';
    switchTab('trials', 'push');
    return;
  }
  const rmBtn = tgt.closest('[data-rep-mode]');
  if(rmBtn){
    e.preventDefault();
    const nextM = rmBtn.getAttribute('data-rep-mode') || 'runs';
    const rsEl = document.getElementById('rep-search');
    const rfEl = document.getElementById('rep-filter');
    if(nextM === repMode && ((rfEl && rfEl.value !== 'ALL') || (rsEl && rsEl.value.trim()))){
      if(rsEl) rsEl.value = '';
      if(rfEl) rfEl.value = 'ALL';
      renderReplicationWorkbench();
    } else {
      setRepMode(nextM);
    }
    commitHistory('replace');
    return;
  }
  const rsfBtn = tgt.closest('[data-rep-subfilter]');
  if(rsfBtn){
    e.preventDefault();
    const nextF = rsfBtn.getAttribute('data-rep-subfilter') || 'ALL';
    const rfEl = document.getElementById('rep-filter');
    if(rfEl) rfEl.value = (nextF !== 'ALL' && rfEl.value === nextF) ? 'ALL' : nextF;
    renderReplicationWorkbench();
    commitHistory('replace');
    return;
  }
  const tKpiBtn = tgt.closest('[data-trial-kpi]');
  if(tKpiBtn){
    e.preventDefault();
    const nextK = tKpiBtn.getAttribute('data-trial-kpi') || 'ALL';
    const tfEl = document.getElementById('tr-filter');
    const tsEl = document.getElementById('tr-scope');
    const tqEl = document.getElementById('tr-search');
    const curK = (tfEl ? tfEl.value : 'ALL');
    const sameActive = nextK !== 'ALL' && curK === nextK && (!tsEl || tsEl.value === 'ALL') && (!tqEl || !tqEl.value.trim());
    if(tqEl) tqEl.value = '';
    if(tsEl) tsEl.value = 'ALL';
    if(tfEl) tfEl.value = sameActive ? 'ALL' : nextK;
    if(typeof renderTrialsWorkbench === 'function') renderTrialsWorkbench();
    commitHistory('replace');
    return;
  }
  const tsfBtn = tgt.closest('[data-trial-subfilter]');
  if(tsfBtn){
    e.preventDefault();
    const nextF = tsfBtn.getAttribute('data-trial-subfilter') || 'ALL';
    const tfEl = document.getElementById('tr-filter');
    if(tfEl) tfEl.value = (nextF !== 'ALL' && tfEl.value === nextF) ? 'ALL' : nextF;
    if(typeof renderTrialsWorkbench === 'function') renderTrialsWorkbench();
    commitHistory('replace');
    return;
  }
  const srtTrBtn = tgt.closest('[data-sort-trials]');
  if(srtTrBtn){
    e.preventDefault();
    trialSort = trialSort === 'relevance' ? 'date_desc' : (trialSort === 'date_desc' ? 'date_asc' : 'relevance');
    if(typeof renderTrialsWorkbench === 'function') renderTrialsWorkbench();
    commitHistory('replace');
    const dirTxt = trialSort === 'date_desc' ? 'descending by completion date' : (trialSort === 'date_asc' ? 'ascending by completion date' : 'active ALS relevance order');
    const trRows = document.querySelectorAll('#tr-tbody tr[data-trial-select]').length;
    announceCopyStatus(`Sorted Clinical Trials ${dirTxt}, ${trRows} rows`);
    const nf = document.querySelector('[data-sort-trials]');
    if(nf && nf.focus) nf.focus();
    return;
  }
  const tsRow = tgt.closest('[data-trial-select]');
  if(tsRow){
    selectedTrialNct = tsRow.getAttribute('data-trial-select');
    if(typeof renderTrialsWorkbench === 'function') renderTrialsWorkbench();
    const trBody = document.getElementById('tr-detail-body');
    if(trBody) trBody.scrollTop = 0;
    scrollViewportTo('tr-detail', true);
    commitHistory('replace');
    return;
  }
  const rtrBtn = tgt.closest('[data-reset-trials]');
  if(rtrBtn){ e.preventDefault(); if(typeof resetTrialFilters === 'function') resetTrialFilters(true); commitHistory('replace', '#trials'); return; }
  const mcBtn = tgt.closest('[data-run-mc-power]');
  if(mcBtn){ e.preventDefault(); if(typeof runMirocalsMonteCarlo === 'function') runMirocalsMonteCarlo(); return; }
  const rsRow = tgt.closest('[data-rep-select]');
  if(rsRow){
    selectedRepKey = rsRow.getAttribute('data-rep-select');
    renderReplicationWorkbench();
    scrollViewportTo('rep-detail', true);
    commitHistory('replace');
    return;
  }
  const dgBtn = tgt.closest('[data-rep-dag]');
  if(dgBtn){
    e.preventDefault();
    const [m,f] = dgBtn.getAttribute('data-rep-dag').split('|');
    const rfEl = document.getElementById('rep-filter');
    const nextF = (m === repMode && f !== 'ALL' && rfEl && rfEl.value === f) ? 'ALL' : f;
    setRepMode(m, false, true);
    if(rfEl) rfEl.value = nextF;
    renderReplicationWorkbench();
    scrollViewportTo('rep-workbench-bar', true);
    commitHistory('replace');
    return;
  }
  const rrpBtn = tgt.closest('[data-reset-rep]');
  if(rrpBtn){
    e.preventDefault();
    repReturnDossier = '';
    repReturnTab = 'dossiers';
    const rsEl = document.getElementById('rep-search');
    if(rsEl) rsEl.value = '';
    const rfEl = document.getElementById('rep-filter');
    if(rfEl) rfEl.value = 'ALL';
    renderReplicationWorkbench();
    commitHistory('replace', '#replication');
    return;
  }
  const dlBtn = tgt.closest('[data-dl-reg]');
  if(dlBtn){ e.preventDefault(); exportRegistryBlob(dlBtn.getAttribute('data-dl-reg')); return; }
  const dsBtn = tgt.closest('[data-open-dossier-sec]');
  if(dsBtn){ e.preventDefault(); e.stopPropagation(); const [did, sid] = (dsBtn.getAttribute('data-open-dossier-sec')||'').split('|'); dossierFromPortfolio = (activeTab === 'portfolio'); pendingDossierSec = sid || ''; openDossier(did); return; }
  const scBtn = tgt.closest('[data-scroll-sec]');
  if(scBtn){
    e.preventDefault();
    const sid = scBtn.getAttribute('data-scroll-sec') || '';
    scrollViewportTo(sid, true);
    const tEl = document.getElementById(sid);
    if(tEl && tEl.focus){ try { tEl.focus({ preventScroll: true }); } catch(_e) {} }
    return;
  }
  const wBtn = tgt.closest('[data-open-dossier]');
  if(wBtn){ e.preventDefault(); e.stopPropagation(); dossierFromPortfolio = (activeTab === 'portfolio' || (activeTab === 'dossiers' && dossierFromPortfolio)); pendingDossierSec = ''; openDossier(wBtn.getAttribute('data-open-dossier')); return; }
  const wsBtn = tgt.closest('[data-dossier-slice]');
  if(wsBtn){ e.preventDefault(); setDossierSlice(wsBtn.getAttribute('data-dossier-slice')); commitHistory('replace'); return; }
  const rdnBtn = tgt.closest('[data-reset-d-nav]');
  if(rdnBtn){ e.preventDefault(); resetDossierNav(); commitHistory('replace'); return; }
  const plBtn = tgt.closest('[data-p-lens]');
  if(plBtn){ e.preventDefault(); const nextLens = plBtn.getAttribute('data-p-lens') || 'ALL'; activeLens = (nextLens !== 'ALL' && activeLens === nextLens) ? 'ALL' : nextLens; activeQuick = ''; renderPortfolio(); commitHistory('replace'); return; }
  const trBtn = tgt.closest('[data-toggle-d-rail]');
  if(trBtn){ e.preventDefault(); toggleDossierRail(); return; }
  const jiBtn = tgt.closest('[data-jump-intervals]');
  if(jiBtn){ e.preventDefault(); e.stopPropagation(); jumpToIntervals(jiBtn.getAttribute('data-jump-intervals')); return; }
  const riBtn = tgt.closest('[data-reset-intervals]');
  if(riBtn){ e.preventDefault(); resetIntervalFilters(true); commitHistory('replace', '#intervals'); return; }
  const tBtn = tgt.closest('[data-switch-tab]');
  if(tBtn){
    e.preventDefault();
    const destT = tBtn.getAttribute('data-switch-tab');
    if(destT === 'intervals' && tBtn.classList && tBtn.classList.contains('kpi-btn')) pendingScrollId = 'iv-filter-bar';
    switchTab(destT);
    return;
  }
  const qBtn = tgt.closest('[data-quick-filter]');
  if(qBtn){ e.preventDefault(); quickFilter(qBtn.getAttribute('data-quick-filter')); return; }
  const rBtn = tgt.closest('[data-reset-filters]');
  if(rBtn){ e.preventDefault(); resetPortfolioFilters(true, 'ALL'); commitHistory('replace', '#portfolio'); return; }
  const cRow = tgt.closest('[data-select-cand]');
  if(cRow){ selectCand(cRow.getAttribute('data-select-cand'), true); return; }
  const ivRow = tgt.closest('[data-select-iv]');
  if(ivRow){ selectInterval(ivRow.getAttribute('data-select-iv'), true); }
});
document.addEventListener('keydown', e => {
  const act = document.activeElement;
  const tag = act && act.tagName ? String(act.tagName).toUpperCase() : '';
  if(act && act.dataset && act.dataset.tab && (e.key === 'ArrowRight' || e.key === 'ArrowLeft')){
    const tabs = ['home','portfolio','dossiers','intervals','trials','replication','updates'];
    const ti = tabs.indexOf(act.dataset.tab);
    if(ti >= 0){
      e.preventDefault();
      const nextTab = tabs[(ti + (e.key === 'ArrowRight' ? 1 : -1) + tabs.length) % tabs.length];
      switchTab(nextTab);
      const nb = document.getElementById('tab-btn-' + nextTab);
      if(nb && nb.focus) nb.focus();
      return;
    }
  }
  if(activeTab === 'dossiers' && !e.ctrlKey && !e.metaKey && !e.altKey && tag !== 'INPUT' && tag !== 'SELECT' && tag !== 'TEXTAREA' && (e.key === '[' || e.key === ']')){
    const fl = (typeof getFilteredDossierList === 'function') ? getFilteredDossierList() : [];
    const pool = (fl.length >= 2 && fl.some(x => x.id === dossierId)) ? fl : DATA_PORT;
    const idx = pool.findIndex(x => x.id === dossierId);
    if(idx >= 0){
      e.preventDefault();
      const step = e.key === '[' ? -1 : 1;
      openDossier(pool[(idx + step + pool.length) % pool.length].id);
      return;
    }
  }
  if(e.key === 'ArrowDown' || e.key === 'ArrowUp'){
    const rawA = e.target;
    const step = e.key === 'ArrowDown' ? 1 : -1;
    const moveRow = (selAttr, tbodyId, onSelect) => {
      const tr = rawA && rawA.closest ? rawA.closest('tr[' + selAttr + ']') : null;
      if(!tr || rawA !== tr) return false;
      const tb = document.getElementById(tbodyId);
      if(!tb) return false;
      const list = Array.from(tb.querySelectorAll('tr[' + selAttr + ']'));
      const i = list.indexOf(tr);
      if(i < 0) return false;
      const next = list[i + step];
      if(!next) return false;
      e.preventDefault();
      const val = next.getAttribute(selAttr);
      onSelect(val);
      const nf = tb.querySelector('tr[' + selAttr + '="' + val + '"]');
      if(nf && nf.focus) nf.focus();
      return true;
    };
    if(moveRow('data-select-cand', 'p-tbody', v => selectCand(v, false))) return;
    if(moveRow('data-select-iv', 'iv-tbody', v => selectInterval(v, false))) return;
    if(moveRow('data-trial-select', 'tr-tbody', v => { selectedTrialNct = v; if(typeof renderTrialsWorkbench === 'function') renderTrialsWorkbench(); commitHistory('replace'); })) return;
    if(moveRow('data-rep-select', 'rep-tbody', v => { selectedRepKey = v; renderReplicationWorkbench(); commitHistory('replace'); })) return;
    const uOpt = rawA && rawA.closest ? rawA.closest('[data-select-upd]') : null;
    if(uOpt && rawA === uOpt){
      const ul = document.getElementById('upd-list');
      if(ul){
        const uList = Array.from(ul.querySelectorAll('[data-select-upd]'));
        const ui = uList.indexOf(uOpt);
        const uNext = ui >= 0 ? uList[ui + step] : null;
        if(uNext){
          e.preventDefault();
          const uv = uNext.getAttribute('data-select-upd');
          selectUpdate(uv, false);
          commitHistory('replace');
          const uf = ul.querySelector('[data-select-upd="' + uv + '"]');
          if(uf && uf.focus) uf.focus();
          return;
        }
      }
    }
  }
  if(e.key !== 'Enter' && e.key !== ' ') return;
  const raw = e.target;
  const dgBtn = raw && raw.closest ? raw.closest('[data-rep-dag]') : null;
  if(dgBtn && raw === dgBtn){ e.preventDefault(); const actVal = dgBtn.getAttribute('data-rep-dag'); const [m,f] = actVal.split('|'); const rfEl = document.getElementById('rep-filter'); const nextF = (m === repMode && f !== 'ALL' && rfEl && rfEl.value === f) ? 'ALL' : f; setRepMode(m, false, true); if(rfEl) rfEl.value = nextF; renderReplicationWorkbench(); const rfDag = document.querySelector('[data-rep-dag="' + actVal + '"]'); if(rfDag && rfDag.focus) rfDag.focus(); scrollViewportTo('rep-workbench-bar', true); return; }
  const tsRowK = raw && raw.closest ? raw.closest('tr[data-trial-select]') : null;
  if(tsRowK && raw === tsRowK){
    e.preventDefault();
    selectedTrialNct = tsRowK.getAttribute('data-trial-select');
    if(typeof renderTrialsWorkbench === 'function') renderTrialsWorkbench();
    const trBody = document.getElementById('tr-detail-body');
    if(trBody) trBody.scrollTop = 0;
    commitHistory('replace');
    const tf = document.querySelector('#tr-tbody tr[data-trial-select="' + selectedTrialNct + '"]');
    if(tf && tf.focus) tf.focus({preventScroll:true});
    scrollViewportTo('tr-detail', true);
    return;
  }
  const rsRow = raw && raw.closest ? raw.closest('tr[data-rep-select]') : null;
  if(rsRow && raw === rsRow){
    e.preventDefault();
    selectedRepKey = rsRow.getAttribute('data-rep-select');
    renderReplicationWorkbench();
    commitHistory('replace');
    const rf = document.querySelector('#rep-tbody tr[data-rep-select="' + selectedRepKey + '"]');
    if(rf && rf.focus) rf.focus({preventScroll:true});
    scrollViewportTo('rep-detail', true);
    return;
  }
  const cRow = raw && raw.closest ? raw.closest('tr[data-select-cand]') : null;
  if(cRow && raw === cRow){ e.preventDefault(); selectCand(cRow.getAttribute('data-select-cand'), true); return; }
  const ivRow = raw && raw.closest ? raw.closest('tr[data-select-iv]') : null;
  if(ivRow && raw === ivRow){ e.preventDefault(); selectInterval(ivRow.getAttribute('data-select-iv'), true); return; }
  const uRowK = raw && raw.closest ? raw.closest('[data-select-upd]') : null;
  if(uRowK && raw === uRowK){
    e.preventDefault();
    const uv = uRowK.getAttribute('data-select-upd') || '';
    const fromList = Boolean(uRowK.closest('#upd-list'));
    const dirLbl = !fromList ? (uRowK.getAttribute('aria-label') || '') : '';
    selectUpdate(uv, true);
    if(fromList){ const uf = document.querySelector('#upd-list [data-select-upd="' + uv + '"]'); if(uf && uf.focus) uf.focus(); }
    else if(dirLbl){ const df = document.querySelector('#upd-detail [aria-label="' + dirLbl + '"]'); if(df && df.focus) df.focus(); }
  }
});
function bindDebouncedSearch(el, fn, waitMs=80){
  if(!el) return;
  let tid = 0;
  el.addEventListener('input', () => {
    if(tid) clearTimeout(tid);
    if(!el.value || typeof setTimeout !== 'function'){ tid = 0; fn(); return; }
    tid = setTimeout(() => { tid = 0; fn(); }, waitMs);
  });
}
const mobTabEl = document.getElementById('mob-tab-select');
if(mobTabEl) mobTabEl.addEventListener('change', e => { const dest = e.target.value; if(dest && dest !== activeTab){ dossierFromPortfolio = false; switchTab(dest, 'push'); } });
const pMobFBtn = document.getElementById('p-mob-filters-btn');
const pAdvF = document.getElementById('p-adv-filters');
if(pMobFBtn && pAdvF){
  pMobFBtn.addEventListener('click', () => {
    const open = pAdvF.classList.contains('hidden');
    pAdvF.classList.toggle('hidden', !open);
    pAdvF.classList.toggle('flex', open);
    pAdvF.classList.toggle('flex-wrap', open);
    pAdvF.classList.toggle('items-center', open);
    pMobFBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    renderPortfolio();
  });
}
bindDebouncedSearch(document.getElementById('p-search'), () => { activeQuick = ''; renderPortfolio(); applyCssSearchHighlights(['p-tbody', 'p-detail'], valOf('p-search')); commitHistory('replace'); });
['p-origin','p-dec','p-tier','p-ws','p-sort'].forEach(id => {
  const el = document.getElementById(id);
  if(el) el.addEventListener('change', () => { activeQuick = ''; if(id!=='p-sort') activeEpi = 'ALL'; renderPortfolio(); applyCssSearchHighlights(['p-tbody', 'p-detail'], valOf('p-search')); commitHistory('replace'); });
});
['iv-status','iv-origin','iv-leads'].forEach(id => document.getElementById(id).addEventListener('change', () => { renderIntervals(); applyCssSearchHighlights(['iv-tbody', 'iv-detail'], valOf('iv-search')); commitHistory('replace'); }));
bindDebouncedSearch(document.getElementById('iv-search'), () => { renderIntervals(); applyCssSearchHighlights(['iv-tbody', 'iv-detail'], valOf('iv-search')); commitHistory('replace'); });
bindDebouncedSearch(document.getElementById('d-search'), () => { renderDossierSidebar(); applyCssSearchHighlights(['d-nav'], valOf('d-search')); commitHistory('replace'); });
const dLensEl = document.getElementById('d-lens');
if(dLensEl) dLensEl.addEventListener('change', e => { setDossierLens(e.target.value); commitHistory('replace'); });
document.getElementById('d-mobile-select').addEventListener('change', e => openDossier(e.target.value));
bindDebouncedSearch(document.getElementById('tr-search'), () => { if(typeof renderTrialsWorkbench === 'function') renderTrialsWorkbench(); applyCssSearchHighlights(['tr-tbody', 'tr-detail'], valOf('tr-search')); commitHistory('replace'); });
const trF = document.getElementById('tr-filter');
if(trF) trF.addEventListener('change', () => { if(typeof renderTrialsWorkbench === 'function') renderTrialsWorkbench(); applyCssSearchHighlights(['tr-tbody', 'tr-detail'], valOf('tr-search')); commitHistory('replace'); });
const trS = document.getElementById('tr-scope');
if(trS) trS.addEventListener('change', () => { if(typeof renderTrialsWorkbench === 'function') renderTrialsWorkbench(); applyCssSearchHighlights(['tr-tbody', 'tr-detail'], valOf('tr-search')); commitHistory('replace'); });
bindDebouncedSearch(document.getElementById('rep-search'), () => { renderReplicationWorkbench(); applyCssSearchHighlights(['rep-tbody', 'rep-detail'], valOf('rep-search')); commitHistory('replace'); });
const repF = document.getElementById('rep-filter');
if(repF) repF.addEventListener('change', () => { renderReplicationWorkbench(); applyCssSearchHighlights(['rep-tbody', 'rep-detail'], valOf('rep-search')); commitHistory('replace'); });
bindDebouncedSearch(document.getElementById('upd-search'), () => {
  const qNow = valOf('upd-search').trim();
  if(typeof updReturnDossier !== 'undefined' && updReturnDossier && qNow.toUpperCase() !== updReturnDossier.toUpperCase()){
    updReturnDossier = '';
    updReturnTab = '';
  }
  if(typeof clearClosedReleaseOverrides === 'function') clearClosedReleaseOverrides();
  renderUpdatesWorkbench();
  applyCssSearchHighlights(['upd-list', 'upd-detail'], qNow);
  commitHistory('replace');
});
const updRel = document.getElementById('upd-release');
if(updRel) updRel.addEventListener('change', e => { activeUpdRel = e.target.value || 'ALL'; if(activeUpdRel !== 'ALL') expandedUpdReleases[activeUpdRel] = true; renderUpdatesWorkbench(); commitHistory('replace'); });
const updCat = document.getElementById('upd-cat');
if(updCat) updCat.addEventListener('change', e => { activeUpdCat = e.target.value || 'ALL'; if(typeof clearClosedReleaseOverrides === 'function') clearClosedReleaseOverrides(); renderUpdatesWorkbench(); commitHistory('replace'); });
const sbBody = document.getElementById('sandbox-body');
if(sbBody){
  const onSbEvent = e => {
    if(e.target && e.target.id === 'sb-m-pre') document.getElementById('sb-m-p0').value = e.target.value;
    if(e.target && e.target.id === 'sb-s-mode' && e.target.value === 'mwc'){
      const slEl = document.getElementById('sb-s-l');
      if(slEl && parseFloat(slEl.value) < 8) slEl.value = '65';
    }
    updateSandboxes();
  };
  const isChangeOnlyCtrl = el => Boolean(el && (el.tagName === 'SELECT' || el.type === 'checkbox'));
  sbBody.addEventListener('input', e => { if(!isChangeOnlyCtrl(e.target)) onSbEvent(e); });
  sbBody.addEventListener('change', e => { if(isChangeOnlyCtrl(e.target)) onSbEvent(e); });
}
window.addEventListener('popstate', e => {
  isRestoringHistory = true;
  try {
    if(!(e.state && restoreHistorySnapshot(e.state))){
      if(!syncFromHash(true)) switchTab('home', 'none');
    }
  } finally {
    isRestoringHistory = false;
  }
  commitHistory('replace');
});
window.addEventListener('hashchange', () => {
  if(isRestoringHistory) return;
  const curH = (!location.hash || location.hash === '#') ? '#home' : location.hash;
  if(history.state && history.state.hash === curH) return;
  isRestoringHistory = true;
  try {
    if(!syncFromHash(true)) switchTab('home', 'none');
  } finally {
    isRestoringHistory = false;
  }
  commitHistory('replace');
});
document.addEventListener('focusin', e => {
  const cl = e.target && e.target.closest ? e.target.closest('.gate-clamp[data-clamped="true"]') : null;
  if(!cl || (e.target.offsetTop + e.target.offsetHeight <= cl.clientHeight)) return;
  const btn = cl.parentElement ? cl.parentElement.querySelector('[data-toggle-detail-gate]') : null;
  if(btn) btn.click();
});
let repInitReady = false;
let clampRaf = 0;
window.addEventListener('resize', () => {
  if(typeof syncDetailClamps !== 'function') return;
  if(typeof requestAnimationFrame !== 'function'){ syncDetailClamps(); return; }
  if(clampRaf) return;
  clampRaf = requestAnimationFrame(() => { clampRaf = 0; syncDetailClamps(); });
});
const mainEl = document.getElementById('main-content');
if(mainEl && SUPPORTS_UNTIL_FOUND){
  mainEl.addEventListener('beforematch', e => {
    const panel = e.target && e.target.closest ? e.target.closest('[role="tabpanel"]') : null;
    if(panel && panel.id && panel.id.startsWith('view-')){
      const tabId = panel.id.slice(5);
      if(tabId && tabId !== activeTab) switchTab(tabId, 'push', '', true);
    }
  });
}
if(!syncFromHash(false)) switchTab('home', 'none');
commitHistory('replace');
</script>
</body>
</html>
"""
