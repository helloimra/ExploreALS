"""ExploreALS v2.15.0 prospective portfolio overrides (zero diff on all frozen historical CSVs).

Synchronizes RUN-P4-043 discriminating-test guardrails across EALS-059 (L07, KCNMA1), EALS-060
(L08, ACTL6B), and EALS-061 (L09, INSR) without altering tiers, ranks, verdicts, hurdle counts,
or frozen historical registries.
"""
from __future__ import annotations

V2150_PORTFOLIO_CELL_OVERRIDES: dict[str, dict[str, object]] = {
    "L07": {
        "primary_modality_specific": "CNS_beta4_Selective_BK_Modulator_Pre_Electrophysiology_Gate",
        "key_quantitative_anchor_append": (
            " Modality Triage, Mouse Brenner Polarity & Cryo-EM Selectivity Audit (RUN-P4-043): Pan-neuronal "
            "Exon-1 PAS-blocking ASOs are deprioritized on constitutive high-RIN human baselines (15.6-54.7% "
            "Bryce-Smith PMID:41120751; 43.9% Zeng PMID:41120750; high-RIN >=8.0 GTEx BA9 41.4% and spinal "
            "cord C1 63.4% [98.2% of samples >=25%], while noting Yadav PMID:36731429 79.96% non-neuronal "
            "spinal KCNMA1, 90.15% oligodendrocyte KCNMB4 [518.9 vs 172.9 CPM MN, white-matter bystander "
            "caveat], and 81.27% microglial KCNMB1) and bidirectional channelopathy constraint (gnomAD v4.1.1 "
            "KCNMA1 LOEUF=0.282, KCNMB4=0.374, KCNMB1=1.447; live NCBI ClinVar 44 single-gene P/LP [67 incl. "
            "multi-gene CNVs], KCNMB4 0; GenCC assertions: 8 PNKD3, 2 autosomal-dominant Liang-Wang Liang "
            "PMID:31152168, 4 autosomal-recessive CADEDS Bailey 2019 review PMID:31427379). Pan-alpha vascular "
            "openers (BMS-204352 / MaxiPost, Gribkoff PMID:11283675; KCNQ5 Dupuis PMID:11890900; failed stroke "
            "Phase 3 Jensen 2002 review PMID:12481191) are deprioritized after provoking cerebral vasodilation "
            "and headache in human trials (dual vascular BK+KCNQ5 dilation: NCT03887325 CT.gov N=43, migraine "
            "arm 21/22 [95%] vs 0/22 placebo p<0.0001 Al-Karagholi PMID:34252916; NCT05378074 status Unknown "
            "on ClinicalTrials.gov, published N=21 completed 11/21 [52%] vs 4/21 placebo p=0.02 Al-Khazali "
            "PMID:38890563; NCT07955857 recruiting as of Dec 2026, estimated N=30; 0 ALS trials). Mouse Brenner "
            "2005 (PMID:16261134) showed Kcnmb4 acts as a kinetic brake whose knockout causes BK GoF seizures, "
            "quarantined raw-only Spiteri 4-region proteomics (PMID:41028049; 19 unimputed peptides, 0 FDR "
            "markers) and 5/6 cell-type-adjusted Faura FTLD splicing contrasts (PMID:40478310) are null, and "
            "Ruf M1 KCNMB4 (-28.2%, PMID:41803120) opposes quarantined Barretto 2026 preprint GSE330130 lumbar "
            "MNs (3.1-6.0x up; 95.1% 1 control donor, min5 p=0.262). Superposing 6V22/6V35 (PMID:31815672), "
            "9JO3/9JO4 (Park PMID:39947888; Q12791-1 +65 offset; A1L4E 0 Cl/7 F), 8GHF cholesterol (Tao "
            "PMID:37098056), rabbit 8S3E (Redhardt PMID:38553946), and 10AD NS1619 (Gonzalez-Sanabria "
            "PMID:41591909) places 9JO3/9JO4 in the peripheral cholesterol crevice (0.24-0.45 Å from 8GHF "
            "cholesterol, 5.86-6.15 Å from KCNMB4 Phe35, smooth-muscle active, CNS MPO 3.496/2.526) and "
            "projects 10AD 4.45 Å from KCNMB4 Glu12 by rigid superposition (0 alpha+beta4+ligand or KCNMB1 "
            "3D structures)."
        ),
        "discriminating_next_test": (
            "Run direct patch-clamp electrophysiology in TDP-43-depleted human iPSC motor neurons "
            "(measuring iberiotoxin-resistant alpha+beta4 BK current density and acute tool opener NS19504 "
            "versus blocker paxilline/iberiotoxin polarity) strictly before any beta4-selective analog "
            "synthesis, while keeping pan-neuronal Exon-1 PAS ASOs and pan-alpha vascular openers deprioritized."
        ),
    },
    "L08": {
        "key_quantitative_anchor_append": (
            " FLAM_C Alu Trap, Tryptic Blind Spot & Mechanism Gate (RUN-P4-043): RepeatMasker maps the "
            "entire Intron-4 cryptic exon (69-nt and 89-nt) inside an antisense FLAM_C Alu monomer "
            "(chr7:100650555-100650683(+)): 0/21 18-nt windows pass genome specificity (up to 12,339 0-mm "
            "hits), while 24-25 nt boundary escapes (chr7:100650550-100650574(-)) still embed 18-nt FLAM_C "
            "sub-cores (1-3 0-mm, 123-202 1-mm, 3,869-5,461 2-mm; 61-67% GC) and collide with Roche "
            "(WO2023104693, WO2023222858A1) and UCL (WO2023237638A1) filings. Brown i3N ACTL6B RNA drops "
            "-31.4% (>2x UNC13A -16.0%) with ACTL6A +14.9% (adj. p=0.0076) and Faura 2025 FTLD-TDP "
            "(PMID:40478310) replicates in 9/12 contrasts (cell-type-adjusted adj. p=0.0033; null Type C/"
            "adjusted Type A), whereas GTEx shows native 101-nt Exon-4 skipping (11.24% Pituitary) and "
            "38-70x lower spinal cord depth (94.3% non-neuronal Yadav PMID:36731429; ACTL6B 80.73% neuronal, "
            "ACTL6A 95.54% non-neuronal). Standalone haploinsufficiency is weakened by null Hop exomes "
            "(P=0.0896, PMID:41917433), Cali 2025 (PMID:39275948: 79 biallelic, 74 itemized from unaffected "
            "het parents, plus 26 autosomal-dominant; Fichera PMID:30656450; Wenderski PMID:32312822), and "
            "human i3Neuron CRISPRi Tian 2021 survival (PMID:34031600), yet compound nBAF co-depletion (Ruf "
            "PMID:41803120 SMARCA2/SMARCC2/SMARCD3; Hop SMARCC2 P=0.0112, gnomAD v4.1.1 LOEUF=0.153), Cali "
            "SH-SY5Y DsiRNA nucleolar 30S/21S pre-rRNA failure, and 0 valid lumbar MN datasets keep LoF "
            "viable. The +23-aa insert creates a 41-aa (0 Lys/Arg) tryptic blind spot (SH-SY5Y Scialo "
            "PXD058981 Welch 95% CIs still admit 10-50% persistence, upper bound 41.9-64.4%), and "
            "AF-O94805-F1 ClinVar 3D mapping shows no enrichment near Pro123-Trp124 (2 strict dominant "
            "residues median 10.02 Å vs 14 recessive median 12.45 Å, MWU p=0.417, 5 recessive 3.63-8.17 Å; "
            "paralog ACTL6A 6LTJ/7VDV/9UXC PMID:32001526; PMID:35477757; PMID:41657245 partner tests "
            "p=0.60-1.00)."
        ),
        "discriminating_next_test": (
            "Execute a three-arm genetic disentanglement (wild-type ACTL6B rescue vs. knockout vs. +23-aa "
            "knock-in) paired with non-tryptic Glu-C/Asp-N PRM and nBAF co-IP in mature TDP-43-depleted "
            "human iPSC motor neurons strictly before attempting FLAM_C Alu splice-switching chemistry."
        ),
    },
    "L09": {
        "key_quantitative_anchor_replacements": [
            (
                "12h NTR saturated at 0.970 to 0.955, decay rate unresolvable at 12h",
                "12h NTR saturated at 0.970 to 0.955; early 1h/4h kinetics resolved below",
            ),
        ],
        "key_quantitative_anchor_append": (
            " NMD Kinetics, Spinal Mass Balance, Hybrid 7S0Q & 3'SS ASO Audit (RUN-P4-043): Bryce-Smith "
            "NMDi-free 4sU SLAM-seq (PMID:41120751, GSE296716) ranks INSR #1/23 at 1h (n=2 vs 2; 0h-adjusted "
            "new-to-total ratio ddNTR=+0.0492, readcount log2FC=-1.368) and #2/23 at 4h (Ctrl n=1), "
            "corroborating SH-SY5Y Zeng 2025 preprint SMG1-11j rescue (+1.969 vs non-EJC STMN2 control "
            "+0.706, PMID:40672339). Across 18,877 annotated GTEx v2 samples, the 105-nt donor has 0 reads "
            "(only 112-nt splices), spinal cord C1 ranks 31/42 (1.08% acceptor PSI, 0.15% donor PSI; 0/11 "
            "paired BH-FDR tests under 93.6% zeros), and Yadav parenchymal spinal snRNA (PMID:36731429) shows "
            "Endothelial+Pericytes supply 1.98% of spinal INSR UMIs (despite top 394.7 CPM per endothelial "
            "nucleus) vs 69.48% Oligodendrocytes and 0.44% Motoneurons (retiring parenchymal snRNA arterial "
            "dominance while bulk dissections may retain vascular/meningeal tissue and within-cord INSR-B "
            "rho=+0.1766 p=0.0264 persists). Unpooled SH-SY5Y Scialo PXD058981 (PMID:40157355) INSR peptide "
            "ELGQGSFGMVYEGNAR is null (shTDP43 0/2 vs control 1/3 p=1.00; fibril-seeded 0/3 vs control 3/3 "
            "p=0.10), Spillman synaptosome INSR matches IGF1R (-0.389 adj. p=0.234 vs -0.320 adj. p=0.504), "
            "and cryo-EM PDB 7S0Q (Xu 2022, PMID:35660159) rules out covalent Cys551-Cys544 (2.035 Å) "
            "heterodimerization (favoring ERAD clearance despite omitting aa 28-334 and retaining 58 "
            "non-covalent L2-IGF1R contacts). GGGenome v2 reveals 1,001-10,803 2-mm repeat hits at the CE "
            "body/5'SS, whereas four exploratory in silico 18-nt 3'SS windows (chr19:7169815-7169832(-), "
            "chr19:7169818-7169835(-), chr19:7169821-7169838(-), chr19:7169824-7169841(-)) achieve 0 "
            "0-mm/1-mm genome or spliced off-targets (0 IGF1R or INSRR hits <=2-mm) and pass WT AlphaGenome "
            "v1 Exon-7 safety (0 skipping; empirical rescue untested), bounded by UCL WO2023237638A1/"
            "US20250361506A1, IGF1R rise in 4/5 TDP-43-KD neuronal cohorts (gnomAD v4.1.1 LOEUF=0.391) plus "
            "postmortem FTLD-TDP-C cortex, and failed SC rhIGF-1 ALS trials (NCT00035815, PMID:19029516)."
        ),
        "discriminating_next_test": (
            "Test insulin/IGF-2-evoked phospho-IR, p-AKT, and p-FOXO functional rescue alongside IGF1R "
            "buffering in TDP-43-depleted human iPSC motor neurons using the four exploratory 18-nt 3'SS "
            "windows chr19:7169815-7169832(-), chr19:7169818-7169835(-), chr19:7169821-7169838(-), and "
            "chr19:7169824-7169841(-) (checking chr19:7169813 AG redirection), paired with single-MN "
            "long-read resolution of lumbar spinal INSR-A versus glial/endothelial splicing."
        ),
    },
}
