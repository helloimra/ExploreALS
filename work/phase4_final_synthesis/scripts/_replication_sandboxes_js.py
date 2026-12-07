"""Client-side Tab 4 Inspector, Deep-Link Router, CSV/JSON Blob Downloader & 3 Interactive Biophysical & Trial-Power Sensitivity Sandboxes."""
from __future__ import annotations

REPLICATION_SANDBOXES_JS = r"""
const REP_ENUM_LABELS = {
  TIER_A_OPEN_REDISTRIBUTABLE: 'Tier A · Open Redistributable (CC0 / CC-BY)',
  TIER_B_PUBLISHER_HTTPS_FETCH: 'Tier B · Direct Publisher/EuropePMC HTTPS',
  TIER_C_DUA_OR_BASELINE: 'Tier C · Registered Synapse Access',
  STAGED_DATASET: 'Staged Open Dataset',
  CACHED_API_SNAPSHOT: 'Cached API Snapshot',
  DETERMINISTIC_MODEL_OUTPUT: 'Deterministic Model Output',
  PRIMARY_FREQUENTIST_RECOMPUTE: 'Primary Frequentist Recompute',
  PRIMARY_BAYESIAN_SPLICING_RECOMPUTE: 'Primary Bayesian Splicing Recompute',
  PUBLISHED_TRIAL_OR_GENETIC_INFERENCE: 'Published Trial or Genetic Inference',
  DESCRIPTIVE_PK_OR_3D_MEASUREMENT: 'Descriptive PK or 3D Measurement',
  POPULATION_REFERENCE_METRIC: 'Population Reference Metric',
  DETERMINISTIC_MODEL_PRIOR: 'Deterministic Model Prior',
  STRUCTURAL_OR_MECHANISTIC_MODEL_PRIOR: 'Structural or Mechanistic Model Prior',
  PUBLISHED_SUMMARY_STATISTIC: 'Published Summary Statistic',
  STRUCTURAL_BIOPHYSICAL_METRIC: '3D Structural / Biophysical Metric',
  CIS_HYBRIDIZATION_SCAN: 'GRCh38 Hybridization Scan',
  DETERMINISTIC_SENSITIVITY_MODEL: 'Deterministic Sensitivity Model',
  CLINICAL_TRIAL_ENDPOINT: 'Clinical Trial Endpoint',
  SCHEMA_CONCORDANCE_INVARIANT: 'Cross-Portfolio Concordance Check',
  ACTIVE_PORTFOLIO_READOUT: 'Active Portfolio Readout',
  PORTFOLIO_BENCHMARK_OR_HISTORY: 'Portfolio Benchmark / Historical Trial',
  SAFETY_OR_FUTILITY_BENCHMARK: 'Safety / Futility Benchmark',
  EXTERNAL_WATCHLIST: 'External Watchlist Trial',
  HISTORICAL_OR_COMPARATOR_REFERENCE: 'Historical / Comparator Reference',
  ALS_CLINICAL: 'ALS Clinical Study',
  HEALTHY_VOLUNTEER_PK_PD: 'Healthy-Volunteer PK/PD Study',
  MIXED_NEURODEGENERATION_INCLUDES_ALS: 'Mixed Neurodegeneration Cohort (Includes ALS)',
  NON_ALS_MECHANISM_OR_SAFETY_COMPARATOR: 'Non-ALS Mechanism / Safety Comparator',
};
function fmtRepEnum(v){
  if(!v) return '';
  if(REP_ENUM_LABELS[v]) return REP_ENUM_LABELS[v];
  return String(v).toLowerCase().replace(/_/g, ' ').replace(/\b[a-z]/g, m => m.toUpperCase());
}

function renderRepInspector(isEmpty=false){
  const box = document.getElementById('rep-detail');
  if(!box) return;
  const retBtn = repReturnDossier
    ? (repReturnTab === 'portfolio'
      ? `<button type="button" data-return-portfolio="${esc(repReturnDossier)}" class="text-[var(--link)] underline font-semibold cursor-pointer">&larr; Return to ${esc(repReturnDossier)} in Triage Table</button>`
      : (repReturnTab === 'intervals'
        ? `<button type="button" data-return-intervals="${esc(repReturnDossier)}" class="text-[var(--link)] underline font-semibold cursor-pointer">&larr; Return to ${esc(repReturnDossier)} in Splice Windows</button>`
        : ((repReturnTab === 'home' || repReturnTab === 'updates')
          ? `<button type="button" data-return-updates="1" class="text-[var(--link)] underline font-semibold cursor-pointer">&larr; Return to Living Research Log</button>`
          : `<button type="button" data-open-dossier="${esc(repReturnDossier)}" class="text-[var(--link)] underline font-semibold cursor-pointer">&larr; Return to ${esc(repReturnDossier)} Report</button>`)))
    : '';
  const retBar = repReturnDossier ? `<div class="p-2 rounded bg-[var(--background)] border border-[var(--primary)] flex items-center justify-between gap-2 text-xs font-mono"><span>Inspecting provenance from <strong>${esc(repReturnDossier === 'Updates' ? 'Research Log' : repReturnDossier)}</strong></span>${retBtn}</div>` : '';
  if(isEmpty){
    box.innerHTML = retBar + '<div class="p-6 rounded bg-[var(--background)] border border-[var(--card-border)] text-center text-[var(--muted-foreground)] text-xs">No items match active filter. <button type="button" data-reset-rep="1" class="text-[var(--link)] underline font-mono ml-1 cursor-pointer">Reset filters</button></div>';
    return;
  }

  if(repMode === 'runs'){
    const r = DATA_RUNS.find(x => x.id === selectedRepKey) || DATA_RUNS[0];
    if(!r){ box.innerHTML = retBar + '<div class="text-[var(--muted-foreground)]">No matching run.</div>'; return; }
    const sLinks = r.script.split(';').filter(Boolean).map(sp => `<div><a href="https://github.com/helloimra/ExploreALS/blob/main/${esc(sp)}" target="_blank" rel="noopener noreferrer" class="text-[var(--link)] underline decoration-dotted hover:decoration-solid font-mono break-all">${esc(sp)} &nearr;</a></div>`).join('');
    const isLivSynth = Boolean(r.liv) || /^RUN-P4-(?:00[7-9]|0[1-9]\d|[1-9]\d\d)$/.test(r.id);
    const scopeChip = isLivSynth
      ? `<span class="px-1.5 py-0.5 rounded border border-[var(--warning)] text-[var(--warning)] font-mono text-xs whitespace-nowrap" title="Compiles Living Research Log synthesis rows; external 2025-2026 GEO/CT.gov/PDB cohorts cited in the Living Log sit outside the ${DATA_DATASETS.length} core staged datasets">Living-Log Registry Synthesis</span>`
      : '<span class="px-1.5 py-0.5 rounded border border-[var(--success)] text-[var(--success)] font-mono text-xs whitespace-nowrap">Executable Core Pipeline</span>';
    const dsChips = r.ds ? r.ds.split(';').filter(Boolean).map(d => `<button type="button" data-open-rep-ds="${esc(d)}" class="px-1.5 py-0.5 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs text-[var(--link)] cursor-pointer">${esc(d)} &rarr;</button>`).join(' ') : '<span class="text-[var(--muted-foreground)] font-mono">Cached API / Portfolio Synthesis</span>';
    const allCands = r.cands ? r.cands.split(';').filter(Boolean) : [];
    const mkCandChip = c => `<button type="button" data-open-dossier="${esc(c)}" class="px-1.5 py-0.5 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs text-[var(--primary)] cursor-pointer">${esc(c)}</button>`;
    const cChips = allCands.length > 18
      ? allCands.slice(0, 18).map(mkCandChip).join(' ') + `<details class="w-full mt-1"><summary class="cursor-pointer font-mono text-xs text-[var(--link)] select-none">Show all ${allCands.length} backed candidates (+${allCands.length - 18} more)</summary><div class="flex flex-wrap gap-1 mt-1.5">${allCands.slice(18).map(mkCandChip).join(' ')}</div></details>`
      : allCands.map(mkCandChip).join(' ');
    const cmd = r.script.split(';').filter(Boolean).map(sp => `uv run python ${sp.trim()}`).join(' && ');
    box.innerHTML = `${retBar}
      <div class="flex flex-wrap items-start justify-between gap-2 border-b border-[var(--card-border)] pb-2.5">
        <div><div class="flex flex-wrap items-center gap-1.5"><span class="font-mono font-bold text-sm">${esc(r.id)}</span> <span class="font-normal text-xs text-[var(--success)]">&#10003; Verified</span> ${scopeChip}</div><div class="text-[var(--muted-foreground)] text-xs mt-0.5">${esc(r.grp)}</div></div>
        <button type="button" data-copy-cmd="${esc(cmd)}" class="px-2.5 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs text-[var(--link)] cursor-pointer">Copy Run Cmd</button>
      </div>
      <div class="space-y-2.5 text-xs">
        <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)]"><div class="text-[var(--muted-foreground)] font-mono mb-1">Repository Script Path(s)</div><div class="space-y-1 leading-normal">${sLinks}</div>${isLivSynth ? `<div class="text-[var(--muted-foreground)] mt-1.5 leading-snug">Scope note: compiles Living Research Log registry records from verified primary-source extractions; external 2025&ndash;2026 GEO, ClinicalTrials.gov, and PDB cohorts cited in the log sit outside the ${DATA_DATASETS.length} core staged datasets.</div>` : ''}</div>
        <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)]"><div class="text-[var(--muted-foreground)] font-mono mb-1">Staged Input Datasets (Click to Inspect SHA-256)</div><div class="flex flex-wrap gap-1">${dsChips}</div></div>
        <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)]"><div class="text-[var(--muted-foreground)] font-mono mb-0.5">Verified Output Artifact(s)</div><div class="font-mono break-words leading-normal">${esc(r.out)}</div></div>
        <div><div class="font-semibold text-[var(--foreground)] mb-1">Computational Scope &amp; Statistical Method:</div>${formatProseParas(r.sum, '', 'space-y-1.5', 'text-[var(--muted-foreground)]')}</div>
        ${cChips ? `<div class="border-t border-[var(--card-border)] pt-2"><div class="text-[var(--muted-foreground)] font-mono mb-1">Backed Candidate Dossiers:</div><div class="flex flex-wrap gap-1">${cChips}</div></div>` : ''}
      </div>`;
  } else if(repMode === 'datasets'){
    const d = DATA_DATASETS.find(x => x.id === selectedRepKey) || DATA_DATASETS[0];
    if(!d){ box.innerHTML = retBar + '<div class="text-[var(--muted-foreground)]">No matching dataset.</div>'; return; }
    const consRuns = DATA_RUNS.filter(r => r.ds.split(';').includes(d.id)).map(r => `<button type="button" data-open-rep-run="${esc(r.id)}" class="px-1.5 py-0.5 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs text-[var(--link)] cursor-pointer">${esc(r.id)} &rarr;</button>`).join(' ');
    box.innerHTML = `${retBar}
      <div class="flex flex-wrap items-start justify-between gap-2 border-b border-[var(--card-border)] pb-2.5">
        <div><div class="font-mono font-bold text-sm">${esc(d.id)} &middot; <span class="font-normal text-xs text-[var(--muted-foreground)]">${esc(d.mb)}</span></div><div class="text-[var(--muted-foreground)] text-xs mt-0.5">${esc(d.lic)} &middot; ${esc(fmtRepEnum(d.tier))}</div></div>
        <button type="button" data-copy-sha="${esc(d.sha)}" class="px-2.5 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs text-[var(--link)] cursor-pointer">Copy 64-Char SHA-256</button>
      </div>
      <div class="space-y-2.5 text-xs">
        <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)]"><div class="text-[var(--muted-foreground)] font-mono mb-0.5">Full 64-Character SHA-256 Digest</div><div class="font-mono break-all text-[var(--foreground)]">${esc(d.sha)}</div></div>
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-2">
          <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)]"><div class="text-[var(--muted-foreground)] font-mono">Local Staging Path</div><div class="font-mono break-all mt-0.5">${esc(d.rel)}</div></div>
          <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)]"><div class="text-[var(--muted-foreground)] font-mono">Primary Accession / DOI</div><div class="font-mono break-words mt-0.5 leading-normal">${escLink(d.acc, '')}</div></div>
        </div>
        <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)]"><div class="text-[var(--muted-foreground)] font-mono mb-0.5">Canonical Retrieval URL / Fetcher Rule</div><div class="font-mono break-all text-[var(--muted-foreground)] leading-normal">${esc(d.url)}</div></div>
        <div><div class="font-semibold mb-1">Cohort Description:</div>${formatProseParas(d.desc, '', 'space-y-1.5', 'text-[var(--muted-foreground)]')}</div>
        ${consRuns ? `<div class="border-t border-[var(--card-border)] pt-2"><div class="text-[var(--muted-foreground)] font-mono mb-1">Consuming Analysis Runs:</div><div class="flex flex-wrap gap-1">${consRuns}</div></div>` : ''}
      </div>`;
  } else if(repMode === 'trials'){
    const trAll = (typeof DATA_TRIALS !== 'undefined') ? DATA_TRIALS : [];
    const t = trAll.find(x => x.nct === selectedRepKey) || trAll[0];
    if(!t){ box.innerHTML = retBar + '<div class="text-[var(--muted-foreground)]">No matching clinical trial.</div>'; return; }
    const eChips = (t.eals && t.eals !== 'NONE')
      ? t.eals.split(';').filter(Boolean).map(c => `<button type="button" data-open-dossier="${esc(c)}" class="px-1.5 py-0.5 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs text-[var(--primary)] cursor-pointer">${esc(c)} Dossier &rarr;</button>`).join(' ')
      : '<span class="text-[var(--muted-foreground)] font-mono">Unlinked (External / Comparator Reference)</span>';
    const ctUrl = 'https://clinicaltrials.gov/study/' + encodeURIComponent(t.nct);
    const scopeChip = t.ind ? ` <span class="px-1.5 py-0.5 rounded border border-[var(--border)] text-[var(--muted-foreground)] font-mono text-xs">${esc(fmtTrialScope(t.ind))}</span>` : '';
    box.innerHTML = `${retBar}
      <div class="flex flex-wrap items-start justify-between gap-2 border-b border-[var(--card-border)] pb-2.5">
        <div><div class="flex flex-wrap items-center gap-1.5"><a href="${ctUrl}" target="_blank" rel="noopener noreferrer" class="font-mono font-bold text-sm text-[var(--link)] underline decoration-dotted hover:decoration-solid">${esc(t.nct)} &nearr;</a> <span class="px-1.5 py-0.5 rounded border border-[var(--border)] font-mono text-xs">${esc(fmtTrialStatus(t.st))}</span>${t.res === 'true' ? ' <span class="px-1.5 py-0.5 rounded border border-[var(--primary)] text-[var(--primary)] font-mono text-xs">Results Posted</span>' : ''}${scopeChip}</div><div class="text-[var(--muted-foreground)] text-xs mt-0.5 font-mono">${esc(fmtRepEnum(t.role))} &middot; ${esc(fmtTrialPhase(t.ph))} &middot; Verified ${esc(t.asof || '2026-12-04')}</div></div>
        <button type="button" data-copy-sha="${esc(t.nct)}" class="px-2.5 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs text-[var(--link)] cursor-pointer">Copy NCT ID</button>
      </div>
      <div class="space-y-2.5 text-xs">
        <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)] space-y-1.5"><div><div class="text-[var(--muted-foreground)] font-mono mb-0.5">Brief ClinicalTrials.gov Title</div><div class="font-medium leading-relaxed text-[var(--foreground)]">${esc(t.btl || t.ttl)}</div></div>${(t.ttl && t.btl && t.ttl !== t.btl) ? `<div class="pt-1.5 border-t border-[var(--card-border)]"><div class="text-[var(--muted-foreground)] font-mono mb-0.5">Official ClinicalTrials.gov Title</div><div class="leading-relaxed text-[var(--muted-foreground)]">${esc(t.ttl)}</div></div>` : ''}</div>
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-2">
          <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)]"><div class="text-[var(--muted-foreground)] font-mono">Lead Sponsor</div><div class="mt-0.5 leading-normal">${esc(t.sp || 'Not specified')}</div></div>
          <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)]"><div class="text-[var(--muted-foreground)] font-mono">Enrollment &amp; Results</div><div class="font-mono mt-0.5">N = ${esc(t.enr || 'N/A')} &middot; ${t.res === 'true' ? 'Results Posted' : 'No Results Posted'}</div></div>
        </div>
        <div class="grid grid-cols-1 sm:grid-cols-3 gap-2 font-mono">
          <div class="p-2 rounded bg-[var(--background)] border border-[var(--card-border)]"><div class="text-[var(--muted-foreground)]">Primary Completion</div><div class="mt-0.5">${esc(t.pcd || 'N/A')}</div></div>
          <div class="p-2 rounded bg-[var(--background)] border border-[var(--card-border)]"><div class="text-[var(--muted-foreground)]">Study Completion</div><div class="mt-0.5">${esc(t.cd || 'N/A')}</div></div>
          <div class="p-2 rounded bg-[var(--background)] border border-[var(--card-border)]"><div class="text-[var(--muted-foreground)]">CT.gov Last Update</div><div class="mt-0.5">${esc(t.lup || 'N/A')}</div></div>
        </div>
        <div class="border-t border-[var(--card-border)] pt-2"><div class="text-[var(--muted-foreground)] font-mono mb-1">Linked ExploreALS Candidate Dossiers:</div><div class="flex flex-wrap gap-1">${eChips}</div></div>
      </div>`;
  } else {
    const f = DATA_FORMULAS.find(x => x.eid === selectedRepKey) || DATA_FORMULAS[0];
    if(!f){ box.innerHTML = retBar + '<div class="text-[var(--muted-foreground)]">No matching evidence record.</div>'; return; }
    const cidHdr = f.cid
      ? `<button type="button" data-open-dossier="${esc(f.cid)}" class="text-[var(--primary)] hover:underline cursor-pointer">${esc(f.cid)} Dossier &rarr;</button>`
      : '<span class="text-[var(--muted-foreground)]">Portfolio-Wide Check</span>';
    box.innerHTML = `${retBar}
      <div class="flex flex-wrap items-start justify-between gap-2 border-b border-[var(--card-border)] pb-2.5">
        <div><div class="font-mono font-bold text-sm">${esc(f.eid)} &middot; ${cidHdr}</div><div class="text-[var(--muted-foreground)] text-xs mt-0.5 font-mono">${esc(fmtRepEnum(f.cls))} &middot; ${esc(fmtRepEnum(f.anc))}</div></div>
        <button type="button" data-copy-sha="${esc(f.sha)}" class="px-2.5 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs text-[var(--link)] cursor-pointer">Copy 64-Char SHA-256</button>
      </div>
      <div class="space-y-2 text-xs">
        <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)]"><div class="text-[var(--muted-foreground)] font-mono mb-0.5">Exact Cohort &amp; Adjusted Contrast</div><div class="leading-relaxed">${esc(f.con)}</div></div>
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-2">
          <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)]"><div class="text-[var(--muted-foreground)] font-mono">Statistical Unit &amp; True Donor N</div><div class="font-mono mt-0.5">${esc(f.unit)} (units=${esc(f.nu||'N/A')} &middot; donors=${esc(f.ndon||'N/A')})</div></div>
          <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)]"><div class="text-[var(--muted-foreground)] font-mono">Effect &amp; Precision</div><div class="font-mono mt-0.5 break-words leading-normal">${esc(f.est)}${f.ci?` (${esc(f.ci)})`:''}</div></div>
        </div>
        <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)]"><div class="text-[var(--muted-foreground)] font-mono mb-0.5">Model Equation / Statistical Test &amp; Exclusion Rule</div><div class="font-mono text-[var(--foreground)] break-words leading-relaxed">${esc(f.mod)}</div><div class="text-[var(--muted-foreground)] mt-1 leading-relaxed">Rule: ${esc(f.excl)} &middot; Overlap: <span class="font-mono">${esc(f.ovl)}</span></div></div>
        <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)] font-mono leading-relaxed"><span class="text-[var(--muted-foreground)]">Covariate vs. Multiplicity Split:</span> unadjusted p=${esc(f.up||'N/A')} &middot; covariate-adjusted p=${esc(f.cp||'N/A')} &middot; multiplicity-adjusted p=${esc(f.mp||'N/A')} (${esc(f.mfam)})</div>
        <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)] font-mono break-all leading-normal"><span class="text-[var(--muted-foreground)]">Source File (<button type="button" data-open-rep-run="${esc(f.run)}" class="text-[var(--link)] hover:underline cursor-pointer">${esc(f.run)}</button>):</span> ${esc(f.arel)}<div class="text-[var(--muted-foreground)] mt-0.5">${esc(f.sha)}</div></div>
      </div>`;
  }
}

function openReplicationTarget(kind, key, fromDossier='', fromTab='', historyMode='push'){
  if(fromTab !== 'replication'){
    if(fromTab === 'home' || fromTab === 'updates'){ repReturnDossier = 'Updates'; repReturnTab = 'updates'; }
    else if(fromDossier){ repReturnDossier = fromDossier; repReturnTab = fromTab || 'dossiers'; }
    else { repReturnDossier = ''; repReturnTab = 'dossiers'; }
  }
  const newH = kind === 'cand' ? '#replication/cand/' + encodeURIComponent(key) : '#replication/' + encodeURIComponent(key);
  document.getElementById('rep-search').value = '';
  if(kind === 'run'){ setRepMode('runs', false, true); selectedRepKey = key; }
  else if(kind === 'ds'){ setRepMode('datasets', false, true); selectedRepKey = key; }
  else if(kind === 'ev'){ setRepMode('evidence', false, true); selectedRepKey = key; }
  else if(kind === 'trials'){ setRepMode('trials', false, true); if(key && key !== 'trials') selectedRepKey = key; }
  else if(kind === 'cand'){ setRepMode('evidence', false, true); document.getElementById('rep-search').value = key; }
  const isMob = (typeof window !== 'undefined' && window.innerWidth && window.innerWidth < 1024);
  const targetEl = (isMob && kind !== 'cand') ? 'rep-detail' : 'rep-workbench-bar';
  if(activeTab === 'replication'){
    renderReplicationWorkbench();
    if(typeof scrollViewportTo === 'function') scrollViewportTo(targetEl, true);
    if(typeof commitHistory === 'function') commitHistory(historyMode, newH);
  } else {
    if(typeof pendingScrollId !== 'undefined') pendingScrollId = targetEl;
    switchTab('replication', historyMode, newH);
  }
}

function downloadBlob(filename, mime, content){
  const blob = new Blob([content], {type: mime});
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url; a.download = filename; document.body.appendChild(a); a.click();
  setTimeout(() => { document.body.removeChild(a); URL.revokeObjectURL(url); }, 200);
}
function rowsToCsv(rows){
  if(!rows || !rows.length) return '';
  const ks = Object.keys(rows[0]);
  const escCsv = v => { const s = String(v ?? ''); return /[",\n\r]/.test(s) ? '"' + s.replace(/"/g,'""') + '"' : s; };
  return [ks.join(','), ...rows.map(r => ks.map(k => escCsv(r[k])).join(','))].join('\r\n');
}
function exportRegistryBlob(which){
  const builders = {
    updates: ['exploreals_living_updates.csv', () => (typeof DATA_UPDATES !== 'undefined' ? DATA_UPDATES : []).map(u => ({
      update_id:u.id, date_iso:u.dt, release_tag:u.tag, update_category:u.cat, affected_ids:u.ids.join(';'),
      decision_impact:u.imp, headline:u.hdr,
      prior_state_or_assumption:u.pre, new_evidence_or_revision:u.post,
      portfolio_and_gate_consequence:u.cons, primary_sources:u.srcs.join(';'),
      verification_anchor:u.ancs.join(';')
    }))],
    portfolio: ['exploreals_triage_portfolio.csv', () => DATA_PORT.map(r => ({
      priority_rank:r.rk, evidence_rank:r.brk, accession_id:r.id, primary_symbol:r.sym,
      synonyms:(r.syn||[]).join(';'), evidence_source:humanizeEnum(r.sub), modality_type:trackLabel(r.trk),
      gene_or_drug:r.name, therapeutic_modality:formatModality(r.mod), evidence_state:humanizeEnum(r.epi), decision:humanizeEnum(r.dec),
      actionability_tier:humanizeEnum(r.tier), development_stage:humanizeEnum(r.trl),
      next_validation_class:humanizeEnum(r.gate), primary_evidence_basis:humanizeEnum(r.basis),
      als_trial_landscape:r.crowd, model_dependency:formatPrior(r.prior),
      open_validation_step_count:r.hcnt,
      open_validation_steps:(r.hurdles && r.hurdles !== 'NONE') ? r.hurdles.split(';').map(formatHurdle).join('; ') : 'None',
      lead_cis_interval_id:r.iv, lead_offtarget_safety_status:humanizeEnum(r.ivst),
      discriminating_next_test:ENUM_LABELS[r.nxt] || r.nxt
    }))],
    intervals: ['exploreals_splice_windows.csv', () => DATA_CIS.map(c => ({
      interval_order:c.ord, cis_mechanism_group:humanizeEnum(c.o), accession_id:c.pid, target_accession_id:c.sc,
      gene_symbol:c.gene, locus_role:humanizeEnum(c.role), rank_within_gene:c.rk, is_promoted_lead:c.lead,
      interval_id:c.iv, chrom:c.chr, grch38_start:c.lo, grch38_end:c.hi, strand:c.strd,
      length_bp:c.len, splicing_mode:humanizeEnum(c.mode), gc_pct:c.gc, tm_phys_pops_c:c.tm,
      dg37_kcal:c.dg, max_avi_phred:c.avi, spliced_0_1_wobble:c.sp, premRNA_6tier:c.pm,
      premRNA_1mm_sense_genes:c.pm1_all, flagged_constrained_neuronal_hits:(typeof formatCisFlagsPlain === 'function' ? formatCisFlagsPlain(c.flags) : c.flags),
      offtarget_safety_status:humanizeEnum(c.st)
    }))],
    subnodes: ['exploreals_subunit_dissection.csv', () => DATA_SUB.map(s => ({
      subunit_accession_id:s.id, parent_accession_id:s.par, gene_symbol:s.gene,
      molecular_role:s.role, idg_tdl:s.tdl, target_safety_class:s.tsa,
      gnomad_essentiality_check:s.gnomad, druggability_check:s.drug,
      verdict_code:s.vraw, verdict_label:s.vlbl, verdict_rationale:s.vbody
    }))],
    formulas: ['exploreals_statistical_contrasts.csv', () => DATA_FORMULAS.map(f => ({
      evidence_id:f.eid, accession_id:f.cid || 'PORTFOLIO_WIDE', analysis_run_id:f.run, inference_class:fmtRepEnum(f.cls),
      statistical_unit:f.unit, n_statistical_units:f.nu, n_unique_donors_or_participants:f.ndon,
      exact_contrast:f.con, model_formula_or_test:f.mod, effect_estimate:f.est, se_or_ci95:f.ci,
      unadjusted_or_primary_nominal_p:f.up, covariate_adjusted_nominal_p:f.cp,
      multiplicity_adjusted_p:f.mp, multiple_testing_family:f.mfam,
      missingness_or_exclusion_rule:f.excl, overlap_group_id:f.ovl,
      anchor_type:fmtRepEnum(f.anc), anchor_relpath:f.arel, sha256:f.sha
    }))],
    datasets: ['exploreals_datasets_manifest.csv', () => DATA_DATASETS.map(d => ({
      dataset_id:d.id, domain:d.dom, local_relpath:d.rel, accession_or_doi:d.acc,
      license_or_access:d.lic, size_display:d.mb, sha256:d.sha, relevant_candidates:d.cands,
      description:d.desc, redistribution_tier:fmtRepEnum(d.tier), canonical_fetch_url:d.url
    }))],
    runs: ['exploreals_analysis_runs.csv', () => DATA_RUNS.map(r => ({
      analysis_run_id:r.id, workflow_group:r.grp, script_relpath:r.script, output_artifacts:r.out,
      datasets_used:r.ds, relevant_candidates:r.cands, summary:r.sum, is_flagship:r.flag
    }))],
    overlap: ['exploreals_cohort_overlaps.csv', () => DATA_OVERLAP.map(o => ({
      overlap_group_id:o.id, cluster_name:o.name, datasets_involved:o.ds,
      donor_accounting_rule:o.rule, canonical_model_formula:o.formula
    }))],
    trials: ['exploreals_clinical_trials_ledger.csv', () => (typeof DATA_TRIALS !== 'undefined' ? DATA_TRIALS : []).map(t => ({
      nct_id:t.nct, brief_title:t.btl || t.ttl, official_title:t.ttl, overall_status:t.st, phases:t.ph,
      enrollment:t.enr, has_results:t.res, primary_completion_date:t.pcd,
      completion_date:t.cd, last_update_post_date:t.lup, sponsor:t.sp,
      affected_eals_ids:t.eals, trial_role:t.role,
      indication_scope:t.ind, verified_as_of_date:t.asof
    }))]
  };
  if(which === 'json_all'){
    const outObj = {version:'2.7.1'};
    Object.keys(builders).forEach(k => { outObj[k] = builders[k][1](); });
    downloadBlob('exploreals_v2_7_provenance_bundle.json', 'application/json', JSON.stringify(outObj, null, 2));
    return;
  }
  const hit = builders[which];
  if(hit){
    const outRows = hit[1]();
    if(outRows && outRows.length) downloadBlob(hit[0], 'text/csv;charset=utf-8', rowsToCsv(outRows));
  }
}

function initSandboxes(){
  const sb = document.getElementById('sandbox-body');
  if(!sb) return;
  const rkLbl = id => {
    const p = (typeof DATA_PORT !== 'undefined') ? DATA_PORT.find(x => x.id === id) : null;
    return p ? ('#' + p.rk + ' ' + id) : id;
  };
  sb.innerHTML = `
    <div class="p-3 rounded bg-[var(--background)] border border-[var(--card-border)] space-y-2">
      <div class="font-mono font-semibold text-[var(--foreground)]">1. KCNQ2 ER Co-Trapping &amp; 2:2 Heteromers (${esc(rkLbl('EALS-006'))})</div>
      <label class="block"><span>RNA Exon-5 Skip (&Delta;PSI): <strong id="sb-k-p-val" class="font-mono">0.214</strong></span><input id="sb-k-p" aria-label="KCNQ2 RNA Exon-5 Skip fraction" type="range" min="0.05" max="0.50" step="0.005" value="0.214" class="w-full mt-0.5"/></label>
      <label class="block"><span>2:2 Kv7.2:Kv7.3 Heteromer Share (&theta;): <strong id="sb-k-h-val" class="font-mono">1.00 (2:2 Heteromer)</strong></span><input id="sb-k-h" aria-label="Kv7.2 to Kv7.3 heteromer share" type="range" min="0" max="1" step="0.05" value="1" class="w-full mt-0.5"/></label>
      <label class="block"><span>Mutant Surface Escape (&alpha;<sub>esc</sub>): <strong id="sb-k-a-val" class="font-mono">0.15</strong></span><input id="sb-k-a" aria-label="Mutant subunit surface escape" type="range" min="0" max="1" step="0.05" value="0.15" class="w-full mt-0.5"/></label>
      <div id="sb-k-out" aria-live="polite" class="p-2 rounded bg-[var(--card)] border border-[var(--border)] font-mono space-y-0.5"></div>
    </div>
    <div class="p-3 rounded bg-[var(--background)] border border-[var(--card-border)] space-y-2">
      <div class="font-mono font-semibold text-[var(--foreground)]">2. SARM1 Washout: Orthosteric BEXi vs T-Lock (${esc(rkLbl('EALS-030'))})</div>
      <select id="sb-s-mode" aria-label="STMN2-SARM1 interaction model" class="w-full bg-[var(--card)] border border-[var(--border)] rounded px-2 py-1 text-xs font-mono">
        <option value="bliss">Mode 1 (Default): Parallel Bliss Independence (Krus 2022)</option>
        <option value="mwc">Mode 2: Hypothetical Indirect L_eff Shift (Unproven in Mice)</option>
      </select>
      <label class="block"><span>Oral Washout Ratio ([I]/K<sub>d</sub>): <strong id="sb-s-u-val" class="font-mono">0.20x</strong></span><input id="sb-s-u" aria-label="Inhibitor over Kd washout ratio" aria-valuetext="0.20x Kd" type="range" min="-2.0" max="1.3" step="0.05" value="-0.70" class="w-full mt-0.5"/></label>
      <label class="block"><span>Allosteric L<sub>eff</sub>: <strong id="sb-s-l-val" class="font-mono">2.5 (Low-Reserve Prior)</strong></span><input id="sb-s-l" aria-label="Baseline SARM1 allosteric L_eff" type="range" min="2.0" max="65.0" step="0.5" value="2.5" class="w-full mt-0.5"/><span class="block text-[var(--muted-foreground)] mt-0.5">Regime switch at L<sub>eff</sub> = 4.0 (&lt;4: 6-site low-reserve; &ge;4: 8-mer MWC)</span></label>
      <div id="sb-s-out" aria-live="polite" class="p-2 rounded bg-[var(--card)] border border-[var(--border)] font-mono space-y-0.5"></div>
    </div>
    <div class="p-3 rounded bg-[var(--background)] border border-[var(--card-border)] space-y-2">
      <div class="font-mono font-semibold text-[var(--foreground)]">3. MIROCALS Phase 3 Survival &amp; Assay Sizing (${esc(rkLbl('EALS-031'))})</div>
      <select id="sb-m-pre" aria-label="MIROCALS follow-up horizon preset" class="w-full bg-[var(--card)] border border-[var(--border)] rounded px-2 py-1 text-xs font-mono">
        <option value="0.41">Preset A: 36–42 mo Event-Driven Follow-Up (P0=0.41)</option>
        <option value="0.37">Preset B: &lt;750 pg/mL Zero-Death Stratum Dilution (P0=0.37)</option>
        <option value="0.29">Preset C: Fixed 24-mo Slow-Progressor Rate (P0=0.29)</option>
      </select>
      <label class="block"><span>Target Hazard Ratio (HR): <strong id="sb-m-hr-val" class="font-mono">0.70</strong></span><input id="sb-m-hr" aria-label="Target hazard ratio" type="range" min="0.52" max="0.80" step="0.01" value="0.70" class="w-full mt-0.5"/></label>
      <label class="block"><span>Control Event Probability P0(T) &middot; Censoring 5% &middot; Lumbar-Puncture Yield 78.6%: <strong id="sb-m-p0-val" class="font-mono">0.41</strong></span><input id="sb-m-p0" aria-label="Control cumulative mortality P0" type="range" min="0.22" max="0.50" step="0.01" value="0.41" class="w-full mt-0.5"/></label>
      <div id="sb-m-out" aria-live="polite" class="p-2 rounded bg-[var(--card)] border border-[var(--border)] font-mono space-y-0.5"></div>
      <div class="pt-1 flex flex-wrap items-center justify-between gap-1.5">
        <button id="sb-mc-btn" type="button" data-run-mc-power="1" class="px-2 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] bg-[var(--card)] text-[var(--link)] font-mono text-xs cursor-pointer">Run 8,192-Trial Monte Carlo (WebGPU / CPU)</button>
        <span class="font-mono text-xs text-[var(--muted-foreground)]">Modeled check</span>
      </div>
      <div id="sb-mc-out" role="status" aria-live="polite" class="hidden p-2 rounded bg-[var(--card)] border border-[var(--card-border)] font-mono text-xs text-[var(--muted-foreground)] leading-relaxed"></div>
    </div>`;
  updateSandboxes();
}

function updateSandboxes(){
  const kp = document.getElementById('sb-k-p');
  if(!kp) return;
  const p = parseFloat(kp.value), th = parseFloat(document.getElementById('sb-k-h').value), al = parseFloat(document.getElementById('sb-k-a').value);
  document.getElementById('sb-k-p-val').textContent = p.toFixed(3);
  document.getElementById('sb-k-h-val').textContent = th===0 ? '0.00 (4:0 Homomer)' : (th===1 ? '1.00 (2:2 Heteromer)' : th.toFixed(2) + ' Mixed');
  document.getElementById('sb-k-a-val').textContent = al.toFixed(2);
  const im = (1-th)*Math.pow(1-p,4) + th*Math.pow(1-p,2);
  const ns = (1-th)*Math.pow(1-p+al*p,4) + th*Math.pow(1-p+al*p,2);
  const erTrap = Math.max(0, 1 - ns), surfDead = Math.max(0, ns - im);
  const poisPct = ns > 0 ? (100 * surfDead / ns).toFixed(0) : '0';
  document.getElementById('sb-k-out').innerHTML = `<div>WT Functional M-Current: <strong class="text-[var(--warning)]">${(100*im).toFixed(1)}%</strong> (${(100*(1-im)).toFixed(1)}% loss)</div><div>ER-Trapped: <strong>${(100*erTrap).toFixed(1)}%</strong> &middot; Surface Pore-Dead: <strong>${(100*surfDead).toFixed(1)}%</strong></div><div class="text-[var(--muted-foreground)]">Joseph Fig. 3h (1:1 CHO-KCNQ3): 56.2% I<sub>WT</sub> (43.8% loss: 117.3 vs 208.6 pA/pF)</div>`;

  const sm = document.getElementById('sb-s-mode').value;
  const suEl = document.getElementById('sb-s-u');
  const u = Math.pow(10, parseFloat(suEl.value));
  const l0 = parseFloat(document.getElementById('sb-s-l').value);
  suEl.setAttribute('aria-valuetext', u.toFixed(2) + 'x Kd');
  document.getElementById('sb-s-u-val').textContent = u.toFixed(2) + 'x';
  document.getElementById('sb-s-l-val').textContent = l0.toFixed(1) + (l0 < 4.0 ? ' (Low-Reserve Prior)' : (l0 <= 10 ? ' (8-mer ALS Prior)' : ' (8-mer WT Ceiling)'));
  const base = 1 / (1 + l0);
  const zR6 = Math.pow(1 + 5.154 * u, 6);
  const aBexi = l0 < 4.0
    ? ((zR6 / (l0 + zR6)) / (1 + u))
    : (Math.pow(1 + u/0.22, 7) / (l0 * Math.pow(1 + 0.05*u, 8) + Math.pow(1 + u/0.22, 8)));
  const aTlock = Math.pow(1 + u/6.5, 8) / (l0*Math.pow(1+u, 8) + Math.pow(1+u/6.5, 8));
  const rB = aBexi / base, rT = aTlock / base;
  const fRatio = ((1 + l0) / (1 + 8)).toFixed(1);
  const combLine = sm === 'bliss' ? 'STMN2+SARM1: 1.0x IC90 shift (Bliss E=83.5% at 45%+70%)' : `Hypothetical L<sub>eff</sub> 8&rarr;${l0.toFixed(1)}: IC90 1.0x; floor-dose ~${fRatio}x (unproven)`;
  document.getElementById('sb-s-out').innerHTML = `<div>BEXi (Base-Exchange) vs Base: <strong class="${rB>1.05?'text-[var(--error)]':'text-[var(--success)]'}">${rB.toFixed(2)}x</strong> ${rB>1.05?'(Washout Spike!)':''}</div><div>T-Lock (ARM&ndash;TIR) vs Base: <strong class="text-[var(--success)]">${rT.toFixed(2)}x</strong> (Monotonic &le;1.0x)</div><div class="text-[var(--muted-foreground)]">${combLine}</div>`;

  const hr = parseFloat(document.getElementById('sb-m-hr').value), p0 = parseFloat(document.getElementById('sb-m-p0').value);
  document.getElementById('sb-m-hr-val').textContent = hr.toFixed(2);
  document.getElementById('sb-m-p0-val').textContent = p0.toFixed(2);
  const dReq = Math.ceil(Math.pow(1.959964+0.841621, 2) / (0.25 * Math.pow(Math.log(hr), 2)));
  const hrCrit = Math.exp(-1.959964 * 2 / Math.sqrt(dReq));
  const p1 = 1 - Math.pow(1 - p0, hr), pbar = 0.5*(p0 + p1);
  const nRand = 2 * Math.ceil(dReq / (2 * pbar * 0.95));
  const nScrLp = Math.ceil(nRand / (173 / 220));
  const nScrInit = Math.ceil(nRand / (173 / 304));
  document.getElementById('sb-m-out').innerHTML = `<div>Required Deaths (80% power, two-sided &alpha;=0.05): <strong class="text-[var(--primary)]">${dReq}</strong> (critical HR=${hrCrit.toFixed(3)})</div><div>Pooled Event Rate: <strong>${(100*pbar).toFixed(1)}%</strong> &rarr; Randomized N = <strong>${nRand}</strong></div><div class="text-[var(--muted-foreground)]">Lumbar-Puncture Yield (173/220 = 78.6%): <strong>${nScrLp}</strong> &middot; Initial Screen (173/304 = 56.9%): <strong>${nScrInit}</strong></div>`;
  const mcOut = document.getElementById('sb-mc-out');
  if(mcOut && !mcOut.classList.contains('hidden') && !mcRunning){
    mcOut.innerHTML = `<span class="text-[var(--warning)]">Sliders updated (N=${nRand}, HR=${hr.toFixed(2)}, P0=${p0.toFixed(2)})</span> &middot; Click Run 8,192-Trial Monte Carlo to refresh.`;
  }
}

let mcGpuRes = undefined;
let mcRunning = false;

async function getMcGpuResources(){
  if(mcGpuRes !== undefined) return mcGpuRes;
  if(typeof navigator === 'undefined' || !('gpu' in navigator)){ mcGpuRes = null; return null; }
  try {
    const adapter = await navigator.gpu.requestAdapter();
    if(!adapter){ mcGpuRes = null; return null; }
    const device = await adapter.requestDevice();
    device.addEventListener('uncapturederror', () => { if(mcGpuRes && mcGpuRes.device === device){ try{ device.destroy(); }catch(_e){} mcGpuRes = null; } });
    device.lost.then(info => { if(info && info.reason !== 'destroyed' && mcGpuRes && mcGpuRes.device === device) mcGpuRes = null; });
    const wgSize = 64;
    const shader = device.createShaderModule({
      code: `
        struct Params { count: u32, nArm: u32, seed: u32, _pad: u32, lam0: f32, lam1: f32, keepProb: f32, zCrit: f32 };
        @group(0) @binding(0) var<uniform> params: Params;
        @group(0) @binding(1) var<storage, read_write> outSig: array<f32>;
        fn lcg(s: ptr<function, u32>) -> f32 {
          *s = (*s) * 1664525u + 1013904223u;
          return (f32((*s) >> 8u) + 0.5) / 16777216.0;
        }
        @compute @workgroup_size(${wgSize})
        fn main(@builtin(global_invocation_id) id: vec3u, @builtin(num_workgroups) groups: vec3u) {
          let i = id.x + id.y * groups.x * ${wgSize}u;
          if (i >= params.count) { return; }
          var st = params.seed ^ (i * 747796405u + 2891336453u);
          var d0: f32 = 0.0; var s0: f32 = 0.0;
          var d1: f32 = 0.0; var s1: f32 = 0.0;
          for (var k: u32 = 0u; k < params.nArm; k++) {
            let u0 = lcg(&st); let cFlag0 = lcg(&st); let cTime0 = lcg(&st);
            let t0 = -log(u0) / params.lam0;
            let cens0 = select(1.0, cTime0, cFlag0 > params.keepProb);
            if (t0 <= cens0) { d0 += 1.0; s0 += t0; } else { s0 += cens0; }
            let u1 = lcg(&st); let cFlag1 = lcg(&st); let cTime1 = lcg(&st);
            let t1 = -log(u1) / params.lam1;
            let cens1 = select(1.0, cTime1, cFlag1 > params.keepProb);
            if (t1 <= cens1) { d1 += 1.0; s1 += t1; } else { s1 += cens1; }
          }
          var hit: f32 = 0.0;
          if (d0 >= 1.0 && d1 >= 1.0 && s0 > 0.0 && s1 > 0.0) {
            let logHr = log((d1 / s1) / (d0 / s0));
            let se = sqrt(1.0 / d0 + 1.0 / d1);
            if ((-logHr / se) >= params.zCrit) { hit = 1.0; }
          }
          outSig[i] = hit;
        }
      `
    });
    const pipeline = await device.createComputePipelineAsync({ layout: 'auto', compute: { module: shader, entryPoint: 'main' } });
    mcGpuRes = { device, pipeline, wgSize };
    return mcGpuRes;
  } catch(_e) {
    mcGpuRes = null;
    return null;
  }
}

async function runMcOnGpu(res, count, nArm, lam0, lam1, keepProb, zCrit){
  const { device, pipeline, wgSize } = res;
  const bytes = count * 4;
  const maxB = Math.min(device.limits.maxBufferSize, device.limits.maxStorageBufferBindingSize);
  if(bytes > maxB) throw new Error('Exceeds GPU buffer limit');
  device.pushErrorScope('out-of-memory');
  device.pushErrorScope('validation');
  const paramsBuf = device.createBuffer({ size: 32, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
  const outBuf = device.createBuffer({ size: bytes, usage: GPUBufferUsage.STORAGE | GPUBufferUsage.COPY_SRC });
  const stageBuf = device.createBuffer({ size: bytes, usage: GPUBufferUsage.MAP_READ | GPUBufferUsage.COPY_DST });
  const bindGroup = device.createBindGroup({
    layout: pipeline.getBindGroupLayout(0),
    entries: [{ binding: 0, resource: { buffer: paramsBuf } }, { binding: 1, resource: { buffer: outBuf } }]
  });
  const valErr = await device.popErrorScope();
  const oomErr = await device.popErrorScope();
  if(valErr || oomErr){ paramsBuf.destroy(); outBuf.destroy(); stageBuf.destroy(); throw new Error('GPU alloc failed'); }
  const ab = new ArrayBuffer(32);
  const u32 = new Uint32Array(ab);
  const f32 = new Float32Array(ab);
  u32[0] = count; u32[1] = nArm; u32[2] = 20261204; u32[3] = 0;
  f32[4] = lam0; f32[5] = lam1; f32[6] = keepProb; f32[7] = zCrit;
  device.queue.writeBuffer(paramsBuf, 0, ab);
  const groups = Math.ceil(count / wgSize);
  const gx = Math.min(groups, device.limits.maxComputeWorkgroupsPerDimension);
  const gy = Math.ceil(groups / gx);
  device.pushErrorScope('validation');
  const enc = device.createCommandEncoder();
  const pass = enc.beginComputePass();
  pass.setPipeline(pipeline);
  pass.setBindGroup(0, bindGroup);
  pass.dispatchWorkgroups(gx, gy);
  pass.end();
  enc.copyBufferToBuffer(outBuf, 0, stageBuf, 0, bytes);
  device.queue.submit([enc.finish()]);
  const runErr = await device.popErrorScope();
  if(runErr){ paramsBuf.destroy(); outBuf.destroy(); stageBuf.destroy(); throw new Error('GPU submit failed'); }
  await stageBuf.mapAsync(GPUMapMode.READ);
  const vals = new Float32Array(stageBuf.getMappedRange().slice(0));
  stageBuf.unmap();
  paramsBuf.destroy(); outBuf.destroy(); stageBuf.destroy();
  return vals;
}

async function runMcOnCpuChunked(count, nArm, lam0, lam1, keepProb, zCrit){
  const out = new Float32Array(count);
  const chunk = 1024;
  for(let start = 0; start < count; start += chunk){
    const end = Math.min(count, start + chunk);
    for(let i = start; i < end; i++){
      let st = (20261204 ^ (Math.imul(i, 747796405) + 2891336453)) >>> 0;
      const nextU = () => { st = (Math.imul(st, 1664525) + 1013904223) >>> 0; return ((st >>> 8) + 0.5) / 16777216; };
      let d0 = 0, s0 = 0, d1 = 0, s1 = 0;
      for(let k = 0; k < nArm; k++){
        const u0 = nextU(), cFlag0 = nextU(), cTime0 = nextU();
        const t0 = -Math.log(u0) / lam0;
        const c0 = cFlag0 > keepProb ? cTime0 : 1.0;
        if(t0 <= c0){ d0++; s0 += t0; } else { s0 += c0; }
        const u1 = nextU(), cFlag1 = nextU(), cTime1 = nextU();
        const t1 = -Math.log(u1) / lam1;
        const c1 = cFlag1 > keepProb ? cTime1 : 1.0;
        if(t1 <= c1){ d1++; s1 += t1; } else { s1 += c1; }
      }
      if(d0 >= 1 && d1 >= 1 && s0 > 0 && s1 > 0){
        const logHr = Math.log((d1 / s1) / (d0 / s0));
        const se = Math.sqrt(1 / d0 + 1 / d1);
        out[i] = (-logHr / se) >= zCrit ? 1 : 0;
      }
    }
    if(end < count) await new Promise(r => setTimeout(r, 0));
  }
  return out;
}

async function runMirocalsMonteCarlo(){
  if(mcRunning) return;
  const outEl = document.getElementById('sb-mc-out');
  const btn = document.getElementById('sb-mc-btn');
  if(!outEl) return;
  const hr = parseFloat((document.getElementById('sb-m-hr')||{}).value || '0.70');
  const p0 = parseFloat((document.getElementById('sb-m-p0')||{}).value || '0.41');
  const dReq = Math.ceil(Math.pow(1.959964 + 0.841621, 2) / (0.25 * Math.pow(Math.log(hr), 2)));
  const p1 = 1 - Math.pow(1 - p0, hr);
  const pbar = 0.5 * (p0 + p1);
  const nRand = 2 * Math.ceil(dReq / (2 * pbar * 0.95));
  const nArm = Math.max(10, Math.round(nRand / 2));
  const lam0 = -Math.log(1 - p0);
  const lam1 = hr * lam0;
  const count = 8192;
  mcRunning = true;
  if(btn) btn.textContent = 'Running 8,192 trials...';
  outEl.classList.remove('hidden');
  outEl.textContent = 'Simulating 8,192 two-arm survival trials...';
  const t0 = (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now();
  let engine = 'CPU Fallback (Chunked)';
  let vals = null;
  try {
    const gpu = await getMcGpuResources();
    if(gpu){
      try {
        vals = await runMcOnGpu(gpu, count, nArm, lam0, lam1, 0.95, 1.959964);
        engine = 'WebGPU Compute';
      } catch(_e) {
        try { gpu.device.destroy(); } catch(_d) {}
        mcGpuRes = null;
      }
    }
    if(!vals) vals = await runMcOnCpuChunked(count, nArm, lam0, lam1, 0.95, 1.959964);
    let hits = 0;
    for(let i = 0; i < vals.length; i++) hits += vals[i];
    const simPow = 100 * hits / count;
    const ms = ((typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now()) - t0;
    outEl.innerHTML = `<div><strong class="text-[var(--foreground)]">Simulated Superiority Power (8,192 trials, N=${nRand}, HR=${hr.toFixed(2)}):</strong> <strong class="text-[var(--primary)]">${simPow.toFixed(1)}%</strong> (Schoenfeld target: 80.0%)</div><div>Engine: <span class="text-[var(--success)]">${engine}</span> &middot; ${ms.toFixed(1)} ms &middot; Fixed-horizon parametric exponential MLE Wald check (5% Uniform[0,1] dropout vs. Schoenfeld equal-split 4/D target; instant accrual, excludes Winner&apos;s Curse &amp; platform leakage)</div>`;
  } catch(_err) {
    outEl.textContent = 'Monte Carlo check unavailable in this runtime.';
  } finally {
    mcRunning = false;
    if(btn) btn.textContent = 'Run 8,192-Trial Monte Carlo (WebGPU / CPU)';
  }
}
"""
