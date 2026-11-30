"""Falsified candidate trap summaries (25 DROP IDs), 9-row contrast matrix, and strict invariant builder for CarbonALS."""
from __future__ import annotations

import re

from _candidate_contrasts_a import CANDIDATE_EDGES_ACTIVE, CANDIDATE_LENSES, EDGE_ROLE_LABELS, LENS_DEFS
from _public_taxonomy import sanitize_public_prose
from carbon_als.accessions import legacy_to_accession, translate_legacy_tokens_in_prose

CANDIDATE_EDGES_DROPS: dict[str, tuple[str, str]] = {
    "C004": ("FALSIFIED_TRAP", "Phase 3 Stage 3 futility in 513 ALS patients (p=0.237; survival HR=0.90, p=0.415) with 12.1% biliary SAEs, >10 uM ChEMBL EAAT2 EC50 vs 2-6 uM CSF, and no statistically detected ALS astrocyte/spinal SLC1A2 mRNA deficit."),
    "C008": ("FALSIFIED_TRAP", "Consistent clinical futility across 3 placebo-controlled ALS RCTs, including Phase 3 MND-SMART (n=355 Stage 2, p=0.36), Phase 2b TAME (40 mg/d, n=83 LME analyzed / N=52 completers [32 memantine, 20 placebo], Table 2 p=0.94 & Table 3 blood markers null), and MEDALS (p=0.53; plus 2 non-placebo studies), at ~0.25-1.2 uM CSF refutes tested oral memantine regimens."),
    "C009": ("FALSIFIED_TRAP", "Phase 3 MND-SMART 200 mg/d futility (n=355 Stage 2, p=0.24), a 71-330x [MODEL_PRIOR] unbound brain PK deficit vs 20-40 uM ISR rescue (5-HT2A/alpha1 sedation + mCPP anorexia), and negative HEALEY outcomes with selective eIF2B activators ABBV-CLS-7262/DNL343."),
    "C010": ("FALSIFIED_TRAP", "At the 16 mg/d protocol maximum (0 AE dose reductions/discontinuations), human CSF (Table S3 68.7 nM / Discussion ~18 nM) sits conditionally 14.6-55.6x below 1 uM neurite/caspase precedent & 146-556x below 10 uM TARDBP-M337V Fig. 3F MEA rescue (sALS SREBP2 & Figs. 3A-D doses unestablished; 0% spinal DRD3), with sALS iPSC-MN harm (-0.69d, FDR=0.021), null ROPALS (+1.46, Fig. 3A / Table D1 p=0.533), & Ph2a EXPERTS-ALS NfL stop."),
    "C012": ("FALSIFIED_TRAP", "Phase 2 RCT NCT03019419 (N=65 ITT) showed 48-wk ALSFRS-R worsening at 8 mg/d (-8.4 pts, p=0.0145; 4 mg/d p=0.148; completion 33% [8 mg] & 64% [4 mg] vs 82% placebo, SAE p=0.048; talampanel nonsignificant trend), refuting studied oral perampanel regimens."),
    "DN-13": ("FALSIFIED_TRAP", "Postmortem MAOB Visium/homogenate elevation is consistent with reactive astrogliosis rather than neuronal drive, and PET-saturated (>85-90% in N=3 HV) selective MAO-B inhibitors failed three double-blind placebo-controlled ALS RCTs plus one open-label trial."),
    "DN-15": ("FALSIFIED_TRAP", "Sub-FDR 2.5 uM iPSC-MN survival (+0.90d, FDR=0.070) failed human ALS CSF glutamate/amino-acid & 4-scale clinical testing at 300 mg/d (Ryberg 2003 PMID:12807386, N=30 crossover completers) alongside 100 mg/d Eisen 1993 (N=67), while neither mexiletine (N=60; reduced cramps) nor flecainide (N=54; secondary NI p=0.02) slowed ALSFRS-R decline."),
    "DN-16": ("FALSIFIED_TRAP", "Fixed-dose three-drug Triumeq failed survival in Phase 3 LIGHTHOUSE II (NCT05193994, N=419; does not isolate dolutegravir alone), while single-agent dolutegravir faces a 58-263x measured HIV total CSF PK gap (9.5-42.9 nM, PMID:24944232) and zero LINE-1 integrase."),
    "DN-18": ("FALSIFIED_TRAP", "Sub-FDR 2.5 uM survival (+0.74d, FDR=0.183) failed in Phase II QALS at 2,700 mg/d (NCT00243932, Stage 2 n=150: primary p=0.14 from 1 CoQ10 vs 5 placebo Month-9 deaths coded 0; death=16 sensitivity p=0.025 < 0.10 futile; Table 2 GI plateau)."),
    "C011": ("FALSIFIED_TRAP", "Organic-anion OAT3/MRP4 efflux and 91-99% albumin binding create a >1,000-5,800x [MODEL_PRIOR] unbound CNS gap (<1-5 nM vs 5.15-5.82 uM human hNKCC1 IC50; 0 ALS RCTs) while co-inhibiting depleted KCC2/CA1-2 and spinal D1 Ia/sural inhibition."),
    "C021": ("FALSIFIED_TRAP", "Under studied oral regimens (CL/F=580-1,388 L/h; oral bioavailability & CNS ceiling unresolved), total plasma Cmax was geometric mean 61.0 nM in ALS and arithmetic mean 35.2 nM in HV (50 mg MAD Dose 2, n=6; 41-71x below 2.5 uM; [MODEL_PRIOR] Cu,brain ~5-20 nM, flat GDF15, null ALSFRS-R p=0.92), with 2/34 possibly drug-related (5/34 total) fatal TEAEs."),
    "S01": ("FALSIFIED_TRAP", "In N=8 postoperative women (PMID:9356115; companion CSF pressure PMID:9249114), measured lumbar CSF = 4% +/- 1% of plasma (calculated ~0.09-0.26 nM in study, ~0.21-0.34 nM at ICU Css; >7,300x below 2.5 uM screen) and calculated NDA021038 free plasma (0.081-0.41 nM at 94% binding) are capped by alpha-2A sedation, hypotension, and bradycardia."),
    "S03": ("FALSIFIED_TRAP", "Active mycophenolic acid faces a 45-165-fold [MODEL_PRIOR] unbound CNS deficit (~15-55 nM vs 2.5 uM; 97% bound fu=0.03), carries Boxed/PML warnings, and had 0/31 responders (p=0.20 vs lead-in; 18/31 regimen completers) in 4-drug ALS testing."),
    "S04": ("FALSIFIED_TRAP", "Combined [MODEL_PRIOR] unbound brain tamoxifen+metabolites (~3-15 nM; Lien 1991 lipid trapping) is 165-800-fold below the 2.5 uM screen (plausible cationic-amphiphilic phospholipidosis regime), with 2 PE + 3 DVT events across 38 ALS recipients (PMID:31608711) and null 12-mo trials."),
    "S05": ("FALSIFIED_TRAP", "Lonafarnib/tipifarnib combine a [MODEL_PRIOR] Cu,brain deficit (~2-13 nM vs 70-500 nM lonafarnib IC50) and pediatric progeria 37% weight-loss/GI & oncology myelosuppressive toxicity with predicted antagonism of mandatory YKT6 Cys195 farnesylation atop PTAR1 170-bp Exon-2 skipping."),
    "C024": ("FALSIFIED_TRAP", "Subcutaneous C3 inhibitor pegcetacoplan (~43.5 kDa, unmeasured CSF PK / limited intact-BBB entry expected) missed Week 52 primary CAFS (LS mean rank diff -3.0, p=0.72) and all secondary endpoints in Phase 2 MERIDIAN (NCT04579666, N=247 mITT), matching Ph3 ravulizumab and Ph2/3 zilucoplan futility."),
}

