"""v2.12.10 prospective portfolio overrides (zero diff on all frozen historical CSVs).

Synchronizes verified v2.12.10 paralog/species selectivity boundaries (KCNQ2 7CR2/22BF/7CR1 VSD,
SYK/ZAP70 Kd+Ki vs IC50), decoupled 62-node NPC/chaperone essentiality, KIF5A/SPAST domain physics
and PXD062419 pre-TIC C3f / MAP1B:747 native CSF peptidomics firewalls, HEALEY A-G shared-placebo
and serum-only eIF2B NfL calibration, post-ALSpire RBP essentiality, ANXA11 subtype and 0/2
pocket-grid non-exclusion bounds, ORARIALS-01/CARDINALS/IFB-088 comparators, AL001 INFRONT-3
Sortilin compartment trap, and oral U1 snRNP nGA/GU splice-glue ceiling across active portfolio
cells without altering tiers, ranks, or frozen historical registries.
"""
from __future__ import annotations

V21210_PORTFOLIO_CELL_OVERRIDES: dict[str, dict[str, object]] = {
    "C001": {
        "key_quantitative_anchor_append": (
            " Oral U1 snRNP Splice-Glue Ceiling & Clip34 Guardrail (RUN-P4-039): First-generation "
            "oral U1 snRNP 5'SS nGA/GU glues (risdiplam 8R62, branaplam 8R63 PMID:38554107; 6HMO "
            "PMID:31636429) hit 0/8 flagship ALS loci including UNC13A (upstream Ex20 GAG/GUGAGG; "
            "Evrysdi 5 mg QD human plasma Cavg,u=23.63 nM vs 1.2-3.6 uM nominal cellular exposure; "
            "VIBRANT-HD NCT05111249 PMID:41491108 p53/BBC3 neuropathy PMID:40343270; Lenkeit 2026 "
            "PMID:42401536 maps small-molecule risdiplam/branaplam specificity and shows "
            "reprogramming required manipulating U1 snRNA), reinforcing intrathecal steric SSO "
            "delivery while flagging endogenous UNC13A splicing competition as a guardrail on Clip34 "
            "(PMID:42096556)."
        ),
    },
    "C002": {
        "key_quantitative_anchor_append": (
            " Oral U1 snRNP Splice-Glue & Native Peptidomics Bounds (RUN-P4-039): First-generation "
            "oral U1 snRNP nGA/GU glues hit 0/8 flagship ALS loci including STMN2 (upstream Ex1 "
            "UGG/GUAAGG; U1 telescripting at polyA remains unproven; Evrysdi plasma Cavg,u=23.63 nM; "
            "Lenkeit 2026 PMID:42401536 shows reprogramming required manipulating U1 snRNA), while raw "
            "PXD062419 native CSF peptidomics (PMID:40681694) confirms axonal-tail cleavage "
            "(n=16 unique physical bonds after MAP1B:747 deduplication; 0/6 passing BH-FDR < 0.05) "
            "remains unproven alongside lysosomal CTSB/L/S clearance toxicity warnings."
        ),
    },
    "C006": {
        "key_quantitative_anchor_append": (
            " Heteromer Pore Denominator, 7CR1 VSD Escape & Oral U1 Ceiling (RUN-P4-039): Direct "
            "PDB 7CR2 parsing (3.2 A, retigabine homotetramer) verifies 11 contacts including "
            "cross-subunit chain B Ile300 (90.9% KCNQ4 identity) vs XEN1101 3:1 heteromer 22BF "
            "(2.5 A; 9 KCNQ2 plus 4 KCNQ3 contacts) and the orthogonal 7CR1 VSD escape pocket, "
            "barring blanket KCNQ2/KCNQ4 selectivity exclusions; first-generation oral U1 snRNP "
            "nGA/GU glues hit 0/8 flagship ALS loci and 0/78 Brown 2022 novel exon-skipping MANE "
            "exons, leaving intrathecal steric SSOs the primary validated path for KCNQ2 Exon 5."
        ),
    },
    "C009": {
        "key_quantitative_anchor_append": (
            " HEALEY Regimen F/G Plateau & Platform Calibration (RUN-P4-039): Across HEALEY A-G "
            "(NCT04297683, N=1,373 unique; naive 3.142x shared-placebo summation trap 1,081/344; "
            "Cohort 2 Regimen F NCT05740813 and Regimen G NCT05842941 PMID:42771346 borrowed "
            "concurrent Cohort 2 placebos only with 90.65% F/G overlap), Regimen F 120 vs 240 mg "
            "serum NfL (ln-ratio +0.086 vs +0.067, Z=0.439, p=0.6604) forms a consistent +7-9% "
            "exploratory plateau, and Regimen G Methods notes optional Week-24 CSF NfL Simoa with "
            "zero numeric CSF NfL posted in main Results or ClinicalTrials.gov."
        ),
    },
    "C014": {
        "key_quantitative_anchor_append": (
            " 62-Node Decoupled NPC Matrix & Post-ALSpire RBP Guardrails (RUN-P4-039): Decoupling "
            "62 nuclear-pore/transport nodes separates 12/62 (19.4%) acute i3N FDR-lethal, 7/62 "
            "(11.3%) AR Mendelian ablation liability, and 1/62 (1.6%) unexpressed KPNA7 (20/62 = "
            "32.3% hard-closed) from 26/62 (41.9%) germline-discordant non-i3N-lethal nodes "
            "(including XPO1 gnomAD v4.1.0 LOEUF 0.083; KPT-276 PMID:42709471 15 uM acute HeLa vs "
            "20 nM 35-day K181E organoids; BIIB100 NCT03945279 N=49 completed Jun 2021) while "
            "DepMap/IMPC quarantines SEC13/RANGAP1 and segregates ALSpire (NCT04494256) Part 1 "
            "plasma NfL (GMR 1.06 vs 1.10) from Part 1+2 delayed-start outcomes; ANXA11 Type C "
            "(9FOF PMID:39260416) diverges from pure ALS Type B (1-3%) while co-aggregating in "
            "FTLD-PLS (95%) and FTLD-ALS (20%, PMID:41225259)."
        ),
    },
    "C017": {
        "key_quantitative_anchor_append": (
            " Sortilin-Blockade Compartment Trap & Spinal mRNA Proxy (RUN-P4-039): In FTD-GRN "
            "(Type A != sporadic ALS Type B), INFRONT-3 AL001 (NCT04374136, N=119, PMID:42934864) "
            "sustained plasma (2.645x, p<0.0001) and CSF PGRN elevation yet failed Week-96 "
            "CDR-FTLD-SB (AL001 minus placebo +1.509 worse, p=0.2278; attrition 46.0% vs 28.2%; "
            "CGI-S n=36 vs 28) without brain/CSF granulin or BMP readouts; AL001 C9-ALS "
            "(NCT05053035, N=5, protocol redesign) and distinct intracellular gene-therapy PBFT02 "
            "ICM AAV1-GRN (NCT04747431, N=30, strategic resourcing unrelated to safety/efficacy) "
            "were terminated. Yadav 2023 (GSE190442) adult spinal non-MN interneurons (mRNA proxy "
            "!= surface flux) yield SORT1/(IGF2R+LRP1)=0.5774x excluding biosynthetic M6PR "
            "(PMID:26370502), 82.90% oligo SORT1 share, and 4.06x microglial GRN (spinal alpha-MN "
            "and cortical pyramidal stoichiometry remain unproven)."
        ),
    },
    "C020": {
        "key_quantitative_anchor_append": (
            " Lysosomal Trafficking & Selectivity Firewall (RUN-P4-039): Complements endolysosomal "
            "prioritization with the INFRONT-3 AL001 Sortilin compartment trap (NCT04374136, "
            "PMID:42934864; plasma PGRN 2.645x vs CDR-FTLD-SB +1.509 worse; Yadav spinal non-MN "
            "interneuron mRNA proxy SORT1/(IGF2R+LRP1)=0.5774x excluding non-endocytic M6PR "
            "PMID:26370502) and equilibrium Kd+Ki vs IC50 selectivity calibration (SYK/ZAP70 4.55% "
            "vs 21.88%, 4.81x pooling inflation)."
        ),
    },
    "C021": {
        "key_quantitative_anchor_append": (
            " Proteostasis Clinical Trial Comparator Context (RUN-P4-039): Pairs exploratory safety "
            "study IFB-088 (NCT05508074, N=51/41, PMID:43152665; baseline imbalance and 2 unexplained "
            "sudden deaths) with failed proteostasis comparators ORARIALS-01 arimoclomol "
            "(NCT03491462, N=245, null Phase 3) and CARDINALS utreloxastat (NCT05349721, N=336)."
        ),
    },
    "C024": {
        "key_quantitative_anchor_append": (
            " Native CSF C3f Artifact Refutation & Platform Bounds (RUN-P4-039): Raw pre-TIC LFQ "
            "reanalysis of Muqaku 2025 PXD062419 (PMID:40681694) proves within-ALS native C3 (CO3) "
            "vs NEFL collapses (raw rho=-0.1617, p=0.4502; 97.87% of C3 is ex-vivo Factor I C3f "
            "aa 1304-1320 tracking donor total-ion current +0.6478, FIBA2 +0.5791, and ALBU +0.4617), "
            "barring native C3f as an orthogonal biomarker or complement-trial readout alongside "
            "failed MERIDIAN (NCT04579666, 52-wk MDE HR=0.486) and CHAMPION-ALS (NCT04248465)."
        ),
    },
    "S06": {
        "key_quantitative_anchor_append": (
            " Axonal Calpain Species & Native Peptidomics Boundaries (RUN-P4-039): Rodent Capn1 "
            "diverges at three human active-site selectivity residues (S209C/M260L/R347K, conserved "
            "in macaque; human CAPN2-selective NA-184 PMID:38429943), CypD S2 exo-site macrocycles "
            "bypass active-site paralog homology (PMID:36163383), and raw PXD062419 native CSF "
            "peptidomics (PMID:40681694; n=16 unique axonal-tail bonds after MAP1B:747 deduplication; "
            "0/6 passing BH-FDR < 0.05) keeps protease cleavage unproven while METABALS confirms NfL "
            "dominance (AUC=0.86, PMID:42207242)."
        ),
    },
    "DN-14": {
        "key_quantitative_anchor_append": (
            " HEALEY 24-Wk Survival Blindness & Complement Trial Context (RUN-P4-039): Cross-trial "
            "calibration across HEALEY A-G (NCT04297683, N=1,373 unique; 24-week survival MDE HR "
            "0.135-0.274, active excess dropout CMH OR=1.685 p=0.0129) vs MERIDIAN (NCT04579666, "
            "52-week MDE HR=0.486) and CHAMPION-ALS (NCT04248465) reinforces longer randomized "
            "horizons and excludes native CSF C3f as a complement PD surrogate."
        ),
    },
    "L01": {
        "key_quantitative_anchor_append": (
            " SPAST Organoid HDAC6 Quarantine Reinforcement (RUN-P4-039): Human SPAST 6PEN "
            "(PMID:31767681) and C448Y/S245X organoids (PMID:41739645, using 100 uM Tubastatin A "
            "~6,600x above cell-free HDAC6 IC50) reinforce the HDAC6-axis quarantine alongside "
            "human-divergent TRIM56 T110 without altering direct human cGAS enzymatic prioritization."
        ),
    },
    "L04": {
        "key_quantitative_anchor_append": (
            " Unvalidated Pocket-Grid Non-Exclusion & Proteostasis Comparators (RUN-P4-039): "
            "Quarantining a 0/2 positive-control apo pocket grid leaves non-inhibitory DNAJC7 and "
            "RBP/chaperone stabilization space (including TDP-43 NTD nTRD22 PMID:33044808; TDP-43 "
            "RRM1 WT 4Y0F vs D169G 4Y00 PMID:26883171) strictly unproven rather than excluded, while "
            "cross-linking failed Phase 3 ORARIALS-01 arimoclomol (NCT03491462, N=245) and "
            "exploratory IFB-088 (NCT05508074, PMID:43152665)."
        ),
    },
    "L05": {
        "key_quantitative_anchor_append": (
            " Axonal Transport Domain Physics Anchor (RUN-P4-039): GENCODE v46 locks KIF5A Exon 27 "
            "(chr12:57,582,602-57,582,629(+), 28 nt; SPG10/CMT2 motor LoF pathology plus LOEUF "
            "0.315 vs ALS tail GoF barring orthosteric pan-KIF5A ATPase inhibition; PMID:41836882, "
            "erratum PMID:42495582) alongside SPAST 6PEN/6P07 (PMID:31767681; PMID:31285604) as "
            "structural axonal-transport benchmarks."
        ),
    },
    "L06": {
        "key_quantitative_anchor_append": (
            " Innate-Immune Interferon & Kinase Selectivity Firewalls (RUN-P4-039): SCD5 is absent "
            "in rodents (Scd2 loss induces IRF3/IRF9 type-I interferon PMID:36059459), SYK/ZAP70 "
            "equilibrium Kd+Ki selectivity (2/44 = 4.55%) drops 4.81x below ATP-dependent IC50 "
            "(21.88%), RIPK1 remains closed post-HIMALAYA (PMID:42716044), and PRMT1 (GSK3368715 "
            "NCT03666988) carries systemic thromboembolic/hemorrhagic oncology liabilities."
        ),
    },
}
