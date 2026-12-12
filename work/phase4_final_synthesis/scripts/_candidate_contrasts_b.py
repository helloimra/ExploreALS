"""Excluded-regimen summaries (16 DROP IDs), 9-row contrast matrix, and invariant builder for ExploreALS."""
from __future__ import annotations

import re

from _candidate_contrasts_a import CANDIDATE_EDGES_ACTIVE, CANDIDATE_LENSES, EDGE_ROLE_LABELS, LENS_DEFS
from _public_taxonomy import sanitize_public_prose
from carbon_als.accessions import legacy_to_accession, translate_legacy_tokens_in_prose

CANDIDATE_EDGES_DROPS: dict[str, tuple[str, str]] = {
    "C004": ("FALSIFIED_TRAP", "Phase 3 trial NCT00349622 (N=513) halted intravenous ceftriaxone early for futility (ALSFRS-R p=0.237; survival HR=0.90, p=0.415) with 12.1% biliary serious adverse events despite ursodiol. Human CSF exposure (2-6 uM) falls short of >10 uM ChEMBL EAAT2 potency, and human ALS SLC1A2 loss is regional (reactive cervical astrocytes vs. null cortex and lumbar cord). This exclusion applies strictly to IV ceftriaxone, distinct from catalytic EAAT2 enhancers."),
    "C008": ("FALSIFIED_TRAP", "Oral memantine failed three placebo-controlled ALS trials: Phase 3 MND-SMART (n=355, p=0.36), double-dose 40 mg/day Phase 2b TAME (n=83 analyzed, p=0.94, blood biomarkers null), and MEDALS (p=0.53). Because these regimens achieved pharmacologically plausible CSF levels (0.25-1.2 uM) without slowing decline, tested oral memantine regimens are clinically refuted."),
    "C009": ("FALSIFIED_TRAP", "Oral trazodone at 200 mg/day proved futile in Phase 3 MND-SMART (n=355, p=0.24), where dose-limiting 5-HT2A/alpha1 sedation and anorectic metabolite mCPP cap modeled unbound brain exposure 71- to 330-fold below 20-40 uM stress-response assays. Negative Phase 2/3 HEALEY outcomes with selective eIF2B activators ABBV-CLS-7262 and DNL343 further weigh against this pathway."),
    "C010": ("FALSIFIED_TRAP", "At 16 mg/day, human total CSF ropinirole (18-68.7 nM; unbound lower) sits 14.6- to 55.6-fold below 1 uM neurite assays and 146- to 556-fold below 10 uM TDP-43 rescue, with minimum sporadic ALS efficacy concentration unestablished. Absent spinal DRD3, sporadic motor-neuron harm (-0.69 days, FDR=0.021), null randomized ROPALS (p=0.533), and EXPERTS-ALS blood-NfL futility deprioritize this tested oral regimen."),
    "C012": ("FALSIFIED_TRAP", "In Phase 2 trial NCT03019419 (N=65), oral perampanel at 8 mg/day significantly worsened 48-week ALSFRS-R decline by 8.4 points (p=0.0145) while elevating serious adverse events (p=0.048). High dropout (only 33% completed 8 mg/day and 64% completed 4 mg/day versus 82% on placebo) and null 4 mg/day results (p=0.148) refute studied oral perampanel regimens."),
    "DN-13": ("FALSIFIED_TRAP", "Postmortem MAOB elevation in spatial and cortical tissue reflects reactive astrogliosis rather than primary neuronal drive. Selective irreversible MAO-B inhibitors achieving over 85-90% PET-confirmed brain occupancy failed three double-blind placebo-controlled ALS trials and one open-label study."),
    "DN-15": ("FALSIFIED_TRAP", "Deprioritized as tested oral regimens: lamotrigine missed screen significance (+0.90 days, FDR=0.070) and showed neither CSF amino-acid lowering nor clinical benefit at 300 mg/day (Ryberg 2003, N=30, PMID:12807386) or 100 mg/day (Eisen 1993, N=67). Comparator oral sodium-channel blockers mexiletine (N=60) and flecainide (N=54) likewise failed to slow ALSFRS-R decline."),
    "DN-16": ("FALSIFIED_TRAP", "Fixed-dose three-drug Triumeq stopped early for survival futility in Phase 3 LIGHTHOUSE II (NCT05193994, N=419), though that regimen does not isolate dolutegravir alone. Single-agent dolutegravir faces a 58- to 263-fold measured human HIV CSF exposure deficit (9.5-42.9 nM, PMID:24944232), and autonomous human LINE-1 encodes no integrase, deprioritizing tested dolutegravir regimens."),
    "DN-18": ("FALSIFIED_TRAP", "Coenzyme Q10 missed screen significance (+0.74 days, FDR=0.183) and failed to show benefit in Phase 2 QALS at 2,700 mg/day (NCT00243932, Stage 2 n=150), where oral absorption plateaued. Primary analysis (p=0.14) was inconclusive after imputing Month-9 deaths as zero, whereas prespecified mortality sensitivity crossed formal futility (p=0.025 vs. 0.10), deprioritizing tested oral CoQ10."),
    "C011": ("FALSIFIED_TRAP", "Active OAT3/MRP4 blood-brain efflux and 91-99% albumin binding restrict modeled unbound CNS furosemide to below 1-5 nM, over 1,000- to 5,800-fold below human NKCC1 potency (5.15-5.82 uM, zero ALS trials as of Dec 2026). Furosemide also counterproductively inhibits already-depleted neuronal chloride extruder KCC2 and carbonic anhydrases while impairing human spinal inhibition."),
    "C021": ("FALSIFIED_TRAP", "Under studied oral regimens (unresolved bioavailability and CNS ceiling), total plasma icerguastat peaked at 61.0 nM geometric mean in ALS and 35.2 nM arithmetic mean in healthy volunteers, 41- to 71-fold below 2.5 uM. Modeled unbound brain levels (~5-20 nM) left GDF15 and ALSFRS-R null alongside elevated falls (8/34 vs. 0/17, p=0.0405) and 2/34 fatal cardiac arrests (p=0.547)."),
    "S01": ("FALSIFIED_TRAP", "In Talke 1997 (PMID:9356115, N=8 women), post-infusion lumbar CSF dexmedetomidine was 4% +/- 1% of plasma, giving 0.120 nM at the 600 pg/mL target, 20,863-fold below 2.5 uM. Separately, FDA NDA 021038 unbound steady-state plasma spans 0.081-0.410 nM at 94% binding (6,091- to 30,907-fold gap; cross-study 3-5% CSF projection 0.205-0.342 nM), capped by alpha-2A sedation and hypotension."),
    "S03": ("FALSIFIED_TRAP", "Active mycophenolic acid is 97% albumin-bound and faces a modeled 45- to 165-fold unbound CNS exposure deficit (15-55 nM versus the 2.5 uM screen) at transplant dosing ceilings. It also carries FDA Boxed Warnings for infection and malignancy, progressive multifocal leukoencephalopathy risk, and zero responders across 31 patients in four-drug ALS testing (p=0.20)."),
    "S04": ("FALSIFIED_TRAP", "Extensive lysosomal lipid trapping restricts modeled unbound brain tamoxifen and active metabolites to 3-15 nM (Lien 1991), 165- to 800-fold below the 2.5 uM phospholipidosis screening regime. Clinical ALS testing recorded two pulmonary embolisms and three deep-vein thromboses across 38 recipients (PMID:31608711) alongside null 12-month efficacy outcomes."),
    "S05": ("FALSIFIED_TRAP", "Farnesyltransferase inhibitors lonafarnib and tipifarnib face modeled unbound brain exposure deficits (2-13 nM versus 70-500 nM cellular lonafarnib potency) alongside ALS-hostile weight loss (37% in progeria), gastrointestinal toxicity, and myelosuppression. Mechanistically, inhibiting farnesylation is predicted to block mandatory YKT6 Cys195 lipidation atop TDP-43-induced PTAR1 Exon-2 skipping."),
    "C024": ("FALSIFIED_TRAP", "Subcutaneous pegcetacoplan (1,080 mg twice weekly, ~43.5 kDa) missed Week-52 primary CAFS (rank difference -3.0, p=0.72) in Phase 2 MERIDIAN (NCT04579666, N=247), while exploratory secondary ALSAQ-40 worsened (+6.5 points, nominal p=0.0069; formal hierarchical testing stopped at primary failure). Along with negative systemic C5 trials ravulizumab and zilucoplan, this closes the case for tested systemic complement regimens."),
}

