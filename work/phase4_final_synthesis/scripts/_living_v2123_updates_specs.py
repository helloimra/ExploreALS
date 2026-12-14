"""v2.12.3 Living Research Log entries (UPD-2026-12-14-07/08/09) and RUN-P4-032 metadata."""
from __future__ import annotations

RUN_P4_032_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-032",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/33a_refresh_citations_lock_v2123.py;"
        "work/phase4_final_synthesis/scripts/33b_v2123_sarm1_baricitinib_phospho_eval.py;"
        "work/phase4_final_synthesis/scripts/33_register_living_intake_v2123.py"
    ),
    "output_artifacts": (
        "schemas/verified_citations_lock.json;"
        "registries/clinical_trials_ledger.csv;"
        "work/phase4_final_synthesis/outputs/run_p4_032_v2123_sarm1_baricitinib_phospho_eval.json;"
        "registries/living_evidence_updates.csv"
    ),
    "datasets_used": "DS_GENCODE_V46_COMP_GTF;DS005_BYE;DS_PDB_6VN8;DS_PXD043641_KONIG",
    "tools_and_skills_used": "pubmed-database;clinical-trials-database;pdb-database;ensembl-database;tooluniverse-gene-liability;living-evidence-intake",
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-14T18:30:00Z",
    "summary": (
        "Executed v2.12.3 Living Research Log synthesis and targeted monograph/card synchronization across "
        "SARM1 17q11.2 cortical pQTL paradox dissection (UPD-2026-12-14-07, EALS-030), Baricitinib 2,500 nM "
        "polypharmacology decoupling and pilavapadin CNS safety bounds (UPD-2026-12-14-08, EALS-019), and "
        "human ALS motor-neuron phosphoproteomics verification (UPD-2026-12-14-09, EALS-002/030/019/057/058): "
        "locked 19 net-new peer-reviewed PMIDs and 3 non-ALS pilavapadin safety comparator NCTs to 1,054 PMIDs, "
        "924 DOIs, and 252 ClinicalTrials.gov records (277 total studies) with 0 portfolio additions and 0 "
        "frozen-CSV changes across all 58 hypotheses."
    ),
}

