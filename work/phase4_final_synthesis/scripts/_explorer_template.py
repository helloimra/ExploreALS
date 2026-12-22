"""Self-contained Generative UI HTML template (Tailwind + semantic CSS vars, >=12px text, side-pane optimized)."""
from __future__ import annotations

HTML_HEAD_AND_BODY = """<!DOCTYPE html>
<!-- __SHA12_STAMP__ -->
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>ExploreALS</title>
  <style>:where(.hidden){display:none}.text-xs:not(.leading-snug):not(.leading-relaxed){line-height:1.5}table{border-collapse:collapse;width:100%}th,td{padding:6px 8px;vertical-align:top}abbr[title]{text-decoration-color:color-mix(in srgb,var(--muted-foreground) 42%,transparent);transition:text-decoration-color .15s}abbr[title]:hover,abbr[title]:focus{text-decoration-color:var(--primary)}details>summary.flex::-webkit-details-marker{display:none}details>summary.flex>span:first-child::before{content:"\25B8\00A0"}details[open]>summary.flex>span:first-child::before{content:"\25BE\00A0"}mark.upd-hit{background:var(--hit-bg,color-mix(in srgb,var(--warning) 24%,transparent));color:var(--foreground);padding:0 2px;border-radius:2px}.gate-clamp[data-clamped="true"]{position:relative;max-height:7.25rem;overflow:hidden}.gate-clamp[data-clamped="true"]::after{content:"";position:absolute;left:0;right:0;bottom:0;height:1.75rem;background:linear-gradient(to bottom,transparent,var(--background));pointer-events:none}@media(min-width:1024px){.p-workbench{height:clamp(310px,calc(100vh - 13.25rem),760px);height:clamp(310px,calc(100dvh - 13.25rem),760px)}}@media(min-width:1280px){.p-workbench{height:clamp(340px,calc(100vh - 11.75rem),780px);height:clamp(340px,calc(100dvh - 11.75rem),780px)}}.iv-table-cap,.tr-table-cap{max-height:420px}@media(min-width:1024px){.iv-table-cap,.iv-detail-cap{max-height:clamp(310px,calc(100vh - 5.75rem),820px);max-height:clamp(310px,calc(100dvh - 5.75rem),820px)}.tr-table-cap,.tr-detail-cap{max-height:clamp(420px,calc(100vh - 11rem),740px);max-height:clamp(420px,calc(100dvh - 11rem),740px)}}:root{--upd-rel-bg:#f8fafc;--upd-rel-open:#f8fafc;--upd-rel-hover:#eef2f6;--upd-rel-border:#e2e8f0;--upd-rel-open-border:#cbd5e1;--upd-rel-muted:#475569;--upd-rel-chip-bg:#ffffff;--upd-rel-open-chip-bg:#ffffff;--upd-rel-open-chip-fg:#0f172a;--upd-rel-open-chip-border:#64748b;--upd-entry-bg:#ffffff;--upd-entry-hover:#f3f8ff;--upd-entry-hover-bar:#60a5fa;--upd-entry-active:#e3efff;--upd-entry-active-hover:#d7e7ff;--upd-entry-divider:#e2e8f0}@media(prefers-color-scheme:dark){:root:not([data-theme="light"]){--upd-rel-bg:#1c2432;--upd-rel-open:#263142;--upd-rel-hover:#324056;--upd-rel-border:#364357;--upd-rel-open-border:#52637d;--upd-rel-muted:#cbd5e1;--upd-rel-chip-bg:#0f172a;--upd-rel-open-chip-bg:#e2e8f0;--upd-rel-open-chip-fg:#0f172a;--upd-rel-open-chip-border:#e2e8f0;--upd-entry-bg:#0b1120;--upd-entry-hover:#14233d;--upd-entry-hover-bar:#93c5fd;--upd-entry-active:#19355e;--upd-entry-active-hover:#1f4070;--upd-entry-divider:#243044}}[data-theme="dark"]{--upd-rel-bg:#1c2432;--upd-rel-open:#263142;--upd-rel-hover:#324056;--upd-rel-border:#364357;--upd-rel-open-border:#52637d;--upd-rel-muted:#cbd5e1;--upd-rel-chip-bg:#0f172a;--upd-rel-open-chip-bg:#e2e8f0;--upd-rel-open-chip-fg:#0f172a;--upd-rel-open-chip-border:#e2e8f0;--upd-entry-bg:#0b1120;--upd-entry-hover:#14233d;--upd-entry-hover-bar:#93c5fd;--upd-entry-active:#19355e;--upd-entry-active-hover:#1f4070;--upd-entry-divider:#243044}.upd-rel-hdr{background-color:var(--upd-rel-bg);color:var(--upd-rel-muted);border-top:1px solid var(--upd-rel-border);border-bottom:1px solid var(--upd-rel-border);transition:background-color 140ms ease,border-color 140ms ease}.upd-rel-grp:first-child>.upd-rel-hdr{border-top-width:0}.upd-rel-grp+.upd-rel-grp>.upd-rel-hdr{margin-top:-1px}.upd-rel-hdr[aria-expanded="true"]{background-color:var(--upd-rel-open);border-bottom-color:var(--upd-rel-open-border)}.upd-rel-hdr:hover{background-color:var(--upd-rel-hover)}.upd-rel-tri{color:var(--upd-rel-muted)}.upd-rel-hdr[aria-expanded="true"] .upd-rel-tri{color:var(--foreground)}.upd-rel-ver{background-color:var(--upd-rel-chip-bg);color:var(--foreground);border:1px solid var(--upd-rel-border);border-radius:.25rem;padding:.05rem .35rem;font-weight:700}.upd-rel-hdr[aria-expanded="true"] .upd-rel-ver{background-color:var(--upd-rel-open-chip-bg);color:var(--upd-rel-open-chip-fg);border-color:var(--upd-rel-open-chip-border)}.upd-rel-cnt{background-color:var(--upd-rel-chip-bg);color:var(--upd-rel-muted);border:1px solid var(--upd-rel-border);border-radius:9999px;padding:.05rem .42rem;font-weight:600}.upd-entry-list{background-color:var(--upd-entry-bg)}.upd-entry-list>.upd-entry-btn+.upd-entry-btn{border-top:1px solid var(--upd-entry-divider)}.upd-entry-btn{background-color:var(--upd-entry-bg);border-left:4px solid transparent;transition:background-color 140ms ease,border-left-color 140ms ease}.upd-entry-btn:hover{background-color:var(--upd-entry-hover);border-left-color:var(--upd-entry-hover-bar)}.upd-entry-btn[aria-current="true"]{background-color:var(--upd-entry-active);border-left-color:var(--primary)}.upd-entry-btn[aria-current="true"]:hover{background-color:var(--upd-entry-active-hover);border-left-color:var(--primary)}.upd-entry-btn[aria-current="true"] .upd-entry-meta{color:var(--upd-rel-muted)}</style>
  <script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>
</head>
<body class="bg-[var(--background)] text-[var(--foreground)] antialiased p-4 m-0 text-xs">
  <a href="#main-content" class="sr-skip">Skip to main content</a>
  <div class="max-w-[1440px] mx-auto space-y-3.5">
    <header class="bg-[var(--card)] border border-[var(--border)] rounded-lg p-3.5 space-y-2">
      <div class="flex flex-wrap items-start justify-between gap-2">
        <div class="flex-1 min-w-[200px]">
          <div class="flex items-center gap-2 flex-wrap">
            <span class="px-2 py-0.5 rounded font-mono font-semibold bg-[var(--primary)] text-[var(--primary-foreground)] text-xs">ExploreALS</span>
            <h1 class="text-base font-semibold text-[var(--foreground)]">ALS Target Triage, Clinical Trials &amp; Evidence Explorer</h1>
          </div>
          <div id="hdr-sub" class="mt-1.5 space-y-1">
            <p class="text-[var(--muted-foreground)] text-xs leading-relaxed">Independent computational triage of <strong class="font-medium text-[var(--foreground)]">__N_PORT__ ALS therapeutic and biomarker hypotheses</strong> across human and preclinical datasets, integrating rare and common human genetics, TDP-43 cryptic splicing and polyadenylation, single-cell and spatial omics, CSF proteomics, patient iPSC-motor neuron screens, brain pharmacokinetics, and global clinical trials.</p>
            <p class="text-[var(--muted-foreground)] text-xs font-mono leading-relaxed"><span class="text-[var(--foreground)]">__N_DATASETS__</span> datasets &middot; <span class="text-[var(--foreground)]">__N_SUB__</span> pathway subunits &middot; <span class="text-[var(--foreground)]">__N_CIS__</span> GRCh38 splice windows &middot; <span class="text-[var(--foreground)]">__N_TRIALS_ALL__</span> clinical trial records (<span class="text-[var(--foreground)]">__N_TRIALS_UNIQUE__</span> unique)</p>
            <p class="text-[var(--muted-foreground)] text-xs leading-relaxed">Curated by <strong class="text-[var(--foreground)]">Ricardo Agoga</strong> &middot; <a href="mailto:ricardo.agoga@proton.me" class="text-[var(--link)] underline decoration-dotted underline-offset-2 hover:decoration-solid font-mono">ricardo.agoga@proton.me</a> &middot; <a href="https://github.com/helloimra/ExploreALS" target="_blank" rel="noopener noreferrer" class="text-[var(--link)] underline decoration-dotted underline-offset-2 hover:decoration-solid font-mono whitespace-nowrap">github.com/helloimra/ExploreALS&nbsp;&nearr;</a> &middot; <span class="font-mono text-[var(--warning)]">Preclinical Research Only (Not Medical Advice)</span></p>
          </div>
        </div>
        <div class="flex items-center gap-2 shrink-0"><!-- THEME_TOGGLE_SLOT --></div>
      </div>
      <div class="pt-2 border-t border-[var(--card-border)] space-y-1.5">
        <div class="sm:hidden flex items-center gap-2">
          <label for="mob-tab-select" class="font-mono text-xs text-[var(--muted-foreground)] shrink-0">View:</label>
          <select id="mob-tab-select" aria-label="Switch Explorer view" class="bg-[var(--background)] border border-[var(--border)] rounded px-2 py-1.5 text-xs font-medium text-[var(--foreground)] flex-1">
            <option value="home">Home</option>
            <option value="portfolio">1. Triage Table (__N_PORT__)</option>
            <option value="dossiers">2. Candidate Reports (__N_PORT__)</option>
            <option value="intervals">3. Splice Windows (__N_CIS__)</option>
            <option value="trials">4. Clinical Trials (__N_TRIALS_ALL__)</option>
            <option value="replication">5. Replication</option>
            <option value="updates">6. Research Log (__N_UPD__)</option>
          </select>
        </div>
        <div class="hidden sm:flex sm:flex-wrap gap-1.5 w-full" id="tab-bar" role="tablist" aria-label="Explorer Views">
          <button id="tab-btn-home" type="button" role="tab" aria-selected="true" aria-controls="view-home" data-tab="home" class="tab-btn flex items-center gap-1.5 px-2.5 py-1.5 rounded border border-[var(--border)] font-medium text-xs whitespace-nowrap shrink-0 cursor-pointer"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" class="shrink-0"><path d="M3 10.5L12 3l9 7.5"/><path d="M5 9.5V20a1 1 0 0 0 1 1h4.5v-6h3v6H18a1 1 0 0 0 1-1V9.5"/></svg><span>Home</span></button>
          <button id="tab-btn-portfolio" type="button" role="tab" aria-selected="false" aria-controls="view-portfolio" data-tab="portfolio" class="tab-btn px-2.5 py-1.5 rounded border border-[var(--border)] font-medium text-xs whitespace-nowrap shrink-0 cursor-pointer">1. Triage Table (__N_PORT__)</button>
          <button id="tab-btn-dossiers" type="button" role="tab" aria-selected="false" aria-controls="view-dossiers" data-tab="dossiers" class="tab-btn px-2.5 py-1.5 rounded border border-[var(--border)] font-medium text-xs whitespace-nowrap shrink-0 cursor-pointer">2. Candidate Reports (__N_PORT__)</button>
          <button id="tab-btn-intervals" type="button" role="tab" aria-selected="false" aria-controls="view-intervals" data-tab="intervals" class="tab-btn px-2.5 py-1.5 rounded border border-[var(--border)] font-medium text-xs whitespace-nowrap shrink-0 cursor-pointer">3. Splice Windows (__N_CIS__)</button>
          <button id="tab-btn-trials" type="button" role="tab" aria-selected="false" aria-controls="view-trials" data-tab="trials" class="tab-btn px-2.5 py-1.5 rounded border border-[var(--border)] font-medium text-xs whitespace-nowrap shrink-0 cursor-pointer">4. Clinical Trials (__N_TRIALS_ALL__)</button>
          <button id="tab-btn-replication" type="button" role="tab" aria-selected="false" aria-controls="view-replication" data-tab="replication" class="tab-btn px-2.5 py-1.5 rounded border border-[var(--border)] font-medium text-xs whitespace-nowrap shrink-0 cursor-pointer">5. Replication</button>
          <button id="tab-btn-updates" type="button" role="tab" aria-selected="false" aria-controls="view-updates" data-tab="updates" class="tab-btn px-2.5 py-1.5 rounded border border-[var(--border)] font-medium text-xs whitespace-nowrap shrink-0 cursor-pointer">6. Research Log (__N_UPD__)</button>
        </div>
      </div>
    </header>

    <main id="main-content" tabindex="-1" class="space-y-3.5">

    <div class="hidden sm:grid sm:grid-cols-3 xl:grid-cols-6 gap-2.5" id="kpi-bar">
      <button type="button" data-quick-filter="ALL" class="kpi-btn text-left bg-[var(--card)] border border-[var(--border)] hover:border-[var(--primary)] rounded-lg p-3 transition cursor-pointer">
        <div class="text-[var(--muted-foreground)] text-xs">Evaluated Hypotheses</div>
        <div class="text-lg font-bold font-mono tabular-nums mt-0.5">__N_PORT__</div>
        <div class="text-xs font-mono text-[var(--muted-foreground)] mt-0.5">__N_CORE__ Core &middot; __N_EXPL__ Expl &middot; __N_BENCH_EST__ Bench &middot; __N_BENCH_CAND__ Biom &middot; __N_DROP__ Drop</div>
      </button>
      <button type="button" data-quick-filter="TIER12" class="kpi-btn text-left bg-[var(--card)] border border-[var(--border)] hover:border-[var(--primary)] rounded-lg p-3 transition cursor-pointer">
        <div class="text-[var(--muted-foreground)] text-xs">__TIER12_KPI_LABEL__</div>
        <div class="text-lg font-bold font-mono tabular-nums text-[var(--success)] mt-0.5">__N_T12__</div>
        <div class="text-xs font-mono text-[var(--muted-foreground)] mt-0.5">__N_T1__ T1 + __N_T2__ T2 Validation</div>
      </button>
      <button type="button" data-quick-filter="CORE" title="Causal human ALS genetics and/or human TDP-43 pathology + functional rescue" class="kpi-btn text-left bg-[var(--card)] border border-[var(--border)] hover:border-[var(--primary)] rounded-lg p-3 transition cursor-pointer">
        <div class="text-[var(--muted-foreground)] text-xs">Keep &middot; Core Leads</div>
        <div class="text-lg font-bold font-mono tabular-nums text-[var(--primary)] mt-0.5">__N_CORE__</div>
        <div class="text-xs font-mono text-[var(--muted-foreground)] mt-0.5">__CORE_MOD_SUB__</div>
      </button>
      <button type="button" data-quick-filter="EXPL" title="Untested preclinical/biofluid triage queue (not therapeutic endorsement)" class="kpi-btn text-left bg-[var(--card)] border border-[var(--border)] hover:border-[var(--primary)] rounded-lg p-3 transition cursor-pointer">
        <div class="text-[var(--muted-foreground)] text-xs">Keep &middot; Exploratory</div>
        <div class="text-lg font-bold font-mono tabular-nums text-[var(--warning)] mt-0.5">__N_EXPL__</div>
        <div class="text-xs font-mono text-[var(--muted-foreground)] mt-0.5">Untested &ne; Falsified</div>
      </button>
      <button type="button" data-switch-tab="intervals" title="__N_CIS__ scanned GRCh38 windows (__N_CIS_PASS__ Pass &middot; Clean, __N_CIS_CAUT__ Caution); __N_CIS_LEADS__ promoted lead windows" class="kpi-btn text-left bg-[var(--card)] border border-[var(--border)] hover:border-[var(--primary)] rounded-lg p-3 transition cursor-pointer">
        <div class="text-[var(--muted-foreground)] text-xs whitespace-nowrap">GRCh38 Splice Windows &rarr;</div>
        <div class="text-lg font-bold font-mono tabular-nums mt-0.5">__N_CIS__</div>
        <div class="text-xs font-mono text-[var(--success)] mt-0.5">__N_CIS_PASS__ Clean &middot; __N_CIS_LEADS__ Leads</div>
      </button>
      <button type="button" data-quick-filter="DROP" title="Deprioritized strictly for the tested regimen based on human RCT futility (__N_DROP_CLIN__), CNS exposure/safety limits (__N_DROP_PK__), deprioritized tested regimens (__N_DROP_DEP__), or assay confounding (__N_DROP_ART__)" class="kpi-btn text-left bg-[var(--card)] border border-[var(--border)] hover:border-[var(--primary)] rounded-lg p-3 transition cursor-pointer">
        <div class="text-[var(--muted-foreground)] text-xs">Drop &middot; Excluded</div>
        <div class="text-lg font-bold font-mono tabular-nums text-[var(--error)] mt-0.5">__N_DROP__</div>
        <div class="text-xs font-mono text-[var(--muted-foreground)] mt-0.5">__DROP_KPI_SUB__</div>
      </button>
    </div>

    <div id="view-home" role="tabpanel" aria-labelledby="tab-btn-home" class="space-y-3">
      <section id="home-contrasts-strip" aria-label="Highest-Value Cross-Portfolio Findings" class="bg-[var(--card)] border border-[var(--border)] border-l-4 border-l-[var(--primary)] rounded-lg p-3.5 space-y-2.5"></section>
      <div class="grid grid-cols-1 lg:grid-cols-12 gap-3 items-start">
        <div class="lg:col-span-5 space-y-2.5">
          <div class="bg-[var(--card)] border border-[var(--border)] rounded-lg p-3.5 space-y-2.5">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <span class="px-2 py-0.5 rounded bg-[var(--background)] border border-[var(--primary)] text-[var(--primary)] font-mono font-semibold text-xs">START HERE &middot; OVERVIEW &amp; SCOPE</span>
              <span class="font-mono text-xs text-[var(--muted-foreground)]">Updated Dec 2026 (v2.19.4)</span>
            </div>
            <h2 class="text-sm font-semibold text-[var(--foreground)]">How __N_PORT__ ALS Hypotheses Map Across Evidence, Validation Steps &amp; Trial Readouts</h2>
            <p class="prose-body text-xs text-[var(--muted-foreground)] leading-relaxed">Integrates donor-level statistics, unbound human brain pharmacokinetics, and GENCODE v46 off-target scans across four transparent triage verdicts (zero new wet-lab data).</p>
            <div class="font-mono text-xs text-[var(--muted-foreground)] px-2.5 py-1.5 rounded bg-[var(--background)] border border-[var(--card-border)]"><span class="text-[var(--foreground)]">__N_DATASETS__</span> verified datasets (SHA-256 locked) &middot; <span class="text-[var(--foreground)]">__N_OVERLAP__</span> overlap groups &middot; <span class="text-[var(--foreground)]">__N_EV_STAT__</span> verified contrasts (<span class="text-[var(--foreground)]">__N_UNIQUE_FILES__</span> source files)</div>
            <div class="p-3 rounded bg-[var(--background)] border border-[var(--card-border)] border-l-4 border-l-[var(--warning)] space-y-1.5">
              <div class="font-mono font-semibold text-xs text-[var(--foreground)]">Four Evidence &amp; Triage Verdicts (<span class="font-mono">Untested &ne; Falsified</span>)</div>
              <ul class="space-y-1.5 text-xs leading-relaxed">
                <li><span class="font-mono font-semibold text-[var(--success)]">Keep &middot; Core (__N_CORE__):</span> Supported by human ALS genetics and/or TDP-43 rescue with a CNS-viable modality.</li>
                <li><span class="font-mono font-semibold text-[var(--warning)]">Keep &middot; Exploratory (__N_EXPL__):</span> Unresolved due to bulk-assay, dosing, or cohort blind spots, paired with 1 Go/No-Go test (includes <span class="font-mono">__N_T4__</span> Tier 4 Parked Watchlist hypotheses that remain exploratory, never dropped).</li>
                <li><span class="font-mono font-semibold text-[var(--primary)]">Benchmark / Biomarker (__N_BENCH__):</span> <span class="font-mono">__N_BENCH_EST__</span> established clinical/pharmacodynamic references (2 approved standard-of-care + 1 withdrawn Kv7 reference) and <span class="font-mono">__N_BENCH_CAND__</span> pre-validation candidate CSF biomarkers (1 staging panel + 3 candidate markers).</li>
                <li><span class="font-mono font-semibold text-[var(--error)]">Drop &middot; Excluded (__N_DROP__):</span> Deprioritized strictly for the tested population, regimen, exposure, and endpoint based on human ALS RCT futility (<span class="font-mono">__N_DROP_CLIN__</span>), unbound CNS exposure or safety limits (<span class="font-mono">__N_DROP_PK__</span>), or deprioritized tested regimens (<span class="font-mono">__N_DROP_DEP__</span>); never implies universal pathway falsification.</li>
              </ul>
            </div>
            <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)] border-l-4 border-l-[var(--success)] space-y-1.5">
              <div class="font-mono font-semibold text-xs text-[var(--foreground)]">__HOME_MONO_HEADER__</div>
              <div class="flex flex-wrap gap-1">
__HOME_MONO_PILLS__
              </div>
            </div>
            <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)] border-l-4 border-l-[var(--primary)] space-y-1.5">
              <div class="flex flex-wrap items-center justify-between gap-1.5">
                <div class="font-mono font-semibold text-xs text-[var(--foreground)]">Open Whitespace &middot; Human Genetics + Pathology (__N_WS_OPEN_GEN__) <span class="font-normal text-[var(--muted-foreground)]">(Tier 3 Exploratory &middot; 0 Trials / 0 IP)</span></div>
                <button type="button" data-open-ws="OPEN_WHITESPACE" class="font-mono text-xs text-[var(--link)] hover:underline cursor-pointer whitespace-nowrap">All __N_WS_OPEN__ Open Whitespace &rarr;</button>
              </div>
              <div class="flex flex-wrap gap-1">
__HOME_WS_OPEN_PILLS__
              </div>
            </div>
            <div class="cq-pane pt-1.5 border-t border-[var(--card-border)] space-y-1.5">
              <div class="font-mono font-semibold text-xs text-[var(--muted-foreground)]">WHERE TO GO NEXT</div>
              <div class="cq-2 gap-1.5">
                <button type="button" data-switch-tab="portfolio" class="w-full text-left px-2.5 py-2 rounded bg-[var(--background)] border border-[var(--border)] hover:border-[var(--primary)] flex items-center justify-between gap-2 cursor-pointer transition">
                  <div class="min-w-0"><div class="font-mono font-semibold text-xs text-[var(--foreground)]">1. Triage Table (__N_PORT__)</div><div class="text-xs text-[var(--muted-foreground)] mt-0.5 leading-snug">Filter &amp; rank by verdict, subunit, or evidence</div></div>
                  <span class="font-mono text-[var(--link)] shrink-0">&rarr;</span>
                </button>
                <button type="button" data-switch-tab="dossiers" class="w-full text-left px-2.5 py-2 rounded bg-[var(--background)] border border-[var(--border)] hover:border-[var(--primary)] flex items-center justify-between gap-2 cursor-pointer transition">
                  <div class="min-w-0"><div class="font-mono font-semibold text-xs text-[var(--foreground)]">2. Candidate Reports</div><div class="text-xs text-[var(--muted-foreground)] mt-0.5 leading-snug">__N_MONO__ monographs + __N_TRIAGE__ triage dossiers</div></div>
                  <span class="font-mono text-[var(--link)] shrink-0">&rarr;</span>
                </button>
                <button type="button" data-switch-tab="intervals" class="w-full text-left px-2.5 py-2 rounded bg-[var(--background)] border border-[var(--border)] hover:border-[var(--primary)] flex items-center justify-between gap-2 cursor-pointer transition">
                  <div class="min-w-0"><div class="font-mono font-semibold text-xs text-[var(--foreground)]">3. Splice Windows (__N_CIS__)</div><div class="text-xs text-[var(--muted-foreground)] mt-0.5 leading-snug">GRCh38 coordinates &amp; off-target scan</div></div>
                  <span class="font-mono text-[var(--link)] shrink-0">&rarr;</span>
                </button>
                <button type="button" data-switch-tab="trials" class="w-full text-left px-2.5 py-2 rounded bg-[var(--background)] border border-[var(--border)] hover:border-[var(--primary)] flex items-center justify-between gap-2 cursor-pointer transition">
                  <div class="min-w-0"><div class="font-mono font-semibold text-xs text-[var(--foreground)]">4. Clinical Trials (__N_TRIALS_ALL__)</div><div class="text-xs text-[var(--muted-foreground)] mt-0.5 leading-snug">__N_TRIALS__ CT.gov + __N_TRIALS_INTL__ international</div></div>
                  <span class="font-mono text-[var(--link)] shrink-0">&rarr;</span>
                </button>
                <button type="button" data-switch-tab="replication" class="w-full text-left px-2.5 py-2 rounded bg-[var(--background)] border border-[var(--border)] hover:border-[var(--primary)] flex items-center justify-between gap-2 cursor-pointer transition">
                  <div class="min-w-0"><div class="font-mono font-semibold text-xs text-[var(--foreground)]">5. Replication</div><div class="text-xs text-[var(--muted-foreground)] mt-0.5 leading-snug">__N_PIPELINES__ pipelines &amp; 3 PK-PD models</div></div>
                  <span class="font-mono text-[var(--link)] shrink-0">&rarr;</span>
                </button>
                <button type="button" data-open-ws="OPEN_WHITESPACE" class="w-full text-left px-2.5 py-2 rounded bg-[var(--content)] border border-[var(--primary)] flex items-center justify-between gap-2 text-xs cursor-pointer transition">
                  <div class="min-w-0"><div class="font-mono font-semibold text-xs text-[var(--primary)]">Open Whitespace (__N_WS_OPEN__)</div><div class="text-xs text-[var(--muted-foreground)] mt-0.5 leading-snug">0 ALS trials &amp; 0 disclosed IP &middot; sorted by evidence</div></div>
                  <span class="font-mono text-[var(--link)] shrink-0">&rarr;</span>
                </button>
              </div>
            </div>
          </div>
        </div>

        <div id="home-upd-digest" class="cq-pane lg:col-span-7 bg-[var(--card)] border border-[var(--border)] rounded-lg p-4 space-y-3"></div>
      </div>
    </div>

    <div id="view-portfolio" role="tabpanel" aria-labelledby="tab-btn-portfolio" class="hidden space-y-3">
      <details id="methodology-drawer" class="bg-[var(--card)] border border-[var(--border)] rounded-lg px-4 py-2.5 text-xs">
        <summary class="cursor-pointer font-semibold text-[var(--foreground)] select-none">Methodology &amp; Decision Guide: Clinical Regimens, Molecular Targets &amp; Evidence Triage</summary>
        <div class="grid grid-cols-1 lg:grid-cols-3 gap-3 pt-2.5 mt-2 border-t border-[var(--card-border)] text-[var(--muted-foreground)] leading-relaxed">
          <div class="prose-body"><strong class="text-[var(--foreground)]">1. Clinical Regimens &amp; Molecular Targets:</strong> Evaluates __N_PORT__ ALS therapeutic and biomarker hypotheses across 6 biological evidence sources (including __N_SUB__ pathway subunits and selectivity comparators) using donor-level statistics and unbound human CNS pharmacokinetics (<span class="font-mono">Cu,brain</span> / <span class="font-mono">Kp,uu</span>). Overlapping cohorts and multi-region NYGC/Pineda donors are analyzed per cohort or region without pooling.</div>
          <div class="prose-body"><strong class="text-[var(--foreground)]">2. Untested &ne; Falsified Triage Rule:</strong> Hypotheses are never discarded solely because bulk assays, fixed-dose screens, or unstratified cohorts could not resolve them. <span class="font-mono text-[var(--warning)]" title="Untested preclinical or biofluid triage queue; prospective Go/No-Go test required">Keep &middot; Exploratory (__N_EXPL__)</span> marks an untested queue paired with prospective Go/No-Go criteria (including <span class="font-mono">__N_T4__</span> Tier 4 Parked Watchlist hypotheses), whereas <span class="font-mono text-[var(--error)]" title="Deprioritized strictly for the tested population, regimen, exposure, and endpoint">Drop &middot; Excluded (__N_DROP__)</span> applies strictly to the tested population, regimen, exposure, and endpoint.</div>
          <div class="prose-body"><strong class="text-[var(--foreground)]">3. Exploratory Combinatorial Working Thesis:</strong>
            <ul class="list-disc pl-4 space-y-1 mt-1">
              <li><strong class="text-[var(--foreground)]">Intrathecal splice rescue (Tier 2):</strong> Genotype-stratified 2-plex (KCNQ2 <button type="button" data-open-dossier="EALS-006" class="font-mono text-[var(--link)] hover:underline cursor-pointer">EALS-006</button> + STMN2 <button type="button" data-open-dossier="EALS-002" class="font-mono text-[var(--link)] hover:underline cursor-pointer">EALS-002</button>) or 3-plex (+ UNC13A <button type="button" data-open-dossier="EALS-001" class="font-mono text-[var(--link)] hover:underline cursor-pointer">EALS-001</button>) modeled at a hypothetical 6&ndash;9 mg ceiling (&le;3 mg/strand; vs. 12&ndash;100 mg single-agent clinical ASOs) pending empirical multiplex safety against &ge;24&ndash;48 mg loads.</li>
              <li><strong class="text-[var(--foreground)]">Oral axon stabilization (Tier 2):</strong> Non-covalent SARM1 octamer stabilizers (<button type="button" data-open-dossier="EALS-030" class="font-mono text-[var(--link)] hover:underline cursor-pointer">EALS-030</button>) paired in parallel with splice rescue.</li>
              <li><strong class="text-[var(--foreground)]">Biomarker-gated neuroimmune arms:</strong> Low-dose IL-2 in calibrated CSF pNfH &le;3,700 pg/mL (<button type="button" data-open-dossier="EALS-031" class="font-mono text-[var(--link)] hover:underline cursor-pointer">EALS-031</button>, Tier 2), oximetry-verified sST2 (<button type="button" data-open-dossier="EALS-007" class="font-mono text-[var(--link)] hover:underline cursor-pointer">EALS-007</button>, Tier 3), and high-chitinase glial stratification (<button type="button" data-open-dossier="EALS-019" class="font-mono text-[var(--link)] hover:underline cursor-pointer">EALS-019</button>, Tier 4 Parked).</li>
            </ul>
          </div>
        </div>
        <div class="pt-2.5 mt-2.5 border-t border-[var(--card-border)] space-y-2 text-xs leading-relaxed">
          <div class="font-semibold text-[var(--foreground)]">Rank &amp; Triage Key:</div>
          <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5 gap-2.5 text-[var(--muted-foreground)]">
            <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)] space-y-1">
              <div class="font-mono font-semibold text-[var(--foreground)]">Priority #Rk (Default Sort)</div>
              <p>Rule-based work-queue order by (1) Priority Tier, (2) <span class="font-mono">Keep &middot; Core</span> first, (3) primary evidence basis, (4) fewest validation steps, and (5) EALS ID. Tier 3 and Tier 4 display deterministic evidence bands rather than cardinal probability scores; switch to <span class="font-mono">Genetic &amp; Pathology Evidence</span> to sort purely by evidence basis across all tiers.</p>
            </div>
            <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)] space-y-1">
              <div class="font-mono font-semibold text-[var(--primary)]">Evidence #Rk (Evid #) &amp; Ties (=N)</div>
              <p>Orders candidates strictly by human ALS genetics and human CNS pathology strength first, with zero manual within-tier overrides. Shared competition ranks (<span class="font-mono">=N</span>) mark candidates tied on identical tier, verdict, evidence basis, and validation-step count (ordered deterministically by EALS accession ID).</p>
            </div>
            <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)] space-y-1">
              <div class="font-mono font-semibold text-[var(--success)]">Clinical &amp; Patent Whitespace</div>
              <p>Groups therapeutic targets into 4 objective landscape bands: <span class="font-mono">Open Whitespace (__N_WS_OPEN__)</span>, <span class="font-mono">Preclinical IP / Non-ALS (__N_WS_PRE__)</span>, <span class="font-mono">New Modality (__N_WS_MOD__)</span>, and <span class="font-mono">Clinical Active (__N_WS_CLIN__)</span>. Whitespace Sort keeps active discovery (Tier 2&ndash;3) ahead of Tier 4 Parked Watchlist and breaks ties by genetic and pathology evidence first; the Whitespace filter works alongside any sort order.</p>
            </div>
            <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)] space-y-1">
              <div class="font-mono font-semibold text-[var(--warning)]">Keep &middot; Exploratory (__N_EXPL__)</div>
              <p>Denotes an untested preclinical or biofluid triage queue (not a clinical endorsement), paired with a discriminating Go/No-Go validation step.</p>
            </div>
            <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)] space-y-1">
              <div class="font-mono font-semibold text-[var(--foreground)]">Modeled Scores Never Rank</div>
              <p>Biophysical and heuristic estimates (such as <span class="font-mono">SantaLucia Tm/&Delta;G37</span>, <span class="font-mono">AlphaGenome AVI</span> scores, or modeled <span class="font-mono">Kp,uu</span> priors) are descriptive only and never rank candidates.</p>
            </div>
          </div>
          <div class="text-[var(--muted-foreground)] pt-0.5"><strong class="text-[var(--foreground)]">Data &amp; Provenance Standards:</strong> <span class="font-mono text-[var(--foreground)]">__N_DATASETS__</span> SHA-256-locked published datasets (__N_DS_TA__ open/redistributable, __N_DS_TB__ direct publisher downloads, __N_DS_TC__ registered-access Synapse) &middot; Open Targets / NIH IDG target classes &middot; GENCODE v46 Off-Target Alignment Screen (1-based GRCh38 target windows) &middot; linked scripts, SHA-256 checksums &amp; study-type evidence categories.</div>
        </div>
      </details>
      <search id="p-filter-bar" aria-label="Filter portfolio candidates" class="bg-[var(--card)] border border-[var(--border)] rounded-lg p-3 flex flex-wrap items-center gap-2">
        <label for="p-search" class="sr-only">Search candidates</label>
        <input id="p-search" aria-label="Search candidates" type="search" autocorrect="off" autocapitalize="none" spellcheck="false" enterkeyhint="search" placeholder="Search ID, gene, drug, subunit..." class="bg-[var(--background)] border border-[var(--border)] rounded px-2.5 py-1.5 text-xs flex-1 min-w-[160px] text-[var(--foreground)]" />
        <button type="button" id="p-mob-filters-btn" data-toggle-p-filters="1" aria-expanded="false" aria-controls="p-adv-filters" class="sm:hidden px-2.5 py-1.5 rounded border border-[var(--border)] bg-[var(--background)] font-mono text-xs text-[var(--foreground)] cursor-pointer whitespace-nowrap">Filters &#9662;</button>
        <span id="p-count" role="status" aria-live="polite" class="font-mono tabular-nums text-[var(--muted-foreground)] text-xs sm:hidden">__N_PORT__ / __N_PORT__</span>
        <div id="p-adv-filters" class="hidden sm:flex sm:flex-wrap sm:items-center gap-2 w-full">
        <select id="p-origin" aria-label="Filter by biological evidence source" class="bg-[var(--background)] border border-[var(--border)] rounded px-2 py-1.5 text-xs text-[var(--foreground)] max-w-[220px]">
          <option value="ALL">Evidence Source: All (__N_PORT__)</option>
          <option value="GENETICS_MENDELIAN_GWAS">Human ALS Genetics: Mendelian &amp; GWAS (__N_ORIG_GEN__)</option>
          <option value="TDP43_SPLICING_APA">TDP-43 Cryptic Splicing &amp; Polyadenylation (__N_ORIG_TDP__)</option>
          <option value="CNS_TISSUE_OMICS">Human CNS Spatial, snRNA &amp; Subcellular Omics (__N_ORIG_CNS__)</option>
          <option value="CSF_AND_PHYSIOLOGY">Antemortem CSF Proteomics &amp; Physiology (__N_ORIG_CSF__)</option>
          <option value="CLINICAL_TRIALS_SUBGROUPS">Human ALS Clinical Trials &amp; Subgroups (__N_ORIG_CLIN__)</option>
          <option value="IPSC_PHENOTYPIC_SCREEN">Patient iPSC-MN Phenotypic Screen (__N_ORIG_IPSC__)</option>
        </select>
        <select id="p-dec" aria-label="Filter by triage verdict" class="bg-[var(--background)] border border-[var(--border)] rounded px-2 py-1.5 text-xs text-[var(--foreground)] max-w-[220px]">
          <option value="ALL">Triage Verdict: All (__N_PORT__)</option>
          <option value="KEEP_CORE">Keep &middot; Core (__N_CORE__)</option>
          <option value="KEEP_EXPLORATORY_UNPROVEN">Keep &middot; Exploratory (__N_EXPL__)</option>
          <option value="RECLASSIFY_BENCHMARK_OR_BIOMARKER">Benchmark / Biomarker (__N_BENCH__)</option>
          <option value="BENCH_EST">&nbsp;&nbsp;&larrhk; Established Benchmark / PD Ref (__N_BENCH_EST__)</option>
          <option value="BENCH_CAND">&nbsp;&nbsp;&larrhk; Candidate CSF Biomarker (__N_BENCH_CAND__)</option>
          <option value="DROP">Drop &middot; All Excluded (__N_DROP__)</option>
          <option value="DROP_CLIN">&nbsp;&nbsp;&larrhk; Drop: Human RCT Futility (__N_DROP_CLIN__)</option>
          <option value="DROP_PK">&nbsp;&nbsp;&larrhk; Drop: CNS Exposure / Safety Limit (__N_DROP_PK__)</option>
          <option value="DROP_DEP">&nbsp;&nbsp;&larrhk; Drop: Deprioritized Tested Regimen (__N_DROP_DEP__)</option>
          <option value="DROP_ART"__DROP_ART_DISABLED__>&nbsp;&nbsp;&larrhk; Drop: Assay Confounding (__N_DROP_ART__)</option>
        </select>
        <select id="p-tier" aria-label="Filter by translational priority tier" class="bg-[var(--background)] border border-[var(--border)] rounded px-2 py-1.5 text-xs text-[var(--foreground)] max-w-[220px]">
          <option value="ALL">Priority Tier: All (__N_PORT__)</option>
          <option value="TIER_12">__TIER12_OPT_LABEL__</option>
          <option value="TIER_1_ACTIONABLE_NOW"__T1_DISABLED__>Tier 1 &middot; Translational Lead (__N_T1__)</option>
          <option value="TIER_2_FOCUSED_GATE_FIRST">Tier 2 &middot; Validation Gate (__N_T2__)</option>
          <option value="TIER_3_EXPLORATORY_DISCOVERY">Tier 3 &middot; Exploratory Discovery (__N_T3__)</option>
          <option value="TIER_4_PARKED_INSUFFICIENT_EVIDENCE">Tier 4 &middot; Parked Watchlist (__N_T4__)</option>
          <option value="BIO_AND_CAL">Benchmarks, Biomarkers &amp; Protocol (__N_BIOCAL__: __N_BENCH_EST__ Clinical + __N_BENCH_CAND__ Biomarker + __N_PROTO_ONLY__ Protocol)</option>
          <option value="DROPPED_FALSIFIED_EXCLUDED">Drop &middot; Excluded Regimens (__N_DROP__)</option>
        </select>
        <select id="p-ws" aria-label="Filter by clinical and patent whitespace" title="Independent filter by objective clinical trial and patent crowding band; combines with any sort order" class="bg-[var(--background)] border border-[var(--border)] rounded px-2 py-1.5 text-xs text-[var(--foreground)] max-w-[220px]">
          <option value="ALL">Whitespace: All (__N_PORT__)</option>
          <option value="OPEN_WHITESPACE">Open Whitespace (__N_WS_OPEN__)</option>
          <option value="PRECLINICAL_IP_OR_NON_ALS_PRECEDENT">Preclinical IP / Non-ALS (__N_WS_PRE__)</option>
          <option value="NEW_MODALITY_ON_CLINICAL_TARGET">New Modality on Clinical Target (__N_WS_MOD__)</option>
          <option value="ACTIVE_CLINICAL_OR_REPURPOSED">Clinical Active / Repurposed (__N_WS_CLIN__)</option>
          <option value="NON_THERAPEUTIC_OR_EXCLUDED">Benchmarks &amp; Excluded (__N_WS_NON__)</option>
        </select>
        <select id="p-sort" aria-label="Sort portfolio candidates" title="Evidence-first deterministic order (zero manual within-tier overrides): (1) Priority Tier, (2) Keep·Core first, (3) primary evidence basis, (4) fewest validation steps, (5) EALS ID. Whitespace Sort puts active discovery (Tier 2-3) ahead of Tier 4 Parked Watchlist, grouped by clinical/patent whitespace band then evidence basis. Biophysical priors (Tm/ΔG37, AlphaGenome AVI) never rank candidates." class="bg-[var(--background)] border border-[var(--border)] rounded px-2 py-1.5 text-xs text-[var(--foreground)] max-w-[220px]">
          <option value="rank">Sort: Translational Priority Rank</option>
          <option value="bio">Sort: Genetic &amp; Pathology Evidence</option>
          <option value="whitespace">Sort: Clinical &amp; Patent Whitespace</option>
          <option value="trl">Sort: Development Stage</option>
          <option value="hurdles">Sort: Fewest Validation Steps</option>
        </select>
        <button type="button" data-reset-filters="1" class="px-2.5 py-1.5 rounded border border-[var(--border)] text-[var(--muted-foreground)] hover:text-[var(--foreground)] text-xs cursor-pointer">Reset</button>
        <button type="button" data-open-method="1" class="px-2 py-1.5 rounded border border-[var(--border)] text-[var(--muted-foreground)] hover:text-[var(--foreground)] font-mono text-xs cursor-pointer" title="Open Methodology &amp; Rank Key">Rank Key</button>
        <span id="p-count-desk" role="status" aria-live="polite" class="hidden sm:inline font-mono tabular-nums text-[var(--muted-foreground)] text-xs ml-auto">__N_PORT__ / __N_PORT__</span>
        <div class="w-full pt-2 mt-0.5 border-t border-[var(--card-border)] flex flex-wrap items-center gap-1.5">
          <span class="font-mono text-xs text-[var(--muted-foreground)] mr-0.5">Pathway / Mechanism:</span>
          <div id="p-lens-bar" class="flex flex-nowrap overflow-x-auto pb-1 sm:flex-wrap sm:pb-0 gap-1.5 w-full sm:w-auto"></div>
        </div>
        </div>
      </search>
      <div id="p-split-pane" class="p-workbench grid grid-cols-1 lg:grid-cols-12 gap-3">
        <div class="lg:col-span-8 bg-[var(--card)] border border-[var(--border)] rounded-lg lg:flex lg:flex-col lg:min-h-0 overflow-hidden">
          <div tabindex="0" role="region" aria-label="ALS Portfolio Triage table" class="tbl-region max-h-[420px] lg:max-h-none lg:flex-1 lg:min-h-0 overflow-y-auto overflow-x-auto">
            <table class="w-full text-left border-collapse text-xs">
              <caption class="sr-only">ALS Therapeutic and Biomarker Portfolio Triage Table</caption>
              <thead class="sticky top-0 z-10 bg-[var(--card)] shadow-sm">
                <tr class="border-b border-[var(--border)] text-[var(--muted-foreground)]">
                  <th scope="col" class="py-2 px-2 font-medium whitespace-nowrap"><abbr title="Translational Priority Rank / Genetic &amp; Pathology Evidence Rank / Clinical &amp; Patent Whitespace Band">Prio / Evid</abbr></th>
                  <th scope="col" class="hidden sm:table-cell py-2 px-1.5 font-medium">ID</th>
                  <th scope="col" class="py-2 px-2 font-medium">Program / Gene / Drug</th>
                  <th scope="col" class="py-2 px-1.5 font-medium">Verdict</th>
                  <th scope="col" class="hidden lg:table-cell py-2 px-1.5 font-medium">Tier</th>
                  <th scope="col" class="hidden md:table-cell py-2 px-1.5 font-medium whitespace-nowrap" title="Clinical &amp; Patent Whitespace Band">Whitespace</th>
                  <th scope="col" class="hidden sm:table-cell py-2 px-1.5 font-medium text-right" title="Open Validation Steps">Steps</th>
                  <th scope="col" class="py-2 px-2 font-medium text-right">Report</th>
                </tr>
              </thead>
              <tbody id="p-tbody" class="divide-y divide-[var(--card-border)]"></tbody>
            </table>
          </div>
        </div>
        <div id="p-detail" class="cq-pane lg:col-span-4 bg-[var(--card)] border border-[var(--border)] rounded-lg lg:flex lg:flex-col lg:min-h-0 lg:overflow-hidden"></div>
      </div>
    </div>
"""

