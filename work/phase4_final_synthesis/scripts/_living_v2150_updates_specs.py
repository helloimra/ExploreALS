"""ExploreALS v2.15.0 Living Research Log entries (UPD-2026-12-17-05..07) and RUN-P4-043 metadata."""
from __future__ import annotations

RUN_P4_043_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-043",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/44a_refresh_citations_lock_v2150.py;"
        "work/phase4_final_synthesis/scripts/44b_v2150_eals059_060_061_discriminating_tests_eval.py;"
        "work/phase4_final_synthesis/scripts/44_register_living_intake_v2150.py;"
        "scripts/build_clinical_trials_ledger.py"
    ),
    "output_artifacts": (
        "schemas/verified_citations_lock.json;"
        "work/phase4_final_synthesis/outputs/run_p4_043_v2150_eals059_060_061_discriminating_tests_eval.json;"
        "registries/clinical_trials_ledger.csv;registries/living_evidence_updates.csv;"
        "registries/phase4_unified_portfolio.csv"
    ),
    "datasets_used": (
        "DS_PDB_KCNMA1;DS_PDB_ACTL6B_BAF;DS_PDB_INSR_IRA;DS_GENCODE_V46_COMP_GTF;"
        "DS_GNOMAD_V41_CONSTRAINT;DS_CRYPTIC;DS029_SPILL;DS_GSE296716_SLAMSEQ;"
        "DS_PXD058981_SCIALO;DS_GSE190442_YADAV"
    ),
    "tools_and_skills_used": (
        "pubmed-database;clinical-trials-database;gnomad-database;pdb-database;"
        "carbon_als.mmcif_parser;source-provenance-verification;living-evidence-intake"
    ),
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-17T23:55:00Z",
    "summary": (
        "Executed v2.15.0 computational discriminating-test evaluations across exploratory Tier 3 "
        "candidates INSR (EALS-061), ACTL6B (EALS-060), and KCNMA1 (EALS-059) with 10 SHA-256-verified "
        "core datasets, locking 16 net-new live-NCBI-verified PMIDs (1,207 PMIDs, 1,079 DOIs, 0 retractions), "
        "3 live-verified ClinicalTrials.gov BK-opener headache/vasodilation provocation trials "
        "(NCT03887325, NCT05378074, NCT07955857; 287 CT.gov / 312 total studies), and 7 live gnomAD v4.1.1 "
        "companion constraint records (83 genes; 0 candidate additions, 0 tier/rank shifts, and 0 diffs on "
        "frozen historical stage tables across all 61 hypotheses): (1) On EALS-061 (INSR), corroborated direct "
        "NMDi-free 4sU SLAM-seq turnover (#1/23 at 1h 0h-adjusted ddNTR=+0.0492, readcount log2FC=-1.368; "
        "#2/23 at 4h Ctrl n=1), identified 4 in silico coordinate-only 18-nt 3'SS candidate windows "
        "(chr19:7169815-7169832(-), chr19:7169818-7169835(-), chr19:7169821-7169838(-), chr19:7169824-7169841(-)) "
        "free of 0-mm/1-mm off-targets and IGF1R/INSRR hits <=2-mm (contrasting 1,001-10,803 2-mm repeat hits "
        "at the CE body/5'SS) passing WT AlphaGenome v1 Exon-7 safety, and retired the 105-nt donor (0 GTEx "
        "reads), parenchymal snRNA arterial dominance (Yadav Endothelial+Pericytes 1.98% despite 394.7 CPM "
        "vs Oligodendrocytes 69.48% and MN 0.44% of spinal INSR UMIs), and covalent Cys551-Cys544 hybrid "
        "heterodimerization (PDB 7S0Q 2.035 Å, PMID:35660159) while leaving p-IR/AKT rescue and IGF1R buffering "
        "unproven; (2) On EALS-060 (ACTL6B), mapped a full antisense FLAM_C Alu repeat trap across the Intron-4 "
        "cryptic exon (0/21 clean 18-nt windows; 24-25 nt escapes still embed 18-nt Alu sub-cores with "
        "3,869-5,461 2-mm hits and collide with Roche/UCL filings), verified 41-aa 0-Lys/Arg tryptic blindness "
        "and wide SH-SY5Y Scialo PXD058981 finite-df 95% CIs (upper bound 41.9-64.4%), retired ClinVar 3D "
        "dominant-vs-recessive enrichment near Pro123-Trp124 (AF-O94805-F1 2 strict AD median 10.02 Å vs "
        "14 AR median 12.45 Å, p=0.417; paralog ACTL6A 6LTJ/7VDV/9UXC p=0.60-1.00), and balanced null Hop "
        "2026 exomes and Cali 2025 unaffected het parents (PMID:39275948) against Brown i3N -31.4% RNA loss, "
        "Faura 9/12 FTLD-TDP, Cali SH-SY5Y DsiRNA pre-rRNA failure, and Ruf/Hop compound nBAF co-depletion "
        "(SMARCC2 P=0.0112) to mandate a 3-arm genetic plus non-tryptic PRM gate before chemistry; (3) On "
        "EALS-059 (KCNMA1), deprioritized pan-neuronal Exon-1 PAS-blocking ASOs (15.6-54.7% live i3N / "
        "41.4-63.4% high-RIN GTEx baseline; 79.96% non-neuronal spinal KCNMA1; live NCBI ClinVar 44 "
        "single-gene P/LP [67 incl. CNVs] and GenCC assertions) and pan-alpha vascular openers (BMS-204352 "
        "failed stroke Phase 3 + NCT03887325/NCT05378074/NCT07955857 dual BK+KCNQ5 provocation), flagged "
        "the mouse Brenner 2005 beta4 kinetic-brake sign inversion (PMID:16261134), Ruf-vs-quarantined-Barretto "
        "GSE330130 KCNMB4 discordance, and spinal oligodendrocyte KCNMB4 bystander risk (90.15% UMIs), and "
        "calibrated 9JO3/9JO4/10AD/8GHF/8S3E cryo-EM geometry behind direct TDP-43-KD iPSC-MN electrophysiology."
    ),
}

