"""ExploreALS v2.13.0 atomic Living Research Log entries (UPD-2026-12-16-11 and UPD-2026-12-16-12)."""
from __future__ import annotations

V2130_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-16-11",
        "date_iso": "2026-12-16",
        "release_tag": "v2.13.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "EALS-059;EALS-006;EALS-003",
        "decision_impact": (
            "Admits single-gene KCNMA1 (EALS-059) into Tier 3 Exploratory Discovery (58 to 59 hypotheses) "
            "strictly for CNS beta4-selective BK modulation or Exon-1 ALE testing, while excluding flindokalner "
            "and non-selective systemic alpha-openers on covalent-adduct, smooth-muscle, and PNKD3 safety limits."
        ),
        "headline": "KCNMA1 Exploratory Addition: CNS BK Modulators, Exon-1 ALE & Safety Bounds",
        "prior_state_or_assumption": (
            "ExploreALS tracked Kv7.2/7.3 excitability targets (EALS-006, EALS-003) without evaluating the "
            "large-conductance BK potassium channel KCNMA1, its TDP-43 Exon-1 alternative last exon (ALE), "
            "or experimental human BK cryo-EM structure PDB 9JO3."
        ),
        "new_evidence_or_revision": (
            "(1) TDP-43 Exon-1 ALE, Cryo-EM 9JO3 & Clinical BK Precedent: KCNMA1 (ENSG00000156113, gnomAD v4.1.1 "
            "pLI=1.000, LOEUF=0.282, missense Z=7.70; gnomAD v4.1.0 TSV 0.331) shows TDP-43-depletion-induced Exon-1 ALE "
            "usage near chr10:77,634,110(-) across 4/4 human neuronal cohorts (Bryce-Smith 2025 PMID:41120751, "
            "brown_i3_cortical nominal p=5.82e-10, adj. p=4.03e-8 to 5.22e-4) and ALS limb-muscle downregulation "
            "(GSE215424 n=5 vs 5, PMID:36585921, q=0.025). Cryo-EM PDB 9JO3 (2.80 Å, PMID:39947888, +65 offset "
            "from Q12791-1) maps opener A1L4E (compound 10b; SER259 3.33 Å steric, TRP203.NE1 3.52 Å, 0 polar "
            "H-bonds <=3.5 Å; 53.0-59.3 Å to nearest PNKD3 GoF D434/N1053), and oral CNS BK modulator KER-0193 "
            "completed Phase 1 (EUCT 2024-511468-94-00, n=56 healthy volunteers, Fragile X syndrome; 0 ALS trials; "
            "structure and beta4 selectivity undisclosed). "
            "(2) Genetic Null, Control Baseline & Regimen Exclusions: Spinal eQTL vs GWAS colocalization is null "
            "(1,767 SNPs, Humphrey 2023 PMID:36482247 vs van Rheenen 2021 PMID:34873335: PP.H1=0.875, PP.H4=0.071), "
            "Bryois 2022 (PMID:35915177) confines rs34802013 to Microglia (P=1.40e-23; Excitatory P=0.275), and "
            "Hop 2026 (PMID:41917433) exome burden is null. Pre-existing GENCODE v46 2-exon ALE isoforms already "
            "occur in 15.6-54.7% of Bryce-Smith short-read control neurons across 4/4 cohorts (Bolger 2026 "
            "GSE315972 Iso-Seq 20/22 = 90.9% length-biased controls, PMID:41542389), while Ruf 2026 (PMID:41803120) "
            "mRNA rises (+0.146) and Spillman 2026 (PMID:42789089) synaptosomes are null (adj. p=0.788). Smooth-muscle "
            "expression (30.3-43.8 vs spinal cord 2.64 TPM) and PNKD3 GoF exclude flindokalner (BMS-204352: Wager "
            "v1=3.983, covalent plasma binding t1/2=259 h PMID:15502007, ortho-quinone methide PMID:12814959, "
            "stroke failure PMID:12481191) and systemic alpha-openers (NS19504 Wager v1=4.866 PMID:24951278; "
            "9JO3 A1L4E Wager v1=3.496, 2 Brenk alerts)."
        ),
        "portfolio_and_gate_consequence": (
            "Adds EALS-059 (KCNMA1) in Tier 3 Exploratory Discovery (4 hurdles; 58 to 59 hypotheses; 0 changes "
            "to EALS-001 through EALS-058 or historical archive tables) and stages Tier-A DS_PDB_KCNMA1 (66 "
            "datasets), locking 5 net-new BK pharmacology and structure PMIDs."
        ),
        "primary_sources": (
            "EUCT 2024-511468-94-00;PMID:12481191;PMID:12814959;PMID:15502007;PMID:24951278;PMID:34873335;"
            "PMID:35915177;PMID:36482247;PMID:36585921;PMID:39947888;PMID:41120751;PMID:41542389;"
            "PMID:41803120;PMID:41917433;PMID:42789089"
        ),
        "verification_anchor": "RUN-P4-041",
    },
    {
        "update_id": "UPD-2026-12-16-12",
        "date_iso": "2026-12-16",
        "release_tag": "v2.13.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-001;EALS-002;EALS-005",
        "decision_impact": (
            "Corrects UPD-2026-12-03-05 SYT7 exon length from 90-bp in-frame to a 91-nt frameshift PTC, logs "
            "an exploratory unpooled CSF CNTNAP2/ADAM22/ADAM11 biomarker watch while holding LGI1 off-portfolio, "
            "and bounds peripheral SPRED1/miR-126, PPARGC1A, and DOK7/COLQ hypotheses."
        ),
        "headline": "Splicing, CSF Synaptic & NMJ Review: SYT7 91-nt Erratum, CNTNAP2 & Bounds",
        "prior_state_or_assumption": (
            "Prior log UPD-2026-12-03-05 listed SYT7 as a 90-bp in-frame NMD-escaping exon, while LGI1 "
            "trans-synaptic restoration, unpooled Dellar 2025 CSF synaptic nodes, and peripheral SPRED1, "
            "PPARGC1A, and DOK7/COLQ axes had not undergone primary-source review."
        ),
        "new_evidence_or_revision": (
            "(1) SYT7 91-nt Frame Erratum & Unpooled CSF CNTNAP2 Watch: GENCODE v46 ENST00000539008 proves "
            "SYT7 chr11:61547530-61547620(-) is a 91-nt frameshift cryptic exon (215-nt pre-CE CDS + 91 nt = "
            "306 nt, 1-based codon 103 TGA stop in Exon 4 chr11:61547177-61547308(-), 1,741 nt upstream of last "
            "EJC; correcting Brown 2022 PMID:35197628 off-by-1 90-nt length and UPD-2026-12-03-05). SYT7 stays "
            "off-portfolio due to Guo 2026 preemption (PMID:42234776; Stanford S25-325; partial rescue), "
            "41x lower spinal vs cortex TPM, and WT linker-hub bystander risk. Unpooling 48 asymptomatic "
            "C9orf72 carriers in Dellar 2025 (PMID:39548852; 29 ALS vs 39 non-C9 controls) retains nominal "
            "symptomatic CSF drops on CNTNAP2 (-0.213 p=0.0188 q=0.146), ADAM11 (q=0.114), and ADAM22 "
            "(q=0.147; flat in asymptomatic C9 p=0.23-0.79), matching Dellar 2024 CNTNAP2 (-0.314 p=0.0137 "
            "q=0.422, PMID:38087504) as a biomarker watch, while LGI1 stays off-portfolio (lumbar RNA +0.502, "
            "Spillman PMID:42789089 adj. p=0.239, engineered PDB 9KZC R470A PMID:40601686, AMPAR excitotoxicity, "
            "LGI3-ADAM23 collision PMID:38194969, autoimmunity). "
            "(2) Peripheral Muscle & NMJ Bounds: Primate EOM GSE298102 (n=1 pooled library/tissue) inverts "
            "SPRED1 (+2.39x higher in EOM; 21.5x immune-enriched; Spillman adj. p=0.281). ICV rhVEGF165 "
            "(sNN0029 NCT01999803) terminated for pump supply and interim benefit-risk; miR-126-5p is published "
            "(Ionescu 2025 PMID:41044342) and patented (US12678517B2, opposite glial polarity). Muscle-only "
            "(Da Cruz 2012 PMID:22560226) and global (Varghese 2020 PMID:32414179) PGC-1a failed survival "
            "(male modifier Eschbach 2013 PMID:23669350; BMD-001S PMID:41596266; GSE100188 miR-23a q=0.094 "
            "PMID:29618798). Terminated ARGX-119 (NCT06441682), Amplo AAV-DOK7 (Miyoshi 2017 PMID:28490573; "
            "MN death continues), and trans CMS10 risk in Hop 2026 DOK7 (OR=7.15, FDR=0.133, PMID:41917433, "
            "gnomAD outlier_mis/outlier_syn flags) hold peripheral NMJ axes off-portfolio."
        ),
        "portfolio_and_gate_consequence": (
            "Supersedes UPD-2026-12-03-05 SYT7 90-bp wording prospectively with 0 historical archive diffs, "
            "locks 8 net-new PMIDs plus NCT01999803 (278 CT.gov / 303 total studies), and holds SYT7, LGI1, "
            "SPRED1/miR-126, PPARGC1A, and DOK7/COLQ off-portfolio."
        ),
        "primary_sources": (
            "NCT01999803;NCT06441682;PMID:22560226;PMID:23669350;PMID:28490573;PMID:29618798;"
            "PMID:32414179;PMID:35197628;PMID:38087504;PMID:38194969;PMID:39548852;PMID:40601686;"
            "PMID:41044342;PMID:41596266;PMID:41917433;PMID:42234776;PMID:42789089"
        ),
        "verification_anchor": "RUN-P4-041",
    },
]
