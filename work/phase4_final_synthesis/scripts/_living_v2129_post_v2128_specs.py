"""v2.12.9 prospective portfolio overrides (zero diff on all frozen historical CSVs).

Synchronizes verified v2.12.9 empirical human QTL/pQTL reconciliation (14q12 & 17q11.2),
bio-AI calibration firewalls (CellGemma-E4B, TxGemma-2B, AlphaMissense on PDB 4KC3 & ATG4B
Val319 truncation), 15-locus GWAS coloc / 14-biomarker QTL firewalls / allele-verified
AlphaGenome 2, and 15 returned AlphaFold 3 multimers (strictly unproven) plus rigid-Vina
quarantine and KALRN Kalirin-7 sparing across active portfolio cells without altering tiers,
ranks, or frozen historical registries.
"""
from __future__ import annotations

V2129_PORTFOLIO_CELL_OVERRIDES: dict[str, dict[str, object]] = {
    "C002": {
        "key_quantitative_anchor_append": (
            " AlphaFold 3 pSer62-Tubulin Structural Hypothesis (RUN-P4-038, unproven): Returned "
            "non-commercial AlphaFold 3 modeling (PMID:38718835; ipTM=0.83 with or without Mg2+, "
            "pSer62 pLDDT=86.14) places STMN2 pSer62 in a 2.80 \u00c5 backbone-N H-bond to TUBA4A "
            "Asp345 with a solvent-facing phosphate, requiring empirical phosphomimetic validation."
        ),
    },
    "C006": {
        "key_quantitative_anchor_append": (
            " AlphaFold 3 DeltaE5 Pore Model & AlphaGenome 2 Cis Check (RUN-P4-038, unproven): "
            "AlphaFold 3 1:2:1 KCNQ2-DeltaE5/WT/KCNQ3 heteromer modeling (PMID:38718835) drops "
            "ipTM from 0.73 to 0.58 (DeltaE5 ipSAE 0.026-0.029) and widens TIGYGD inner Thr "
            "cross-pore asymmetry from 0.09 to 1.82 \u00c5; WT AlphaGenome 2 BA4 excitatory max "
            "|splice/polyA| score confirms failed Window #3 (0.0901) exceeds Lead Window #5 (0.0270)."
        ),
    },
    "S07": {
        "key_quantitative_anchor_append": (
            " Biomarker Genetic-Confounder Firewall (RUN-P4-038): Humphrey spinal QTLs "
            "(PMID:36482247) show a strong IL2RA Lumbar eQTL (p=1.27e-11), while Wingo European "
            "DLPFC tryptic cis-pQTLs (PMID:40921788) reach cis-Bonferroni on NEFL (1.12e-6) and "
            "NEFH (3.20e-6) yet cannot certify living-CSF pNfH immunoassays clean without CSF pQTLs."
        ),
    },
    "C015": {
        "discriminating_next_test_replacements": [
            (
                "causal within-donor opposition, TF identity & beneficial sALS treatment direction remain open",
                "within-donor microglia-vs-neuron opposition is replicated in Fujita ROSMAP N=424 (PMID:38514782), while causal effector gene (SCFD1 vs G2E3 vs ARHGAP5), TF identity & beneficial sALS treatment direction remain open",
            ),
        ],
        "key_quantitative_anchor_append": (
            " Empirical Multi-Cohort Human Microglia, Neuron, Brain pQTL & Rare-Burden Audit "
            "(RUN-P4-038): Allele-aligned risk-allele A effects (rs229143/rs229194/rs7154847) "
            "confirm SCFD1 downregulation in 4/4 primary human brain microglia cohorts (Fujita 2024 "
            "ROSMAP PMID:38514782 N=424 b=-0.447 p=2.38e-15 PP.H4=0.936; Bryois PMID:35915177 "
            "H4=0.880; MiGA PMID:34992268 STG/THA H4=0.920/0.930; Young PMID:34083789 p=0.0139; "
            "plus iMGL PMID:43045849) vs upregulation in neurons and brain protein (Fujita Exc/Inh "
            "p=3.45e-68/6.83e-37 H4=0.940/0.943; Bryois Exc/Inh H4=0.911/0.922; Aygun "
            "PMID:34416157 H4=0.921; NYGC BA4 p=6.30e-9; Wingo European/Hispanic pQTLs "
            "PMID:40921788 rs7154847 p=1.61e-56 H4=0.954, Hispanic H4=0.936). Bulk ALS spinal "
            "cord cancels (Humphrey PMID:36482247), while G2E3 (ROSMAP H4=0.929; Humphrey cervical "
            "nominal p=0.0022, q=0.5112; Hop 2026 PMID:41917433 P=0.01268, PHD zinc-finger domain "
            "P=0.000938) and ARHGAP5 (Hop 2026 P=0.001045 vs SCFD1 P=0.4217) remain open 3-node "
            "rivals barring naive bulk-CNS SCFD1 inhibition."
        ),
    },
    "S06": {
        "key_quantitative_anchor_replacements": [
            ("unresolved pending Synapse weights", "resolved at the cortical protein level in v2.12.9 via full Synapse European/Hispanic pQTLs"),
        ],
        "key_quantitative_anchor_append": (
            " Wingo Brain pQTL & Post-Transcriptional 3'UTR Reconciliation (RUN-P4-038): Full Wingo "
            "2025 European/Hispanic brain pQTLs (PMID:40921788) resolve the Table S3 omission: "
            "rs739439 is absent in African ancestry (dropped by 3-ancestry MESuSiE) yet drives "
            "European SARM1 protein at b_risk=-1.1235 (p=2.54e-105, SuSiE PIP=1.000, PP.H4=0.9995; "
            "Hispanic p=1.43e-14, H4=0.9993), matching Table S11 SMR -0.068714 identically while "
            "neighbor proteins are null or distinct (SLC46A1 p=0.966, TMEM199 p=0.733, POLDIP2 "
            "H3=0.903). Zero of 6 Fujita ROSMAP N=424 nuclear cell types (PMID:38514782) show a "
            "SARM1 eQTL at rs739439 (p=0.18-0.99) despite ROSMAP mature bulk polyA mRNA b=-0.274 "
            "(p=8.54e-6, H4=0.9924), strongly supporting post-transcriptional 3'UTR decoupling "
            "without falsifying axonal SARM1 NADase inhibition. Humphrey nominal spinal LeafCutter "
            "shows 0/3 levels with rs35714695 p<0.05 (TMEM199 Exon 5-6 readthrough quarantined)."
        ),
    },
    "C007": {
        "key_quantitative_anchor_append": (
            " AlphaMissense Blind-Spot, Spinal eQTL & AlphaGenome 2 Guardrails (RUN-P4-038): On "
            "the AFDB IL1RL1/IL33 complex anchored to crystal PDB 4KC3, AlphaMissense "
            "(PMID:37733863) shows zero interface enrichment (0.355 vs non-interface surface 0.365, "
            "p=0.625), barring AlphaMissense from discounting EALS-007 binding sites. Humphrey "
            "spinal eQTLs (PMID:36482247) show strong IL1RL1 genetic regulation (Lumbar p=3.48e-17), "
            "and allele-verified AlphaGenome 2 confirms rs1420101 endothelial splicing selectivity "
            "(216.8x vs BA4 excitatory neurons)."
        ),
    },
    "C014": {
        "key_quantitative_anchor_append": (
            " AlphaFold 3 CHMP7-SUN1 Null Audit (RUN-P4-038, unproven): Returned non-commercial "
            "AlphaFold 3 models (PMID:38718835) yield null static CHMP7-SUN1 binding across both "
            "nucleoplasmic aa 1-220 (ipTM=0.14, ipSAE=0.0) and full-length (ipTM=0.18, ipSAE=0.0; "
            "29/29 contacts artifactually on luminal SUN1 >250 aa), confirming static modeling "
            "cannot design import-blockade inhibitors without membrane/LEMD2 co-factors."
        ),
    },
    "C017": {
        "key_quantitative_anchor_append": (
            " Multi-Gene Biomarker cis-QTL Confounder Firewall (RUN-P4-038): Genome-wide DLPFC "
            "tryptic cis-pQTLs (Wingo PMID:40921788) strongly modulate brain protein (candidate "
            "CSF confounders) for GPNMB (rs858239 p=2.41e-68; AlphaGenome 2 single-cell "
            "expression -0.330, splice-junction 0.351) and CHI3L1 (rs10399931 p=1.19e-9; "
            "single-cell expression -0.0531), while DLPFC-absent CHIT1 (Humphrey Cervical sQTL "
            "p=1.06e-21 plus 24-bp indel) and CHI3L2 (Lumbar sQTL p=1.56e-6) carry strong spinal "
            "cis-QTLs requiring genotype-aware living-CSF calibration."
        ),
    },
    "C019": {
        "key_quantitative_anchor_append": (
            " Bio-AI Domain-Shift Calibration Guardrail (RUN-P4-038): CellGemma-E4B fails ALS "
            "microglial transfer on Baricitinib by predicting inverted ISG/IFIT upregulation "
            "instead of JAK1/2 suppression, and TxGemma-2B BBB_Martins (PMID:22612593) drops to "
            "held-out AUROC 0.771 (below Wager CNS MPO 0.778) while flagging Baricitinib as a "
            "false-positive BBB penetrant (score 0.818) despite low human Kp,uu (~0.06 derived "
            "from NADALS 3.804 nM CSF)."
        ),
    },
    "C020": {
        "key_quantitative_anchor_append": (
            ". Bio-AI Efflux-vs-Inhibition Calibration Guardrail (RUN-P4-038): TxGemma-2B "
            "Pgp_Broccatelli (PMID:21341745) scores CNS-penetrant Apilimod (Kp,uu ~0.72 derived "
            "from PMID:38606777 Wk12 CSF 3.89 nM and fu,p < 0.01) at 0.971 because TDC "
            "Pgp_Broccatelli models P-gp inhibition rather than CNS efflux exclusion (all-36 "
            "AUROC 0.717 vs Wager CNS MPO 0.772)."
        ),
    },
    "C023": {
        "key_quantitative_anchor_append": (
            " Empirical APA, AF3 SNARE Model & Pocket Quarantine (RUN-P4-038, unproven): Zeng "
            "2025 S4 (PMID:41120750) confirms non-cryptic distal 3'UTR lengthening (+0.1417; "
            "GSE296716 SLAM-seq readcount log2FC=-0.2634, 8 h half-life 3.91 to 3.69 h); Hop 2026 "
            "gene-level omnibus burden is P=0.6405 (distinct from single-variant p.Tyr64Cys Meta "
            "P=1.50e-9). AlphaFold 3 STX17-SNAP29-YKT6 modeling (PMID:38718835; ipTM=0.67) places "
            "Tyr64 8.11 \u00c5 from STX17 flanked by 10 Longin contacts (Cys195 3.31 \u00c5), while "
            "grid cavities on WT vs Y64C sit 35.12 \u00c5 apart on opposite faces and are quarantined."
        ),
    },
    "DN-01": {
        "key_quantitative_anchor_append": (
            " Multi-Complex LC3/GABARAP Interface Severing (RUN-P4-038): Structural overlay of "
            "the Torres 2024 (PMID:39305312) ATG4B Exon-10 Val319 truncation (aa 320-393) "
            "confirms severing of 33.3-38.3% of LC3/GABARAP interface residues across 5 AFDB "
            "complexes (20/60 GABARAP, 23/60 MAP1LC3B, 21/58 MAP1LC3A, 22/61 MAP1LC3C, 20/57 "
            "mouse Gabarapl2), alongside 3/39 (7.7%) on truncated crystal PDB 2Z0D (human ATG4B "
            "Thr5-Gln354 / rat LC3B, excluding the unmodeled C-terminal LIR tail aa 355-393)."
        ),
    },
    "DN-02": {
        "key_quantitative_anchor_replacements": [
            (
                "spared O60229-4 [row 5358, 144 kDa Kalirin-7:",
                "C-terminal DUET/TRAD isoform O60229-4 [row 5358, 144 kDa:",
            ),
        ],
        "key_quantitative_anchor_append": (
            " GENCODE v46 Kalirin-7 Sparing Boundary (RUN-P4-038): Direct GENCODE v46 verification "
            "proves dominant Kalirin-7 (ENST00000240874 / UniProt O60229-2, 1,663 aa) ends 181.2 kb "
            "upstream of cryptic exon chr3:124,701,092 and is structurally spared, confining "
            "truncation to Kalirin-12 C-terminal 10.7% kinase aa 2,666-2,986 (Spillman MOESM3 "
            "n=3 vs 3 iPSC-neuron synaptosome DIA null p=0.802 vs MOESM1 postmortem brain "
            "p=0.0921; GSE296716 SLAM-seq readcount log2FC=-0.1807, 8 h half-life 3.70 to 3.12 h)."
        ),
    },
    "DN-06": {
        "key_quantitative_anchor_append": (
            " AFDB Complex Interface Truncation Audit (RUN-P4-038): Conditional on NMD escape, "
            "PFKP cryptic truncation severs 24.32% of confident core residues and 20.0% (13/65) "
            "of AFDB complex interface residues."
        ),
    },
    "DN-10": {
        "key_quantitative_anchor_append": (
            " CNS cis-QTL Confounder Audit (RUN-P4-038): DPP6 carries a strong Fujita oligodendrocyte "
            "cis-eQTL (p=1.84e-40; PMID:38514782) and moderate Wingo African-ancestry brain "
            "cis-pQTL (p=3.84e-7; PMID:40921788) as candidate genetic confounders requiring "
            "genotype sensitivity checks in living-CSF PRM-MS."
        ),
    },
    "DN-11": {
        "key_quantitative_anchor_append": (
            " Genome-Wide DLPFC & Spinal cis-QTL Confounder (RUN-P4-038): DPP10 carries a "
            "genome-wide Wingo European brain tryptic cis-pQTL (rs6735355 p=5.45e-54; "
            "PMID:40921788) and Humphrey cervical eQTL (p=4.47e-18; PMID:36482247), requiring "
            "genotype-adjusted living-CSF AQUA PRM-MS calibration."
        ),
    },
    "DN-12": {
        "key_quantitative_anchor_append": (
            " Genome-Wide DLPFC cis-pQTL & AlphaGenome 2 Splice Signal (RUN-P4-038): CFL1 carries "
            "a genome-wide Wingo European brain tryptic cis-pQTL (rs1939212 p=1.41e-37; "
            "PMID:40921788) with strong AlphaGenome 2 microglial splice-junction (0.4175) and "
            "polyadenylation (0.0419) scores, mandating genotype-stratified CSF PRM-MS calibration."
        ),
    },
    "L01": {
        "key_quantitative_anchor_append": (
            " Rigid-Docking Selectivity Quarantine (RUN-P4-038): Rigid AutoDock Vina across 12 "
            "PDBs fails the mismatched PIKfyve decoy Apilimod (-9.75 kcal/mol), which outscores "
            "cross-docked human cGAS inhibitor G150 (-8.06 kcal/mol; PDB 6MJW PMID:31113940) "
            "inside human cGAS PDB 9MDC (co-crystallized with Compound 36 A1BJA, PMID:39691514), "
            "quarantining rigid docking scores from human cGAS ligand prioritization."
        ),
    },
    "L03": {
        "key_quantitative_anchor_append": (
            " AlphaFold 3 WRC Truncation Structural Hypothesis (RUN-P4-038, unproven): Conditional "
            "on NMD escape, AFDB overlay severs 69.84% (213/305) of WRC interface residues and "
            "AlphaFold 3 Ex19-20 modeling (PMID:38718835) drops ipTM 0.81 to 0.70 while cutting "
            "NCKAP1 contacts 80.24% (167 to 33) and WASF1 contacts 69.52% (187 to 57)."
        ),
    },
    "L04": {
        "key_quantitative_anchor_append": (
            " AlphaFold 3 DNAJC7-HSPA8-ATP Structural Hypothesis (RUN-P4-038, unproven): Returned "
            "AlphaFold 3 modeling (PMID:38718835) places ALS variant site E425 4.08 \u00c5 from "
            "HSPA8 inside a moderate HSPA8-ATP assembly (pair ipTM 0.61/0.97) with null static "
            "TDP-43 RRM1-2 binding (ipSAE=0.0)."
        ),
    },
    "L05": {
        "key_quantitative_anchor_append": (
            " AlphaFold 3 NEK1-vs-FBXO3 Competition Hypothesis (RUN-P4-038, unproven): Returned "
            "AlphaFold 3 modeling (PMID:38718835) predicts CFAP410 binding to the NEK1 C-terminal "
            "domain (CID; ipSAE=0.8504, ipTM=0.63; full-length ipSAE=0.7843, 23/29 contacts in "
            "CID) occluding 16/18 (88.9%) of the FBXO3 footprint (ipSAE=0.3863) while p.Val58Leu "
            "sits 13.93-14.36 \u00c5 away in the buried LRR core."
        ),
    },
    "L06": {
        "key_quantitative_anchor_append": (
            " Wingo Table S11 Causal Specificity Over Neighbor XPOT (RUN-P4-038): Stratified "
            "chr12q14 colocalization confirms neighbor XPOT fails brain protein coloc (Wingo "
            "PP.H4=0.0069, H3=0.9924), whereas Wingo Table S11 (PMID:40921788) verifies TBK1 as "
            "a stringent causal protein (PWAS Z=-7.32, P=2.54e-13, HEIDI=0.745)."
        ),
    },
}