KEY_MECHANISTIC_CONTRASTS_9: list[dict[str, object]] = [
    {"ids": ["S06"], "domain": "Axonal SARM1 Allostery", "naive": "Orthosteric SARM1 inhibitors act uniformly, SIR2501 closes allostery, and plasma/bulk cADPR measures motor-axon SARM1.", "finding": "Base-exchange prodrugs (such as LY3873862, ALS Phase 1 pre-enrollment as of Dec 2026) bridge three TIR chains and trigger sub-inhibitory activation across all 122 tested analogs (median 8.6-fold shift, PDB 9TZY; PMID:42380237). Meanwhile, undisclosed SIR2501 leaves Cys311 covalency open, and over 90% of healthy-volunteer plasma cADPR is modeled as ecto-CD38-derived (PMID:32087251).", "gate": "Verify Cys311Ala selectivity for non-covalent ARM-TIR stabilizers, exclude rare gain-of-function carriers (<1%), and pair CD38 counter-screens with unbound CSF trough exposure and neuron-derived vesicle cADPR:NAD+ ratios."},
    {"ids": ["C006", "C005", "C012"], "domain": "Kv7.2 Isoform & Disease-Stage Shift", "naive": "Oral Kv7 openers fully rescue KCNQ2 loss, exploratory Intron-4/5 windows clear off-target safety, and late AMPA blockade helps.", "finding": "ER-retained KCNQ2-DeltaE5 excises the Trp236 opener pocket (PDB 7CR2), imposing a surface-density ceiling on small-molecule Kv7 openers. Off-target and wild-type enhancer screens exclude several Intron-4/5 designs (including Joseph ASO 2 with 65 pre-mRNA hits and ASO 9 with a -4.31% enhancer shift), leaving clean Window #5 and trimmed Window #4 as leads. In symptomatic ALS, high-dose AMPA blockade (8 mg/day perampanel) worsened ALSFRS-R decline (-8.4 points, p=0.015).", "gate": "Benchmark Intron-5 Window #5 and trimmed Window #4 head-to-head against intact ASO 13, shifted 16-mer ASO 9, and smKCNQ2 (PMID:41174170), pairing wild-type interneuron and DRG safety screens with cortical SICI, axonal SDTC, and CSF NPTX2 stratification."},
    {"ids": ["C001", "C002"], "domain": "Cortical Paradox & Target Engagement", "naive": "High bulk cortical STMN2 RNA refutes loss, Day-421 ANQUR open-label extension NfL proves 10 mg monotherapy, and rs12608932 A/A exempts UNC13A.", "finding": "Stable polyadenylated truncated STMN2 inflates whole-gene cortical RNA despite a 28% protein loss in C9-FTD cortex (p=0.014). In Phase 1 ANQUR (extension ongoing as of Dec 2026, CONQUR IND cleared), QRL-201 cut pNfH by 46% at 3 mg versus ~5% at 10 mg, while extension NfL drops (-36%) mix washout, lag, and 41/52 attrition. Separately, Keuss 2026 restored human neuronal synapses independently of STMN2 and KCNQ2 (citing an earlier mouse-culture >30% UNC13A protein threshold; human minimum unmeasured).", "gate": "Pair strand-specific CSF exposure, neuron-derived vesicle and secretome target engagement, and 16- to 24-week pNfH readouts across rs12973192 and rs12608932 genotypes, keeping intrathecal ASO loading within 3 mg per strand (6-9 mg total) with motor-cortex gradient checks."},
    {"ids": ["S07"], "domain": "Biofluid Assay Calibration", "naive": "Clinical TRICALS risk, shotgun CSF MS, or uncalibrated commercial pg/mL cutoffs can substitute directly for MIROCALS BioVendor ELISA CSF pNfH <=3,700 pg/mL.", "finding": "In MIROCALS (N=220; unadjusted HR=0.81, p=0.33), clinical TRICALS risk shares only 12.7% variance with CSF pNfH and carries weaker treatment-interaction information (PMID:42836993). Commercial pNfH immunoassays differ 1.8- to 4.5-fold (while tryptic mass spectrometry correlates poorly at r=0.28), and dual-agent ALSTARS (N=137, IL-2 plus CTLA4-Ig) stratifies by serum NfL rather than testing single-agent IL-2.", "gate": "Run CLSI EP09c Passing-Bablok bridging (N>=40 paired CSFs) to the MIROCALS BioVendor 3,700 pg/mL cutoff (~79th percentile; zero deaths occurred below 750 pg/mL), followed by an event-driven Phase 3 trial (247 deaths, HR=0.70)."},
    {"ids": ["C007"], "domain": "Vascular Isoform, Cys327 & RNA Shuttle", "naive": "Pan-ST2 mAbs, nuclear Intron-8 gapmers, or FcRn-ablated (IHH-mutated) sweeping antibodies cleanly validate and silence CNS endothelial sST2.", "finding": "Nuclear Intron-8 gapmers and Exon-8 splice-donor masking inadvertently deplete protective membrane ST2L, while terminal hypoxia and ventilatory strain spike endothelial sST2 3- to 20-fold. Structurally, PDB 4KC3 leaves sequence-deduced Cys327 unpaired (324-SKECF-328, resembling SLC3A2), and catalytic antibody sweeping requires intact pH-6.0 FcRn salvage.", "gate": "Verify normoxic CSF sST2 (oximetry-confirmed FVC>=80%), isolated microvessel sST2-to-ST2L ratios, and protective versus decoy roles in neurovascular tri-cultures before advancing intrathecal CD98hc/TfR1-shuttled sST2 siRNA or Intron-8 polyadenylation-site steric SSO Window #1."},
    {"ids": ["DN-04", "DN-01", "DN-05", "DN-02"], "domain": "Cryptic Splicing, LNA Off-Targets & NMD Assay Gap", "naive": "16-nt LNA ASOs and 3-exon minigenes cleanly model human intrathecal cryptic-exon NMD rescue.", "finding": "In ATG4B, shifting intrathecal 2'-MOE Window #2 ten bases upstream of 16-nt LNA ASO 3J eliminates all spliced, splice-site, and constrained-gene off-target flags (from 10, 18, and 5 down to zero). In CELF5 (PMID:40672339) and KALRN (PMID:42234776), premature stops sit 18 and 32 nucleotides upstream of the next splice junction, letting 3-exon minigenes evade exon-junction-complex NMD.", "gate": "Run early pre-inclusion cervical motor-neuron BaseScope across all four targets alongside endogenous multi-exon long-read phasing. Assays must verify CELF5 Exon-5 sparing and micro-intron limits, PRUNE2 Exon 11-12 junction identity, and KALRN Intron-53 spinal versus cortical penetrance."},
    {"ids": ["C022", "C015", "C023"], "domain": "Mendelian Isoforms & chr14q12 Direction", "naive": "Intron-9 3'SS blockers or gapmers boost DNAJB2a, chr14q12 SCFD1 acts unidirectionally across glia and MNs, and cis-Golgi SNAREs are co-druggable.", "finding": "DNAJB2 shows no TDP-43 cryptic splicing, all 25 pathogenic ClinVar variants map to shared Exons 2-9, and blocking the Intron-9 acceptor forces ER-bound DNAJB2b. At chr14q12, G2E3 Alu windows fail exact off-target safety while risk allele rs229143-A shows opposite SCFD1 expression in motor neurons (+0.048) versus microglia (-0.22 to -0.31, PMID:43045849). Meanwhile, rare ALS variant YKT6 p.Tyr64Cys widens the Longin lipid cavity by 85 cubic angstroms in rat PDB 3KYQ.", "gate": "Restrict DNAJB2 steric oligonucleotides to internal Intron-9 regulatory motifs (with DNAJB2b 3'-UTR counter-screens against AAV-DNAJB2a), run allele-specific motor-neuron and microglial chr14q12 editing, and limit YKT6 chemistry to Cys195-retaining stabilizers."},
    {"ids": ["C017", "C019"], "domain": "Glial Biomarkers & CNS TYK2/JAK1 Selectivity", "naive": "Elevated CSF CHIT1/GPNMB are drug targets or mimic-specific diagnostics, and 4 mg oral Baricitinib translates 2.5 uM rescue.", "finding": "Natural CHIT1 loss (rs3831317) leaves ALS progression unchanged and GPNMB is neuroprotective, while CSF CXCL10 shows no ALS elevation after plate adjustment (p=0.643). Oral baricitinib (2-4 mg daily) reaches only 3.80 nM CSF against ~90% modeled peripheral JAK2 occupancy with venous clots and flat CSF NfL in NADALS, while human CRISPRi separates microglial TYK2 suppression from JAK1-knockdown VCAM1+ reactive-astrocyte induction (PMID:36303069).", "gate": "Test exposure-verified, brain-penetrant JAK2-sparing TYK2-selective versus dual TYK2/JAK1 inhibitors in TDP-43-stressed motor-neuron and microglia co-cultures, pairing a reactive-astrocyte induction counter-screen with neuronal TBK1-PSMB8 TDP-43 clearance checks (Sakai 2026, PMID:42834122) before any thrombosis-screened Phase 2 trial."},
    {"ids": ["S01", "S02", "S05", "S08"], "domain": "In Vitro Exposure Margins, Unreported RCTs & Photolysis", "naive": "2.5 uM screen hits translate orally, NCT04082832 proved CuATSM RCT failure, and a -3.60-day screen survival drop refutes methylcobalamin.", "finding": "Dexmedetomidine fails CNS exposure by over 6,000-fold (Talke 1997 lumbar CSF is 4% +/- 1% of plasma in N=8 women, PMID:9356115; FDA NDA 021038 unbound plasma is 0.081-0.410 nM, cross-study CSF projection >7,300-fold below 2.5 uM), and farnesyltransferase inhibitors are predicted to disrupt YKT6 lipidation. CuATSM trials NCT04082832 and NCT04313166 (N=55) have no posted outcomes as of Dec 2026 alongside a null small autopsy series. Meanwhile, blue-light cobalt-carbon photolysis plausibly explains methylcobalamin's negative screen score despite positive Phase 3 JETALS (+1.97 ALSFRS-R points, p=0.012).", "gate": "Enforce unbound human CNS exposure margins, registry-verified clinical trial status, and dark-versus-light photolability controls across all phenotypic screen hits."},
]