HTML_TABS_AND_SCRIPT = """    <div id="view-intervals" role="tabpanel" aria-labelledby="tab-btn-intervals" class="hidden space-y-3">
      <details id="iv-method-drawer" class="bg-[var(--card)] border border-[var(--border)] rounded-lg px-4 py-2.5 text-xs">
        <summary class="cursor-pointer font-semibold text-[var(--foreground)] select-none">GENCODE v46 Off-Target Alignment Screen: 1-Based Closed GRCh38 Target Windows, Safety Rules &amp; Biophysical Notes</summary>
        <div class="prose-body text-xs text-[var(--muted-foreground)] border-t border-[var(--card-border)] pt-2.5 mt-2 space-y-1.5 leading-relaxed">
          <div><strong class="font-mono text-[var(--foreground)]">GENCODE v46 Off-Target Alignment Screen (1-Based Closed GRCh38 Target Windows):</strong> Candidate coordinates for empirical 1-nt microwalks plus human neuron <span class="font-mono">Ca2+</span>-oscillation, <abbr title="Toll-like receptor 9 innate immune sensor">TLR9</abbr>, and primary <abbr title="Dorsal root ganglion sensory neurons">DRG</abbr> safety screens (sequence alignment does not exclude phosphorothioate protein-binding toxicity). Modeled SantaLucia <span class="font-mono">2'-O-MOE PO/PS <abbr title="Predicted oligonucleotide melting temperature">Tm</abbr> / <abbr title="Gibbs free energy of hybridization at 37 degrees Celsius">&Delta;G37</abbr></span> and <span class="font-mono">AlphaGenome <abbr title="AlphaGenome Variant Impact Phred score (DNA conservation/splicing prior)">AVI</abbr></span> are biophysical descriptors only.</div>
          <ul class="list-disc pl-4 space-y-1">
            <li><strong class="text-[var(--foreground)]">Transcriptome scope:</strong> Screens <span class="font-mono">254,070</span> GENCODE v46 transcripts across <span class="font-mono text-[var(--foreground)]">Spliced mRNA (&le;200 nt of splice junction)</span> and <span class="font-mono text-[var(--foreground)]">Nascent Pre-mRNA (sense strand)</span>, annotated with <span class="font-mono">gnomAD v4</span> constrained CNS gene flags, sibling locus windows, and genome-browser links.</li>
            <li><span class="font-mono font-semibold text-[var(--success)]">Pass &middot; Clean:</span> Zero hits across spliced mRNA, &le;50-nt splice-proximal, &le;25-nt 2-mm, 1-nt bulge, and 18-nt sub-core filters.</li>
            <li><span class="font-mono font-semibold text-[var(--warning)]">Caution</span> vs. <span class="font-mono font-semibold text-[var(--error)]">Warn / Fail:</span> Full-length 0-mm or protein-coding 18-mer 0-mm hits trigger <span class="font-mono text-[var(--error)]">Fail</span>; non-coding deep-intronic lncRNA 18-mer sub-cores at &ge;2 full-length steric mismatches trigger <span class="font-mono text-[var(--warning)]">Caution</span>; RNase H1 gapmers evaluate constrained CNS 1-mm/2-mm hits at all pre-mRNA distances.</li>
          </ul>
        </div>
      </details>
      <search id="iv-filter-bar" aria-label="Filter GRCh38 splice windows" class="bg-[var(--card)] border border-[var(--border)] rounded-lg p-3">
        <div class="flex flex-wrap items-center gap-2">
          <label for="iv-search" class="sr-only">Search GRCh38 intervals</label>
          <input id="iv-search" aria-label="Search GRCh38 intervals" type="search" autocorrect="off" autocapitalize="none" spellcheck="false" enterkeyhint="search" placeholder="Filter gene, ID, coordinate..." class="bg-[var(--background)] border border-[var(--border)] rounded px-2.5 py-1.5 text-xs min-w-[180px] text-[var(--foreground)]" />
          <select id="iv-status" aria-label="Filter by off-target safety status" class="bg-[var(--background)] border border-[var(--border)] rounded px-2 py-1.5 text-xs text-[var(--foreground)] max-w-[220px]">
            <option value="ALL">Off-Target Verdict: All (__N_CIS__)</option>
            <option value="PASS_CLEAN_GE2MM">Pass &middot; Clean (&ge;2 Mismatches) (__N_CIS_PASS__)</option>
            <option value="CAUTION_1MM_OR_WOBBLE_NONCONSTRAINED">Caution &middot; Non-Constrained 1-mm / Wobble / 2-mm (__N_CIS_CAUT__)</option>
            <option value="WARN_1MM_OR_WOBBLE_CONSTRAINED_NEURONAL">Warn &middot; Constrained CNS 1-mm / Bulge / Gapmer 2-mm (__N_CIS_WARN__)</option>
            <option value="FAIL_EXACT_0MM_OFFTARGET">Fail &middot; Exact 0-mm Off-Target (__N_CIS_FAIL__)</option>
          </select>
          <select id="iv-origin" aria-label="Filter by cis-regulatory mechanism" class="bg-[var(--background)] border border-[var(--border)] rounded px-2 py-1.5 text-xs text-[var(--foreground)] max-w-[220px]">
            <option value="ALL">Cis-Mechanism: All (__N_CIS__)</option>
            <option value="CRYPTIC_EXON_SKIP">Cryptic Cassette Exon Skipping (__N_CIS_SKIP__)</option>
            <option value="CRYPTIC_ALE_PAS_BLOCK">Cryptic 3&apos;SS / Premature PolyA Blockade (__N_CIS_ALE__)</option>
            <option value="CONSTITUTIVE_EXON_INCLUSION">Constitutive Exon Inclusion Rescue (__N_CIS_INCL__)</option>
            <option value="DISTAL_3UTR_EXTENSION">Distal 3&apos;-UTR Extension Suppression (__N_CIS_3EXT__)</option>
          </select>
          <label class="flex items-center gap-1.5 text-xs text-[var(--foreground)] cursor-pointer">
            <input id="iv-leads" type="checkbox" class="accent-[var(--primary)]" /> Promoted Leads Only (__N_CIS_LEADS__)
          </label>
          <button type="button" data-reset-intervals="1" class="px-2.5 py-1.5 rounded border border-[var(--border)] text-[var(--muted-foreground)] hover:text-[var(--foreground)] text-xs cursor-pointer">Reset</button>
          <button type="button" data-open-iv-method="1" class="px-2 py-1.5 rounded border border-[var(--border)] text-[var(--muted-foreground)] hover:text-[var(--foreground)] font-mono text-xs cursor-pointer" title="Open Off-Target Screen Methodology &amp; Safety Rules">Screen Guide</button>
          <span id="iv-count" role="status" aria-live="polite" class="font-mono tabular-nums text-[var(--muted-foreground)] text-xs ml-auto">__N_CIS__ / __N_CIS__</span>
        </div>
      </search>
      <div id="iv-split-pane" class="grid grid-cols-1 lg:grid-cols-12 gap-3 lg:items-start">
        <div class="iv-table-cap lg:col-span-7 bg-[var(--card)] border border-[var(--border)] rounded-lg flex flex-col overflow-hidden">
          <div tabindex="0" role="region" aria-label="GRCh38 Splice Target Windows table" class="tbl-region min-h-0 overflow-y-auto overflow-x-auto">
            <table class="w-full text-left border-collapse text-xs">
              <caption class="sr-only">GRCh38 Cis-Regulatory Splice Target Windows</caption>
              <thead class="sticky top-0 z-10 bg-[var(--card)] shadow-sm">
                <tr class="border-b border-[var(--border)] text-[var(--muted-foreground)]">
                  <th scope="col" class="py-2 px-1.5 font-medium">#</th>
                  <th scope="col" class="py-2 px-2 font-medium">Gene &amp; Window</th>
                  <th scope="col" class="py-2 px-2 font-medium" title="1-based closed GRCh38 span · length · modeled Tm · max AlphaGenome AVI Phred">GRCh38 Coordinate</th>
                  <th scope="col" class="hidden xl:table-cell py-2 px-2 font-medium">Cis-Mechanism</th>
                  <th scope="col" class="py-2 px-2 font-medium text-right">Off-Target Verdict</th>
                </tr>
              </thead>
              <tbody id="iv-tbody" class="divide-y divide-[var(--card-border)]"></tbody>
            </table>
          </div>
        </div>
        <div id="iv-detail" class="cq-pane iv-detail-cap lg:col-span-5 bg-[var(--card)] border border-[var(--border)] rounded-lg lg:flex lg:flex-col lg:overflow-hidden"></div>
      </div>
    </div>

    <div id="view-dossiers" role="tabpanel" aria-labelledby="tab-btn-dossiers" class="hidden">
      <div class="auto-hide-bar md:hidden mb-3 sticky top-2 z-20 bg-[var(--card)] border border-[var(--border)] rounded-lg p-2 flex items-center gap-1.5 shadow-sm">
        <button id="d-mobile-prev" type="button" data-open-dossier="__MOBILE_PREV_ID__" aria-label="Previous candidate" class="px-2 py-1 rounded border border-[var(--border)] font-mono text-xs shrink-0 cursor-pointer">&larr;</button>
        <select id="d-mobile-select" aria-label="Select Candidate Dossier" class="flex-1 min-w-0 truncate bg-[var(--background)] border border-[var(--border)] rounded px-2 py-1 text-xs font-medium text-[var(--foreground)]"></select>
        <button id="d-mobile-next" type="button" data-open-dossier="__MOBILE_NEXT_ID__" aria-label="Next candidate" class="px-2 py-1 rounded border border-[var(--border)] font-mono text-xs shrink-0 cursor-pointer">&rarr;</button>
        <button type="button" data-toggle-d-rail="1" aria-expanded="false" aria-controls="d-aside" class="px-2 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs shrink-0 cursor-pointer">List</button>
        <button type="button" data-back-to-top="1" aria-label="Scroll to top" title="Scroll back to top" class="px-2 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs shrink-0 cursor-pointer">&uarr;</button>
      </div>
      <div class="grid grid-cols-1 md:grid-cols-[268px_minmax(0,1fr)] gap-3 items-start">
        <aside id="d-aside" aria-label="Candidate Directory" class="hidden md:flex md:flex-col bg-[var(--card)] border border-[var(--border)] rounded-lg p-2.5 gap-2 md:sticky md:top-3 max-h-[calc(100vh-1.5rem)]">
          <div class="flex items-center justify-between">
            <span class="font-semibold text-xs">Candidate Directory</span>
            <span id="d-nav-count" role="status" aria-live="polite" class="font-mono tabular-nums text-xs text-[var(--muted-foreground)]">__N_PORT__ / __N_PORT__</span>
          </div>
          <div class="text-xs text-[var(--muted-foreground)] leading-normal"><span class="font-mono font-semibold text-[var(--primary)]">M</span> Full Monograph (__N_MONO__) &middot; Triage Dossier (__N_TRIAGE__)</div>
          <label for="d-search" class="sr-only">Search candidate directory</label>
          <input id="d-search" aria-label="Search candidate directory" type="search" autocorrect="off" autocapitalize="none" spellcheck="false" enterkeyhint="search" placeholder="Search ID, gene, drug..." class="w-full bg-[var(--background)] border border-[var(--border)] rounded px-2 py-1 text-xs text-[var(--foreground)]" />
          <div id="d-slice-bar" class="flex flex-wrap gap-1"></div>
          <select id="d-lens" aria-label="Filter by biological pathway or mechanism" class="w-full bg-[var(--background)] border border-[var(--border)] rounded px-2 py-1 text-xs text-[var(--foreground)]"></select>
          <div id="d-nav" class="space-y-0.5 flex-1 min-h-0 max-h-[68vh] overflow-y-auto pr-0.5"></div>
          <div class="pt-2 border-t border-[var(--card-border)] flex items-center justify-between gap-2 font-mono text-xs">
            <span class="text-[var(--muted-foreground)]">[ / ] prev/next</span>
            <button type="button" data-back-to-top="1" aria-label="Back to top of page" title="Scroll back to top of page" class="px-2 py-0.5 rounded border border-[var(--border)] hover:border-[var(--primary)] text-[var(--link)] cursor-pointer">&uarr; Top</button>
          </div>
        </aside>
        <div id="d-content" class="cq-pane min-w-0 space-y-3"></div>
      </div>
    </div>

    <div id="view-trials" role="tabpanel" aria-labelledby="tab-btn-trials" class="hidden space-y-3">
      <div id="tr-kpi-bar" class="grid grid-cols-2 lg:grid-cols-4 gap-2.5">
        <button type="button" data-trial-kpi="ALL" aria-pressed="true" class="text-left bg-[var(--card)] border border-[var(--border)] hover:border-[var(--primary)] rounded-lg p-3 transition cursor-pointer">
          <div class="text-[var(--muted-foreground)] text-xs">All Verified Trials</div>
          <div class="text-lg font-bold font-mono tabular-nums mt-0.5">__N_TRIALS_ALL__ <span class="text-xs font-normal text-[var(--muted-foreground)]">(__N_TRIALS__ CT.gov &middot; __N_TRIALS_INTL__ Intl)</span></div>
        </button>
        <button type="button" data-trial-kpi="ACTIVE" aria-pressed="false" class="text-left bg-[var(--card)] border border-[var(--border)] hover:border-[var(--primary)] rounded-lg p-3 transition cursor-pointer">
          <div class="text-[var(--muted-foreground)] text-xs">Active / Recruiting</div>
          <div class="text-lg font-bold font-mono tabular-nums text-[var(--success)] mt-0.5">__N_TRIALS_ACT__ <span class="text-xs font-normal text-[var(--muted-foreground)]">(__N_TRIALS_RD__ Portfolio Readouts)</span></div>
        </button>
        <button type="button" data-trial-kpi="PORTFOLIO_LINKED" aria-pressed="false" class="text-left bg-[var(--card)] border border-[var(--border)] hover:border-[var(--primary)] rounded-lg p-3 transition cursor-pointer">
          <div class="text-[var(--muted-foreground)] text-xs">Portfolio-Linked</div>
          <div class="text-lg font-bold font-mono tabular-nums text-[var(--primary)] mt-0.5">__N_TRIALS_LINK__ <span class="text-xs font-normal text-[var(--muted-foreground)]">(Linked to EALS Reports)</span></div>
        </button>
        <button type="button" data-trial-kpi="INTL" aria-pressed="false" class="text-left bg-[var(--card)] border border-[var(--border)] hover:border-[var(--primary)] rounded-lg p-3 transition cursor-pointer">
          <div class="text-[var(--muted-foreground)] text-xs">International (Non-CT.gov)</div>
          <div class="text-lg font-bold font-mono tabular-nums text-[var(--warning)] mt-0.5">__N_TRIALS_INTL__ <span class="text-xs font-normal text-[var(--muted-foreground)]">(EU &middot; UK &middot; AU &middot; CN &middot; JP)</span></div>
        </button>
      </div>
      <search id="tr-filter-bar" aria-label="Filter clinical trials ledger" class="bg-[var(--card)] border border-[var(--border)] rounded-lg p-3 flex flex-wrap items-center gap-2">
        <label for="tr-search" class="sr-only">Search clinical trials</label>
        <input id="tr-search" aria-label="Search clinical trials" type="search" autocorrect="off" autocapitalize="none" spellcheck="false" enterkeyhint="search" placeholder="Search NCT / EUCT / ISRCTN / ACTRN / ChiCTR / jRCT, title, summary, sponsor, EALS ID..." class="bg-[var(--background)] border border-[var(--border)] rounded px-2.5 py-1.5 text-xs flex-1 min-w-[200px] text-[var(--foreground)]" />
        <select id="tr-filter" aria-hidden="true" tabindex="-1" class="hidden"></select>
        <select id="tr-scope" aria-label="Filter clinical trials by indication scope" class="bg-[var(--background)] border border-[var(--border)] rounded px-2 py-1.5 text-xs text-[var(--foreground)] max-w-[220px]">
          <option value="ALL">Scope: All (__N_TRIALS_ALL__)</option>
          <option value="ALS_CLINICAL">ALS Clinical (__N_TRIALS_ALS__)</option>
          <option value="HEALTHY_VOLUNTEER_PK_PD">Healthy-Volunteer PK/PD (__N_TRIALS_HV__)</option>
          <option value="MIXED_NEURODEGENERATION_INCLUDES_ALS">Mixed Neurodegeneration (__N_TRIALS_MIX__)</option>
          <option value="NON_ALS_MECHANISM_OR_SAFETY_COMPARATOR">Non-ALS Comparator (__N_TRIALS_NONALS__)</option>
        </select>
        <button type="button" data-reset-trials="1" class="px-2.5 py-1.5 rounded border border-[var(--border)] text-[var(--muted-foreground)] hover:text-[var(--foreground)] text-xs cursor-pointer">Reset</button>
        <div class="flex items-center gap-2 ml-auto">
          <span id="tr-count" role="status" aria-live="polite" class="font-mono tabular-nums text-[var(--muted-foreground)] text-xs">__N_TRIALS_ALL__ / __N_TRIALS_ALL__</span>
          <button type="button" data-dl-reg="trials" title="Download all __N_TRIALS_ALL__ Clinical Trials records (__N_TRIALS__ ClinicalTrials.gov + __N_TRIALS_INTL__ International CSV)" class="px-2.5 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs text-[var(--link)] cursor-pointer whitespace-nowrap">&darr; Clinical Trials (CSV)</button>
        </div>
        <div class="w-full pt-2 mt-0.5 border-t border-[var(--card-border)] flex flex-wrap items-center gap-1.5">
          <span class="font-mono text-xs text-[var(--muted-foreground)] mr-0.5 shrink-0">Quick Filter:</span>
          <div id="tr-subfilter-bar" class="flex flex-nowrap overflow-x-auto pb-1 sm:flex-wrap sm:pb-0 gap-1.5 max-w-full"></div>
        </div>
        <div class="w-full text-xs text-[var(--muted-foreground)]">Inclusion scope: __N_TRIALS__ ClinicalTrials.gov v2 + __N_TRIALS_INTL__ international non-CT.gov studies (__N_TRIALS_ALL__ registry records / __N_TRIALS_UNIQUE__ unique clinical protocols after deduplicating 5 dual-registered NCT/international pairs: UNITE-ALS NCT07023835 / EUCT:2025-522580-15-00, AB23005 NCT07174492 / EUCT:2024-511244-12-01, AB19001 NCT03127267 / EUCT:2024-516671-33-00, and iDReAM NCT04744532 / jRCT2051190001 &amp; jRCT2051220002; EU CTIS, ISRCTN, ANZCTR, ChiCTR, jRCT &amp; NMPA CTR; verified Dec 2026) linked to portfolio hypotheses, safety/futility benchmarks, and major 2024&ndash;2026 ALS comparators (curated subset of global ALS registries).</div>
      </search>
      <div id="tr-split-pane" class="grid grid-cols-1 lg:grid-cols-12 gap-3">
        <div class="tr-table-cap lg:col-span-7 bg-[var(--card)] border border-[var(--border)] rounded-lg lg:flex lg:flex-col lg:min-h-0 overflow-hidden">
          <div tabindex="0" role="region" aria-label="Clinical Trials table" class="tbl-region max-h-[420px] lg:max-h-none lg:flex-1 lg:min-h-0 overflow-y-auto overflow-x-auto">
            <table class="w-full text-left border-collapse text-xs">
              <caption class="sr-only">Verified Clinical Trials Ledger (ClinicalTrials.gov and International Registries)</caption>
              <thead id="tr-thead" class="sticky top-0 z-10 bg-[var(--card)] shadow-sm"></thead>
              <tbody id="tr-tbody" class="divide-y divide-[var(--card-border)]"></tbody>
            </table>
          </div>
        </div>
        <div id="tr-detail" class="cq-pane tr-detail-cap lg:col-span-5 bg-[var(--card)] border border-[var(--border)] rounded-lg lg:flex lg:flex-col lg:min-h-0 lg:overflow-hidden"></div>
      </div>
    </div>

    <div id="view-replication" role="tabpanel" aria-labelledby="tab-btn-replication" class="hidden space-y-3">
      <div class="grid grid-cols-1 lg:grid-cols-3 gap-3">
        <div class="bg-[var(--card)] border border-[var(--border)] rounded-lg p-3.5 space-y-2">
          <div class="flex items-center justify-between gap-2">
            <span class="font-mono font-semibold text-xs text-[var(--success)]">LEVEL 1 &middot; SCHEMA &amp; CHECKSUM CHECKS (&lt;10s &middot; 0 MB)</span>
            <span class="px-1.5 py-0.5 rounded border border-[var(--border)] font-mono text-xs text-[var(--muted-foreground)] whitespace-nowrap shrink-0">Offline Ready</span>
          </div>
          <p class="text-[var(--muted-foreground)] text-xs leading-relaxed">Clones the &lt;18 MB repository, installs pinned Python 3.12 dependencies (<span class="font-mono">uv.lock</span>), and verifies all 21 CSV schemas, foreign keys, primary citations, decision rules, and __N_EV_STAT__ recorded 64-char SHA-256 digests (<span class="font-mono">__N_UNIQUE_FILES__</span> unique source files; <span class="font-mono">__N_BUNDLED_SHA__/__N_EV_STAT__</span> bundled in clean checkout, <span class="font-mono">__N_EV_STAT__/__N_EV_STAT__</span> with staged data).</p>
          <div class="p-2 rounded bg-[var(--background)] border border-[var(--card-border)] flex items-center justify-between gap-2 font-mono text-xs">
            <span class="sl-trunc min-w-0 flex-1" tabindex="0"><span>git clone https://github.com/helloimra/ExploreALS.git &amp;&amp; cd ExploreALS &amp;&amp; uv sync --frozen &amp;&amp; uv run python scripts/verify_explore_als.py --mode cached</span></span>
            <button type="button" data-copy-cmd="git clone https://github.com/helloimra/ExploreALS.git &amp;&amp; cd ExploreALS &amp;&amp; uv sync --frozen &amp;&amp; uv run python scripts/verify_explore_als.py --mode cached" class="px-2 py-0.5 rounded border border-[var(--border)] hover:border-[var(--primary)] text-[var(--link)] shrink-0 cursor-pointer">Copy</button>
          </div>
        </div>
        <div class="bg-[var(--card)] border border-[var(--border)] rounded-lg p-3.5 space-y-2">
          <div class="flex items-center justify-between gap-2">
            <span class="font-mono font-semibold text-xs text-[var(--primary)]">LEVEL 2 &middot; __N_MONO__ FLAGSHIP &amp; RAW COHORTS</span>
            <span class="px-1.5 py-0.5 rounded border border-[var(--border)] font-mono text-xs text-[var(--muted-foreground)] whitespace-nowrap shrink-0">rtol = 1e-4</span>
          </div>
          <p class="text-[var(--muted-foreground)] text-xs leading-relaxed">Runs the __N_MONO__ single-command Flagship Monograph reproducers immediately, or fetches the __N_EXT_DATASETS__ external datasets (<span class="font-mono">__DS_MB_1DP__ MB</span> across __N_DATASETS__ SHA-256-locked resources: __N_DS_TA__ open/redistributable, __N_DS_TB__ publisher HTTPS, __N_DS_TC__ registered Synapse) to rerun donor-level OLS and 254,070-transcript scans.</p>
          <div class="p-2 rounded bg-[var(--background)] border border-[var(--card-border)] flex items-center justify-between gap-2 font-mono text-xs">
            <span class="sl-trunc min-w-0 flex-1" tabindex="0"><span>uv run python scripts/reproduce_all.py --flagship-only</span></span>
            <button type="button" data-copy-cmd="uv run python scripts/reproduce_all.py --flagship-only" class="px-2 py-0.5 rounded border border-[var(--border)] hover:border-[var(--primary)] text-[var(--link)] shrink-0 cursor-pointer">Copy</button>
          </div>
        </div>
        <div class="bg-[var(--card)] border border-[var(--border)] rounded-lg p-3.5 space-y-2">
          <div class="flex items-center justify-between gap-2">
            <span class="font-mono font-semibold text-xs text-[var(--warning)]">LEVEL 3 &middot; REBUILD EXPLORER &amp; MONOGRAPHS</span>
            <span class="px-1.5 py-0.5 rounded border border-[var(--border)] font-mono text-xs text-[var(--muted-foreground)] whitespace-nowrap shrink-0">Zero-CDN</span>
          </div>
          <p class="text-[var(--muted-foreground)] text-xs leading-relaxed">Re-compiles this 7-view Explorer and all __N_MONO__ standalone monographs directly from the CSV registries into self-contained HTML (<span class="font-mono">0</span> external CDN requests).</p>
          <div class="p-2 rounded bg-[var(--background)] border border-[var(--card-border)] flex items-center justify-between gap-2 font-mono text-xs">
            <span class="sl-trunc min-w-0 flex-1" tabindex="0"><span>uv run python scripts/build_explorer.py --public-docs-only</span></span>
            <button type="button" data-copy-cmd="uv run python scripts/build_explorer.py --public-docs-only" class="px-2 py-0.5 rounded border border-[var(--border)] hover:border-[var(--primary)] text-[var(--link)] shrink-0 cursor-pointer">Copy</button>
          </div>
        </div>
      </div>

      <div class="grid grid-cols-1 xl:grid-cols-12 gap-3">
        <div class="xl:col-span-5 bg-[var(--card)] border border-[var(--border)] rounded-lg p-4 space-y-2">
          <div class="flex items-center justify-between gap-2 flex-wrap">
            <h2 class="text-sm font-semibold">Computational Provenance Workflow</h2>
            <span class="font-mono text-xs text-[var(--muted-foreground)]">Click Step to Filter Workbench</span>
          </div>
          <div id="rep-dag-box" class="w-full"></div>
          <p class="text-[var(--muted-foreground)] text-xs leading-relaxed font-mono">Environment: Python &ge;3.12 &middot; pinned <span class="text-[var(--foreground)]">uv.lock</span> &middot; PolyForm-Noncommercial-1.0.0 (code) + CC BY-NC 4.0 (curated registries, monographs &amp; docs; LICENSE-DATA.md Sections 3&ndash;6) &middot; GitHub Codespaces ready.</p>
        </div>
        <div class="xl:col-span-7 bg-[var(--card)] border border-[var(--border)] rounded-lg p-4 space-y-2">
          <div class="flex items-center justify-between gap-2 flex-wrap">
            <h2 class="text-sm font-semibold">Cohort Participant Overlap &amp; Donor-Accounting Rules (__N_OVERLAP__ Groups)</h2>
            <span class="font-mono text-xs text-[var(--muted-foreground)]">Donor-Level Independence Rules</span>
          </div>
          <div id="rep-overlap-cards" class="md:hidden max-h-[420px] overflow-y-auto space-y-2" aria-label="Cohort Participant Overlap cards"></div>
          <div tabindex="0" role="region" aria-label="Cohort Participant Overlap table" class="hidden md:block tbl-region max-h-[420px] overflow-y-auto overflow-x-auto">
            <table class="w-full text-left border-collapse text-xs">
              <caption class="sr-only">Cohort Participant Overlap and Donor-Accounting Rules</caption>
              <thead class="sticky top-0 z-10 bg-[var(--card)]">
                <tr class="border-b border-[var(--border)] text-[var(--muted-foreground)]">
                  <th scope="col" class="py-1.5 px-2 font-medium">Cluster &amp; Datasets</th>
                  <th scope="col" class="py-1.5 px-2 font-medium">Participant Overlap &amp; Unit Rule</th>
                  <th scope="col" class="py-1.5 px-2 font-medium">Canonical Statistical Model</th>
                </tr>
              </thead>
              <tbody id="rep-overlap-tbody" class="divide-y divide-[var(--card-border)]"></tbody>
            </table>
          </div>
        </div>
      </div>

      <search id="rep-workbench-bar" aria-label="Filter replication workbench" class="bg-[var(--card)] border border-[var(--border)] rounded-lg p-3 flex flex-wrap items-center gap-2">
        <div class="flex flex-wrap items-center gap-1.5" role="group" aria-label="Replication Workbench Registry">
          <span class="font-mono text-xs text-[var(--muted-foreground)] mr-0.5">Registry:</span>
          <button type="button" data-rep-mode="runs" class="rep-mode-btn px-2.5 py-1.5 rounded border font-mono text-xs cursor-pointer">__N_MONO__ Flagship + __N_RUNS__ Runs (__N_PIPELINES__)</button>
          <button type="button" data-rep-mode="datasets" class="rep-mode-btn px-2.5 py-1.5 rounded border font-mono text-xs cursor-pointer">Datasets (__N_DATASETS__)</button>
          <button type="button" data-rep-mode="evidence" class="rep-mode-btn px-2.5 py-1.5 rounded border font-mono text-xs cursor-pointer">__N_EV_STAT__ Unique Evidence SHA-256 &amp; Formulas</button>
        </div>
        <label for="rep-search" class="sr-only">Search replication workbench</label>
        <input id="rep-search" aria-label="Search replication workbench" type="search" autocorrect="off" autocapitalize="none" spellcheck="false" enterkeyhint="search" placeholder="Search Run, Dataset, EV ID..." class="bg-[var(--background)] border border-[var(--border)] rounded px-2.5 py-1.5 text-xs flex-1 min-w-[200px] text-[var(--foreground)]" />
        <select id="rep-filter" aria-hidden="true" tabindex="-1" class="hidden"></select>
        <button type="button" data-reset-rep="1" class="px-2.5 py-1.5 rounded border border-[var(--border)] text-[var(--muted-foreground)] hover:text-[var(--foreground)] text-xs cursor-pointer">Reset</button>
        <span id="rep-count" role="status" aria-live="polite" class="font-mono tabular-nums text-[var(--muted-foreground)] text-xs ml-auto">__N_PIPELINES__ / __N_PIPELINES__</span>
        <div class="w-full pt-2 mt-0.5 border-t border-[var(--card-border)] flex flex-wrap items-center gap-1.5">
          <span id="rep-subfilter-lbl" class="font-mono text-xs text-[var(--muted-foreground)] mr-0.5">Workflow:</span>
          <div id="rep-subfilter-bar" class="flex flex-wrap gap-1.5"></div>
        </div>
      </search>

      <div id="rep-split-pane" class="grid grid-cols-1 lg:grid-cols-12 gap-3">
        <div class="lg:col-span-6 bg-[var(--card)] border border-[var(--border)] rounded-lg overflow-hidden lg:relative lg:min-h-[520px]">
          <div tabindex="0" role="region" aria-label="Replication Workbench table" class="tbl-region max-h-[420px] lg:max-h-none lg:absolute lg:inset-0 overflow-y-auto overflow-x-auto">
            <table class="w-full text-left border-collapse text-xs">
              <caption class="sr-only">Replication Workbench Records</caption>
              <thead id="rep-thead" class="sticky top-0 z-10 bg-[var(--card)] shadow-sm"></thead>
              <tbody id="rep-tbody" class="divide-y divide-[var(--card-border)]"></tbody>
            </table>
          </div>
        </div>
        <div id="rep-detail" class="lg:col-span-6 bg-[var(--card)] border border-[var(--border)] rounded-lg p-4 space-y-3 lg:min-h-[520px]"></div>
      </div>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-3">
        <div class="bg-[var(--card)] border border-[var(--border)] rounded-lg p-4 space-y-2.5">
          <div class="flex items-center justify-between gap-2 flex-wrap">
            <h2 class="text-sm font-semibold">Machine-Readable Registry &amp; Schema Exports (Offline-Safe)</h2>
            <span class="font-mono text-xs text-[var(--muted-foreground)]">Client-Side CSV / JSON</span>
          </div>
          <p class="text-[var(--muted-foreground)] text-xs leading-relaxed">Generate byte-clean CSV or JSON exports directly from the verified embedded payload (works offline on <span class="font-mono">file://</span> and matches curated tables in GitHub):</p>
          <div class="flex flex-wrap gap-1.5">
            <button type="button" data-dl-reg="portfolio" class="px-2.5 py-1.5 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs text-[var(--link)] cursor-pointer">&darr; Portfolio (__N_PORT__ CSV)</button>
            <button type="button" data-dl-reg="intervals" class="px-2.5 py-1.5 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs text-[var(--link)] cursor-pointer">&darr; Splice Windows (__N_CIS__ CSV)</button>
            <button type="button" data-dl-reg="subnodes" class="px-2.5 py-1.5 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs text-[var(--link)] cursor-pointer">&darr; Subunit Cards (__N_SUB__ CSV)</button>
            <button type="button" data-dl-reg="formulas" class="px-2.5 py-1.5 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs text-[var(--link)] cursor-pointer">&darr; __N_EV_STAT__ Evidence &amp; Formulas (CSV)</button>
            <button type="button" data-dl-reg="datasets" class="px-2.5 py-1.5 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs text-[var(--link)] cursor-pointer">&darr; __N_DATASETS__ Datasets SHA-256 (CSV)</button>
            <button type="button" data-dl-reg="runs" class="px-2.5 py-1.5 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs text-[var(--link)] cursor-pointer">&darr; __N_RUNS__ Runs + __N_MONO__ Flagship (CSV)</button>
            <button type="button" data-dl-reg="overlap" class="px-2.5 py-1.5 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs text-[var(--link)] cursor-pointer">&darr; __N_OVERLAP__ Cohort Overlaps (CSV)</button>
            <button type="button" data-dl-reg="updates" class="px-2.5 py-1.5 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs text-[var(--link)] cursor-pointer">&darr; Research Log (__N_UPD__ CSV)</button>
            <button type="button" data-dl-reg="trials" title="Download all __N_TRIALS_ALL__ verified clinical trial records (__N_TRIALS__ ClinicalTrials.gov + __N_TRIALS_INTL__ international non-CT.gov studies with titles, summaries, status, phase, enrollment, dates, sponsor, linked EALS accessions, trial role, and indication scope)" class="px-2.5 py-1.5 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs text-[var(--link)] cursor-pointer">&darr; Clinical Trials (__N_TRIALS_ALL__ CSV)</button>
            <button type="button" data-dl-reg="json_all" class="px-2.5 py-1.5 rounded bg-[var(--primary)] text-[var(--primary-foreground)] font-mono font-semibold text-xs cursor-pointer">&darr; Full Provenance Bundle (JSON)</button>
          </div>
        </div>
        <div class="bg-[var(--card)] border border-[var(--border)] rounded-lg p-4 space-y-2.5">
          <div class="flex items-center justify-between gap-2 flex-wrap">
            <h2 class="text-sm font-semibold">Cryptographic Hash Coverage &amp; Open-Access Redistribution</h2>
            <span class="font-mono text-xs text-[var(--success)]">__N_EV_STAT__ / __N_EV_STAT__ (100%) 64-char SHA-256</span>
          </div>
          <div class="grid grid-cols-1 xl:grid-cols-3 gap-2 font-mono text-xs">
            <div class="p-2 rounded bg-[var(--background)] border border-[var(--card-border)]"><div class="text-[var(--muted-foreground)]">Dataset Anchors</div><div class="font-bold text-sm text-[var(--foreground)] mt-0.5">__N_EV_DS__ <span class="text-xs font-normal text-[var(--muted-foreground)]">(__N_DATASETS__ datasets)</span></div></div>
            <div class="p-2 rounded bg-[var(--background)] border border-[var(--card-border)]"><div class="text-[var(--muted-foreground)]">API Snapshots</div><div class="font-bold text-sm text-[var(--foreground)] mt-0.5">__N_EV_API__ <span class="text-xs font-normal text-[var(--muted-foreground)]">(JSON)</span></div></div>
            <div class="p-2 rounded bg-[var(--background)] border border-[var(--card-border)]"><div class="text-[var(--muted-foreground)]">Model Outputs</div><div class="font-bold text-sm text-[var(--foreground)] mt-0.5">__N_EV_MOD__ <span class="text-xs font-normal text-[var(--muted-foreground)]">(Model / JSON)</span></div></div>
          </div>
          <p class="text-[var(--muted-foreground)] text-xs leading-relaxed">All <span class="font-mono">__N_EV_STAT__</span> records carry 64-char SHA-256 digests across <span class="font-mono">__N_UNIQUE_FILES__</span> unique source files (<span class="font-mono">__N_BUNDLED_SHA__/__N_EV_STAT__</span> bundled in clean git checkout; <span class="font-mono">__N_EV_STAT__/__N_EV_STAT__</span> locally matched when all <span class="font-mono">__N_DATASETS__</span> resources are staged across <span class="font-mono">__DS_MB_2DP__ MB</span> / <span class="font-mono">__DS_MIB_2DP__ MiB</span>):</p>
          <ul class="space-y-1 text-[var(--muted-foreground)] text-xs leading-relaxed">
            <li><strong class="text-[var(--foreground)]">Tier A (__N_DS_TA__):</strong> <span class="font-mono">CC0/CC-BY</span> open/redistributable release + bundled reference maps.</li>
            <li><strong class="text-[var(--foreground)]">Tier B (__N_DS_TB__):</strong> Direct publisher/Zenodo/EuropePMC/PRIDE/GEO HTTPS fetch (zero re-hosting of <span class="font-mono">CC BY-NC</span> or <span class="font-mono">CC BY-NC-ND</span> files).</li>
            <li><strong class="text-[var(--foreground)]">Tier C (__N_DS_TC__):</strong> <span class="font-mono">SYNAPSE_AUTH_TOKEN</span> registered consortium access (cis-regulatory windows report 1-based GRCh38 coordinates only).</li>
          </ul>
        </div>
      </div>

      <details id="sandbox-drawer" class="bg-[var(--card)] border border-[var(--border)] border-l-4 border-l-[var(--warning)] rounded-lg px-4 py-3 text-xs">
        <summary class="cursor-pointer font-semibold text-[var(--foreground)] flex flex-wrap items-center justify-between gap-2 select-none">
          <span>Interactive Biophysical &amp; Trial-Power Models: Explore Channel Stoichiometry, Allostery &amp; Survival Power</span>
          <span class="px-2 py-0.5 rounded border border-[var(--warning)] text-[var(--warning)] font-mono text-xs">&#9671; How assumptions change the result</span>
        </summary>
        <div id="sandbox-body" class="pt-3 mt-2.5 border-t border-[var(--card-border)] grid grid-cols-1 lg:grid-cols-3 gap-3"></div>
      </details>
    </div>

    <div id="view-updates" role="tabpanel" aria-labelledby="tab-btn-updates" class="hidden space-y-3">
      <search id="upd-filter-bar" aria-label="Filter living research log" class="bg-[var(--card)] border border-[var(--border)] rounded-lg p-3 space-y-2">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <div class="flex flex-wrap items-center gap-1.5" role="group" aria-label="Filter updates by category">
            <span class="font-mono text-xs text-[var(--muted-foreground)] mr-0.5">Show:</span>
            <button type="button" data-upd-scope="ALL" class="px-2.5 py-1 rounded border font-mono text-xs cursor-pointer whitespace-nowrap">All (__N_UPD__)</button>
            <button type="button" data-upd-scope="PORTFOLIO_CHANGE" class="px-2.5 py-1 rounded border font-mono text-xs cursor-pointer whitespace-nowrap">&#9733; Portfolio Updates (__N_UPD_CHG__)</button>
            <button type="button" data-upd-scope="REGISTRY_GATE" class="px-2.5 py-1 rounded border font-mono text-xs cursor-pointer whitespace-nowrap">&#9672; Splice &amp; Data Updates (__N_UPD_REG__)</button>
            <button type="button" data-upd-scope="CONFIRMED_AUDIT" class="px-2.5 py-1 rounded border font-mono text-xs cursor-pointer whitespace-nowrap">&#9675; Evidence Reviews (__N_UPD_AUD__)</button>
          </div>
          <div class="flex items-center gap-2 ml-auto">
            <span id="upd-count" role="status" aria-live="polite" class="font-mono tabular-nums text-xs text-[var(--muted-foreground)]">__UPD_COUNT__</span>
            <button type="button" data-dl-reg="updates" class="px-2.5 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs text-[var(--link)] cursor-pointer whitespace-nowrap">&darr; Research Log (CSV)</button>
          </div>
        </div>
        <div class="flex flex-wrap items-center gap-2">
          <label for="upd-search" class="sr-only">Search living research log</label>
          <input id="upd-search" aria-label="Search living research log" type="search" autocorrect="off" autocapitalize="none" spellcheck="false" enterkeyhint="search" placeholder="Search gene, drug, trial NCT, PMID, or ID (e.g. SARM1, EALS-030)..." class="bg-[var(--background)] border border-[var(--border)] rounded px-2.5 py-1.5 text-xs flex-1 min-w-[200px] text-[var(--foreground)]" />
          <select id="upd-release" aria-label="Filter by release version" class="bg-[var(--background)] border border-[var(--border)] rounded px-2 py-1.5 text-xs text-[var(--foreground)] max-w-[220px]">
            <option value="ALL">Release: All (__N_UPD__)</option>
          </select>
          <select id="upd-cat" aria-label="Filter by update type" class="bg-[var(--background)] border border-[var(--border)] rounded px-2 py-1.5 text-xs text-[var(--foreground)] max-w-[220px]">
            <option value="ALL">Type: All</option>
            <option value="CLINICAL_TRIAL">Clinical Trial</option>
            <option value="LITERATURE_INGESTION">Literature / Cohort</option>
            <option value="MODEL_REVISION">Model / Re-Analysis</option>
          </select>
          <button type="button" data-reset-updates="1" class="px-2.5 py-1.5 rounded border border-[var(--border)] text-[var(--muted-foreground)] hover:text-[var(--foreground)] text-xs cursor-pointer">Reset</button>
        </div>
        <div class="text-xs text-[var(--muted-foreground)]">Research Log &middot; <span class="italic">Each entry preserves its original date and historical rank; clickable candidate links open the current rank and report.</span></div>
      </search>
      <div id="upd-split-pane" class="grid grid-cols-1 lg:grid-cols-12 gap-3 lg:items-start">
        <div class="lg:col-span-5 bg-[var(--card)] border border-[var(--border)] rounded-lg lg:sticky lg:top-3 lg:flex lg:flex-col lg:max-h-[calc(100vh-1.5rem)] overflow-hidden">
          <div id="upd-ret-slot" class="shrink-0"></div>
          <nav id="upd-list" aria-label="Living Research Log entries" class="max-h-[420px] lg:max-h-none lg:flex-1 lg:min-h-0 overflow-y-auto"></nav>
        </div>
        <div id="upd-detail" class="lg:col-span-7 bg-[var(--card)] border border-[var(--border)] rounded-lg overflow-hidden"></div>
      </div>
    </div>
    <span id="copy-live-status" class="sr-only" role="status" aria-live="polite"></span>
    </main>

    <section aria-label="Attribution, AI Methodology and Research Disclaimer" class="bg-[var(--card)] border border-[var(--border)] rounded-lg p-4 text-xs text-[var(--muted-foreground)] leading-relaxed">
      <div class="grid grid-cols-1 md:grid-cols-2 gap-3">
        <div class="space-y-1">
          <div class="font-mono font-semibold text-[var(--foreground)]">Author, Correspondence &amp; Open-Science Attribution</div>
          <p>Curated by <strong class="text-[var(--foreground)]">Ricardo Agoga</strong> &middot; Correspondence, inquiries &amp; error reporting: <a href="mailto:ricardo.agoga@proton.me" class="text-[var(--link)] underline decoration-dotted underline-offset-2 hover:decoration-solid font-mono">ricardo.agoga@proton.me</a> &middot; Repository: <a href="https://github.com/helloimra/ExploreALS" target="_blank" rel="noopener noreferrer" class="text-[var(--link)] underline decoration-dotted underline-offset-2 hover:decoration-solid font-mono whitespace-nowrap">github.com/helloimra/ExploreALS&nbsp;&nearr;</a> &middot; License: <strong class="text-[var(--foreground)]">PolyForm-Noncommercial-1.0.0</strong> (code) &middot; <strong class="text-[var(--foreground)]">CC BY-NC 4.0</strong> (curated registries, monographs &amp; docs; see LICENSE and LICENSE-DATA.md).</p>
          <p>Primary data &amp; tool attributions: Google DeepMind AlphaGenome (v1/v2 API &amp; Atlas AVI; non-commercial research use only; LICENSE-DATA.md Section 3), EMBL-EBI / Google DeepMind AlphaFold Kinome (CC BY-NC 4.0; raw payloads never re-hosted; LICENSE-DATA.md Section 4), Google DeepMind HAI-DEF (CellGemma/TxGemma), AlphaMissense (CC BY-NC 4.0), and AlphaFold 3 (non-commercial research use only, raw payloads never re-hosted; LICENSE-DATA.md Section 5), direct-fetch non-commercial datasets, preprints, and unspecified-license companion files (Zussa 2026 ZFHX3 CC BY-NC 4.0, Shibata 2026 SETD5 CC BY-NC-ND 4.0, non-commercial preprints, and Takeuchi Figshare DOI:10.6084/m9.figshare.29628653.v1, never re-hosted; LICENSE-DATA.md Section 6), NIH GTEx (v8 / v10), Open Targets (v4), gnomAD (v4.1 / v4.1.1), GenCC/ClinGen, ClinVar, Ensembl/GENCODE (v46), ChEMBL (v34), UniProt, RCSB PDB, and ClinicalTrials.gov.</p>
        </div>
        <div class="space-y-1">
          <div class="font-mono font-semibold text-[var(--warning)]">Preclinical Research Notice &amp; AI-Assisted Workflow Disclosure</div>
          <p><strong class="text-[var(--foreground)]">Not Medical Advice:</strong> ExploreALS is an independent preclinical and translational research resource intended solely for scientific hypothesis generation. Nothing herein constitutes medical advice, clinical trial recruitment, or a treatment recommendation; individuals with ALS and caregivers should always consult their neurologist or ALS care team before starting, stopping, or modifying any therapy.</p>
          <p class="prose-body"><strong class="text-[var(--foreground)]">AI-Assisted Methodology:</strong> Curated via human-directed AI synthesis workflows paired with deterministic Python statistical pipelines across __N_DATASETS__ SHA-256-locked human ALS and preclinical resources (__N_DS_TA__ open, __N_DS_TB__ publisher, __N_DS_TC__ Synapse; zero new wet-lab data). Quantitative contrasts and primary accessions (PubMed, Europe PMC, ClinicalTrials.gov) are programmatically verified and separated from modeled biophysical estimates, though synthesis prose may contain residual errors; verify linked primary sources before experimental use.</p>
        </div>
      </div>
    </section>
  </div>
"""