V2123_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-14-07",
        "date_iso": "2026-12-14",
        "release_tag": "v2.12.3",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-030",
        "decision_impact": (
            "Dissects and narrows the Wingo cortical pQTL paradox without falsifying EALS-030 (SARM1): "
            "falsifies common coding-epitope proxies (0/266), identifies GTEx v10 BA9 outlier polarity and "
            "positive coding MANE txQTL, calibrates the rs35714695 cryptic exon via Snaptron, leaves "
            "protein-vs-txQTL inversion and 17q11.2 pleiotropy open, and holds Tier 2 Exploratory (0 rank shifts)."
        ),
        "headline": "SARM1 17q11.2 Cortical pQTL Paradox Dissection, Isoform txQTL & Cryptic Exon Calibration",
        "prior_state_or_assumption": (
            "Wingo 2025 negative cortical SARM1 pQTL (Z=-5.53) versus ALS gain-of-function biology had not been "
            "dissected across coding-epitope proxies, 54-tissue GTEx v10 sign polarity, transcript-level txQTLs, "
            "and Snaptron splice-junction calibration."
        ),
        "new_evidence_or_revision": (
            "(1) Coding-Proxy Falsification, GTEx v10 Tissue Split & Coding-vs-Noncoding txQTL: Across 266 unique "
            "1000G EUR proxies (r2>=0.20 or |D'|>=0.80), 0/266 are SARM1 coding, indel, or canonical splice "
            "variants (7/7 exonic proxies sit in 3'-UTR), falsifying common coding-epitope artifacts while leaving "
            "isoform shifts and protein turnover open. Across 54 GTEx v10 tissues, SARM1 reaches significance in 9 "
            "tissues (+8 positive vs 1 negative), with Brain_Frontal_Cortex_BA9 (NES=-0.2368, p=1.85e-5; "
            "Brain_Cortex -0.1586, p=0.00987) the sole negative significant tissue versus positive Putamen "
            "(+0.2300), Tibial Nerve (+0.1506, Schwann/stromal bulk), Whole Blood (+0.0742), and cervical spinal "
            "cord (+0.0783, NS). Open Targets v4 resolves a transcript switch at Wingo L1 rs2239910 (PIP=0.9998; "
            "gene-level BA9 eQTL null p=0.976): ALS risk C increases coding MANE ENST00000585482 in Brain_Cortex "
            "(beta=+0.5301, p=8.524e-14), whereas protective A at rs35714695 increases non-coding retained-intron "
            "ENST00000585453 (cds=0 bp, beta=+0.6203, p=2.62e-8) in cerebellum. "
            "(2) Snaptron Cryptic-Exon Calibration & Open Paradox: AlphaGenome v1 (29 CNS biosamples, zero "
            "non-CNS tracks) predicts rs35714695 (chr17:28392769:G>A, AVI=15.86) activates an in-frame 60-bp "
            "cryptic exon chr17:28392765-28392824(+) (20 aa, 0 stops) between K641 and catalytic E642 "
            "(PMID:28334607; PMID:31439792; expression-scaled SPLICE_JUNCTIONS raw=+1.881 cerebellum, not a 0-to-1 "
            "probability). Snaptron confirms exact-coordinate existence (58 upstream / 65 downstream GTEx samples; "
            "297 upstream / 406 downstream SRAv3h samples) at very low bulk ratio (0.0180-0.0254%; 9/110=8.2% "
            "Brain), 6.2x-8.7x below rival E642-deleting alt-3'SS chr17:28388540-28395907(+) (436 GTEx / 2,369 "
            "SRAv3h). Cortical protein-vs-MANE-txQTL sign inversion and 17q11.2 pleiotropy stay open (POLDIP2 "
            "19/19 positive, BA9 +0.245 p=1.73e-7; TMEM199 6/6; SLC46A1 top L2G 0.2139; Wingo PMID:40921788)."
        ),
        "portfolio_and_gate_consequence": (
            "Preserves EALS-030 (SARM1) Tier 2 Exploratory status and updates its monograph Section 01 without "
            "changing ranks, tiers, or frozen historical CSVs; locks PMID:28334607 and PMID:31439792."
        ),
        "primary_sources": "PMID:28334607;PMID:31439792;PMID:40921788",
        "verification_anchor": "RUN-P4-032",
    },
    {
        "update_id": "UPD-2026-12-14-08",
        "date_iso": "2026-12-14",
        "release_tag": "v2.12.3",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-019",
        "decision_impact": (
            "Decouples Bye 2026 #2/107 Baricitinib (2,500 nM = 657x NADALS CSF 3.804 nM) from EALS-019 Arm B as "
            "unattributable high-dose polypharmacology, corrects Konig 2026 to Cas9 CRISPRko, logs pilavapadin "
            "loading-dose CNS AEs versus non-loading NCT06203002 and heuristic gene liabilities, and holds all 58 "
            "tiers unchanged."
        ),
        "headline": "Baricitinib 2,500 nM Polypharmacology Decoupled From EALS-019 Arm B & Pilavapadin Safety",
        "prior_state_or_assumption": (
            "Bye 2026 #2/107 Baricitinib survival rescue (2,500 nM) sat alongside EALS-019 Arm B without "
            "full ChEMBL diluted-lysate Kinobeads deconvolution, PDB 4W9X hinge parity, Table 12 ceiling review, "
            "or clinical AAK1 safety bounds."
        ),
        "new_evidence_or_revision": (
            "(1) Polypharmacology, Structural Parity & Bye 2026 Censoring: ChEMBL curation (411 rows; Klaeger "
            "2017 PMID:29191878; Stebbing 2020 PMID:32473600 hNAK affinities) finds 27 biochemical or "
            "lysate-competition hits (excluding cellular STAT3 32 nM), with 22 non-JAK diluted-lysate Kinobeads "
            "hits <=2,500 nM (AAK1 46 nM, non-kinase SEPTIN9 84 nM [co-elution unseparated], MARK3/PKN1 104 nM, "
            "MARK2 125 nM, BMP2K 216 nM, EIF2AK1 335 nM; intact-cell 1-5 mM ATP IC50 unmeasured; JAK1 shift "
            "21.8x). GAK is refuted as driver (4,862 nM lysate; catalytic GAK mitophagy/autophagy PMID:34468012, "
            "PMID:34671015 vs kinase-independent C-terminal KO rescue PMID:42149668). PDB 4W9X (BMP2K+3JW; "
            "Sorrell 2016 PMID:26853940) matches PDB 6VN8 (JAK2+3JW; Davis 2021 PMID:33570945) hinge binding "
            "(5 vs 3 classical H-bonds plus 1 O...O contact; 4 vs 0 bridging waters). Bye 2026 (PMID:41286450) "
            "Stage 5 withdraws CNTF/IGF-1/BDNF yet Table 9 IL6ST rises (+0.2914, adj. p=0.0213), while 14/16 "
            "donors hit assay ceiling (0/106 partial q<0.10). "
            "(2) Arm B Polarity, Pilavapadin Safety & Heuristic Liabilities: EALS-019 Arm B stays Keep "
            "Exploratory on Konig 2026 Cas9 CRISPRko (PMID:41832177, TYK2 #3, EIF2AK1 #18,262; correcting "
            "CRISPRi label), offset by JAK1-KD VCAM1+ astrocytes (Leng 2022 PMID:36303069) and protective "
            "IFN-gamma/STAT1-3 vincristine axon survival (Murata 2023 PMID:37187216). EIF2AK1 is downgraded "
            "(Tian 2021 PMID:34031600 -AO CRISPRi null; opposing mitophagy PMID:38340717 vs PMID:40344059). "
            "Loading-dose pilavapadin (LX9211) raises AE withdrawals in NCT04455633 (16.0% at 100/10 mg, 26.4% "
            "at 200/20 mg vs 3.7% placebo; dizziness 15.1%/27.4% vs 1.9%) and NCT04662281 (34.2% vs 9.8% at "
            "200/20 mg), whereas non-loading NCT06203002 has 0 posted results (Dec 2026); AAK1 substrate AP2M1 "
            "causes DEE (PMID:31104773; heuristic 0-100 rubric: AP2M1 100.0, JAK1 90.0, AAK1 64.0, TYK2 55.0)."
        ),
        "portfolio_and_gate_consequence": (
            "Updates EALS-019 active card and triage dossier (Tier 4 Parked unchanged; 0 additions or frozen-CSV "
            "diffs), adds 3 pilavapadin safety comparator trials to clinical_trials_ledger.csv, and locks 10 PMIDs."
        ),
        "primary_sources": (
            "PMID:29191878;PMID:32473600;PMID:34468012;PMID:34671015;PMID:42149668;PMID:26853940;"
            "PMID:33570945;PMID:41286450;PMID:41832177;PMID:36303069;PMID:37187216;PMID:34031600;"
            "PMID:38340717;PMID:40344059;PMID:31104773;NCT04455633;NCT04662281;NCT06203002"
        ),
        "verification_anchor": "RUN-P4-032",
    },
    {
        "update_id": "UPD-2026-12-14-09",
        "date_iso": "2026-12-14",
        "release_tag": "v2.12.3",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-002;EALS-019;EALS-030;EALS-057;EALS-058",
        "decision_impact": (
            "Verifies 5 CC BY 4.0 human phosphoproteomics cohorts against UniProt Isoform-1, logs human MN "
            "STMN2 S62 (thapsigargin Day 1/Day 2 vs DMSO, opposing canonical JNK polarity), SARM1 S548, and "
            "AP2M1 T156 observability, quarantines 2 mouse phosphoproteomics arms, and confirms zero open human "
            "postmortem ALS phosphoproteomes (0 rank shifts)."
        ),
        "headline": "Human ALS Motor-Neuron Phosphoproteomics Review: STMN2 S62, SARM1 S548 & Assay Gaps",
        "prior_state_or_assumption": (
            "Human ALS and motor-neuron phosphoproteomic observability for STMN2 S62, SARM1 S548, AP2M1 T156, "
            "AAK1, PRKD2 S710, and CFAP410 had not been checked against canonical UniProt Isoform-1 coordinates "
            "or separated from mouse phosphoproteomics datasets."
        ),
        "new_evidence_or_revision": (
            "(1) Human ALS iPSC-MN & fALS Phosphoproteomics (Isoform-1 Verified): Zero open human postmortem "
            "ALS spinal/BA4/CSF, TARDBP-KD neuronal, or inducible-mitophagy phosphoproteomes exist as of Dec "
            "2026; mouse TTBK1/TTBK2-KO AIS phosphoproteomics (Anderson 2026 PMID:43138301) and the mouse-only "
            "phosphoproteomics arm of Caldi Gomes 2024 (PMID:38849340, 4 mouse models; study also profiled human "
            "PFC total omics) stay quarantined. Canonical 6-char Swiss-Prot plus gene-ownership verification "
            "(rejecting 9 Vargas paralogs and 8 Watts TrEMBL rows) across 5 CC BY 4.0 human cohorts shows in "
            "Watts 2023 (PMID:38314348, ALS iPSC-MN, 8,003 sites) a thapsigargin Day 1/Day 2 vs DMSO STMN2 S62 "
            "drop (author protein-normalized -0.93 log2FC, p=0.00483/0.04977, Perseus SAM s0>0 q=0.0332/0.0472, "
            "failing author significance gate; total STMN2 -0.35/-0.12; +MAP4K4i null q=1.0). This opposes "
            "canonical JNK1 S62/S73 inhibition of SCG10 MT-depolymerizing activity (Tararuk 2006 PMID:16618812) "
            "and JNK-driven SCG10 degradation (Shin 2012 PMID:23188802) alongside unengaged JUN S63 (-0.12/-0.15). "
            "Watts 2023 also detects flat SARM1 S548 (+0.045, q=0.828; Murata 2018 PMID:30333228), RB1CC1 S222, "
            "and 10 null AAK1 sites. "
            "(2) fALS IMAC, WT i3 LMN & Poly-PR/NEK1: Aly 2023 (PMID:37488208; Correction PMID:37698628) fALS "
            "hiPSC-MN IMAC (pTyr=0.47%; 3 Ctrl vs 8 Pt) yields 1 Class-I plus 1 unlocalized Class-II patient-only "
            "AAK1 peptide (2 duplicates collapsed), while control PMIs (45-144 h, Welch p=0.0240) confound MOESM3 "
            "synaptic proteome. Basal WT i3 LMNs (Vargas 2026 PMID:41980068, 6,057 sites) detect AP2M1 T156, "
            "PRKD2 S710, CFAP410 S177, STMN2 S50/S62, SARM1 S54/S572, and KCNQ2 S507/S806. Wang 2025 "
            "(PMID:40140908, protein-level global phosphoproteomics) logs SRSF7 +1.047 and isoform-mismatched "
            "PKN1; Agarwal 2026 (PMID:42947405) shows NEK1 mutants (NEK1 S14A/T156A/S418A) retain the "
            "kinase-dependent CFAP410 (256 aa) shift (exact site unmapped)."
        ),
        "portfolio_and_gate_consequence": (
            "Syncs EALS-002 (STMN2), EALS-030 (SARM1), EALS-057 (CFAP410), and EALS-058 (TBK1) with human MN "
            "phosphosite observability (0 tier/rank/frozen-CSV changes) and locks 7 net-new human/comparator PMIDs."
        ),
        "primary_sources": (
            "PMID:43138301;PMID:38849340;PMID:38314348;PMID:16618812;PMID:23188802;PMID:30333228;"
            "PMID:37488208;PMID:37698628;PMID:41980068;PMID:40140908;PMID:42947405"
        ),
        "verification_anchor": "RUN-P4-032",
    },
]
