"""ExploreALS v2.15.1 Living Research Log entries (UPD-2026-12-18-01..03), targeted errata
(UPD-2026-12-14-13 and UPD-2026-12-04-03), and RUN-P4-044 metadata.
"""
from __future__ import annotations

RUN_P4_044_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-044",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/45a_refresh_citations_lock_v2151.py;"
        "work/phase4_final_synthesis/scripts/45b_v2151_csf_proteomics_survivorship_and_safety_eval.py;"
        "work/phase4_final_synthesis/scripts/45_register_living_intake_v2151.py;"
        "scripts/build_clinical_trials_ledger.py"
    ),
    "output_artifacts": (
        "schemas/verified_citations_lock.json;"
        "work/phase4_final_synthesis/outputs/run_p4_044_v2151_csf_proteomics_survivorship_and_safety_eval.json;"
        "registries/clinical_trials_ledger.csv;registries/living_evidence_updates.csv;"
        "registries/phase4_unified_portfolio.csv"
    ),
    "datasets_used": (
        "DS_GENCODE_V46_COMP_GTF;DS_GSE190442_YADAV;DS_PXD063188_NUCCYTO;"
        "DS045_TRAUT;DS_EDIN_PB;DS_GNOMAD_V41_CONSTRAINT"
    ),
    "tools_and_skills_used": (
        "pubmed-database;clinical-trials-database;gnomad-database;openfda-database;"
        "source-provenance-verification;living-evidence-intake"
    ),
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-18T14:25:00Z",
    "summary": (
        "Executed ExploreALS v2.15.1 living-evidence maintenance and primary-data firewall calibration "
        "across 6 SHA-256-verified core datasets, locking 7 net-new live-NCBI-verified PMIDs (1,214 PMIDs, "
        "1,086 DOIs, 0 retractions), 8 net-new plus 3 refreshed ClinicalTrials.gov records (295 CT.gov / "
        "320 total studies), and 11 live gnomAD v4.1.1 constraint records (94 genes; 0 candidate additions, "
        "0 tier/rank/decision shifts, and 0 diffs on frozen historical stage tables across all 61 hypotheses): "
        "(1) Issued targeted factual errata on UPD-2026-12-14-13 (retracting raw Yadav 5.15x GUCY1A2 MN "
        "dominance under 4.90x GENCODE v46 gene-span bias and GTEx v10 spinal cord GUCY1A1 2.86 > GUCY1A2 "
        "1.26 TPM, normalizing PRKG1 Ast/MN from 9.88x UMI/nuc to 3.67x CPM with OSN 1,226.9 > Ast 1,196.7 "
        "CPM and PDE9A End/MN from 10.39x to 3.20x CPM, plus E-MTAB-10235 Ex12-20 Ribo-seq p=0.4950, PRKG1 "
        "R177Q PMID:23910461, and HCN2) and UPD-2026-12-04-03 (upgrading FinnGen R12 AR rs775551027 to live "
        "SBMA spillover proof G6_SPINAMUSCOTH OR=9.88 p=2.23e-13 > G6_ALS OR=7.23, Hop 2026 AR P=0.2104, "
        "NCT06411912 SBMA-only N=54 with OM[0] 1,000x unit bug, and a chrX purifying-selection LOEUF rule); "
        "(2) Installed UPD-2026-12-18-01 living CSF cross-disease calibration (Rathore 2026 ADNI AD CSF "
        "N=1,104 TMT / n=433 SomaLogic PMID:43150395 showing EALS-045 CFL1 TMT q=0.00355 [SomaLogic NS] "
        "and EALS-017/SPP1/NTNG1 pan-ND elevation vs AD-null EALS-043 DPP6 and EALS-044 DPP10, also PD-null "
        "in Rutledge 2024 PD Olink CSF PMID:38467937 with CSF-plasma r=0.2164, Dellar QC-pool spans "
        "1.65-2.36 log2, 7/123 TMT-vs-SomaLogic flips including CHI3L1, Dellar/Trautwig PCSK9 downgrade, "
        "and preventive Thompson 2020 col-29/30 header-swap quarantine PMID:32821252); "
        "(3) Installed UPD-2026-12-18-02 postmortem MN survivorship and PXD063188 fractionation firewall "
        "(qualifying UPD-2026-12-05-05 on EALS-056 DNAJC7 Cyto +2.514 and EALS-023 YKT6 Nuc -1.001 / Cyto "
        "-0.025 NS under inner-mito detachment OR=25.37 p=5.67e-9 and mitotic surge, extending Guise 2024 "
        "within-group gliosis r=+0.542/+0.302, and mapping Yadav Alpha-vs-Visceral MN survivorship across "
        "ExploreALS targets); and "
        "(4) Installed UPD-2026-12-18-03 adjacent safety and trial boundaries (Nov 18, 2026 FDA INFILBRAY "
        "venglustat NDA221144 psychiatric/embryofetal label, terminated MOVES-PD/STAGED-PKD/AMETHIST plus "
        "active, not recruiting Fabry PERIDOT and GD3 LEAP2MONO, Wu 2026 primate UGCG Tyr196 PDB "
        "26QI/26QH/26QJ PMID:42649293, human GBA2 SPG46 52 ClinVar P/LP plus nominal sub-Bonferroni Hop "
        "2026 singleton LoF OR=4.41 P=0.000729 polarity inversion on AMBALS NCT05959850; IL6R/IL6ST 4-RCT "
        "constraint linking NCT02469896 to EALS-019/EALS-033, LUMINESCE NCT04963270 PMID:39862880, Trautwig "
        "ALS DIA sgp130 5-group omnibus p=0.000285 [C9-vs-asym -0.233, sALS -0.100 nominal p=0.0362] vs "
        "TMT/Dellar NS, Pan UKB ST7 null, Edinburgh microglia loss, and off-portfolio olamkicept "
        "NCT03235752; plus NOPARK PMID:42848371 PD levodopa/COMT separation on EALS-030/EALS-054 and 0/4 "
        "native-peptide small-molecule allosteric ternary SIRT3 PDBs [binary PDB 9KTK PMID:40454347; "
        "fluorogenic p53-AMC PDB 8V15/8V5U; protein-complex PDB 8BBK])."
    ),
}

