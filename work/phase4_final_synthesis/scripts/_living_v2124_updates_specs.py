"""v2.12.4 Living Research Log entries (UPD-2026-12-14-10..13) and RUN-P4-033 metadata."""
from __future__ import annotations

RUN_P4_033_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-033",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/34a_refresh_citations_lock_v2124.py;"
        "work/phase4_final_synthesis/scripts/34b_v2124_primary_hygiene_and_crosstalk_eval.py;"
        "work/phase4_final_synthesis/scripts/34_register_living_intake_v2124.py"
    ),
    "output_artifacts": (
        "schemas/verified_citations_lock.json;"
        "registries/clinical_trials_ledger.csv;"
        "work/phase4_final_synthesis/outputs/run_p4_033_v2124_primary_hygiene_and_crosstalk_eval.json;"
        "registries/living_evidence_updates.csv"
    ),
    "datasets_used": "DS_GSE190442_YADAV;DS_GNOMAD_V41_CONSTRAINT;DS_PDB_7CR2;DS_PDB_CGAS_STING",
    "tools_and_skills_used": "pubmed-database;clinical-trials-database;pdb-database;gnomad-database;source-provenance-verification;living-evidence-intake",
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-14T20:30:00Z",
    "summary": (
        "Executed v2.12.4 Living Research Log synthesis, live trial refresh, and targeted monograph/card "
        "synchronization across primary assay-hygiene firewalls (UPD-2026-12-14-10: Guise 2024 mmc7 "
        "2,237/2,238 alignment error, age/depth confounding, Ruf 2026 UNC13A/SYT7 nuclear retention, "
        "and Ryan 2025 11/14 Halo-vs-IF inversion), species-divergent mouse HDAC6-TRIM56-cGAS bounds, "
        "PPIA-vs-PPIF paralog selectivity, SARM1-BAX soma-vs-NMJ boundaries, and live NO-ALS/IMSB301 trials "
        "(UPD-2026-12-14-11), TDP-43 7PY2-vs-8CG3 180-degree strain flip, 2C2L +1 numbering offset, and KCNQ2 "
        "Guo 2026 perturbation-polarity contrast (UPD-2026-12-14-12), and off-portfolio sGC GC-2 isoform plus "
        "PKG1-STUB1-PDE9A Living Watch (UPD-2026-12-14-13): locked 13 net-new peer-reviewed PMIDs and 4 "
        "net-new plus 1 refreshed CT.gov records to 1,067 PMIDs, 937 DOIs, and 256 ClinicalTrials.gov records "
        "(281 total studies) with 0 portfolio additions and 0 frozen-CSV changes across all 58 hypotheses."
    ),
}

