"""ExploreALS v2.7.2 Living Research Log entries (UPD-2026-12-07-09 through UPD-2026-12-07-13).

Each entry adheres strictly to Option C atomicity: 1..14-word headline, 1..50-word decision_impact,
<=260-word new_evidence_or_revision, at most 2 sub-points (1)-(2), zero em-dashes, and 100% locked
primary citations verified against raw long-read isoform and CSF proteomics outputs.
"""
from __future__ import annotations

V272_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-07-13",
        "date_iso": "2026-12-07",
        "release_tag": "v2.7.2",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "PORTFOLIO_WIDE",
        "decision_impact": (
            "Held all 10 off-portfolio splicing and CSF watches outside the 57-hypothesis portfolio (0 additions, "
            "0 tier changes), expanded the verified citation ledger to 836 PMIDs and 692 DOIs, and kept all 30 "
            "non-CC-BY and PRIDE matrices strictly local-only."
        ),
        "headline": "Ten Off-Portfolio Splicing and CSF Watches Held; Citation Ledger Expanded to 836 PMIDs",
        "prior_state_or_assumption": (
            "Ten external splicing and CSF biomarker leads had not been symmetrically evaluated against Hop 2026 "
            "exome burden, gnomAD v4.1, and DepMap, and six primary PMIDs plus Zenodo 20301473 remained unlocked."
        ),
        "new_evidence_or_revision": (
            "(1) Symmetric Gate Across Ten Off-Portfolio Watches (0/10 Additions): Evaluated 10 splicing and CSF "
            "candidates against Hop 2026 exome burden (PMID:41917433), gnomAD v4.1, and DepMap (0/10 clear "
            "single-gene addition criteria; portfolio stays 57). ARHGAP32 leads splicing watches (Faura Table S24, "
            "Oxford Nanopore [ONT], 0 of 3 AMP-AD cortical sets, 1 of 5 Tanaka knockdown comparisons; Hop P=0.123, "
            "LOEUF=0.349; adult spinal-MN protein unmeasured). MNAT1 (PMID:40670663) replicates in Liu 2019 FACS "
            "(PMID:31042469, 7 of 7 paired donors, paired t-test p=6.0e-6, Wilcoxon p=0.0156) yet is an obligate "
            "TFIIH pan-essential gene (Chronos=-0.8447, Hop P=0.740). NOTCH1 is annotated-only (0 cryptic); ABAT "
            "has a compensatory GABA-elevation rival (Hop P=0.984); SYNJ1 (P=0.041), PPP1R3F (P=0.289), ZC3H8 "
            "(Chronos=-0.7653), and ICA1 (P=0.0398) lack human spinal-MN cryptic replication. Among CSF watches, "
            "lysosomal DPP7 (VALOR -61.31%, adj. p=1.10e-5, 0 of 3 UK ALS CSF cohorts, Hop P=0.963; lymphocyte "
            "and metabolic KO liability) stays an ASO pharmacodynamic watch, and ATAD3A is paralog-ambiguous "
            "(source protein-group ATAD3A;ATAD3C spanning ATAD3A/B/C [Q9NVI7/Q5T9A4/Q5T2N8], 6/40 ALS vs 4/15 "
            "control, p=0.434; Harel-Yoon syndrome OMIM #617183). "
            "(2) Verified Citation Ledger and Licensing Firewall: Expanded verified_citations_lock.json from 830 "
            "to 836 PMIDs and 685 to 692 DOIs (backfilling PMID:40478310 onto locked 10.1007/s00401-025-02901-7, "
            "plus 10.5281/zenodo.20301473 and preprint 10.1101/2025.11.25.690524; 226 NCTs, 0 retracted). All "
            "30 non-CC-BY and PRIDE files (168.18 MB) remain local-only (55 core public datasets unchanged)."
        ),
        "portfolio_and_gate_consequence": (
            "Maintains all 57 portfolio hypotheses with 0 additions while preserving strict CC BY-NC-ND and PRIDE "
            "redistribution boundaries and 100% live-verified non-retracted bibliography coverage."
        ),
        "primary_sources": (
            "PMID:40913764;PMID:40478310;PMID:40670663;PMID:41850233;PMID:40624572;PMID:38087504;"
            "PMID:41917433;PMID:31042469;10.1007/s00401-025-02901-7;10.5281/zenodo.20301473;"
            "10.1101/2025.11.25.690524"
        ),
        "verification_anchor": "RUN-P4-015",
    },
    {
        "update_id": "UPD-2026-12-07-12",
        "date_iso": "2026-12-07",
        "release_tag": "v2.7.2",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-050;EALS-039;EALS-017",
        "decision_impact": (
            "Corrected Sheffield CSF redox cysteine polarity (0 Visit 1, 3 more-reduced Visit 2 sites), documented "
            "delayed-thiol baseline oxidation and 79-month donor outlier collapse, and retained EALS-050 in Tier 4 "
            "pending bedside-NEM redox proof."
        ),
        "headline": "Sheffield CSF Redox Audit: Cysteine Sign Inversion, Thiol Firewall, and GSH Outlier",
        "prior_state_or_assumption": (
            "Published Sheffield CSF redox tables had not been reconstructed from raw thiol-alkylation intensities, "
            "checked for preanalytical auto-oxidation, or tested for single-donor duration leverage."
        ),
        "new_evidence_or_revision": (
            "(1) Cysteine Sign Verification, Delayed-Thiol Firewall, and Perseus Artifacts (Pham et al. 2025, "
            "PMID:40624572): Reconstructing Sheffield AMBRoSIA Human-14-depleted CSF (first-step iodoacetamide "
            "[IAM] on free reduced protein thiols, 35 mM DTT reduction, second-step N-ethylmaleimide [NEM] on "
            "oxidized thiols) confirms Supplementary Table S2D reports log2(IAM) minus log2(NEM) (= log2 "
            "reduced/oxidized) to six digits across 505 unimputed rows: 0 Visit 1 and 0 difference-in-differences "
            "sites pass BH-FDR<0.10, while all 3 Visit 2 sites (C9 Cys255, CD163 Cys893, C9 Cys254) are more "
            "reduced, not oxidized. Diverging Perseus-imputed Supplementary Table S2H values (+0.97/+1.55 vs "
            "+0.27/+1.26) for identical unimputed copy-peptide rows BCAN Cys688 and Cys699 prove random Perseus "
            "Gaussian-noise artifacts. Neither NEM nor IAM was added at lumbar puncture (control Table S5 "
            "GSSG/GSH=1.60, >70% oxidized at baseline); 37.5% ALS attrition (n=24 to 15) drops higher-CHIT1 "
            "(+2.1676, p=0.0216) and lower-DPP6 (-0.5419, p=0.0389) donors, and Perseus Supplementary Table S1B "
            "imputation distorts 4 panel genes (C1QA, C1QC, CHIT1, and VGF; shifting VGF onset p from 0.0283 to 0.333). "
            "(2) Single-Survivor Outlier Collapse and Redox Firewall (EALS-050, EALS-039): All three "
            "glutathione-by-duration OLS fits (total GSH F=9.582, p=0.00548; GSSG p=0.00709; GSSG/GSH p=0.0227; "
            "n=23) collapse upon removing one 79-month survivor (Cook's D=3.381 to 6.673, leave-one-donor-out "
            "p=0.689, 0.905, and 0.408). Oxidation-invariant total GSH elevation (1.33-1.50x) argues against "
            "simple bulk CSF cysteine depletion, while GSSG elevation (1.54-2.0x; reduced GSH p=0.941) remains "
            "confounded by ex vivo auto-oxidation, leaving NADPH/glutathione reductase (GSR) vs astrocytic MRP1 "
            "export provisional pending bedside-NEM trapping (EALS-050 Tier 4; EALS-039 PPP/NADPH check kept)."
        ),
        "portfolio_and_gate_consequence": (
            "Retains EALS-050 (Tier 4) behind immediate bedside-NEM CSF GSH/GSSG target engagement and preserves "
            "pentose phosphate pathway (PPP)/NADPH monitoring on EALS-039 without dropping either unproven lead."
        ),
        "primary_sources": "PMID:40624572",
        "verification_anchor": "RUN-P4-015",
    },
    {
        "update_id": "UPD-2026-12-07-11",
        "date_iso": "2026-12-07",
        "release_tag": "v2.7.2",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-002;EALS-043;EALS-044;EALS-045;EALS-017",
        "decision_impact": (
            "Registered the 17th participant-overlap group (UK AMBRoSIA/Oxford CSF network), added an "
            "opposite-direction soluble SCG10 lysis caveat on EALS-002, retained DPP6/DPP10/CFL1 as Candidate "
            "Biomarkers, and added a conditional stop-rule watch on DPP10 matching DPP6."
        ),
        "headline": "UK AMBRoSIA/Oxford CSF Overlap Cluster, Candidate Biomarker Audit, and STMN2 Lysis Caveat",
        "prior_state_or_assumption": (
            "Sheffield (PXD053927) and Oxford (PXD044274, PXD051859) CSF studies were not united under one UK "
            "overlap group, PXD051859 pooled asymptomatic C9orf72 carriers with controls, and Oxford soluble STMN2 "
            "had not been checked for lysis confounding."
        ),
        "new_evidence_or_revision": (
            "(1) UK Overlap Cluster (16 to 17 Groups) and EALS-002 Soluble SCG10 Caveat: Registered the UK "
            "AMBRoSIA/Oxford CSF participant-overlap network uniting Sheffield Pham 2025 (PMID:40624572, "
            "PXD053927; 4-month attrition 37.5% ALS and 45.0% HC in Letter text vs 40.0% in proteomics matrix) "
            "with Oxford Dellar 2024 (PMID:38087504, PXD044274, 63 unique donors, 8 QC runs excluded) and Dellar "
            "2025 (PMID:39548852, PXD051859, unpooling 39 mutation-negative ordinary healthy controls "
            "from 48 asymptomatic C9orf72 carriers). Across 17 Faura 2025 (PMID:40478310) cryptic parent genes, "
            "STMN2 (EALS-002, Q93045, 39/40 ALS vs 14/15 control) is the sole unambiguous detection in PXD044274 "
            "(0/17 in VALOR TMT) and shifts upward after covariate adjustment (+0.2482, robust HC3 p=0.0376; "
            "homoscedastic p=0.127; BH-FDR=0.188; unadjusted +0.0908, p=0.456), tracking cytosolic lysis "
            "(rho=+0.3522, p=0.00538) opposite to intracellular TDP-43 loss. "
            "(2) Candidate CSF Biomarker Status (EALS-043, EALS-044, EALS-045): All three stay Candidate "
            "Biomarkers (0 drops). DPP6 (EALS-043) replicates in 1 of 3 UK cohorts (Sheffield Pham 2025 Visit 1 "
            "-0.3495, p=0.0421; null in PXD044274 p=0.806 and PXD051859 mutation-negative controls "
            "p=0.689), while in US NEALS PXD035026 (PMID:37646115) its clean single-injection fixed-effects "
            "longitudinal slope (n=52, -0.125, BH-FDR=0.0451) attenuates in full n=54 permutation (p=0.094) "
            "and NPTX2-adjusted (p=0.051) tests. DPP10 (EALS-044) is 0 of 3 UK and absent in NEALS, receiving a "
            "conditional stop-rule watch matching DPP6. Unpooling mutation-negative controls shifts CFL1 (EALS-045) from 0 of 2 to "
            "1 of 2 UK (+0.1724, p=0.00860, BH-FDR=0.0358), while PXD044274 (paralog-ambiguous CFL1;CFL2, lysis "
            "rho=+0.6854) and VALOR (+41.83%, BH-FDR=0.0949) require strict leukocyte/RBC lysis QC."
        ),
        "portfolio_and_gate_consequence": (
            "Prevents UK biobank double-counting, adds lysis QC to EALS-002 soluble SCG10 target-engagement "
            "assays, and aligns DPP10 under the same conditional stop-rule watch as DPP6 ahead of heavy-isotope "
            "(AQUA) PRM-MS bridging."
        ),
        "primary_sources": "PMID:38087504;PMID:39548852;PMID:40624572;PMID:37646115;PMID:41850233;PMID:40478310",
        "verification_anchor": "RUN-P4-015",
    },
    {
        "update_id": "UPD-2026-12-07-10",
        "date_iso": "2026-12-07",
        "release_tag": "v2.7.2",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-017;EALS-020;EALS-036",
        "decision_impact": (
            "Confirmed Phase 3 VALOR tofersen CSF GPNMB induction (4.62x TMT-MS3, 3.03x Part C ELISA) supports "
            "EALS-017's non-inhibition biomarker scope, contrasts with flat Apilimod CSF sGPNMB, and logs "
            "persistent tofersen-treated PTPRT (EALS-036) drops; 0 tier changes."
        ),
        "headline": "VALOR Tofersen CSF Proteomics: GPNMB Pharmacodynamic Polarity and PTPRT Trajectory",
        "prior_state_or_assumption": (
            "Phase 3 VALOR tofersen CSF TMT-MS3 proteomics (Guise 2026) had not been checked for multiplicity "
            "calibration, blood-CSF barrier and leukocyte-lysis drift, GPNMB pharmacodynamic unidentifiability, "
            "or portfolio target trajectories."
        ),
        "new_evidence_or_revision": (
            "(1) VALOR Global Drift, Multiplicity, and GPNMB Pharmacodynamics (PMID:41850233, NCT02623699): "
            "Across 1,106 CSF proteins by TMT-MS3 (56 published family-wise error rate [FWER] vs 181 recomputed "
            "BH-FDR<0.10; 11 persistent Weeks 4 to 16; CC BY-NC-ND 4.0 local-only), VALOR aligns with Trautwig "
            "2025 (PMID:40375307) DIA SOD1 (1,053 shared, rho=0.3754, p=1.37e-36; healthy-control partial "
            "rho=0.3291), whereas subset correlations within Trautwig DIA SOD1 q<0.05 proteins (p=0.111), WGCNA "
            "Module A (p=0.277), and Emory TMT sALS q<0.05 proteins (p=0.458) are null, while on-target SOD1 "
            "drops (-24.9%, matching Trautwig baseline -0.211 DIA / -0.510 TMT). Ten of ten blood-CSF barrier "
            "proteins (median log2 GMR +0.1269) and 11/11 non-circular leukocyte/lysis markers (+0.4989) rise "
            "while NEFL is undetected. GPNMB rises 4.62x by TMT-MS3 and 3.03x (2.30-3.99) in Part C ELISA (Part "
            "B 100 mg 2.89x [1.82-4.60]; +52.5% TMT-over-ELISA offset), independently of CSF white blood cell "
            "count and without a comparable rise reported in C9orf72 BIIB078 open-label CSF (unquantified). "
            "Baseline GPNMB correlates with plasma NfL (Spearman r=0.65 [0.45-0.79]), yet tofersen shifts the "
            "two in opposite directions with a null within-arm Week-16 correlation against an intrathecal "
            "vehicle placebo (no control ASO). "
            "(2) Portfolio Consequences (EALS-017, EALS-020, EALS-036): Preserves EALS-017 strictly as a "
            "microglial/lysosomal biomarker (SOD1-lowering vs phosphorothioate ASO lysosomal processing remains "
            "unresolved under vehicle placebo), contrasts intrathecal ASO CSF GPNMB induction with flat CSF "
            "sGPNMB (0.92x, p=0.352) vs elevated plasma sGPNMB (2.31x) under oral C9orf72-ALS Apilimod "
            "(EALS-020, NCT05163886), and logs tofersen-treated PTPRT (EALS-036) drops (-41.22% Day 29 to "
            "-47.04% Week 16; FWER=1.0, proteome-wide BH-FDR=0.0363, targeted FDR=0.0139, blood-CSF barrier "
            "correlation rho=-0.2531; non-TDP-43 SOD1-ALS ectodomain-shedding/barrier firewall)."
        ),
        "portfolio_and_gate_consequence": (
            "Maintains EALS-017 as a Candidate Biomarker, sharpens CSF-versus-plasma GPNMB pharmacodynamic "
            "boundaries on EALS-020, and records the exploratory non-TDP-43 PTPRT drop on EALS-036 without tier changes."
        ),
        "primary_sources": "PMID:41850233;PMID:36129998;PMID:40375307;PMID:40865525;NCT02623699;NCT05163886",
        "verification_anchor": "RUN-P4-015",
    },
    {
        "update_id": "UPD-2026-12-07-09",
        "date_iso": "2026-12-07",
        "release_tag": "v2.7.2",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-037;EALS-038;EALS-040;EALS-039;EALS-022;EALS-054;EALS-034;EALS-015;EALS-030",
        "decision_impact": (
            "Retained TRAPPC12 (EALS-040) in Tier 3 with an explicit astrocyte bystander counter-screen hurdle, "
            "confirmed CELF5 (EALS-037) exact-locus FTLD-TDP frontal cortex survival, separated PRUNE2 loci, and "
            "logged long-read baselines across EALS-039, EALS-015, and EALS-030 (0 tier changes)."
        ),
        "headline": "Long-Read Isoform and FTLD-TDP Splicing Audit Across Active Cryptic Targets",
        "prior_state_or_assumption": (
            "Active cryptic-splicing targets had not been audited jointly across single-nucleus isoform "
            "sequencing (SnISOr-Seq2), cell-type-adjusted Mayo FTLD-TDP frontal cortex LeafCutter, Tanaka ONT "
            "knockdown, and healthy cortical sorted-nuclei (FANS) Iso-Seq."
        ),
        "new_evidence_or_revision": (
            "(1) Active Target Splicing Audit (CELF5, PRUNE2, TRAPPC12, PFKP): CELF5 (EALS-037) is the sole "
            "(1/14) TDP-43 splicing target surviving cell-type-adjusted Mayo FTLD-TDP frontal cortex LeafCutter "
            "(PMID:40478310) at its exact locus as a cryptic event (Type A |dPSI|=0.0751, adj. p=0.0351, "
            "clearing Faura's FDR<0.05 cryptic rule below |dPSI|>0.10 vs pooled 0.0305; healthy FANS "
            "Iso-Seq 10.5281/zenodo.20301473 in 1/4 neuronal and 0/4 glial tracks). PRUNE2 (EALS-038) "
            "separates Intron 12 (clu_8229_- |dPSI|=0.2177, adj. p=1.56e-7, annotated 9-bp microexon vs "
            "Belchikov 2025 PMID:40913764 Fig. S11 cryptic exon) from astrocyte Exons 17-18 skipping (79% to "
            "30%, FDR=0.09, NeuN- RT-sqPCR p<0.001; qualitatively in 2/8 healthy FANS tracks, absent in "
            "orbitofrontal astrocytes). TRAPPC12 (EALS-040) stays Tier 3 (#16/57) with an astrocyte bystander "
            "counter-screen hurdle after Bolger 2026 BambuTx8770 (0.0 to 18.527 CPM, "
            "10.64898/2026.01.09.698641) matched a healthy orbitofrontal astrocyte cassette exon at "
            "chr2:3457795-3458515(+). PFKP (EALS-039) is the sole active internal cassette-exon target passing "
            "LeafCutter/SUPPA2 concordant splicing (2 rows) and ONT transcripts (5; gene -1.5241 log2FC) in "
            "single-donor Tanaka 2025 (PMID:40670663; terminating cryptic-exon lead STMN2 [EALS-002] is "
            "reconstructed across 6/6 tools in Table 1/Fig. 4B). "
            "(2) Cortical Baselines and Whole-Gene Drops: Unquantified fluorescence-activated nuclei sorting "
            "(FANS) annotations across 8 cortical tracks (5 OFC + 3 DLPFC; 4 neuronal, 4 glial, 0 endothelial; "
            "10.5281/zenodo.20301473, preprint 10.1101/2025.11.25.690524) map EALS-015 baselines (SCFD1 8/8, "
            "G2E3 4/4 glia vs 1/4 neuron, ARHGAP5 3/8) and separate nuclear intron retention (ATG4B, DNAJB2, "
            "TRAPPC12, NADSYN1 1,094-bp Intron 15) from discrete splicing (99.82% cross-run Bambu ID collisions). "
            "Tanaka 2025 shows whole-gene drops (SARM1 -1.0054, GDI2 -1.2732, STX5 -0.8388, DNAJB2 -0.4451 "
            "log2FC) with 0 concordant cryptic exons."
        ),
        "portfolio_and_gate_consequence": (
            "Adds the astrocyte bystander counter-screen hurdle to EALS-040 in Tier 3, anchors EALS-037 exact-locus "
            "FTLD-TDP frontal cortex survival, and preserves spinal motor-neuron assay boundaries across all 14 splicing targets."
        ),
        "primary_sources": (
            "PMID:40913764;PMID:40478310;PMID:40670663;10.1007/s00401-025-02901-7;"
            "10.5281/zenodo.20301473;10.1101/2025.11.25.690524;10.64898/2026.01.09.698641"
        ),
        "verification_anchor": "RUN-P4-015",
    },
]