# Targeted factual errata/upgrades applied idempotently to two prior Living Research Log rows
V2151_ERRATA_PATCHES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-14-13",
        "date_iso": "2026-12-14",
        "release_tag": "v2.12.4",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "EALS-056;EALS-030",
        "decision_impact": (
            "Erratum retracts raw Yadav 5.15x GUCY1A2 dominance (4.90x gene-span bias) and normalizes "
            "PRKG1 (3.67x) and PDE9A (3.20x) to CPM, adding E-MTAB-10235 Ribo-seq, PRKG1 R177Q aortic "
            "dissection, and HCN2 context while holding off-portfolio (0 tier changes)."
        ),
        "headline": "Off-Portfolio sGC Isoform Pharmacology & PKG1-STUB1-PDE9A Lineage Audit (Erratum)",
        "prior_state_or_assumption": (
            "The initial v2.12.4 watch printed raw Yadav UMI/nucleus ratios (5.15x GUCY1A2/GUCY1A1, "
            "9.88x PRKG1, 10.39x PDE9A) without adjusting for gene-span or total-UMI depth bias."
        ),
        "new_evidence_or_revision": (
            "(1) Retracted GC-2 Dominance vs. Runcaciguat Competition & Clinical Comparators: Re-auditing "
            "Yadav 2023 (PMID:36731429, 1,331 spinal MNs) against GENCODE v46 proves the raw 5.15x "
            "GUCY1A2/GUCY1A1 UMI ratio mirrors a 4.90x gene-span bias (344,458 vs 70,334 bp), while "
            "GTEx v10 spinal cord shows GUCY1A1 2.86 > GUCY1A2 1.26 TPM (Aorta 20.4x), leaving adult "
            "MN GC-2 vs GC-1 stoichiometry unproven despite Ruf 2026 GUCY1A2 elevation (+0.380, "
            "p=8.62e-4, PMID:41803120). Stomberg 2025 (PMID:40147578) proves runcaciguat (Hahn 2021 "
            "PMID:33872507) activates GC-1 while competitively antagonizing activators at GC-2 without "
            "blocking NO. Non-ALS comparators separate classes: stimulator zagociguat missed PRIZM "
            "MELAS (NCT06402123 COMPLETED N=43; OLE NCT06961344 TERMINATED N=37 on parent miss), "
            "while activator runcaciguat posted null NEON-NPDR efficacy (NCT04722991 N=109, diff -0.015). "
            "(2) CPM-Corrected PRKG1/PDE9A Lineages, Ribo-seq & Safety Bounds: Cardiomyocyte PKG1-STUB1 "
            "(Ranek 2020 PMID:33082318), PDE9A cGMP (Lee 2015 PMID:25799991), and rodent cerebellar "
            "Purkinje STUB1-PDE9A mitophagy (Hao 2025 PMID:39806097) do not transfer directly to human "
            "spinal MNs. Correcting Yadav depth bias (MNs 2,069 vs Astrocytes 5,566 and Endothelial "
            "6,732 UMI/nuc) shrinks PRKG1 Ast/MN from 9.88x to 3.67x CPM (Other Spinal Neurons 1,226.9 "
            "> Astrocytes 1,196.7 vs MN 325.7 CPM) and PDE9A End/MN from 10.39x to 3.20x CPM (End 71.9, "
            "OSN 58.5, Ast 54.9 vs MN 22.5 CPM). E-MTAB-10235 catalytic PDE9A Ex12-20 Ribo-seq is null "
            "(p=0.4950), PRKG1 GoF R177Q causes aortic dissection (Guo 2013 PMID:23910461), and spinal "
            "HCN2 (127.4 TPM) poses a major cGMP off-target."
        ),
        "portfolio_and_gate_consequence": (
            "Holds sGC GC-2 and PKG1-STUB1-PDE9A off-portfolio (0 candidate additions; 0 tier, rank, or "
            "frozen-CSV changes), retracts raw Yadav ratio distortions in RUN-P4-044, and locks PMID:23910461."
        ),
        "primary_sources": (
            "PMID:36731429;PMID:41803120;PMID:40147578;PMID:33872507;PMID:33082318;PMID:39806097;"
            "PMID:25799991;PMID:23910461;NCT06402123;NCT06961344;NCT04722991"
        ),
        "verification_anchor": "RUN-P4-033;RUN-P4-044",
    },
    {
        "update_id": "UPD-2026-12-04-03",
        "date_iso": "2026-12-04",
        "release_tag": "v2.6.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "PORTFOLIO_WIDE;EALS-041",
        "decision_impact": (
            "Proves FinnGen R12 AR rs775551027 reflects SBMA spillover (G6_SPINAMUSCOTH OR=9.88 > G6_ALS "
            "7.23; Hop null; NCT06411912 SBMA-only), adds a chrX purifying-selection LOEUF rule, flags "
            "empty MTBLS13295, and benchmarks PanelApp #263 (0 tier changes)."
        ),
        "headline": "FinnGen R12 SBMA Spillover Proof, chrX LOEUF Rule & PanelApp Benchmark",
        "prior_state_or_assumption": (
            "Nordic FinnGen R12 AR rs775551027 had been flagged only as suspected SBMA mimic spillover, "
            "and chrX LOEUF constraint had not been separated from organismal lethality."
        ),
        "new_evidence_or_revision": (
            "(1) Live FinnGen R12 SBMA Spillover Proof, chrX LOEUF Rule & MTBLS13295 Ceiling: Across "
            "667 Finnish ALS cases and 216,760 controls (PMID:36653562; erratum PMID:36829046; "
            "lambda=1.014), all 13 peaks collapse into 3 founder blocks: C9orf72 (OR=6.00, p=1.41e-50), "
            "SOD1 D90A (OR=4.48, p=6.72e-19), and proven SBMA mimic spillover at AR rs775551027 "
            "(23-67691140-A-C: G6_NEUATR p=1.34e-16 OR=6.08 and G6_SPINAMUSCOTH p=2.23e-13 OR=9.88 "
            "exceed G6_ALS p=4.55e-11 OR=7.23; Hop 2026 AR exome null ACAT P=0.2104, PMID:41917433; "
            "NIDO-361 PIONEER KD NCT06411912 enrolled N=54 SBMA-only and 0 sporadic ALS, 0/14 sponsor "
            "analyses, and a 1,000x cm3-vs-L unit error on OM[0]). Non-founder hits are 0 (ELK1/VCP "
            "in LD shadows), van Rheenen 2021 directional sign replicates 10/11 (p=0.0117, PMID:34873335), "
            "and MTBLS13295 holds 0/649,386 populated cells. On chrX, hemizygous purifying selection (e.g., "
            "AR CAIS infertility [0.268], BTK agammaglobulinemia [0.183], HDAC6 [0.118] vs lethal autosomal "
            "NR3C1 [0.296]) drives low gnomAD v4.1.1 LOEUF without necessarily implying adult somatic lethality. "
            "(2) PanelApp #263 v1.75 & 2026 Literature: Live PanelApp #263 lists 25 Green entities "
            "(22 SNV genes plus C9orf72, AR, and NOP56 STRs), 1 Amber (NEFH), 11 Red, and 4 No-list "
            "genes, alongside peer-reviewed CHCHD10 ASO (PMID:42735682 / NCT06392126) and upper "
            "motor-neuron dying-back (PMID:42853426) reports."
        ),
        "portfolio_and_gate_consequence": (
            "Maintains all 61 verdicts (0/61 active chrX decisions affected), adds NCT06411912 to "
            "clinical_trials_ledger.csv, installs the chrX purifying-selection LOEUF rule in RUN-P4-044, "
            "and separates founder shadows (ELK1/VCP) from sporadic ALS risk."
        ),
        "primary_sources": (
            "PMID:36653562;PMID:36829046;PMID:34873335;PMID:41917433;PMID:42735682;PMID:42853426;"
            "NCT06392126;NCT06411912"
        ),
        "verification_anchor": "RUN-P4-012;RUN-P4-044",
    },
]