KEY_MECHANISTIC_CONTRASTS_9: list[dict[str, object]] = [
    {"ids": ["S06"], "domain": "Axonal SARM1 Allostery", "naive": "Orthosteric SARM1 inhibitors act uniformly, SIR2501 closes allostery, and plasma/bulk cADPR measures motor-axon SARM1.", "finding": "BEXi prodrugs (LY3873862, HV NCT05492201 / ALS NYR) bridge 3 TIR chains (PDB 9TZY adduct 17; 122/122 sub-IC50 activation with median 8.6x IC50/C_act shift, PMID:42380237), undisclosed SIR2501 leaves Cys311 covalency open, and HV plasma cADPR is >90% ecto-CD38-derived [MODEL_PRIOR, murine KO PMID:32087251].", "gate": "Verify prospective Cys311Ala selectivity for non-covalent inter-protomer ARM-TIR stabilizers, exclude <1% GoF carriers, and pair CD38 counter-screens + unbound CSF trough PK + NDEV cADPR:NAD+."},
    {"ids": ["C006", "C005", "C012"], "domain": "Kv7.2 Isoform & Disease-Stage Shift", "naive": "Oral Kv7 openers fully rescue KCNQ2 loss, exploratory Intron-4/5 windows clear off-target safety, and late AMPA blockade helps.", "finding": "ER-retained KCNQ2dE5 excises Trp236 (PDB 7CR2, imposing a surface-density opener ceiling; WO2023102548A1 / WO2024206195A1); earlier KCNQ2 Splice Windows #1-#3 remain retired (Window #3 Fail PPA2 + 3/3 WT ISE; Window #1 Fail 14 PC 18-mer genes; Window #2 Warn PTCH1), Joseph ASO 2 fails 65 pre-mRNA 0-mm hits and ASO 9 hits -4.31% WT ISE, promoting Pass-Clean anchor Window #5 chr20:63442048-63442065(-) (WT-safe -0.35%, 341 bp downstream, max AVI=4.98) & ASO 13 trim Window #4; 8 mg Perampanel worsened ALSFRS-R (-8.4 pts, p=0.015).", "gate": "Benchmark promoted Clean anchor Window #5 & ASO 13 trim Window #4 head-to-head against intact ASO 13, shifted 16-mer ASO 9 (chr20:63442383-63442398(-)), and smKCNQ2 (PMID:41174170) with WT PV+/DRG counter-screens + companion TMS SICI/SDTC & CSF NPTX2 stratification."},
    {"ids": ["C001", "C002"], "domain": "Cortical Paradox & Multiplex TE", "naive": "High bulk cortical STMN2 RNA refutes loss, Day-421 ANQUR OLE NfL proves 10 mg monotherapy, and rs12608932 A/A exempts UNC13A.", "finding": "Polyadenylated tSTMN2 inflates cortical RNA vs -28% protein (p=0.014, n=20 C9-FTD); QRL-201 ANQUR (completed DRF + ongoing OLE; CONQUR IND) dissociated 3 mg (-46%) vs 10 mg (~5%) pNfH (Day-253 10 mg ALSFRS-R excluded top NfL tertile) while 10mg->3mg OLE NfL (-36%) co-reflects washout, lag & 41/52 attrition; Keuss 2026 rescued human MN synapses (>30% UNC13A) independently of STMN2 & KCNQ2.", "gate": "Pair 3-layer per-target PK + NDEV-dPCR/secretome TE + >=16-24 wk pNfH PD with total intrathecal ASO dose targeting (EC80<=3 mg/strand = 6-9.0 mg; BA4 gradient checked) across rs12973192/rs12608932."},
    {"ids": ["S07"], "domain": "Biofluid Assay Calibration", "naive": "Clinical TRICALS risk, shotgun CSF MS, or uncalibrated commercial pg/mL cutoffs can substitute directly for MIROCALS BioVendor ELISA CSF pNfH <=3,700 pg/mL.", "finding": "MIROCALS (N=220, unadjusted ITT HR=0.81 p=0.33) & Al Khleifat 2026 (PMID:42836993) show TRICALS shares r^2=12.7% with CSF pNfH (nested pNfH x trt dChi2=14.24 vs TRICALS x trt 4.76), pNfH immunoassays span ~1.8x-4.5x offsets (vs tryptic MS r=0.28 & immunoassay rho=0.64-0.71, PMID:38683209), and ALSTARS (N=137) stratifies 3 serum NfL tiers with dual IL-2 + CTLA4-Ig.", "gate": "Run CLSI EP09c (N>=40) Passing-Bablok bridging to MIROCALS ~79th BioVendor percentile (n=173/220 <=3,700 pg/mL; <750 n=19 had 0 deaths) + event-driven Phase 3 (247 deaths @ HR=0.70, N~650-750)."},
    {"ids": ["C007"], "domain": "Vascular Isoform, Cys327 & RNA Shuttle", "naive": "Pan-ST2 mAbs, nuclear Intron-8 gapmers, or IHH-mutated sweeping antibodies cleanly validate and silence CNS endothelial sST2.", "finding": "Nuclear Intron-8 gapmers & Exon-8 5'SS masking cleave/deplete nascent ST2L; PDB 4KC3 (aa 21-317, 10-Cys/5-SS) leaves sequence-deduced Cys327 in 324-SKECF-328 unpaired (+ SLC3A2 -SKEDF 4/5 match), while catalytic sweeping requires intact pH-6.0 FcRn salvage and ventilatory strain spikes sST2 3-20x.", "gate": "Verify oximetry-confirmed FVC>=80% CSF Simoa + microvessel ddPCR + iPSC tri-culture BBB-protective vs decoy role before IT CD98hc/TfR1-shuttled cytoplasmic sST2 siRNA or Zone 1 PAS 2'-MOE SSO (Window #1 102346045-102346062(+))."},
    {"ids": ["DN-04", "DN-01", "DN-05", "DN-02"], "domain": "Cryptic Splicing, 3J Off-Targets & EJC Gap", "naive": "16-nt LNA ASOs and 3-exon minigenes cleanly model human intrathecal cryptic-exon NMD rescue.", "finding": "In ATG4B (#{rk_DN_01}), IT 2'-MOE Window #2 (-10 bp vs 16-nt 6-LNA ASO 3J) cuts sequence flags from 10/18/5 to 0/0/0; in CELF5 (#{rk_DN_04}, ID-MND clu_25763_+ padj=0.0090, conditional 108-nt frame) & KALRN (#{rk_DN_02}, Intron-53, Guo 2026 PMID:42234776), PTCs sit 18 nt & ~32 nt (<50 nt EJC rule) from the downstream junction so 3-exon minigenes evade EJC-NMD (CELF5 NMD inhibition 24.8%->44.6%, PMID:40672339).", "gate": "Run early pre-inclusion cervical alpha-MN BaseScope ISH across all 4 targets + endogenous multi-exon Nanopore phasing (CELF5 Exon 1-7+ <1-2% Exon-5 skip & <=WT ~2.8% micro-intron; PRUNE2 Exon 11-12 RT-PCR; KALRN Intron-53 spinal vs cortical penetrance)."},
    {"ids": ["C022", "C015", "C023"], "domain": "Mendelian Isoforms & chr14q12 Direction", "naive": "Intron-9 3'SS blockers or gapmers boost DNAJB2a, chr14q12 SCFD1 acts unidirectionally across glia and MNs, and cis-Golgi SNAREs are co-druggable.", "finding": "DNAJB2 has 0/6 TDP-43 cryptic shifts, 25/25 ClinVar P/LP in shared Exons 2-9 vs 0/25 in Zone A, and 3'SS blockade forces DNAJB2b; SuSiE (mean LD R2=0.988; 1000G EUR 96.7% vs AFR 72.7% 1111 purity) pairs rs229143-A with cross-study opposite MN (+0.0476) vs iMGL (-0.2955/-0.2164/-0.3107, PMID:43045849; sALS direction open; G2E3 Alu 0mm fail) SCFD1 associations; YKT6 p.Tyr64Cys (rs138273846, ALS AF=0.183%, AVI=24.53) expands rat PDB 3KYQ's cavity +85 A^3.", "gate": "Restrict DNAJB2 SSOs to internal Intron-9 ISS/IPA competition (chr2:219284988-219285939(+)) + 3'-UTR counter-screens vs AAV-DNAJB2a, run allele-specific MN+iMGL chr14q12 editing, and restrict YKT6 to Cys195-retaining stabilizers."},
    {"ids": ["C017", "C019"], "domain": "Glial Biomarkers & JAK1/TYK2 Unbundling", "naive": "Elevated CSF CHIT1/GPNMB are drug targets or mimic-specific diagnostics, and 4 mg oral Baricitinib translates 2.5 uM rescue.", "finding": "Human ALS CHIT1 KO (rs3831317) is progression-neutral & GPNMB is protective (replicated in UK Dellar CSF DIA while CSF CXCL10 is null plate-adj p=0.643); Arm A/B unbundling retires Arm A oral Baricitinib 2-4 mg QD on CNS PK/VTE limits (3.804 nM CSF -> 15-16% unbound IL-6/IL-2 & 7-11% IFN-alpha vs 90% peripheral TPO-JAK2, 1 PE SAE + 1 DVT AE, 4/9 non-completion, flat NfL/CCL2) while parking untested brain-penetrant JAK2-sparing JAK1/TYK2 Arm B (BHV-8000 PD-only).", "gate": "Test Kp,uu-verified brain-penetrant JAK2-sparing selective JAK1 vs dual TYK2/JAK1 inhibitors in TDP-43-stressed sALS iPSC-MN + microglia co-cultures guarding Sakai 2026 neuronal TBK1->IFN-beta->PSMB8 TDP-43 turnover (PMID:42834122) before any VTE-screened Ph2."},
    {"ids": ["S01", "S02", "S05", "S08"], "domain": "Screen Physics, Unreported RCTs & Photolysis", "naive": "2.5 uM screen hits translate orally, NCT04082832 proved CuATSM RCT failure, and -3.60d refutes Methylcobalamin.", "finding": "Dexmedetomidine (measured lumbar CSF = 4% +/- 1% of plasma in N=8 women, >7,300x calculated CSF gap vs 2.5 uM, PMID:9356115) fails CNS tolerance, FTIs are predicted to impair YKT6 prenylation, CuATSM NCT04082832 (UNKNOWN) & completed N=55 OLE NCT04313166 outcomes remain unreported (no posted ClinicalTrials.gov results; mixed 5v4 ALS-TDP + 1v2 SOD1 autopsy null), and ~450-488 nm Co-C photolysis explains B12's screen drop vs JETALS (N=129 FAS +1.97 pts, p=0.012).", "gate": "Enforce unbound human Kp,uu margins, registry-verified RCT status, and dark-vs-lit photolability controls across all screen hits."},
]