def build_edges_and_lenses(port_rows: list[dict[str, str]]) -> tuple[dict[str, dict[str, str]], list[dict[str, object]], list[dict[str, object]]]:
    all_edges = {**CANDIDATE_EDGES_ACTIVE, **CANDIDATE_EDGES_DROPS}
    port_ids = {r["portfolio_id"] for r in port_rows}
    drop_ids = [r["portfolio_id"] for r in port_rows if r["decision"] == "DROP"]
    assert set(CANDIDATE_EDGES_ACTIVE).isdisjoint(CANDIDATE_EDGES_DROPS) and set(all_edges) == port_ids, f"Edge IDs != {len(port_rows)} portfolio IDs"
    assert set(CANDIDATE_EDGES_DROPS) == set(drop_ids) and len(drop_ids) == 16, f"Drop edge partition != 16 DROP rows: {len(drop_ids)}"
    role_counts = {k: sum(1 for rk, _ in all_edges.values() if rk == k) for k in EDGE_ROLE_LABELS}
    assert role_counts == {"MECHANISTIC_EDGE": 9, "CROWDED_MULTIPLEX": 2, "HIGH_HURDLE_WATCHLIST": 16, "TIER4_PARKED_WATCHLIST": 8, "BENCHMARK_CALIBRATOR": 7, "FALSIFIED_TRAP": 16}, role_counts

    lens_map = {**CANDIDATE_LENSES, "FALSIFIED_TRAPS": drop_ids}
    union_non_all = set().union(*lens_map.values())
    assert union_non_all == port_ids, f"Lens union missing IDs: {port_ids - union_non_all}"
    lenses_out: list[dict[str, object]] = []
    for lk, llbl in LENS_DEFS:
        ids = [r["portfolio_id"] for r in port_rows] if lk == "ALL" else lens_map[lk]
        assert int(llbl.rsplit("·", 1)[1].strip()) == len(ids), f"Lens count label mismatch on {lk}: {llbl} vs {len(ids)}"
        lenses_out.append({"k": lk, "lbl": llbl, "ids": [legacy_to_accession(x) for x in ids]})

    bench_sub_labels = {
        "C013": "APPROVED STANDARD-OF-CARE & ASSAY BENCHMARK",
        "S08": "APPROVED STANDARD-OF-CARE & ASSAY BENCHMARK",
        "C003": "WITHDRAWN DRUG: HUMAN KV7 PHARMACODYNAMIC REFERENCE",
        "C017": "CANDIDATE CLINICAL-CSF STAGING & GLIAL PD PANEL (VALIDATION PENDING)",
        "DN-10": "CANDIDATE CSF PROTEOMIC MARKER (PRE-VALIDATION)",
        "DN-11": "CANDIDATE CSF PROTEOMIC MARKER (PRE-VALIDATION)",
        "DN-12": "CANDIDATE CSF PROTEOMIC MARKER (PRE-VALIDATION)",
    }
    rk_fmt: dict[str, str] = {
        **{f"rk_{r['portfolio_id'].replace('-', '_')}": str(r["unified_rank"]) for r in port_rows},
        "n_port": str(len(port_rows)),
    }
    _rk_tok_re = re.compile(r"\{(rk_[A-Za-z0-9_]+|n_port)\}")

    def _interp_ranks(raw: str) -> str:
        return _rk_tok_re.sub(lambda m: rk_fmt[m.group(1)], raw)

    edges_out: dict[str, dict[str, str]] = {}
    for pid, (rk, txt) in all_edges.items():
        clean_txt = sanitize_public_prose(translate_legacy_tokens_in_prose(_interp_ranks(txt)))
        wcnt = len(clean_txt.split())
        assert 14 <= wcnt <= 68, f"{pid}: edge_text word count {wcnt} out of bounds: {clean_txt}"
        elbl = bench_sub_labels.get(pid, EDGE_ROLE_LABELS[rk])
        edges_out[legacy_to_accession(pid)] = {"edge_kind": rk, "edge_label": elbl, "edge_text": clean_txt}

    contrasts_out: list[dict[str, object]] = [
        {
            "ids": [legacy_to_accession(str(x)) for x in row["ids"]],  # type: ignore[union-attr]
            "domain": sanitize_public_prose(translate_legacy_tokens_in_prose(_interp_ranks(str(row["domain"])))),
            "naive": sanitize_public_prose(translate_legacy_tokens_in_prose(_interp_ranks(str(row["naive"])))),
            "finding": sanitize_public_prose(translate_legacy_tokens_in_prose(_interp_ranks(str(row["finding"])))),
            "gate": sanitize_public_prose(translate_legacy_tokens_in_prose(_interp_ranks(str(row["gate"])))),
        }
        for row in KEY_MECHANISTIC_CONTRASTS_9
    ]

    blob = " ".join([*(v["edge_text"] for v in edges_out.values()), *(str(r) for r in contrasts_out)])
    assert not re.search(r"exploreals|\bD003\b|\bD045\b|\bDS045\b|Phase\s*3A|/100|Cytosolic\s+vs\.\s+ER|Tab\s+3\s+#\d+", blob, re.I), "Banned token in contrasts!"
    assert not re.search(r"(?<!gnomAD\s)(?<!AlphaGenome\s)(?<!Targets\s)\bv[1-9]\.[0-9]", blob), "Internal release version tag leaked in evergreen contrasts!"
    assert not re.search(r"\b(?:Stepped\s+down|Arm\s+A/B\s+unbundling|supersedes\s+earlier|replacing\s+retired|remain\s+retired|Elevated\s+within|Added\s+in\s+Tier|Adjudicated\s+in\s+Tier)\b", blob, re.I), "Changelog verb leaked in evergreen contrasts!"
    assert not re.search(r"\b\d+v\d+\b|->", blob), "Telegraphic shorthand (NvM or ->) leaked in triage cards/contrasts!"
    assert not re.search(r"(?<!Window\s)(?<!Windows\s)#[1-9]\s*[-–]\s*#[1-9]", blob), "Unexplained bare window range (#a-#b) in contrasts!"
    assert not re.search(r"\$\s*\d|\b(?:USD|capital|dollar|dollars|cheap|expensive|budget|fund|funds|funding|funded|cost|costs|evoi)\b", blob, re.I), "Financial token in contrasts!"
    return edges_out, lenses_out, contrasts_out
