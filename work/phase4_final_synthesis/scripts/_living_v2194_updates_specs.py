"""Specifications for ExploreALS v2.19.4 Living Research Log:
  - 4 atomic v2.19.4 entries (UPD-2026-12-22-01 through UPD-2026-12-22-04; 184 -> 188 total)
    adding Conlon 2018 LeafCutter shared-loader hardening plus ROCK1/ROCK2, PDE4B/PDE4D/MIF,
    and ABL1/ABL2 clinical-trial and unbound CNS PK-PD guardrails backed by 4 SHA-256-verified
    Tier-A datasets (RUN-P4-052; 0 standalone admissions, 62 hypotheses unchanged, 0 tier or
    verdict changes, and 0 diffs on all 10 pre-living frozen historical CSVs).
"""
from __future__ import annotations

V2194_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-22-01",
        "date_iso": "2026-12-22",
        "release_tag": "v2.19.4",
        "update_category": "MODEL_REVISION",
        "affected_ids": "PORTFOLIO_WIDE",
        "decision_impact": (
            "Hardens DS_GSE116622_CONLON via shared load_conlon2018_leafcutter() and manifest "
            "guardrails documenting alphabetical LeafCutter sign inversion and Control+SOD1 "
            "pooling, while confirming zero prior public ExploreALS entries were inverted "
            "(0 tier changes)."
        ),
        "headline": "Conlon 2018 LeafCutter Sign-Inversion Loader & Control+SOD1 Pooling Guardrail",
        "prior_state_or_assumption": (
            "DS_GSE116622_CONLON lacked a shared carbon_als.loaders parser and manifest sign "
            "warning, allowing ad-hoc exploratory scripts to read sig.junctions.padj01 naively."
        ),
        "new_evidence_or_revision": (
            "(1) Exact 77/77 Bijection, Alphabetical Sign Inversion & Control+SOD1 Pooling: "
            "Auditing all 77 cerebellum libraries in DS_GSE116622_CONLON (Conlon 2018 "
            "PMID:30003873; LeafCutter Li 2018 PMID:29229983) via exact series-matrix "
            "Sample_description bijection against raw DS_leafcutter.ratios (109,608 rows, 0 "
            "duplicate coordinates; 50,397 sig.junctions rows with 49,793 overlap and 604 "
            "ratios-absent rows led by chrY ZFY/DDX3Y/UTY; 2 internal-k libraries EC22-internal-k "
            "and EC34-internal-k reconciling GEO n=77 vs PMC n=75) confirms published "
            "sig.junctions.padj01 inverts ALShigh (19,352 sig, r=-0.9365 vs pure Control n=6, "
            "91.06% opposite), ALSlow (53 sig, r=-0.9459, 96.23% opposite), and C9 (20,240 sig, "
            "r=-0.9349, 90.56% opposite) as Ref minus Case due to R alphabetical factor ordering, "
            "while FTD (45,948 sig, r=+0.9498, 7.80% opposite) stays Case minus Ref. Pooling "
            "SOD1 (n=5) with Control (n=6) explains nearly half the non-flipped residual (r rises "
            "to -0.9653, -0.9898, -0.9741, and +0.9674; FTD opposite-sign drops to 4.58%). "
            "(2) Zero Public Inversions & Permanent Shared Loader: Auditing every ExploreALS "
            "update confirms UPD-2026-12-12-05, UPD-2026-12-14-05, and UPD-2026-12-19-09 computed "
            "raw ratios or unsigned counts with zero inverted public claims; the KCNQ2 Intron-15 "
            "sign-verification benchmark (chr20:63408536:63413408, published -0.0010 vs raw +0.0010) "
            "is permanently enforced via carbon_als.loaders.load_conlon2018_leafcutter() and "
            "updated DS_GSE116622_CONLON metadata in datasets_manifest.csv."
        ),
        "portfolio_and_gate_consequence": (
            "Adds load_conlon2018_leafcutter() with synthetic and staged unit tests, updates "
            "DS_GSE116622_CONLON in datasets_manifest.csv, and confirms zero errata required on "
            "prior public ExploreALS entries."
        ),
        "primary_sources": "PMID:30003873;PMID:29229983",
        "verification_anchor": "RUN-P4-052",
    },
    {
        "update_id": "UPD-2026-12-22-02",
        "date_iso": "2026-12-22",
        "release_tag": "v2.19.4",
        "update_category": "CLINICAL_TRIAL",
        "affected_ids": "EALS-030;EALS-038;EALS-045",
        "decision_impact": (
            "Adds ALS Phase 2a oral fasudil REAL (NCT05218668, Pena 2026 PMID:42372734) and IV "
            "pilot NCT01935518 beside ROCK-ALS (NCT03792490), documents belumosudil unbound CNS PK "
            "failure and fasudil prodrug/polypharmacology bounds on EALS-030/038/045, and keeps "
            "CNS-penetrant ROCK2 inhibition unproven (0 tier changes)."
        ),
        "headline": "ROCK1/ROCK2 REAL Oral Fasudil, Belumosudil PK Failure & Kinome Boundaries",
        "prior_state_or_assumption": (
            "ClinicalTrials.gov ledger linked ROCK-ALS NCT03792490 to EALS-038 and EALS-045 "
            "(with MUNIX-10 on EALS-030) while omitting oral fasudil REAL NCT05218668, IV pilot "
            "NCT01935518, SAFE-ROCK prodrug PK, and belumosudil CNS exposure limits."
        ),
        "new_evidence_or_revision": (
            "(1) REAL Oral Fasudil, ROCK-ALS & Human CSF Prodrug PK: Extending UPD-2026-12-10-06 "
            "and UPD-2026-12-15-02 (ROCK-ALS NCT03792490, Koch 2024 PMID:39424560; MUNIX-10 Wolff "
            "2026 PMID:42235092), open-label ALS Phase 2a oral fasudil trial REAL (NCT05218668, "
            "Pena 2026 PMID:42372734; n=62 actual published vs ClinicalTrials.gov Dec 2026 "
            "ACTIVE_NOT_RECRUITING N=40 ESTIMATED) showed an inverted serum NfL dose-response (-15.4% at 180 mg/day vs "
            "-0.4% at 300 mg/day; uncontrolled, efficacy unproven), alongside historical IV pilot "
            "NCT01935518 (N=10 ESTIMATED, UNKNOWN). In SAFE-ROCK (PMID:38416402), oral fasudil acts as a "
            "995.3x hydroxyfasudil prodrug (correcting a published 1.4 g/L unit typo to 1.41 ug/L), "
            "subject to aldehyde oxidase species divergence (PMID:28166443) and a 49.5 nM human "
            "SAH CSF hydroxyfasudil ceiling (Hanada 2005 PMID:17903999). "
            "(2) Belumosudil PK Failure, Structural Invariance & ALS Multi-Omics: Oral ROCK2 "
            "inhibitor belumosudil (REZUROCK NDA214783; P-gp efflux, clinical P-gp/BCRP/OATP1B1 DDI "
            "inhibition, and 99.98% equilibrium-dialysis plasma protein binding fu,p=0.000203 yielding "
            "plasma Cmax,u=1.072 nM vs <=5.28 nM at label 99.9% HSA; PMID:40614122, PMID:40145677) fails unbound "
            "CNS target engagement. Across PDB 2ESM (Jacobs 2006 PMID:16249185), 6ED6, 7JNT, and "
            "7JOV, ROCK1/ROCK2 ATP pockets stay highly conserved while fasudil/hydroxyfasudil "
            "retain PKN1/PRKACA polypharmacology (Davies 2000 PMID:10998351). ROCK1/ROCK2 are null "
            "in Hop 2026 (P=0.653/0.110), Bye 2025 Fasudil is null (#39/107, +0.368d, p=0.209), "
            "Trautwig DIA CSF ROCK2 is null (Pr(>F)=0.937), and Yadav 2023 enriches ROCK1/ROCK2 in "
            "vascular/microglial lineages (Pericytes 494.4 vs MN 152.9 CPM)."
        ),
        "portfolio_and_gate_consequence": (
            "Adds NCT05218668 and NCT01935518 linked to EALS-038 and EALS-045, updates EALS-030 "
            "monograph neurophysiology context, excludes belumosudil on unbound CNS exposure limits, "
            "and keeps CNS-penetrant ROCK2-selective inhibitors unproven."
        ),
        "primary_sources": (
            "NCT05218668;PMID:42372734;NCT01935518;NCT03792490;PMID:39424560;PMID:42235092;"
            "PMID:38416402;PMID:17903999;PMID:28166443;PMID:40614122;PMID:40145677;"
            "PMID:16249185;PMID:10998351"
        ),
        "verification_anchor": "RUN-P4-052",
    },
    {
        "update_id": "UPD-2026-12-22-03",
        "date_iso": "2026-12-22",
        "release_tag": "v2.19.4",
        "update_category": "CLINICAL_TRIAL",
        "affected_ids": "PORTFOLIO_WIDE",
        "decision_impact": (
            "Adds completed ALS ibudilast trials NCT02238626 and NCT02714036 plus SPRINT-MS and "
            "FIBRONEER comparators, equips active COMBAT-ALS and GALNERAN-KI with JASCAYD Section 6 "
            "GI/weight bounds, CT.gov masking discrepancies, and MIF/PDE4D polarity walls, keeping "
            "both active trials unproven (0 tier changes)."
        ),
        "headline": "PDE4B/PDE4D & MIF Active ALS Trial Watch Bounds (COMBAT-ALS & GALNERAN-KI)",
        "prior_state_or_assumption": (
            "ExploreALS tracked active COMBAT-ALS NCT04057898 and GALNERAN-KI NCT07321860 without "
            "completed ALS ibudilast trials NCT02238626/NCT02714036, JASCAYD NDA218764 label "
            "bounds, unbound CNS PKPD margins, or MIF compartment polarity."
        ),
        "new_evidence_or_revision": (
            "(1) Completed Ibudilast ALS Trials, Active COMBAT-ALS & GALNERAN-KI Bounds: "
            "Extending UPD-2026-11-30-09 and UPD-2026-11-27-02, completed ALS Phase 2 ibudilast "
            "trials NCT02238626 (N=70, underpowered) and NCT02714036 (N=35, Babu 2021 "
            "PMID:34016561; null [11C]PBR28-PET and serum NfL; 46% nausea, 20% vomiting) contrast "
            "with SPRINT-MS (NCT01982942, Fox 2018 PMID:30157388, N=255), leaving pivotal "
            "COMBAT-ALS (NCT04057898, N=234, Oskarsson 2021 PMID:34816762) unproven. On "
            "GALNERAN-KI (NCT07321860, N=60 ESTIMATED, galunisertib plus nerandomilast lacking "
            "monotherapy arms), CT.gov officialTitle states Double-Blind Phase 2a whereas "
            "structured masking encodes SINGLE (PARTICIPANT) Phase 2/3. FDA JASCAYD (nerandomilast "
            "NDA218764; FIBRONEER-IPF NCT05321069 PMID:40387033, FIBRONEER-ILD NCT05321082 "
            "PMID:40388329; BI 1015550 PMID:35517783, erratum PMID:37324497) carries zero Section 5 "
            "warnings yet logs >=5% Section 6 diarrhea, weight decreased, decreased appetite, and "
            "depression (high hazard in hypermetabolic ALS). "
            "(2) Unbound CNS PK, Structural Selectivity & Compartment Polarity: Nerandomilast "
            "18 mg BID achieves Cu,plasma,avg=50.55 nM (engaging peripheral/endothelial PDE4B) vs "
            "modeled P-gp-limited parenchymal Cu,brain=2.53-5.06 nM (assuming Kp,uu=0.05-0.10; 0 measured human CSF PK); "
            "ibudilast steady-state unbound plasma (3.6-6.1 nM at fu,p=0.02, or 9.1-15.1 nM at "
            "fu,p=0.05 for 60-100 mg/day; Rolan 2008 PMID:19032723) sits far below MIF "
            "allosteric potency (PDB 3IJG Cho 2010 PMID:20534506). PDB 6BOJ (Zhang 2018 "
            "PMID:30131563) resolves primate UCR2 Phe599, PDE4D harbors acrodysostosis-2 GoF "
            "(PMID:22464250; 27 ClinVar P/LP), intracellular MIF chaperones SOD1 (PMID:38703766) "
            "vs Trautwig DIA ALS-Control CSF null (p=0.309 vs TMT Sporadic-Control p=0.00061), Bye Ibudilast is null (#58/107, "
            "p=0.683), and Spillman PDE4B splits synaptosome (-0.453) vs homogenate (+0.359)."
        ),
        "portfolio_and_gate_consequence": (
            "Adds NCT02238626, NCT02714036, NCT01982942, NCT05321069, and NCT05321082 to "
            "clinical_trials_ledger.csv, sets PK/safety watch bounds for COMBAT-ALS and "
            "GALNERAN-KI, and keeps PDE4B/MIF off-portfolio (unproven)."
        ),
        "primary_sources": (
            "NCT04057898;PMID:34816762;NCT07321860;NCT02238626;NCT02714036;PMID:34016561;"
            "NCT01982942;PMID:30157388;NCT05321069;PMID:40387033;NCT05321082;PMID:40388329;"
            "PMID:35517783;PMID:37324497;PMID:19032723;PMID:30131563;PMID:22464250;"
            "PMID:20534506;PMID:38703766"
        ),
        "verification_anchor": "RUN-P4-052",
    },
    {
        "update_id": "UPD-2026-12-22-04",
        "date_iso": "2026-12-22",
        "release_tag": "v2.19.4",
        "update_category": "CLINICAL_TRIAL",
        "affected_ids": "PORTFOLIO_WIDE",
        "decision_impact": (
            "Syncs iDReAM NCT04744532 with Nov 14, 2026 BMC Medicine open-label Phase 2 and "
            "dual-registered Japanese jRCT2051190001/jRCT2051220002 entries, adds DLB CSF PK and "
            "PROSEEK/201/NILO-PD c-Abl comparators plus Bye 2025 bosutinib toxicity and ABL1/ABL2 "
            "paralog walls, keeping randomized ALS efficacy unproven (0 tier changes)."
        ),
        "headline": "ABL1/ABL2 iDReAM Bosutinib Phase 2, PROSEEK Safety & Paralog Firewall",
        "prior_state_or_assumption": (
            "ExploreALS tracked iDReAM NCT04744532 only through Phase 1 (PMID:36467452) and FAERS "
            "notes, omitting the Nov 2026 BMC Medicine Phase 2 readout, jRCT cross-links, DLB CSF "
            "PK scaling, PROSEEK NfL surge, and ABL1/ABL2 paralog divergence."
        ),
        "new_evidence_or_revision": (
            "(1) iDReAM Phase 2 External-Control Readout, CSF PK Scaling & CNS c-Abl Trials: "
            "Extending UPD-2026-12-10-06 and UPD-2026-12-10-07, iDReAM Phase 2 (dual-registered "
            "jRCT2051220002 beside Phase 1 jRCT2051190001 PMID:36467452 under NCT04744532 N=46; "
            "Imamura et al., BMC Medicine 2026-11-14, DOI:10.1186/s12916-026-05410-w, open-label "
            "200-300 mg/day x 24 wk) used external historical controls with zero internal placebo "
            "arm and zero human ALS CSF PK, keeping randomized efficacy unproven. In randomized "
            "DLB (NCT03888222, Pagan 2022 PMID:35662832), 100 mg bosutinib achieved 0.94 nM Cmax "
            "(0.54 nM Cavg,0-4) human CSF (linearly scaling 7.1-18.5x below a 20 nM intact-cell c-Abl IC50 "
            "at 200-300 mg, noting exploratory 100 mg CSF Abl PD), while terminated PD "
            "PROSEEK vodobatinib (NCT03655236, PMID:41634026, N=513, 62% high-dose [384 mg] dropout, serum NfL surge), "
            "201 Trial risvodetinib (NCT05424276, PMID:41721133, N=137), and NILO-PD nilotinib "
            "(NCT03205488, PMID:33315105, erratum PMID:33616612, N=76) bound CNS c-Abl safety. "
            "(2) Paralog Polarity, Structural Selectivity & Multi-Omic Bounds: Bosutinib (PDB 3UE4 "
            "Levinson 2012 PMID:22493660) ranks #106/107 toxic in Bye 2025 sALS iPSC-MNs (-4.632 "
            "days, p=2.95e-8), contrasting with allosteric STAMP asciminib (PDB 5MO4 Wylie 2017 "
            "PMID:28329763). ABL1 carries severe constraint (gnomAD v4.1.0 TSV LOEUF=0.190), 28 single-gene "
            "ClinVar gain-of-function variants (congenital heart defects and skeletal malformations syndrome, CHDSKM; Wang 2017 PMID:28288113), vascular/glial spinal enrichment "
            "(Yadav Pericytes 360.7 vs MN 68.6 CPM), and C9FTD Spillman homogenate upregulation "
            "(+0.828, q=0.0272) opposing ABL2 synaptosome loss (-0.349, p=0.031). Meanwhile ABL2 "
            "shows an unresolved fork: Tian 2021 CRISPRi rescue (WTc11 P=0.0134 hc=1, weakening "
            "in NCRM5 P=0.0887 hc=0) opposes Hop 2026 singleton PTV burden (OR=2.85) and Koleske "
            "Arg-/- (Abl2-/-) synaptic maturation failure (PMID:27335408)."
        ),
        "portfolio_and_gate_consequence": (
            "Adds NCT03888222, NCT03655236, NCT05424276, and NCT03205488 (330 CT.gov NCTs) plus "
            "dual-registered jRCT2051190001 and jRCT2051220002 (30 international trials = 360 "
            "records / 355 unique protocols), keeping bosutinib and ABL1/ABL2 off-portfolio."
        ),
        "primary_sources": (
            "NCT04744532;DOI:10.1186/s12916-026-05410-w;PMID:36467452;NCT03888222;PMID:35662832;"
            "NCT03655236;PMID:41634026;NCT05424276;PMID:41721133;NCT03205488;PMID:33315105;"
            "PMID:33616612;PMID:22493660;PMID:28329763;PMID:28288113;PMID:27335408"
        ),
        "verification_anchor": "RUN-P4-052",
    },
]