def build_edges_and_lenses(port_rows: list[dict[str, str]]) -> tuple[dict[str, dict[str, str]], list[dict[str, object]], list[dict[str, object]]]:
    all_edges = {**CANDIDATE_EDGES_ACTIVE, **CANDIDATE_EDGES_DROPS}
    port_ids = {r["portfolio_id"] for r in port_rows}
    drop_ids = [r["portfolio_id"] for r in port_rows if r["decision"] == "DROP"]
    assert set(CANDIDATE_EDGES_ACTIVE).isdisjoint(CANDIDATE_EDGES_DROPS) and set(all_edges) == port_ids, "Edge IDs != 55 portfolio IDs"
    assert set(CANDIDATE_EDGES_DROPS) == set(drop_ids) and len(drop_ids) == 16, f"Drop edge partition != 16 DROP rows: {len(drop_ids)}"
    role_counts = {k: sum(1 for rk, _ in all_edges.values() if rk == k) for k in EDGE_ROLE_LABELS}
    assert role_counts == {"MECHANISTIC_EDGE": 9, "CROWDED_MULTIPLEX": 2, "HIGH_HURDLE_WATCHLIST": 15, "TIER4_PARKED_WATCHLIST": 6, "BENCHMARK_CALIBRATOR": 7, "FALSIFIED_TRAP": 16}, role_counts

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
    assert not re.search(r"(?<!Window\s)(?<!Windows\s)#[1-9]\s*[-–]\s*#[1-9]", blob), "Unexplained bare window range (#a-#b) in contrasts!"
    assert not re.search(r"\$\s*\d|\b(?:USD|capital|dollar|dollars|cheap|expensive|budget|fund|funds|funding|funded|cost|costs|evoi)\b", blob, re.I), "Financial token in contrasts!"
    return edges_out, lenses_out, contrasts_out
