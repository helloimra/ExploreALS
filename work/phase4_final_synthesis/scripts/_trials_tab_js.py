"""Client-side Tab 4 (4. Clinical Trials) Master-Detail Workbench, Scope/Role Filters, Completion Sorter & Inspector."""
from __future__ import annotations

TRIALS_TAB_JS = r"""
let selectedTrialNct = '';
let lastDetailTrialNct = '';
let trialSort = 'relevance';
let trialReturnDossier = '';
let trialReturnTab = '';
let trialInitReady = false;

const TRIAL_ACTIVE_STATUSES = new Set([
  'RECRUITING',
  'NOT_YET_RECRUITING',
  'ACTIVE_NOT_RECRUITING',
  'ENROLLING_BY_INVITATION',
  'AVAILABLE',
]);

const TRIAL_STATUS_LABELS = {
  RECRUITING: 'Recruiting',
  NOT_YET_RECRUITING: 'Not yet recruiting',
  ACTIVE_NOT_RECRUITING: 'Active, not recruiting',
  ENROLLING_BY_INVITATION: 'Enrolling by invitation',
  COMPLETED: 'Completed',
  TERMINATED: 'Terminated',
  WITHDRAWN: 'Withdrawn',
  SUSPENDED: 'Suspended',
  HALTED: 'Halted (Temporary)',
  UNKNOWN: 'Unknown status',
  AVAILABLE: 'Available',
  NO_LONGER_AVAILABLE: 'No longer available',
  TEMPORARILY_NOT_AVAILABLE: 'Temporarily not available',
};

function fmtTrialStatus(st){
  if(!st) return 'Unknown';
  if(TRIAL_STATUS_LABELS[st]) return TRIAL_STATUS_LABELS[st];
  const s = String(st).toLowerCase().replace(/_/g, ' ');
  return s.charAt(0).toUpperCase() + s.slice(1);
}

function fmtTrialPhase(ph){
  if(!ph || ph === 'NA' || ph === 'NOT_APPLICABLE') return 'N/A';
  const parts = String(ph).split(/[;/]+/).map(p => {
    const t = p.trim();
    if(!t || t === 'NA' || t === 'NOT_APPLICABLE') return '';
    if(t === 'EARLY_PHASE1') return 'Early Phase 1';
    const m = /^PHASE(\d)$/.exec(t);
    return m ? ('Phase ' + m[1]) : t.replace(/_/g, ' ');
  }).filter(Boolean);
  if(!parts.length) return 'N/A';
  if(parts.length === 2 && parts[0].startsWith('Phase ') && parts[1].startsWith('Phase ')){
    return 'Phase ' + parts[0].slice(6) + '/' + parts[1].slice(6);
  }
  return parts.join(' / ');
}

function fmtTrialTypeTag(tp){
  const v = String(tp || '').toUpperCase().trim();
  if(v === 'ESTIMATED') return ' (Est.)';
  if(v === 'ACTUAL') return ' (Actual)';
  if(v === 'CONTINUING_AT_HALT') return ' (continuing at halt)';
  return '';
}

function fmtTrialDateBox(dt, tp){
  if(!dt) return 'N/A';
  return dt + fmtTrialTypeTag(tp);
}

function fmtTrialEnrBox(enr, tp){
  if(!enr || enr === 'N/A') return 'N/A';
  return 'N = ' + enr + fmtTrialTypeTag(tp);
}

function fmtTrialScope(ind){
  if(ind === 'ALS_CLINICAL') return 'ALS Clinical';
  if(ind === 'HEALTHY_VOLUNTEER_PK_PD') return 'Healthy-Volunteer PK/PD';
  if(ind === 'MIXED_NEURODEGENERATION_INCLUDES_ALS') return 'Mixed Neurodegeneration (Incl. ALS)';
  if(ind === 'NON_ALS_MECHANISM_OR_SAFETY_COMPARATOR') return 'Non-ALS Comparator';
  return ind ? String(ind).replace(/_/g, ' ') : '';
}

function getAllTrials(){
  const ct = (typeof DATA_TRIALS !== 'undefined' ? DATA_TRIALS : []).map(t => (t.reg ? t : Object.assign({reg: 'ClinicalTrials.gov'}, t)));
  const intl = (typeof DATA_INTL_TRIALS !== 'undefined' ? DATA_INTL_TRIALS : []);
  return ct.concat(intl);
}

function isIntlTrial(t){
  return Boolean(t && t.reg && t.reg !== 'ClinicalTrials.gov');
}

function getTrialFilterDefs(){
  const tr = getAllTrials();
  const ctCnt = tr.filter(t => !isIntlTrial(t)).length;
  const intlCnt = tr.filter(t => isIntlTrial(t)).length;
  const actCnt = tr.filter(t => TRIAL_ACTIVE_STATUSES.has(t.st)).length;
  const linkCnt = tr.filter(t => t.eals && t.eals !== 'NONE').length;
  const resCnt = tr.filter(t => t.res === 'true').length;
  const rdCnt = tr.filter(t => t.role === 'ACTIVE_PORTFOLIO_READOUT').length;
  const futCnt = tr.filter(t => t.role === 'SAFETY_OR_FUTILITY_BENCHMARK').length;
  return [
    {v:'ALL', opt:`Trial Filter: All (${tr.length})`, pill:`All Trials (${tr.length})`},
    {v:'CTGOV', opt:`ClinicalTrials.gov (${ctCnt})`, pill:`ClinicalTrials.gov (${ctCnt})`},
    {v:'INTL', opt:`International Non-CT.gov (${intlCnt})`, pill:`International (${intlCnt})`},
    {v:'ACTIVE', opt:`Active / Recruiting (${actCnt})`, pill:`Active / Recruiting (${actCnt})`},
    {v:'PORTFOLIO_LINKED', opt:`Portfolio-Linked (${linkCnt})`, pill:`Portfolio-Linked (${linkCnt})`},
    {v:'RESULTS', opt:`Posted Results (${resCnt})`, pill:`Posted Results (${resCnt})`},
    {v:'ACTIVE_PORTFOLIO_READOUT', opt:`Active Portfolio Readouts (${rdCnt})`, pill:`Portfolio Readouts (${rdCnt})`},
    {v:'SAFETY_OR_FUTILITY_BENCHMARK', opt:`Safety / Futility Benchmarks (${futCnt})`, pill:`Safety / Futility (${futCnt})`}
  ];
}

function populateTrialFilterOptions(){
  const sel = document.getElementById('tr-filter');
  if(!sel) return;
  const cur = sel.value || 'ALL';
  const defs = getTrialFilterDefs();
  sel.innerHTML = defs.map(o => `<option value="${esc(o.v)}">${esc(o.opt)}</option>`).join('');
  if(defs.some(o => o.v === cur)) sel.value = cur;
}

function renderTrialSubfilterBar(){
  const bar = document.getElementById('tr-subfilter-bar');
  if(!bar) return;
  const defs = getTrialFilterDefs().filter(o => !['ACTIVE', 'PORTFOLIO_LINKED', 'INTL'].includes(o.v));
  const fv = ((document.getElementById('tr-filter')||{}).value||'ALL');
  bar.innerHTML = defs.map(o => {
    const on = o.v === fv;
    const cls = on
      ? 'bg-[var(--primary)] text-[var(--primary-foreground)] border-[var(--primary)] font-semibold'
      : 'bg-[var(--background)] text-[var(--muted-foreground)] border-[var(--border)] hover:text-[var(--foreground)] hover:border-[var(--primary)]';
    return `<button type="button" data-trial-subfilter="${esc(o.v)}" aria-pressed="${on?'true':'false'}" class="px-2 py-0.5 rounded border font-mono text-xs whitespace-nowrap shrink-0 cursor-pointer ${cls}">${esc(o.pill)}</button>`;
  }).join('');
}

function syncTrialKpiHighlight(){
  const q = ((document.getElementById('tr-search')||{}).value||'').trim();
  const fv = ((document.getElementById('tr-filter')||{}).value||'ALL');
  const sv = ((document.getElementById('tr-scope')||{}).value||'ALL');
  const activeKey = (!q && sv === 'ALL') ? fv : '';
  document.querySelectorAll('[data-trial-kpi]').forEach(btn => {
    const k = btn.getAttribute('data-trial-kpi') || '';
    const on = Boolean(activeKey && k === activeKey);
    btn.classList.toggle('ring-2', on);
    btn.classList.toggle('ring-[var(--primary)]', on);
    btn.classList.toggle('bg-[var(--content)]', on);
    btn.setAttribute('aria-pressed', on ? 'true' : 'false');
  });
}

function renderTrialInspector(isEmpty=false){
  const box = document.getElementById('tr-detail');
  if(!box) return;
  const retBtn = trialReturnDossier
    ? (trialReturnTab === 'portfolio'
      ? `<button type="button" data-return-portfolio="${esc(trialReturnDossier)}" class="text-[var(--link)] underline font-semibold cursor-pointer">&larr; Return to ${esc(trialReturnDossier)} in Triage Table</button>`
      : (trialReturnTab === 'intervals'
        ? `<button type="button" data-return-intervals="${esc(trialReturnDossier)}" class="text-[var(--link)] underline font-semibold cursor-pointer">&larr; Return to ${esc(trialReturnDossier)} in Splice Windows</button>`
        : ((trialReturnTab === 'home' || trialReturnTab === 'updates')
          ? `<button type="button" data-return-updates="1" class="text-[var(--link)] underline font-semibold cursor-pointer">&larr; Return to Research Log</button>`
          : `<button type="button" data-open-dossier="${esc(trialReturnDossier)}" class="text-[var(--link)] underline font-semibold cursor-pointer">&larr; Return to ${esc(trialReturnDossier)} Report</button>`)))
    : '';
  const retBar = trialReturnDossier ? `<div class="p-2 rounded bg-[var(--background)] border border-[var(--primary)] flex items-center justify-between gap-2 text-xs font-mono"><span>Opened from <strong>${esc(trialReturnDossier === 'Updates' ? 'Research Log' : trialReturnDossier)}</strong></span>${retBtn}</div>` : '';
  if(isEmpty){
    box.innerHTML = `<div class="p-4 space-y-3">${retBar}<div class="p-6 rounded bg-[var(--background)] border border-[var(--card-border)] text-center text-[var(--muted-foreground)] text-xs">No clinical trials match active filter. <button type="button" data-reset-trials="1" class="text-[var(--link)] underline font-mono ml-1 cursor-pointer">Reset filters</button></div></div>`;
    return;
  }
  const trAll = getAllTrials();
  const t = trAll.find(x => x.nct === selectedTrialNct) || trAll[0];
  if(!t){
    box.innerHTML = `<div class="p-4 space-y-3">${retBar}<div class="text-[var(--muted-foreground)] text-xs">No matching clinical trial.</div></div>`;
    return;
  }
  const intl = isIntlTrial(t);
  const regLbl = t.reg || 'ClinicalTrials.gov';
  const eIds = (t.eals && t.eals !== 'NONE') ? t.eals.split(';').filter(Boolean) : [];
  const eChips = eIds.length
    ? eIds.map(c => {
      const cp = (typeof DATA_PORT !== 'undefined') ? DATA_PORT.find(x => x.id === c) : null;
      const lbl = cp ? `#${cp.rk} ${esc(cp.sym || cp.name.split(/[\s(/]/)[0])} &middot; ${esc(c)}` : esc(c);
      return `<button type="button" data-open-dossier="${esc(c)}" class="px-2 py-0.5 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs text-[var(--primary)] cursor-pointer">${lbl} &rarr;</button>`;
    }).join(' ')
    : '<span class="text-[var(--muted-foreground)] font-mono">Unlinked (External / Comparator Reference)</span>';
  const bareEuct = t.nct.startsWith('EUCT:') ? t.nct.slice(5) : '';
  const crossToks = t.cross ? String(t.cross).split(/[;,\s]+/).filter(Boolean) : [];
  const updMatchToks = [t.nct, ...(bareEuct ? [bareEuct] : []), ...crossToks];
  const updBlobOf = u => (u.srcs || []).join(' ') + ' ' + String(u.post || '') + ' ' + String(u.hdr || '');
  const relUpds = (typeof DATA_UPDATES !== 'undefined')
    ? DATA_UPDATES.filter(u => {
      const blob = updBlobOf(u);
      return updMatchToks.some(tok => blob.includes(tok));
    })
    : [];
  const matchedSearchTok = relUpds.length
    ? (updMatchToks.find(tok => relUpds.some(u => updBlobOf(u).includes(tok))) || (relUpds.length === 1 ? relUpds[0].id : t.nct))
    : t.nct;
  const updBtn = relUpds.length
    ? `<button type="button" data-jump-updates="${esc(matchedSearchTok)}" class="px-2 py-0.5 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs text-[var(--link)] cursor-pointer">&#8634; ${relUpds.length} Research Log ${relUpds.length === 1 ? 'Entry' : 'Entries'} &rarr;</button>`
    : '';
  const citBtns = (Array.isArray(t.cits) && t.cits.length)
    ? t.cits.map(c => {
      const pm = /^PMID:(\d+)$/.exec(c);
      if(pm) return `<a href="https://pubmed.ncbi.nlm.nih.gov/${pm[1]}/" target="_blank" rel="noopener noreferrer" class="px-2 py-0.5 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs text-[var(--link)]">${esc(c)} &nearr;</a>`;
      const linked = (typeof escLink === 'function') ? escLink(c, '') : esc(c);
      return `<span class="px-2 py-0.5 rounded border border-[var(--border)] font-mono text-xs text-[var(--muted-foreground)]">${linked}</span>`;
    }).join(' ')
    : '';
  const ctUrl = t.url || ('https://clinicaltrials.gov/study/' + encodeURIComponent(t.nct));
  const regChip = intl ? ` <span class="px-1.5 py-0.5 rounded border border-[var(--warning)] text-[var(--warning)] font-mono text-xs">${esc(regLbl)}</span>` : '';
  const crossChip = crossToks.length
    ? ' ' + crossToks.map(cx => {
      const hitTr = trAll.find(x => x.nct.toUpperCase() === cx.toUpperCase() || (x.nct.startsWith('EUCT:') && x.nct.slice(5).toUpperCase() === cx.toUpperCase()));
      if(hitTr) return `<button type="button" data-open-trials="${esc(hitTr.nct)}" class="px-1.5 py-0.5 rounded border border-[var(--border)] hover:border-[var(--primary)] text-[var(--link)] font-mono text-xs cursor-pointer">Cross-reg: ${esc(cx)} &rarr;</button>`;
      const cxHtml = (typeof escLink === 'function') ? escLink(cx, '') : esc(cx);
      return `<span class="px-1.5 py-0.5 rounded border border-[var(--border)] text-[var(--muted-foreground)] font-mono text-xs">Cross-reg: ${cxHtml}</span>`;
    }).join(' ')
    : '';
  const scopeChip = t.ind ? ` <span class="px-1.5 py-0.5 rounded border border-[var(--border)] text-[var(--muted-foreground)] font-mono text-xs">${esc(fmtTrialScope(t.ind))}</span>` : '';
  const roleTxt = (typeof fmtRepEnum === 'function') ? fmtRepEnum(t.role) : String(t.role || '').replace(/_/g, ' ');
  const bsumLbl = t.bsum_src || 'Brief Summary (ClinicalTrials.gov)';
  const rawBsum = String(t.bsum || '').trim().replace(/\\([\[\]])/g, (_, ch) => ch);
  const bsumParas = rawBsum
    ? rawBsum.split(/\n+/).map(p => p.trim()).filter(Boolean).map(p => `<p class="leading-relaxed text-[var(--foreground)]">${esc(p)}</p>`).join('')
    : '<p class="text-[var(--muted-foreground)] italic">No summary available in snapshot.</p>';
  const bsumFirst = (typeof firstGateSummary === 'function') ? firstGateSummary(rawBsum) : rawBsum;
  const bsumPreview = (rawBsum.length > 360 && bsumFirst && bsumFirst.length < rawBsum.length) ? bsumFirst : '';
  const bsumCardHtml = bsumPreview
    ? `<div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)] space-y-1.5">
        <div class="text-[var(--muted-foreground)] font-mono">${esc(bsumLbl)}</div>
        <p class="prose-body leading-relaxed text-[var(--foreground)]">${esc(bsumPreview)}</p>
        <details class="audit-drawer pt-1 border-t border-[var(--card-border)]">
          <summary class="audit-sum text-xs select-none"><span class="audit-tri" aria-hidden="true"></span><span class="font-mono text-[var(--link)]">Read full registry summary</span></summary>
          <div class="prose-body space-y-1.5 pt-2">${bsumParas}</div>
        </details>
      </div>`
    : `<div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)] space-y-1.5">
        <div class="text-[var(--muted-foreground)] font-mono">${esc(bsumLbl)}</div>
        <div class="prose-body space-y-1.5">${bsumParas}</div>
      </div>`;
  const prevTrBody = document.getElementById('tr-detail-body');
  const keepTrScroll = (prevTrBody && lastDetailTrialNct === t.nct) ? prevTrBody.scrollTop : 0;
  lastDetailTrialNct = t.nct;
  box.innerHTML = `<div class="shrink-0 p-3.5 pb-2.5 border-b border-[var(--card-border)] bg-[var(--card)] space-y-2">
      ${retBar}
      <div class="flex items-start justify-between gap-2">
        <div class="min-w-0 flex-1">
          <div class="flex flex-wrap items-center gap-1.5">
            <a href="${esc(ctUrl)}" target="_blank" rel="noopener noreferrer" class="font-mono font-bold text-sm text-[var(--link)] underline decoration-dotted hover:decoration-solid break-all">${esc(t.nct)} &nearr;</a>
            ${regChip}
            <span class="px-1.5 py-0.5 rounded border ${t.st==='HALTED'||t.st==='SUSPENDED'?'border-[var(--warning)] text-[var(--warning)]':(t.st==='TERMINATED'||t.st==='WITHDRAWN'?'border-[var(--error)] text-[var(--error)]':(TRIAL_ACTIVE_STATUSES.has(t.st)?'border-[var(--success)] text-[var(--success)]':'border-[var(--border)]'))} font-mono text-xs">${esc(fmtTrialStatus(t.st))}</span>
            ${t.res === 'true' ? '<span class="px-1.5 py-0.5 rounded border border-[var(--primary)] text-[var(--primary)] font-mono text-xs">Results Posted</span>' : ''}
            ${scopeChip}
            ${crossChip}
          </div>
          <div class="text-[var(--muted-foreground)] text-xs mt-0.5 font-mono">${esc(roleTxt)} &middot; ${esc(fmtTrialPhase(t.ph))} &middot; Verified ${esc(t.asof || '2026-12-05')}</div>
        </div>
        <div class="flex items-center gap-1.5 shrink-0">
          <button type="button" data-scroll-sec="tr-filter-bar" class="lg:hidden px-2 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs text-[var(--link)] cursor-pointer shrink-0">&uarr; Table</button>
          <button type="button" data-copy-sha="${esc(t.nct)}" class="px-2.5 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs text-[var(--link)] cursor-pointer shrink-0">${intl ? 'Copy Trial ID' : 'Copy NCT ID'}</button>
        </div>
      </div>
    </div>
    <div id="tr-detail-body" class="p-3.5 pt-2.5 space-y-2.5 text-xs lg:flex-1 lg:min-h-0 lg:overflow-y-auto">
      <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)] space-y-1.5">
        <div>
          <div class="text-[var(--muted-foreground)] font-mono mb-0.5">${intl ? `Brief Study Title (${esc(regLbl)})` : 'Brief ClinicalTrials.gov Title'}</div>
          <p class="prose-body font-medium leading-relaxed text-[var(--foreground)]">${esc(t.btl || t.ttl)}</p>
        </div>
        ${(t.ttl && t.btl && t.ttl !== t.btl) ? `<details class="audit-drawer pt-1 border-t border-[var(--card-border)]"><summary class="audit-sum text-xs select-none"><span class="audit-tri" aria-hidden="true"></span><span class="font-mono text-[var(--muted-foreground)]">${intl ? `Official Title (${esc(regLbl)})` : 'Official ClinicalTrials.gov Title'}</span></summary><p class="prose-body leading-relaxed text-[var(--muted-foreground)] pt-1.5">${esc(t.ttl)}</p></details>` : ''}
      </div>
      <div class="cq-2 gap-2">
        <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)]"><div class="text-[var(--muted-foreground)] font-mono">Lead Sponsor</div><div class="mt-0.5 leading-normal font-medium text-[var(--foreground)]">${esc(t.sp || 'Not specified')}</div></div>
        <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)]"><div class="text-[var(--muted-foreground)] font-mono">Enrollment &amp; Results</div><div class="kpi-val mt-0.5">${esc(fmtTrialEnrBox(t.enr, t.enrt))} &middot; ${t.res === 'true' ? 'Results Posted' : 'No Results Posted'}</div></div>
      </div>
      <div class="cq-date-3 gap-2 font-mono">
        <div class="p-2 rounded bg-[var(--background)] border border-[var(--card-border)]"><div class="text-[var(--muted-foreground)]">Primary Completion</div><div class="kpi-val mt-0.5">${esc(fmtTrialDateBox(t.pcd, t.pcdt))}</div></div>
        <div class="p-2 rounded bg-[var(--background)] border border-[var(--card-border)]"><div class="text-[var(--muted-foreground)]">Study Completion</div><div class="kpi-val mt-0.5">${esc(fmtTrialDateBox(t.cd, t.cdt))}</div></div>
        <div class="p-2 rounded bg-[var(--background)] border border-[var(--card-border)]"><div class="text-[var(--muted-foreground)]">${intl ? 'Registry Last Update' : 'CT.gov Last Update'}</div><div class="kpi-val mt-0.5">${esc(t.lup || 'N/A')}</div></div>
      </div>
      <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)] space-y-2">
        <div>
          <div class="text-[var(--muted-foreground)] font-mono mb-1">Linked ExploreALS Candidate Reports:</div>
          <div class="flex flex-wrap gap-1">${eChips}</div>
        </div>
        ${(updBtn || citBtns) ? `<div class="flex flex-wrap items-center gap-1.5 pt-1 border-t border-[var(--card-border)]">${updBtn}${citBtns}</div>` : ''}
      </div>
      ${bsumCardHtml}
    </div>`;
  const nextTrBody = document.getElementById('tr-detail-body');
  if(nextTrBody) nextTrBody.scrollTop = keepTrScroll;
}

function renderTrialsWorkbench(){
  const trAll = getAllTrials();
  const th = document.getElementById('tr-thead');
  const tb = document.getElementById('tr-tbody');
  if(!th || !tb) return;
  const q = ((document.getElementById('tr-search')||{}).value||'').trim();
  const fv = ((document.getElementById('tr-filter')||{}).value||'ALL');
  const sv = ((document.getElementById('tr-scope')||{}).value||'ALL');

  let items = trAll.filter(t => {
    if(fv === 'CTGOV' && isIntlTrial(t)) return false;
    else if(fv === 'INTL' && !isIntlTrial(t)) return false;
    else if(fv === 'ACTIVE' && !TRIAL_ACTIVE_STATUSES.has(t.st)) return false;
    else if(fv === 'PORTFOLIO_LINKED' && (!t.eals || t.eals === 'NONE')) return false;
    else if(fv === 'RESULTS' && t.res !== 'true') return false;
    else if((fv === 'ACTIVE_PORTFOLIO_READOUT' || fv === 'SAFETY_OR_FUTILITY_BENCHMARK') && t.role !== fv) return false;
    if(sv !== 'ALL' && t.ind !== sv) return false;
    if(!q) return true;
    const eIds = (t.eals && t.eals !== 'NONE') ? t.eals.split(';').filter(Boolean) : [];
    const extraCits = Array.isArray(t.cits) ? t.cits.join(' ') : '';
    return queryMatchesIdOrText(eIds, q, t.nct+' '+(t.reg||'')+' '+(t.cross||'')+' '+extraCits+' '+(t.btl||'')+' '+t.ttl+' '+(t.bsum||'')+' '+t.st+' '+fmtTrialStatus(t.st)+' '+t.ph+' '+fmtTrialPhase(t.ph)+' '+t.sp+' '+t.eals+' '+t.role+' '+(t.ind||'')+' '+fmtTrialScope(t.ind)+' '+(t.pcd||'')+' '+(t.cd||''));
  });

  const normDt = (d, forDesc=false) => {
    const s = String(d || '').trim();
    if(!s) return '';
    if(s.length === 7) return s + (forDesc ? '-31' : '-01');
    if(s.length === 4) return s + (forDesc ? '-12-31' : '-01-01');
    return s;
  };
  const dateKey = (t, forDesc=false) => normDt(t.pcd || t.cd || '', forDesc);
  const trCollator = (typeof Intl !== 'undefined' && Intl.Collator) ? new Intl.Collator(undefined, { numeric: true, sensitivity: 'base' }) : null;
  const cmpStr = (a, b) => trCollator ? trCollator.compare(a, b) : String(a).localeCompare(String(b));
  if(trialSort === 'relevance'){
    const relRank = t => {
      const isAct = TRIAL_ACTIVE_STATUSES.has(t.st);
      const isAls = t.ind === 'ALS_CLINICAL' || t.ind === 'MIXED_NEURODEGENERATION_INCLUDES_ALS';
      if(t.role === 'ACTIVE_PORTFOLIO_READOUT' && isAct) return 0;
      if(isAct && isAls && t.eals && t.eals !== 'NONE') return 1;
      if(isAct && isAls) return 2;
      if(isAct) return 3;
      if(isAls && t.eals && t.eals !== 'NONE') return 4;
      if(isAls) return 5;
      return 6;
    };
    items.sort((a, b) => {
      const ra = relRank(a), rb = relRank(b);
      if(ra !== rb) return ra - rb;
      const ka = dateKey(a, true), kb = dateKey(b, true);
      if(ka !== kb){
        if(!ka) return 1;
        if(!kb) return -1;
        return cmpStr(kb, ka);
      }
      return cmpStr(a.nct, b.nct);
    });
  } else if(trialSort === 'date_desc' || trialSort === 'date_asc'){
    const isDesc = trialSort === 'date_desc';
    items.sort((a, b) => {
      if(isDesc){
        const wa = a.st === 'WITHDRAWN' ? 1 : 0;
        const wb = b.st === 'WITHDRAWN' ? 1 : 0;
        if(wa !== wb) return wa - wb;
      }
      const ka = dateKey(a, isDesc), kb = dateKey(b, isDesc);
      if(!ka && !kb) return cmpStr(a.nct, b.nct);
      if(!ka) return 1;
      if(!kb) return -1;
      const cmp = isDesc ? cmpStr(kb, ka) : cmpStr(ka, kb);
      return cmp || cmpStr(a.nct, b.nct);
    });
  }

  if(!items.some(x => x.nct === selectedTrialNct) && items.length) selectedTrialNct = items[0].nct;
  const cntEl = document.getElementById('tr-count');
  if(cntEl) cntEl.textContent = `${items.length} / ${trAll.length}`;

  const sArr = trialSort === 'date_desc' ? ' &darr;' : (trialSort === 'date_asc' ? ' &uarr;' : ' &#8597;');
  const ariaSortAttr = trialSort === 'date_desc' ? ' aria-sort="descending"' : (trialSort === 'date_asc' ? ' aria-sort="ascending"' : '');
  const sTip = trialSort === 'date_desc'
    ? 'Sorted newest/upcoming first (withdrawn trials placed last; click for earliest first)'
    : (trialSort === 'date_asc' ? 'Sorted earliest first (click for default registry order)' : 'Click to sort by primary/study completion date');
  th.innerHTML = `<tr class="border-b border-[var(--border)] text-[var(--muted-foreground)]"><th scope="col" class="py-2 px-2 font-medium whitespace-nowrap">Trial ID</th><th scope="col" class="py-2 px-1.5 font-medium">Brief Title</th><th scope="col" class="py-2 px-1.5 font-medium">Status &amp; Phase</th><th scope="col"${ariaSortAttr} class="py-2 px-1.5 font-medium whitespace-nowrap"><button type="button" data-sort-trials="1" aria-description="Sortable" title="${sTip}" class="font-medium text-left text-[var(--foreground)] hover:text-[var(--primary)] cursor-pointer">Completion / Readout<span aria-hidden="true">${sArr}</span></button></th><th scope="col" class="py-2 px-1.5 font-medium">Linked Targets &middot; Role</th><th scope="col" class="hidden xl:table-cell py-2 px-1.5 font-medium text-right whitespace-nowrap">N</th></tr>`;

  const emptyRow = '<tr><td colspan="6" class="py-6 px-4 text-center text-[var(--muted-foreground)]">No matching clinical trials. <button type="button" data-reset-trials="1" class="text-[var(--link)] underline font-mono ml-1 cursor-pointer">Reset filters</button></td></tr>';
  tb.innerHTML = items.length ? items.map(t => {
    const sel = t.nct === selectedTrialNct;
    const isAct = TRIAL_ACTIVE_STATUSES.has(t.st);
    const stCls = isAct
      ? 'text-[var(--success)]'
      : ((t.st === 'HALTED' || t.st === 'SUSPENDED')
        ? 'text-[var(--warning)]'
        : ((t.st === 'TERMINATED' || t.st === 'WITHDRAWN') ? 'text-[var(--error)]' : 'text-[var(--muted-foreground)]'));
    const rawDt = t.pcd || t.cd || '';
    const rawDtType = String((t.pcd ? t.pcdt : t.cdt) || '').toUpperCase().trim();
    const asofCut = normDt((t.asof || '2026-12-05').slice(0, 7), false);
    const isFuture = Boolean(rawDt && normDt(rawDt, false) >= asofCut);
    const cdFuture = Boolean(t.cd && normDt(t.cd, false) >= asofCut);
    const isEstDt = rawDtType === 'ESTIMATED' || (!rawDtType && isAct && isFuture && t.res !== 'true');
    const dtDisp = rawDt ? (isEstDt ? 'Est. ' + rawDt : rawDt) : (isAct ? 'TBD' : 'N/A');
    const dtTip = `Primary completion: ${fmtTrialDateBox(t.pcd, t.pcdt)} · Study completion: ${fmtTrialDateBox(t.cd, t.cdt)} · Enrollment: ${fmtTrialEnrBox(t.enr, t.enrt)} · Snapshot verified: ${t.asof || '2026-12-05'}`;
    let resSub = '<span class="text-[var(--muted-foreground)]">Unposted</span>';
    if(t.res === 'true'){
      resSub = '<span class="px-1 rounded border border-[var(--primary)] text-[var(--primary)] font-mono text-xs">Results Posted</span>';
    } else if(t.st === 'HALTED'){
      resSub = '<span class="text-[var(--warning)]">Temporary halt</span>';
    } else if(t.st === 'SUSPENDED'){
      resSub = '<span class="text-[var(--warning)]">Suspended</span>';
    } else if(t.st === 'WITHDRAWN'){
      resSub = '<span class="text-[var(--muted-foreground)]">Withdrawn</span>';
    } else if(isAct){
      if(isEstDt && isFuture) resSub = `<span class="text-[var(--success)]">${t.pcd ? 'Primary est.' : 'Study est.'}</span>`;
      else if(isEstDt && rawDt) resSub = '<span class="text-[var(--warning)]">Est. past-due</span>';
      else if(cdFuture && t.cd !== rawDt) resSub = `<span class="text-[var(--success)]">Study est. ${esc(t.cd)}</span>`;
      else if(rawDt) resSub = '<span class="text-[var(--warning)]">Readout pending</span>';
      else resSub = '<span class="text-[var(--muted-foreground)]">Ongoing</span>';
    } else if(rawDtType === 'ESTIMATED'){
      resSub = '<span class="text-[var(--muted-foreground)]">Registry est.</span>';
    }
    const eLbl = (!t.eals || t.eals === 'NONE') ? '<span class="text-[var(--muted-foreground)]">Unlinked</span>' : `<span class="text-[var(--primary)]">${esc(t.eals.replace(/;/g, ', '))}</span>`;
    const rShort = t.role === 'ACTIVE_PORTFOLIO_READOUT' ? 'Readout' : (t.role === 'SAFETY_OR_FUTILITY_BENCHMARK' ? 'Futility/Safety' : (t.role === 'PORTFOLIO_BENCHMARK_OR_HISTORY' ? 'History' : (t.role === 'EXTERNAL_WATCHLIST' ? 'Watch' : 'Comparator')));
    const indSub = t.ind === 'NON_ALS_MECHANISM_OR_SAFETY_COMPARATOR'
      ? '<div class="mt-0.5"><span class="px-1 rounded border border-[var(--border)] text-[var(--muted-foreground)] font-mono text-xs">Non-ALS</span></div>'
      : (t.ind === 'MIXED_NEURODEGENERATION_INCLUDES_ALS'
        ? '<div class="mt-0.5"><span class="px-1 rounded border border-[var(--border)] text-[var(--muted-foreground)] font-mono text-xs">Mixed (Incl. ALS)</span></div>'
        : (t.ind === 'HEALTHY_VOLUNTEER_PK_PD'
          ? '<div class="mt-0.5"><span class="px-1 rounded border border-[var(--border)] text-[var(--muted-foreground)] font-mono text-xs">Healthy-Vol. PK/PD</span></div>'
          : ''));
    const briefTtl = t.btl || t.ttl || '';
    const intl = isIntlTrial(t);
    const idDisp = t.nct.startsWith('EUCT:') ? t.nct.slice(5) : t.nct;
    const regPill = intl ? `<div class="mt-0.5"><span class="px-1 rounded border border-[var(--warning)] text-[var(--warning)] font-mono text-xs">${esc(t.reg)}</span></div>` : '';
    return `<tr data-trial-select="${esc(t.nct)}" tabindex="${sel?'0':'-1'}"${sel?' aria-current="true"':''} class="cursor-pointer hover:bg-[var(--background)] ${sel?'bg-[var(--content)] border-l-4 border-l-[var(--primary)]':''}">
      <td class="py-1.5 px-2 font-mono font-semibold whitespace-nowrap" title="${esc(t.nct)} (${esc(t.reg || 'ClinicalTrials.gov')})"><div>${esc(idDisp)}</div>${regPill}</td>
      <td class="py-1.5 px-1.5 text-xs min-w-[140px] max-w-[260px]" title="${esc(briefTtl)}"><span class="line-clamp-2 leading-snug text-[var(--foreground)]">${esc(briefTtl)}</span></td>
      <td class="py-1.5 px-1.5 font-mono text-xs"><div><span class="${stCls}">${esc(fmtTrialStatus(t.st))}</span></div><div class="text-[var(--muted-foreground)] mt-0.5">${esc(fmtTrialPhase(t.ph))}<span class="xl:hidden"> &middot; N=${esc(t.enr || 'N/A')}</span></div></td>
      <td class="py-1.5 px-1.5 font-mono tabular-nums text-xs whitespace-nowrap" title="${esc(dtTip)}"><div class="text-[var(--foreground)]">${esc(dtDisp)}</div><div class="mt-0.5">${resSub}</div></td>
      <td class="py-1.5 px-1.5 font-mono text-xs"><div>${eLbl} &middot; <span class="text-[var(--muted-foreground)]">${rShort}</span></div>${indSub}</td>
      <td class="hidden xl:table-cell py-1.5 px-1.5 font-mono tabular-nums text-xs text-right text-[var(--muted-foreground)] whitespace-nowrap">${esc(t.enr || 'N/A')}</td>
    </tr>`;
  }).join('') : emptyRow;

  renderTrialSubfilterBar();
  syncTrialKpiHighlight();
  if(typeof syncResetCta === 'function'){
    const trFiltered = Boolean(q || fv !== 'ALL' || sv !== 'ALL' || trialSort !== 'relevance');
    syncResetCta('tr-filter-bar', '[data-reset-trials]', trFiltered);
  }
  renderTrialInspector(items.length === 0);
  if(typeof syncActiveTabHighlights === 'function' && typeof activeTab !== 'undefined' && activeTab === 'trials') syncActiveTabHighlights('trials');
}

function resetTrialFilters(redraw=true){
  trialReturnDossier = '';
  trialReturnTab = '';
  trialSort = 'relevance';
  setValOf('tr-search', '');
  setValOf('tr-filter', 'ALL');
  setValOf('tr-scope', 'ALL');
  if(redraw) renderTrialsWorkbench();
}

function openTrialTarget(key='', fromDossier='', fromTab='', historyMode='push'){
  if(fromTab !== 'trials'){
    if(fromTab === 'home' || fromTab === 'updates'){ trialReturnDossier = 'Updates'; trialReturnTab = 'updates'; }
    else if(fromDossier){ trialReturnDossier = fromDossier; trialReturnTab = fromTab || 'dossiers'; }
    else { trialReturnDossier = ''; trialReturnTab = ''; }
  }
  if(!trialInitReady){
    trialInitReady = true;
    populateTrialFilterOptions();
  }
  setValOf('tr-filter', 'ALL');
  setValOf('tr-scope', 'ALL');
  setValOf('tr-search', '');
  const rawKey = String(key || '').trim();
  const allTr = getAllTrials();
  const rawUp = rawKey.toUpperCase();
  const exactHit = rawKey ? allTr.find(t =>
    t.nct.toUpperCase() === rawUp
    || (t.nct.startsWith('EUCT:') && t.nct.slice(5).toUpperCase() === rawUp)
    || (t.cross && String(t.cross).split(/[;,\s]+/).some(cx => cx && cx.toUpperCase() === rawUp))
  ) : null;
  let newH = '#trials';
  if(exactHit){
    selectedTrialNct = exactHit.nct;
    newH = '#trials/' + encodeURIComponent(exactHit.nct);
  } else if(rawKey.toLowerCase() === 'intl'){
    setValOf('tr-filter', 'INTL');
    newH = '#trials/intl';
  } else if(rawKey && rawKey.toLowerCase() !== 'trials'){
    setValOf('tr-search', rawKey);
    newH = '#trials/' + encodeURIComponent(rawKey);
  }
  const isMob = (typeof window !== 'undefined' && window.innerWidth && window.innerWidth < 1024);
  const targetEl = (isMob && exactHit) ? 'tr-detail' : 'tr-filter-bar';
  if(activeTab === 'trials'){
    renderTrialsWorkbench();
    if(typeof scrollRowInPane === 'function' && selectedTrialNct) scrollRowInPane('tr-tbody', 'tr[data-trial-select="'+selectedTrialNct+'"]');
    if(typeof scrollViewportTo === 'function') scrollViewportTo(targetEl, true);
    if(typeof commitHistory === 'function') commitHistory(historyMode, newH);
  } else {
    if(typeof pendingScrollId !== 'undefined') pendingScrollId = targetEl;
    switchTab('trials', historyMode, newH);
  }
}
"""
