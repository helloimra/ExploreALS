"""Translational Monograph Standard v3.1 (5Rs + Open Targets + Script/Checksum Provenance) — Part 2: #1 C001, #2 C002, #22 C007 (Tier 3 Deep-Dive)."""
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
            ("GENCODE v46 Scan Prior", "Lead Window #2 Caution (0 exact/1-mm/wobble mRNA hits, 0 50bp-SS 1-mm, 0 bulges; 4 25bp-SS 2-mm, DNA AVI=23.1)"),
        ],
        "verdict_box": {
            "pass_gate": (
                "- Preclinical Toxicology & NHP Biodistribution: Single-agent UNC13A Window #2 completes dedicated single-agent ICH M3(R2) GLP intrathecal toxicology (standalone qualification independent of LY4256984/TRCN-1023) and establishes NHP cervical (C3–C5 phrenic) & BA4 Betz parenchymal splice-rescue EC80 curves (verifying <=3 mg lumbar-to-BA4 rostral delivery and absence of 178-bp upstream cryptic 3'SS shunting at chr19:17642591, PMID:35197626).\n"
                "- Three-Layer Phase 1b PK/TE/PD: Strand-specific CSF PK, L1CAM+/ATP1A3+ NDEV pre-amplified dPCR/Nanopore with ISEV EV controls (PMID:38158550) + CSF synaptic secretome NPTX2/VGF/SNAP25 target engagement, and >=16–24 wk post-loading CSF pNfH/NfL PD accounting for ANQUR 3 mg vs 10 mg dissociation ahead of pivotal CONQUR.\n"
                "- Genotype-Stratified Combination Dosing: Factorial, genotype-stratified randomization (2-plex vs. 3-plex across rs12973192/rs12608932 genotypes, targeting 6–9 mg total intrathecal ASO dose at <=3 mg/strand while classifying unvalidated 24–48 mg 3-plex loads as a hazard) rescues all junctions >=65% without saturating <1–2% endosomal escape or triggering Ca2+/Mg2+-chelation, TLR9, or DRG toxicity."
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
                ("Presynaptic Vesicle Priming Failure", "Munc13-1 loss collapses glutamatergic neuromuscular synaptic transmission"),
                ("Lead Steric SSO (Window #2)", "chr19:17642537-17642554(-) masks 128-bp cryptic 3'SS; genotype-stratified multiplex"),
            ],
            "trap_title": "ASSAY, INTRON-31 CEILING & GENOTYPE CAUTION: Read-Length Bias, ~58–62% WT Cap & A/A Susceptibility",
            "trap_desc": "In NYGC GSE153960, 100-bp NovaSeq misses UNC13A CE 3.89x versus 125-bp HiSeq (p=3.38e-4). Under severe TDP-43 KD and LSV independence [MODEL_PRIOR], downstream Intron-31 retention (dPSI=+0.354; source MAJIQ 'FDR' p_d_psi_0.05=1.82e-15; Exon 31–32 PSI drops from 0.791 to 0.461) caps Intron-20-only ASO mRNA near 46.1–55.6% raw PSI, or ~58.3–61.6% of WT baseline. This ceiling remains above Keuss 2026's >30% in vitro cellular rescue boundary (PMID:43015463; cf. ~25% STMN2 boundary in Baughn 2023, PMID:36927019, both model-specific preclinical benchmarks rather than validated human clinical thresholds), while A/A (~43% non-Finnish Europeans) informs stratification rather than exclusion.",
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
                {"lbl": "Keuss 2026 in vitro MN eEPSC/MEA boundary (PMID:43015463)", "stat": ">30% Munc13-1 (model-spec.)", "p": "cf. ~25% STMN2", "tag": "MEASURED"},
                {"lbl": "Intron-20-only ASO ceiling (severe KD: raw vs WT-normalized)", "stat": "46.1–55.6% (~58–62% WT)", "p": "Exon 31–32 0.461", "tag": "MODEL_PRIOR"},
                {"lbl": "Spillman C9-FTD CE junction detection (n=20, PMID:42789089)", "stat": "6/10 vs 0/10 Ctrl", "p": "p=0.0108", "tag": "MEASURED"},
                {"lbl": "NYGC 125bp HiSeq vs 100bp NovaSeq CE bias (n=201, GSE153960)", "stat": "OR = 3.89x (30.9% vs 10.3%)", "p": "p=3.38e-4", "tag": "MEASURED"},
                {"lbl": "AlphaGenome rs12973192 DLPFC DNA-variant splice quantile", "stat": "q = 0.989 (AVI=8.90)", "p": "GWAS sQTL", "tag": "MODEL_PRIOR"},
            ],
        },
        "sig_fig": {
            "kind": "locus_sso",
            "title": "GRCh38 UNC13A Intron 20–21 Cryptic Exon, GWAS Risk SNPs & SSO Walk (chr19, -)",
            "caption": "1-based GRCh38 locus map centered on starred Lead Window #2 at chr19:17642537-17642554(-) (CpG=0; zero <=1-mm/wobble/bulge reference hybridization, Caution on 25bp-SS 2mm=4, 107 bp upstream of rs12973192) and Pass-Clean 19-mer backup Window #4 at chr19:17642553-17642571(-) (0 hits across all tiers, CpG=1 requiring 5mC). Fourteen kilobases downstream at chr19:17628338-17629239, TDP-43 Intron-31 retention (dPSI=+0.354) implies a [MODEL_PRIOR] 46.1–55.6% raw (~58.3–61.6% WT-normalized) Intron-20-only mRNA ceiling under severe TDP-43 KD, above Keuss 2026's >30% in vitro cellular boundary (human clinical threshold unproven).",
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
            ("Restoration on Constrained Gene", "MITIGATED", "gnomAD v4.1 MANE pLI = 1.000, LOEUF = 0.389 (61/194.0 LoF; Open Targets / gnomAD v4.1.1 LOEUF = 0.344; biallelic LoF causes fatal synaptic encephalopathy PMID:27648472; SSO restores WT)"),
            ("Dividing-Line Context (DepMap)", "GATE", "Mean Chronos = -0.043 in dividing cancer lines (which lack synapses; canonical splicing preservation mandatory)"),
            ("CNS Specificity & IT Delivery", "LOW", "Strictly neuronal presynaptic expression; IT 2'-MOE restricts exposure to CNS"),
            ("GENCODE v46 Reference Hybridization", "GATE", "CAUTION on Window #2 under <=25bp 2-mm == 0 rule (spliced mRNA 0 exact/1-mm/wobble, 50bp-SS 1mm=0, bulge=0, 0 PC 18-mer hits; 25bp-SS 2mm=4); empirical PS protein-binding, TLR9, DRG & 178-bp upstream 3'SS checks required"),
            ("Polymorphism Masking (gnomAD v4)", "LOW", "Window #2 starts 107 bp upstream of rs12973192 (106 intervening bases), ensuring genotype-agnostic binding"),
        ],
        "struct_note": "Munc13-1 (Q9UPW8) MUN domain catalyzes SNARE syntaxin-1 opening; pairs with C006 (excitability) and C002 (axonal outgrowth) via genotype-stratified multiplex testing across rs12973192/rs12608932 genotypes.",
        "sections": [
            ("Right Target: Disease Mechanism & Human Genetics", "UNC13A (ENSG00000130477, gnomAD v4.1 MANE LOEUF = 0.389; Open Targets / gnomAD v4.1.1 LOEUF = 0.344) is the strongest genetically supported TDP-43 cryptic-splicing target in ALS:\n\n- GWAS Risk Alleles & A/A Susceptibility: Risk alleles rs12608932-C (van Rheenen et al. 2021, PMID:34873335, P=3.0e-25; Open Targets p=4.04e-25 across 6 catalog studies) and cryptic-exon-internal rs12973192-G weaken TDP-43 repression and potentiate Intron 20–21 cryptic exon inclusion with NMD loss of presynaptic Munc13-1. Severe nuclear TDP-43 depletion nonetheless triggers cryptic splicing in A/A homozygotes (~43% in gnomAD v4 non-Finnish Europeans vs. ~35–38% in European ALS cohorts; Brown et al. 2022, PMID:35197628; Ma et al. 2022, PMID:35197626).\n- Human Neuronal Synaptic Rescue: Keuss et al. 2026 (Nature, PMID:43015463, DOI:10.1038/s41586-026-11256-2) evaluated HaloTDP human cortical iNeurons (rs12608932 A/A, rs12973192 C/C) and human iPSC spinal motor neurons (rs12608932 A/C and C/C). CRISPR deletion of the Intron-20 cryptic exon (~75% protein recovery) or 18/21-nt 2'-O-MOE steric ASOs (~35.8% full-length splicing, ~62.2% protein, Fig. 3c,f) restored presynaptic UNC13A, mEPSC frequency, evoked AMPA eEPSCs, and MEA network synchrony (Fig. 4c–e p=0.052 on one pooled MN electrophysiology sub-panel; postsynaptic mEPSC amplitude reduction remained unrescued). The observed >30% in vitro cellular synaptic rescue boundary parallels Baughn et al. 2023's ~25% STMN2 regeneration boundary (PMID:36927019), both representing model-specific preclinical benchmarks rather than validated clinical thresholds.\n- Independent Splicing & Intron-31 Ceiling: Intron-20 UNC13A rescue acts independently of STMN2 polyadenylation (C002), KCNQ2 Exon-5 skipping (C006), and downstream UNC13A Intron-31 retention. In Brown MAJIQ data, Intron-31 retention rises from PSI 0.097 to 0.444 (dPSI=+0.3543, source MAJIQ 'FDR'=1.82e-15), cutting Exon 31–32 canonical splicing from 0.791 to 0.461 and implying a [MODEL_PRIOR] 46.1–55.6% raw PSI (~58.3–61.6% of WT baseline) Intron-20-only ASO mRNA ceiling under severe CRISPRi TDP-43 KD."),
            ("Right Tissue: Human CNS Pathology & Biomarkers", "Postmortem RNA-seq, subcellular proteomics, and CSF vesicle assays guide tissue and biofluid measurement:\n\n- Read-Length Bias, Compartment Decay & FTLD-TDP-C Proteomics: Re-computing NYGC postmortem RNA-seq (GSE153960) showed 100-bp NovaSeq under-detects UNC13A cryptic junctions 3.89-fold versus 125-bp HiSeq (p=3.38e-4), while lumbar cord mRNA depletion (-0.355 log2FC, 95% CI -0.554 to -0.157, p=7.38e-4) emerges after GC and cell-composition adjustment. Postmortem proteomics confirms cortical synaptosome Munc13-1 loss in C9-FTD (1/10 FTD-MND; -0.250 log2FC, p=0.0502, n=20; Spillman et al. 2026, PMID:42789089, PXD083082) and independent FTLD-TDP-C temporal cortex DIA depletion (-0.302 log2FC, p=4.20e-5; Miedema et al. 2025, PMID:40713859). Matching an internal-NMD cryptic cassette regime, sorted TDP-43-low homogeneous Exc_LINC00507 cortical excitatory nuclei show flat pre-NMD UNC13A nuclear retention (+0.014, paired p=0.843, exact sign-flip p=0.836 across n=8 QC-passing paired donors; pooled Exc_Neurons +0.162 reflects L2/3 layer-composition shift; Ruf et al. 2026, PMID:41803120). Cytoplasmic and axonal collapse follows in depth-filtered TDP-43-KD i3Neuron compartments (Soma -0.382, p=0.00168; Neurite -0.734, p=0.00100; Dargan et al. 2025, GSE299341, PMID:40737092).\n- Phase 1b NDEV, HDGFL2 Assay Attribution & Synaptic Secretome Strategy: Unfractionated lumbar CSF EVs sit in the late-cycle RT-qPCR (Cq>35) and Poisson-limited (<3–10 copies/mL) ddPCR regime. Moreover, CSF pNfH showed inverse dose dissociation in QRL-201 ANQUR data (3 mg Day-197 -46% drop vs. ~5% at 10 mg, with Day-421 10 mg-to-3 mg ongoing OLE as of Nov 2026 -36% plasma NfL co-driven by washout, remodeling lag, and 41/52 attrition ahead of CONQUR). Phase 1b therefore pairs strand-specific CSF PK bridged to NHP splicing with L1CAM+/ATP1A3+ NDEV pre-amplified dPCR/Nanopore (with ISEV EV controls, PMID:38158550), CSF synaptic secretome (NPTX2/VGF/SNAP25) target engagement, and >=16–24 week post-loading pNfH/NfL PD. Endogenous living-CSF cryptic HDGFL2 assays anchor on Irwin et al. 2024 (Nature Medicine, PMID:38278991), distinct from the Citrano/Petrucelli 2026 autopsy frontal-cortex LP087 assay (Cell Rep Med, PMID:42854693; robustly positive in FTLD-TDP/FTLD-MND, whereas pure-MND frontal cortex adjusted p=0.114 and AUC=0.591 reflect frontal sparing vs. BA4/cord, with CSF tested by spike-in only)."),
            ("Right Modality & Exposure: Pharmacology, Delivery & Clinical Trials", "Specific rescue requires intrathecal 2'-MOE steric splicing modulation within an active clinical and patent landscape:\n\n- Clinical ASO Trials & Patent Estate: Two clinical ASO programs span four registry protocols as of Nov 2026: Lilly/QurAlis LY4256984/QRL-204 (EXCEED parent basket NCT07100119, substudy NCT07571174, and open-label maintenance period NCT07571200) and Trace Neuroscience TRCN-1023 (Phase 1/2 FUNCtion ALS NCT07674667, recruiting n=30 as of Nov 2026, plus China investigator-initiated LAUNCH ALS). Published 2'-MOE ASOs in humanized hUNC13A mice (Keuss et al. 2026) sit alongside patent estates from UCL (WO2022122872A1), Stanford (WO2022216759A1 / CA3213590A1 Table 7B ASO-121 and ASO-132 containing Window #2 and Window #1), Roche (CA-repeat WO2022018187A1 / US12084657B2), and Takeda (WO2025186619A1 / US20250283083A1). Ionis US20240301415A1 Compound 1616106 (SEQ ID NO: 86) is an exact 18-mer match to Window #2 with SH-SY5Y cryptic-RNA (38%) and canonical-RNA (84%) rescue.\n- Gene-Therapy & Upstream Comparators: Preclinical AS-241, upstream SYF2 spliceosome ASO (PMID:36736291), VectorY AAV anti-TDP-43 VTx-002, and dual STMN2+UNC13A U7 snRNA platforms (UCL/KCL WO2023237638A1; Mehta et al. 2025, PMID:41394711; UCSD SURF-sg1/sg2, Gomberg et al. 2025, PMID:41573891, preprint) avoid multi-oligo dosing via nuclear Sm-ring RNP engagement, but face irreversible adult intrathecal AAV transduction and DRG immunogenicity limits.\n- Lead GRCh38 Window #2 & Pass-Clean Backup Window #4: Window #2 at chr19:17642537-17642554(-) (modeled Tm ~64C, DNA-variant AVI=23.1, 107 bp upstream of polymorphic rs12973192) passed WT AlphaGenome safety and Kozareva core neuronal TDP-43 CLIP parity, as do UNC13A Windows #1–#3 (100% WT-neutral and CLIP-free). It is paired with Pass-Clean 19-mer backup Window #4 at chr19:17642553-17642571(-) (0 hits across all off-target tiers, Tm=62.64C, max AVI=23.1, CpG=1 requiring 5-MeC, WT-neutral). Both windows reflect in silico GENCODE v46 reference-hybridization selection within the canonical 3'SS hotspot (chr19:17642541) rather than claiming potency superiority or freedom-to-operate, requiring empirical 1-nt microwalk suppression of both the 128-bp CE 3'SS and the 178-bp upstream cryptic 3'SS (chr19:17642591, PMID:35197626) plus Ca2+-oscillation, TLR9, and DRG safety."),
            ("Right Patient: Patient Stratification & Combination Design", "Evaluates factorial, genotype-stratified randomization comparing 2-plex (KCNQ2 C006 + STMN2 C002) vs. 3-plex (+UNC13A C001; noting Chi et al. 2024 Les Turner ALS Symposium Poster 24 proposed co-targeting UNC13A, STMN2, and KCNQ2 via spherical nucleic acids) across both rs12973192-G/rs12608932-C risk carriers and A/A homozygotes.\n\n- Dose Margin & Preclinical Qualification: Target a total intrathecal ASO dose of EC80 <=3 mg/strand (6 mg 2-plex to 9.0 mg equimolar 18-bp 3-plex Q8W–Q12W, calibrated to ANQUR 3 mg vs. 10 mg pNfH dissociation), noting that single-agent nusinersen (12–50 mg, PMID:41634391) and tofersen (100 mg, PMID:36129998) tolerate higher single-ASO IT masses while unvalidated 24–48 mg 3-plex loads are classified as a radiculotoxicity hazard. Progression requires dedicated single-agent ICH M3(R2) GLP NHP IT toxicology, C3–C5 and BA4 splice rescue, and <1–2% endosomal-escape competition curves."),
        ],
    },
    "C002": {
        "subtitle": "Promoted Intrathecal Steric SSO (Window #2) Masking Proximal STMN2 Exon-2a (+8..+25) to Suppress Cryptic 3'SS & Premature Polyadenylation",
        "ident": [
            ("Gene / HGNC", "STMN2 (HGNC:10577)"), ("MANE", "ENST00000220876 (+)"), ("UniProt", "Q93045 (SCG10, 179 aa)"),
            ("Clinical Benchmark", "QRL-201 CONQUR IND / NCT05633459 · BIIB147"), ("Promoted SSO", "Window #2 chr8:79616829-79616846(+)"),
            ("IDG TDL · Modality", "Tbio (Pivotal IND ASO) · Intrathecal 2'-MOE SSO"),
        ],
        "grades": [
            ("Human Pathology & CONQUR IND", "NYGC lumbar -0.771; QRL-201 ANQUR DRF (N=52) / OLE (N=41) + 16 Nov 2026 CONQUR IND (sponsor disclosure; CT.gov unposted as of Nov 2026)"),
            ("Ribo-seq, NMJ & Parallel Axons", "Ribo-seq -2.924; Matson 2026 TIRF/NMJ [PREPRINT]; Baughn 2023 PMID:36927019; Beccari 2025 PMID:40392845"),
            ("GENCODE v46 Scan Prior", "Lead Window #2 Caution (0 exact/1-mm/wobble mRNA hits, 0 50bp-SS 1-mm, 0 bulges; 2 25bp-SS 2-mm, DNA AVI=20.86)"),
        ],
        "verdict_box": {
            "pass_gate": (
                "- Combinatorial Axonal Additivity: Demonstrate Bliss or Loewe additivity or synergy on axon outgrowth and NAD+ preservation when combining STMN2 Window #2 SSO with sub-IC80 allosteric SARM1 octamer stabilization (S06) in axotomized TDP-43-KD human iPSC-MNs, testing 1.0x parallel Bliss protection against the illustrative ~2–7x MWC scenario [MODEL_PRIOR].\n"
                "- Preclinical Toxicology & NHP Biodistribution: Dedicated single-agent ICH M3(R2) GLP intrathecal toxicology & NHP cervical (C3–C5) / BA4 Betz splice EC80 bridging (checking <=3 mg lumbar-to-BA4 rostral delivery).\n"
                "- Three-Layer PK/TE/PD & Combination Dose Safety: Strand-specific CSF PK, L1CAM+/ATP1A3+ NDEV tSTMN2 dPCR/Nanopore + ultrasensitive soluble SCG10 target engagement, >=16–24 wk post-loading CSF pNfH/NfL PD, and factorial 6–9 mg (<=3 mg/strand) total intrathecal ASO dose / DRG / Ca2+ / uptake safety (classifying unvalidated 24–48 mg loads as a radiculotoxicity hazard)."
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
            "trap_title": "COMBINATORIAL & PD CAUTION: Parallel Stmn2/Sarm1 Genetics & ANQUR 10 mg-to-3 mg OLE (Ongoing as of Nov 2026)",
            "trap_desc": "Krus et al. 2022 (PMID:35767949) showed Stmn2 acts in parallel to Sarm1 in mice, while Beccari et al. 2025 (PMID:40392845) added NMNAT2 transport and tubulin-independent roles. In QRL-201 ANQUR (N=69: completed N=52 DRF + ongoing N=41 3 mg OLE as of Nov 2026; CONQUR IND 16 Nov 2026; sponsor disclosure, CT.gov results unposted as of Nov 2026), Day-197 CSF pNfH fell -46% versus baseline at 3 mg versus ~5% at 10 mg. Day-421 10 mg-to-3 mg OLE NfL (-36% vs. baseline) co-reflects washout, remodeling lag, and 41/52 attrition.",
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
            "caption": "Coordinate-only starred Lead Window #2 at chr8:79616829-79616846(+) (modeled Tm ~64C, CpG=0, DNA AVI=20.86) masks +8..+25 bp inside Exon-2a to suppress cryptic 3'SS recognition and downstream PAS usage (cf. Baughn et al. 2023, PMID:36927019) with zero <=1-mm/wobble/bulge GENCODE v46 reference hits (Caution on 25bp-SS 2mm=2). It is paired with Pass-Clean 19-mer backup Window #4 at chr8:79616821-79616839(+) (0 hits across all tiers, higher Tm=73.65C, CpG=1 requiring 5mC).",
            "strand": "+", "chrom": "chr8", "win_lo": 79611000, "win_hi": 79637000,
            "zoom_lo": 79616800, "zoom_hi": 79617060,
            "iv_notes": {
                "2": "Lead: Tm=64C, CpG=0 (25bp-SS 2mm=2)",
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
            ("Restoration on Constrained Gene", "MITIGATED", "gnomAD v4.1 MANE pLI = 1.000, LOEUF = 0.250 (2/25.1 LoF; Open Targets / gnomAD v4.1.1 LOEUF = 0.261); restores endogenous SCG10"),
            ("Peripheral / DRG Expression Check", "GATE", "Dividing-line Chronos = -0.047, but STMN2 is expressed in peripheral sympathetic/autonomic & DRG neurons, requiring IT DRG/autonomic monitoring"),
            ("ANQUR Ph1 & Pivotal CONQUR IND", "GATE", "QRL-201 ANQUR (N=69: completed N=52 DRF with 0 DRF SAEs; ongoing N=41 3 mg OLE as of Nov 2026) + 16 Nov 2026 CONQUR IND (sponsor disclosure; CT.gov results unposted as of Nov 2026; validates target, not Window #2 oligo)"),
            ("GENCODE v46 Reference Hybridization", "GATE", "CAUTION on Window #2 under harmonized <=25bp 2-mm == 0 rule (spliced mRNA 0 exact/1-mm/wobble, 50bp-SS 1mm=0, bulge=0, 0 PC 18-mer hits; 25bp-SS 2mm=2); empirical PS protein-binding & TLR9 screens required"),
            ("Biophysical Melting Window", "LOW", "Window #2 modeled Tm ~64C avoids Window #1's hyper-stable ~74C self-dimerization risk"),
        ],
        "struct_note": "SCG10 (Q93045, 179 aa) carries an N-terminal palmitoylated Golgi/vesicle membrane anchor and tubulin-binding stathmin repeats. It promotes plus-end microtubule dynamicity and catastrophe while suppressing runaway tubulin polymerization to sustain post-stress axonal regeneration and NMJ resilience (10.64898/2026.11.07.764673, preprint), alongside tubulin-dimer-independent axonal regeneration and NMNAT2 vesicular co-transport (Beccari et al. 2025, PMID:40392845) in parallel with SARM1 signaling (PMID:35767949).",
        "sections": [
            ("Right Target: Causal Biology & Human Genetics", (
                "- Cryptic Polyadenylation Penetrance: STMN2 (ENSG00000104435, gnomAD v4.1 MANE LOEUF = 0.250; Open Targets / gnomAD v4.1.1 LOEUF = 0.261) is the most abundant and penetrant TDP-43 cryptic-polyadenylation loss in human motor neurons (Klim et al. 2019 PMID:30643292; Melamed et al. 2019 PMID:30643298; Bryce-Smith et al. 2025 PMID:41120751: 383/926 ALS-TDP vs 0/750 controls).\n"
                "- Preclinical Rescue Threshold: ~25% in vitro STMN2 rescue restores neurite regeneration and lysosomal trafficking in TDP-43-deficient human motor neurons (Baughn et al. 2023 PMID:36927019, a model-specific preclinical benchmark rather than an established human clinical threshold).\n"
                "- Microtubule & Axonal Biology: SCG10 promotes plus-end microtubule dynamicity and catastrophe while suppressing runaway tubulin polymerization. STMN2 loss impairs post-stress neurite outgrowth and human iPSC-MN–myocyte NMJ resilience via a SARM1-independent pathway (Matson & Holzbaur 2026, preprint, 10.64898/2026.11.07.764673; Krus et al. 2022, PMID:35767949), alongside tubulin-dimer-independent axonal regeneration and vesicular NMNAT2 co-transport deficits (Beccari et al. 2025, PMID:40392845)."
            )),
            ("Right Tissue: Human CNS Pathology & Assay Considerations", (
                "- Spinal Cord, Spatial & Proteomic Depletion: Translational loss in TDP-43-depleted human i3Neurons (-2.924 log2FC Ribo-seq, FDR=1.6e-173; PMID:35197628) replicates across NYGC lumbar bulk cord (-0.771 log2FC, 95% CI -1.110 to -0.433, p=2.47e-5; GSE153960) and DESeq2 non-MT QC-filtered NYGC lumbar Visium ventral horn (beta=-2.048, p=5.09e-4, q=0.0059; neuronal-mass-adjusted beta=-0.777, p=0.00222, n=24 ALS vs. 8 control; GSE330224). Depletion also replicates in paired TDP-43-low sorted cortical excitatory nuclei (Exc_LINC00507 -0.445, exact sign-flip p=0.00781, n=8 paired donors; Ruf et al. 2026, PMID:41803120) and depth-filtered TDP-43-KD i3Neuron compartments (Soma -2.045, p=8.65e-8; Neurite -1.401, p=1.28e-6; Dargan et al. 2025, GSE299341, PMID:40737092). Postmortem FTLD-TDP proteomics corroborates protein loss in Spillman et al. 2026 C9-FTD homogenates (-0.4825 log2FC, p=0.0140, FDR=0.11, n=20; PMID:42789089, PXD083082) and Miedema et al. 2025 FTLD-TDP-C temporal cortex (-0.239 log2FC, p=0.00728; PMID:40713859), alongside GRN-STMN2 mechanistic rescue (Liang et al. 2026, Cell Rep, PMID:43043758).\n"
                "- Cortical tSTMN2 RNA Paradox & Sorted-Nuclei Reconciliation: Whole-gene cortical STMN2 RNA rises in NYGC frontal bulk (+0.318, p=6.29e-6) and unsorted surviving BA4 L5_Exc snRNA (+0.497, p=2.23e-4; Pineda et al. 2024, PMID:38521060), sharply contrasting with sorted TDP-43-low nuclei (-0.445 in homogeneous Exc_LINC00507; -0.634 pooled Exc in Ruf et al. 2026). Ruf 2026 isolates TDP-43-depleted nuclei directly (where Intron-1 premature polyadenylation truncates canonical 3'-end reads), whereas Pineda 2024 aggregates all surviving BA4 L5 excitatory neurons (combining survivor or compensatory upregulation in TDP-43-intact neurons with intron-inclusive 3'-tag capture of non-NMD tSTMN2, which accumulates without translating full-length SCG10)."
            )),
            ("Right Modality & Exposure: CNS PK/PD, Selectivity & Clinical Landscape", (
                "- Clinical & Patent Landscape: Sponsor disclosures for Phase 1 ANQUR QRL-201 (NCT05633459, ClinicalTrials.gov results unposted as of Nov 2026; N=69 total: completed N=52 placebo-controlled DRF at 3 mg/10 mg with 0 DRF SAEs, ongoing N=41 3 mg OLE as of Nov 2026, and 16 Nov 2026 US FDA IND clearance for pivotal CONQUR planned for H1 2027 as of Nov 2026) sit alongside patents from QurAlis (WO2020247419A2; WO2023102242A2) and Harvard/UMass (WO2021195446A2). Adjacent programs include Biogen BIIB147 (HORIZON NCT07855211, recruiting n=69 as of Nov 2026), Ionis/Ludwig (US11833168; WO2019241648A1), upstream SYF2 ASO (PMID:36736291), and VectorY AAV anti-TDP-43 VTx-002. Dual STMN2+UNC13A U7 snRNA platforms include UCL/KCL (WO2023237638A1) and UCSD SURF-sg1/sg2 (Gomberg et al. 2025, PMID:41573891, preprint).\n"
                "- ANQUR Dose-Response & Neurofilament Kinetics: Day-197 CSF pNfH fell -46% versus baseline at 3 mg (p<0.01) versus ~5% at 10 mg. Unreviewed Day-253 10 mg -50% ALSFRS-R slowing versus placebo relied on NEALS (5 Nov 2026) post-hoc exclusion of the top baseline-NfL fast-progressor tertile, while Day-337 3 mg plasma NfL was -31% versus placebo (p=0.07). Day-421 10 mg-to-3 mg OLE plasma NfL (-36% vs. baseline, p=0.01 in 41/52 entrants) co-reflects 10 mg-to-3 mg down-dosing washout of high-bolus PS-ASO radicular/DRG shedding (tominersen/WVE-004 precedent), post-loading STMN2 remodeling lag, and 21.2% OLE attrition without a Day-421 placebo arm.\n"
                "- Target Window #2 & Pass-Clean Backup Window #4: Guided by Baughn et al. 2023 steric Exon-2a rescue principles (PMID:36927019, rASO5), proximal Exon-2a (+8..+25) Window #2 at chr8:79616829-79616846(+) is WT-neutral and CLIP-free, as are STMN2 Windows #1–#3. It is joined by Pass-Clean 19-mer backup Window #4 at chr8:79616821-79616839(+) (0 hits across all tiers, Tm=73.65C, max AVI=23.57, CpG=1 requiring 5-MeC, WT-neutral); these represent in silico GENCODE v46 reference-hybridization selections within the patented Exon-2a hotspot rather than clinical potency superiority or unclaimed IP, contrasting reversible 6–9 mg KCNQ2+STMN2+/-UNC13A ASO dosing against irreversible AAV-U7 (WO2023237638A1). Phase 1b pairs strand-specific CSF PK bridged to NHP splicing with L1CAM+/ATP1A3+ NDEV pre-amplified tSTMN2 dPCR/Nanopore, ultrasensitive soluble SCG10 target engagement, and >=16–24 week post-loading pNfH/NfL PD. Endogenous living-CSF cryptic HDGFL2 assays anchor on Irwin et al. 2024 (PMID:38278991), distinct from Citrano/Petrucelli 2026 autopsy LP087 (PMID:42854693; positive in FTLD-TDP while pure-MND frontal cortex adjusted p=0.114 reflects frontal sparing)."
            )),
            ("Right Patient: Stratification & Combination Positioning", (
                "- Stage 1 Single-Entity Safety & Rostral Reach: Rather than duplicating standalone STMN2 ASOs, this synthesis gates STMN2 Window #2 on Stage 1 ICH M3(R2) single-entity GLP NHP IT tox (zero 21 CFR 312.23(b) right of reference to QRL-201/BIIB147) and C3–C5/BA4 full-length vs tSTMN2 rescue (evaluating <=3 mg lumbar-to-BA4 rostral dilution).\n"
                "- Stage 2 Genotype-Stratified Co-Administration: Evaluates 21 CFR 300.50 genotype-stratified 2-plex versus 3-plex testing across rs12973192/rs12608932 genotypes, targeting a multiplex polyanion/DRG margin of EC80 <=3 mg/strand (6 mg 2-plex to 9.0 mg equimolar 18-bp 3-plex Q8W–Q12W, calibrated to ANQUR 3 mg vs. 10 mg pNfH dissociation). Single-agent nusinersen (12–50 mg, PMID:41634391) and tofersen (100 mg, PMID:36129998) tolerate higher single-ASO IT masses, whereas unvalidated 24–48 mg 3-plex loads are classified as a hazard; combination design also complements parallel oral SARM1 T-lock protection (S06: 1.0x parallel Bliss lower bound to ~2–7x, median ~3x, MWC upper bound) [MODEL_PRIOR]."
            )),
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
            ("Multicellular Spatial & snRNA", "Zhang 55-um Visium spots +3.76 (N=14 donors / 18 sections); Edin Endo +3.11 (n=28: 21 ALS vs. 7 control, p=0.00698, PMID:42551425)"),
            ("3D Cys327 & ASO Atlas", "PDB 4KC3 (PMID:23980170) 10-Cys/5-SS leaves Cys327 unpaired; Mortberg 2023 (PMID:37188501) naked ASO gap"),
            ("Isoform, Oximetry & BBB Role", "Oximetry FVC>=80% CSF Simoa + microvessel ddPCR + iPSC neurovascular-microglial tri-culture directionality check"),
        ],
        "verdict_box": {
            "pass_gate": (
                "- Normoxic Clinical CSF & Microvessel Isoform Verification: Measure antemortem CSF and plasma Simoa sST2 and free IL-33 across n>=80 donors stratified into oximetry/capnography-verified normoxic non-NIV sALS (supine/upright FVC >= 80%, PMID:41635251) versus nocturnal-hypoxic/NIV ALS to control for confounding from 3–20x pulmonary vascular/alveolar mechanical-strain and ventilator-associated sST2 induction (PMID:30562096; PMID:40402026). Pair with ventilation-matched isolated CNS microvessel and pericyte sST2/ST2L ddPCR (n>=25 sALS vs. n>=20 control; PMID:41857656) to confirm pre-hypoxic sST2 decoy excess and resolve Secreted Decoy sST2 versus Membrane ST2L.\n"
                "- Neurovascular Tri-Culture Directionality Check: Human iPSC neurovascular-microglial tri-culture exposed to ALS CSF confirms a pathogenic IL-33 sink rather than a compensatory BBB-tight-junction protective role (PMID:37117777).\n"
                "- Isoform-Selective CNS sST2 Clearance (>=70%): Achieve >=70% CNS sST2 clearance while sparing Treg ST2L and GTEx Lung (140.08 TPM) via low-dose intrathecal neurovascular-shuttled cytoplasmic sST2 3'-UTR siRNA (CD98hc/SLC3A2 PMID:37598178, PMID:39979268; or monovalent TfR1 PMID:39141703; CNS siRNA precedent PMID:35654979). Alternatively, deploy uniform 2'-O-MOE Zone 1 Intron-8 PAS/DSE steric SSO across chr2:102346035-102346125(+), led by Window #1 at chr2:102346045-102346062(+) (0 <=1-mm/wobble hits, Caution on 25bp-SS 2mm=1); nuclear RNase H1 Intron-8 gapmers are prohibited and Zone 2 Exon-8 5'SS at chr2:102343400-102343435(+) is excluded. Retain an intact-FcRn pH-dependent sST2 aa 324–328 SKECF sweeping biologic strictly as backup, verified via Cys327 IP-MS thiol-adduct profiling and SLC3A2 (-SKEDF) counter-screening."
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
                ("Gene-Level Neurovascular Surge", "Cortical endothelial IL1RL1 +3.11 (n=28: 21 ALS vs. 7 control, p=0.00698, PMID:42551425) & 55-um Visium spots +3.76 (N=14 donors / 18 sections)"),
                ("Unresolved Isoform & BBB Role", "Tests endothelial/pericyte (PMID:41857656) Intron-8 PAS sST2 decoy (ENST00000311734.6) vs ST2L & BBB-protective vs decoy role"),
                ("Proposed Perivascular IL-33 Sink", "If pathogenic sST2 predominates (~400 pM Virchow-Robin, modeled; cf. AD PMID:37117777), sequesters IL-33 from ST2L+ Tregs"),
                ("IT Shuttled sST2 siRNA / Zone 1 PAS SSO", "IT CD98hc/TfR1-shuttled cytoplasmic sST2 siRNA or Zone 1 PAS 2'-MOE SSO at 102346045-102346062(+) spares Treg ST2L"),
            ],
            "trap_title": "NUCLEAR GAPMER, EXON-8 5'SS & CYS327 HAZARD: Co-Transcriptional ST2L Loss & Unpaired Thiol",
            "trap_desc": "Nuclear RNase H1 Intron-8 gapmers cleave nascent ST2L pre-mRNA before Exon 8-to-9 splicing, and Zone 2 Exon-8 5'SS masking at chr2:102343400-102343435(+) depletes ST2L. In PDB 4KC3, all 10 D1–D3 cysteines form 5 disulfides, leaving Cys327 in 324-SKECF-328 as an odd unpaired thiol (with 4/5 C-terminal match SLC3A2 -SKEDF), while catalytic sweeping requires intact pH-6.0 FcRn salvage.",
        },
        "ev_matrix": {
            "tracks": [
                {"kind": "log2fc", "tone": "disease_gain", "lbl": "Zhang 55-um Visium Spots (N=14 donors / 18 sections, spot MAST)", "val": 3.761, "stat": "+3.761 log2FC", "p": "MAST FDR=1.85e-9", "tag": "MEASURED"},
                {"kind": "log2fc", "tone": "disease_gain", "lbl": "Edinburgh Cortical Endo (n=28: 21 vs. 7 Ctrl, PMID:42551425)", "val": 3.107, "stat": "+3.107 log2CPM", "p": "p=0.00698", "tag": "MEASURED"},
                {"kind": "log2fc", "tone": "null_or_diluted", "lbl": "Omar 2025 BA10 Capillary Endo (n=20 vs. 20, PMID:40087396)", "val": 1.071, "stat": "+1.071 log2FC", "p": "p=0.194 NS", "tag": "MEASURED"},
                {"kind": "log2fc", "tone": "null_or_diluted", "lbl": "Pineda BA4 Vascular snRNA (n=31, PMID:38521060)", "val": 0.075, "stat": "+0.075 log2CPM", "p": "p=0.918 NS", "tag": "MEASURED"},
                {"kind": "log2fc", "tone": "null_or_diluted", "lbl": "Barretto 2026 LSC Endothelial (n=11 vs. 8, GSE330130)", "val": -0.999, "stat": "-0.999 log2FC", "p": "p=0.494 NS", "tag": "MEASURED"},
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
            "caption": "Exons 1–8 encode shared D1–D3 (PDB 4KC3). 1-based GENCODE v46 sST2 (ENST00000311734.6) uses terminal Exon 8 plus intron-8 polyA at chr2:102343270-102346100(+) (canonical AATAAA at 102346074-102346079), whereas ST2L (ENST00000233954.6) splices to Exons 9–11 at 102351536-102352037(+). Zone 1 spans 102346035-102346125(+) with Window #1 at 102346045-102346062(+) (0 mRNA/50bp-SS hits, 40 bp from splice boundary, Caution on 25bp-SS 2mm=1), sparing Exon-8 5'SS Zone 2 DO-NOT-MASK at 102343400-102343435(+); nuclear RNase H1 Intron-8 gapmers are prohibited.",
            "strand": "+", "chrom": "chr2", "win_lo": 102340000, "win_hi": 102352200,
            "zoom_lo": 102343200, "zoom_hi": 102346300,
            "exons": [
                {"lbl": "Exon 8 (D3)", "lo": 102343270, "hi": 102343415, "kind": "canon"},
                {"lbl": "Intron-8 sST2 Readthrough + PAS (Decoy)", "lo": 102343416, "hi": 102346100, "kind": "ce"},
                {"lbl": "Exon 9–11 (ST2L TM+TIR)", "lo": 102347945, "hi": 102352037, "kind": "skip"},
            ],
            "snps": [{"lbl": "rs1420101 sQTL (q=0.997)", "pos": 102341256}, {"lbl": "sST2 PAS (AATAAA)", "pos": 102346074}],
            "zoom_spans": [
                {"lbl": "Zone 1 PAS Steric Window #1 chr2:102346045-102346062(+)", "sub": "mRNA 0/0, 50bp-SS 0/0 (Caution: 25bp-SS 2mm=1)", "lo": 102346045, "hi": 102346062, "tone": "caution"},
                {"lbl": "Zone 2 DO-NOT-MASK Exon-8 5'SS (102343400-102343435)", "sub": "Blocks Ex8 to Ex9 (depletes ST2L!)", "lo": 102343400, "hi": 102343435, "tone": "hazard"},
            ],
        },
        "safety": [
            ("Het-pLoF Population Constraint", "LOW", "gnomAD v4.1 MANE pLI = 8.59e-6, LOEUF = 1.063 (20/27.4 LoF; Open Targets / gnomAD v4.1.1 pLI = 4.86e-7, LOEUF = 0.845, 32/50.9; does not certify Treg ST2L blockade)"),
            ("Nuclear Gapmer Ban & Zone 2 Guard", "GATE", "Must resolve Secreted Decoy sST2 vs. Membrane ST2L first; nuclear RNase H1 Intron-8 gapmers & Zone 2 Exon-8 5'SS masking at 102343400-102343435(+) are banned to protect nascent ST2L"),
            ("Capillary Shuttle & Lung Sink", "GATE", "Mortberg 2023 (PMID:37188501) shows naked IT 2'-MOE misses brain capillaries; low-dose IT CD98hc/TfR1-shuttled cytoplasmic sST2 siRNA or Zone 1 PAS 2'-MOE SSO bypasses the 140.08 TPM GTEx Lung IV sink (PMID:37598178; PMID:39141703)"),
            ("Cys327 Thiol & SLC3A2 Counter-Screen", "GATE", "Backup intact-FcRn sweeping mAb on 324-SKECF-328 faces unpaired Cys327 thiol adducts (+119/+305 Da, dimers) & sole 4/5 human C-terminome match SLC3A2 (-SKEDF)"),
            ("Oximetry & BBB-Role Directionality Check", "GATE", "Overnight oximetry/capnography FVC >= 80% CSF Simoa (PMID:41635251) + iPSC neurovascular-microglial tri-culture test pathogenic decoy vs compensatory BBB-protective role"),
        ],
        "struct_note": "In PDB 4KC3 (PMID:23980170, IL-33 bound to ST2 D1–D3; construct aa 19–321, resolved coordinates aa 21–317), all 30 ST2 interface residues (224 heavy-atom contacts <4.0A; last IL-33 contact Arg313) are 100% shared between sST2 (328 aa) and ST2L (556 aa). All 10 D1–D3 cysteines form 5 closed disulfides (SG–SG 2.03–2.05A), establishing by sequence deduction past resolved Glu317 that Cys327 inside sST2's unique 5-aa C-tail (324-SKECF-328; 320-GKS shared with ST2L 320-GKSL) is an odd 11th unpaired extracellular thiol whose redox/adduct state in human ALS CSF remains unmeasured.",
        "sections": [
            ("Right Target: Disease Mechanism & Human Genetics", "IL1RL1 (ENSG00000115602, Q01638) bifurcates via Intron-8 alternative polyadenylation into neuroprotective transmembrane ST2L (ENST00000233954.6) on meningeal/CNS FOXP3+ Tregs versus secreted decoy sST2 (ENST00000311734.6):\n\n- Alzheimer's Disease CNS sST2 Precedents: Genetic, CRISPR, and ASO/siRNA precedents in Alzheimer's disease (Jiang et al. 2022, PMID:37117777; HKUST patent US20240376452A1 claiming sST2 3'-UTR/rs1921622 RNA modulation; selective-sST2 decoy prior art US20080003199A1 and WO2024246589A1) motivate CNS decoy biology. Separately, Wong et al. 2026 (PMID:42446992) reported AD plasma sST2 reduction (beta=-1.716, P=0.008 in n=29 vs. 430, with 0 CSF measurements), but required 10–30 uM trazodone for -35% protein and -15% mRNA in hCMEC/D3 cells, 23–160x above human Cu,plasma (~187–430 nM at the MND-SMART EALS-009 200 mg/d dose, PMID:39307154).\n- Mixed ALS Biofluid & Preclinical Literature: Earlier ALS cohorts reported lower serum IL-33 and higher serum sST2 (Lin et al. 2012, PMID:22633272) versus null sALS serum and CSF sST2/IL-33 (Italiani et al. 2014, PMID:24884937). Pan et al. 2026 (PMID:42698373) showed compartment-divergent signals: plasma IL1RL1/ST2 case-status elevation (Suppl. Table 5, q=0.00464) paired with null survival (Suppl. Tables 8–9) and null corrected plasma functional progression (Suppl. Table 10), whereas CSF IL1RL1 associated with respiratory decline (Suppl. Tables 11 and 14); in SOD1-G93A mice, IL-33 delayed disease in females but was null in males (Korhonen et al. 2019, PMID:30705990).\n- Unresolved Isoform & BBB Directionality: Zero CNS or isoform-selective sST2 interventions have been tested in ALS as of Nov 2026, and gene-level endothelial IL1RL1 induction could reflect either a pathogenic IL-33 sink or a compensatory neurovascular brake limiting excess IL-33 BBB permeability. EALS-007 therefore requires verifying isoform identity, sex-stratified effects, archived MND-SMART CSF sST2 (<30% vs. >=50%), and pathogenic-versus-compensatory directionality in human iPSC neurovascular-microglial tri-cultures.\n- Fluid cis-pQTL Mendelian Randomization Polarity Hazard: Across four open-access CSF and plasma pQTL tables (Western 2024 CSF SomaScan, Yang 2021 CSF and plasma, and Sun 2023 UKB-PPP plasma Olink), higher genetically predicted fluid IL1RL1 protein shows a consistent nominal protective direction against ALS risk (negative Wald-ratio polarity across all four tables, not surviving proteome-wide FDR). Because bulk fluid proteomics is isoform-blind and single-SNP Wald ratios cannot separate colocalized causality from LD confounding, this opposite-sign genetic trend reinforces the need to resolve soluble sST2 decoy versus neuroprotective ST2L signaling before therapeutic knockdown."),
            ("Right Tissue: Human CNS Pathology & Biomarkers", "Vascular cell-fraction dilution and respiratory mechanical strain govern tissue and biofluid interpretation:\n\n- Vascular snRNA & Spatial Enrichment vs. Cross-Cohort Nulls & Bulk Dilution: Because endothelial cells and pericytes (Jansson et al. 2026, PMID:41857656) comprise <2% of cortical nuclei, bulk cortical RNA-seq is flat (NYGC N=67, p=0.651; Prudencio N=15 of 18 paired frontal-cerebellar donors, p=0.660) and Pineda BA4 pooled vascular snRNA-seq is flat (+0.075 log2CPM, p=0.918 across n=31 donors; PMID:38521060). Conversely, 55-um multicellular cervical anterior-horn MN-niche Visium spots show gene-level IL1RL1 induction (+3.761 log2FC, within-donor pseudoreplicated Seurat MAST spot FDR=1.85e-9 across N=14 donors and 18 sections; Zhang et al. 2026, PMID:42135512). UMI-pooled BA39/BA44/BA46 cortical endothelial nuclei likewise show induction (+3.107 log2CPM, Welch p=0.00698 across n=28 donors: 21 non-C9 sALS vs. 7 control at >=10 nuclei; Petrescu et al. 2026, PMID:42551425, GSE290359, sex-marker verified via XIST/UTY against sample-label swaps). However, additional postmortem vascular cohorts are null or pan-neurodegenerative: in Omar et al. 2025 BA10 cortical vascular nuclei (PMID:40087396, N=20 ALS vs. 20 older controls), Capillary (+1.071, p=0.194, q=0.765) and Artery (-0.269, p=0.841) are null, with nominal elevation only in Vein (+1.661, p=0.0165, q=0.302) and pan-ND ordering across n=42 inCITE-seq donors of FTD (6.98) > AD (6.23) > ALS (5.15) >> Controls (2.64–3.15). In Barretto et al. 2026 lumbar spinal cord multiome (DOI:10.64898/2026.07.24.740361, GSE330130, preprint), Endothelial IL1RL1 is null (-0.999, p=0.494, q=0.924 across n=19/20 lumbar endothelial donors passing >=25 nuclei: 11 ALS vs. 8 control, inside a cohort confounded 0/11 vs. 7/9 by single-site coroner controls, p=4.64e-4) and Meninges is unexpressed. Companion DESeq2 non-MT QC-filtered GSE330224 Visium is null in motor cortex Layer 5 (+0.984, p=0.195) and isoform-blind in lumbar ventral horn, while non-NYGC Zelic 2025 cervical spinal cord endothelial snRNA (8 ALS vs. 4 control donors) shows severe venular remodeling (1.85x capillary loss from 0.125 to 0.067; 13.9x ACKR1 surge from 23.9 to 333.2 CPM) and oligodendrocyte ambient contamination, keeping endothelial replication unproven. Untargeted CSF DIA missed IL1RL1 below LOQ (0 proteins detected across N=259, PMC12082929).\n- Long-Read BA46 Iso-Seq vs. Antemortem CSF & Pre-Symptomatic Boundary: In postmortem NYGC BA46 PacBio Iso-Seq (GSE315972, n=6 ALS vs. 2 control; unadjusted for terminal ventilatory/agonal hypoxia and bulk depth-limited for rare Treg ST2L), canonical soluble sST2 (ENST00000311734.6) reaches 24.03 CPM across 6/6 ALS versus 0.00 CPM in 0/2 control. This isoform accounts for nearly all detected reads within the 3-isoform short soluble class aggregate (26.82 CPM vs. 0.79 CPM in 1/2 control, adding ENST00000409584.5 and NMD isoform ENST00000427077.1). Transmembrane ST2L sits at 0.00 CPM (0/6 ALS and 0/2 control), and Humphrey 2023 spinal sQTLs (PMID:36482247) map strictly to proximal shared Exons 1–8 rather than the Intron-8 PAS. By contrast, antemortem CSF bottom-up tryptic MS cohorts sit below MS LOQ for pg/mL soluble receptors (Dellar et al. 2025 C9orf72-focused CSF DIA, PMID:39548852; Roca-Pereira et al. 2026 n=28 vs. 15 SWATH-MS, PMID:41776751; Trautwig et al. 2025 DIA). Pan et al. 2026 Olink proximity-extension immunoassays (PMID:42698373) show null case-control antemortem ALS CSF (-0.05 NPX, p=0.856; isoform-blind and unstratified by nocturnal hypoventilation) and null pre-symptomatic UK Biobank plasma (-0.07 NPX, p=0.169), despite symptomatic ALS plasma elevation (+0.41 NPX, p=4.63e-4, FDR=0.00464; survival HR=1.15, p=0.221).\n- Nocturnal Hypoventilation Confounding Guard: Because pulmonary vascular/alveolar mechanical strain and invasive ventilation spike circulating sST2 3-20x (PMID:30562096; PMID:40402026) and FVC >= 80% does not exclude nocturnal hypoventilation in mild ALS (PMID:41635251), validation requires overnight-oximetry/capnography-verified normoxic CSF Simoa plus ventilation-matched microvessel/pericyte sST2/ST2L ddPCR (n>=25/20)."),
            ("Right Modality & Exposure: Pharmacology, Delivery & Clinical Trials", "Structural disulfide mapping and capillary delivery constraints shape modality selection:\n\n- Pan-ST2 Antibody, Capillary & Cys327 Constraints: PDB 4KC3 (resolved aa 21–317, PMID:23980170) shows systemic pan-ST2 antibodies block protective Treg ST2L signaling, as exemplified by astegolimab (COPD Phase 2b NCT05037929 and Phase 3 ARNASA NCT05595642 missed p=0.068; Papi et al. 2026, PMID:42150581). Meanwhile, NHP and mouse ASO atlases (Mortberg et al. 2023, PMID:37188501) show brain capillary endothelial cells resist unconjugated intrathecal 2'-MOE ASOs, and systemic IV conjugates face a 140.08 TPM GTEx Lung sink. In PDB 4KC3, all 10 D1–D3 cysteines form 5 disulfides (2.03–2.05A), leaving Cys327 inside sST2's 5-aa neo-epitope (324-SKECF-328) as an odd 11th unpaired thiol susceptible to S-cysteinylation (+119 Da), S-glutathionylation (+305 Da), and homodimerization. GENCODE v46 C-terminome scanning across 89,484 transcripts further identifies endothelial CD98hc/SLC3A2 (-SKEDF) as the sole 4/5 human C-terminal match.\n- Primary Neurovascular-Shuttled RNA vs. Backup Sweeping Biologic: Contingent on confirming pathogenic sST2 excess, EALS-007 prioritizes low-dose intrathecal neurovascular-shuttled cytoplasmic Ago2/RISC siRNA targeting exported mature sST2 3'-UTR RNA at chr2:102343416-102346100(+) (shuttled via CD98hc/SLC3A2 PMID:37598178, PMID:39979268, or monovalent TfR1 PMID:39141703; CNS C16-siRNA precedent PMID:35654979). The alternative primary modality is uniform 2'-O-MOE steric PAS/DSE blockade inside Zone 1 at chr2:102346035-102346125(+), led by Window #1 at chr2:102346045-102346062(+) (40 bp from splice boundary, Caution on 25bp-SS 2mm=1 upstream of AATAAA at 102346074-102346079); nuclear RNase H1 Intron-8 gapmers and Zone 2 Exon-8 5'SS masking at chr2:102343400-102343435(+) are strictly prohibited. An intact-FcRn pH-dependent 324-SKECF-328 sweeping mAb is retained solely as a backup pending Cys327 IP-MS adduct profiling and SLC3A2 counter-screening."),
            ("Right Patient: Patient Stratification & Combination Design", "Requires paired antemortem CSF Simoa soluble sST2 & free IL-33 comparing oximetry/capnography-verified normoxic (supine/upright FVC >= 80%, non-NIV) sporadic ALS vs. nocturnal-hypoxic/NIV ALS, isolated microvessel sST2/ST2L ddPCR, and human iPSC neurovascular-microglial tri-culture directionality testing alongside BioVendor-bridged CSF pNfH (S07) before lead generation."),
        ],
    },
}