V2124_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-14-10",
        "date_iso": "2026-12-14",
        "release_tag": "v2.12.4",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-001;EALS-034;EALS-038;EALS-056",
        "decision_impact": (
            "Installs three primary assay-hygiene firewalls without changing portfolio tiers or ranks: "
            "bars unadjusted Guise 2024 mmc7 rank-mining (2,237/2,238 Col A misalignment, +15.8 yr age gap, "
            "37.50% detection drop), flags Ruf 2026 nuclear retention sign inversion on UNC13A/SYT7, "
            "and bounds Ryan 2025 Halo-TDP-43 Up screens (11/14 invert)."
        ),
        "headline": "Primary Assay Firewalls: Guise mmc7 Alignment, Ruf Nuclear Retention & Ryan Halo Inversion",
        "prior_state_or_assumption": (
            "Guise 2024 mmc7 correlation ranks, Ruf 2026 nuclear snRNA fold-changes on cryptic-exon targets, "
            "and Ryan 2025 Halo-TDP-43 CRISPRi upward hits had not been bounded together as primary-data "
            "confounding and assay-sign firewalls."
        ),
        "new_evidence_or_revision": (
            "(1) Guise 2024 mmc7 Alignment, Age & Detection-Depth Firewall: Re-inspecting Guise 2024 "
            "(PMID:38183652) raw single-motor-neuron proteomics mmc3.xlsx (3,368 proteins across 100 single MNs: "
            "25 CTL, 15 NON, 29 MLD, 13 MOD, 18 SEV) against mmc7.xlsx (Combined_Correlations, n=2,238) proves "
            "Column A (UniProt accession) is misaligned against Column B (gene symbol) in 2,237/2,238 rows "
            "(99.96%; sole match Q1KMD3=HNRNPUL2). Global Spearman r skews negative across 1,812/2,238 proteins "
            "(80.97%, median r=-0.3297), driven by a 37.50% median per-protein detection drop from CTL (0.6400) "
            "to NON (0.4000) and a +15.8-year Table 1 age gap (ALS 71.3 SD 8.01 vs CTL 55.5 SD 6.38 yr, "
            "p=0.00192; PMI matched 15.3 vs 15.7 h). Removing controls collapses unimputed mmc3 WithinALS slopes "
            "on PSMC4 (-0.6395 to -0.3075, p=0.092), STUB1 (-0.5559 to -0.0080, p=0.961), USP14 (-0.5462 to "
            "+0.0666, p=0.598), and HSP90AA1 (-0.5727 to -0.1023, p=0.383). "
            "(2) Nuclear Pre-mRNA Retention & Halo-Tag Polarity Firewalls: In Ruf 2026 (PMID:41803120; "
            "12,225/12,225 CellId join, FANS_1..FANS_12 paired-sort stratum, n=8 paired M1 excitatory donors "
            ">=50 nuclei/arm, +0.5 CPM), canonical STMN2 (-0.5970, p=4.07e-4, 0/8 up), TARDBP (-0.3442, "
            "p=0.00285), and KCNQ2 (-0.2392, p=0.00535; concordant with all-batch -0.2419, p=0.00746) drop, "
            "whereas UNC13A (+0.2014, p=0.0106, 7/8 up) and SYT7 (+0.2146, p=0.0127, 7/8 up) rise in nuclei, "
            "consistent with pre-NMD pre-mRNA retention (or transcriptional compensation) rather than cytoplasmic "
            "protein preservation. In Ryan 2025 (PMID:40970386) Table S1, 11/14 (78.6%) Halo-TDP-43 Up boosters "
            "invert to Down on endogenous immunofluorescence (only UBA3 and METTL21A stay Up/Up vs 0/6 Halo-Down "
            "inversions)."
        ),
        "portfolio_and_gate_consequence": (
            "Syncs EALS-001 (UNC13A) and EALS-034 (ATG4B) monographs and portfolio anchors with primary "
            "assay-hygiene firewalls (0 tier, rank, or frozen-CSV changes). Also cross-links EALS-038 (PRUNE2) "
            "and EALS-056 (DNAJC7) to Guise 2024 and Ryan 2025 screening bounds."
        ),
        "primary_sources": "PMID:38183652;PMID:41803120;PMID:40970386",
        "verification_anchor": "RUN-P4-033",
    },
    {
        "update_id": "UPD-2026-12-14-11",
        "date_iso": "2026-12-14",
        "release_tag": "v2.12.4",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-030;EALS-053;EALS-054",
        "decision_impact": (
            "Clarifies mouse-only TRIM56 K110 species divergence in HDAC6-cGAS crosstalk (human T110 unproven), "
            "logs PPIA-vs-PPIF selectivity, SARM1-BAX soma-vs-NMJ boundaries, live NO-ALS completion "
            "(NCT04562831, N=394 actual), and Phase 1b IMSB301 (NCT07364513) plus WO2026175940A1 with 0 tier "
            "or rank changes across 58 hypotheses."
        ),
        "headline": "Species-Divergent HDAC6-TRIM56-cGAS, PPIA/PPIF Bounds, SARM1-BAX & NO-ALS Completion",
        "prior_state_or_assumption": (
            "Species-specificity of HDAC6-TRIM56-cGAS signaling, PPIA-vs-PPIF paralog selectivity, downstream "
            "SARM1-BAX boundaries, live NO-ALS completion, and IMSB301 clinical cGAS tracking had not been "
            "reconciled on EALS-030 (SARM1) and EALS-053 (CGAS)."
        ),
        "new_evidence_or_revision": (
            "(1) Species-Divergent HDAC6-cGAS, IMSB301 Tracking & PPIA/PPIF Bounds: Zeng 2025 (PMID:39747662) "
            "shows HDAC6 deacetylates mouse TRIM56 at K110 to restrain cGAS-STING, but human TRIM56 carries "
            "non-acetylatable T110, making human glial HDAC6-cGAS polarity species-divergent and unproven despite "
            "Yadav 2023 spinal glial enrichment (PMID:36731429, 1,331 MNs: HDAC6 Ast 4.49x, Mic 2.02x; CGAS Mic "
            "17.02x vs MN). In Tian 2021 human NGN2 i3Neurons (PMID:34031600), HDAC6 CRISPRi shows null survival "
            "(p=0.792/0.135) with lower CellRox ROS (-6.491, p=0.00930; opposite to PSAP +3.264) and Lysotracker "
            "(-2.727). Direct cGAS inhibitor IMSB301 (NCT07364513, Phase 1b listed RECRUITING as of Dec 2026, "
            "estimated N=6 interferonopathies; last updated Jan 23, 2026 past Jul 30, 2026 est. completion, 0 CSF "
            "endpoints) and WO2026175940A1 (KU Leuven/IOCB) join EALS-053 tracking. Cyclophilin targeting must "
            "spare cytosolic PPIA (Yadav MN 1.3434 vs PPIF 0.1352; Ruf 2026 PMID:41803120 PPIA -0.2465 p=0.0255) "
            "beside Tian PPIF (+AO -3.027), VDAC1 (-1.462), and mito-selective JW47 (Warne 2016 PMID:26679998). "
            "(2) SARM1-BAX Axis & Live NO-ALS Completion: Pan 2025 (PMID:41364765, eHAP discovery + axon models) "
            "links SARM1 NAD+ loss to BAX and HERC4/APAF1; Tian BAX CRISPRi boosts survival (+AO +2.237 p=0.0104) "
            "while BAK1 is null (p=0.455; neuronal N-Bak Lin 2020 PMID:32710818). In SOD1-G93A mice, Bax-/- "
            "spares somata and delays onset/extends lifespan without preventing eventual NMJ denervation (Gould "
            "2006 PMID:16928866), Bax/Bak loss leaves TDP-43 cytokines intact (Yu 2020 PMID:33031745), and "
            "covalent CBI-3 rescues human ALS iPSC-MNs without human CNS PK (Shi 2026 PMID:42665659). Live "
            "CT.gov updates NO-ALS (NCT04562831) to COMPLETED (N=394 actual, Oct 19, 2026, 0 posted results as "
            "of Dec 2026)."
        ),
        "portfolio_and_gate_consequence": (
            "Syncs EALS-030 (SARM1) and EALS-053 (CGAS) dossiers and portfolio anchors with species-divergent "
            "HDAC6-cGAS, SARM1-BAX, NO-ALS (NCT04562831), and IMSB301 (NCT07364513) updates (0 tier, rank, or "
            "frozen-CSV changes). Also cross-links EALS-054 (NADSYN1) to live NO-ALS completion and locks 6 "
            "net-new PMIDs."
        ),
        "primary_sources": (
            "PMID:39747662;PMID:36731429;PMID:34031600;PMID:41803120;PMID:26679998;PMID:41364765;"
            "PMID:32710818;PMID:16928866;PMID:33031745;PMID:42665659;NCT04562831;NCT07364513"
        ),
        "verification_anchor": "RUN-P4-033",
    },
    {
        "update_id": "UPD-2026-12-14-12",
        "date_iso": "2026-12-14",
        "release_tag": "v2.12.4",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-006",
        "decision_impact": (
            "Documents the 180-degree cryo-EM TDP-43 fibril strain flip (PDB 7PY2 vs 8CG3), PDB 2C2L mouse "
            "STUB1 +1 numbering offset, and Guo 2026 NGN2 KCNQ2 shRNA hypoexcitability perturbation contrast "
            "alongside Wang 2018 four-subunit VSD cooperativity on EALS-006 (KCNQ2), keeping Tier 2 Core "
            "status unchanged."
        ),
        "headline": "TDP-43 7PY2/8CG3 180-Degree Strain Flip, 2C2L Offset & KCNQ2 Perturbation Polarity",
        "prior_state_or_assumption": (
            "TDP-43 Type B versus Type A fibril surface polarity, mouse CHIP/STUB1 crystal numbering offsets, "
            "and Guo 2026 NGN2 KCNQ2 shRNA hypoexcitability had not been reconciled on EALS-006 (KCNQ2) "
            "alongside Joseph 2025 KCNQ2-DeltaE5 hyperexcitability."
        ),
        "new_evidence_or_revision": (
            "(1) Cryo-EM TDP-43 Strain Register Flip & Mouse STUB1 Offset: Z-ordered interior-rung "
            "Shrake-Rupley SASA across human cryo-EM TDP-43 amyloid fibrils demonstrates an exact 180-degree "
            "inside-out sidechain inversion across residues 342-347 between ALS-FTLD Type B (PDB 7PY2, Arseni "
            "2022 PMID:34880495; 4.845 \u00c5 repeat; interior rungs D/A expose even Ser342 36.2-36.8 \u00c5\u00b2, Gln344 "
            "36.3-36.4 \u00c5\u00b2, Gln346 63.8 \u00c5\u00b2 while burying odd Gln343 0.54 \u00c5\u00b2, Asn345 3.9-4.4 \u00c5\u00b2, Ser347 "
            "0.54-1.1 \u00c5\u00b2) and FTLD-TDP Type A (PDB 8CG3, Arseni 2023 PMID:37532939; 5.016 \u00c5 repeat; interior "
            "rungs B/C bury even residues at 0.00 \u00c5\u00b2 while exposing odd Gln343 65.7-66.3 \u00c5\u00b2, Asn345 38.4 \u00c5\u00b2, "
            "Ser347 55.9-56.4 \u00c5\u00b2). This inversion prohibits cross-strain fibril ligand extrapolation and "
            "requires interior-rung (not end-cap) SASA scoring. Separately, mouse CHIP/STUB1 crystal PDB 2C2L "
            "(Zhang 2005 PMID:16307917; A:Arg176 to B:Glu173 salt bridge 2.733 \u00c5) carries a +1 residue offset "
            "relative to human STUB1 (Arg175/Glu172). "
            "(2) KCNQ2 Perturbation Excitability Polarity & VSD Cooperativity: Guo 2026 (PMID:42234776) "
            "reports that total KCNQ2 shRNA knockdown in NGN2 cortical iNeurons markedly decreases MEA firing "
            "activity, contrasting with dominant-negative ER-retained KCNQ2-DeltaE5 hyperexcitability in both "
            "cortical neurons and spinal motor neurons (Joseph 2025 PMID:41174170). This perturbation divergence "
            "sits alongside Wang 2018 (PMID:30166313), proving KCNQ2 voltage-sensor openers (ICA-069673) require "
            "4/4 drug-sensitive subunits, contrasting with companion Yau 2018 (PMID:30166314) 1/4 retigabine "
            "gating on KCNQ3 and KCNQ2 Trp236 structure PDB 7CR2."
        ),
        "portfolio_and_gate_consequence": (
            "Syncs EALS-006 (KCNQ2) monograph and portfolio anchor with Guo 2026 shRNA perturbation contrast "
            "and Wang 2018 four-subunit VSD cooperativity alongside structural strain/numbering guardrails "
            "(0 tier, rank, or frozen-CSV changes), locking 2 net-new PMIDs."
        ),
        "primary_sources": "PMID:34880495;PMID:37532939;PMID:16307917;PMID:42234776;PMID:41174170;PMID:30166313;PMID:30166314",
        "verification_anchor": "RUN-P4-033",
    },
    {
        "update_id": "UPD-2026-12-14-13",
        "date_iso": "2026-12-14",
        "release_tag": "v2.12.4",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "EALS-056;EALS-030",
        "decision_impact": (
            "Logs an off-portfolio Living Watch on spinal motor-neuron sGC GC-2 (GUCY1A2) activator competition "
            "by runcaciguat, sGC stimulator PRIZM and activator NEON-NPDR clinical comparators, and cardiac/"
            "cerebellar vs spinal PRKG1/PDE9A lineage mismatch (0 portfolio additions; 0 tier/rank/CSV changes)."
        ),
        "headline": "Off-Portfolio sGC GC-2 Isoform Pharmacology & PKG1-STUB1-PDE9A Lineage Mismatch Watch",
        "prior_state_or_assumption": (
            "Soluble guanylate cyclase (sGC) activators, stimulators, and PKG1-STUB1-PDE9A cGMP proteostasis "
            "pathways had not been evaluated against human spinal motor-neuron isoform expression, GC-1 versus "
            "GC-2 pharmacology, or recent clinical sGC trial readouts."
        ),
        "new_evidence_or_revision": (
            "(1) Motor-Neuron GC-2 Dominance vs Runcaciguat Competition & Clinical Comparators: In Yadav 2023 "
            "(PMID:36731429, 1,331 spinal MNs), adult human MNs preferentially express GUCY1A2 (GC-2 alpha2, "
            "0.4140 UMI/nucleus: 5.15x > GUCY1A1 0.0804, 4.01x > Endothelial 0.1032) plus GUCY1B1 (0.2720), "
            "and Ruf 2026 (PMID:41803120) TDP-43-low M1 nuclei elevate GUCY1A2 (+0.3800, p=8.62e-4, 8/8). "
            "Stomberg 2025 (PMID:40147578) proves heme-independent sGC activator runcaciguat (Hahn 2021 "
            "PMID:33872507) selectively activates GC-1 while competitively antagonizing other activators at GC-2 "
            "without interfering with endogenous NO (dual activators BAY 60-2770 and BI 703704 activate both). "
            "Non-ALS comparators separate drug classes: heme-dependent sGC stimulator zagociguat missed PRIZM "
            "MELAS endpoints (NCT06402123 COMPLETED, N=43 actual), terminating its OLE on parent efficacy miss "
            "rather than safety (NCT06961344 TERMINATED, N=37 actual), while activator runcaciguat posted null "
            "NEON-NPDR efficacy (NCT04722991 COMPLETED, N=109 actual; diff -0.015, 95% CI -0.080 to 0.029; "
            "12/56 vs 4/53 AE withdrawals; 2/56 vs 0/53 deaths). "
            "(2) Cardiac/Cerebellar vs Spinal MN Lineage Mismatch: Whereas cardiomyocyte studies link PKG1 to "
            "STUB1 S19/S20 (Ranek 2020 PMID:33082318) and PDE9A to NO-independent cGMP (Lee 2015 PMID:25799991), "
            "and rodent cerebellar Purkinje studies link STUB1 polyubiquitination of PDE9A to mitophagy (Hao 2025 "
            "PMID:39806097), Yadav 2023 shows adult human spinal PRKG1 enriches 9.88x in Astrocytes (6.6607 vs "
            "MN 0.6739) and PDE9A enriches 10.39x in Endothelium (0.4842 vs MN 0.0466), while Ruf 2026 drops "
            "PRKG1 (-0.3686, p=0.00507) and PDE9A (-1.2339, p=0.0142). Held off-portfolio pending human MN "
            "GC-2 pharmacology and CNS PK."
        ),
        "portfolio_and_gate_consequence": (
            "Holds sGC GC-2 and PKG1-STUB1-PDE9A off-portfolio (0 candidate additions; 0 tier, rank, or "
            "frozen-CSV changes), adds 3 non-ALS sGC clinical comparators to clinical_trials_ledger.csv, "
            "and locks 5 net-new peer-reviewed PMIDs."
        ),
        "primary_sources": (
            "PMID:36731429;PMID:41803120;PMID:40147578;PMID:33872507;PMID:33082318;PMID:39806097;"
            "PMID:25799991;NCT06402123;NCT06961344;NCT04722991"
        ),
        "verification_anchor": "RUN-P4-033",
    },
]
