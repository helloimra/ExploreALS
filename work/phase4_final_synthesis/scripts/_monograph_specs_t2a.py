"""ExploreALS Translational Monographs — Part 2: EALS-001 (UNC13A), EALS-002 (STMN2), and EALS-007 (IL1RL1)."""
from __future__ import annotations

MONOGRAPH_SPECS_T2A: dict[str, dict] = {
    "C001": {
        "subtitle": "Promoted Intrathecal Steric SSO (Window #2) Blocking UNC13A Intron 20–21 Cryptic Exon Inclusion",
        "ident": [
            ("Gene / HGNC", "UNC13A (HGNC:23150)"), ("MANE", "ENST00000519716 (-)"), ("UniProt", "Q9UPW8 (1,703 aa)"),
            ("ALS GWAS", "rs12608932 · rs12973192"), ("Promoted SSO", "Window #2 chr19:17642537-17642554(-)"),
            ("IDG TDL · Modality", "Tchem (Non-Sel C1) / Pre-mRNA SSO · IT 2'-MOE"),
        ],
        "grades": [
            ("Human GWAS & Postmortem", "van Rheenen GWAS P=3.0e-25 (PMID:34873335; OT 6-study p=4.04e-25); Spillman C9-FTD 6/10 (PMID:42789089)"),
            ("Splicing & Synaptic Rescue", "Brown CE dPSI=+0.463 & Intron-31 IR +0.354; Keuss 2026 Nature PMID:43015463"),
            ("GENCODE v46 Scan Prior", "Lead Window #2 Caution (zero <=50-nt splice-site 1-mm or bulge hits; 4 non-constrained <=25-nt 2-mm hits, DNA AVI=23.1)"),
        ],
        "verdict_box": {
            "exec_bluf": "UNC13A is the strongest genetically anchored TDP-43 cryptic-splicing target in ALS (GWAS P=3.0e-25), with direct human neuronal synaptic rescue (PMID:43015463). Because standalone ASOs are already in Phase 1/2 (LY4256984, TRCN-1023) and Ionis patents overlap reference lead Window #2, EALS-001 pairs Window #2 and clean 19-mer backup Window #4 with NDEV engagement assays and genotype-stratified multiplex testing.",
            "pass_short": [
                ("Standalone GLP Tox & NHP EC80", "Complete ICH M3(R2) GLP intrathecal toxicology on lead Window #2 (or FTO-cleared backup Window #4) and verify NHP cervical (C3-C5) and BA4 cortical splice rescue at <=3 mg/strand without 178-bp upstream 3'SS shunting."),
                ("Three-Layer Phase 1b PK/TE/PD", "Pair strand-specific CSF PK with pre-amplified L1CAM+/ATP1A3+ NDEV dPCR, exploratory synaptic secretome (NPTX2/VGF/SNAP25), and >=16-24 wk CSF pNfH/NfL PD."),
                ("Genotype-Stratified Multiplex Dosing", "Run factorial 2-plex versus 3-plex testing across rs12973192/rs12608932 genotypes at 6-9 mg total dose (<=3 mg/strand), achieving >=65% rescue without endosomal saturation or DRG toxicity."),
            ],
            "kill_short": [
                ("Uptake or Endosomal Saturation", "Competitive scavenger-receptor uptake or late-endosomal escape loss >30% versus 1-plex."),
                ("Upstream Shunting or Sub-Efficacy", "Shunting to the upstream 178-bp cryptic 3'SS (chr19:17642591) or inadequate cervical/BA4 parenchymal rescue."),
                ("Neurotoxicity or Synaptic Non-Recovery", "Acute human neuron Ca2+-oscillation/DRG toxicity or failure to restore Munc13-1 synaptic vesicle priming."),
            ],
            "pass_gate": (
                "- Preclinical Toxicology & NHP Biodistribution: Single-agent UNC13A Window #2 completes dedicated single-agent ICH M3(R2) GLP intrathecal toxicology (standalone qualification independent of LY4256984/TRCN-1023) and establishes NHP cervical (C3–C5 phrenic) & BA4 Betz parenchymal splice-rescue EC80 curves (verifying <=3 mg lumbar-to-BA4 rostral delivery and absence of 178-bp upstream cryptic 3'SS shunting at chr19:17642591, PMID:35197626).\n"
                "- Three-Layer Phase 1b PK/TE/PD: Strand-specific CSF PK, L1CAM+/ATP1A3+ NDEV pre-amplified dPCR/Nanopore with ISEV EV controls (PMID:38158550) + exploratory CSF synaptic secretome (NPTX2 classified strictly as exploratory per PMC12682945 / PMID:40781905 alongside VGF/SNAP25), and >=16–24 wk post-loading CSF pNfH/NfL PD accounting for ANQUR 3 mg vs 10 mg dissociation ahead of pivotal CONQUR.\n"
                "- Genotype-Stratified Combination Dosing: Factorial, genotype-stratified randomization compares 2-plex versus 3-plex across rs12973192/rs12608932 genotypes, reinforced by mouse spinal-MN TDP-43 KO Unc13a-only insufficiency (10.64898/2026.09.11.751082, preprint). Targeting 6–9 mg total intrathecal ASO dose at <=3 mg/strand (classifying unvalidated 24–48 mg 3-plex loads as a hazard) must rescue all junctions >=65% without saturating <1–2% endosomal escape or triggering Ca2+/Mg2+-chelation, TLR9, or DRG toxicity; common 5'-donor chr19:17642405-17642423(-) and +/-1-2 nt shifts all fail off-target screening on exact 0-mismatch NOX3 and exonic DNAL1 matches."
            ),
            "kill_gate": (
                "- Uptake or Endosomal Saturation: Competitive scavenger-receptor uptake or productive late-endosomal escape loss >30% vs. 1-plex.\n"
                "- Upstream Splice Shunting or Sub-Efficacy: Shunting to the upstream 178-bp cryptic 3'SS (chr19:17642591) or inadequate cervical/BA4 parenchymal splice rescue.\n"
                "- Neuronal Toxicity or Synaptic Non-Recovery: Acute human neuron Ca2+-oscillation/DRG neurotoxicity or failure to restore Munc13-1 synaptic vesicle priming."
            ),
        },
        "related": ["C006", "C002", "DN-01", "DN-04"],
        "causal": {
            "callout_kind": "CAUTION",
            "nodes": [
                ("TDP-43 Loss + Risk Alleles C/G", "CE-internal rs12973192-G & intronic (+534 bp) rs12608932-C potentiate susceptibility (severe TDP-43 loss still mis-splices A/A, PMID:35197628)"),
                ("Intron 20–21 Cryptic Exon (128/178 bp)", "chr19:17642414-17642541(-) (plus 178-bp upstream 3'SS at 17642591, PMID:35197626) triggers frameshift NMD"),
                ("Presynaptic Vesicle Priming Failure", "Munc13-1 loss impairs presynaptic vesicle priming; Keuss 2026 Fig. 4d used engineered VGlut1 glutamate release in autaptic spinal iMNs (not cholinergic NMJ transmission)"),
                ("Lead Steric SSO (Window #2)", "chr19:17642537-17642554(-) masks 128-bp cryptic 3'SS; genotype-stratified multiplex"),
            ],
            "trap_title": "ASSAY, INTRON-31 RNA RATIO & GENOTYPE CAUTION: Read-Length Bias, Conditional ~58–62% Ratio & A/A Susceptibility",
            "trap_short": "In ALS-TDP motor cortex, 125-bp HiSeq detects UNC13A cryptic exons more often than 100-bp NovaSeq (29/94 vs. 11/107, OR=3.89, 3.00x ratio, p=3.38e-4; confounded with sequencing platform). Intron-31 retention yields a modeled ~58.3-61.6% of control-baseline RNA under Intron-20-only rescue, and Keuss 2026 rescued evoked transmission without restoring active synapse number or synapse density.",
            "trap_desc": "In NYGC ALS-TDP motor cortex (Brown 2022 Suppl. Data 6, GSE153960; library-level counts), 125-bp HiSeq detects UNC13A cryptic exons more frequently than 100-bp NovaSeq (29/94 or 30.9% vs. 11/107 or 10.3%, OR=3.89, exact 95% CI 1.73-9.22, detection ratio 3.00x, p=3.38e-4). Cervical cord shows a similar split (OR=4.64, 11/43 vs. 6/87, p=0.00498), whereas lumbar cord does not (OR=0.38, 2/36 vs. 12/89, p=0.347); because sequencing platform and read length are confounded here, this comparison cannot estimate a paired false-negative rate. Under severe TDP-43 knockdown, local Intron-31 MAJIQ percent spliced in (PSI) shifts (dPSI=+0.354, MAJIQ 'FDR'=1.82e-15; canonical Exon 31-32 drops from 0.791 to 0.461 as intron retention rises from 0.097 to 0.444). Dividing those local ratios assuming independent local splice variations (LSVs) yields a conditional Intron-20-only mRNA scenario near 46.1-55.6% raw PSI (~58.3-61.6% of control baseline; modeled scenario, not a measured protein ceiling). Keuss et al. 2026 (PMID:43015463) rescued evoked synaptic transmission in cortical and VGlut1-transduced autaptic spinal motor neurons without restoring active synapse number (Extended Data Fig. 11a) or dendritic synapse density (Extended Data Figs. 7c,d and 11b). Its cited >30% Munc13-1 recovery threshold comes from earlier mouse neuronal cultures (Zarebidaki 2020 PMID:33139401; Asadollahi 2025 PMID:41125872; cf. ~25% STMN2 in Baughn 2023 PMID:36927019; human clinical threshold unmeasured). rs12608932 A/A homozygotes (~43% of non-Finnish Europeans) inform trial stratification rather than exclusion.",
        },
        "ev_matrix": {
            "tracks": [
                {"kind": "dpsi", "tone": "disease_gain", "lbl": "Brown i3Neuron Intron-20 CE junction (PMID:35197628)", "val": 0.463, "stat": "dPSI = +0.463", "p": "MAJIQ 'FDR'=2.31e-19", "tag": "MEASURED"},
                {"kind": "dpsi", "tone": "disease_gain", "lbl": "Brown i3Neuron Intron-31 retention (PSI 0.097 to 0.444, PMID:35197628)", "val": 0.354, "stat": "dPSI = +0.354", "p": "MAJIQ 'FDR'=1.82e-15", "tag": "MEASURED"},
                {"kind": "log2fc", "tone": "disease_loss", "lbl": "Brown i3Neuron Ribo-seq UNC13A (PMID:35197628)", "val": -0.781, "stat": "-0.781 log2FC", "p": "adj. p=0.0296", "tag": "MEASURED"},
                {"kind": "log2fc", "tone": "disease_loss", "lbl": "NYGC Lumbar Cord GC+cell OLS (n=92, GSE153960)", "val": -0.355, "ci": [-0.554, -0.157], "stat": "-0.355 log2FC", "p": "p=7.38e-4", "tag": "MEASURED"},
                {"kind": "log2fc", "tone": "disease_loss", "lbl": "Spillman C9-FTD Synaptosome DIA (n=20, PMID:42789089)", "val": -0.250, "stat": "-0.250 log2FC", "p": "p=0.0502", "tag": "MEASURED"},
            ],
            "callouts": [
                {"lbl": "Keuss 2026 human synaptic rescue (mouse-culture >30% threshold cited)", "stat": "Human rescue (~30% / >50% tested)", "p": "Mouse ref: PMID:33139401", "tag": "MEASURED"},
                {"lbl": "Conditional Intron-20-only RNA ratio calc (severe KD, LSV indep.)", "stat": "46.1–55.6% (~58.3–61.6% ctrl)", "p": "Local LSV ratios", "tag": "MODEL_PRIOR"},
                {"lbl": "Spillman C9-FTD CE junction detection (n=20, PMID:42789089)", "stat": "6/10 vs 0/10 Ctrl", "p": "p=0.0108", "tag": "MEASURED"},
                {"lbl": "NYGC ALS-TDP Motor Cortex 125bp HiSeq vs 100bp NovaSeq (n=201)", "stat": "OR = 3.89 (CI 1.73-9.22; 3.00x)", "p": "p=3.38e-4", "tag": "MEASURED"},
                {"lbl": "AlphaGenome rs12973192 DLPFC DNA-variant splice quantile", "stat": "q = 0.989 (AVI=8.90)", "p": "GWAS sQTL", "tag": "MODEL_PRIOR"},
            ],
        },
        "sig_fig": {
            "kind": "locus_sso",
            "title": "GRCh38 UNC13A Intron 20–21 Cryptic Exon, GWAS Risk SNPs & SSO Walk (chr19, -)",
            "caption": "1-based GRCh38 locus map centered on starred Lead Window #2 at chr19:17642537-17642554(-) (CpG=0; zero <=1-mm/wobble/bulge reference hybridization, Caution on 25bp-SS 2mm=4, 107 bp upstream of rs12973192) and Pass-Clean 19-mer backup Window #4 at chr19:17642553-17642571(-) (0 hits across all tiers, CpG=1 requiring 5mC). Fourteen kilobases downstream at chr19:17628338-17629239, calculating local-LSV RNA ratios for TDP-43 Intron-31 retention (dPSI=+0.354) yields a conditional [MODEL_PRIOR] 46.1–55.6% raw (~58.3–61.6% control-normalized) Intron-20-only mRNA scenario under severe TDP-43 KD, compared with Keuss 2026's human synaptic rescue and its cited earlier mouse-culture >30% protein threshold (human minimum unmeasured).",
            "strand": "-", "chrom": "chr19", "win_lo": 17641350, "win_hi": 17643000,
            "zoom_lo": 17642400, "zoom_hi": 17642610,
            "iv_notes": {
                "2": "Lead: CpG=0, 128-bp 3'SS (25bp-SS 2mm=4)",
                "4": "Clean 19-mer Backup: 0 hits (CpG=1, 5mC req.)",
                "1": "Alt: 50bp-SS 1-mm=1, spliced 1-mm=1",
                "3": "Alt: spliced 1-mm=1 (CLOCK 3'UTR inert)",
            },
            "exons": [
                {"lbl": "Exon 21", "lo": 17641393, "hi": 17641556, "kind": "canon"},
                {"lbl": "Cryptic Exon (128bp PTC)", "lo": 17642414, "hi": 17642541, "kind": "ce"},
                {"lbl": "Exon 20", "lo": 17642845, "hi": 17642960, "kind": "canon"},
            ],
            "snps": [
                {"lbl": "rs12608932 (GWAS)", "pos": 17641880},
                {"lbl": "rs12973192 (CE)", "pos": 17642430},
                {"lbl": "178bp Alt 3'SS", "pos": 17642591},
            ],
        },
        "safety": [
            ("Restoration on Constrained Gene", "MITIGATED", "gnomAD v4.1.1 MANE pLI = 1.000, LOEUF = 0.344 (61/219.7 LoF; biallelic LoF causes fatal synaptic encephalopathy PMID:27648472; SSO restores WT)"),
            ("Dividing-Line Context (DepMap)", "GATE", "Mean Chronos = -0.043 in dividing cancer lines (which lack synapses; canonical splicing preservation mandatory)"),
            ("CNS Specificity & IT Delivery", "LOW", "Strictly neuronal presynaptic expression; IT 2'-MOE restricts exposure to CNS"),
            ("GENCODE v46 Reference Hybridization", "GATE", "CAUTION on Window #2 under the zero-hit <=25-bp 2-mismatch rule (spliced mRNA 0 exact/1-mm/wobble, 50bp-SS 1mm=0, bulge=0, 0 PC 18-mer hits; 25bp-SS 2mm=4); empirical PS protein-binding, TLR9, DRG & 178-bp upstream 3'SS checks required"),
            ("Polymorphism Masking (gnomAD v4)", "LOW", "Window #2 starts 107 bp upstream of rs12973192 (106 intervening bases), ensuring genotype-agnostic binding"),
        ],
        "safety_meta": {
            "status": "Partial · Off-Target & 3'SS Gate",
            "tone": "gate",
            "bluf": "UNC13A is highly constrained (pLI 1.000; biallelic LoF is lethal), making preservation of canonical splicing mandatory. Lead Window #2 sits 107 bp upstream of rs12973192 for genotype-agnostic binding and clears 1-mm screens, requiring empirical 178-bp upstream 3'SS, TLR9, and DRG checks.",
        },
        "struct_note": "Munc13-1 (Q9UPW8) MUN domain catalyzes SNARE syntaxin-1 opening; pairs with C006 (excitability) and C002 (axonal outgrowth) via genotype-stratified multiplex testing across rs12973192/rs12608932 genotypes.",
        "sections": [
            {
                "key": "target",
                "num": "01",
                "pillar": "Right Target",
                "title": "Disease Mechanism & Human Genetics",
                "status": "Strong",
                "tone": "strong",
                "bluf": "UNC13A is the strongest genetically anchored TDP-43 cryptic-splicing target in ALS, with causal GWAS risk alleles and direct human neuronal synaptic rescue.",
                "metrics": [
                    ["ALS GWAS Signal", "rs12608932-C P=3.0e-25 (Open Targets 4.04e-25)"],
                    ["Human Constraint", "gnomAD v4.1.1 LOEUF 0.344 (pLI 1.000)"],
                    ["Human Synaptic Rescue", "CRISPR ~75% / 2'-MOE ASO 30-50% (>50% M18-17)"],
                    ["Key Boundary", "Mouse >30% threshold uncalibrated in humans"],
                ],
                "bullets": [
                    ("GWAS Risk & A/A Susceptibility", "Risk alleles rs12608932-C (PMID:34873335) and exon-internal rs12973192-G weaken TDP-43 repression and drive Intron 20-21 cryptic splicing with NMD loss of presynaptic Munc13-1. Severe nuclear TDP-43 loss still triggers cryptic inclusion in A/A homozygotes (~43% of non-Finnish Europeans), supporting stratification rather than exclusion (PMID:35197628; PMID:35197626)."),
                    ("Human Neuronal Synaptic Rescue & Structural Ceiling", "In TDP-43-depleted (HaloTDP) cortical iNeurons and VGlut1-transduced autaptic spinal motor neurons (engineered glutamate readout, not cholinergic muscle transmission), CRISPR or 2'-O-MOE ASOs restored Munc13-1 protein, evoked currents, and network synchrony (PMID:43015463). Postsynaptic amplitude, active synapse number (Extended Data Fig. 11a), and dendritic synapse density (Extended Data Figs. 7c,d and 11b) remained unrescued."),
                    ("Independent Splicing & Calibration Boundary", "Intron-20 rescue operates independently of STMN2 polyadenylation (EALS-002), KCNQ2 Exon-5 skipping (EALS-006), and downstream UNC13A Intron-31 retention. The >30% Munc13-1 protein recovery threshold cited for synaptic rescue comes from earlier mouse culture work rather than a human motor-neuron dose-titration curve."),
                ],
                "audit_notes": [
                    ("Gene Identifiers & Population Frequencies", "UNC13A (ENSG00000130477) carries gnomAD v4.1.1 MANE LOEUF = 0.344 (61/219.7 LoF). In European ALS cohorts, rs12608932 A/A homozygotes represent ~35-38% of patients versus ~43% in gnomAD v4 non-Finnish Europeans. GWAS replication spans van Rheenen et al. 2021 (PMID:34873335, P=3.0e-25) and Open Targets 6-study catalog p=4.04e-25."),
                    ("Keuss 2026 Experimental Breakdown, REST Repression & Mouse Thresholds", "Keuss et al. 2026 (Nature, PMID:43015463, DOI:10.1038/s41586-026-11256-2) tested HaloTDP cortical iNeurons (rs12608932 A/A, rs12973192 C/C) and iPSC-derived spinal motor neurons (iMNs; single healthy heterozygous line GM25256, 3 differentiations). CRISPR deletion reached ~75% protein recovery, while 18- and 21-nt 2'-O-MOE ASOs restored splicing to >90% (Fig. 3b,e) and protein to 30-50% (>50% with ASO M18-17, Fig. 3c,f). Discrete cortical clones tested ~30% and >50% recovery (Fig. 4a-b). In Fig. 4d, autaptic spinal iMNs were transduced with VGlut1-GFP 1 week before recording to enable glutamatergic evoked excitatory postsynaptic currents (eEPSCs), since cholinergic iMNs lack postsynaptic nicotinic receptors (34, 30, and 25 neurons across 3 differentiations). Across all 3 differentiations, mean evoked current with ASO M21-6 exceeded knockdown (44%, 101%, and 110% of control). Separately, Fig. 4e measured optical iGluSnFR3 single-synapse release probability in conventional cortical iNeurons, where improvement narrowly missed significance (p=0.052) and authors reported no recovery of active synapse number (Extended Data Fig. 11a) or dendritic synapse density (Extended Data Figs. 7c,d and 11b). Even in late day-in-vitro (DIV) 33 cortical TDP-43 knockdown, 0.5 uM ASO M18-17 began at DIV14 (19 days before HaloPROTAC depletion). In spinal iMNs, 2-4 uM ASO M21-6 was co-administered with TRTDP43 gapmer at DIV45 (3 weekly doses), leaving post-deficit rescue in sporadic ALS motor neurons and cholinergic nerve-to-muscle transmission untested. Separately, Watanabe et al. 2025 (EMBO J, PMID:40707625) showed FUS/MATR3/hnRNPA1 loss can repress UNC13A transcription via REST independently of TDP-43 cryptic splicing, delimiting splice-SSO scope. The cited >30% Munc13-1 recovery threshold originates from mouse neuronal cultures (Zarebidaki et al. 2020 PMID:33139401; Asadollahi et al. 2025 PMID:41125872; compare ~25% STMN2 regeneration in Baughn et al. 2023 PMID:36927019)."),
                    ("Conditional Intron-31 Local-LSV Ratio Calculation", "In Brown et al. 2022 MAJIQ data (PMID:35197628), Intron-31 retention rises from PSI 0.097 to 0.444 (dPSI=+0.3543, source MAJIQ 'FDR'=1.82e-15), while Exon 31-32 canonical splicing drops from 0.791 to 0.461. Dividing local junction ratios (canonical 0.461 / 0.791 = 58.3% and non-retained 0.556 / 0.903 = 61.6%) assuming independent local splice variations (LSVs) yields a conditional 46.1-55.6% raw PSI (~58.3-61.6% of control baseline) Intron-20-only mRNA scenario under severe CRISPRi TDP-43 knockdown rather than a measured protein ceiling [MODEL_PRIOR]."),
                ],
            },
            {
                "key": "tissue",
                "num": "02",
                "pillar": "Right Tissue & Exposure",
                "title": "Human CNS Pathology, Proteomics & Biofluid PD",
                "status": "Partial · Assay Sensitivity Gap",
                "tone": "partial",
                "bluf": "Postmortem spinal RNA and cortical synaptosome proteomics confirm Munc13-1 loss, but short-read sequencing bias and ultra-low CSF EV transcript copy numbers constrain clinical target-engagement assays.",
                "metrics": [
                    ["NYGC Lumbar RNA", "-0.355 log2FC (p=7.38e-4, GC+cell adj.)"],
                    ["Postmortem Proteomics", "C9-FTD -0.250 (p=0.0502) · FTLD-C -0.302"],
                    ["Motor Cortex Platform Bias", "HiSeq vs NovaSeq OR 3.89 (3.00x; CI 1.73-9.22)"],
                    ["CSF Biomarker Plan", "Pre-amp NDEV dPCR + NPTX2/VGF/SNAP25"],
                ],
                "bullets": [
                    ("Postmortem RNA & Synaptosome Protein Depletion", "NYGC lumbar mRNA (-0.355 log2FC, p=7.38e-4) and cortical DIA proteomics confirm Munc13-1 loss (PMID:42789089; PMID:40713859), though normalizing to 8 presynaptic marker proteins attenuates Spillman 2026 UNC13A (-0.077 log2FC, p=0.649; raw-pivot -0.205, p=0.198; SYP-only -0.347). In ALS-TDP motor cortex, 125-bp HiSeq detects the cryptic exon more often than 100-bp NovaSeq (OR=3.89, 3.00x ratio, p=3.38e-4; lumbar OR=0.38)."),
                    ("Nuclear Pre-NMD Retention vs. Cytoplasmic Decay", "Consistent with cytosolic NMD clearance of an internal cryptic exon, TDP-43-low L2/3 cortical nuclei show flat nuclear UNC13A RNA (+0.014, p=0.843; PMID:41803120), whereas TDP-43-depleted i3Neuron somata and neurites show steep collapse (PMID:40737092)."),
                    ("Three-Layer Phase 1b Biomarker Strategy", "Unfractionated CSF EVs sit in the Poisson-limited ddPCR regime, and bulk RT-qPCR misses cryptic UNC13A (1.11x, p=0.874; PMID:41121980). Phase 1b therefore pairs NHP-bridged CSF PK with pre-amplified L1CAM+/ATP1A3+ NDEV dPCR, exploratory CSF synaptic markers (NPTX2/VGF/SNAP25), and >=16-24 week pNfH/NfL PD anchored to FUSION (NCT04768972) and ANQUR (NCT05633459)."),
                ],
                "tables": [
                    {
                        "caption": "Human Tissue, Compartment & Biofluid Concordance",
                        "cols": ["Cohort / Assay", "Compartment", "Effect & Significance", "Interpretation / Caveat"],
                        "rows": [
                            ["NYGC Cord (GSE153960)", "Lumbar bulk RNA (GC+cell)", "-0.355 log2FC (p=7.38e-4)", "95% CI -0.554 to -0.157; lumbar HiSeq vs NovaSeq CE OR 0.38 (p=0.347)"],
                            ["NYGC Motor Cortex (Brown Suppl. Data 6)", "ALS-TDP Motor Cortex CE detection", "OR 3.89 (3.00x, p=3.38e-4)", "125-bp HiSeq 29/94 vs 100-bp NovaSeq 11/107 (CI 1.73-9.22; library-level, platform confounded; cervical OR 4.64)"],
                            ["Spillman 2026 (PMID:42789089)", "C9-FTD synaptosome DIA (n=20)", "-0.250 log2FC (p=0.0502)", "1/10 FTD-MND; CE detected in 6/10 vs 0/10 Ctrl"],
                            ["Miedema 2025 (PMID:40713859)", "FTLD-TDP-C temporal DIA", "-0.302 log2FC (p=4.20e-5)", "Independent human cortical protein replication"],
                            ["Ruf 2026 (PMID:41803120)", "TDP-43-low L2/3 nuclei (n=8)", "+0.014 (paired p=0.843)", "Pre-NMD nuclear retention; pooled +0.162 is layer shift"],
                            ["Dargan 2025 (GSE299341)", "i3Neuron Soma / Neurite", "Soma -0.382 / Neurite -0.734", "Post-export cytoplasmic & axonal NMD decay"],
                            ["Koide 2026 (PMID:41121980)", "CSF/tissue RT-qPCR", "UNC13A 1.11x (p=0.874)", "Probe ceiling vs STMN2 42.04x (p=0.00433)"],
                        ],
                    }
                ],
                "audit_notes": [
                    ("Compartment Kinetics, SH-SY5Y NMD & Proteomics Details", "NYGC lumbar cord 95% CI is -0.554 to -0.157 (GSE153960). Spillman et al. 2026 uses PXD083082. Ruf et al. 2026 spans n=8 QC-passing paired LINC00507+ donors (exact sign-flip p=0.836). Across the Ruf 2026 FANS_1..FANS_12 paired-sort stratum (n=8 donors >=50 nuclei/arm), pooled M1 excitatory nuclei elevate UNC13A (+0.2014, p=0.0106, 7/8 up) and SYT7 (+0.2146, p=0.0127, 7/8 up), consistent with pre-NMD nuclear retention or transcriptional compensation. Dargan et al. 2025 (PMID:40737092; WT neurite proteomics PXD054548) shows Soma p=0.00168 and Neurite p=0.00100. In SH-SY5Y cells (ArrayExpress E-MTAB-15653), NMD inhibition (SMG1-11j) stabilizes cytosolic UNC13A PTC transcripts (difference-in-differences +1.485), confirming NMD clearance rather than protein rescue."),
                    ("NDEV Calibration, L1CAM Boundary, NPTX2 Heterogeneity, ANQUR Dissociation & HDGFL2 Attribution", "Unfractionated lumbar CSF EVs sit at Cq>35 and <3-10 copies/mL, clearing LoD>=95% in 12/120 and LoQ CV<=20% in 4/120 Poisson dPCR scenarios; pre-RT capture (>=5-10 mL) with ISEV EV controls (PMID:38158550) or bespoke PRM-MS is required. Biofluid L1CAM studies conflict on extracellular-vesicle (EV) association: Norman 2021 (PMID:34092791) and Kadam 2025 (PMID:40210837) find most CSF and plasma L1CAM is free/non-vesicular, whereas Nogueras-Ortiz 2024 (PMID:38868956) reports single-EV validation in blood. Phase 1b dual-marker CSF NDEV assays must therefore document vesicle enrichment, free-protein clearance, target copy numbers, failed-assay counts, and orthogonal neuronal confirmation before interpreting a negative sample as lack of target engagement. Albumin-adjusted CSF MS NPTX2 varies across cohorts (Dellar p=0.00747 vs. Trautwig DIA p=0.0758, TMT p=0.364, and Hobin 2026 ANCOVA p=0.27, PMID:42404435). In Trautwig CSF, albumin anti-correlates with NPTX2 in controls (r=-0.731, p=3.09e-13) while tracking C1q (r=+0.409), reflecting both BCSFB permeability and DIA-MS compositional closure; neither sALS (+ALB interaction p=0.941) nor C9orf72 (+ALB interaction p=0.373) differs from controls in slope (Tilahun 2026 PMID:43119956 found no added prognostic value for CSF NPTX2). QRL-201 ANQUR CSF pNfH showed inverse dose dissociation at Day 197 (-46% at 3 mg vs ~5% at 10 mg). In the 3 mg OLE across 52 MAD and 41 OLE participants, plasma NfL fell -18% vs baseline and -31% vs placebo at Day 337 (p=0.069, n=6, former 3 mg) and -36% vs baseline at Day 421 (p=0.01, n=5, former 10 mg), with unisolated carryover ahead of CONQUR. Antemortem CSF cryptic HDGFL2 anchors on Irwin et al. 2024 (Nature Medicine, PMID:38278991), distinct from Citrano/Petrucelli 2026 autopsy frontal-cortex LP087 (Cell Rep Med, PMID:42854693; positive in FTLD-TDP/FTLD-MND, pure-MND frontal adj. p=0.114 and AUC=0.591, CSF tested by spike-in only). For cryptic circular RNA PD tracking, Dattilo 2026 (DOI:10.64898/2026.09.17.752342, preprint; Trace Neuroscience COI) reports 0.99 AUC for a 4-marker postmortem FTD frontal-cortex TaqMan panel (0 ALS spinal cords, 0 antemortem CSF). In that preprint, cryptic circular UNC13A (c-circUNC13A) shows slow washout (80% retained 24 h after TDP-43 rescue vs. 40% for linear cryptic exon, though UNC13A ASOs cut c-circUNC13A up to 80%), defining a kinetic PD bound for NCT07674667."),
                    ("Ulefnersen FUSION Phase 3 PD Benchmark, Yadav Spinal Atlas, Native Peptidomics & Cryptic-TE Iso-Seq Null", "In Phase 3 FUSION (NCT04768972, Part 1 ITT N=73, Dec 2026 congress readout DOI:10.1080/21678421.2026.2732361; prior EAP PMID:40414239, PMID:40414240, PMID:40849137), Q12W intrathecal ulefnersen cut Day-505 serum NfL by 50% (p<0.0001) with composite HR=0.28 (p=0.0022; CT.gov results unposted as of Dec 2026). Paired with tofersen VALOR (NCT02623699, PMID:36129998), FUSION reinforces >=16-24 week post-loading NfL gating for intrathecal ASOs across EALS-001, EALS-002, and EALS-006. Separately, adult spinal atlas Yadav 2023 (PMID:36731429, GSE190442, 1,331 motor neurons) anchors healthy lineage specificity, although pooled MNs carry 30.96% microglial AIF1 soup (CD74 58.83, HLA-DRA 35.59 vs CHAT 6.17 CPM). Barretto preprint GSE330130 lumbar multiomes share ALS donors SD004/16 (Edinburgh) and NEUDM397JGD (NYGC) under bank and ~3x median PMI confounding (Fisher p=0.0045, 0 FDR regulons), and GSE315972/GSE310723 PacBio Iso-Seq yields 0/4 control-clean cross-cohort cryptic-TE exons. For fluid comparators, raw pre-TIC PXD062419 native CSF peptidomics (PMID:40681694) refutes within-ALS C3 vs NEFL (97.87% ex-vivo C3f) and leaves deduplicated axonal cleavage unproven (n=16 bonds, 0/6 passing BH-FDR < 0.05), while METABALS confirms NfL dominance (AUC=0.86, PMID:42207242)."),
                ],
            },
            {
                "key": "modality",
                "num": "04",
                "pillar": "Right Modality & Exposure",
                "title": "Pharmacology, Clinical Landscape & Patent FTO",
                "status": "Partial · Active FTO Overlap",
                "tone": "gate",
                "bluf": "As of Dec 2026, two intrathecal UNC13A ASOs are in Phase 1/2 trials, and Ionis US20240301415A1 Compound 1616106 (SEQ ID NO: 86) matches promoted Lead Window #2.",
                "metrics": [
                    ["Clinical ASOs", "LY4256984 (EXCEED) · TRCN-1023 (FUNCtion)"],
                    ["Headline FTO Flag", "Ionis SEQ ID 86 exact 18-mer match to Window #2"],
                    ["Lead / Backup", "Window #2 (CpG=0) · Pass-Clean 19-mer Window #4"],
                    ["Conservation / eCLIP", "phyloP +0.27 · Unexpressed in K562/HepG2"],
                ],
                "bullets": [
                    ("Crowded Clinical & Patent FTO Reality", "Lilly/QurAlis LY4256984 and Trace TRCN-1023 are active in Phase 1/2 ALS trials as of Dec 2026. Promoted Window #2 matches Ionis US20240301415A1 Compound 1616106 (SEQ ID NO: 86) base-for-base and sits inside Stanford WO2022216759A1 ASO-121, so Window #2 represents a reference-hybridization coordinate rather than unclaimed IP."),
                    ("Upstream, Dual-U7 & Oral U1 Splice-Glue Comparators", "Reversible intrathecal 2'-MOE ASOs avoid the irreversible AAV9 transduction and DRG immunogenicity liabilities of dual STMN2+UNC13A U7 snRNA platforms (PMID:41394711; PMID:41573891). First-generation oral U1 snRNP nGA/GU glues hit 0/8 flagship ALS loci including UNC13A (PMID:38554107), while upstream TDP-43 tools XL20, JRMS/INI-43, and Clip34 (PMID:42096556) remain unproven on human cryptic-exon rescue."),
                    ("Lead Window #2 & Pass-Clean Backup Window #4", "Window #2 (107 bp upstream of rs12973192) and Pass-Clean 19-mer Window #4 (0 off-target hits, CpG=1) are WT-neutral and CLIP-free. Both require empirical 1-nt microwalk suppression of both the 128-bp and upstream 178-bp cryptic 3'SS (chr19:17642591) plus Ca2+/TLR9/DRG screens; see Splice Windows table for full metrics."),
                ],
                "tables": [
                    {
                        "caption": "UNC13A Clinical, Preclinical & Patent Landscape (as of Dec 2026)",
                        "cols": ["Program / Patent", "Sponsor / Assignee", "Modality", "Stage / Registry", "Differentiation / FTO Flag"],
                        "rows": [
                            ["LY4256984 (QRL-204)", "Lilly / QurAlis", "IT steric ASO", "Ph1/2 EXCEED (NCT07100119 / NCT07571174 / NCT07571200)", "Active clinical basket + OLE maintenance"],
                            ["TRCN-1023", "Trace Neuroscience", "IT steric ASO", "Ph1/2 FUNCtion (NCT07674667, n=30) + LAUNCH ALS", "Recruiting clinical UNC13A ASO as of Dec 2026"],
                            ["Compound 1616106 (SEQ ID 86)", "Ionis", "2'-MOE ASO patent", "US20240301415A1", "Exact 18-mer match to Win #2 (38% CE / 84% canon in SH-SY5Y)"],
                            ["ASO-121 / ASO-132", "Stanford", "ASO patent", "WO2022216759A1 / CA3213590A1 Table 7B", "Contains Window #2 and Window #1 coordinates"],
                            ["UCL / Roche / Takeda", "Multiple", "ASO / CA-repeat patents", "WO2022122872A1 · WO2022018187A1 / US12084657B2 · WO2025186619A1 / US20250283083A1", "Dense 3'SS hotspot patent estate"],
                            ["Dual U7 snRNA (SURF-sg1/2)", "UCL/KCL · UCSD", "AAV / lentiviral U7", "WO2023237638A1 · PMID:41394711 · PMID:41573891", "Dual TwinFin lentiviral in SH-SY5Y; 0 in vivo dual AAV9 as of Dec 2026"],
                            ["Lithium (MAGNET)", "European consortium", "Oral repurposing", "NCT06008249 (N=88, Terminated)", "Interim futility in homozygous UNC13A ALS"],
                        ],
                    }
                ],
                "audit_notes": [
                    ("Additional Upstream Comparators, Oral U1 Ceiling & Postmortem ASO Monitoring", "Additional upstream comparators include preclinical AS-241, the SYF2 spliceosome ASO (PMID:36736291), VectorY AAV anti-TDP-43 VTx-002, and exploratory TDP-43 small molecules XL20 (PMID:42399370), JRMS/INI-43 (PMID:41549027), and Clip34 (PMID:42096556; requires endogenous UNC13A splicing competition counter-screening). For oral splicing modulators, first-generation U1 snRNP 5'SS nGA/GU glues (risdiplam 8R62, branaplam 8R63 PMID:38554107; Evrysdi 5 mg QD human plasma Cavg,u=23.63 nM vs 1.2-3.6 uM nominal cellular exposure) hit 0/8 flagship ALS loci including UNC13A (upstream Ex20 GAG/GUGAGG). VIBRANT-HD (NCT05111249, PMID:41491108) halted for p53/BBC3 neuropathy (PMID:40343270), and Lenkeit 2026 (PMID:42401536) maps small-molecule risdiplam/branaplam specificity while showing reprogramming required manipulating U1 snRNA. Postmortem BIIB078 DNA-gapmer spinal proteomics (PXD055796, PMID:40865525, n=34) showed 0/9,073 BH-FDR < 0.05 shifts, with nominal RNASET2 (+0.5082 log2FC) and DNASE2 (+0.3891 log2FC) defining an exploratory safety monitoring gate."),
                    ("Lead Window #2 & Backup Window #4 Coordinates & Conservation", "Window #2 sits at chr19:17642537-17642554(-) (modeled Tm ~64C, DNA-variant AVI=23.1, 107 bp upstream of rs12973192) and passed WT AlphaGenome safety and Kozareva core neuronal TDP-43 CLIP parity alongside Windows #1-#3. Pass-Clean 19-mer backup Window #4 sits at chr19:17642553-17642571(-) (0 off-target hits, Tm=62.64C, max AVI=23.1, CpG=1 requiring 5-MeC). Both target the canonical 3'SS hotspot (chr19:17642541) and require empirical suppression of the upstream 178-bp cryptic 3'SS (chr19:17642591, PMID:35197626). Expression-gated ENCODE eCLIP marks UNC13A unexpressed in K562/HepG2, while Window #2 retains positive 100-vertebrate conservation (mean phyloP=+0.27) despite the primate-specific cryptic exon."),
                ],
            },
            {
                "key": "patient",
                "num": "05",
                "pillar": "Right Patient",
                "title": "Genotype Stratification & Multiplex Trial Design",
                "status": "Strong · Stratified 2- vs 3-Plex",
                "tone": "strong",
                "bluf": "Factorial genotype-stratified randomization compares 2-plex (KCNQ2 + STMN2) versus 3-plex (+UNC13A) across both rs12973192/rs12608932 risk carriers and A/A homozygotes at <=3 mg/strand.",
                "metrics": [
                    ["Stratification SNPs", "rs12973192-G & rs12608932-C vs A/A"],
                    ["Target Multiplex Mass", "6-9 mg total (<=3 mg/strand Q8W-Q12W)"],
                    ["Window #2 CpG", "CpG = 0 (unmethylated backbone)"],
                    ["Stage 1 Gate", "Single-agent ICH M3(R2) GLP NHP IT tox"],
                ],
                "bullets": [
                    ("Genotype-Stratified Factorial Architecture", "Phase 2 enrolls both rs12973192-G / rs12608932-C risk carriers and A/A homozygotes to quantify marginal 3-plex benefit (+UNC13A EALS-001) over 2-plex KCNQ2 (EALS-006) + STMN2 (EALS-002). Prior co-targeting proposals include spherical nucleic acids spanning UNC13A, STMN2, and KCNQ2 (Chi et al. 2024, Les Turner ALS Symposium Poster 24)."),
                    ("Multiplex Mass Ceiling & Preclinical Qualification", "This regimen uses a hypothetical EC80 <=3 mg/strand ceiling (6 mg 2-plex to 9.0 mg 3-plex Q8W-Q12W, informed by sponsor-disclosed ANQUR 3 mg vs 10 mg pNfH dissociation, unposted as of Dec 2026). Progression requires dedicated single-agent ICH M3(R2) GLP NHP IT toxicology, C3-C5/BA4 splice EC80 curves, and <1-2% endosomal-escape competition curves."),
                ],
                "audit_notes": [
                    ("Clinical Intrathecal Mass Citations & Window #2 CpG", "Single-agent intrathecal benchmarks (nusinersen 12-50 mg, PMID:41634391; NfL erratum PMID:42026265; tofersen 100 mg, PMID:36129998) and shared divalent-cation/BA4 stoichiometry are summarized in the Shared Platform Priors drawer below; Window #2 carries CpG=0."),
                    ("Two-Axis IT PS-ASO CSF Sentinel & >=18-36-Month Neurophysiology Horizon", "Across N=34 non-overlapping adult SMA patients on 12 mg steric 2'-MOE nusinersen (Heidelberg Cebulla 2025 PMID:40085221 n=24, dropping to n=11 at 42 mo; Milan Faravelli 2023 PMID:37543540 n=10; Kessler 2020 PMID:31903607 Heidelberg overlap separated), Axis A non-blood CSF macrophage remodeling replicates VALOR tofersen (PMID:41850233). Essen Lu 2024 Cohort 2 (PMID:38750052, n=10) remained unaltered at 6 months, while pediatric ENDEAR (NCT02193074, stopped early for efficacy) and CHERISH (NCT02292537) anchor steric-SSO clinical benefit. Axis A is therefore not a steric-SSO kill-switch, whereas Axis B selective VALOR IGHM (11.66x, t_pred=+4.136, leverage 0.7215, p=1.45e-4) and JCHAIN (3.28x) track 3-year VALOR+OLE safety (Miller 2026 PMID:41661214, NCT03070119: 83/104 WBC>10, 60/68 baseline-normal high protein shift, 28/104 protein-increased TEAE, 9/104 serious neuro AEs). Because chemistry is confounded with 8.3x mass dose (100 vs 12 mg) and disease, Phase 1b requires prospective CSF IGHM/JCHAIN/WBC/protein monitoring, while post-arrest human MUNIX/MUNE kinetics (Ebersbach 2023 PMID:36894607; Wolff 2026 PMID:42235092; Vermeer 2026 PMID:42534524) calibrate pivotal horizons to >=18-36 months."),
                ],
                "platform_priors": "it_moe_multiplex",
            },
        ],
    },
    "C002": {
        "subtitle": "Promoted Intrathecal Steric SSO (Window #2) Masking Proximal STMN2 Exon-2a (+8..+25) to Suppress Cryptic 3'SS & Premature Polyadenylation",
        "ident": [
            ("Gene / HGNC", "STMN2 (HGNC:10577)"), ("MANE", "ENST00000220876 (+)"), ("UniProt", "Q93045 (SCG10, 179 aa)"),
            ("Clinical Benchmark", "QRL-201 CONQUR IND / NCT05633459 · BIIB147 HORIZON"), ("Promoted SSO", "Window #2 chr8:79616829-79616846(+)"),
            ("IDG TDL · Modality", "Tbio (Pivotal IND ASO) · Intrathecal 2'-MOE SSO"),
        ],
        "grades": [
            ("Human Pathology & CONQUR IND", "NYGC lumbar -0.771; QRL-201 ANQUR DRF (N=52) / OLE (N=41) + 16 Nov 2026 CONQUR IND (sponsor disclosure; CT.gov unposted as of Dec 2026)"),
            ("Ribo-seq, NMJ & Parallel Axons", "Ribo-seq -2.924; Matson 2026 TIRF/NMJ [PREPRINT]; Baughn 2023 PMID:36927019; Beccari 2025 PMID:40392845"),
            ("GENCODE v46 Scan Prior", "Lead Window #2 Caution (zero <=50-nt splice-site 1-mm or bulge hits; 2 non-constrained <=25-nt 2-mm hits, DNA AVI=20.86)"),
        ],
        "verdict_box": {
            "exec_bluf": "STMN2 undergoes penetrant TDP-43 cryptic Exon-2a polyadenylation across human ALS motor neurons, cutting microtubule dynamicity and axonal repair. With dual clinical ASOs already advancing (QRL-201 CONQUR IND cleared; BIIB147 HORIZON recruiting as of Dec 2026), EALS-002 focuses on clean backup Window #4 and rational multiplex pairing with SARM1 blockade.",
            "pass_short": [
                ("Axonal Additivity with SARM1 T-Lock", "Prove Bliss or Loewe additivity on axon outgrowth and NAD+ preservation combining STMN2 Window #2 with sub-IC80 SARM1 stabilization (EALS-030) in axotomized TDP-43-KD human iPSC-MNs."),
                ("Standalone GLP Tox & NHP EC80", "Complete ICH M3(R2) GLP intrathecal toxicology and confirm NHP cervical (C3-C5) and BA4 Betz splice EC80 bridging at <=3 mg/strand."),
                ("Three-Layer PK/TE/PD & Dose Ceiling", "Pair CSF PK with NDEV tSTMN2, lysis-controlled soluble SCG10, and >=16-24 wk CSF pNfH/NfL PD (multi-draw baselines), keeping total multiplex mass at 6-9 mg (<=3 mg/strand)."),
            ],
            "kill_short": [
                ("Redundant with SARM1 Blockade", "No additive functional benefit beyond allosteric SARM1 octamer stabilization alone."),
                ("Multiplex Uptake or Sub-Efficacy", ">30% competitive uptake or endosomal-escape loss, or inadequate cervical/BA4 rescue in 2-plex/3-plex co-delivery."),
                ("Neuronal or Autonomic Toxicity", "Acute human neuron Ca2+-oscillation, DRG, or peripheral autonomic neurotoxicity."),
            ],
            "pass_gate": (
                "- Combinatorial Axonal Additivity: Demonstrate Bliss or Loewe additivity or synergy on axon outgrowth and NAD+ preservation when combining STMN2 Window #2 SSO with sub-IC80 allosteric SARM1 octamer stabilization (S06) in axotomized TDP-43-KD human iPSC-MNs, testing 1.0x parallel Bliss protection against the illustrative ~2–7x MWC scenario [MODEL_PRIOR].\n"
                "- Preclinical Toxicology & NHP Biodistribution: Dedicated single-agent ICH M3(R2) GLP intrathecal toxicology & NHP cervical (C3–C5) / BA4 Betz splice EC80 bridging (checking <=3 mg lumbar-to-BA4 rostral delivery).\n"
                "- Three-Layer PK/TE/PD & Combination Dose Safety: Pair strand-specific CSF PK with L1CAM+/ATP1A3+ NDEV tSTMN2 dPCR/Nanopore, ultrasensitive soluble SCG10 target engagement, and >=16–24 wk post-loading CSF pNfH/NfL PD. Anchor biomarker gates to FUSION (NCT04768972) and ANQUR (NCT05633459) kinetics, barring premature Week 4–16 NfL futility stops and requiring multi-draw baselines because 40.2% of consecutive ALS serum NfL measurements fluctuate by more than 30% (PMID:43104715). Postmortem BIIB078 DNA-gapmer RNASET2/DNASE2 shifts (PXD055796, PMID:40865525) remain an exploratory, unproven safety monitoring gate for DNA-free 2'-MOE SSOs alongside factorial 6–9 mg (<=3 mg/strand) total intrathecal dose, dorsal root ganglion, calcium-oscillation, and cellular-uptake safety testing (classifying unvalidated 24–48 mg loads as a radiculotoxicity hazard)."
            ),
            "kill_gate": (
                "- Functional Redundancy with SARM1 Inhibition: Redundant functional ceiling with allosteric SARM1 stabilization alone.\n"
                "- Combination Uptake or Parenchymal Sub-Efficacy: >30% competitive uptake / endosomal-escape loss or inadequate cervical/BA4 parenchymal splice rescue in 2-plex/3-plex co-delivery.\n"
                "- Neuronal or Autonomic Toxicity: Acute human neuron Ca2+-oscillation, DRG, or autonomic neurotoxicity."
            ),
        },
        "related": ["S06", "C006", "C001"],
        "causal": {
            "callout_kind": "RATIONALE",
            "nodes": [
                ("Nuclear TDP-43 Depletion", "Derepresses Intron-1 cryptic 3'SS (chr8:79616822) & premature PAS (Klim 2019 PMID:30643292; Melamed 2019 PMID:30643298; Baughn 2023 PMID:36927019)"),
                ("Truncated Exon-2a mRNA (227 bp)", "Terminates transcription after Exon 1; ablates full-length SCG10 protein (Q93045)"),
                ("Microtubule Dynamicity & NMJ Loss", "STMN2 loss reduces plus-end dynamicity/catastrophe & impairs post-stress regeneration/NMJ resilience (10.64898/2026.11.07.764673, preprint; PMID:40392845; PMID:35767949)"),
                ("Lead SSO (Window #2) + SARM1 T-Lock", "chr8:79616829-79616846(+) (+8..+25 Exon-2a) restores SCG10 alongside non-redundant SARM1 T-lock"),
            ],
            "trap_title": "COMBINATORIAL & PD CAUTION: Parallel Stmn2/Sarm1 Genetics & ANQUR 10 mg-to-3 mg OLE (Ongoing as of Dec 2026)",
            "trap_short": "Stmn2 acts in parallel to Sarm1 in mice (PMID:35767949) alongside NMNAT2 transport roles (PMID:40392845). In QRL-201 ANQUR (sponsor disclosure, CT.gov results unposted as of Dec 2026), Day-197 CSF pNfH fell -46% at 3 mg versus ~5% at 10 mg, while 3 mg OLE plasma NfL rests on small completer counts (n=5-6) and distinct baseline vs. placebo comparators.",
            "trap_desc": "Krus et al. 2022 (PMID:35767949) showed Stmn2 acts in parallel to Sarm1 in mice, while Beccari et al. 2025 (PMID:40392845) added NMNAT2 transport and tubulin-independent roles. In QRL-201 ANQUR (N=69: 17 SAD + 52 MAD DRF; 41 entered the 3 mg OLE as of Dec 2026; CONQUR IND 16 Nov 2026; sponsor disclosure, CT.gov results unposted as of Dec 2026), Day-197 CSF pNfH fell -46% versus baseline at 3 mg versus ~5% at 10 mg. In the 3 mg OLE, the former 3 mg group showed -18% plasma NfL vs baseline (p<0.01) and -31% vs placebo (p=0.069) at Day 337 (n=6), while the former 10 mg group showed -36% vs baseline (p=0.01) at Day 421 (n=5). Small visit-specific completers and unisolated carryover/washout preclude causal dose attribution, and overall dropout cannot be calculated from MAD (52) and OLE (41) totals alone.",
        },
        "ev_matrix": {
            "tracks": [
                {"kind": "log2fc", "tone": "disease_loss", "lbl": "Brown i3Neuron Ribo-seq STMN2 (PMID:35197628)", "val": -2.924, "stat": "-2.924 log2FC", "p": "FDR=1.6e-173", "tag": "MEASURED"},
                {"kind": "log2fc", "tone": "disease_loss", "lbl": "NYGC Lumbar Cord GC+cell OLS (n=92, GSE153960)", "val": -0.771, "ci": [-1.110, -0.433], "stat": "-0.771 log2FC", "p": "p=2.47e-5", "tag": "MEASURED"},
                {"kind": "log2fc", "tone": "disease_loss", "lbl": "Spillman C9-FTD Homogenate DIA (n=20, PMID:42789089)", "val": -0.483, "stat": "-0.483 (-28%)", "p": "p=0.014, FDR=0.11", "tag": "MEASURED"},
                {"kind": "log2fc", "tone": "compensatory_or_survivor", "lbl": "Pineda Surviving BA4 L5_Exc snRNA (n=32, PMID:38521060)", "val": 0.497, "stat": "+0.497 log2FC", "p": "p=2.23e-4", "tag": "MEASURED"},
                {"kind": "dpsi", "tone": "disease_gain", "lbl": "Brown i3Neuron Exon-2a cryptic ALE (PMID:35197628)", "val": 0.482, "stat": "dPSI = +0.482", "p": "MAJIQ 'FDR'=3.02e-18", "tag": "MEASURED"},
            ],
            "callouts": [
                {"lbl": "Pineda BA4_Exc STMN2–NMNAT2 co-variation (n=32, PMID:38521060)", "stat": "Pearson r = +0.928", "p": "p=1.95e-14", "tag": "MEASURED"},
                {"lbl": "Bryce-Smith NYGC postmortem tSTMN2 specificity (PMID:41120751)", "stat": "383/926 vs 0/750", "p": "100% TDP+", "tag": "MEASURED"},
            ],
        },
        "sig_fig": {
            "kind": "locus_sso",
            "title": "GRCh38 STMN2 Intron-1 Cryptic Exon-2a / Premature PAS & SSO Walk (chr8, +)",
            "caption": "Coordinate-only starred Lead Window #2 at chr8:79616829-79616846(+) (modeled Tm ~64C, CpG=1 requiring 5mC, DNA AVI=20.86) masks +8..+25 bp inside Exon-2a to suppress cryptic 3'SS recognition and downstream PAS usage (cf. Baughn et al. 2023, PMID:36927019) with zero <=1-mm/wobble/bulge GENCODE v46 reference hits (Caution on 25bp-SS 2mm=2). It is paired with Pass-Clean 19-mer backup Window #4 at chr8:79616821-79616839(+) (0 hits across all tiers, higher Tm=73.65C, CpG=1 requiring 5mC).",
            "strand": "+", "chrom": "chr8", "win_lo": 79611000, "win_hi": 79637000,
            "zoom_lo": 79616800, "zoom_hi": 79617060,
            "iv_notes": {
                "2": "Lead: Tm=64C, CpG=1 (5mC req.; 25bp-SS 2mm=2)",
                "4": "Clean 19-mer Backup: 0 hits (Tm=73.7C, CpG=1)",
                "1": "Alt: Tm=74C self-dimer risk, 50bp-SS 1-mm=1",
                "3": "Alt: spliced wobble=2",
            },
            "exons": [
                {"lbl": "Exon 1", "lo": 79611117, "hi": 79611214, "kind": "canon"},
                {"lbl": "Cryptic Exon 2a + PAS (227bp)", "lo": 79616822, "hi": 79617048, "kind": "ce"},
                {"lbl": "Exon 2", "lo": 79636802, "hi": 79636897, "kind": "canon"},
            ],
            "snps": [{"lbl": "Cryptic 3'SS AVI=23.6", "pos": 79616821}, {"lbl": "Premature PAS (ATTAAA)", "pos": 79617025}],
        },
        "safety": [
            ("Restoration on Constrained Gene", "MITIGATED", "gnomAD v4.1.1 MANE pLI = 1.000, LOEUF = 0.261 (2/24.1 LoF); restores endogenous SCG10"),
            ("Peripheral / DRG Expression Check", "GATE", "Dividing-line Chronos = -0.047, but STMN2 is expressed in peripheral sympathetic/autonomic & DRG neurons, requiring IT DRG/autonomic monitoring"),
            ("ANQUR Ph1 & Pivotal CONQUR IND", "GATE", "QRL-201 ANQUR (N=69: completed N=52 DRF with 0 DRF SAEs; ongoing N=41 3 mg OLE as of Dec 2026) + 16 Nov 2026 CONQUR IND (sponsor disclosure; CT.gov results unposted as of Dec 2026; validates target, not Window #2 oligo)"),
            ("GENCODE v46 Reference Hybridization", "GATE", "CAUTION on Window #2 under the harmonized zero-hit <=25-bp 2-mismatch rule (spliced mRNA 0 exact/1-mm/wobble, 50bp-SS 1mm=0, bulge=0, 0 PC 18-mer hits; 25bp-SS 2mm=2); empirical PS protein-binding & TLR9 screens required"),
            ("Biophysical Melting Window", "LOW", "Window #2 modeled Tm ~64°C avoids Window #1's hyper-stable ~74°C self-dimerization risk"),
        ],
        "safety_meta": {
            "status": "Partial · DRG & Hybridization Gate",
            "tone": "gate",
            "bluf": "STMN2 is highly constrained (pLI 1.000) and expressed in peripheral sympathetic and DRG neurons, requiring intrathecal autonomic and DRG monitoring. Window #2 avoids Window #1's ~74°C self-dimer risk and clears 1-mm scans, pending empirical TLR9 and PS protein-binding screens.",
            "struct_bluf": "SCG10 (Q93045, 179 aa) pairs an N-terminal palmitoylated membrane anchor with tubulin-binding stathmin repeats that sustain plus-end microtubule dynamicity, axonal regeneration, and NMNAT2 vesicular co-transport in parallel with SARM1.",
        },
        "struct_note": "SCG10 (Q93045, 179 aa) carries an N-terminal palmitoylated Golgi/vesicle membrane anchor and tubulin-binding stathmin repeats. It promotes plus-end microtubule dynamicity and catastrophe while suppressing runaway tubulin polymerization to sustain post-stress axonal regeneration and NMJ resilience (10.64898/2026.11.07.764673, preprint), alongside tubulin-dimer-independent axonal regeneration and NMNAT2 vesicular co-transport (Beccari et al. 2025, PMID:40392845) in parallel with SARM1 signaling (PMID:35767949). In exploratory AlphaFold 3 modeling (PMID:38718835; strictly unproven), STMN2 pSer62 bound to TUBA4A/TUBB3 (ipTM=0.83 with or without Mg2+; pSer62 pLDDT=86.14) forms a 2.80 Å backbone-N H-bond to TUBA4A Asp345 with a solvent-facing phosphate, requiring empirical phosphomimetic validation.",
        "sections": [
            {
                "key": "target",
                "num": "01",
                "pillar": "Right Target",
                "title": "Causal Biology & Human Genetics",
                "status": "Strong",
                "tone": "strong",
                "bluf": "STMN2 is the most penetrant TDP-43 cryptic-polyadenylation target in human motor neurons, acting via SARM1-independent microtubule dynamicity and NMNAT2 vesicular co-transport.",
                "metrics": [
                    ["Human Specificity", "383/926 ALS-TDP vs 0/750 controls"],
                    ["Human Constraint", "gnomAD v4.1.1 LOEUF 0.261 (pLI 1.000)"],
                    ["In Vitro Rescue Floor", "~25% STMN2 restores regeneration (Baughn)"],
                    ["Axonal Pathway", "Parallel to SARM1 (no dose sparing) + NMNAT2"],
                ],
                "bullets": [
                    ("Cryptic Polyadenylation Penetrance", "Nuclear TDP-43 depletion derepresses Intron-1 cryptic Exon-2a polyadenylation, truncating STMN2 across human ALS-TDP tissues (383/926 vs 0/750 controls; PMID:30643292; PMID:30643298; PMID:41120751)."),
                    ("Preclinical Rescue Threshold", "Restoring ~25% of full-length STMN2 rescues neurite regeneration and lysosomal trafficking in TDP-43-deficient human motor neurons (PMID:36927019). This remains a model-specific preclinical benchmark rather than a validated clinical threshold."),
                    ("Microtubule & Axonal Biology", "SCG10 promotes plus-end microtubule dynamicity and catastrophe while suppressing runaway tubulin polymerization. Loss impairs post-stress outgrowth and human NMJ resilience independently of SARM1 (10.64898/2026.11.07.764673; PMID:35767949), alongside tubulin-independent axonal regeneration and NMNAT2 co-transport roles (PMID:40392845)."),
                ],
                "audit_notes": [
                    ("Gene Identifiers & Constraint", "STMN2 (ENSG00000104435) carries gnomAD v4.1.1 MANE LOEUF = 0.261 (2/24.1 LoF). Preprint Matson & Holzbaur 2026 (10.64898/2026.11.07.764673) demonstrated TIRF microtubule catastrophe and human iPSC-MN-myocyte NMJ resilience deficits independently of SARM1."),
                ],
            },
            {
                "key": "tissue",
                "num": "02",
                "pillar": "Right Tissue & Exposure",
                "title": "Human CNS Pathology & Assay Considerations",
                "status": "Strong · Lysis QC Required",
                "tone": "strong",
                "bluf": "STMN2 loss replicates across spinal cord, ventral-horn spatial transcriptomics, sorted TDP-43-low nuclei, and postmortem proteomics, resolving apparent bulk cortical paradoxes and requiring CSF lysis QC.",
                "metrics": [
                    ["i3Neuron Ribo-seq", "-2.924 log2FC (FDR=1.6e-173)"],
                    ["Lumbar Ventral Horn", "Visium -2.048 (-0.777 neuron-adj.)"],
                    ["RT-qPCR Sensitivity", "42.04x separation (p=0.00433, Koide)"],
                    ["CSF SCG10 Caveat", "Tracks cytosolic lysis (rho=+0.3522)"],
                ],
                "bullets": [
                    ("Multi-Modal Spinal & Proteomic Depletion", "Steep translational loss in TDP-43-depleted i3Neurons replicates in NYGC lumbar cord, ventral-horn Visium, sorted TDP-43-low L2/3 nuclei, i3Neuron somata/neurites, and two independent FTLD-TDP postmortem proteomes (PMID:35197628; PMID:41803120; PMID:42789089; PMID:40713859)."),
                    ("Cortical tSTMN2 RNA Paradox Reconciled", "Apparent whole-gene STMN2 increases in NYGC frontal bulk (+0.318) and unsorted surviving BA4 L5 excitatory snRNA (+0.497; PMID:38521060) invert cleanly to depletion (-0.445) once TDP-43-low nuclei are isolated directly (PMID:41803120). Unsorted 3'-tag reads capture surviving TDP-43-intact neurons plus non-NMD truncated tSTMN2."),
                    ("Soluble CSF SCG10 Preanalytical Lysis Caveat", "In Oxford DIA CSF proteomics (PXD044274, PMID:38087504), soluble STMN2 shifts nominally upward after adjustment (+0.2482, HC3 p=0.0376, BH-FDR=0.188) while correlating with cytosolic lysis markers (rho=+0.3522, p=0.00538). Soluble CSF SCG10 assays therefore require strict lysis QC."),
                ],
                "tables": [
                    {
                        "caption": "Human CNS & Biofluid Replication Matrix",
                        "cols": ["Cohort / Study", "Tissue / Compartment", "Effect & Significance", "Key Assay Note"],
                        "rows": [
                            ["Brown 2022 (PMID:35197628)", "i3Neuron Ribo-seq", "-2.924 log2FC (FDR=1.6e-173)", "Strongest TDP-43 translational drop"],
                            ["NYGC Cord (GSE153960)", "Lumbar bulk (GC+cell)", "-0.771 log2FC (p=2.47e-5)", "95% CI -1.110 to -0.433"],
                            ["Barretto Visium (GSE330224)", "Lumbar ventral horn (n=32)", "-2.048 (-0.777 neuron-adj., p=0.0022)", "24 ALS vs 8 control; non-mitochondrial DESeq2"],
                            ["Ruf 2026 (PMID:41803120)", "TDP-43-low L2/3 nuclei (n=8)", "-0.445 (exact p=0.00781)", "Pooled excitatory -0.634; reconciles Pineda +0.497"],
                            ["Dargan 2025 (GSE299341)", "i3Neuron Soma / Neurite", "Soma -2.045 / Neurite -1.401", "p=8.65e-8 (Soma) / p=1.28e-6 (Neurite)"],
                            ["Spillman & Miedema", "C9-FTD / FTLD-TDP-C DIA", "-0.483 (p=0.014) / -0.239 (p=0.0073)", "PMID:42789089 (PXD083082) & PMID:40713859"],
                            ["Dellar 2024 (PXD044274)", "Oxford CSF DIA (39/40 ALS)", "+0.2482 (HC3 p=0.0376, FDR=0.188)", "Unadjusted +0.0908 p=0.456; lysis rho=+0.3522"],
                            ["Watts 2023 & Vargas 2026", "ALS iPSC-MN / WT i3 LMN phospho", "Thap Day 1/2 STMN2 S62 -0.93 (q=0.033/0.047)", "Author protein-normalized; opposes canonical JNK polarity (PMID:38314348; PMID:41980068)"],
                        ],
                    }
                ],
                "audit_notes": [
                    ("Additional Mechanistic, Translation-Deficit, NDEV & Native CSF Peptidomics Details", "Liang et al. 2026 (Cell Rep, PMID:43043758) corroborated GRN-STMN2 mechanistic rescue, while Ellis et al. 2026 (Brain, PMID:42343570) showed stress-granule and translation deficits can also deplete STMN2 protein independently of nuclear TDP-43 loss, supporting paired splice and local-protein readouts. Koide et al. 2026 (PMID:41121980) achieved 42.04x RT-qPCR separation (p=0.00433) with a 0.109-0.130% TDP-43 loss limit of detection. Biofluid L1CAM studies conflict on extracellular-vesicle (EV) association: Norman 2021 (PMID:34092791) and Kadam 2025 (PMID:40210837) find most CSF and plasma L1CAM is free/non-vesicular, whereas Nogueras-Ortiz 2024 (PMID:38868956) reports single-EV validation in blood. Phase 1b L1CAM+/ATP1A3+ CSF NDEV tSTMN2 assays must therefore document vesicle enrichment, free-protein clearance, target copy numbers, failed-assay rates, and orthogonal neuronal confirmation before interpreting a negative sample as lack of target engagement. NYGC frontal bulk RNA shows +0.318 (p=6.29e-6) and Pineda BA4 L5 excitatory snRNA shows +0.497 (p=2.23e-4). In Oxford DIA (PMID:38087504), STMN2 (Q93045) is detected in 39/40 ALS vs 14/15 controls as the sole unambiguous detection among 17 Faura 2025 cryptic parent genes (homoscedastic p=0.127). Raw pre-TIC PXD062419 native CSF peptidomics (PMID:40681694) refutes within-ALS C3 vs NEFL (97.87% ex-vivo C3f) and leaves deduplicated axonal cleavage unproven (n=16 bonds after MAP1B:747 deduplication, 0/6 passing BH-FDR < 0.05), while METABALS confirms NfL dominance (AUC=0.86, PMID:42207242). Dargan et al. 2025 is PMID:40737092; Barretto Visium q=0.0059. For upstream axonal modifiers, Barbar 2026 (PMID:42926506, preprint) shows SLC25A51 mitochondrial NAD+ rescue fails after complete axotomy while rescuing hypomorphic Nmnat2 neuropathy, defining a residual-NMNAT2 threshold. Separately, Zhang 2024 (DOI:10.1101/2024.09.04.611121, preprint) ties TDP-43 K82 acetylation to STMN2 truncation at 20 nM bortezomib cytotoxicity with 0 lysine acetyltransferase or deacetylase enzyme identified."),
                    ("Human Motor-Neuron STMN2 Phosphosite Observability & Polarity", "Zero open-access human postmortem ALS spinal/BA4 or TARDBP-knockdown neuronal phosphoproteomes exist as of Dec 2026. In Watts et al. 2023 ALS iPSC-MN phosphoproteomics (PMID:38314348, canonical UniProt Isoform-1 verified), thapsigargin ER-stress Day 1/Day 2 vs DMSO lowers STMN2 S62 (author protein-normalized -0.93 log2FC, p=0.00483/0.04977, Perseus SAM s0>0 q=0.0332/0.0472, failing author significance cutoff; total STMN2 -0.35/-0.12; +MAP4K4i null q=1.0). This ER-stress drop opposes canonical JNK1 S62/S73 inhibition of SCG10 microtubule-depolymerizing activity (Tararuk 2006 PMID:16618812) and JNK-driven SCG10 degradation (Shin 2012 PMID:23188802) alongside unengaged JUN S63 (-0.12/-0.15). Vargas et al. 2026 (PMID:41980068) confirms basal WT human i3 LMN STMN2 S50/S62 observability, while Wang et al. 2025 (PMID:40140908, protein-level phosphoproteomics) logs C9 poly-PR SRSF7 phosphorylation (+1.047) disrupting STMN2. Curated OmniPath PTMs (PMID:33749993) corroborate MAPK10/MAPK3 (SIGNOR) and MAPK8/GSK3B (KEA) on STMN2 S62, separated from 7 computational MIMP motif predictions. Gene-wide ENCORI CLIP-seq (starBase 2.0 lineage, PMID:24297251) confirms TARDBP occupancy (10 clusters, 20 sites), while MobiDB (PMID:39470701) logs 5 phosphoserines yet misses monomeric coiled-coil disorder (null fraction, requiring DisProt/NMR and AlphaFold PAE checks)."),
                    ("Spinal Atlas, NYGC HC3 Restoration, Cryptic-TE Iso-Seq Null & APOE e4 Confounder", "In donor-level NYGC spinal HC3 OLS (cervical n=193, lumbar n=177), adjusting for +AIF1+HBB+SNAP25 unmasks bulk spinal STMN2 loss (cervical -0.4182 p=3.51e-5 vs base p=0.271; lumbar -0.6424 p=1.40e-8 vs base p=0.943). Non-diseased spinal atlas Yadav 2023 (PMID:36731429, GSE190442, 1,331 motor neurons) anchors adult lineage specificity, though pooled MNs carry 30.96% microglial AIF1 soup (CD74 58.83, HLA-DRA 35.59 vs CHAT 6.17 CPM). Barretto preprint GSE330130 lumbar multiomes share verbatim ALS donors SD004/16 (Edinburgh) and NEUDM397JGD (NYGC) under bank and ~3x median PMI confounding (Fisher p=0.0045, 0 FDR regulons), while GSE315972/GSE310723 Iso-Seq finds 0/4 control-clean cross-cohort cryptic-TE exons. For peripheral plasma bridging, Shvetcov et al. 2026 (PMID:43159808, Answer ALS) identify a 44-protein immune-enriched plasma signature classifying APOE e4 genotype (AUC 0.98 in ALS, 0.86 in non-ALS MND) that is elevated at baseline even in unimpaired carriers, absent in iPSC motor-neuron multi-omics, and does not alter clinical progression trajectories."),
                ],
            },
            {
                "key": "modality",
                "num": "04",
                "pillar": "Right Modality & Exposure",
                "title": "CNS PK/PD, Clinical Crowding & Patent Landscape",
                "status": "Partial · Crowded Clinical Class",
                "tone": "gate",
                "bluf": "Two intrathecal STMN2 ASOs are in human trials (QRL-201 CONQUR IND cleared, BIIB147 HORIZON recruiting as of Dec 2026), limiting Window #2 to rational multiplex combinations.",
                "metrics": [
                    ["Clinical ASOs", "QRL-201 (CONQUR IND) · BIIB147 (HORIZON)"],
                    ["ANQUR 3 vs 10 mg", "Day-197 CSF pNfH -46% vs ~5% (sponsor)"],
                    ["Lead / Backup", "Window #2 (CpG=1, 5-MeC) · Pass-Clean Window #4"],
                    ["Conservation & eCLIP", "100-vert phyloP +0.63 · Unexpressed K562"],
                ],
                "bullets": [
                    ("Dual Intrathecal Clinical Crowding", "QurAlis QRL-201 cleared US FDA IND for pivotal CONQUR (16 Nov 2026, planned H1 2027) after Phase 1 ANQUR, while Biogen/Ionis BIIB147 is recruiting HORIZON (NCT07855211, N=69 as of Dec 2026). Both sit inside a dense Exon-2a patent estate from QurAlis, Harvard/UMass, and Ionis."),
                    ("ANQUR Dose-Response & OLE Caution", "Sponsor decks report -46% Day-197 CSF pNfH at 3 mg (p<0.01) versus ~5% at 10 mg, plus transient neurofilament elevation after 20 mg loading. In the 3 mg OLE (41 enrolled; 52 MAD), former 3 mg (Day 337, n=6) and 10 mg (Day 421, n=5) showed -18% and -36% plasma NfL versus baseline. Small completers and carryover limit inference (Day-253: 6/10 placebo)."),
                    ("Lead Window #2, Backup Window #4 & Phase 1b PD", "Window #2 (+8..+25 Exon-2a, sole CpG=1 motif among Tier-2 leads requiring 5-MeC) and Pass-Clean 19-mer Window #4 are WT-neutral and CLIP-free. Phase 1b pairs CSF PK with pre-amplified NDEV tSTMN2, soluble SCG10, and >=16-24 week pNfH/NfL PD (anchoring antemortem HDGFL2 on Irwin 2024)."),
                ],
                "tables": [
                    {
                        "caption": "STMN2 Clinical, Preclinical & Patent Landscape (as of Dec 2026)",
                        "cols": ["Program / Patent", "Sponsor / Assignee", "Modality", "Stage / Registry", "Key Differentiation / Caveat"],
                        "rows": [
                            ["QRL-201", "QurAlis", "IT steric ASO", "ANQUR (NCT05633459, N=69) · CONQUR IND", "N=52 DRF (0 drug-related DRF SAEs; 1 blinded MAD TESAE), N=41 3 mg OLE; CT.gov results unposted as of Dec 2026"],
                            ["BIIB147", "Biogen / Ionis", "IT STMN2 ASO", "HORIZON (NCT07855211, N=69 recruiting as of Dec 2026)", "12-20 wk randomized MAD + OLE; dual IT crowding"],
                            ["Exon-2a ASO Estates", "QurAlis · Harvard/UMass · Ionis", "ASO patents", "WO2020247419A2 · WO2023102242A2 · WO2021195446A2 · US11833168 · WO2019241648A1", "Window #2 and Window #4 are reference coordinates inside patented hotspot"],
                            ["Dual U7 snRNA", "UCL/KCL · UCSD", "AAV / lentiviral U7", "WO2023237638A1 · PMID:41573891 (SURF-sg1/2)", "scAAV9 STMN2-only in N=2 neonatal mice; irreversible AAV"],
                            ["VTx-002 / SYF2 / XL20", "VectorY · Academic", "AAV5 intrabody / ASO / SM", "NCT07287397 (N=36) · PMID:36736291 · PMID:42399370 · PMID:41549027", "Upstream TDP-43; XL20 & JRMS/INI-43 unproven on human CE/PK"],
                        ],
                    }
                ],
                "audit_notes": [
                    ("ANQUR Kinetics, CSF Peptidome Analysis, Neoaggregate Proteomics, PheWAS & eCLIP", "In ANQUR (NCT05633459, N=69 active not recruiting as of Dec 2026, CT.gov results unposted as of Dec 2026), post-hoc top-baseline-NfL tertile exclusion applied only to the March 2026 Day-169 interim (QRL-201 n=12 vs placebo n=4, p<0.05). May/Nov 2026 sporadic DRF Day-253 10 mg 50% slowing (mITT N=36, 1 re-diagnosed 3 mg exclusion) rested on 13/14 active vs 6/10 placebo observed (40-50% placebo discontinuation; 3 mg dropped 36% to 29%). Nov 3 mg OLE plasma NfL rested on n=6 (former 3 mg: -18% vs baseline p<0.01 and -31% vs PBO p=0.069 at Day 337 / 11 mo) and n=5 (former 10 mg: -36% vs baseline p=0.01 at Day 421 / 14 mo). C9orf72 DRF (N=15) was baseline-unbalanced (10 mg N=11 age 47.6 vs PBO N=4 age 66.0). MAD+DRF drug-related TEAEs were 23% (3 mg), 36% (10 mg), and 29% (20 mg) vs 11% PBO (0 drug-related DRF SAEs; 1 blinded MAD TESAE). Non-QCed autopsy cortex showed 1.2x (FL:Cryptic <LOD) vs spinal cord 2.0-9.6x. Streaming 666.6 MB of Muqaku 2025 PXD062419 DiscoveryCohort.mzid (n=48, PMID:40681694) yields only 11 direct MS2 PSMs (9/48 runs; 27/36=75.0% MBR LFQ; log2FC=-0.060, p=0.937) for STMN2 aa 78-105. N-terminal AKTAMAYKEKMKE has 1 PSM (1/48), and 600 uL fractionated CSF plus Hansson 2017 PXD004863 (PMID:28044435) yield 0 STMN2 PSMs. High-bolus PS-ASO washout parallels tominersen/WVE-004 precedents. Seeded TDP-43 SH-SY5Y DIA proteomics (PXD058981, PMID:40157355) replicates neoaggregate STMN2 loss (-0.976 log2FC). Open Targets v4 PheWAS (PMID:39657122) resolves a harmonized beneficial schizophrenia sign-chain (H4=0.965). Expression-gated ENCODE eCLIP marks STMN2 unexpressed in K562/HepG2, and Window #2 retains positive 100-vertebrate phyloP=+0.63."),
                    ("Window #2 and Window #4 Biophysics, Oral U1 Ceiling & HDGFL2 Assay Distinction", "Guided by Baughn et al. 2023 rASO5 (PMID:36927019), Window #2 at chr8:79616829-79616846(+) and Pass-Clean 19-mer Window #4 at chr8:79616821-79616839(+) (0 hits across all tiers, Tm=73.65C, max AVI=23.57, CpG=1 requiring 5-MeC) are WT-neutral and CLIP-free alongside Windows #1-#3. For oral splicing modulators, first-generation U1 snRNP 5'SS nGA/GU glues (risdiplam 8R62, branaplam 8R63 PMID:38554107; Evrysdi human plasma Cavg,u=23.63 nM) hit 0/8 flagship ALS loci including STMN2 (upstream Ex1 UGG/GUAAGG; U1 telescripting at polyA remains unproven), while Lenkeit 2026 (PMID:42401536) shows reprogramming required manipulating U1 snRNA. Living-CSF cryptic HDGFL2 anchors on Irwin et al. 2024 (PMID:38278991), distinct from Citrano/Petrucelli 2026 autopsy frontal-cortex LP087 (PMID:42854693; positive in FTLD-TDP while pure-MND frontal adj. p=0.114 reflects frontal sparing)."),
                ],
            },
            {
                "key": "patient",
                "num": "05",
                "pillar": "Right Patient",
                "title": "Regulatory Path & Combination Positioning",
                "status": "Strong · Multiplex Anchor",
                "tone": "strong",
                "bluf": "Rather than duplicating standalone STMN2 ASOs, Window #2 anchors Stage 2 genotype-stratified 2-plex/3-plex intrathecal splice rescue and complements oral SARM1 T-lock stabilization.",
                "metrics": [
                    ["Stage 1 Gate", "Single-agent ICH M3(R2) GLP NHP IT tox"],
                    ["Regulatory Scope", "Standalone single-agent toxicology qualification"],
                    ["Multiplex Regimen", "2- vs 3-plex factorial design (<=3 mg/strand)"],
                    ["Oral SARM1 Synergy", "1.0x parallel Bliss to ~2-7x MWC (EALS-030)"],
                ],
                "bullets": [
                    ("Stage 1 Single-Entity Safety & Rostral Reach", "Independent of QRL-201 or BIIB147, Stage 1 requires standalone ICH M3(R2) GLP NHP IT toxicology and C3-C5/BA4 full-length versus tSTMN2 rescue verification at <=3 mg lumbar dosing."),
                    ("Stage 2 Co-Administration & Parallel SARM1 Pairing", "Combinatorial dosing tests factorial 2-plex versus 3-plex regimens across rs12973192/rs12608932 genotypes (6-9 mg total Q8W-Q12W). Parallel oral SARM1 T-lock stabilization (EALS-030) spans a 1.0x parallel Bliss floor to a ~2-7x (median ~3x) MWC upper bound [MODEL_PRIOR]."),
                ],
                "audit_notes": [
                    ("Clinical Single-Agent Mass Citations", "Single-agent intrathecal benchmarks (nusinersen 12-50 mg, PMID:41634391; NfL erratum PMID:42026265; tofersen 100 mg, PMID:36129998) and shared divalent-cation/BA4 stoichiometry are summarized in the Shared Platform Priors drawer below; unvalidated 24-48 mg 3-plex loads remain a hazard."),
                    ("Two-Axis IT PS-ASO CSF Sentinel & >=18-36-Month Motor-Unit Calibration", "Across N=34 non-overlapping adult SMA patients on 12 mg steric 2'-MOE nusinersen (Heidelberg Cebulla 2025 PMID:40085221 n=24, dropping to n=11 at 42 mo; Milan Faravelli 2023 PMID:37543540 n=10; Kessler 2020 PMID:31903607 Heidelberg overlap separated), Axis A non-blood CSF macrophage remodeling replicates VALOR tofersen (PMID:41850233). Essen Lu 2024 Cohort 2 (PMID:38750052, n=10) remained unaltered at 6 months, while pediatric ENDEAR (NCT02193074, stopped early for efficacy) and CHERISH (NCT02292537) anchor steric-SSO clinical benefit. Axis A is therefore not a steric-SSO kill-switch, whereas Axis B selective VALOR IGHM (11.66x, t_pred=+4.136, leverage 0.7215, p=1.45e-4) and JCHAIN (3.28x) track 3-year VALOR+OLE safety (Miller 2026 PMID:41661214, NCT03070119: 83/104 WBC>10, 60/68 baseline-normal high protein shift, 28/104 protein-increased TEAE, 9/104 serious neuro AEs). In the same 148-week OLE, early-start HHD stability/gain (>=0) reached 27.3% (0% simulated probability across 1M 1-year EMPOWER trials, p<0.001; randomized ALSFRS-R p=0.14). Because chemistry is confounded with 8.3x mass dose (100 vs 12 mg) and disease, Phase 1b requires prospective CSF IGHM/JCHAIN/WBC/protein surveillance, while post-arrest human MUNE/MUNIX data (Vermeer 2026 PMID:42534524; Ebersbach 2023 PMID:36894607; Wolff 2026 PMID:42235092) calibrate pivotal horizons to >=18-36 months."),
                ],
                "platform_priors": "it_moe_multiplex",
            },
        ],
    },
    "C007": {
        "subtitle": "Low-Dose Intrathecal Neurovascular-Shuttled sST2 3'-UTR siRNA / Zone 1 Intron-8 PAS Steric SSO (Primary) or Intact-FcRn sST2 C-Tail Sweeping Biologic (Backup) Sparing Treg ST2L",
        "ident": [
            ("Gene / HGNC", "IL1RL1 (HGNC:5998)"), ("ST2L MANE", "ENST00000233954.6 (+) (556 aa)"), ("sST2 Isoform", "ENST00000311734.6 (+) (328 aa)"),
            ("3D Crystal", "PDB 4KC3 (5 D1-D3 Disulfides)"), ("sQTL / eQTL", "rs1420101 · rs953934"),
            ("IDG TDL · Modality", "Tbio (Astegolimab ARNASA Ph3 p=0.068) · IT Shuttled RNA / Sweeping Biologic"),
        ],
        "grades": [
            ("Multicellular Spatial & snRNA", "Zhang 55-um Visium spots +3.76 (n=14/18 sections); Edin Endo +3.11 (n=28: 21 ALS vs. 7 control, p=0.00698, PMID:42551425)"),
            ("3D Cys327 & ASO Atlas", "PDB 4KC3 (PMID:23980170) 10-Cys/5-SS leaves Cys327 unpaired; Mortberg 2023 (PMID:37188501) naked ASO gap"),
            ("Isoform, Oximetry & BBB Role", "Oximetry FVC>=80% CSF Simoa + microvessel ddPCR + iPSC neurovascular-microglial tri-culture directionality check"),
        ],
        "verdict_box": {
            "exec_bluf": "Neurovascular IL1RL1 rises in cortical endothelium (p=0.00698) and cervical Visium niches (+3.76 log2FC), yet motor-cortex vascular cohorts are flat and decoy sST2 versus protective Treg ST2L isoforms remain unresolved. Normoxic CSF isoform verification and BBB directionality testing must precede shuttled cytoplasmic sST2 siRNA or Zone 1 PAS SSOs.",
            "pass_short": [
                ("Normoxic CSF & Microvessel Isoform Proof", "Measure antemortem CSF Simoa sST2 and free IL-33 in oximetry-verified normoxic non-NIV ALS (n>=80, FVC>=80%) paired with ventilation-matched CNS microvessel ddPCR (n>=25 ALS vs 20 Ctrl) to prove pre-hypoxic sST2 decoy excess."),
                ("Neurovascular Tri-Culture Directionality", "Verify in ALS-CSF-exposed human iPSC neurovascular-microglial tri-cultures that sST2 acts as a pathogenic IL-33 sink rather than a compensatory BBB-protective signal."),
                ("Isoform-Selective CNS sST2 Clearance", "Achieve >=70% CNS sST2 clearance while sparing Treg ST2L and GTEx Lung (140.08 TPM) via IT CD98hc/TfR1-shuttled cytoplasmic sST2 siRNA or Zone 1 PAS SSO Window #1 (nuclear gapmers banned)."),
            ],
            "kill_short": [
                ("Hypoxia Confounding or ST2L Shift", "CSF sST2 rise restricted to nocturnal-hypoxic/NIV ALS, or microvessel ddPCR showing protective ST2L induction rather than decoy sST2."),
                ("Compensatory BBB-Protective Role", "Human iPSC neurovascular tri-culture showing sST2 knockdown worsens IL-33-driven BBB tight-junction breakdown."),
                ("ST2L Depletion or Capillary Miss", "Co-transcriptional ST2L loss (Exon-8 5'SS/gapmer) or failure to engage brain capillary endothelium and pericytes."),
            ],
            "pass_gate": (
                "- Normoxic Clinical CSF & Microvessel Isoform Verification: Measure antemortem CSF and plasma Simoa sST2 and free IL-33 across n>=80 donors stratified into oximetry/capnography-verified normoxic non-NIV sALS (supine/upright FVC >= 80%, PMID:41635251) versus nocturnal-hypoxic/NIV ALS to control for confounding from 3–20x pulmonary vascular/alveolar mechanical-strain and ventilator-associated sST2 induction (PMID:30562096; PMID:40402026). Pair with ventilation-matched isolated CNS microvessel and pericyte sST2/ST2L ddPCR (n>=25 sALS vs. n>=20 control; PMID:41857656) to confirm pre-hypoxic sST2 decoy excess and resolve Secreted Decoy sST2 versus Membrane ST2L.\n"
                "- Neurovascular Tri-Culture Directionality Check: Human iPSC neurovascular-microglial tri-culture exposed to ALS CSF confirms a pathogenic IL-33 sink rather than a compensatory BBB-tight-junction protective role (PMID:37117777).\n"
                "- Isoform-Selective CNS sST2 Clearance (>=70%): Achieve >=70% CNS sST2 clearance while sparing Treg ST2L and GTEx Lung (140.08 TPM) via low-dose intrathecal neurovascular-shuttled cytoplasmic sST2 3'-UTR siRNA (CD98hc/SLC3A2 PMID:37598178; PMID:39979268, scale-bar erratum PMID:41986322; or monovalent TfR1 PMID:39141703; CNS siRNA precedent PMID:35654979). Alternatively, deploy uniform 2'-O-MOE Zone 1 Intron-8 PAS/DSE steric SSO across chr2:102346035-102346125(+), led by Window #1 at chr2:102346045-102346062(+) (0 <=1-mm/wobble hits, Caution on 25bp-SS 2mm=1); nuclear RNase H1 Intron-8 gapmers are prohibited and Zone 2 Exon-8 5'SS at chr2:102343400-102343435(+) is excluded. Retain an intact-FcRn pH-dependent sST2 aa 324–328 SKECF sweeping biologic strictly as backup, verified via Cys327 IP-MS thiol-adduct profiling and SLC3A2 (-SKEDF) counter-screening."
            ),
            "kill_gate": (
                "- Ventilatory Confounding or ST2L Isoform Shift: Antemortem CSF sST2 elevation restricted to nocturnal-hypoxic/NIV ALS (flat in oximetry-verified normoxic sALS) or microvessel/pericyte ddPCR showing protective ST2L rather than sST2 induction.\n"
                "- Compensatory BBB-Protective Role: Human iPSC neurovascular-microglial tri-culture showing sST2 knockdown worsens IL-33-driven BBB tight-junction breakdown.\n"
                "- Co-Transcriptional ST2L Depletion or Capillary Non-Delivery: Exon-8 5'SS / nascent pre-mRNA ST2L depletion or failure to engage brain capillary endothelium/pericytes (PMID:37188501)."
            ),
        },
        "related": ["S07", "C018", "C019"],
        "causal": {
            "callout_kind": "HAZARD",
            "nodes": [
                ("Gene-Level Neurovascular Surge", "Cortical endothelial IL1RL1 +3.11 (n=28: 21 ALS vs. 7 control, p=0.00698, PMID:42551425) & 55-um Visium spots +3.76 (n=14/18 sections)"),
                ("Unresolved Isoform & BBB Role", "Tests endothelial/pericyte (PMID:41857656) Intron-8 PAS sST2 decoy (ENST00000311734.6) vs ST2L & BBB-protective vs decoy role"),
                ("Proposed Perivascular IL-33 Sink", "If pathogenic sST2 predominates (~400 pM Virchow-Robin, modeled; cf. AD PMID:37117777), sequesters IL-33 from ST2L+ Tregs"),
                ("IT Shuttled sST2 siRNA / Zone 1 PAS SSO", "IT CD98hc/TfR1-shuttled cytoplasmic sST2 siRNA or Zone 1 PAS 2'-MOE SSO at 102346045-102346062(+) spares Treg ST2L"),
            ],
            "trap_title": "NUCLEAR GAPMER, EXON-8 5'SS & CYS327 HAZARD: Co-Transcriptional ST2L Loss & Unpaired Thiol",
            "trap_short": "Nuclear RNase H1 Intron-8 gapmers and Zone 2 Exon-8 5'SS masking at chr2:102343400-102343435(+) cleave or block nascent ST2L pre-mRNA and are prohibited. In PDB 4KC3, Cys327 in sST2's 5-aa tail is an unpaired 11th thiol with a 4/5 endothelial match on SLC3A2 (-SKEDF).",
            "trap_desc": "Nuclear RNase H1 Intron-8 gapmers cleave nascent ST2L pre-mRNA before Exon 8-to-9 splicing, and Zone 2 Exon-8 5'SS masking at chr2:102343400-102343435(+) depletes ST2L. In PDB 4KC3, all 10 D1–D3 cysteines form 5 disulfides, leaving Cys327 in 324-SKECF-328 as an odd unpaired thiol (with 4/5 C-terminal match SLC3A2 -SKEDF), while catalytic sweeping requires intact pH-6.0 FcRn salvage.",
        },
        "ev_matrix": {
            "tracks": [
                {"kind": "log2fc", "tone": "disease_gain", "lbl": "Zhang 55-um Visium Spots (n=14/18 sections, spot MAST)", "val": 3.761, "stat": "+3.761 log2FC", "p": "MAST FDR=1.85e-9", "tag": "MEASURED"},
                {"kind": "log2fc", "tone": "disease_gain", "lbl": "Edinburgh Cortical Endo (n=28: 21 vs. 7 Ctrl, PMID:42551425)", "val": 3.107, "stat": "+3.107 log2CPM", "p": "p=0.00698", "tag": "MEASURED"},
                {"kind": "log2fc", "tone": "null_or_diluted", "lbl": "Omar 2025 BA10 Capillary Endo (n=20 vs. 20, PMID:40087396)", "val": 1.071, "stat": "+1.071 log2FC", "p": "p=0.194 NS", "tag": "MEASURED"},
                {"kind": "log2fc", "tone": "null_or_diluted", "lbl": "Pineda BA4 Vascular snRNA (n=31, PMID:38521060)", "val": 0.075, "stat": "+0.075 log2CPM", "p": "p=0.918 NS", "tag": "MEASURED"},
                {"kind": "log2fc", "tone": "null_or_diluted", "lbl": "Barretto 2026 LSC Endothelial (n=11 vs. 8 of 20, GSE330130)", "val": -0.999, "stat": "-0.999 log2FC", "p": "p=0.494 NS", "tag": "MEASURED"},
                {"kind": "log2fc", "tone": "null_or_diluted", "lbl": "NYGC Bulk Cortex ALS-Glia (N=67, GSE153960)", "val": 0.216, "stat": "+0.216 log2CPM", "p": "p=0.651 NS", "tag": "MEASURED"},
                {"kind": "log2fc", "tone": "null_or_diluted", "lbl": "Prudencio Bulk Frontal-Cereb (N=15 of 18, GSE67196)", "val": -0.322, "stat": "-0.322 log2FC", "p": "p=0.660 NS", "tag": "MEASURED"},
            ],
            "callouts": [
                {"lbl": "80% RNA suppression / sweeping vs 5 nM pan-ST2 on Treg ST2L", "stat": "11.8–28.2% vs 0.32% ST2L", "p": "Pan-ST2 blocks ST2L", "tag": "MODEL_PRIOR"},
                {"lbl": "PDB 4KC3 (aa 21–317) disulfides & GENCODE v46 -SKECF scan", "stat": "4KC3 5 SS; Cys327 seq-deduced", "p": "1/89,484 (-SKECF)", "tag": "MEASURED"},
                {"lbl": "Trautwig 2025 CSF DIA (N=259, PMC12082929) LOQ check", "stat": "0 proteins detected", "p": "Needs Simoa", "tag": "MEASURED"},
            ],
        },
        "sig_fig": {
            "kind": "locus_sso",
            "title": "GRCh38 IL1RL1 Isoform Bifurcation: Zone 1 PAS Steric Window vs Zone 2 Exon-8 5'SS Exclusion",
            "caption": "Exons 1–8 encode shared D1–D3 (PDB 4KC3). 1-based GENCODE v46 sST2 (ENST00000311734.6) uses terminal Exon 8 plus intron-8 polyA at chr2:102343270-102346100(+) (ATTAAA PAS hexamer at 102346074-102346079), whereas ST2L (ENST00000233954.6) splices across Exons 9–11 spanning chr2:102347945-102352037(+) (Exon 9: 102347945-102348091; Exon 10: 102349079-102349246; terminal Exon 11: 102351536-102352037). Zone 1 spans 102346035-102346125(+) with Window #1 at 102346045-102346062(+) (0 mRNA/50bp-SS hits, 12 bp upstream of ATTAAA PAS and 38 bp from sST2 polyA cleavage site 102346100, Caution on 25bp-SS 2mm=1), sparing Exon-8 5'SS Zone 2 DO-NOT-MASK at 102343400-102343435(+); nuclear RNase H1 Intron-8 gapmers are prohibited.",
            "strand": "+", "chrom": "chr2", "win_lo": 102340000, "win_hi": 102352200,
            "zoom_lo": 102343200, "zoom_hi": 102346300,
            "exons": [
                {"lbl": "Exon 8 (D3)", "lo": 102343270, "hi": 102343415, "kind": "canon"},
                {"lbl": "Intron-8 sST2 Readthrough + PAS (Decoy)", "lo": 102343416, "hi": 102346100, "kind": "ce"},
                {"lbl": "Exons 9–11 (ST2L TM+TIR)", "lo": 102347945, "hi": 102352037, "kind": "canon", "parts": [[102347945, 102348091], [102349079, 102349246], [102351536, 102352037]]},
            ],
            "snps": [{"lbl": "rs1420101 (AlphaGenome splice pct=99.7%, non-CNS)", "pos": 102341256}, {"lbl": "sST2 PAS (ATTAAA)", "pos": 102346074}],
            "zoom_spans": [
                {"lbl": "Zone 1 PAS Steric Window #1 chr2:102346045-102346062(+)", "sub": "mRNA 0/0, 50bp-SS 0/0 (Caution: 25bp-SS 2mm=1)", "lo": 102346045, "hi": 102346062, "tone": "caution"},
                {"lbl": "Zone 2 Excluded Exon-8 5'SS (102343400-102343435)", "sub": "Blocks Exon 8-to-9 splicing (depletes protective ST2L)", "lo": 102343400, "hi": 102343435, "tone": "hazard"},
            ],
        },
        "safety": [
            ("Het-pLoF Population Constraint", "LOW", "gnomAD v4.1.1 MANE pLI = 0.000, LOEUF = 0.845 (32/50.9 LoF; does not certify Treg ST2L blockade)"),
            ("Nuclear Gapmer Ban & Zone 2 Guard", "GATE", "Must resolve Secreted Decoy sST2 vs. Membrane ST2L first; nuclear RNase H1 Intron-8 gapmers & Zone 2 Exon-8 5'SS masking at 102343400-102343435(+) are banned to protect nascent ST2L"),
            ("Capillary Shuttle & Lung Sink", "GATE", "Mortberg 2023 (PMID:37188501) shows naked IT 2'-MOE misses brain capillaries; low-dose IT CD98hc/TfR1-shuttled cytoplasmic sST2 siRNA or Zone 1 PAS 2'-MOE SSO bypasses the 140.08 TPM GTEx Lung IV sink (PMID:37598178; PMID:39141703)"),
            ("Cys327 Thiol & SLC3A2 Counter-Screen", "GATE", "Backup intact-FcRn sweeping mAb on 324-SKECF-328 faces unpaired Cys327 thiol adducts (+119/+305 Da, dimers) & sole 4/5 human C-terminome match SLC3A2 (-SKEDF)"),
            ("Oximetry & BBB-Role Directionality Check", "GATE", "Overnight oximetry/capnography FVC >= 80% CSF Simoa (PMID:41635251) + iPSC neurovascular-microglial tri-culture test pathogenic decoy vs compensatory BBB-protective role"),
        ],
        "safety_meta": {
            "status": "High Risk · Isoform & Shuttle Gates",
            "tone": "gate",
            "bluf": "Although population het-pLoF is tolerated (LOEUF 0.845), pan-ST2 antibodies and nuclear Intron-8 gapmers ablate protective Treg ST2L. Safe translation requires capillary-shuttled cytoplasmic sST2 siRNA or Zone 1 PAS SSOs, normoxic CSF verification, and Cys327/SLC3A2 screening on backup biologics.",
            "struct_bluf": "In PDB 4KC3 (ST2 D1-D3 bound to IL-33, resolved aa 21-317), all 30 IL-33 interface residues are 100% shared between decoy sST2 and membrane ST2L. All 10 D1-D3 cysteines form 5 closed disulfides, leaving Cys327 in sST2's unique 5-aa C-tail (324-SKECF-328) as an unpaired 11th thiol whose CSF redox state is unmeasured.",
            "struct_table": {
                "caption": "PDB 4KC3 Shared Interface vs. sST2 Unique C-Tail Structural Mapping",
                "cols": ["Structural Element", "Coordinates / PDB 4KC3", "Isoform Specificity", "Drug-Design Consequence"],
                "rows": [
                    ["IL-33 Binding Interface", "30 ST2 res (224 contacts <4.0 Å; last Arg313)", "100% shared (sST2 & ST2L)", "Pan-ST2 mAbs (astegolimab) ablate Treg ST2L"],
                    ["D1-D3 Core Disulfides", "10 cysteines forming 5 SS (2.03-2.05 Å)", "100% shared (aa 21-317)", "Leaves no free partner for C-terminal Cys327"],
                    ["Unique sST2 C-Tail", "aa 324-328 (-SKECF; past Glu317 cutoff)", "sST2-unique (1/89,484)", "Unpaired Cys327 thiol (+119/+305 Da adducts) & SLC3A2 -SKEDF"],
                ],
            },
        },
        "struct_note": "In PDB 4KC3 (PMID:23980170, IL-33 bound to ST2 D1–D3; construct aa 19–321, resolved coordinates aa 21–317), all 30 ST2 interface residues (224 heavy-atom contacts <4.0A; last IL-33 contact Arg313) are 100% shared between sST2 (328 aa) and ST2L (556 aa). All 10 D1–D3 cysteines form 5 closed disulfides (SG–SG 2.03–2.05A), establishing by sequence deduction past resolved Glu317 that Cys327 inside sST2's unique 5-aa C-tail (324-SKECF-328; 320-GKS shared with ST2L 320-GKSL) is an odd 11th unpaired extracellular thiol whose redox/adduct state in human ALS CSF remains unmeasured. Separately, AlphaMissense (PMID:37733863) shows zero pathogenicity enrichment on the AFDB IL1RL1/IL33 complex anchored to crystal PDB 4KC3 (mean 0.355 vs non-interface surface 0.365, p=0.625), reflecting pathogen-driven immune-receptor divergence and barring AlphaMissense scores from discounting EALS-007 binding sites. In addition, Humphrey spinal eQTLs (PMID:36482247) show strong IL1RL1 cis-regulation (Lumbar p=3.48e-17), and allele-verified AlphaGenome 2 confirms rs1420101 endothelial splicing selectivity (216.8x vs BA4 excitatory neurons).",
        "sections": [
            {
                "key": "target",
                "num": "01",
                "pillar": "Right Target",
                "title": "Isoform Bifurcation, AD Precedent & Polarity Hazard",
                "status": "Partial · Directionality Gate",
                "tone": "gate",
                "bluf": "IL1RL1 bifurcates via Intron-8 polyadenylation into protective Treg ST2L versus decoy sST2, but mixed ALS biofluid data and nominal protective fluid cis-pQTL polarity require resolving whether CNS sST2 is pathogenic or BBB-protective.",
                "metrics": [
                    ["Isoform Split", "Decoy sST2 (328 aa) vs Treg ST2L (556 aa)"],
                    ["ALS Interventions", "0 CNS or isoform-selective trials (Dec 2026)"],
                    ["Fluid cis-pQTL MR", "4/4 tables nominal protective polarity"],
                    ["Decisive Gate", "Human iPSC neurovascular tri-culture"],
                ],
                "bullets": [
                    ("Alzheimer's CNS sST2 Precedents", "Genetic, CRISPR, and RNA precedents in Alzheimer's disease support CNS sST2 decoy biology (PMID:37117777; US20240376452A1). Trazodone lowered AD plasma sST2 (PMID:42446992) with zero CSF data, but required 10-30 µM in vitro, 23-160x above human unbound plasma levels at MND-SMART EALS-009 dosing (PMID:39307154)."),
                    ("Mixed ALS Biofluid & Sex-Stratified Preclinical Data", "ALS serum/CSF sST2 reports conflict across cohorts (PMID:22633272 vs PMID:24884937), while Olink proteomics shows elevated plasma IL1RL1 with null survival and CSF links to respiratory decline (PMID:42698373). In SOD1-G93A mice, IL-33 delayed disease in females only (PMID:30705990)."),
                    ("Opposite-Sign Fluid cis-pQTL Polarity Hazard", "Across four open CSF and plasma pQTL tables, higher genetically predicted fluid IL1RL1 shows nominal protective polarity against ALS risk. Because bulk assays cannot separate decoy sST2 from protective ST2L, EALS-007 must verify isoform identity and directionality before therapeutic knockdown."),
                ],
                "audit_notes": [
                    ("Isoform Ensembl IDs, Patents & Trazodone Exposure Bounds", "IL1RL1 (ENSG00000115602, UniProt Q01638) encodes transmembrane ST2L (ENST00000233954.6) and secreted sST2 (ENST00000311734.6). Prior art spans HKUST US20240376452A1 (sST2 3'-UTR/rs1921622) and selective-sST2 decoy filings US20080003199A1 and WO2024246589A1. Wong et al. 2026 (PMID:42446992) reported plasma sST2 beta=-1.716 (P=0.008, n=29 vs 430) with -35% protein and -15% mRNA in hCMEC/D3 at 10-30 uM vs ~187-430 nM Cu,plasma at 200 mg/d trazodone (EALS-009, PMID:39307154). Pan et al. 2026 (PMID:42698373) showed plasma case-status q=0.00464 (Suppl. Table 5), null survival (Tables 8-9), null corrected plasma progression (Table 10), and CSF respiratory decline (Tables 11, 14). Four pQTL tables (Western 2024 CSF SomaScan, Yang 2021 CSF/plasma, Sun 2023 UKB-PPP Olink) show negative Wald ratios not passing proteome-wide FDR; archived MND-SMART CSF sST2 (<30% vs >=50%) remains untested. FinnGen r12 (PMID:36653562; up to 500,348 Finns) confirms IL1RL1 rs1420101 hits 13 genome-wide significant respiratory/atopic endpoints (Asthma/COPD p=1.21e-36). SpliceAI (PMID:30661751) gives a sub-threshold donor-loss score (0.075, below the 0.20 high-recall cutoff, consistent with tissue-agnostic scoring vs endothelial-specific AlphaGenome 2 0.13721), while curated OmniPath filtering (PMID:33749993) removes 1 REACH/ProtMapper NLP false positive (IL1RL1 on RB1 S807; 0 curated edges). In zero-shot PyTorch AlphaGenome, Talukder & Kaplan 2026 (DOI:10.64898/2026.10.01.756029, preprint) report ~60% cerebellar tissue leakage and Spearman r=0.041 across 1,254 NYGC cervical sQTL lead SNPs (qualified by un-fine-mapped LD proxies), reinforcing direct primary human endothelial RNA verification."),
                ],
            },
            {
                "key": "tissue",
                "num": "02",
                "pillar": "Right Tissue & Exposure",
                "title": "Neurovascular Enrichment, Cross-Cohort Nulls & Hypoxia Confounding",
                "status": "Partial · Confounder Guard",
                "tone": "gate",
                "bluf": "Endothelial IL1RL1 surges in cervical Visium (+3.76) and Edinburgh cortical nuclei (+3.11) with BA46 Iso-Seq showing sST2 dominance, but four vascular cohorts are null and respiratory strain can spike circulating sST2 3-20x.",
                "metrics": [
                    ["Positive Signals", "Zhang Visium +3.76 · Edinburgh endo. +3.11"],
                    ["BA46 Long-Read Iso-Seq", "sST2 24.03 CPM (6/6) vs ST2L 0.00 CPM"],
                    ["Cross-Cohort Nulls", "Pineda · Omar capillary · Barretto · Bulk NYGC"],
                    ["Ventilatory Confounder", "Hypoxia/NIV spikes sST2 3-20x"],
                ],
                "bullets": [
                    ("Focal Neurovascular Induction vs. Cross-Cohort Nulls", "Because endothelium and pericytes (PMID:41857656) represent <2% of cortical nuclei, bulk RNA is flat. Cervical Visium (+3.761; PMID:42135512) and Edinburgh cortical endothelium (+3.107, p=0.00698; PMID:42551425) show sharp induction, whereas Pineda BA4, Omar BA10 capillary/artery, and Barretto lumbar endothelium are null."),
                    ("Postmortem BA46 Iso-Seq vs. Antemortem CSF Limits", "Postmortem NYGC BA46 Iso-Seq (GSE315972, n=6 vs 2) detects canonical sST2 at 24.03 CPM across 6/6 ALS versus 0.00 CPM for ST2L, unadjusted for terminal hypoxia. Antemortem tryptic CSF MS sits below LOQ, and isoform-blind Olink CSF is null (-0.05 NPX, p=0.856; PMID:42698373)."),
                    ("Mandatory Nocturnal-Hypoventilation Confounding Guard", "Pulmonary mechanical strain and ventilation elevate sST2 3-20x (PMID:30562096; PMID:40402026), and FVC >= 80% does not rule out nocturnal hypoventilation (PMID:41635251). Validation requires overnight-oximetry-verified normoxic CSF Simoa plus ventilation-matched microvessel ddPCR."),
                ],
                "tables": [
                    {
                        "caption": "Multi-Cohort Neurovascular, Long-Read & Biofluid Concordance",
                        "cols": ["Cohort / Study", "Cell Type / Biofluid", "Effect & Significance", "Confounder / Caveat"],
                        "rows": [
                            ["Zhang 2026 (PMID:42135512)", "Cervical 55-µm Visium (n=14/18)", "+3.761 log2FC (MAST FDR=1.85e-9)", "Multicellular spots; within-donor pseudoreplicated"],
                            ["Petrescu 2026 (GSE290359)", "BA39/44/46 Endothelial (n=28)", "+3.107 log2CPM (Welch p=0.00698)", "21 sALS vs 7 Ctrl; XIST/UTY sex-verified"],
                            ["Omar 2025 (PMID:40087396)", "BA10 Vascular (n=20 vs 20)", "Cap +1.07 (p=0.19) · Vein +1.66 (q=0.30)", "Pan-ND mean log2CPM: FTD 6.98 > AD 6.23 > ALS 5.15"],
                            ["Pineda & Barretto", "BA4 Vascular / Lumbar Endo", "+0.075 (p=0.918) / -0.999 (p=0.494)", "PMID:38521060; GSE330130 coroner-control confounded"],
                            ["NYGC BA46 Iso-Seq (GSE315972)", "Bulk frontal long-read (n=6 vs 2)", "sST2 24.03 CPM (6/6) · ST2L 0.00", "Unadjusted for terminal hypoxia; bulk depth-limited"],
                            ["Pan 2026 Olink (PMID:42698373)", "Antemortem CSF / Plasma", "CSF -0.05 (p=0.86) · Plasma +0.41", "Pre-symptomatic UKB -0.07 (p=0.17); isoform-blind"],
                        ],
                    }
                ],
                "audit_notes": [
                    ("Additional Null Vascular, Spatial & CSF Proteomics Audits", "Bulk NYGC cortex (N=67, p=0.651) and Prudencio frontal-cerebellar (N=15/18, p=0.660) are flat. Omar 2025 artery is -0.269 (p=0.841; Capillary q=0.765; controls 2.64-3.15 across n=42 inCITE-seq). Barretto 2026 LSC (DOI:10.64898/2026.07.24.740361, GSE330130, preprint; 11 ALS vs 9 Ctrl) localizes IL1RL1 to Ven/Cap Endothelial (22.03% vs 25.74%, p=0.769) and Pericytes (32.07% vs 19.25%, p=0.216). Verbatim donor-overlap audit further shows Barretto LSC shares ALS donors SD004/16 with Edinburgh DS_EDIN_PB (CGND-HRA-02749_BA44, PMI=93.0 h) and NEUDM397JGD with NYGC DS001_META (7 libraries, PMI=6.0 h). Barretto LSC also carries near-complete bank and ~3x median PMI confounding (NEU* ALS 6-22 h + 1 SD004/16 vs 7 NY7* 21-56 h + 2 NEU* Controls; coroner-control Fisher p=4.64e-4) plus within-ALS Oligo APOE glial soup (r=+0.838/+0.862). Arterial (1.23% vs 2.38%) and Perivascular Microglia (0.00% vs 0.36%) are silent alongside null M1 L5 Visium (+0.984, p=0.195). Pineda BA4 (16 vs 16 Endo/Mural, PMID:38521060) is null in Endo (+0.335, p=0.749) and Mural (+0.660, p=0.480) despite 3.96x/2.44x higher SALS nuclear capture, while BA4 Oligo shows a UMI/nucleus drop (p=0.0219) anti-correlated with SoupScore (rho=-0.8369). Takeuchi 2026 M1 (PMID:41218062) Endothelial_1 (21.34% vs 29.64%, p=0.688) and underpowered Pericyte_1 (n=6 vs 4, p=0.100) are likewise null. Zelic 2025 cervical endothelium (8 vs 4) shows 1.85x capillary loss (0.125 to 0.067), 13.9x ACKR1 venular surge (23.9 to 333.2 CPM), and oligo ambient soup. Liao 2026 (PMID:42864685) has 0 IL1RL1 mentions (untested). Complete-covariate NYGC spinal HC3 OLS (cervical n=193, lumbar n=177) leaves bulk IL1RL1 null (cervical +0.099 p=0.851; lumbar +0.801 p=0.092) amid spinal IL33 surge (p=6.72e-11). In the same NYGC cords, severe endothelial CLDN5 loss (-0.889/-0.745) collapses spinal BSG under +CLDN5_only (p=0.3836/0.9709) while amplifying IGFBP7 against fibrotic COL1A2 (lumbar r=+0.6031), and CSF proteomic subtypes remain a unimodal BCSFB continuum (Hartigan dip p=0.292-0.859)."),
                    ("Iso-Seq Short-Class Breakdown & Below-LOQ MS Cohorts", "In GSE315972, the 3-isoform short soluble aggregate reaches 26.82 CPM vs 0.79 CPM in 1/2 controls (adding ENST00000409584.5 and NMD ENST00000427077.1). Humphrey 2023 spinal sQTLs (PMID:36482247) map only to proximal shared Exons 1-8. Untargeted CSF DIA/SWATH-MS cohorts sit below LOQ (Trautwig 2025 N=259 PMC12082929: 0 detected; Dellar 2025 PMID:39548852; Roca-Pereira 2026 n=28 vs 15 PMID:41776751). Pan 2026 plasma elevation (+0.41 NPX, p=4.63e-4, FDR=0.00464) shows null survival (HR=1.15, p=0.221)."),
                ],
            },
            {
                "key": "modality",
                "num": "04",
                "pillar": "Right Modality & Exposure",
                "title": "Neurovascular-Shuttled RNA vs. Sweeping Biologic Backup",
                "status": "Partial · Capillary Shuttle Gate",
                "tone": "gate",
                "bluf": "Systemic pan-ST2 antibodies block protective Treg ST2L and naked IT ASOs miss brain capillaries; accordingly, EALS-007 prioritizes shuttled cytoplasmic sST2 siRNA or Zone 1 PAS SSO while banning nuclear gapmers.",
                "metrics": [
                    ["Primary Modality", "IT shuttled cytoplasmic sST2 3'-UTR siRNA"],
                    ["Alt Primary", "Zone 1 Intron-8 PAS 2'-MOE SSO (Win #1)"],
                    ["Prohibited Approaches", "Nuclear gapmers & Zone 2 Exon-8 5'SS"],
                    ["Backup Constraint", "Cys327 unpaired thiol & SLC3A2 (-SKEDF)"],
                ],
                "bullets": [
                    ("Why Pan-ST2 Antibodies & Naked Intrathecal ASOs Fail", "In PDB 4KC3 (PMID:23980170), all IL-33 contacts are shared between sST2 and ST2L, so pan-ST2 antibodies (e.g., astegolimab; PMID:42150581) block Treg ST2L. Meanwhile, unconjugated IT 2'-MOE ASOs miss brain capillaries (PMID:37188501), and IV delivery faces a 140.08 TPM GTEx Lung sink."),
                    ("Primary Shuttled Cytoplasmic siRNA & Zone 1 PAS SSO", "Contingent on pathogenic sST2 confirmation, EALS-007 prioritizes low-dose IT CD98hc/TfR1-shuttled cytoplasmic sST2 3'-UTR siRNA (PMID:37598178; PMID:39141703) or Zone 1 Intron-8 PAS steric SSO Window #1 (sparing ST2L). Nuclear RNase H1 gapmers and Zone 2 Exon-8 5'SS masking are strictly prohibited."),
                    ("Backup Sweeping Biologic Requires Cys327 & SLC3A2 Checks", "In PDB 4KC3, Cys327 in sST2's 324-SKECF-328 tail is an unpaired 11th thiol susceptible to adducts or dimers. Endothelial SLC3A2 (-SKEDF) also shares a 4/5 C-terminal match, keeping an intact-FcRn sweeping mAb strictly backup."),
                ],
                "tables": [
                    {
                        "caption": "IL1RL1 / sST2 Modality Trade-Off Comparison",
                        "cols": ["Modality", "Target Site / Mechanism", "ST2L Treg Safety", "Key Translational Gate"],
                        "rows": [
                            ["IT Shuttled siRNA (Primary)", "Cytoplasmic sST2 3'-UTR (CD98hc / TfR1)", "Spares nuclear/mature ST2L", "Capillary endothelial delivery (PMID:37598178 / 39141703)"],
                            ["Zone 1 PAS SSO (Alt Primary)", "chr2:102346045-102346062(+) Window #1", "Redirects away from sST2 PAS", "Capillary shuttle needed; Caution: 1 two-mismatch hit <=25 bp from splice site"],
                            ["Sweeping mAb (Backup)", "Intact-FcRn pH-dependent 324-SKECF-328", "Isoform-unique 5-aa C-tail", "Cys327 +119/+305 Da adducts & SLC3A2 (-SKEDF) check"],
                            ["Pan-ST2 mAb / Nuclear Gapmer", "Shared D1-D3 / Intron-8 pre-mRNA (Zone 2)", "FAILS: ablates protective ST2L", "Prohibited (astegolimab NCT05037929 / NCT05595642)"],
                        ],
                    }
                ],
                "audit_notes": [
                    ("Delivery Precedents, Disulfide Geometry & Genomic Coordinates", "Astegolimab COPD Phase 2b (NCT05037929) and Phase 3 ARNASA (NCT05595642, missed p=0.068; Papi et al. 2026, PMID:42150581) illustrate pan-ST2 blockade. In PDB 4KC3 (resolved aa 21-317), all 10 D1-D3 cysteines form 5 disulfides (2.03-2.05 A), leaving Cys327 vulnerable to S-cysteinylation (+119 Da), S-glutathionylation (+305 Da), and homodimerization; GENCODE v46 scanning across 89,484 transcripts flags SLC3A2 (-SKEDF) as sole 4/5 match. Shuttle and CNS siRNA precedents span CD98hc/SLC3A2 (PMID:37598178; PMID:39979268, scale-bar erratum PMID:41986322), monovalent TfR1 (PMID:39141703), and C16-siRNA (PMID:35654979). Mature sST2 3'-UTR spans chr2:102343416-102346100(+), Zone 1 PAS spans chr2:102346035-102346125(+) (Window #1 sits 12 bp upstream of ATTAAA PAS 102346074-102346079 and 38 bp from polyA cleavage 102346100), and prohibited Zone 2 Exon-8 5'SS spans chr2:102343400-102343435(+)."),
                ],
            },
            {
                "key": "patient",
                "num": "05",
                "pillar": "Right Patient",
                "title": "Oximetry-Controlled Biomarker Gate & Treg Combination Path",
                "status": "Pre-Validation · 3-Step Gate",
                "tone": "gate",
                "bluf": "Before any lead generation, EALS-007 requires normoxic CSF Simoa stratification (ruling out nocturnal hypoxia), microvessel isoform ddPCR, and human iPSC tri-culture proof of a pathogenic IL-33 sink.",
                "metrics": [
                    ["Clinical Biomarker Gate", "n>=80 oximetry-normoxic (FVC>=80%) vs hypoxic"],
                    ["Tissue Isoform Gate", "n>=25 ALS vs 20 Ctrl microvessel ddPCR"],
                    ["Functional Direction Gate", "iPSC neurovascular-microglial tri-culture"],
                    ["Immune Pairing", "Mechanistic companion to low-dose IL-2 (EALS-031)"],
                ],
                "bullets": [
                    ("Oximetry-Verified Normoxic Clinical Stratification", "Measure paired antemortem CSF Simoa soluble sST2 and free IL-33 in overnight-oximetry/capnography-verified normoxic non-NIV sporadic ALS (supine/upright FVC >= 80%) versus nocturnal-hypoxic/NIV ALS to isolate pre-hypoxic CNS sST2 excess."),
                    ("Microvessel Isoform & Functional Directionality Gates", "Pair clinical CSF stratification with ventilation-matched CNS microvessel/pericyte sST2 versus ST2L ddPCR and ALS-CSF-exposed human iPSC neurovascular-microglial tri-cultures confirming sST2 knockdown relieves a pathogenic IL-33 sink without destabilizing the BBB."),
                    ("Mechanistic Synergy with Low-Dose Aldesleukin (EALS-031)", "If pathogenic perivascular sST2 decoy excess is confirmed alongside BioVendor-bridged CSF pNfH (EALS-031), clearing CNS sST2 restores endogenous IL-33 availability to ST2L+ meningeal/CNS regulatory T cells."),
                ],
                "audit_notes": [
                    ("Go/No-Go Biomarker Coupling", "No lead generation proceeds if CSF sST2 elevation is confined to nocturnal-hypoxic/NIV ALS, if isolated microvessels show protective ST2L induction rather than sST2, or if sST2 knockdown worsens BBB tight-junction integrity in tri-culture."),
                ],
            },
        ],
    },
}