V2151_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-18-01",
        "date_iso": "2026-12-18",
        "release_tag": "v2.15.1",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-017;EALS-043;EALS-044;EALS-045",
        "decision_impact": (
            "Adds Rathore 2026 AD CSF specificity calibration across ExploreALS biomarkers (flagging "
            "EALS-045 CFL1 and EALS-017 pan-ND elevation vs AD/PD-null EALS-043 DPP6 and EALS-044 DPP10), "
            "documents Dellar QC-pool drift and TMT-vs-SomaLogic sign flips, and quarantines Thompson 2020 "
            "preventively (0 tier changes)."
        ),
        "headline": "Living CSF Pan-Neurodegenerative Specificity, Platform Flips & QC-Drift Calibration",
        "prior_state_or_assumption": (
            "ExploreALS CSF biomarker cards calibrated EALS-045 CFL1 against Parkinson's plasma EVs "
            "without cross-checking large-cohort symptomatic AD CSF proteomics, Dellar QC-pool drift "
            "spans, or same-cohort TMT-versus-SomaLogic platform sign inversions."
        ),
        "new_evidence_or_revision": (
            "(1) Cross-Disease AD & PD CSF Calibration: Auditing ExploreALS CSF markers inside Rathore "
            "2026 symptomatic ADNI AD CSF (N=1,104 TMT-MS; n=433 SomaLogic, PMID:43150395) against Dellar "
            "2025 unpooled ALS CSF (PMID:39548852) shows 54/58 shared ALS/AD proteins move in the same "
            "direction. Crucially, ExploreALS's #1 AQUA PRM-MS marker EALS-045 (CFL1) elevates in AD CSF "
            "(TMT coef=+0.0717, p=3.81e-4, BH q=0.00355; SomaLogic +0.0752, p=0.135 NS in n=433), "
            "mandating an AD counter-screen alongside PD. EALS-017 markers (CHIT1 q=6.52e-8, CHI3L1 "
            "q=1.45e-11, GPNMB q=0.0129) plus SPP1 (q=1.81e-12) and NTNG1 (q=2.90e-5 down) are likewise "
            "pan-neurodegenerative. Constructively, EALS-043 (DPP6) and EALS-044 (DPP10) are AD-null "
            "(Rathore TMT p=0.532/0.548) and PD-null in Rutledge 2024 PD Olink CSF (PMID:38467937; "
            "discovery p=0.536/0.257, PPMI p=0.166/0.369), remaining conditional stop-rule watches. "
            "(2) Platform Flips, QC-Pool Drift & Preventive Quarantine: Within Rathore 2026, 7/123 "
            "matched proteins flip sign between TMT-MS and SomaLogic (including CHI3L1, SomaLogic "
            "-0.023), while Rutledge 2024 confirms weak PD Olink CSF-vs-plasma correlation (r=0.2164). "
            "In Dellar 2025, QC-pool drift spans affect DPP10 (3/8 QC pools, 2.362 log2), DPP6 (1.853 "
            "log2), CFL1 (1.645 log2), and QC-fragile PCSK9 (q_BH=0.768; null in Trautwig 4-center DIA "
            "sALS p=0.372, PMID:40375307), alongside SIGLEC14*null. Direct audit of Thompson 2020 CSF EV "
            "MOESM1 (PMID:32821252; uncited in ExploreALS) confirms a 1,020/1,020 col-29/30 UniProt-HGNC "
            "swap and 0/1,007 donor-deduplicated FDR hits (preventive quarantine)."
        ),
        "portfolio_and_gate_consequence": (
            "Syncs EALS-017, EALS-043, EALS-044, and EALS-045 triage cards and active portfolio anchors "
            "with RUN-P4-044, adds AD counter-screening to EALS-045, and locks PMID:43150395, "
            "PMID:38467937, and PMID:32821252 (0 tier or frozen-CSV changes)."
        ),
        "primary_sources": "PMID:43150395;PMID:39548852;PMID:40375307;PMID:38467937;PMID:32821252",
        "verification_anchor": "RUN-P4-044",
    },
    {
        "update_id": "UPD-2026-12-18-02",
        "date_iso": "2026-12-18",
        "release_tag": "v2.15.1",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-056;EALS-023;EALS-038;EALS-022;EALS-001;EALS-002;EALS-036;EALS-037;EALS-059;EALS-060;EALS-061",
        "decision_impact": (
            "Qualifies UPD-2026-12-05-05 PXD063188 fractionation claims on EALS-056 DNAJC7 and EALS-023 "
            "YKT6 under mitochondrial detachment and mitotic expansion, extends Guise 2024 non-circular "
            "gliosis bounds, and maps Yadav Alpha-vs-Visceral MN survivorship across portfolio targets "
            "(0 tier changes)."
        ),
        "headline": "Postmortem MN Survivorship Polarity, Non-Circular Guise Gliosis & PXD063188 Firewall",
        "prior_state_or_assumption": (
            "UPD-2026-12-05-05 cited PXD063188 nuclear-cytoplasmic shifts on DNAJC7 and YKT6 without "
            "mitochondrial-pellet or mitotic-progenitor checks, and postmortem MN mRNA loss lacked a "
            "portfolio-wide Alpha-versus-Visceral survivorship polarity split."
        ),
        "new_evidence_or_revision": (
            "(1) PXD063188 Fractionation Confounding & Non-Circular Guise Gliosis: Recomputing "
            "DS_PXD063188_NUCCYTO (3,293 shared quantified proteins across Cyto search_files and Nuc "
            "search_files2) reveals severe inner-mitochondrial nuclear-down/cytoplasmic-up pellet "
            "detachment (10/16 = 62.5% strict |log2FC|>0.5, p<0.05; OR=25.37, Fisher p=5.67e-9) paired "
            "with a mitotic progenitor surge (TYMS +4.28 C, MKI67 +3.36 N, TOP2A +2.87 N, CDK1 +2.58 C/"
            "+2.68 N) and synaptic loss (SYP -1.43 C, p=5.67e-5). Qualifying UPD-2026-12-05-05, EALS-056 "
            "DNAJC7 (Cyto +2.514 p=0.0043, Nuc +0.082 NS) rides this cytoplasmic/mitotic confounder, "
            "while EALS-023 YKT6 (Nuc -1.001 p=0.00236, Cyto -0.025 NS) shows nuclear-pellet washout "
            "without cytoplasmic gain. Extending UPD-2026-12-14-10, raw Guise 2024 single-MN proteomics "
            "(PMID:38183652, 100 LCM MNs) confirms non-circular glial co-capture within both ALS "
            "(r=+0.542, p=5.7e-137) and controls (r=+0.302, p=3.4e-39). "
            "(2) Yadav Alpha-vs-Visceral MN Survivorship Polarity: In Yadav 2023 spinal snRNA "
            "(PMID:36731429; 1,331 MNs: 464 Alpha, 52 Visceral, 211 Gamma; 84.1% of Alpha-MNs from "
            "Donors 3-4 vs 61.5% of Visceral-MNs from Donors 1/5), Visceral-enriched targets (UNC13A "
            "+2.05, PTPRT +3.40, DLGAP1 +3.22, CELF5 +2.96, DPP6/10 +2.08/+2.10, KCNMA1 +1.76, INSR "
            "+1.61, ACTL6B +1.22 log2FC Visceral/Alpha) oppose postmortem Alpha-dropout survivorship, "
            "whereas Alpha-enriched targets (STMN2 -2.87, YKT6 -2.56, PRUNE2 -2.18, DNAJB2 -2.16, "
            "DNAJC7 -1.46) co-track Alpha loss unless anchored by cryptic junctions or human genetics "
            "(BAX/BAK1 CPM ratio = 5.20x all-MN, 5.67x Alpha-MN)."
        ),
        "portfolio_and_gate_consequence": (
            "Syncs EALS-056 and EALS-023 triage cards and active portfolio anchors with RUN-P4-044 "
            "fractionation and survivorship firewalls, qualifying UPD-2026-12-05-05 and extending "
            "UPD-2026-12-14-10 (0 tier or frozen-CSV changes)."
        ),
        "primary_sources": "PMID:38183652;PMID:36731429",
        "verification_anchor": "RUN-P4-044",
    },
    {
        "update_id": "UPD-2026-12-18-03",
        "date_iso": "2026-12-18",
        "release_tag": "v2.15.1",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-019;EALS-030;EALS-031;EALS-033;EALS-052;EALS-054",
        "decision_impact": (
            "Installs adjacent clinical and genetic safety bounds around EALS-052 (FDA INFILBRAY label, "
            "primate UGCG Tyr196, and GBA2 SPG46/Hop LoF inversion on AMBALS), EALS-019/EALS-033 "
            "(IL6R/IL6ST trials, CSF sgp130, and UKB null), and EALS-030/EALS-054 (NOPARK PD levodopa "
            "separation; 0 tier changes)."
        ),
        "headline": "Adjacent Safety Bounds: UGCG/GBA2 SPG46, IL6R/IL6ST & NOPARK Separation",
        "prior_state_or_assumption": (
            "Downstream sphingolipid (UGCG/GBA2) boundaries around EALS-052, upstream IL6R/IL6ST "
            "clinical-genetic limits beside EALS-019/EALS-033, and NOPARK's PD levodopa confounder "
            "beside EALS-030/EALS-054 had not been reconciled in the active portfolio."
        ),
        "new_evidence_or_revision": (
            "(1) Sphingolipid UGCG & GBA2 SPG46 Polarity Around EALS-052: Downstream of EALS-052 "
            "(L-Serine / LTX-002 SPTLC1 ASO NCT07660614), the Nov 18, 2026 US FDA INFILBRAY "
            "(venglustat, NDA221144, GD3 LEAP2MONO NCT05222906) label warns of depression (28/362 vs "
            "19/340) and suicidality (4/362 vs 0/340) plus rat embryofetal lethality, alongside "
            "terminated MOVES-PD (NCT02906020 N=273), STAGED-PKD (NCT03523728 N=478), and AMETHIST GM2 "
            "(NCT04221451 N=75), plus active, not recruiting Fabry PERIDOT (NCT05206773 N=122, no posted "
            "results as of Dec 2026) and primate UGCG Tyr196 (PDB 26QI/26QH/26QJ, Wu 2026 PMID:42649293; "
            "0 ALS patients dosed, unproven). Critically, 52 ClinVar P/LP variants causing recessive "
            "SPG46 plus nominal (sub-Bonferroni) Hop 2026 GBA2 singleton LoF risk (OR=4.41, P=0.000729; "
            "ACAT P=0.00275, PMID:41917433) invert mouse GBA2-inhibition polarity for AMBALS (ambroxol, "
            "NCT05959850, unknown status / no posted results as of Dec 2026). "
            "(2) Upstream IL6R/IL6ST Limits & NOPARK PD Confounding: Linking ALS tocilizumab "
            "NCT02469896 (N=22, unproven) and gMG LUMINESCE (NCT04963270, PMID:39862880; modest Wk24 "
            "MG-ADL -1.02 p=0.0120 before sponsor OLE halt) with constrained IL6ST/ADAM17 (LOEUF "
            "0.370/0.527), Trautwig ALS DIA CSF sgp130 (5-group omnibus p=0.000285: C9-vs-asym -0.233, "
            "sALS -0.100 nominal p=0.0362, PMID:40375307; TMT p=0.0775 and Dellar p=0.158 NS), null "
            "rs2228145 (p=0.322, PMID:34873335), Pan 2026 UKB ST7 null (p=0.233-0.821), and Edinburgh "
            "microglial IL6R/IL6ST loss (-0.660/-0.566) sharpens EALS-019 TYK2-sparing and EALS-033 CSF "
            "IL-6 PD (holding UC-only ~150 kDa olamkicept NCT03235752 off-portfolio). NOPARK "
            "(PMID:42848371; MDS-UPDRS +2.72 P=0.02, NMSS +4.22 P=0.009, SAEs 17/205 vs 29/205) "
            "reflects PD levodopa/COMT confounding on EALS-030/EALS-054 (NO-ALS NCT04562831 no posted "
            "results as of Dec 2026; 0/4 native-peptide small-molecule allosteric ternary SIRT3 PDBs: "
            "binary PDB 9KTK PMID:40454347, fluorogenic p53-AMC PDB 8V15/8V5U, protein-complex PDB 8BBK)."
        ),
        "portfolio_and_gate_consequence": (
            "Syncs EALS-019, EALS-030, EALS-033, EALS-052, and EALS-054 dossiers/anchors with "
            "RUN-P4-044, links NCT02469896 and NCT05959850, and adds 7 non-ALS safety comparators "
            "(295 CT.gov / 320 total studies; 0 tier or frozen-CSV changes)."
        ),
        "primary_sources": (
            "NCT07660614;NCT05222906;NCT02906020;NCT03523728;NCT04221451;NCT05206773;NCT05959850;"
            "NCT02469896;NCT04963270;NCT03235752;NCT04562831;PMID:42649293;PMID:41917433;"
            "PMID:39862880;PMID:40375307;PMID:34873335;PMID:42848371;PMID:40454347"
        ),
        "verification_anchor": "RUN-P4-044",
    },
]
