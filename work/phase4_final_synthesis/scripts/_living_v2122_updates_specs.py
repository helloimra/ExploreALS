"""v2.12.2 Living Research Log entries (UPD-2026-12-14-05 & UPD-2026-12-14-06) and RUN-P4-031 metadata."""
from __future__ import annotations

RUN_P4_031_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-031",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/32a_refresh_citations_lock_v2122.py;"
        "work/phase4_final_synthesis/scripts/32b_v2122_kinome_phospho_kcnq2_eval.py;"
        "work/phase4_final_synthesis/scripts/32_register_living_intake_v2122.py"
    ),
    "output_artifacts": (
        "LICENSE-DATA.md;"
        "schemas/verified_citations_lock.json;"
        "work/phase4_final_synthesis/outputs/run_p4_031_v2122_kinome_phospho_kcnq2_eval.json;"
        "registries/living_evidence_updates.csv"
    ),
    "datasets_used": (
        "DS005_BYE;DS_GENCODE_V46_COMP_GTF;DS_ZENG_APA;"
        "DS_BRYCE_APA;DS_PDB_7ANW;DS_PDB_7DJT"
    ),
    "tools_and_skills_used": "pubmed-database;pdb-database;ensembl-database;living-evidence-intake",
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-14T13:15:00Z",
    "summary": (
        "Executed v2.12.2 cross-linked Living Research Log synthesis across ALS kinome CRISPR/drug/genetic screens, "
        "KCNQ2 Exon-17 APA/CLIP/long-read coordinate locking, and Smeyers 2025 human iNeuron phosphoproteomics "
        "calibrated against non-commercial EMBL-EBI/Google DeepMind AlphaFold Kinome (added Section 4 CC BY-NC 4.0 "
        "notice in LICENSE-DATA.md with strict zero-rehosting sanitization; locked PMID:25998125 and PMID:37384704 "
        "to 1,035 PMIDs and 905 DOIs; 0 portfolio additions and 0 frozen-CSV changes across all 58 hypotheses)."
    ),
}