def render_explorer_html_shell(
    port_rows: list[dict[str, str]],
    sha_stamp: str,
    n_updates: int,
    cis_rows: list[dict[str, str]] | None = None,
    n_datasets: int = 46,
    n_pipelines: int = 65,
    n_runs: int | None = None,
    sub_rows: list[dict[str, str]] | None = None,
    ovl_rows: list[dict[str, str]] | None = None,
    stat_rows: list[dict[str, str]] | None = None,
    ds_rows: list[dict[str, str]] | None = None,
    n_trials: int = 192,
    trials_rows: list[dict[str, str]] | None = None,
    intl_trials: list[dict] | None = None,
) -> tuple[str, str]:
    """Interpolate live ranks, tier counts, cis-window counts, and Home Monograph pills from canonical registries."""
    from _living_updates_display import UPDATES_DISPLAY
    from _phase4_helpers import (
        EVIDENCE_BASIS_ORDER,
        TIER_ORDER,
        resolve_whitespace_tier,
        whitespace_novelty_sort_key,
    )
    from _public_taxonomy import EVIDENCE_COHORT_BY_EALS, MONOGRAPH_SHORT_LABELS, resolve_cis_mechanism
    from carbon_als.accessions import PRIMARY_SYMBOL_AND_ALIASES

    n_upd_chg = sum(1 for v in UPDATES_DISPLAY.values() if v["sc"] == "PORTFOLIO_CHANGE")
    n_upd_reg = sum(1 for v in UPDATES_DISPLAY.values() if v["sc"] == "REGISTRY_GATE")
    n_upd_aud = sum(1 for v in UPDATES_DISPLAY.values() if v["sc"] == "CONFIRMED_AUDIT")
    assert n_upd_chg + n_upd_reg + n_upd_aud == n_updates, (
        f"UPDATES_DISPLAY scope total ({n_upd_chg}+{n_upd_reg}+{n_upd_aud}) != n_updates ({n_updates})"
    )

    ordered = sorted(port_rows, key=lambda r: int(r["unified_rank"]))
    rk_by_acc = {r["accession_id"]: r["unified_rank"] for r in ordered}
    n_port = len(ordered)
    cis_list = cis_rows or []
    n_cis = len(cis_list) if cis_list else 35
    n_runs_val = n_runs if n_runs is not None else max(0, n_pipelines - 8)
    n_sub = len(sub_rows) if sub_rows is not None else 18
    n_ovl = len(ovl_rows) if ovl_rows is not None else 14
    n_ev_stat = len(stat_rows) if stat_rows else 212
    n_ev_ds = sum(1 for s in stat_rows if s.get("anchor_type") == "STAGED_DATASET") if stat_rows else 141
    n_ev_api = sum(1 for s in stat_rows if s.get("anchor_type") == "CACHED_API_SNAPSHOT") if stat_rows else 57
    n_ev_mod = sum(1 for s in stat_rows if s.get("anchor_type") == "DETERMINISTIC_MODEL_OUTPUT") if stat_rows else 14
    n_unique_files = len({s.get("anchor_relpath", "") for s in stat_rows if s.get("anchor_relpath")}) if stat_rows else 51
    n_bundled_sha = n_ev_api + n_ev_mod
    n_ds_actual = len(ds_rows) if ds_rows else n_datasets
    n_ds_ta = sum(1 for d in ds_rows if d.get("redistribution_tier") == "TIER_A_OPEN_REDISTRIBUTABLE") if ds_rows else 36
    n_ds_tb = sum(1 for d in ds_rows if d.get("redistribution_tier") == "TIER_B_PUBLISHER_HTTPS_FETCH") if ds_rows else 21
    n_ds_tc = sum(1 for d in ds_rows if d.get("redistribution_tier") == "TIER_C_DUA_OR_BASELINE") if ds_rows else 2
    n_ext_ds = max(0, n_ds_actual - 2)
    total_ds_bytes = sum(int(d["size_bytes"]) for d in ds_rows) if ds_rows else 682_730_000
    ds_mb_1dp = f"{total_ds_bytes / 1e6:.1f}"
    ds_mb_2dp = f"{total_ds_bytes / 1e6:.2f}"
    ds_mib_2dp = f"{total_ds_bytes / (1024 * 1024):.2f}"
    orig_counts: dict[str, int] = {}
    ws_counts: dict[str, int] = {}
    for r in ordered:
        ok = EVIDENCE_COHORT_BY_EALS.get(r["accession_id"], "")
        orig_counts[ok] = orig_counts.get(ok, 0) + 1
        wk = resolve_whitespace_tier(r)
        ws_counts[wk] = ws_counts.get(wk, 0) + 1
    n_cis_pass = sum(1 for c in cis_list if c["offtarget_safety_status"] == "PASS_CLEAN_GE2MM")
    n_cis_caut = sum(1 for c in cis_list if c["offtarget_safety_status"] == "CAUTION_1MM_OR_WOBBLE_NONCONSTRAINED")
    n_cis_warn = sum(1 for c in cis_list if c["offtarget_safety_status"] == "WARN_1MM_OR_WOBBLE_CONSTRAINED_NEURONAL")
    n_cis_fail = sum(1 for c in cis_list if c["offtarget_safety_status"] == "FAIL_EXACT_0MM_OFFTARGET")
    n_cis_leads = sum(1 for c in cis_list if c["is_promoted_lead"] == "True")
    cis_mechs = [resolve_cis_mechanism(c["gene_symbol"], c["cis_mechanism_or_mode"]) for c in cis_list]
    n_cis_skip = sum(1 for m in cis_mechs if m == "CRYPTIC_EXON_SKIP")
    n_cis_ale = sum(1 for m in cis_mechs if m == "CRYPTIC_ALE_PAS_BLOCK")
    n_cis_incl = sum(1 for m in cis_mechs if m == "CONSTITUTIVE_EXON_INCLUSION")
    n_cis_3ext = sum(1 for m in cis_mechs if m == "DISTAL_3UTR_EXTENSION")
    t1_rows = [r for r in ordered if r["scientific_actionability_tier"] == "TIER_1_ACTIONABLE_NOW"]
    t2_rows = [r for r in ordered if r["scientific_actionability_tier"] == "TIER_2_FOCUSED_GATE_FIRST"]
    t3_rows = [r for r in ordered if r["scientific_actionability_tier"] == "TIER_3_EXPLORATORY_DISCOVERY"]
    t4_rows = [r for r in ordered if r["scientific_actionability_tier"] == "TIER_4_PARKED_INSUFFICIENT_EVIDENCE"]
    n_bench_only = sum(1 for r in ordered if r["scientific_actionability_tier"] == "BIOMARKER_BENCHMARK_ONLY")
    n_proto_only = sum(1 for r in ordered if r["scientific_actionability_tier"] == "COMPANION_PROTOCOL_ONLY")
    biocal = n_bench_only + n_proto_only
    n_core = sum(1 for r in ordered if r["decision"] == "KEEP_CORE")
    core_rows = [r for r in ordered if r["decision"] == "KEEP_CORE"]
    n_core_sso = sum(1 for r in core_rows if "SSO" in r.get("primary_modality_specific", "").upper() or "ASO" in r.get("primary_modality_specific", "").upper())
    n_core_other = len(core_rows) - n_core_sso
    core_mod_sub = (
        f"{n_core_sso} Intrathecal SSO"
        if n_core_other == 0
        else f"{n_core_other} Oral + {n_core_sso} Intrathecal SSO"
    )
    n_expl = sum(1 for r in ordered if r["decision"] == "KEEP_EXPLORATORY_UNPROVEN")
    n_bench = sum(1 for r in ordered if r["decision"] == "RECLASSIFY_BENCHMARK_OR_BIOMARKER")
    n_bench_est = sum(1 for r in ordered if r["decision"] == "RECLASSIFY_BENCHMARK_OR_BIOMARKER" and r["epistemic_state"] == "ESTABLISHED_BENCHMARK")
    n_bench_cand = sum(1 for r in ordered if r["decision"] == "RECLASSIFY_BENCHMARK_OR_BIOMARKER" and r["epistemic_state"] == "CANDIDATE_BIOMARKER")
    n_drop = sum(1 for r in ordered if r["decision"] == "DROP")
    n_drop_clin = sum(1 for r in ordered if r["decision"] == "DROP" and r["epistemic_state"] == "FALSIFIED_CLINICAL")
    n_drop_pk = sum(1 for r in ordered if r["decision"] == "DROP" and r["epistemic_state"] == "FALSIFIED_PK_SAFETY")
    n_drop_dep = sum(1 for r in ordered if r["decision"] == "DROP" and r["epistemic_state"] == "DEPRIORITIZED_TESTED_REGIMEN")
    n_drop_art = sum(1 for r in ordered if r["decision"] == "DROP" and r["epistemic_state"] == "ARTIFACT_CONFOUNDED")
    drop_parts_kpi = [f"{n_drop_clin} Trial", f"{n_drop_pk} PK/Tox"]
    if n_drop_dep > 0:
        drop_parts_kpi.append(f"{n_drop_dep} Deprioritized")
    if n_drop_art > 0:
        drop_parts_kpi.append(f"{n_drop_art} Confounded")
    drop_kpi_sub = "(" + " &middot; ".join(drop_parts_kpi) + ")"
    n_t1, n_t2, n_t12 = len(t1_rows), len(t2_rows), len(t1_rows) + len(t2_rows)

    t12_rows = [*t1_rows, *t2_rows]
    t3_deep = [r for r in t3_rows if r["accession_id"] in {"EALS-034", "EALS-037", "EALS-007"}]
    pills: list[str] = []
    for r in t12_rows:
        aid = r["accession_id"]
        lbl = MONOGRAPH_SHORT_LABELS.get(aid, r["gene_or_drug"].split()[0])
        pills.append(
            f'                <button type="button" data-open-dossier="{aid}" '
            f'class="px-1.5 py-0.5 rounded border border-[var(--border)] hover:border-[var(--primary)] '
            f'font-mono text-xs text-[var(--link)] cursor-pointer">#{r["unified_rank"]} {lbl} &middot; {aid}</button>'
        )
    for r in t3_deep:
        aid = r["accession_id"]
        lbl = MONOGRAPH_SHORT_LABELS.get(aid, r["gene_or_drug"].split()[0])
        pills.append(
            f'                <button type="button" data-open-dossier="{aid}" title="Tier 3 Deep-Dive Monograph (Row #{r["unified_rank"]})" '
            f'class="px-1.5 py-0.5 rounded border border-dashed border-[var(--border)] hover:border-[var(--primary)] '
            f'font-mono text-xs text-[var(--link)] cursor-pointer">T3 &middot; {lbl} &middot; {aid}</button>'
        )
    home_hdr = (
        f"Tier 2 Validation Leads ({n_t2}) &amp; Tier 3 Deep-Dive Monographs ({len(t3_deep)})"
        if n_t1 == 0
        else f"Tier 1+2 Validation Leads ({n_t12}) &amp; Tier 3 Deep-Dive Monographs ({len(t3_deep)})"
    )
    ws_open_gen_rows = sorted(
        [
            {**r, "whitespace_tier": resolve_whitespace_tier(r)}
            for r in ordered
            if TIER_ORDER[r["scientific_actionability_tier"]] <= 3
            and resolve_whitespace_tier(r) == "OPEN_WHITESPACE"
            and EVIDENCE_BASIS_ORDER.get(r["primary_evidence_basis"], 99) == 1
        ],
        key=whitespace_novelty_sort_key,
    )
    ws_open_pills: list[str] = []
    for r in ws_open_gen_rows:
        aid = r["accession_id"]
        pid = r["portfolio_id"]
        lbl = PRIMARY_SYMBOL_AND_ALIASES.get(pid, (r["gene_or_drug"].split()[0], []))[0]
        ws_open_pills.append(
            f'                <button type="button" data-open-dossier="{aid}" '
            f'title="Tier 3 Exploratory Open Whitespace (0 clinical trials / 0 disclosed IP; human genetics + CNS pathology)" '
            f'class="px-1.5 py-0.5 rounded border border-dashed border-[var(--border)] hover:border-[var(--primary)] '
            f'font-mono text-xs text-[var(--link)] cursor-pointer">T3 &middot; {lbl} &middot; {aid}</button>'
        )
    tr_list = trials_rows or []
    intl_list = intl_trials or []
    tr_active_st = {"RECRUITING", "NOT_YET_RECRUITING", "ACTIVE_NOT_RECRUITING", "ENROLLING_BY_INVITATION", "AVAILABLE"}
    n_trials_actual = len(tr_list) if tr_list else n_trials
    n_trials_intl = len(intl_list)
    n_trials_all = n_trials_actual + n_trials_intl
    ct_nct_set = {str(t.get("nct_id", "")).strip() for t in tr_list if t.get("nct_id")}
    n_trials_dups = sum(1 for t in intl_list if str(t.get("cross", "")).strip() in ct_nct_set)
    n_trials_unique = max(0, n_trials_all - n_trials_dups)
    combined_tr = [
        {"ind": t.get("indication_scope", ""), "st": t.get("overall_status", ""), "eals": t.get("affected_eals_ids", ""), "res": t.get("has_results", ""), "role": t.get("trial_role", "")}
        for t in tr_list
    ] + [
        {"ind": t.get("ind", ""), "st": t.get("st", ""), "eals": t.get("eals", ""), "res": t.get("res", ""), "role": t.get("role", "")}
        for t in intl_list
    ]
    n_tr_als = sum(1 for t in combined_tr if t["ind"] == "ALS_CLINICAL")
    n_tr_hv = sum(1 for t in combined_tr if t["ind"] == "HEALTHY_VOLUNTEER_PK_PD")
    n_tr_mix = sum(1 for t in combined_tr if t["ind"] == "MIXED_NEURODEGENERATION_INCLUDES_ALS")
    n_tr_nonals = sum(1 for t in combined_tr if t["ind"] == "NON_ALS_MECHANISM_OR_SAFETY_COMPARATOR")
    n_tr_other = max(0, n_trials_all - n_tr_als)
    n_tr_act = sum(1 for t in combined_tr if t["st"] in tr_active_st)
    n_tr_link = sum(1 for t in combined_tr if t["eals"] and t["eals"] != "NONE")
    n_tr_res = sum(1 for t in combined_tr if t["res"] == "true")
    n_tr_rd = sum(1 for t in combined_tr if t["role"] == "ACTIVE_PORTFOLIO_READOUT")
    n_tr_fut = sum(1 for t in combined_tr if t["role"] == "SAFETY_OR_FUTILITY_BENCHMARK")
    subs = {
        "<!-- __SHA12_STAMP__ -->": f"<!-- {sha_stamp} -->",
        "__UPD_COUNT__": f"{n_updates} / {n_updates}",
        "__N_UPD__": str(n_updates),
        "__N_UPD_CHG__": str(n_upd_chg),
        "__N_UPD_REG__": str(n_upd_reg),
        "__N_UPD_AUD__": str(n_upd_aud),
        "__N_TRIALS__": str(n_trials_actual),
        "__N_TRIALS_INTL__": str(n_trials_intl),
        "__N_TRIALS_ALL__": str(n_trials_all),
        "__N_TRIALS_UNIQUE__": str(n_trials_unique),
        "__N_TRIALS_ALS__": str(n_tr_als),
        "__N_TRIALS_OTHER__": str(n_tr_other),
        "__N_TRIALS_HV__": str(n_tr_hv),
        "__N_TRIALS_MIX__": str(n_tr_mix),
        "__N_TRIALS_NONALS__": str(n_tr_nonals),
        "__N_TRIALS_ACT__": str(n_tr_act),
        "__N_TRIALS_LINK__": str(n_tr_link),
        "__N_TRIALS_RES__": str(n_tr_res),
        "__N_TRIALS_RD__": str(n_tr_rd),
        "__N_TRIALS_FUT__": str(n_tr_fut),
        "__N_PORT__": str(n_port),
        "__N_NON_DROP__": str(n_port - n_drop),
        "__N_SUB__": str(n_sub),
        "__N_OVERLAP__": str(n_ovl),
        "__N_EV_STAT__": str(n_ev_stat),
        "__N_EV_DS__": str(n_ev_ds),
        "__N_EV_API__": str(n_ev_api),
        "__N_EV_MOD__": str(n_ev_mod),
        "__N_UNIQUE_FILES__": str(n_unique_files),
        "__N_BUNDLED_SHA__": str(n_bundled_sha),
        "__N_MONO__": str(len(pills)),
        "__N_TRIAGE__": str(n_port - len(pills)),
        "__N_DATASETS__": str(n_ds_actual),
        "__N_DS_TA__": str(n_ds_ta),
        "__N_DS_TB__": str(n_ds_tb),
        "__N_DS_TC__": str(n_ds_tc),
        "__N_EXT_DATASETS__": str(n_ext_ds),
        "__DS_MB_1DP__": ds_mb_1dp,
        "__DS_MB_2DP__": ds_mb_2dp,
        "__DS_MIB_2DP__": ds_mib_2dp,
        "__N_RUNS__": str(n_runs_val),
        "__N_PIPELINES__": str(n_pipelines),
        "__N_T1__": str(n_t1),
        "__N_T2__": str(n_t2),
        "__N_T12__": str(n_t12),
        "__N_T3__": str(len(t3_rows)),
        "__N_T4__": str(len(t4_rows)),
        "__N_BIOCAL__": str(biocal),
        "__N_BENCH_ONLY__": str(n_bench_only),
        "__N_PROTO_ONLY__": str(n_proto_only),
        "__N_ORIG_GEN__": str(orig_counts.get("GENETICS_MENDELIAN_GWAS", 0)),
        "__N_ORIG_TDP__": str(orig_counts.get("TDP43_SPLICING_APA", 0)),
        "__N_ORIG_CNS__": str(orig_counts.get("CNS_TISSUE_OMICS", 0)),
        "__N_ORIG_CSF__": str(orig_counts.get("CSF_AND_PHYSIOLOGY", 0)),
        "__N_ORIG_CLIN__": str(orig_counts.get("CLINICAL_TRIALS_SUBGROUPS", 0)),
        "__N_ORIG_IPSC__": str(orig_counts.get("IPSC_PHENOTYPIC_SCREEN", 0)),
        "__N_WS_OPEN__": str(ws_counts.get("OPEN_WHITESPACE", 0)),
        "__N_WS_PRE__": str(ws_counts.get("PRECLINICAL_IP_OR_NON_ALS_PRECEDENT", 0)),
        "__N_WS_MOD__": str(ws_counts.get("NEW_MODALITY_ON_CLINICAL_TARGET", 0)),
        "__N_WS_CLIN__": str(ws_counts.get("ACTIVE_CLINICAL_OR_REPURPOSED", 0)),
        "__N_WS_NON__": str(ws_counts.get("NON_THERAPEUTIC_OR_EXCLUDED", 0)),
        "__N_CORE__": str(n_core),
        "__CORE_MOD_SUB__": core_mod_sub,
        "__T1_DISABLED__": " disabled" if n_t1 == 0 else "",
        "__DROP_ART_DISABLED__": " disabled" if n_drop_art == 0 else "",
        "__N_EXPL__": str(n_expl),
        "__N_BENCH__": str(n_bench),
        "__N_BENCH_EST__": str(n_bench_est),
        "__N_BENCH_CAND__": str(n_bench_cand),
        "__N_DROP__": str(n_drop),
        "__N_DROP_CLIN__": str(n_drop_clin),
        "__N_DROP_PK__": str(n_drop_pk),
        "__N_DROP_DEP__": str(n_drop_dep),
        "__N_DROP_ART__": str(n_drop_art),
        "__DROP_KPI_SUB__": drop_kpi_sub,
        "__N_CIS__": str(n_cis),
        "__N_CIS_PASS__": str(n_cis_pass),
        "__N_CIS_CAUT__": str(n_cis_caut),
        "__N_CIS_WARN__": str(n_cis_warn),
        "__N_CIS_FAIL__": str(n_cis_fail),
        "__N_CIS_LEADS__": str(n_cis_leads),
        "__N_CIS_SKIP__": str(n_cis_skip),
        "__N_CIS_ALE__": str(n_cis_ale),
        "__N_CIS_INCL__": str(n_cis_incl),
        "__N_CIS_3EXT__": str(n_cis_3ext),
        "__TIER12_KPI_LABEL__": "Tier 2 Validation Leads" if n_t1 == 0 else "Tier 1 + Tier 2 Leads",
        "__TIER12_OPT_LABEL__": f"Tier 2 Leads ({n_t1} T1 + {n_t2} T2)" if n_t1 == 0 else f"Tier 1 + Tier 2 Leads ({n_t12})",
        "__HOME_MONO_HEADER__": home_hdr,
        "__HOME_MONO_PILLS__": "\n".join(pills),
        "__N_WS_OPEN_GEN__": str(len(ws_open_gen_rows)),
        "__HOME_WS_OPEN_PILLS__": "\n".join(ws_open_pills),
        "__RK_KCNQ2__": rk_by_acc["EALS-006"],
        "__MOBILE_PREV_ID__": ordered[-1]["accession_id"],
        "__MOBILE_NEXT_ID__": ordered[1]["accession_id"],
    }
    head_out, tabs_out = HTML_HEAD_AND_BODY, HTML_TABS_AND_SCRIPT
    for k, v in subs.items():
        head_out = head_out.replace(k, v)
        tabs_out = tabs_out.replace(k, v)
    return head_out, tabs_out
