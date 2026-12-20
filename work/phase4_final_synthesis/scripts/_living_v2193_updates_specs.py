"""Specifications for ExploreALS v2.19.3 Living Research Log:
  - 3 atomic v2.19.3 entries (UPD-2026-12-20-10 through UPD-2026-12-20-12; 181 -> 184 total)
    adding active ALS clinical-trial, paralog-selectivity, unbound CNS PK-PD, secretome, and
    EU CTIS regulatory guardrails backed by 5 SHA-256-verified Tier-A datasets (RUN-P4-051;
    0 standalone admissions, 62 hypotheses unchanged, 0 tier or verdict changes, and 0 diffs
    on all 10 pre-living frozen historical CSVs).
"""
from __future__ import annotations

V2193_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-20-10",
        "date_iso": "2026-12-20",
        "release_tag": "v2.19.3",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-031",
        "decision_impact": (
            "Adds completed ALS Phase 2a fingolimod trial NCT01786174, links tegoprubart NCT04322149 "
            "to EALS-031, separates non-depleting versus B-cell-depleting and lymphoid-sequestering "
            "comparators on the EALS-031 monograph, and adds EXPAND and frexalimab CNS comparators "
            "(0 tier changes)."
        ),
        "headline": "S1PR1/5 Lymphoid Sequestration & CD40LG Costimulatory ALS Clinical Boundaries",
        "prior_state_or_assumption": (
            "ClinicalTrials.gov ledger omitted completed 4-week ALS Phase 2a fingolimod trial "
            "NCT01786174, left tegoprubart NCT04322149 unlinked from EALS-031, and EALS-031 "
            "monograph prose bundled non-depleting basiliximab and tegoprubart under immune depletion."
        ),
        "new_evidence_or_revision": (
            "(1) S1PR1/5 Fingolimod ALS Trial, EXPAND & Myelin Confounding: Completed 4-week ALS "
            "Phase 2a fingolimod study NCT01786174 (Berry 2017 PMID:28662296; N=30 randomized, 28 "
            "analyzed; 0/18 vs 0/10 SAEs; asymptomatic bradycardia) cut circulating lymphocytes "
            "-71.5% with an apparent whole-blood PAXgene FOXP3/CD3E FC ratio=0.875 (0.196/0.224) "
            "lymphoid-sequestration artifact orthogonal to EALS-031 Treg expansion, while CT.gov "
            "Weeks 0-4 ALSFRS-R MDE80=2.52 pts/4wk leaves efficacy unproven. In EXPAND SPMS "
            "(NCT01665144, Kappos 2018 PMID:29576505; erratum PMID:30496099; N=1,651), siponimod "
            "met overall progression (HR=0.79, p=0.013) but was null in non-relapsing patients "
            "(HR=0.87) and walking speed (T25W p=0.44); FDA S1PR labels carry 4/4 bradycardia and "
            "pulmonary warnings, 3/4 seizure warnings, and 1/4 severe untreated sleep-apnea "
            "contraindication (ozanimod), while NYGC spinal S1PR5 collapses on mature-myelin MOG "
            "(Lumbar p=0.546, Cervical p=0.619; PDB 7EVY/7EW1 PMID:34526663). "
            "(2) Non-Depleting Anti-CD40LG & EALS-031 Monograph Separation: Tegoprubart ALS Phase "
            "2a (NCT04322149, Perrin 2024 PMID:39480764; N=54) is Fc-silenced non-depleting "
            "anti-CD40LG with peripheral CD40L/CXCL13 PD (0 CSF/BBB sampling; uncontrolled 12-week "
            "NfL unproven), distinct from opposite-polarity non-depleting 4-class/5-drug anti-CD25 "
            "basiliximab (NCT01884571, PMID:29308669) and B-cell-depleting rituximab (DRKS00030948, "
            "PMID:42902402). Frexalimab Phase 3 nrSPMS (NCT06141486, N=943 actual, estimated Mar "
            "2028; RMS PMID:38354138) anchors peripheral CD40LG blockade beside Hyper-IgM boundaries "
            "(114 CD40LG / 15 CD40 ClinVar P/LP), anti-CD40 Fab agonist cliffs (PDB 6PE8/6PE9 "
            "PMID:31382872), and microglial FCGR2A (178.7 CPM; NYGC Cervical p<1e-4)."
        ),
        "portfolio_and_gate_consequence": (
            "Adds NCT01786174, NCT01665144, and NCT06141486 to clinical_trials_ledger.csv, links "
            "NCT01786174 and NCT04322149 to EALS-031, corrects EALS-031 monograph comparator "
            "pharmacology, and keeps pure S1PR5 and anti-CD40LG off-portfolio pending NCT06141486."
        ),
        "primary_sources": (
            "PMID:28662296;NCT01786174;PMID:29576505;PMID:30496099;NCT01665144;PMID:34526663;"
            "PMID:39480764;NCT04322149;NCT01884571;PMID:29308669;PMID:42902402;PMID:38354138;"
            "NCT06141486;PMID:31382872"
        ),
        "verification_anchor": "RUN-P4-051",
    },
    {
        "update_id": "UPD-2026-12-20-11",
        "date_iso": "2026-12-20",
        "release_tag": "v2.19.3",
        "update_category": "CLINICAL_TRIAL",
        "affected_ids": "EALS-058;PORTFOLIO_WIDE",
        "decision_impact": (
            "Updates EXPERTS-ALS ISRCTN15525855 with Feb 2026 neflamapimod selection and an "
            "unproven TBK1/OPTN genotyping watch on EALS-058, adds VIP comparator NCT03435861, "
            "and adds dual-registered EU CTIS masitinib Suspended and Halted records plus "
            "CSF1R/RTK safety bounds (0 tier changes)."
        ),
        "headline": "EXPERTS-ALS Neflamapimod Selection, MK2-RIPK1 Watch & EU CTIS Masitinib Sync",
        "prior_state_or_assumption": (
            "EXPERTS-ALS ISRCTN15525855 listed only doxycycline and salbutamol without Feb 2026 "
            "neflamapimod selection or TBK1/RIPK1 watch context, and international_trials_ledger.json "
            "omitted live EU CTIS Suspended and Halted masitinib entries."
        ),
        "new_evidence_or_revision": (
            "(1) EXPERTS-ALS Neflamapimod & EALS-058 MK2-RIPK1 Watch: UK-MNDRI and CervoMed "
            "announced Feb 2026 selection of oral p38-alpha inhibitor neflamapimod (VX-745) for "
            "EXPERTS-ALS (ISRCTN15525855; sponsor-projected Q1 2027 dosing; live ISRCTN XML as of "
            "2026-12-20 does not yet list neflamapimod). In Alzheimer's VIP (NCT03435861, Gouilly "
            "2025 PMID:41287056, N=34), neflamapimod raised short-term CSF GFAP/sTREM2 with "
            "pleocytosis; mechanistically, p38-alpha/MK2 blockade lowers TNF-alpha synthesis while "
            "removing the inhibitory MK2 brake on RIPK1 (Menon 2017 PMID:28920954) parallel to "
            "TBK1, framing an unproven TBK1/OPTN genotyping watch on EALS-058. Interface-stabilizing "
            "p38-alpha-MK2 glue zunsemetinib (PDB 9Z3L, Wang 2026 PMID:43095974) posted one-sided "
            "p>0.999 in hidradenitis suppurativa (AN-count worsening +3.01, 90% CI 1.50-4.52; "
            "post-hoc two-sided p=0.00104; gnomAD v4.1.0 TSV MAPKAPK2 LOEUF=0.303). "
            "(2) EU CTIS Masitinib Sync & CSF1R/RTK Bounds: Extending UPD-2026-12-04-09 and "
            "UPD-2026-12-10-06, live EU CTIS records dual-registered AB23005 (EUCT:2024-511244-12-01, "
            "NCT07174492, Suspended across 5 Article 77 measures) and AB19001 (EUCT:2024-516671-33-00, "
            "NCT03127267, Halted Apr 2026 across FR/NO/GR/DK), reflecting sponsor-wide AB Science "
            "regulatory and unanswered safety procedures (CM-DE-0001, FR-0000000179; AB10015 "
            "PMID:31280619, erratum PMID:37861274) rather than proven ALS CNS CSF1R toxicity. "
            "Mechanistic CSF1R/RTK bounds combine dominant ALSP/HDLS leukoencephalopathy (88 "
            "ClinVar P/LP; gnomAD v4.1.0 TSV LOEUF=0.485), 3-drug FDA CSF1R safety (vimseltinib "
            "MOTION PMID:38843860 vs pexidartinib ENLIVEN vanishing bile duct syndrome PMID:31229240 "
            "and axatilimab), BLZ945 (NCT04066244, 4/12 extracellular-matrix accumulation AEs), "
            "masitinib multi-RTK selectivity (Dubreuil PMID:19789626; Trias PMID:27400786), dual "
            "ligands (PDB 4DKD PMID:22483114; 4WRL PMID:26235028, erratum PMID:32268078), and "
            "lumbar Schwann IL34/PMP22 confounding (NYGC p=0.691)."
        ),
        "portfolio_and_gate_consequence": (
            "Syncs ISRCTN15525855, adds NCT03435861 plus EUCT:2024-511244-12-01 and "
            "EUCT:2024-516671-33-00 (28 international trials), adds EALS-058 TBK1/OPTN "
            "genotyping context, and keeps p38-alpha/MK2 glues, masitinib, and anti-CSF1 unproven."
        ),
        "primary_sources": (
            "PMID:41287056;NCT03435861;PMID:28920954;PMID:43095974;PMID:31280619;PMID:37861274;"
            "PMID:38843860;PMID:31229240;PMID:19789626;PMID:27400786;PMID:22483114;PMID:26235028;"
            "PMID:32268078;NCT04066244;NCT03127267;NCT07174492"
        ),
        "verification_anchor": "RUN-P4-051",
    },
    {
        "update_id": "UPD-2026-12-20-12",
        "date_iso": "2026-12-20",
        "release_tag": "v2.19.3",
        "update_category": "MODEL_REVISION",
        "affected_ids": "PORTFOLIO_WIDE;EALS-004",
        "decision_impact": (
            "Equips pre-readout Acacia digoxin (NCT07047209) with ATP1A paralog, rodent-translation, "
            "and unbound CSF PK bounds, adds Sonustun 2025 PXD057067 secretome contaminant forensics "
            "and CEDAR/RADAR CNS ARB PKPD bounds, and keeps all repurposed hypotheses unproven "
            "(0 tier changes)."
        ),
        "headline": "Acacia Digoxin ATP1A Paralog & Sonustun Telmisartan Secretome PKPD Bounds",
        "prior_state_or_assumption": (
            "Acacia digoxin (NCT07047209) carried only a bare watchlist mention, and prior "
            "telmisartan and pioglitazone notes lacked Sonustun 2025 PXD057067 secretome "
            "contaminant forensics, NHP-PET unbound CNS PK, and CEDAR/RADAR blood-pressure bounds."
        ),
        "new_evidence_or_revision": (
            "(1) Acacia Digoxin (NCT07047209) ATP1A Paralog & CSF Exposure Bounds: Pre-readout "
            "ALS trial Acacia (NCT07047209, N=41 completed, results unposted; unproven) tests "
            "oral digoxin rooted in Gallardo 2014 (PMID:25344630), which dosed 0.5-1.0 uM "
            "digoxin strictly in vitro. In vivo, Atp1a2 ASO knockdown shortened SOD1-G93A "
            "survival (Iyer 2023 PMID:38015828; genetic knockdown differs from reversible partial "
            "inhibition), while neuronal ATP1A3 impairment drives opposite-polarity toxicity "
            "(Ruegsegger 2016 PMID:26619836; gnomAD v4.1.0 TSV LOEUF=0.173). Human cryo-EM PDB "
            "9WAJ (Colmano 2026 PMID:42377349) shows 20/20 ouabain-pocket identity between ATP1A2 "
            "and ATP1A3 (mouse Atp1a1 ~1,000x resistance trap; TM10 Arg995 PDB 9ROG PMID:42669691), "
            "human digoxin CSF sits at 0-0.64 nM (67-92x below 42.8-58.7 nM Ki), and per-astrocyte "
            "NYGC +AQP4 spinal ATP1A2 is null (Lumbar p=0.535, Cervical p=0.544) while EALS-004 "
            "SLC1A2 retains per-astrocyte Cervical loss (beta=-0.516, p=8.6e-4). "
            "(2) Sonustun 2025 Telmisartan Secretome & CNS ARB PKPD Bounds: Extending "
            "UPD-2026-12-14-02 and UPD-2026-12-17-04 (GERP-ALS NCT00690118), auditing raw "
            "PXD057067 (Sonustun 2025 PMID:40541176) separates the untreated-vs-treated ALS "
            "secretome (299/1,149 = 26.02% q<0.05), where exogenous blood/tear contaminants (#1 "
            "HBB, #2 IGLL5, #8 LACRT, #9 PRB4, #10 HBA2/HBA1) rise in treated medium yielding "
            "log2(untreated/treated) +0.587 on #12 STMN2 (CXCL8 log2 Welch p=0.0548 across 4 "
            "replicates; non-MS viability/ELISA separately scoped). NHP-PET unbound brain "
            "telmisartan is 0.39-0.67 nM (Noda 2012 PMID:22890047; 7,500-12,800x below 5 uM), "
            "CEDAR candesartan (NCT02646982, Hajjar 2022 PMID:36440097; N=77; hypotension 16/38 "
            "vs 4/39) and RADAR losartan (Kehoe 2021 PMID:34687634) bound CNS ARBs alongside "
            "pericytic/meningeal AGTR1 (13.5/16.4 CPM), generic telmisartan Fetal Toxicity and "
            "pioglitazone Heart Failure Boxed Warnings, and PDB 3VN2 (PMID:22357520) / 4ZUD "
            "(PMID:26420482)."
        ),
        "portfolio_and_gate_consequence": (
            "Adds CEDAR NCT02646982 (319 CT.gov NCTs; 347 registry records / 344 unique protocols), "
            "installs ATP1A and ARB/secretome PKPD watch bounds beside EALS-004, and preserves "
            "Acacia digoxin, pericytic AT1R, and C9orf72 PPARG as unproven off-portfolio watches."
        ),
        "primary_sources": (
            "NCT07047209;PMID:25344630;PMID:38015828;PMID:26619836;PMID:42377349;PMID:42669691;"
            "PMID:40541176;PMID:22890047;NCT02646982;PMID:36440097;PMID:34687634;PMID:22357520;"
            "PMID:26420482;NCT00690118"
        ),
        "verification_anchor": "RUN-P4-051",
    },
]
