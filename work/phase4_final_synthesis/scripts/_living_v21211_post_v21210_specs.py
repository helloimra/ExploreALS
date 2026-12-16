"""v2.12.11 prospective portfolio overrides (zero diff on all frozen historical CSVs).

Synchronizes calibrated v2.12.11 empirical complex/PTM/cofactor/disorder triangulation (hu.MAP 3.0
PMID:40425816, OmniPath curated-only, AlphaFill 4-metric QC, MobiDB, 3D-Beacons), splicing/CLIP/biobank
genetic safety guardrails (SpliceAI, OpenCRAVAT, gene-level GTEx v10 sQTLs, ENCORI gene-wide CLIP,
FinnGen r12, GenCC/ClinGen, IMPC homozygous knockouts, Genebass), and C2S-Scale-2B (Q8_0 GGUF) /
BindingDB exact-match REST quarantines plus SwissADME/Pharos/L1000FWD bounds across active portfolio
cells without altering tiers, ranks, or frozen historical registries.
"""
from __future__ import annotations

V21211_PORTFOLIO_CELL_OVERRIDES: dict[str, dict[str, object]] = {
    "C001": {
        "key_quantitative_anchor_append": (
            " Gene-Wide ENCORI CLIP, WT SpliceAI & Tool Calibration Bounds (RUN-P4-040): ENCORI "
            "(starBase v2.0 lineage, PMID:24297251) shows gene-wide TARDBP CLIP occupancy on UNC13A "
            "(18 clusters, 157 sites vs HBB=0), while WT TDP-43-intact SpliceAI (PMID:30661751) returns "
            "0.007 on rs12608932 (expected WT ceiling, not falsification); C2S-Scale-2B (Q8_0 GGUF; BF16/27B "
            "untested; DOI:10.1101/2025.04.14.648850 [preprint]) is quarantined after missing UNC13A/STMN2/"
            "NEFL on TARDBP-KD and hallucinating myelin in ALS MNs, and L1000FWD (PMID:29420694; 978 "
            "landmark genes, blind to cryptic splicing) TARDBP-KD hits (10 at q<=0.05) stay cancer-line-bound."
        ),
    },
    "C002": {
        "key_quantitative_anchor_append": (
            " Curated S62 Kinases, Gene-Wide ENCORI CLIP & MobiDB IDP Bound (RUN-P4-040): Curated "
            "OmniPath PTMs (PMID:33749993) corroborate MAPK10/MAPK3 (SIGNOR) and MAPK8/GSK3B (KEA) on "
            "STMN2 S62 (separating 7 computational MIMP motif entries), ENCORI (PMID:24297251) shows "
            "gene-wide TARDBP CLIP occupancy (10 clusters, 20 sites), and MobiDB (PMID:39470701) logs "
            "5 phosphoserines while missing coupled-folding disorder on monomeric STMN2 (null fraction, "
            "requiring DisProt/NMR and AlphaFold PAE checks); C2S-Scale-2B (Q8_0 GGUF; "
            "DOI:10.1101/2025.04.14.648850 [preprint]) is quarantined after missing STMN2 on TARDBP-KD."
        ),
    },
    "C006": {
        "key_quantitative_anchor_append": (
            " Motor-Neuron ENCORI TARDBP CLIP Anchor (RUN-P4-040): ENCORI CLIP-seq (starBase v2.0 "
            "lineage, PMID:24297251) confirms gene-wide TARDBP occupancy on KCNQ2 in human motor neurons "
            "(11 clusters, 49 sites across 21 CLIP experiments; HBB negative control=0; site-specific "
            "Exon-5 overlap untested)."
        ),
    },
    "C007": {
        "key_quantitative_anchor_append": (
            " FinnGen r12 Pleiotropy, Sub-Threshold SpliceAI & Curated PTM Guardrail (RUN-P4-040): "
            "FinnGen r12 (PMID:36653562; up to 500,348 Finns) confirms IL1RL1 rs1420101 hits 13 "
            "genome-wide significant respiratory/atopic endpoints (Asthma/COPD p=1.21e-36), tissue-agnostic "
            "SpliceAI (PMID:30661751) gives a sub-threshold donor-loss score (0.075, below the 0.20 "
            "high-recall cutoff, consistent with endothelial-specific splicing vs AlphaGenome 2 0.137), "
            "and curated OmniPath filtering (PMID:33749993) catches 1 REACH/ProtMapper NLP false positive "
            "(IL1RL1 on RB1 S807; 0 curated enzyme edges)."
        ),
    },
    "C014": {
        "key_quantitative_anchor_append": (
            " Empirical Complexome & Disorder Bounds (RUN-P4-040): hu.MAP 3.0 (PMID:40425816) and "
            "OmniPath (PMID:33749993) do not capture membrane-bound CHMP7-LEMD2 (held unproven rather than "
            "excluded), AlphaFill (PMID:36424442) has no homolog transplant entry for CHMP7, and MobiDB "
            "(PMID:39470701) maps 15.7% predicted disorder on CHMP7."
        ),
    },
    "C015": {
        "key_quantitative_anchor_append": (
            " IMPC Homozygous KO & Genebass Timeout Bounds (RUN-P4-040): IMPC germline homozygous null "
            "(-/-) phenotyping (PMID:36305825) flags Scfd1 mortality/aging and hematopoietic calls (6 calls) "
            "alongside multi-system G2e3 phenotypes (32 calls across 8 named systems plus Uncategorized), "
            "while Genebass UKB 394K exome burden (PMID:36778668) timed out at 90s on SCFD1 (unmeasured, "
            "never treated as zero)."
        ),
    },
    "C017": {
        "key_quantitative_anchor_append": (
            " Gene-Level GTEx v10 sQTL & FinnGen Pleiotropy Firewall (RUN-P4-040): Gene-level GTEx v10 "
            "(PMID:32913098) flags cis-splicing modulation in brain cortex on CHI3L1 (94 sQTLs, p=1.46e-24) "
            "and GPNMB (12 sQTLs, p=4.74e-10; direct GWAS colocalization untested), FinnGen r12 "
            "(PMID:36653562) shows nominal sub-phenome-wide Parkinson's disease as the top GPNMB rs858239 "
            "hit (p=2.09e-4), and precomputed SpliceAI lookup (PMID:30661751) returns null on upstream "
            "rs858239 and rs10399931."
        ),
    },
    "C019": {
        "key_quantitative_anchor_append": (
            " SwissADME Efflux Catch & Pharos Polypharmacology (RUN-P4-040): Across an alphabetical A-L "
            "pre-quota curated human/preclinical CNS Kp,uu slice (n=17; native binary BBB 0/7 FPs [95% CI "
            "59.0-100.0%], 6/10 sensitivity, native AUROC=0.8000; custom ordinal BBB+non-Pgp AUROC=0.9214 "
            "and non-TDC BBB_Martins n=11 AUROC=1.0000 [0/4 FP CI 39.8-100.0%, SwissADME training overlap "
            "unchecked]), SwissADME (PMID:28256516) catches both Baricitinib (BBB=No, P-gp=Yes) and "
            "Deucravacitinib (BBB=No, P-gp=Yes) efflux barriers; Pharos (PMID:36624666) recovers 7 "
            "Baricitinib targets including JAK1/JAK2/TYK2/AAK1/BMP2K while missing Deucravacitinib (0 hits), "
            "superseding quarantined BindingDB exact-match REST (0 affinities on 5/8 tested ALS drugs)."
        ),
    },
    "C020": {
        "key_quantitative_anchor_append": (
            " SwissADME BOILED-Egg Boundary & Pharos PIKFYVE Recovery (RUN-P4-040): SwissADME "
            "(PMID:28256516) flags Apilimod BBB=No/P-gp=No despite human Babu 2024 CNS exposure "
            "(PMID:38606777, Kp,uu=0.72), illustrating BOILED-Egg TPSA/polarity boundary false negatives "
            "(Apilimod TPSA 84.8 \u00c5^2 > 79 \u00c5^2 ellipse), while Pharos (PMID:36624666) recovers "
            "Apilimod PIKFYVE activity (pAct [-log10 M] = 7.85) where quarantined BindingDB exact-match "
            "REST returns 0 affinities."
        ),
    },
    "C021": {
        "key_quantitative_anchor_append": (
            " SwissADME Passive-Model Boundary (RUN-P4-040): In the curated n=17 human/preclinical CNS "
            "Kp,uu benchmark, SwissADME (PMID:28256516) scores Icerguastat BBB=No/P-gp=No despite its "
            "rodent brain/plasma proxy label (0.40; human CSF Kp,uu remains unmeasured on EALS-021), "
            "reflecting BOILED-Egg polarity limits without implying human CNS exposure."
        ),
    },
    "C023": {
        "key_quantitative_anchor_append": (
            " Empirical SNARE Complex, PRKCI:S174 & AlphaFill 4-Metric QC (RUN-P4-040): Empirical "
            "complexomes recover YKT6-STX17 (OmniPath Compleat, PMID:33749993) and YKT6-SNAP29 (hu.MAP "
            "3.0, PMID:40425816), curated OmniPath confirms PRKCI phosphorylation at YKT6 S174, ENCORI "
            "(PMID:24297251) shows gene-wide TARDBP CLIP occupancy (6 clusters, 108 sites), and under our "
            "workspace TCS>0.25 heuristic AlphaFill (PMID:36424442) separates clean lipid transplants "
            "(GER/DPV) from apo-sidechain rotamer clashes (FAR TCS=0.525, 0.86 \u00c5; DPO TCS=0.711, "
            "1.35 \u00c5)."
        ),
    },
    "S06": {
        "key_quantitative_anchor_append": (
            " OpenCRAVAT Dual 3'UTR & Genebass Timeout Guardrail (RUN-P4-040): OpenCRAVAT (PMID:32228266) "
            "and GENCODE v46 confirm ALS GWAS/Wingo pQTL lead rs739439 (chr17:28,396,803) maps to dual "
            "overlapping SARM1 (+) and SLC46A1 (-) 3'UTR transcripts (SpliceAI=0.0), curated OmniPath "
            "shows 0 enzyme edges, and Genebass UKB 394K exomes (PMID:36778668) timed out at 90s on SARM1 "
            "(unmeasured, never treated as zero)."
        ),
    },
    "S07": {
        "key_quantitative_anchor_append": (
            " C2S-Scale-2B Calibration Quarantine (RUN-P4-040): C2S-Scale-Gemma-2-2B (Q8_0 GGUF; BF16 and "
            "27B variants untested; DOI:10.1101/2025.04.14.648850 [preprint]) is quarantined for peripheral "
            "and myeloid ALS annotation after failing CNS permutation/random-gene controls, pushing "
            "cytoplasmic ribo/MT transcripts into top-20 ALS microglia ranks (0.80 vs 0.05; full-rollout "
            ">40% in both), and collapsing on Itou 2024 PBMC 3,000-HVG profiles (PMID:39731185; 0.1333 at "
            "500 genes, 0.0 at 1,000 genes)."
        ),
    },
    "S09": {
        "key_quantitative_anchor_append": (
            " SwissADME Carrier-Uptake Boundary (RUN-P4-040): In the curated n=17 human/preclinical CNS "
            "Kp,uu benchmark, SwissADME (PMID:28256516) scores nucleoside analog Censavudine BBB=No/P-gp=No "
            "(TPSA 84.3 \u00c5^2 > 79 \u00c5^2 BOILED-Egg ellipse) despite Phase 2a human CSF PK "
            "(Kp,uu~0.35), illustrating passive-model blindness to nucleoside-transporter uptake."
        ),
    },
    "DN-01": {
        "key_quantitative_anchor_append": (
            " Gene-Wide ENCORI TARDBP CLIP & AlphaFill Coverage Bound (RUN-P4-040): ENCORI (PMID:24297251) "
            "shows gene-wide TARDBP CLIP occupancy on ATG4B (23 clusters, 225 sites across H9/HEK293/"
            "SH-SY5Y), while AlphaFill (PMID:36424442) has no homolog cofactor transplant entry for ATG4B."
        ),
    },
    "DN-02": {
        "key_quantitative_anchor_append": (
            " Gene-Wide ENCORI TARDBP CLIP Anchor (RUN-P4-040): ENCORI CLIP-seq (PMID:24297251) shows "
            "gene-wide TARDBP occupancy on KALRN in SH-SY5Y cells (33 clusters, 79 sites across 21 CLIP "
            "experiments; HBB negative control=0)."
        ),
    },
    "DN-04": {
        "key_quantitative_anchor_append": (
            " Gene-Wide ENCORI TARDBP & HNRNPL Co-Binding Anchor (RUN-P4-040): ENCORI CLIP-seq "
            "(PMID:24297251) shows gene-wide TARDBP occupancy (20 clusters, 104 sites) alongside HNRNPL "
            "co-binding on CELF5."
        ),
    },
    "DN-06": {
        "key_quantitative_anchor_append": (
            " Gene-Wide ENCORI TARDBP CLIP & AlphaFill Cofactor Anchor (RUN-P4-040): ENCORI CLIP-seq "
            "(PMID:24297251) shows gene-wide TARDBP occupancy on PFKP (43 clusters, 604 sites), and "
            "AlphaFill (PMID:36424442) cleanly transplants ATP and cobalt cofactors onto AlphaFold PFKP "
            "(workspace TCS <= 0.25)."
        ),
    },
    "DN-12": {
        "key_quantitative_anchor_append": (
            " SpliceAI, GTEx v10 sQTL, FinnGen & ENCORI Triangulation (RUN-P4-040): SpliceAI "
            "(PMID:30661751) independently corroborates CFL1 rs1939212 donor loss (0.690 vs AlphaGenome 2 "
            "0.4175; OpenCRAVAT SpliceAI 0.6269); separately, gene-level GTEx v10 (PMID:32913098) identifies "
            "20 brain-cortex sQTLs (top SNP rs2308217, 28,558 bp away across a 3,507-bp gene, p=2.38e-6; "
            "LD and colocalization with rs1939212 untested), FinnGen r12 (PMID:36653562) links rs1939212 "
            "to Height (p=1.15e-16), and ENCORI shows gene-wide TARDBP occupancy (7 clusters, 202 sites)."
        ),
    },
    "L02": {
        "key_quantitative_anchor_append": (
            " AlphaFill Apo-Clash Calibration vs PDB 6OFB (RUN-P4-040): AlphaFill (PMID:36424442) cleanly "
            "transplants AMP and DND onto AlphaFold NADSYN1 while flagging pyrophosphate POP (which IS "
            "experimentally co-crystallized in PDB 6OFB) as an apo-sidechain rotamer clash under our "
            "workspace TCS>0.25 heuristic (TCS=0.325, local RMSD=0.19 \u00c5), confirming apo clash != "
            "ligand exclusion."
        ),
    },
    "L03": {
        "key_quantitative_anchor_append": (
            " Human Monogenic DEE65, IMPC Homozygous Mortality & ENCORI Anchor (RUN-P4-040): GenCC/ClinGen "
            "(PMID:35507016; PMID:26014595) establish Definitive CYFIP2 DEE65 / complex neurodevelopmental "
            "disorder liability and IMPC homozygous null (-/-) knockouts (PMID:36305825) flag mortality/"
            "aging, reinforcing precision splice restoration over knockdown; hu.MAP 3.0 (PMID:40425816) "
            "confirms WRC membership, ENCORI shows gene-wide TARDBP occupancy (25 clusters, 211 sites), "
            "and AlphaFill has no homolog entry."
        ),
    },
    "L04": {
        "key_quantitative_anchor_append": (
            " Independent CORUM + hu.MAP 3.0 Complex Anchor (RUN-P4-040): Both hu.MAP 3.0 (PMID:40425816) "
            "and independent CORUM curation via OmniPath (PMID:33749993) empirically recover the "
            "DNAJC7-HSPA8 co-chaperone complex."
        ),
    },
    "L05": {
        "key_quantitative_anchor_append": (
            " hu.MAP 3.0 NEK1 Complex, ClinGen Ciliopathy & 3D-Beacons Guardrail (RUN-P4-040): hu.MAP 3.0 "
            "(PMID:40425816; cluster huMAP3_02277.1 tier-1 highest confidence) empirically recovers "
            "CFAP410-NEK1 (OmniPath echoes hu.MAP lineage rather than independent CORUM; transient "
            "CFAP410-FBXO3 absent and held unproven), ClinGen/GenCC (PMID:26014595; PMID:35507016) lock "
            "Definitive ciliopathy/skeletal dysplasia alongside Limited ALS, MobiDB maps 28.5% disorder, "
            "3D-Beacons catalogs 57 entries across 8 providers, and Genebass timed out at 90s (unmeasured)."
        ),
    },
    "L06": {
        "key_quantitative_anchor_append": (
            " Complex/PTM Benchmark & AlphaFill Apo-Clash Guardrail (RUN-P4-040): TBK1 passes empirical "
            "positive controls across ClinGen/GenCC (Definitive ALS/FTD), hu.MAP 3.0 (PMID:40425816), and "
            "OmniPath (TBK1-TANK/AZI2 complexes and OPTN/SQSTM1 phosphorylation), while AlphaFill "
            "(PMID:36424442) flags validated inhibitor BX7 as an apo-sidechain rotamer clash under our "
            "workspace TCS>0.25 heuristic (TCS=0.481, local RMSD=0.24 \u00c5)."
        ),
    },
}