V2150_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-17-05",
        "date_iso": "2026-12-17",
        "release_tag": "v2.15.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-061",
        "decision_impact": (
            "Corroborates direct INSR NMD turnover and identifies four in silico IGF1R-sparing 18-nt 3'SS "
            "candidate windows (WT AlphaGenome Exon-7 safe; rescue untested), retiring the 105-nt donor, "
            "parenchymal snRNA arterial dominance, and covalent 7S0Q heterodimerization (0 tier changes)."
        ),
        "headline": "INSR NMD Kinetics, 3'SS ASO Shortlist & Hybrid 7S0Q Dissection",
        "prior_state_or_assumption": (
            "Admission of INSR (EALS-061) left 12h-saturated SLAM-seq decay, healthy lumbar arterial "
            "contamination, hybrid INSR/IGF1R disruption, and IGF1R-sparing ASO targetability unresolved."
        ),
        "new_evidence_or_revision": (
            "(1) NMD Kinetics, Spinal Mass Balance & Hybrid 7S0Q Bounds: Bryce-Smith 2025 NMDi-free 4sU "
            "SLAM-seq (PMID:41120751, GSE296716) ranks INSR #1/23 at 1h (n=2 vs 2; 0h-adjusted new-to-total "
            "ratio ddNTR=+0.0492, readcount log2FC=-1.368) and #2/23 at 4h (Ctrl n=1), corroborating SH-SY5Y "
            "Zeng 2025 preprint SMG1-11j rescue (+1.969 vs non-EJC STMN2 +0.706, PMID:40672339). Across "
            "18,877 GTEx v2 samples, the 105-nt donor has 0 reads and spinal cord C1 ranks 31/42 (1.08% "
            "acceptor, 0.15% donor PSI). Yadav 2023 parenchymal spinal snRNA (PMID:36731429) shows "
            "Endothelial+Pericytes supply 1.98% of UMIs (despite 394.7 CPM per endothelial nucleus) vs "
            "69.48% Oligodendrocytes and 0.44% Motoneurons (bulk dissections may retain vascular/meningeal "
            "tissue; within-cord INSR-B rho=+0.1766 p=0.0264). Unpooled SH-SY5Y Scialo PXD058981 "
            "(PMID:40157355) INSR peptide ELGQGSFGMVYEGNAR is null (shTDP43 0/2 vs control 1/3 p=1.00; "
            "fibril-seeded 0/3 vs control 3/3 p=0.10), Spillman synaptosomes match IGF1R (-0.389 adj. p=0.234 "
            "vs -0.320, PMID:42789089), and cryo-EM PDB 7S0Q (Xu 2022, PMID:35660159) rules out covalent "
            "Cys551-Cys544 (2.035 Å) heterodimerization (favoring ERAD clearance despite 58 L2-IGF1R contacts). "
            "(2) Repeat Trap, Clean 3'SS Coordinates & Signaling Gate: GGGenome v2 exposes 1,001-10,803 2-mm "
            "hits at the CE body/5'SS, whereas four exploratory 18-nt 3'SS windows (chr19:7169815-7169832(-), "
            "chr19:7169818-7169835(-), chr19:7169821-7169838(-), chr19:7169824-7169841(-)) achieve 0 0-mm/1-mm "
            "off-targets (0 IGF1R/INSRR <=2-mm) and pass WT AlphaGenome v1 Exon-7 safety, bounded by UCL "
            "WO2023237638A1/US20250361506A1, IGF1R rise in 4/5 TDP-43-KD cohorts (LOEUF 0.391), and failed "
            "SC rhIGF-1 trials (NCT00035815, PMID:19029516)."
        ),
        "portfolio_and_gate_consequence": (
            "Syncs EALS-061 triage card and active portfolio guardrails with RUN-P4-043 and locks "
            "PMID:35660159 plus live gnomAD v4.1.1 IGF1R/INSRR records (0 tier or historical archive changes)."
        ),
        "primary_sources": (
            "NCT00035815;PMID:19029516;PMID:35660159;PMID:36731429;PMID:40157355;PMID:40672339;"
            "PMID:41120751;PMID:42789089;US20250361506A1;WO2023237638A1"
        ),
        "verification_anchor": "RUN-P4-043",
    },
    {
        "update_id": "UPD-2026-12-17-06",
        "date_iso": "2026-12-17",
        "release_tag": "v2.15.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-060",
        "decision_impact": (
            "Maps a full FLAM_C Alu repeat trap across the ACTL6B Intron-4 cryptic exon, retires ClinVar 3D "
            "dominant-vs-recessive enrichment, and sequences a three-arm genetic plus non-tryptic proteomics "
            "gate strictly ahead of chemistry (0 tier changes)."
        ),
        "headline": "ACTL6B FLAM_C Alu Trap, Tryptic Blind Spot & Biology Gate",
        "prior_state_or_assumption": (
            "Admission of ACTL6B (EALS-060) left Intron-4 repeat-element ASO feasibility, tryptic +23-aa "
            "observability, ClinVar 3D dominant-vs-recessive clustering, and loss-vs-gain mechanism unresolved."
        ),
        "new_evidence_or_revision": (
            "(1) FLAM_C Alu Trap, Exon-4 Skipping & Splicing Replication: RepeatMasker places the entire "
            "Intron-4 dual-fate cryptic exon (69-nt/89-nt) inside an antisense FLAM_C Alu monomer "
            "(chr7:100650555-100650683(+)): 0/21 18-nt windows pass genome specificity (up to 12,339 0-mm "
            "hits), while 24-25 nt boundary escapes (chr7:100650550-100650574(-)) still embed 18-nt FLAM_C "
            "sub-cores (1-3 0-mm, 123-202 1-mm, 3,869-5,461 2-mm; 61-67% GC) and collide with Roche "
            "(WO2023104693, WO2023222858A1) and UCL (WO2023237638A1) filings. Brown 2022 i3N (PMID:35197628) "
            "ACTL6B drops -31.4% (adj. p=6.18e-27, >2x UNC13A -16.0%) with ACTL6A +14.9% (adj. p=0.0076), and "
            "Faura 2025 FTLD-TDP (PMID:40478310) replicates in 9/12 contrasts (adjusted adj. p=0.0033; null in "
            "Type C/adjusted Type A), while GTEx shows native 101-nt Exon-4 skipping (11.24% Pituitary) and "
            "38-70x lower spinal cord depth (Yadav PMID:36731429 94.3% non-neuronal; ACTL6B 80.73% neuronal). "
            "(2) Compound nBAF Loss vs. +23-aa Toxic Gain Gate: Standalone haploinsufficiency is weakened by "
            "Hop 2026 null exomes (P=0.0896, PMID:41917433), Cali 2025 (PMID:39275948: 79 biallelic, 74 "
            "itemized from unaffected het parents, plus 26 autosomal-dominant; Fichera PMID:30656450; "
            "Wenderski PMID:32312822), and human i3Neuron CRISPRi Tian 2021 survival (PMID:34031600), yet "
            "compound nBAF co-depletion (Ruf PMID:41803120 SMARCA2/SMARCC2/SMARCD3; Hop SMARCC2 P=0.0112, "
            "gnomAD v4.1.1 LOEUF 0.153), Cali SH-SY5Y DsiRNA nucleolar 30S/21S pre-rRNA failure, and absent "
            "valid lumbar MN data keep LoF viable. Meanwhile, +23-aa creates a 41-aa (0 Lys/Arg) tryptic blind "
            "spot where SH-SY5Y Scialo PXD058981 (PMID:40157355) Welch 95% CIs admit 10-50% persistence (upper "
            "bound 41.9-64.4%), and AF-O94805-F1 ClinVar 3D mapping around Pro123-Trp124 is null (2 strict "
            "dominant residues median 10.02 Å vs 14 recessive median 12.45 Å, p=0.417, 5 recessive 3.63-8.17 Å; "
            "paralog ACTL6A 6LTJ/7VDV/9UXC PMID:32001526; PMID:35477757; PMID:41657245 partner tests p=0.60-1.00)."
        ),
        "portfolio_and_gate_consequence": (
            "Syncs EALS-060 triage card and active portfolio guardrails with RUN-P4-043 and locks 5 net-new "
            "PMIDs plus live gnomAD v4.1.1 SMARCC2/SMARCA2/SMARCD3 records (0 tier or archive-table changes)."
        ),
        "primary_sources": (
            "PMID:30656450;PMID:32001526;PMID:32312822;PMID:34031600;PMID:35197628;PMID:35477757;"
            "PMID:36731429;PMID:39275948;PMID:40157355;PMID:40478310;PMID:41657245;PMID:41803120;"
            "PMID:41917433;WO2023104693;WO2023222858A1;WO2023237638A1"
        ),
        "verification_anchor": "RUN-P4-043",
    },
    {
        "update_id": "UPD-2026-12-17-07",
        "date_iso": "2026-12-17",
        "release_tag": "v2.15.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-059",
        "decision_impact": (
            "Deprioritizes pan-neuronal Exon-1 PAS-blocking ASOs and pan-alpha vascular BK openers on "
            "constitutive baselines, bidirectional channelopathy risk, and human headache provocation, "
            "gating beta4-selective chemistry behind direct TDP-43-depleted MN electrophysiology (0 tier changes)."
        ),
        "headline": "KCNMA1 Modality Triage: PAS Block & Pan-Alpha Openers Deprioritized",
        "prior_state_or_assumption": (
            "Admission of KCNMA1 (EALS-059) left constitutive Exon-1 ALE baselines, KCNMB4 functional "
            "polarity, human BK-opener vascular headache provocation, and beta4 cryo-EM pocket geometry open."
        ),
        "new_evidence_or_revision": (
            "(1) Constitutive ALE, Mouse Brenner Polarity & Tissue Benchmarks: High-RIN neurons constitutively "
            "use Exon-1 ALE (15.6-54.7% Bryce-Smith PMID:41120751; 43.9% Zeng PMID:41120750), matching "
            "high-RIN (>=8.0) GTEx BA9 (41.4%) and SC C1 (63.4%; 98.2% of samples >=25%; Yadav PMID:36731429 "
            "79.96% non-neuronal KCNMA1, 90.15% oligo KCNMB4 [518.9 vs 172.9 CPM MN, white-matter bystander "
            "caveat], 81.27% microglial KCNMB1). Bidirectional risk (gnomAD v4.1.1 KCNMA1 0.282, KCNMB4 0.374, "
            "KCNMB1 1.447; ClinVar 44 single-gene P/LP [67 incl. CNVs], 0 KCNMB4; GenCC: 8 PNKD3, 2 Liang-Wang "
            "Liang PMID:31152168, 4 CADEDS Bailey 2019 review PMID:31427379) deprioritizes PAS ASOs. Mouse "
            "Brenner 2005 (PMID:16261134) proved Kcnmb4-/- causes BK GoF seizures, while Hop exomes "
            "(PMID:41917433), quarantined raw-only Spiteri proteomics (PMID:41028049; 19 unimputed peptides, "
            "0 FDR markers), and 5/6 adjusted Faura contrasts (PMID:40478310) are null and Ruf M1 KCNMB4 "
            "(-28.2%, PMID:41803120) opposes quarantined Barretto preprint GSE330130 MNs (3.1-6.0x up; 95.1% "
            "1 control donor, min5 p=0.262). (2) Vascular Toxicity & Cryo-EM Selectivity: BK/KCNQ5 opener "
            "BMS-204352 (Gribkoff PMID:11283675; Dupuis PMID:11890900) failed stroke Phase 3 (Jensen 2002 "
            "review PMID:12481191) and provokes dual BK+KCNQ5 headache: NCT03887325 (N=43; migraine 21/22 vs "
            "0/22 placebo, p<0.0001, Al-Karagholi PMID:34252916), NCT05378074 (CT.gov status Unknown; "
            "published N=21 completed 11/21 vs 4/21 placebo, p=0.02, Al-Khazali PMID:38890563), and "
            "NCT07955857 (recruiting as of Dec 2026, estimated N=30; 0 ALS trials). Superposing 6V22/6V35 "
            "(PMID:31815672), 9JO3/9JO4 (Park PMID:39947888; +65 offset; A1L4E 0 Cl/7 F), 8GHF cholesterol "
            "(Tao PMID:37098056), rabbit 8S3E (Redhardt PMID:38553946), and 10AD NS1619 (Gonzalez-Sanabria "
            "PMID:41591909) places 9JO3/9JO4 0.24-0.45 Å from 8GHF cholesterol and 5.86-6.15 Å from KCNMB4 "
            "Phe35 (MPO 3.496/2.526) and projects 10AD 4.45 Å from KCNMB4 Glu12 (0 alpha+beta4+ligand or "
            "KCNMB1 PDBs)."
        ),
        "portfolio_and_gate_consequence": (
            "Syncs EALS-059 triage card and active portfolio guardrails with RUN-P4-043, locking 10 net-new "
            "PMIDs, 3 ClinicalTrials.gov provocation trials (287 CT.gov / 312 total), and KCNMB4/KCNMB1 "
            "gnomAD v4.1.1 records (0 tier or historical archive changes)."
        ),
        "primary_sources": (
            "NCT03887325;NCT05378074;NCT07955857;PMID:11283675;PMID:11890900;PMID:12481191;"
            "PMID:16261134;PMID:31152168;PMID:31427379;PMID:31815672;PMID:34252916;PMID:36731429;"
            "PMID:37098056;PMID:38553946;PMID:38890563;PMID:39947888;PMID:40478310;PMID:41028049;"
            "PMID:41120750;PMID:41120751;PMID:41591909;PMID:41803120;PMID:41917433"
        ),
        "verification_anchor": "RUN-P4-043",
    },
]
