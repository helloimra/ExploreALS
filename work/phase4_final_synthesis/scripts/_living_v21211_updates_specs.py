"""v2.12.11 Living Research Log entries (UPD-2026-12-16-08..10) and RUN-P4-040 metadata."""
from __future__ import annotations

RUN_P4_040_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-040",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/41a_refresh_citations_lock_v21211.py;"
        "work/phase4_final_synthesis/scripts/41b_v21211_exploratory_tools_calibration_eval.py;"
        "work/phase4_final_synthesis/scripts/41_register_living_intake_v21211.py"
    ),
    "output_artifacts": (
        "schemas/verified_citations_lock.json;"
        "work/phase4_final_synthesis/outputs/run_p4_040_v21211_exploratory_tools_calibration_eval.json;"
        "registries/living_evidence_updates.csv"
    ),
    "datasets_used": "DS_AFDB;DS_GENCODE_V46_COMP_GTF;DS_PDB_CFAP410;DS_PDB_NADSYN1_CYFIP2",
    "tools_and_skills_used": "pubmed-database;source-provenance-verification;living-evidence-intake;tooluniverse",
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-16T08:45:00Z",
    "summary": (
        "Executed v2.12.11 Living Research Log synthesis and SHA-256-verified Tier-A calibration validation "
        "(UPD-2026-12-16-08..10; 148 log entries; 1,152 PMIDs [+16 net-new], 1,024 DOIs [+18: 16 PMID DOIs "
        "+ 1 preprint DOI + 1 anchor backfill DOI], 277 ClinicalTrials.gov records / 302 total studies "
        "unchanged; 0 candidate additions; 0 tier/rank shifts; historical archive tables unchanged across "
        "all 58 hypotheses): benchmarked 25 distinct biomedical tools across 24 scorecard rows (pairing "
        "GenCC and ClinGen: 13 empirical promotions, 5 domain-bounded opt-in, 2 quarantined, 4 unavailable/"
        "superseded; reconciling with the 27-entry cumulative tool registry); triangulated empirical protein "
        "complexes and curated PTMs via hu.MAP 3.0 (PMID:40425816) and OmniPath (PMID:33749993) recovering "
        "CFAP410-NEK1 (tier-1 highest confidence; OmniPath echoes hu.MAP lineage rather than independent "
        "CORUM), YKT6-STX17-SNAP29, DNAJC7-HSPA8 (CORUM + hu.MAP), MAPK10/MAPK3/MAPK8/GSK3B on STMN2 S62, "
        "and PRKCI on YKT6 S174 while filtering REACH/ProtMapper NLP false positives and holding "
        "CFAP410-FBXO3 and CHMP7-LEMD2 unproven; applied AlphaFill 4-metric QC (PMID:36424442; workspace "
        "TCS>0.25 heuristic separating clean fits from apo rotamer clashes on co-crystallized POP/BX7/FAR/"
        "DPO), MobiDB (PMID:39470701: STMN2 coiled-coil IDP blind spot requiring DisProt/NMR/PAE checks), "
        "and 3D-Beacons (PMID:40133787); evaluated splicing, CLIP-seq, and human genetic safety via SpliceAI "
        "(PMID:30661751: CFL1 rs1939212 0.690 donor loss; sub-threshold IL1RL1 rs1420101 0.075 < 0.20 cutoff; "
        "4/18 precomputed lookup nulls), OpenCRAVAT (PMID:32228266: dual SARM1/SLC46A1 3'UTR rs739439; "
        "SpliceAI module populated on 2/18), gene-level GTEx v10 sQTLs (PMID:32913098: CFL1 20 cortex "
        "28,558 bp away across a 3.5 kb gene; MOBP >=100 cervical-cord-positive vs cortex null; CHI3L1 94; "
        "GPNMB 12), ENCORI gene-wide CLIP-seq (starBase v2.0 lineage, PMID:24297251: 10/10 ALS targets "
        "TARDBP-bound vs HBB=0), FinnGen r12 (PMID:36653562), GenCC/ClinGen (PMID:35507016; PMID:26014595), "
        "IMPC homozygous null (-/-) phenotyping (PMID:36305825), and Genebass (PMID:36778668: 7/10 resolved, "
        "3/10 90s timeouts unmeasured); quarantined C2S-Scale-Gemma-2-2B (Q8_0 GGUF; BF16 and 27B untested; "
        "DOI:10.1101/2025.04.14.648850 [preprint]) and BindingDB exact-match REST (0 affinities on 5/8 tested "
        "ALS drugs); and benchmarked SwissADME (PMID:28256516: A-L n=17 curated human/preclinical panel, "
        "0/7 FP [95% CI 59-100%], 6/10 sensitivity, native binary BBB AUROC 0.8000, custom ordinal 0.9214 / "
        "non-TDC n=11 1.0000 with SwissADME training overlap unchecked), Pharos (PMID:36624666), and L1000FWD "
        "(PMID:29420694: 978-gene cancer-line ceiling, inverted API z-score sign)."
    ),
}

