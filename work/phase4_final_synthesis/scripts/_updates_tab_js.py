"""Client-side Home Release Digest & Tab 6 (6. Research Log) Master-Detail Workbench JS."""
from __future__ import annotations

UPDATES_TAB_JS = r"""
let homeDigestFilter = 'ALL';
let activeUpdScope = 'ALL';
let activeUpdRel = 'ALL';
let selectedUpdId = (typeof DATA_UPDATES !== 'undefined' && DATA_UPDATES.length) ? DATA_UPDATES[0].id : '';
let updReturnDossier = '';
let updReturnTab = '';
let updSubMode = 'auto';
let lastDetailUpdId = '';
let lastDetailUpdQuery = '';
const expandedUpdReleases = {};
function initDefaultExpandedReleases(){
  Object.keys(expandedUpdReleases).forEach(k => delete expandedUpdReleases[k]);
  if(typeof DATA_RELEASE_META !== 'undefined' && DATA_RELEASE_META.length){
    DATA_RELEASE_META.slice(0, 2).forEach(r => { expandedUpdReleases[r.tag] = true; });
  } else {
    expandedUpdReleases['v2.11.0'] = true;
    expandedUpdReleases['v2.10.5'] = true;
  }
}
initDefaultExpandedReleases();

function updScopeBadge(sc, compact=false){
  if(sc === 'PORTFOLIO_CHANGE'){
    return `<span class="px-1.5 py-0.5 rounded border border-[var(--primary)] bg-[var(--card)] text-[var(--primary)] font-mono font-semibold text-xs whitespace-nowrap" title="Adds a candidate, shifts a priority tier, or revises a candidate's scope">&#9733; ${compact ? 'Portfolio' : 'Portfolio Update'}</span>`;
  }
  if(sc === 'REGISTRY_GATE'){
    return `<span class="px-1.5 py-0.5 rounded border border-[var(--muted-foreground)] bg-[var(--card)] text-[var(--foreground)] font-mono font-semibold text-xs whitespace-nowrap" title="Updates ASO splice-target windows, off-target safety rules, or record corrections">&#9672; ${compact ? 'Splice/Data' : 'Splice &amp; Data Update'}</span>`;
  }
  return `<span class="px-1.5 py-0.5 rounded border border-[var(--border)] bg-[var(--card)] text-[var(--muted-foreground)] font-mono text-xs whitespace-nowrap" title="New studies or trials reviewed; all candidate verdicts unchanged">&#9675; ${compact ? 'Review' : 'Evidence Review &middot; Verdicts Held'}</span>`;
}
function humanizeUpdateProse(raw){
  return String(raw || '')
    .replace(/\bMOESM(\d+)\b/g, (_m, n) => 'Suppl. Data ' + n)
    .replace(/\bTRL_5\b/g, 'Human PK/PD Stage')
    .replace(/\bTRL_(\d)\b/g, (_m, n) => 'Stage ' + n)
    .replace(/\boutside the 28 frozen Tab 3 catalog windows\b/gi, 'outside the 28 existing Splice Windows')
    .replace(/\bTab\s*3\b/g, 'Splice Windows')
    .replace(/\bPass[- ]Clean\b/g, 'Clean')
    .replace(/\bWarn\/Fail\b/g, 'flagged off-target')
    .replace(/\bnon-flagship\b/gi, 'triage-dossier')
    .replace(/\bFlagship Monographs\b/g, 'Full Monographs')
    .replace(/\bFlagship Monograph\b/g, 'Full Monograph')
    .replace(/\bflagship monographs\b/g, 'full monographs')
    .replace(/\bTier 1\+2 flagships\b/g, 'Tier 1+2 monographs')
    .replace(/\bFlagship Tier-1 & Tier-2 Programs\b/g, 'Top Monograph Programs')
    .replace(/\bFlagship Precision\b/g, 'Top 8 Monographs')
    .replace(/\bexecutable flagship assertions\b/gi, 'automated verification checks')
    .replace(/\bflagship assertions\b/gi, 'automated verification checks')
    .replace(/\bReplication Workbench\b/g, 'Replication view')
    .replace(/\bWorkbench Display\b/g, 'Replication Display')
    .replace(/\bWorkbench Remediation\b/g, 'Replication Sync')
    .replace(/\bdedicated living-evidence registries\b/gi, 'updated candidate tables')
    .replace(/\bliving-evidence registries\b/gi, 'updated candidate tables')
    .replace(/\bInitial living-evidence evaluation\b/gi, 'Initial evaluation')
    .replace(/\bportfolio tier or decision triggers flipped\b/gi, 'candidate verdicts or tiers changed')
    .replace(/\bmonitored portfolio trial triggers\b/gi, 'monitored clinical trials')
    .replace(/\bactive portfolio triggers\b/gi, 'monitored clinical trials')
    .replace(/\bTier 1 promotion triggers\b/gi, 'Tier 1-gating trials')
    .replace(/\bportfolio anchors\b/gi, 'candidate records')
    .replace(/\bcorrected across all active surfaces \(while preserving frozen historical archive tables untouched\)/gi, 'corrected across active candidate reports (historical archive tables unchanged)')
    .replace(/\bactive (EALS-\d{3}) surfaces\b/g, (_m, cid) => 'active ' + cid + ' reports')
    .replace(/\bactive surfaces\b/gi, 'active reports')
    .replace(/\bzero rank or frozen-ledger edits\b/gi, 'zero rank or historical-record edits')
    .replace(/\bfrozen-ledger\b/gi, 'historical-record')
    .replace(/\bfrozen-CSV\b/gi, 'historical-archive table')
    .replace(/\bfrozen catalog caution rule\b/gi, 'existing splice-window caution rule')
    .replace(/\bfrozen registries\b/gi, 'existing tables')
    .replace(/\bhistorical registries\b/gi, 'historical tables')
    .replace(/\ball 18 registries\b/gi, 'all 18 data tables')
    .replace(/\b(?:splice[- ])?window registry\b/gi, 'splice-window catalog')
    .replace(/\b0 new portfolio rows\b/gi, '0 new portfolio candidates')
    .replace(/\bportfolio rows\b/gi, 'portfolio candidates')
    .replace(/\bsplits benchmark pills into\b/gi, 'splits benchmark labels into')
    .replace(/\s+and SVG geometry\b/g, '')
    .replace(/\bTier 4 unparkings\b/gi, 'Tier 4 reactivations')
    .replace(/\bun-parking from Tier 4 to Tier 3\b/gi, 'advancing from Tier 4 to Tier 3')
    .replace(/\bremain live at unchanged URLs\b/gi, 'remain live at unchanged links')
    .replace(/\bmaps multi-component contrast rows to explicit detail views\b/gi, 'maps multi-component statistical contrasts to explicit detail views')
    .replace(/\bwithout pivotal RCT rows\b/gi, 'without pivotal RCT entries')
    .replace(/\bcoarse modeled-Kpuu priors\b/gi, 'modeled brain-penetration (Kp,uu) estimates')
    .replace(/\bin d_lock=6\.5 carriers\b/g, 'in allosteric-latch GoF carriers (modeled 6.5x latch penalty)')
    .replace(/\bx-anc lead\b/gi, 'cross-ancestry lead')
    .replace(/\bN=20v20\b/g, 'N=20 vs 20')
    .replace(/\bappended as window #29\b/gi, 'added to the 29-window catalog')
    .replace(/\bAppends 2 new KCNQ2 windows\b/g, 'Adds 2 new KCNQ2 windows')
    .replace(/\bTPSA physics\b/g, 'TPSA polarity limits')
    .replace(/\bplatform physics\b/gi, 'assay-platform differences')
    .replace(/\bWelch t-test \(\)/g, 'Welch t-test')
    .replace(/Ruf L2\/3 excitatory neurons \[L2\/3 excitatory neurons \(LINC00507\+ subtype\)\]/g, 'Ruf L2/3 excitatory neurons (LINC00507+ subtype)')
    .replace(/\bPre-Docking Triage\b/gi, 'Small-Molecule Triage')
    .replace(/\bPre-Docking\b/gi, 'Pre-Screening');
}
function updCatChip(cat){
  if(cat === 'CLINICAL_TRIAL') return '<span class="upd-entry-meta font-mono text-xs text-[var(--muted-foreground)] whitespace-nowrap">Clinical Trial</span>';
  if(cat === 'LITERATURE_INGESTION') return '<span class="upd-entry-meta font-mono text-xs text-[var(--muted-foreground)] whitespace-nowrap">Literature / Cohort</span>';
  return '<span class="upd-entry-meta font-mono text-xs text-[var(--muted-foreground)] whitespace-nowrap">Model / Re-Analysis</span>';
}
function updShortCandLabel(aid){
  if(aid === 'PORTFOLIO_WIDE') return `All ${DATA_PORT.length}`;
  if(aid.includes('.')){
    const sn = (typeof DATA_SUB !== 'undefined') ? DATA_SUB.find(x => x.id === aid) : null;
    return sn ? `${sn.gene} (${aid})` : aid;
  }
  const cp = DATA_PORT.find(x => x.id === aid);
  if(!cp) return aid;
  const nm = cp.sym || cp.name.replace(/^(?:Low-Dose|Ultrahigh-Dose|Stage-Gated)\s+/i, '').split(/[\s(/]/)[0];
  return `#${cp.rk} ${nm} · ${aid}`;
}
function updShortSymOnly(aid){
  if(aid === 'PORTFOLIO_WIDE') return `All ${DATA_PORT.length}`;
  if(aid.includes('.')){
    const sn = (typeof DATA_SUB !== 'undefined') ? DATA_SUB.find(x => x.id === aid) : null;
    return sn ? sn.gene : aid;
  }
  const cp = DATA_PORT.find(x => x.id === aid);
  if(!cp) return aid;
  return cp.sym || cp.name.replace(/^(?:Low-Dose|Ultrahigh-Dose|Stage-Gated)\s+/i, '').split(/[\s(/]/)[0];
}
function clearClosedReleaseOverrides(){
  Object.keys(expandedUpdReleases).forEach(k => { if(expandedUpdReleases[k] === false) delete expandedUpdReleases[k]; });
}
const UPD_BIO_PREFIX_EXTRAS = {
  STMN2: ['tSTMN2', 'QRL-201', 'BIIB147'], UNC13A: ['TRCN-1023'], KCNQ2: ['QRL-101'],
  'TDP-43': ['pTDP-43'], TARDBP: ['TDP-43', 'pTDP-43'],
  IL1RL1: ['sST2', 'ST2L'], NEFH: ['pNfH'], NEFL: ['NfL'],
  SARM1: ['cADPR', 'SIR2501', 'NB-4746', 'LY3873862'],
  ALDESLEUKIN: ['IL-2', 'ld-IL-2', 'COYA 302'], 'IL-2': ['ld-IL-2', 'Aldesleukin', 'COYA 302'],
  CENSAVUDINE: ['TPN-101'], NADSYN1: ['NAD+'], NAMPT: ['NAD+'],
  CFAP410: ['C21orf2', 'NEK1', 'FBXO3'], C21ORF2: ['CFAP410', 'NEK1'],
  KCNMA1: ['BK', 'Slo1', 'KER-0193', 'PNKD3'],
  ACTL6B: ['BAF53b', 'nBAF', 'ACTL6A', 'DEE76', 'IDDCA'],
  INSR: ['INSR-A', 'INSR-B', 'IGF1R', 'IGF-2'],
};
function getQueryHighlightTerms(q){
  const raw = String(q || '').trim();
  if(!raw || raw.length < 2) return [];
  const terms = new Set([raw]);
  const humQ = humanizeUpdateProse(raw).trim();
  if(humQ && humQ.toLowerCase() !== raw.toLowerCase()) terms.add(humQ);
  if(/\s/.test(raw)){
    raw.split(/\s+/).forEach(w => {
      if(w.length >= 3 || (w.length === 2 && !/^(?:in|of|to|on|at|by|as|is|or|an|no|vs|if|it|be|we|do|so|up)$/i.test(w))) terms.add(w);
    });
  }
  const addExtras = tok => {
    const ext = UPD_BIO_PREFIX_EXTRAS[String(tok || '').toUpperCase()];
    if(ext) ext.forEach(x => terms.add(x));
  };
  addExtras(raw);
  const res = (typeof resolveCandidateId === 'function') ? resolveCandidateId(raw) : null;
  if(res && res.id){
    terms.add(res.id);
    const cp = DATA_PORT.find(x => x.id === res.id);
    if(cp){
      if(cp.sym){
        if(cp.sym.length >= 2) terms.add(cp.sym);
        cp.sym.split(/[()/,]+/).map(s => s.trim()).forEach(tok => {
          if(tok.length >= 3 && !/^(?:Low-Dose|Ultrahigh-Dose|Stage-Gated|Oral|High-Dose|Anti|Axis|Panel|Complex)$/i.test(tok)){
            terms.add(tok);
            addExtras(tok);
          }
        });
      }
      const firstW = cp.name.replace(/^(?:Low-Dose|Ultrahigh-Dose|Stage-Gated)\s+/i, '').split(/[\s(/]/)[0];
      if(firstW && firstW.length >= 3){ terms.add(firstW); addExtras(firstW); }
    }
  }
  return Array.from(terms).filter(t => t.length >= 2).sort((a, b) => b.length - a.length);
}
function buildTermRegex(terms, globalFlag=true){
  if(!terms || !terms.length) return null;
  const parts = terms.map(t => {
    const escT = t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    const pre = /^[A-Za-z0-9_]/.test(t) ? '\\b' : '(?<!\\w)';
    const suf = (t.length <= 3 && /[A-Za-z0-9_]$/.test(t)) ? '\\b' : '';
    return pre + escT + suf;
  });
  return new RegExp('(?:' + parts.join('|') + ')', globalFlag ? 'gi' : 'i');
}
function highlightHtmlTerms(html, terms){
  const rx = buildTermRegex(terms, true);
  if(!html || !rx) return html;
  return String(html).split(/(<[^>]+>|&[a-z0-9#]+;)/gi).map(seg => {
    if(!seg || seg[0] === '<' || seg[0] === '&') return seg;
    return seg.replace(rx, m => '<mark class="upd-hit">' + m + '</mark>');
  }).join('');
}
function parseUpdateSubFindings(rawPost, svArr){
  const b = String(rawPost || '').trim();
  if(!b) return {intro: '', items: []};
  let intro = '';
  let body = b;
  if(/^\(1\)\s/.test(b) && b.includes('(2) ')){
    body = b;
  } else {
    const dp0 = topDepths(b);
    let enumSplit = -1;
    for(let i = 10; i < b.length - 20; i++){
      if((b[i] === ':' || b[i] === '.') && dp0[i] === 0 && /^[:.]\s+\(1\)\s/.test(b.slice(i)) && b.slice(i).includes('(2) ')){
        enumSplit = i; break;
      }
    }
    if(enumSplit > 0){
      intro = b.slice(0, enumSplit + 1).trim();
      body = b.slice(enumSplit + 1).trim();
    } else {
      return {intro: '', items: []};
    }
  }
  const rawItems = splitTopClauses(body, /[;,.]\s+(?:and\s+)?(?=\((?:[2-9]|1[0-9])\)\s)/);
  if(rawItems.length < 2) return {intro: '', items: []};
  const items = rawItems.map((it, idx) => {
    const m = /^\(([0-9]+)\)\s*([\s\S]+)$/.exec(it.trim());
    const num = m ? m[1] : String(idx + 1);
    const fullBody = m ? m[2].trim() : it.trim();
    const hdrColon = findTopColon(fullBody, Math.min(260, fullBody.length - 25));
    const parsedHdr = hdrColon > 0 ? fullBody.slice(0, hdrColon).trim() : '';
    const bodyNoHdr = hdrColon > 0 ? fullBody.slice(hdrColon + 1).trim() : fullBody;
    const hasSv = Boolean(Array.isArray(svArr) && svArr[idx]);
    const svTitle = hasSv ? svArr[idx] : (parsedHdr ? humanizeUpdateProse(parsedHdr) : `Finding ${num}`);
    return {num, title: svTitle, rawHdr: parsedHdr, bodyNoHdr, body: fullBody, fullText: fullBody};
  });
  return {intro, items};
}
function stripDepth0Parens(s){
  let out = '', d = 0;
  for(let i = 0; i < s.length; i++){
    const ch = s[i];
    if(ch === '(' || ch === '['){ d++; continue; }
    if((ch === ')' || ch === ']') && d > 0){ d--; out += ' '; continue; }
    if(d === 0) out += ch;
  }
  return out;
}
function hasClauseVerb(str){
  const bare = stripDepth0Parens(String(str || ''));
  return /\b(?:is|are|was|were|be|been|has|have|had|does|do|did|can|cannot|will|would|may|might|must|stays?|holds?|remains?|shows?|confirms?|proves?|fails?|falsif(?:y|ies)|refutes?|retracts?|reverses?|collapses?|drops?|rises?|elevates?|increases?|decreases?|attenuates?|survives?|replicates?|misses?|separates?|decouples?|locks?|bounds?|reconciles?|clarifies?|preserves?|removes?|upgrades?|adds?|maps?|flags?|notes?|keeps?|sets?|pairs?|links?|documents?|shifts?|marks?|moves?|retains?|excludes?|verifies?|audits?|aligns?|tracks?|benchmarks?|calibrates?|replaces?|assigns?|logs?|expands?|promotes?|retires?|reduces?|resolves?|identifies?|establishes?|demonstrates?|maintains?|limits?|blocks?|integrates?|caps?|updates?|extends?|synchronizes?|reclassif(?:y|ies)|pivots?|anchors?|restricts?|yields?|passes?|bars?|frames?|leaves?|requires?|causes?|contrasts?|spares?|nominates?|lacks?|exceeds?|places?|supports?|carr(?:y|ies|ied)|differ(?:s|ed)?|reached|achieved|lowered|confirmed|verified|reported|uncovered|triggered|restored|eliminated|tested|screened|excluded|retained|moved|parked|added|retired|shifted|changed|failed|missed|attenuated)\b/i.test(bare);
}
function firstTopSegment(str){
  const s = String(str || '');
  const dp = topDepths(s);
  for(let i = 0; i < s.length; i++){
    if(dp[i] === 0 && (s[i] === ',' || s[i] === ';')) return s.slice(0, i);
  }
  return s;
}
function splitAtDepth0Matches(str, rx, minL, minR, stripLeadFn, validateFn=null){
  const s = String(str || '').trim();
  const dp = topDepths(s);
  const cuts = [];
  let m;
  while((m = rx.exec(s)) !== null){
    const chkIdx = m[0][0] === ')' ? (m.index + 1) : m.index;
    if(dp[chkIdx] === 0) cuts.push({idx: m.index, len: m[0].length, txt: m[0]});
  }
  if(!cuts.length) return [s];
  const out = [];
  let start = 0;
  for(const c of cuts){
    const pieceEnd = c.idx + (c.txt[0] === ')' ? 1 : 0);
    const remStart = stripLeadFn(c);
    const leftLen = pieceEnd - start;
    const rightLen = s.length - remStart;
    if(leftLen >= minL && rightLen >= minR){
      const piece = s.slice(start, pieceEnd).trim();
      const rem = s.slice(remStart).trim();
      if(piece && rem && (!validateFn || validateFn(piece, rem, c))){
        out.push(piece);
        start = remStart;
      }
    }
  }
  const tail = s.slice(start).trim();
  if(tail) out.push(tail);
  return out.length >= 2 ? out : [s];
}
function splitLongClauseAtPivots(str){
  const s = String(str || '').trim();
  if(s.length < 250) return [s];
  const pivotRx = /,\s+(?:(?:and\s+)?(?:reclassifies|pivots|anchors|restricts|separates|decouples|locks|bounds|reconciles|clarifies|confirms|preserves|removes|upgrades|adds|maps|flags|shows|notes|keeps|sets|pairs|links|documents|shifts|marks|moves|retains|excludes|verifies|audits|aligns|tracks|benchmarks|calibrates|replaces|retracts|assigns|logs|expands|promotes|retires|reduces|resolves|identifies|establishes|demonstrates|elevates|maintains|limits|blocks|integrates|re-orders|refutes|caps|updates|extends|synchronizes)\b|(?:while|whereas)\s+(?![a-z]+ing\b))/g;
  const pass1 = splitAtDepth0Matches(
    s,
    pivotRx,
    65,
    55,
    c => {
      const mLead = /^,\s+(?:while\s+|whereas\s+|and\s+)/i.exec(c.txt);
      return mLead ? (c.idx + mLead[0].length) : (c.idx + 1);
    },
    (piece, rem, c) => {
      if(!hasClauseVerb(piece)) return false;
      if(/^,\s+(?:while|whereas)\s+/i.test(c.txt) && !hasClauseVerb(rem)) return false;
      return true;
    }
  );
  const pass2 = [];
  for(const p of pass1){
    if(p.length >= 260 && !/\)\s+(?:yield|pass|are|rise|fail|remain|show|confirm|stay|hold|have|were|had)\b/i.test(p)){
      const itemRx = /\),\s+and\s+(?=[A-Z0-9][^(),;]{2,48}\()/g;
      const items = splitAtDepth0Matches(
        p,
        itemRx,
        55,
        50,
        c => c.idx + c.len,
        (piece, rem) => hasClauseVerb(piece) && hasClauseVerb(firstTopSegment(rem))
      );
      pass2.push(...items);
    } else {
      pass2.push(p);
    }
  }
  return pass2;
}
function formatSubFindingBullets(content, ctx, hlTerms, allowPivotSplit=true){
  const raw = humanizeUpdateProse(content).trim();
  if(!raw) return '';
  const semiSubs = splitTopClauses(raw, /;\s+/);
  const stage1 = [];
  if(semiSubs.length >= 2){
    for(const ss of semiSubs){
      if(ss.length >= 190){
        const sents = splitTopSentences(ss);
        if(sents.length >= 2) stage1.push(...sents);
        else stage1.push(ss);
      } else {
        stage1.push(ss);
      }
    }
  } else {
    const sents = splitTopSentences(raw);
    if(sents.length >= 2) stage1.push(...sents);
    else stage1.push(raw);
  }
  const rawChunks = [];
  for(const st of stage1){
    if(allowPivotSplit && st.length >= 250){
      rawChunks.push(...splitLongClauseAtPivots(st));
    } else {
      rawChunks.push(st);
    }
  }
  const chunks = [];
  for(const ch of rawChunks){
    const cleanCh = ch.replace(/^(?:and|&)\s+/i, '').trim();
    if(!cleanCh) continue;
    if(chunks.length && cleanCh.length < 32) chunks[chunks.length - 1] += '; ' + cleanCh;
    else chunks.push(cleanCh);
  }
  if(chunks.length === 1){
    return `<p class="prose-body text-xs leading-relaxed text-[var(--foreground)] break-words">${highlightHtmlTerms(formatBulletBody(chunks[0], ctx), hlTerms)}</p>`;
  }
  return `<ul class="prose-body list-disc pl-4 space-y-1.5 text-xs leading-relaxed text-[var(--foreground)]">${chunks.map(c => `<li class="break-words">${highlightHtmlTerms(formatBulletBody(c, ctx), hlTerms)}</li>`).join('')}</ul>`;
}
function formatUpdateStructured(rawText, ctx, hlTerms, allowPivotSplit=false){
  const cleaned = humanizeUpdateProse(rawText).trim();
  if(!cleaned) return '';
  const parsedEnum = parseUpdateSubFindings(cleaned, []);
  if(parsedEnum.items.length >= 2){
    const introHtml = parsedEnum.intro
      ? `<p class="prose-body text-xs leading-relaxed text-[var(--foreground)] break-words mb-2">${highlightHtmlTerms(escLink(parsedEnum.intro, ctx), hlTerms)}</p>`
      : '';
    const listHtml = `<ul class="prose-body space-y-1.5 text-xs leading-relaxed text-[var(--foreground)]">${parsedEnum.items.map(it => {
      const itemBody = it.fullText.length >= 300
        ? formatSubFindingBullets(it.fullText, ctx, hlTerms, allowPivotSplit)
        : highlightHtmlTerms(formatBulletBody(it.fullText, ctx), hlTerms);
      return `<li class="flex items-baseline gap-2"><span class="font-mono font-semibold text-[var(--primary)] shrink-0">(${esc(it.num)})</span><div class="min-w-0 break-words flex-1">${itemBody}</div></li>`;
    }).join('')}</ul>`;
    return introHtml + listHtml;
  }
  return formatSubFindingBullets(cleaned, ctx, hlTerms, allowPivotSplit);
}
function formatUpdatePriorContext(rawPre, ctx, hlTerms){
  return formatUpdateStructured(rawPre, ctx, hlTerms, false);
}
function groupUpdateSources(srcs){
  const pubs = [], trials = [], other = [];
  (srcs || []).forEach(s => {
    if(/^(?:NCT\d|ACTRN\d|ISRCTN\d|CTR\d|ANZCTR|EUCTR|EudraCT|EUCT(?:[:\-\s]?\d)|jRCT|UMIN|DRKS|ChiCTR)/i.test(s)) trials.push(s);
    else if(/^(?:10\.(?:5281\/zenodo|6084\/m9\.figshare|5061\/dryad|7303\/syn|2210\/pdb)|DOI:10\.(?:5281\/zenodo|6084\/m9\.figshare|5061\/dryad|7303\/syn|2210\/pdb))/i.test(s)) other.push(s);
    else if(/^(?:PMID:|PMC\d|10\.|DOI:|AAN2026-|SfN\d|NEALS|ENCALS|bioRxiv:|medRxiv:)/i.test(s)) pubs.push(s);
    else other.push(s);
  });
  return {pubs, trials, other};
}
function renderSourceGroupRow(label, list, gCtx){
  if(!list.length) return '';
  const cap = 6;
  const vis = list.slice(0, cap).map(s => escLink(s, gCtx)).join(' &middot; ');
  const rest = list.length > cap
    ? ` <details class="inline"><summary class="inline cursor-pointer text-[var(--link)] hover:underline select-none ml-1">+${list.length - cap} more</summary><span class="block mt-1 pl-2 border-l border-[var(--border)]">${list.slice(cap).map(s => escLink(s, gCtx)).join(' &middot; ')}</span></details>`
    : '';
  return `<div class="leading-relaxed break-words"><span class="text-[var(--muted-foreground)] font-semibold">${label} (${list.length}):</span> ${vis}${rest}</div>`;
}

function getFilteredUpdates(){
  if(typeof DATA_UPDATES === 'undefined') return [];
  const q = valOf('upd-search').trim();
  return DATA_UPDATES.filter(u => {
    if(activeUpdScope !== 'ALL' && (u.sc || 'CONFIRMED_AUDIT') !== activeUpdScope) return false;
    if(activeUpdRel !== 'ALL' && u.tag !== activeUpdRel) return false;
    if(activeUpdCat !== 'ALL' && u.cat !== activeUpdCat) return false;
    if(!q) return true;
    const cNames = u.ids.map(aid => {
      const cp = DATA_PORT.find(x => x.id === aid);
      const sn = (typeof DATA_SUB !== 'undefined') ? DATA_SUB.find(x => x.id === aid) : null;
      return (cp ? cp.name + ' ' + (cp.sym || '') : '') + ' ' + (sn ? sn.gene : '');
    }).join(' ');
    const humBlob = humanizeUpdateProse([u.imp, u.pre, u.post, u.cons].join(' '));
    const hay = [u.id, u.tag, u.dt, u.cat, u.sc || '', u.ids.join(' '), cNames, u.shdr || '', u.tk || '', (u.dlt || []).join(' '), (u.sv || []).join(' '), u.imp, u.hdr, u.pre, u.post, u.cons, humBlob, u.srcs.join(' '), u.ancs.join(' ')].join(' ');
    return queryMatchesIdOrText(u.ids, q, hay);
  });
}

function populateUpdatesReleaseFilter(){
  const sel = document.getElementById('upd-release');
  if(!sel || sel.options.length > 1 || typeof DATA_RELEASE_META === 'undefined') return;
  const counts = {};
  (DATA_UPDATES || []).forEach(u => { counts[u.tag] = (counts[u.tag] || 0) + 1; });
  sel.innerHTML = `<option value="ALL">Release: All (${(DATA_UPDATES || []).length})</option>` +
    DATA_RELEASE_META.map(rm => `<option value="${esc(rm.tag)}">${esc(rm.tag)} · ${esc(rm.dt)} (${counts[rm.tag] || 0})</option>`).join('');
}

function renderHomeReleaseDigest(){
  const box = document.getElementById('home-upd-digest');
  if(!box || typeof DATA_UPDATES === 'undefined' || typeof DATA_RELEASE_META === 'undefined') return;
  const nChg = DATA_UPDATES.filter(u => u.sc === 'PORTFOLIO_CHANGE').length;
  const nReg = DATA_UPDATES.filter(u => u.sc === 'REGISTRY_GATE').length;
  const nAud = DATA_UPDATES.filter(u => u.sc === 'CONFIRMED_AUDIT').length;
  const cardCls = sc => {
    const on = homeDigestFilter === sc;
    return 'text-left p-2.5 rounded cursor-pointer ' + (on
      ? 'bg-[var(--content)] border-2 border-[var(--primary)]'
      : 'bg-[var(--background)] border border-[var(--border)] hover:border-[var(--primary)]');
  };
  const cardCue = sc => homeDigestFilter === sc
    ? '<span class="font-mono text-xs text-[var(--primary)] font-semibold shrink-0">Active &times;</span>'
    : '<span class="font-mono text-xs text-[var(--muted-foreground)] shrink-0">Filter &#9662;</span>';
  const topRels = DATA_RELEASE_META.slice(0, 2);
  const olderRels = DATA_RELEASE_META.slice(2);
  const olderCount = olderRels.length;
  const olderSpan = olderCount >= 2
    ? (olderRels[olderRels.length - 1].tag + '&ndash;' + olderRels[0].tag)
    : (olderCount === 1 ? olderRels[0].tag : '');
  const hasV20 = olderRels.some(r => r.tag === 'v2.0.0');
  let bodyContent = '';
  let liveMsg = `Showing latest ${topRels.length} releases (${DATA_UPDATES.length} total entries).`;
  if(homeDigestFilter === 'ALL'){
    const relCards = topRels.map((rm, rIdx) => {
      const relRows = DATA_UPDATES.filter(u => u.tag === rm.tag);
      const hiLimit = rIdx < 2 ? 2 : 1;
      const sortedRows = relRows.slice().sort((a, b) => {
        const rankSc = sc => sc === 'PORTFOLIO_CHANGE' ? 0 : (sc === 'REGISTRY_GATE' ? 1 : 2);
        return rankSc(a.sc) - rankSc(b.sc);
      });
      const picks = sortedRows.slice(0, hiLimit);
      const restPicks = sortedRows.slice(hiLimit);
      const mkHiBtn = u => {
        const tkShort = u.htk ? String(u.htk).trim() : (u.tk ? String(u.tk).split(/(?<=[.!?])\s+/)[0] : '');
        return `
        <button type="button" data-open-upd-id="${esc(u.id)}" class="w-full text-left px-2.5 py-2 rounded bg-[var(--card)] border border-[var(--card-border)] hover:border-[var(--primary)] flex items-start justify-between gap-2 text-xs cursor-pointer transition">
          <span class="min-w-0 space-y-0.5">
            <span class="block font-medium text-[var(--foreground)] leading-snug"><span class="font-mono text-[var(--muted-foreground)] mr-1.5">${u.sc === 'PORTFOLIO_CHANGE' ? '&#9733;' : (u.sc === 'REGISTRY_GATE' ? '&#9672;' : '&#9675;')}</span>${annotateAcronyms(esc(u.shdr || humanizeUpdateProse(u.hdr)), true)}</span>
            ${tkShort ? `<span class="block text-xs text-[var(--muted-foreground)] leading-snug">${annotateAcronyms(esc(tkShort), true)}</span>` : ''}
          </span>
          <span class="font-mono text-[var(--link)] shrink-0">&rarr;</span>
        </button>`;
      };
      const hiLinks = picks.map(mkHiBtn).join('');
      const moreLinksHtml = restPicks.length
        ? `<details class="pt-0.5"><summary class="cursor-pointer select-none font-mono text-xs text-[var(--link)] hover:underline">+${restPicks.length} more ${esc(rm.tag)} Research Log ${restPicks.length === 1 ? 'entry' : 'entries'}</summary><div class="space-y-1 mt-1.5">${restPicks.map(mkHiBtn).join('')}</div></details>`
        : '';
      const badgeCls = rm.scope === 'PORTFOLIO_CHANGE'
        ? 'border-[var(--primary)] text-[var(--primary)] bg-[var(--content)] font-semibold'
        : (rm.scope === 'REGISTRY_GATE' ? 'border-[var(--muted-foreground)] text-[var(--foreground)] font-semibold' : 'border-[var(--border)] text-[var(--muted-foreground)]');
      const linkifyRelText = raw => {
        const linked = escLink(humanizeUpdateProse(raw), '');
        const parts = String(linked).split(/(<a\b[^>]*>[\s\S]*?<\/a>|<[^>]+>)/g);
        for(let i = 0; i < parts.length; i++){
          if(!parts[i] || parts[i][0] === '<') continue;
          parts[i] = parts[i].replace(/\b(EALS-\d{3}(?:\.\d+)?)\b/g, (_m, eid) => {
            const baseId = eid.replace(/\.[0-9]+$/, '');
            const cp = (typeof DATA_PORT !== 'undefined') ? DATA_PORT.find(x => x.id === baseId) : null;
            const tip = cp ? ('Open Report: #' + cp.rk + ' ' + cp.name + ' (' + eid + ')') : ('Open Report: ' + eid);
            return `<button type="button" data-open-dossier="${esc(eid)}" title="${esc(tip)}" class="text-[var(--link)] underline decoration-dotted underline-offset-2 hover:decoration-solid font-mono cursor-pointer">${esc(eid)}</button>`;
          });
        }
        return parts.join('');
      };
      const formatRelBullet = txt => {
        const s = String(txt || '');
        const cIdx = s.indexOf(': ');
        if(cIdx > 0 && cIdx <= 64){
          return `<strong class="font-semibold text-[var(--foreground)]">${linkifyRelText(s.slice(0, cIdx + 1))}</strong>${linkifyRelText(s.slice(cIdx + 1))}`;
        }
        return linkifyRelText(s);
      };
      const fallbackBrief = (!picks.length && (rm.digest || rm.summary))
        ? `<p class="text-xs text-[var(--muted-foreground)] leading-snug">${linkifyRelText(rm.digest || String(rm.summary || '').split(/(?<=[.!?])\s+/)[0])}</p>`
        : '';
      const notesHtml = (rm.bullets && rm.bullets.length)
        ? `<details class="pt-0.5"><summary class="cursor-pointer select-none font-mono text-xs text-[var(--muted-foreground)] hover:text-[var(--link)]">Release notes (${rm.bullets.length})</summary><ul class="list-disc pl-4 mt-2 pt-2 border-t border-[var(--card-border)] space-y-2 text-xs text-[var(--muted-foreground)] leading-relaxed">${rm.bullets.map(b => `<li>${formatRelBullet(b)}</li>`).join('')}</ul></details>`
        : '';
      return `<div class="p-3 rounded-lg bg-[var(--background)] border border-[var(--card-border)] space-y-2">
        <div class="flex flex-wrap items-center justify-between gap-1.5">
          <div class="flex flex-wrap items-center gap-1.5">
            <span class="font-mono font-bold text-xs text-[var(--foreground)]">${esc(rm.tag)}</span>
            <span class="font-mono text-xs text-[var(--muted-foreground)]">${esc(rm.dt)}</span>
            <span class="px-1.5 py-0.5 rounded border font-mono text-xs whitespace-nowrap ${badgeCls}">${esc(rm.badge)}</span>
          </div>
          <button type="button" data-open-upd-rel="${esc(rm.tag)}" class="font-mono text-xs text-[var(--link)] hover:underline cursor-pointer">${relRows.length} ${relRows.length === 1 ? 'entry' : 'entries'} &rarr;</button>
        </div>
        ${fallbackBrief}
        <div class="space-y-1.5">${hiLinks}${moreLinksHtml}</div>
        ${notesHtml}
      </div>`;
    }).join('');
    bodyContent = `<div class="space-y-2">${relCards}</div>`;
  } else {
    const scopeNames = {
      PORTFOLIO_CHANGE: '&#9733; Portfolio Updates',
      REGISTRY_GATE: '&#9672; Splice &amp; Data Updates',
      CONFIRMED_AUDIT: '&#9675; Evidence Reviews',
    };
    const scopePlain = {
      PORTFOLIO_CHANGE: 'Portfolio Updates',
      REGISTRY_GATE: 'Splice & Data Updates',
      CONFIRMED_AUDIT: 'Evidence Reviews',
    };
    const matched = DATA_UPDATES.filter(u => u.sc === homeDigestFilter);
    const maxHomeShow = 8;
    const shown = matched.slice(0, maxHomeShow);
    liveMsg = `Filtered to ${scopePlain[homeDigestFilter]}: showing ${shown.length} of ${matched.length} entries.`;
    const listHtml = shown.map(u => {
      const chip0 = (u.dlt && u.dlt[0]) ? `<span class="px-1.5 py-0.5 rounded bg-[var(--card)] border border-[var(--border)] font-mono text-xs text-[var(--muted-foreground)] whitespace-nowrap">${esc(u.dlt[0])}</span>` : '';
      return `<button type="button" data-open-upd-id="${esc(u.id)}" class="w-full text-left p-2.5 rounded-lg bg-[var(--background)] border border-[var(--card-border)] hover:border-[var(--primary)] flex items-start justify-between gap-2 cursor-pointer">
        <span class="min-w-0 space-y-1">
          <span class="flex flex-wrap items-center gap-1.5 font-mono text-xs text-[var(--muted-foreground)]">
            <strong class="text-[var(--foreground)]">${esc(u.tag)}</strong>
            <span>&middot; ${esc(u.dt)}</span>
            <span>&middot;</span>
            ${updCatChip(u.cat)}
            ${chip0}
          </span>
          <span class="block text-xs font-semibold text-[var(--foreground)] leading-snug">${annotateAcronyms(esc(u.shdr || humanizeUpdateProse(u.hdr)), true)}</span>
        </span>
        <span class="font-mono text-xs text-[var(--link)] shrink-0 mt-1">&rarr;</span>
      </button>`;
    }).join('');
    const moreBtn = matched.length > maxHomeShow
      ? `<button type="button" data-open-upd-scope="${esc(homeDigestFilter)}" class="w-full px-3 py-2 rounded border border-dashed border-[var(--primary)] text-[var(--primary)] hover:bg-[var(--content)] font-mono font-semibold text-xs cursor-pointer">View all ${matched.length} ${scopeNames[homeDigestFilter]} in Research Log &rarr;</button>`
      : '';
    bodyContent = `
      <div class="flex flex-wrap items-center justify-between gap-2 px-2.5 py-2 rounded bg-[var(--content)] border border-[var(--border)] text-xs">
        <span role="status" aria-live="polite" class="font-mono text-[var(--foreground)]">Showing <strong>${scopeNames[homeDigestFilter]}</strong> (${shown.length < matched.length ? ('latest ' + shown.length + ' of ' + matched.length) : (matched.length + ' of ' + DATA_UPDATES.length)})</span>
        <div class="flex flex-wrap items-center gap-2">
          <button type="button" data-home-upd-filter="ALL" class="px-2 py-0.5 rounded bg-[var(--card)] border border-[var(--border)] hover:border-[var(--primary)] font-mono text-[var(--foreground)] cursor-pointer">&larr; Latest releases</button>
          <button type="button" data-open-upd-scope="${esc(homeDigestFilter)}" class="font-mono font-semibold text-[var(--link)] hover:underline cursor-pointer">Open in Research Log &rarr;</button>
        </div>
      </div>
      <div class="space-y-1.5">${listHtml}</div>
      ${moreBtn}`;
  }
  box.innerHTML = `
    <div class="flex flex-wrap items-start justify-between gap-2 border-b border-[var(--card-border)] pb-2.5">
      <div>
        <div class="flex flex-wrap items-center gap-2">
          <h2 class="text-sm font-semibold text-[var(--foreground)]">What&apos;s New &middot; Release Digest</h2>
          <span role="status" aria-live="polite" aria-label="${esc(liveMsg)}" class="px-1.5 py-0.5 rounded border border-[var(--border)] font-mono tabular-nums text-xs text-[var(--muted-foreground)]">${DATA_UPDATES.length} Entries &middot; ${DATA_RELEASE_META.length} Releases</span>
        </div>
        <p class="text-xs text-[var(--muted-foreground)] mt-0.5 leading-snug">Latest releases at a glance. Pick a category to filter, or click any Research Log entry to inspect details.</p>
      </div>
      <div class="flex items-center gap-1.5 shrink-0">
        <button type="button" data-dl-reg="updates" class="px-2 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs text-[var(--link)] cursor-pointer">&darr; CSV</button>
        <button type="button" data-switch-tab="updates" class="px-2.5 py-1 rounded bg-[var(--primary)] text-[var(--primary-foreground)] font-mono font-semibold text-xs cursor-pointer">Full Log &rarr;</button>
      </div>
    </div>
    <div class="cq-3 gap-2" role="group" aria-label="Filter recent updates by category">
      <button type="button" data-home-upd-filter="PORTFOLIO_CHANGE" aria-pressed="${homeDigestFilter === 'PORTFOLIO_CHANGE' ? 'true' : 'false'}" class="${cardCls('PORTFOLIO_CHANGE')}">
        <div class="flex items-center justify-between gap-1"><span class="font-mono text-xs text-[var(--primary)] font-semibold">&#9733; Portfolio Updates</span>${cardCue('PORTFOLIO_CHANGE')}</div>
        <div class="mt-0.5"><span class="text-base font-bold font-mono tabular-nums text-[var(--foreground)]">${nChg}</span> <span class="text-xs text-[var(--muted-foreground)]">entries</span></div>
        <div class="text-xs text-[var(--muted-foreground)] mt-0.5 leading-snug">New targets, tier changes, or scope revisions</div>
      </button>
      <button type="button" data-home-upd-filter="REGISTRY_GATE" aria-pressed="${homeDigestFilter === 'REGISTRY_GATE' ? 'true' : 'false'}" class="${cardCls('REGISTRY_GATE')}">
        <div class="flex items-center justify-between gap-1"><span class="font-mono text-xs text-[var(--foreground)] font-semibold">&#9672; Splice &amp; Data Updates</span>${cardCue('REGISTRY_GATE')}</div>
        <div class="mt-0.5"><span class="text-base font-bold font-mono tabular-nums text-[var(--foreground)]">${nReg}</span> <span class="text-xs text-[var(--muted-foreground)]">entries</span></div>
        <div class="text-xs text-[var(--muted-foreground)] mt-0.5 leading-snug">ASO splice-target windows &amp; record corrections</div>
      </button>
      <button type="button" data-home-upd-filter="CONFIRMED_AUDIT" aria-pressed="${homeDigestFilter === 'CONFIRMED_AUDIT' ? 'true' : 'false'}" class="${cardCls('CONFIRMED_AUDIT')}">
        <div class="flex items-center justify-between gap-1"><span class="font-mono text-xs text-[var(--foreground)] font-semibold">&#9675; Evidence Reviews</span>${cardCue('CONFIRMED_AUDIT')}</div>
        <div class="mt-0.5"><span class="text-base font-bold font-mono tabular-nums text-[var(--foreground)]">${nAud}</span> <span class="text-xs text-[var(--muted-foreground)]">entries</span></div>
        <div class="text-xs text-[var(--muted-foreground)] mt-0.5 leading-snug">New studies &amp; trials reviewed; verdicts unchanged</div>
      </button>
    </div>
    ${bodyContent}
    <div class="pt-1 flex flex-wrap items-center justify-between gap-2 border-t border-[var(--card-border)]">
      ${olderCount ? `<button type="button" data-open-upd-older="1" class="text-xs text-[var(--muted-foreground)] hover:text-[var(--link)] font-mono cursor-pointer text-left">Earlier (${olderCount} releases${hasV20 ? ' incl. v2.0.0 Tier Reset' : ''}${olderSpan ? ' &middot; ' + olderSpan : ''}) &rarr;</button>` : ''}
      <button type="button" data-switch-tab="updates" class="px-3 py-1.5 rounded border border-[var(--primary)] text-[var(--primary)] hover:bg-[var(--primary)] hover:text-[var(--primary-foreground)] font-mono font-semibold text-xs cursor-pointer ml-auto">Browse All ${DATA_UPDATES.length} Research Log Entries &rarr;</button>
    </div>`;
}

function renderUpdateDetail(rows){
  const box = document.getElementById('upd-detail');
  if(!box) return;
  if(!rows.length){
    box.innerHTML = `<div class="p-6 text-center text-[var(--muted-foreground)] text-xs">No research log entries match the active filters. <button type="button" data-reset-updates="1" class="text-[var(--link)] underline font-mono ml-1 cursor-pointer">Reset filters</button></div>`;
    return;
  }
  const u = rows.find(x => x.id === selectedUpdId) || rows[0];
  selectedUpdId = u.id;
  const q = valOf('upd-search').trim();
  if(lastDetailUpdId !== u.id || lastDetailUpdQuery !== q){ updSubMode = 'auto'; }
  const idxInRows = rows.findIndex(x => x.id === u.id);
  const prevU = rows[(idxInRows - 1 + rows.length) % rows.length];
  const nextU = rows[(idxInRows + 1) % rows.length];
  const rawCtx = u.ids.find(x => x !== 'PORTFOLIO_WIDE') || 'EALS-001';
  const gCtx = rawCtx.replace(/\.[0-9]+$/, '');
  const hlTerms = getQueryHighlightTerms(q);
  const hlRx = buildTermRegex(hlTerms, false);

  const deltaHtml = (u.dlt || []).map(d => `<span class="px-2 py-0.5 rounded bg-[var(--background)] border border-[var(--border)] font-mono text-xs text-[var(--foreground)] whitespace-nowrap">${esc(d)}</span>`).join('');
  const orderedIds = q ? u.ids.slice().sort((a, b) => {
    const ca = DATA_PORT.find(x => x.id === a), cb = DATA_PORT.find(x => x.id === b);
    const sa = (typeof DATA_SUB !== 'undefined') ? DATA_SUB.find(x => x.id === a) : null;
    const sb = (typeof DATA_SUB !== 'undefined') ? DATA_SUB.find(x => x.id === b) : null;
    const ma = queryMatchesIdOrText([a], q, a + ' ' + (ca ? ca.name + ' ' + (ca.sym || '') : '') + ' ' + (sa ? sa.gene : '')) ? 0 : 1;
    const mb = queryMatchesIdOrText([b], q, b + ' ' + (cb ? cb.name + ' ' + (cb.sym || '') : '') + ' ' + (sb ? sb.gene : '')) ? 0 : 1;
    return ma - mb;
  }) : u.ids;
  const mkIdPill = aid => {
    if(aid === 'PORTFOLIO_WIDE') return `<span class="px-1.5 py-0.5 rounded border border-[var(--border)] font-mono text-xs text-[var(--muted-foreground)] whitespace-nowrap">All ${DATA_PORT.length} Candidates</span>`;
    const cp = !aid.includes('.') ? DATA_PORT.find(x => x.id === aid) : null;
    const tip = cp ? `#${cp.rk} ${cp.name} (${cp.id})` : aid;
    return `<button type="button" data-open-dossier="${esc(aid)}" title="${esc(tip)}" class="px-2 py-0.5 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono font-semibold text-xs text-[var(--link)] whitespace-nowrap cursor-pointer">${highlightHtmlTerms(esc(updShortCandLabel(aid)), hlTerms)} &rarr;</button>`;
  };
  const idPillsHtml = orderedIds.length > 4
    ? orderedIds.slice(0, 4).map(mkIdPill).join(' ') + `<details class="inline"><summary class="inline cursor-pointer px-2 py-0.5 rounded border border-dashed border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs text-[var(--muted-foreground)] whitespace-nowrap select-none">+${orderedIds.length - 4} more</summary><div class="flex flex-wrap items-center gap-1.5 mt-1.5">${orderedIds.slice(4).map(mkIdPill).join(' ')}</div></details>`
    : orderedIds.map(mkIdPill).join(' ');

  const parsed = parseUpdateSubFindings(u.post, u.sv || []);
  let findingsHtml = '';
  if(parsed.items.length){
    const hitFlags = parsed.items.map(it => Boolean(hlRx && hlRx.test(it.title + ' ' + humanizeUpdateProse(it.body))));
    const anySubHit = hitFlags.some(Boolean);
    const openFlags = parsed.items.map((it, i) => {
      if(updSubMode === 'all') return true;
      if(updSubMode === 'none') return false;
      return anySubHit ? hitFlags[i] : (i === 0 || parsed.items.length <= 2);
    });
    const allOpen = openFlags.every(Boolean);
    const nextToggleAction = allOpen ? 'none' : 'all';
    const nextToggleLbl = allOpen ? 'Collapse all' : ('Expand all ' + parsed.items.length);
    const SCOPE_ACC_RE = /\b(?:PMID:\d{5,9}|PMC\d{6,9}|NCT\d{8}|ACTRN\d{14}|ISRCTN\d{8}|CTR\d{8}|EUCT(?:R)?(?:[:\-\s]+)?\d{4}-\d{6}-\d{2}(?:-\d{2})?|EudraCT[:\s]+\d{4}-\d{6}-\d{2}|jRCTs?\d{9,10}|ChiCTR\d{10}|UMIN\d{9}|DRKS\d{8}|GSE\d{4,8}|GSM\d{6,8}|PRJNA\d{5,9}|PXD\d{5,8}|syn\d{6,10}|GCST\d{6,9}|AF-[A-Z0-9-]+|OMIM[:\s]\d{6}|ENSG\d{11}|rs\d{3,12}|CHEMBL\d+|WO\d{10}|10\.\d{4,9}\/[^\s,;)]+|PDB[:\s]+[0-9][A-Za-z0-9]{3})\b/gi;
    const normCmp = x => String(x || '').replace(/\u2013/g, '-').replace(/\s*\/\s*/g, '/').replace(/\s+/g, ' ').trim().toLowerCase();
    const itemsHtml = parsed.items.map((it, i) => {
      const isHit = hitFlags[i];
      const isOpen = openFlags[i];
      const hitPill = isHit ? '<span class="px-1.5 py-0.5 rounded border border-[var(--warning)] text-[var(--warning)] font-mono font-semibold text-xs shrink-0">Match</span>' : '';
      const humHdr = it.rawHdr ? humanizeUpdateProse(it.rawHdr) : '';
      const hasDistinctHdr = Boolean(it.rawHdr && it.bodyNoHdr);
      const hdrAccs = humHdr ? (humHdr.match(SCOPE_ACC_RE) || []) : [];
      const hdrHasUniqueAcc = hdrAccs.some(a => !it.bodyNoHdr.toLowerCase().includes(a.toLowerCase()));
      const nTitle = normCmp(it.title);
      const nHdr = normCmp(humHdr);
      const hdrWords = nHdr.split(/[^a-z0-9]+/).filter(w => w.length >= 4);
      const highWordOverlap = Boolean(!hdrAccs.length && !/\b(?:n=|N=|\d+%|\d+x)\b/i.test(humHdr) && hdrWords.length >= 2 && (hdrWords.filter(w => nTitle.includes(w)).length / hdrWords.length) >= 0.72);
      const showScopeBar = Boolean(hasDistinctHdr && (hdrHasUniqueAcc || (!nTitle.includes(nHdr) && !highWordOverlap)));
      const scopeBar = showScopeBar
        ? `<div class="text-xs text-[var(--muted-foreground)] bg-[var(--card)] border border-[var(--card-border)] rounded px-2.5 py-1.5 leading-relaxed break-words"><span class="font-mono font-semibold text-[var(--foreground)] mr-1">Scope:</span>${highlightHtmlTerms(escLink(humHdr, gCtx), hlTerms)}</div>`
        : '';
      const bodySource = hasDistinctHdr ? it.bodyNoHdr : it.fullText;
      return `<details${isOpen ? ' open' : ''} class="audit-drawer rounded-lg border ${isHit ? 'border-[var(--primary)]' : 'border-[var(--card-border)]'} bg-[var(--background)] px-3.5 py-2.5">
        <summary class="audit-sum text-xs select-none justify-between">
          <span class="min-w-0 flex items-start gap-1.5 text-xs font-semibold text-[var(--foreground)] leading-snug break-words"><span class="audit-tri mt-1" aria-hidden="true"></span><span><span class="font-mono text-[var(--primary)] mr-1.5">(${esc(it.num)})</span>${highlightHtmlTerms(annotateAcronyms(esc(it.title), true), hlTerms)}</span></span>
          ${hitPill}
        </summary>
        <div class="pt-2.5 mt-2 border-t border-[var(--card-border)] space-y-2.5">${scopeBar}${formatSubFindingBullets(bodySource, gCtx, hlTerms, true)}</div>
      </details>`;
    }).join('');
    findingsHtml = `
      <div class="space-y-2.5">
        <div class="flex items-center justify-between gap-2 flex-wrap">
          <div class="font-mono font-semibold text-xs text-[var(--muted-foreground)]">DETAILED FINDINGS (${parsed.items.length})${(anySubHit && updSubMode === 'auto') ? ' &middot; <span class="text-[var(--primary)]">Auto-expanded matching sections</span>' : ''}</div>
          <button type="button" data-upd-toggle-all="${nextToggleAction}" class="font-mono text-xs text-[var(--link)] hover:underline cursor-pointer">${nextToggleLbl}</button>
        </div>
        ${parsed.intro ? `<p class="prose-body text-xs text-[var(--muted-foreground)] leading-relaxed">${highlightHtmlTerms(escLink(humanizeUpdateProse(parsed.intro), gCtx), hlTerms)}</p>` : ''}
        <div class="space-y-2.5">${itemsHtml}</div>
      </div>`;
  } else {
    const autoCollapseAudit = (u.sc === 'CONFIRMED_AUDIT' && String(u.post || '').length > 400 && !(hlRx && hlRx.test(humanizeUpdateProse(u.post))));
    findingsHtml = autoCollapseAudit
      ? `<div class="space-y-2">
          <div class="font-mono font-semibold text-xs text-[var(--muted-foreground)]">DETAILED FINDINGS</div>
          <details class="audit-drawer rounded-lg bg-[var(--background)] border border-[var(--card-border)] px-3.5 py-2.5">
            <summary class="audit-sum text-xs select-none"><span class="audit-tri" aria-hidden="true"></span><span class="font-mono font-semibold text-[var(--foreground)]">Detailed Evidence Review Notes</span><span class="font-mono text-[var(--muted-foreground)]">(${u.srcs.length} source${u.srcs.length === 1 ? '' : 's'})</span></summary>
            <div class="pt-2.5 mt-2 border-t border-[var(--card-border)] space-y-2">${formatSubFindingBullets(u.post, gCtx, hlTerms, true)}</div>
          </details>
        </div>`
      : `<div class="space-y-2">
          <div class="font-mono font-semibold text-xs text-[var(--muted-foreground)]">DETAILED FINDINGS</div>
          <div class="p-3.5 rounded-lg bg-[var(--background)] border border-[var(--card-border)] space-y-2">${formatSubFindingBullets(u.post, gCtx, hlTerms, true)}</div>
        </div>`;
  }

  const grpSrc = groupUpdateSources(u.srcs);
  const mkAncPill = anc => {
    const attr = anc.startsWith('EV-') ? `data-open-rep-ev="${esc(anc)}"` : (anc.startsWith('DS') ? `data-open-rep-ds="${esc(anc)}"` : `data-open-rep-run="${esc(anc)}"`);
    const ancLbl = anc.startsWith('FLAGSHIP-') ? ('Reproducer ' + anc.slice(9)) : anc;
    return `<button type="button" ${attr} class="px-1.5 py-0.5 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs text-[var(--link)] whitespace-nowrap cursor-pointer" title="Inspect statistical model and code in Replication">${esc(ancLbl)} &rarr;</button>`;
  };
  const allAncs = u.ancs || [];
  const ancCap = 6;
  const allTrList = (typeof getAllTrials === 'function') ? getAllTrials() : ((typeof DATA_TRIALS !== 'undefined') ? DATA_TRIALS : []);
  const trCnt = allTrList.length || 274;
  const updTxtBlob = (u.srcs || []).join(' ') + ' ' + String(u.post || '') + ' ' + String(u.hdr || '');
  const firstMatchedNct = (u.srcs || []).find(s => /^NCT\d{8}$/.test(s) && allTrList.some(t => t.nct === s))
    || (allTrList.find(t => t.reg && t.reg !== 'ClinicalTrials.gov' && (updTxtBlob.includes(t.nct) || (t.nct.startsWith('EUCT:') && updTxtBlob.includes(t.nct.slice(5))) || (t.cross && String(t.cross).split(/[;,\s]+/).some(cx => cx && updTxtBlob.includes(cx))))) || {}).nct
    || '';
  const isPortfolioTrialsLedger = u.id === 'UPD-2026-12-03-11' || u.id === 'UPD-2026-12-04-09' || u.id === 'UPD-2026-12-05-10' || u.id === 'UPD-2026-12-10-06' || ((u.ids || []).includes('PORTFOLIO_WIDE') && u.cat === 'CLINICAL_TRIAL');
  const showTrialsChip = isPortfolioTrialsLedger || u.cat === 'CLINICAL_TRIAL' || Boolean(firstMatchedNct);
  const trTarget = (isPortfolioTrialsLedger || !firstMatchedNct) ? 'trials' : firstMatchedNct;
  const trChipLbl = trTarget === 'trials' ? `Browse Clinical Trials (${trCnt})` : `Inspect ${trTarget} in Clinical Trials`;
  const trialsChip = showTrialsChip
    ? ` <button type="button" data-open-trials="${esc(trTarget)}" class="px-1.5 py-0.5 rounded border border-[var(--primary)] bg-[var(--background)] font-mono text-xs text-[var(--primary)] whitespace-nowrap cursor-pointer" title="Open the searchable ${trCnt}-trial Clinical Trials tab">${esc(trChipLbl)} &rarr;</button>`
    : '';
  const ancPills = (allAncs.length > ancCap
    ? allAncs.slice(0, ancCap).map(mkAncPill).join(' ') + ` <details class="inline"><summary class="inline cursor-pointer px-1.5 py-0.5 rounded border border-dashed border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs text-[var(--muted-foreground)] whitespace-nowrap select-none">+${allAncs.length - ancCap} more</summary><div class="flex flex-wrap items-center gap-1 mt-1.5">${allAncs.slice(ancCap).map(mkAncPill).join(' ')}</div></details>`
    : allAncs.map(mkAncPill).join(' ')) + trialsChip;
  const showConsCard = Boolean(u.cons && u.cons.trim() && u.cons.trim() !== (u.tk || '').trim());

  lastDetailUpdId = u.id;
  lastDetailUpdQuery = q;

  box.innerHTML = `
    <div class="p-4 pb-3 border-b border-[var(--card-border)] bg-[var(--card)] space-y-2">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <div class="flex flex-wrap items-center gap-1.5">
          ${updScopeBadge(u.sc, false)}
          <span class="text-[var(--muted-foreground)]">&middot;</span>
          ${updCatChip(u.cat)}
          <span class="font-mono text-xs text-[var(--muted-foreground)]">&middot; ${esc(u.dt)} &middot; ${esc(u.tag)}</span>
        </div>
        <div class="flex items-center gap-1 shrink-0">
          <button type="button" data-scroll-sec="upd-filter-bar" class="lg:hidden px-2 py-0.5 rounded border border-[var(--border)] font-mono text-xs text-[var(--link)] cursor-pointer">&uarr; List</button>
          ${rows.length > 1 ? `<button type="button" data-select-upd="${esc(prevU.id)}" aria-label="Previous update" title="Previous update" class="px-2 py-0.5 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs cursor-pointer">&larr;</button><button type="button" data-select-upd="${esc(nextU.id)}" aria-label="Next update" title="Next update" class="px-2 py-0.5 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs cursor-pointer">&rarr;</button>` : ''}
        </div>
      </div>
      <h2 class="text-sm sm:text-base font-bold text-[var(--foreground)] leading-snug break-words">${highlightHtmlTerms(annotateAcronyms(esc(u.shdr || humanizeUpdateProse(u.hdr))), hlTerms)}</h2>
      ${deltaHtml ? `<div class="flex flex-wrap items-center gap-1.5">${deltaHtml}</div>` : ''}
    </div>
    <div id="upd-detail-body" class="p-4 pt-3.5 space-y-3.5">
      <div class="space-y-2.5 pb-3 border-b border-[var(--card-border)]">
        <p class="prose-body text-xs font-medium text-[var(--foreground)] leading-relaxed break-words">${highlightHtmlTerms(escLink(humanizeUpdateProse(u.tk || u.imp), gCtx), hlTerms)}</p>
        <div class="flex flex-wrap items-center gap-1.5"><span class="font-mono text-xs text-[var(--muted-foreground)]">Affected:</span> ${idPillsHtml}</div>
      </div>
      ${findingsHtml}
      ${showConsCard ? `<div class="p-3.5 rounded-lg bg-[var(--background)] border border-[var(--card-border)] space-y-2">
        <div class="font-mono font-semibold text-xs text-[var(--muted-foreground)]">PORTFOLIO &amp; NEXT-STEP IMPACT</div>
        ${formatUpdateStructured(u.cons, gCtx, hlTerms, true)}
      </div>` : ''}
      ${u.pre ? `<details class="audit-drawer rounded-lg bg-[var(--background)] border border-[var(--card-border)] px-3.5 py-2.5">
        <summary class="audit-sum text-xs font-semibold text-[var(--muted-foreground)] select-none"><span class="audit-tri" aria-hidden="true"></span><span>${esc(u.plbl || 'Prior Context / Open Question')}</span></summary>
        <div class="pt-2.5 mt-2 border-t border-[var(--card-border)]">${formatUpdatePriorContext(u.pre, gCtx, hlTerms)}</div>
      </details>` : ''}
      <div class="pt-3 border-t border-[var(--card-border)] space-y-1.5 font-mono text-xs">
        <div class="flex flex-wrap items-center justify-between gap-2 text-[var(--muted-foreground)]">
          <span class="font-semibold">SOURCES &amp; RECORD &middot; ${esc(u.id)}</span>
          <span>${u.srcs.length} Primary Source${u.srcs.length === 1 ? '' : 's'}</span>
        </div>
        ${renderSourceGroupRow('Publications', grpSrc.pubs, gCtx)}
        ${renderSourceGroupRow('Clinical Trials', grpSrc.trials, gCtx)}
        ${renderSourceGroupRow('Datasets, Structures & Patents', grpSrc.other, gCtx)}
        ${ancPills ? `<div class="flex flex-wrap items-center gap-1 pt-1"><span class="text-[var(--muted-foreground)] font-semibold">Verify Data &amp; Code:</span> ${ancPills}</div>` : ''}
      </div>
    </div>`;
}

function renderUpdatesWorkbench(){
  const listEl = document.getElementById('upd-list');
  if(!listEl || typeof DATA_UPDATES === 'undefined') return;
  populateUpdatesReleaseFilter();
  const relSel = document.getElementById('upd-release');
  if(relSel) relSel.value = activeUpdRel;
  const catSel = document.getElementById('upd-cat');
  if(catSel) catSel.value = activeUpdCat;

  document.querySelectorAll('[data-upd-scope]').forEach(b => {
    const on = b.getAttribute('data-upd-scope') === activeUpdScope;
    b.setAttribute('aria-pressed', on ? 'true' : 'false');
    b.className = 'px-2.5 py-1 rounded border font-mono text-xs cursor-pointer whitespace-nowrap ' + (on
      ? 'bg-[var(--primary)] text-[var(--primary-foreground)] border-[var(--primary)] font-semibold'
      : 'bg-[var(--background)] text-[var(--muted-foreground)] border-[var(--border)] hover:text-[var(--foreground)] hover:border-[var(--primary)]');
  });

  const rows = getFilteredUpdates();
  const cntEl = document.getElementById('upd-count');
  if(cntEl) cntEl.textContent = `${rows.length} / ${DATA_UPDATES.length}`;
  if(rows.length && !rows.some(r => r.id === selectedUpdId)){
    selectedUpdId = rows[0].id;
  }

  const q = valOf('upd-search').trim();
  const isFiltered = Boolean(q || activeUpdScope !== 'ALL' || activeUpdRel !== 'ALL' || activeUpdCat !== 'ALL');
  if(typeof syncResetCta === 'function') syncResetCta('upd-filter-bar', '[data-reset-updates]', isFiltered);
  const updRetBar = (updReturnDossier && q)
    ? `<div class="p-2 border-b border-[var(--primary)] bg-[var(--background)] flex items-center justify-between gap-2 text-xs font-mono"><span>Updates for <strong>${esc(updReturnDossier)}</strong></span>${updReturnTab === 'portfolio' ? `<button type="button" data-return-portfolio="${esc(updReturnDossier)}" class="text-[var(--link)] underline font-semibold cursor-pointer">&larr; Triage Table</button>` : (updReturnTab === 'trials' ? `<button type="button" data-return-trials="${esc(updReturnDossier)}" class="text-[var(--link)] underline font-semibold cursor-pointer">&larr; Clinical Trials</button>` : `<button type="button" data-open-dossier="${esc(updReturnDossier)}" class="text-[var(--link)] underline font-semibold cursor-pointer">&larr; ${esc(updReturnDossier)} Report</button>`)}</div>`
    : '';
  const retSlot = document.getElementById('upd-ret-slot');
  if(retSlot) retSlot.innerHTML = updRetBar;

  if(!rows.length){
    listEl.innerHTML = (retSlot ? '' : updRetBar) + '<div class="p-4 text-center text-[var(--muted-foreground)] text-xs">No matching updates.</div>';
    renderUpdateDetail(rows);
    return;
  }

  const byRel = new Map();
  rows.forEach(u => {
    if(!byRel.has(u.tag)) byRel.set(u.tag, []);
    byRel.get(u.tag).push(u);
  });
  const relMetaMap = new Map((typeof DATA_RELEASE_META !== 'undefined' ? DATA_RELEASE_META : []).map(r => [r.tag, r]));
  let html = retSlot ? '' : updRetBar;
  byRel.forEach((relRows, tag) => {
    const rm = relMetaMap.get(tag) || {tag, dt: relRows[0].dt, badge: `${relRows.length} entries`, scope: 'CONFIRMED_AUDIT'};
    const open = isFiltered ? (expandedUpdReleases[tag] !== false) : Boolean(expandedUpdReleases[tag]);
    html += `<div class="upd-rel-grp">
      <button type="button" data-toggle-upd-rel="${esc(tag)}" aria-expanded="${open ? 'true' : 'false'}" class="upd-rel-hdr sticky top-0 z-10 w-full text-left px-3 py-2 flex items-center justify-between gap-2 text-xs cursor-pointer">
        <span class="min-w-0 flex items-center gap-1.5 font-mono"><span class="upd-rel-tri shrink-0">${open ? '&#9662;' : '&#9656;'}</span><strong class="upd-rel-ver shrink-0 whitespace-nowrap">${esc(tag)}</strong><span class="shrink-0 whitespace-nowrap">&middot; ${esc(rm.dt)}</span><span class="hidden sm:inline truncate">&middot; ${esc(rm.badge)}</span></span>
        <span class="upd-rel-cnt font-mono text-xs tabular-nums shrink-0">${relRows.length}</span>
      </button>`;
    if(open){
      html += '<div class="upd-entry-list">' + relRows.map(u => {
        const on = u.id === selectedUpdId;
        const nonWide = u.ids.filter(x => x !== 'PORTFOLIO_WIDE');
        const syms = u.ids.includes('PORTFOLIO_WIDE')
          ? (nonWide.length ? `All ${DATA_PORT.length} (focus: ${updShortSymOnly(nonWide[0])}${nonWide.length > 1 ? ' +' + (nonWide.length - 1) : ''})` : `All ${DATA_PORT.length} Candidates`)
          : (u.ids.slice(0, 2).map(updShortSymOnly).join(', ') + (u.ids.length > 2 ? ` +${u.ids.length - 2}` : ''));
        const subN = parseUpdateSubFindings(u.post, u.sv || []).items.length || 1;
        return `<button type="button" aria-current="${on ? 'true' : 'false'}" data-select-upd="${esc(u.id)}" class="upd-entry-btn w-full text-left block pl-3.5 pr-3 py-2.5 cursor-pointer space-y-1.5">
          <span class="flex items-center justify-between gap-1.5">
            <span class="flex items-center gap-1.5 min-w-0">${updScopeBadge(u.sc, true)} ${updCatChip(u.cat)}</span>
            <span class="upd-entry-meta font-mono text-xs text-[var(--muted-foreground)] shrink-0">${esc(u.dt.slice(5))}</span>
          </span>
          <span class="block text-xs font-semibold text-[var(--foreground)] leading-snug line-clamp-2">${esc(u.shdr || humanizeUpdateProse(u.hdr))}</span>
          <span class="upd-entry-meta flex items-center justify-between gap-2 font-mono text-xs text-[var(--muted-foreground)]">
            <span class="truncate">${esc(syms)}</span>
            <span class="shrink-0">${subN} ${subN === 1 ? 'finding' : 'findings'} &middot; ${u.srcs.length} ${u.srcs.length === 1 ? 'source' : 'sources'}</span>
          </span>
        </button>`;
      }).join('') + '</div>';
    }
    html += '</div>';
  });
  listEl.innerHTML = html;
  renderUpdateDetail(rows);
  if(typeof syncActiveTabHighlights === 'function' && typeof activeTab !== 'undefined' && activeTab === 'updates') syncActiveTabHighlights('updates');
}

function renderUpdatesLog(){
  renderHomeReleaseDigest();
  renderUpdatesWorkbench();
}

function selectUpdate(id, userClick=false){
  selectedUpdId = id;
  const hit = (DATA_UPDATES || []).find(u => u.id === id);
  if(hit) expandedUpdReleases[hit.tag] = true;
  renderUpdatesWorkbench();
  if(typeof scrollRowInPane === 'function') scrollRowInPane('upd-list', '[data-select-upd="' + id + '"]');
  if(userClick){
    commitHistory('replace');
    scrollViewportTo('upd-detail', true);
  }
}

function resetUpdatesFilters(redraw=true){
  activeUpdScope = 'ALL';
  activeUpdRel = 'ALL';
  activeUpdCat = 'ALL';
  updReturnDossier = '';
  updReturnTab = '';
  updSubMode = 'auto';
  initDefaultExpandedReleases();
  if(typeof DATA_UPDATES !== 'undefined' && DATA_UPDATES.length) selectedUpdId = DATA_UPDATES[0].id;
  setValOf('upd-search', '');
  setValOf('upd-release', 'ALL');
  setValOf('upd-cat', 'ALL');
  if(redraw) renderUpdatesWorkbench();
}

function jumpToUpdates(query, updateHash=true, fromDossier='', fromTab=''){
  activeUpdScope = 'ALL';
  activeUpdCat = 'ALL';
  activeUpdRel = 'ALL';
  clearClosedReleaseOverrides();
  if(fromDossier){ updReturnDossier = fromDossier; updReturnTab = fromTab || 'dossiers'; }
  else { updReturnDossier = ''; updReturnTab = ''; }
  const rawQ = String(query || '').trim();
  const exactUpd = rawQ ? (DATA_UPDATES || []).find(u => u.id === rawQ) : null;
  if(exactUpd){
    setValOf('upd-search', '');
    selectedUpdId = exactUpd.id;
    expandedUpdReleases[exactUpd.tag] = true;
  } else {
    setValOf('upd-search', rawQ);
    const matching = getFilteredUpdates();
    if(matching.length){
      selectedUpdId = matching[0].id;
      expandedUpdReleases[matching[0].tag] = true;
    }
  }
  const targetH = rawQ ? ('#updates/' + encodeURIComponent(rawQ)) : '#updates';
  if(activeTab === 'updates'){
    renderUpdatesWorkbench();
    scrollViewportTo(exactUpd ? 'upd-detail' : 'upd-filter-bar', true);
    if(updateHash) commitHistory('push', targetH);
    return;
  }
  pendingScrollId = exactUpd ? 'upd-detail' : 'upd-filter-bar';
  switchTab('updates', updateHash ? 'push' : 'none', targetH);
}
"""