V2122_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-14-05",
        "date_iso": "2026-12-14",
        "release_tag": "v2.12.2",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-002;EALS-006;EALS-019;EALS-020;EALS-030;EALS-058",
        "decision_impact": (
            "Adds kinome CRISPR, drug, and genetic bounds plus a KCNQ2 Exon-17 APA and CK2 axon-initial-segment "
            "guardrail across active dossiers while holding all 58 hypotheses, tiers, ranks, and frozen CSVs unchanged."
        ),
        "headline": "ALS Kinome CRISPR and Drug Bounds Plus KCNQ2 Exon-17 CK2 AIS Guardrail",
        "prior_state_or_assumption": (
            "Kinome CRISPR modifiers, Bye 2026 single-dose kinase pharmacology, Hop 2026 novel-gene FDR denominators, "
            "and KCNQ2 Exon-17 alternative polyadenylation versus Ankyrin-G retention had not been audited jointly."
        ),
        "new_evidence_or_revision": (
            "(1) Staged Kinome CRISPR, Drug & Exome Bounds (0 Additions): Across 91 ALS kinome/substrate genes, "
            "excluding Mendelian ALS controls from Hop 2026 exomes (PMID:41917433) yields 0 novel hits at q<0.10 "
            "(MARK3 collapses to q=0.483); Wingo 2025 Table S11 (PMID:40921788) confirms TBK1 LOF causality "
            "(SMR beta -0.225), flags inverted negative SARM1 sign (-0.069), and fails SMR on OPTN (p=0.476). "
            "Konig 2026 dividing-progenitor hits (PMID:41832177) fail safety/lineage (CDC7 -6.54, PLK1 -3.97 "
            "neurotoxic in Tian 2021 PMID:34031600; TTBK2 ciliopathy/Purkinje liability, Hop p=0.655); TBK1, IKBKE, "
            "and JAK1 KD raise astrocyte reactivity (Leng 2022 PMID:36303069), while CSNK2A1/2 KD raise microglial "
            "activation (Drager 2022 PMID:35953545). In Bye 2026 (PMID:41286450; Untreated-vs-DMSO +0.54 d p=0.013), "
            "0/107 drugs target CSNK1D/E, CK2, MARK2, JNK, or TBK1; 4 single-dose Ser/Thr drugs read null "
            "near/below untreated baseline (Trametinib +0.56 d q=0.468; 3 below); Lithium (5.0 uM Li+) is sub-Ki; "
            "Baricitinib hits JAK1/2 plus AAK1/BMP2K; Apilimod (+1.84 d) opposes PIKFYVE CRISPRi toxicity (-2.76). "
            "(2) KCNQ2 Exon-17 Lock, APA & CK2 Guardrail: GENCODE v46 locks S810 (chr20:63406833-63406835(-)), "
            "Ankyrin-G I834-D844 (63406731-63406763(-)), and Exon 5 (126 bp) with 0 Zeng 2025 (PMID:41120750) and 0 "
            "Kozareva 2025 preprint (PMID:41256508) CLIP peaks in Exon 17/3'Ext/Intron 16; Bryce-Smith 2025 Table S3 "
            "(PMID:41120751) logs 7 KCNQ2 APA rows (6 cortical 3'UTR rows downstream of stop 63406644-63406646(-), "
            "potentially coupling to Keuss 2026 neurite rise PMID:43015463 vs Ruf 2026 nuclear drop PMID:41803120, "
            "plus 1 SK-N-DZ Intron-8 IPA). Retained Exon-17 CK2 S839/S843 anchoring (Xu 2015 PMID:25998125) plus "
            "dominant-negative KCNQ2-deltaE5 (Joseph 2025 PMID:41174170) preserve CNS CK2 AIS liability; Bolger 2026 "
            "preprint (PMID:41542389) and Conlon 2018 (PMID:30003873) keep rare isoforms, CAMK2B, and PKN1 exploratory."
        ),
        "portfolio_and_gate_consequence": (
            "Holds all 58 portfolio verdicts, tiers, ranks, and frozen historical CSVs unchanged (0 additions), locks "
            "PMID:25998125, and adds kinome safety and KCNQ2 CK2 AIS guardrails."
        ),
        "primary_sources": (
            "PMID:41917433;PMID:40921788;PMID:41832177;PMID:34031600;PMID:36303069;PMID:35953545;"
            "PMID:41286450;PMID:41120750;PMID:41256508;PMID:41120751;PMID:43015463;PMID:41803120;"
            "PMID:25998125;PMID:41174170;PMID:41542389;PMID:30003873"
        ),
        "verification_anchor": "RUN-P4-031",
    },
    {
        "update_id": "UPD-2026-12-14-06",
        "date_iso": "2026-12-14",
        "release_tag": "v2.12.2",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-002;EALS-023;EALS-030;EALS-057;EALS-058",
        "decision_impact": (
            "Logs non-commercial Smeyers 2025 phosphoproteomics calibration ceilings, basal TBK1 insensitivity, "
            "exploratory RIPK1/SARM1 watch bounds, and a Section 4 CC BY-NC 4.0 notice in LICENSE-DATA.md (0 shifts)."
        ),
        "headline": "Smeyers 2025 iNeuron Phosphoproteome Calibration & Non-Commercial Kinome Notice",
        "prior_state_or_assumption": (
            "Basal human iNeuron TBK1/OPTN phosphoproteomics had not been calibrated against an unbiased protein-disjoint "
            "background, source protein-level normalization, or non-commercial AlphaFold Kinome licensing boundaries."
        ),
        "new_evidence_or_revision": (
            "(1) Unbiased Calibration, Normalization & CC BY-NC 4.0 Notice: Crossing Smeyers 2025 (PMID:41171761) "
            "cortical iNeurons (Table S8 [mmc9] is protein-level-corrected in source, requiring TBK1/OPTN "
            "protein-depletion guards and E696K het proteome-wide TMT quarantine -0.189, separate from G217R hiPSCs) "
            "with EMBL-EBI/Google DeepMind AlphaFold Kinome (CC BY-NC 4.0 LICENSE-DATA.md Section 4; raw payloads "
            "never re-hosted) against 412 protein-disjoint flat sites separates full Table S11 direct TBK1 substrates "
            "(15/17, AUROC=0.887; 6 pre-2025 0.978, 9 Smeyers-novel 0.826) yet reads 0.555 detected-only (0.531 excl "
            "S11; 0.453 scoring unmapped sites as zero under 33.1% vs 17.6% missingness) on chronic TBK1 KO down "
            "cascades. Stratified protein-block rewiring passes both Student and Welch only in TBK1 KO down "
            "(PRKD1/2/3, IKBKB, TBK1 #8 q=0.019; 0 PKC) and OPTN KO up (CMGC [S/T]-P; MAPK14 T180 trends down, "
            "ERK1/2 mild upward trend, diphosphorylated STMN2 pS50;pS62 +0.30 p=0.027); E696K hom CK2 up (Student "
            "q=0.149 vs Welch q=0.037) and PKC down are estimator-discordant. "
            "(2) Basal Insensitivity & Exploratory ALS Substrate Watch: Because canonical RB1CC1 pS222 reads flat "
            "(-0.08) in basal TBK1 KO with intact IKBKE, null basal readouts on predicted TBK1 ALS sites (CFAP410 "
            "S201, YKT6 S159, FUS S462, ATXN2 S431) stay unproven. Zero watch sites clear panel FDR (647 sites): "
            "EIF2AK3 T982 is measured and flat; AMPK-mediated inhibitory RIPK1 pS416 (Zhang 2023 PMID:37384704; "
            "distinct from unmeasured TBK1 target T189, Xu 2018 PMID:30146158) dips nominally (Welch q=0.418) with "
            "unmeasured PRKAA1 T183/PRKAA2 T172; SARM1 pS373 (Welch p=0.086, opposite-sign E696K, 0 interchain "
            "contacts in 7DJT PMID:33944777 vs 3 in 7ANW PMID:33185189) stays exploratory."
        ),
        "portfolio_and_gate_consequence": (
            "Preserves all 58 portfolio tiers, ranks, verdicts, and frozen historical CSVs (0 diffs), locks PMID:37384704 "
            "(1,035 PMIDs, 905 DOIs), and enforces Section 4 CC BY-NC 4.0 attribution and zero raw-payload re-hosting."
        ),
        "primary_sources": "PMID:41171761;PMID:37384704;PMID:30146158;PMID:33944777;PMID:33185189",
        "verification_anchor": "RUN-P4-031",
    },
]