V21211_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-16-08",
        "date_iso": "2026-12-16",
        "release_tag": "v2.12.11",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-002;EALS-014;EALS-023;EALS-039;EALS-054;EALS-055;EALS-056;EALS-057;EALS-058",
        "decision_impact": (
            "Grounds CFAP410-NEK1, YKT6-STX17-SNAP29, DNAJC7-HSPA8, STMN2 S62, and YKT6 S174 in curated "
            "proteomic and PTM registries while separating AlphaFill apo-rotamer clashes, MobiDB coiled-coil "
            "IDP blind spots, and NLP text-mining artifacts (0 tier or archive-table changes)."
        ),
        "headline": "Empirical Complex, Curated Kinase-PTM, AlphaFill Cofactor & MobiDB Structural Calibration",
        "prior_state_or_assumption": (
            "Multi-chain AlphaFold 3 hypotheses, predicted kinase-substrate sites, apo AlphaFold cofactor "
            "transplants, and intrinsic-disorder calls had not been benchmarked against curated complexome, "
            "PTM, transplant-clash, and structural-provider registries with explicit negative controls."
        ),
        "new_evidence_or_revision": (
            "(1) Empirical Complex & Curated PTM Triangulation: Across 4/4 positive anchors (C9orf72-SMCR8/WDR41, "
            "CYFIP2 WRC, TBK1-TANK/AZI2) and 0/2 negative pairs (CFAP410-SARM1/IL1RL1), hu.MAP 3.0 "
            "(PMID:40425816) and OmniPath (PMID:33749993) recover CFAP410-NEK1 (tier-1 highest confidence "
            "cluster huMAP3_02277.1; OmniPath echoes hu.MAP lineage rather than independent CORUM), "
            "YKT6-STX17-SNAP29 (Compleat + hu.MAP 3.0), and DNAJC7-HSPA8 (independent CORUM + hu.MAP 3.0), "
            "holding transient CFAP410-FBXO3 and membrane CHMP7-LEMD2 unproven. Curated OmniPath PTMs confirm "
            "LIMK1 on CFL1 S3, TBK1 on OPTN/SQSTM1, MAPK10/MAPK3 (SIGNOR) and MAPK8/GSK3B (KEA) on STMN2 S62 "
            "(separating 7 computational MIMP motif entries), and PRKCI on YKT6 S174, while catching 1 "
            "REACH/ProtMapper NLP false positive (IL1RL1 on RB1 S807; 0 curated edges on SARM1/IL1RL1). "
            "(2) AlphaFill Cofactor QC, MobiDB & 3D-Beacons: Under a workspace transplant clash score heuristic "
            "(TCS > 0.25), AlphaFill (PMID:36424442) cleanly maps YKT6 lipid ligands (GER/DPV), PFKP (ATP/CO), "
            "and NADSYN1 (AMP/DND) while flagging apo-sidechain rotamer clashes on YKT6 (FAR 0.525, 0.86 \u00c5; "
            "DPO 0.711, 1.35 \u00c5), TBK1 (validated inhibitor BX7 0.481, 0.24 \u00c5), and NADSYN1 (co-crystallized "
            "PDB 6OFB POP 0.325, 0.19 \u00c5; proving apo rotamer clash rather than ligand exclusion; 3/12 targets "
            "lack homolog entries). MobiDB (PMID:39470701) maps disorder on CFAP410 (28.5%), CHMP7 (15.7%), "
            "and NEK1 (11.9%, 15 PTMs) but misses coupled-folding disorder on monomeric STMN2 (null fraction "
            "despite 5 phosphoserines, requiring DisProt/NMR and AlphaFold PAE checks); 3D-Beacons "
            "(PMID:40133787) resolves 10/10 targets, while ESMFold (HTTP 410) and EBI Phobius (HTTP 400) "
            "stay unavailable."
        ),
        "portfolio_and_gate_consequence": (
            "Syncs EALS-002, EALS-023, EALS-055, and EALS-057 monographs and triage cards, locking 5 "
            "net-new PMIDs (including hu.MAP 3.0 PMID:40425816). Active portfolio records update across the "
            "remaining 5 affected targets with 0 tier or historical archive table changes."
        ),
        "primary_sources": "PMID:33749993;PMID:36424442;PMID:39470701;PMID:40133787;PMID:40425816",
        "verification_anchor": "RUN-P4-040",
    },
    {
        "update_id": "UPD-2026-12-16-09",
        "date_iso": "2026-12-16",
        "release_tag": "v2.12.11",
        "update_category": "MODEL_REVISION",
        "affected_ids": (
            "EALS-001;EALS-002;EALS-006;EALS-007;EALS-015;EALS-017;EALS-023;EALS-030;"
            "EALS-034;EALS-035;EALS-037;EALS-039;EALS-045;EALS-055;EALS-057;EALS-058"
        ),
        "decision_impact": (
            "Corroborates CFL1 cis-splicing (with sub-threshold SpliceAI on IL1RL1), gene-wide ENCORI "
            "TARDBP CLIP across 10/10 ALS targets, dual SARM1/SLC46A1 3'UTR overlap, gene-level GTEx v10 "
            "sQTLs, and human/mouse genetic safety liabilities across FinnGen r12, GenCC/ClinGen, IMPC, "
            "and Genebass (0 tier changes)."
        ),
        "headline": "SpliceAI, GTEx v10 sQTL, ENCORI CLIP & Biobank Genetic Safety Calibration",
        "prior_state_or_assumption": (
            "Allele-verified AlphaGenome 2 splicing hits, gene-wide TDP-43 CLIP occupancy, CNS gene-level "
            "sQTLs, and systemic human/mouse gene-inhibition pleiotropy had not been cross-checked across "
            "SpliceAI, OpenCRAVAT, GTEx v10, ENCORI, FinnGen r12, GenCC/ClinGen, IMPC, and Genebass."
        ),
        "new_evidence_or_revision": (
            "(1) Splicing, GTEx v10 & Gene-Wide ENCORI CLIP: Across ALS GWAS (PMID:34873335) and biomarker "
            "SNPs, SpliceAI (PMID:30661751; chr8:140300616 control 0.827; 14/18 scored, 4/18 precomputed-API "
            "nulls; WT ceiling on UNC13A rs12608932 0.007) confirms CFL1 rs1939212 donor loss (0.690 vs "
            "AlphaGenome 2 0.417; OpenCRAVAT SpliceAI 0.627, populated 2/18) and gives a sub-threshold score "
            "on IL1RL1 rs1420101 (0.075, below the 0.20 high-recall cutoff, consistent with endothelial-only "
            "splicing). OpenCRAVAT (PMID:32228266) resolves 18/18 consequences/CADD (dual SARM1/SLC46A1 3'UTR "
            "at rs739439; GERP/PhastCons 1/18). Gene-level GTEx v10 (PMID:32913098; direct SNP colocalization/"
            "LD untested) flags CFL1 cortex sQTLs (20 sQTLs, rs2308217 28,558 bp from rs1939212 across a "
            "3.5 kb gene, p=2.38e-6), cervical-cord-positive MOBP (>=100 at page cap vs cortex null in 2-tissue "
            "query, rs1768149 1,388 bp from rs631312, p=7.04e-25), CHI3L1 (94 cortex), and GPNMB (12). ENCORI "
            "(starBase v2.0 lineage, PMID:24297251) shows gene-wide TARDBP CLIP on 10/10 ALS targets (incl. "
            "KCNQ2 11/49 in human motor neurons; HBB=0; site-specific cryptic overlap untested). "
            "(2) Biobank Pleiotropy & Monogenic Safety: FinnGen r12 (PMID:36653562; up to 500,348 Finns; "
            "TCF7L2 p=1.05e-282) flags IL1RL1 rs1420101 on 13 GWS respiratory/atopic hits (Asthma/COPD "
            "p=1.21e-36), CFL1 Height (p=1.15e-16), and nominal GPNMB Parkinson's (p=2.09e-4). GenCC/ClinGen "
            "(PMID:35507016; PMID:26014595; OR2T11 0/0) flag CFAP410 ciliopathy, CYFIP2 DEE65, CLCN3 seizures, "
            "and NEK1 ALS24; IMPC homozygous null (-/-) knockouts (PMID:36305825; Olfr1=0) flag mortality on "
            "Cyfip2/Scfd1/Xpot/Gpx3, immune Spata2, and multi-system Nek1 [46 calls] / G2e3 [32 calls]; "
            "Genebass (PMID:36778668; PCSK9 p=3.58e-132) resolves 7/10 (nominal SPATA2 status epilepticus "
            "p=2.38e-5) with 3/10 (SCFD1/CFAP410/SARM1) 90s timeouts unmeasured."
        ),
        "portfolio_and_gate_consequence": (
            "Syncs EALS-002, EALS-006, EALS-007, EALS-030, EALS-045, EALS-055, and EALS-057 monographs "
            "and triage cards, locking 8 net-new PMIDs (including GTEx PMID:32913098). Active portfolio "
            "records update across the remaining 9 affected targets with 0 tier or archive-table changes."
        ),
        "primary_sources": (
            "PMID:24297251;PMID:26014595;PMID:30661751;PMID:32228266;PMID:32913098;PMID:34873335;"
            "PMID:35507016;PMID:36305825;PMID:36653562;PMID:36778668"
        ),
        "verification_anchor": "RUN-P4-040",
    },
    {
        "update_id": "UPD-2026-12-16-10",
        "date_iso": "2026-12-16",
        "release_tag": "v2.12.11",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-001;EALS-002;EALS-019;EALS-020;EALS-021;EALS-031;EALS-033",
        "decision_impact": (
            "Quarantines C2S-Scale-2B (Q8_0 GGUF) and BindingDB exact-match REST, benchmarks SwissADME "
            "efflux specificity vs passive-boundary false negatives (A-L n=17 slice) alongside Pharos "
            "target recovery, and scopes L1000FWD TARDBP-KD hits to cancer cell lines (0 tier changes)."
        ),
        "headline": "C2S-Scale-2B Quarantine, SwissADME CNS Benchmark, Pharos Polypharmacology & L1000FWD Ceiling",
        "prior_state_or_assumption": (
            "Single-cell language models (C2S-Scale-2B), passive BBB/P-gp filters (SwissADME), "
            "polypharmacology registries (Pharos vs BindingDB REST), and connectivity-map searches (L1000FWD) "
            "had not been calibrated head-to-head on human ALS ground truth with adversarial controls."
        ),
        "new_evidence_or_revision": (
            "(1) C2S-Scale-Gemma-2-2B Calibration Quarantine: Evaluated in Q8_0 GGUF (BF16/27B untested; "
            "DOI:10.1101/2025.04.14.648850 [preprint]) on Itou PBMC (PMID:39731185), Takeuchi spinal/BA4 "
            "snRNA-seq (PMID:41218062), and Kozareva TARDBP-KD (PMID:41256508). Despite baseline cortical "
            "neuron (Jaccard 0.642, rho=0.839) and astrocyte (0.445) generation, it fails decisive CNS "
            "kill-switches: rank-order insensitivity (10/12 exact CNS labels unchanged on reverse/shuffle; "
            "pooled 27-profile broad accuracy rose 0.5185 to 0.7407), 5/5 random-gene collapse to "
            "endothelial cell, and ALS MN myelin hallucination (MBP/MOBP/MOG/PLP1) plus microglia top-20 "
            "ribo/MT shift (0.80 vs 0.05; full-rollout >40% in both) while missing STMN2/UNC13A/NEFL "
            "(PBMC 3,000-HVG accuracy 0.133 at 500 genes, 0.0 at 1,000). "
            "(2) SwissADME, Pharos vs BindingDB REST & L1000FWD: On an alphabetical A-L pre-quota Kp,uu "
            "slice (n=17; 19 M-V drugs and call #37 unmeasured HTTP 403), SwissADME (PMID:28256516) native "
            "binary BBB gives 0/7 FPs (95% CI 59-100%, catching Baricitinib/Deucravacitinib) but 6/10 "
            "sensitivity (native AUROC 0.800 vs Wager 0.843 PMID:22778837, TxGemma 0.907), missing 4 drugs "
            "at BOILED-Egg TPSA/polarity or carrier-uptake bounds (Apilimod PMID:38606777, Censavudine, "
            "Icerguastat rodent proxy, Lamotrigine); custom ordinal (BBB + non-Pgp) reaches 0.921 (n=17) "
            "and 1.000 (non-TDC BBB_Martins n=11, 0/4 FP CI 40-100%, training overlap unchecked). Pharos "
            "(PMID:36624666; Baricitinib 7 incl. AAK1, Apilimod PIKFYVE pAct 7.85, Riluzole 8, Guanabenz "
            "7.82, Bosutinib 52, dummy=0; misses Deucravacitinib/Edaravone) supersedes BindingDB REST "
            "(0 affinities on 5/8 tested ALS drugs). L1000FWD (PMID:29420694; 978 landmark genes; TP53 "
            "50/50 q=1.60e-32; 0/3 random) returns 10 TARDBP-KD hits (min q=0.0041) strictly in cancer "
            "lines (7 prostate, 2 breast, 1 melanoma) with inverted API z-score sign."
        ),
        "portfolio_and_gate_consequence": (
            "Syncs EALS-019 and EALS-020 triage cards and locks C2S-Scale-2B (Q8_0 GGUF) and BindingDB "
            "exact-match REST quarantines with 3 net-new PMIDs and 1 preprint DOI. Active portfolio records "
            "update across the remaining 5 affected targets with 0 tier or historical archive table changes."
        ),
        "primary_sources": (
            "DOI:10.1101/2025.04.14.648850;PMID:22778837;PMID:28256516;PMID:29420694;"
            "PMID:36624666;PMID:38606777;PMID:39731185;PMID:41218062;PMID:41256508"
        ),
        "verification_anchor": "RUN-P4-040",
    },
]
