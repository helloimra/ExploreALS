"""ExploreALS Translational Monographs — Part 3: EALS-034 (ATG4B) & EALS-037 (CELF5)."""
from __future__ import annotations

MONOGRAPH_SPECS_T2B: dict[str, dict] = {
    "DN-01": {
        "subtitle": "Transcriptome-Wide Cryptic-Splice Lead (Tier 3 · Discovery Monograph): Steric SSO (Window #2, 0 <=1-mm Off-Targets) Restoring Autophagy Protease ATG4B & C-Terminal LC3-Interacting Region (LIR)",
        "ident": [
            ("Gene / HGNC", "ATG4B (HGNC:20790)"), ("MANE", "ENST00000404914.8 (+)"), ("UniProt", "Q9Y4P1 (393 aa)"),
            ("3D Crystals", "PDB 2CY7 (WT) · PDB 2Z0D (ATG4B–LC3B)"), ("IDG TDL / ChEMBL", "Tchem (Inh Only) · CHEMBL1741221"),
            ("Promoted SSO", "Window #2 chr2:241668970-241668987(+) · Tier 3 Discovery"),
        ],
        "grades": [
            ("C9-FTD Brain DIA, Spatial & Cord", "Spillman C9-FTD DIA -0.491 (p=0.023, PMID:42789089); Barretto lumbar ventral horn -0.3064 (p=0.00173, neuron-adjusted p=0.00715); GTEx v10 spinal 31.93 TPM; 6/8 neuronal cohorts null"),
            ("Ribo-seq, ASO 3J & 3D Crystals", "Ribo-seq -1.550 (PMID:35197628); WT 2CY7 + H280A 2Z0D (+1,281–1,316 Å² core exposure, 70–73% apolar); HeLa ASO 3J mRNA only (0 human neuronal ASO rescue)"),
            ("Discovery Gates & Off-Target", "Lead Window #2 clears spliced/SS/pLI 1-mm flags vs. ASO 3J; ENCODE eCLIP requires a formal wild-type native-TARDBP bystander splicing and cis-5'SS shunting counter-screen (4 open hurdles; held in Tier 3 pending empirical human iPSC-MN rescue) alongside autophagic-flux proof (Xie 2025/2026) & CSF PD scoping"),
        ],
        "verdict_box": {
            "exec_bluf": "Scoped to Tier 3 Exploratory Discovery (retaining its full structural monograph): TDP-43 loss truncates autophagy protease ATG4B after Val319, severing 27 LC3B contacts and driving spinal LC3ylation, with ventral-horn and C9-FTLD protein loss. Human ALS genetics is absent, 6/8 neuronal cohorts are null, and native TARDBP eCLIP overlaps Window #2. Tier 2 promotion therefore awaits empirical human motor-neuron ASO flux rescue and wild-type bystander counter-screening.",
            "pass_short": [
                ("Graded Human iPSC-MN Flux & WT Counter-Screen", "Benchmark Window #2 against Window #1 and Torres ASO 3J across 30%, 60%, and 90% TDP-43-KD human iPSC-MNs, proving full-length ATG4B protein and autophagic-flux rescue plus zero wild-type TARDBP bystander shunting."),
                ("Early Cervical Alpha-MN Penetrance", "Confirm cryptic ATG4B inclusion by duplex BaseScope ISH and FACS RT-ddPCR in early pre-inclusion (partially nuclear-TDP-43-depleted) cervical C3-C8 alpha-MNs (<18-24 mo sALS vs SOD1/FUS controls)."),
            ],
            "kill_short": [
                ("Negligible Alpha-MN Splicing", "Cryptic exon PSI <2% in early pre-inclusion cervical sALS versus SOD1/FUS-ALS alpha-MNs by BaseScope or LCM RT-ddPCR."),
                ("Toxicity or Paralog Redundancy", "Acute neuron Ca2+-oscillation/DRG toxicity, or zero rescue of human iPSC-MN ATG4B protein and LC3 delipidation beyond ATG4A/C/D buffering."),
            ],
            "pass_gate": (
                "- Graded Human iPSC-MN Rescue & Safety Microwalk: Test SSO Window #2 against Window #1 and the Torres 2024 16-nt LNA ASO 3J benchmark across graded 30%/60%/90% TDP-43-CRISPRi human iPSC-MNs, paired with a 1-nt microwalk. Include a focused WT cis-5'SS shunting counter-screen across the overlapping 70-bp Kozareva neuronal TDP-43 CLIP footprint at chr2:241668943-241669012 (6 entries, 10.1101/2025.09.29.679403, preprint) alongside Ca2+/Mg2+-formulated human neuron Ca2+-oscillation, PS-protein-binding, and DRG safety screens (PMID:39305312; PMID:31036929; PMID:35166597; PMID:39460376). Passing requires restoring full-length ATG4B protein, normalizing membrane LC3ylation, and demonstrating completed autophagic flux (SQSTM1/p62, LC3-II +/- BafA1, insoluble pTDP-43 clearance, and MN survival; testing the Xie 2025/2026 protein ATG8ylation negative-feedback rival, PMID:41187061, PMID:41450159), with ATG4A/C/D paralog, CLN6/DOCK3/SNRNP200 off-target splicing, and N-terminal ~39 kDa immunoblot checks.\n"
                "- Single-Neuron Cervical Alpha-MN Penetrance: Stage-(ii) partially nuclear-TDP-43-depleted / pre-inclusion surviving cervical (C3–C8) lamina IX alpha-MN ChAT + nuclear TDP-43 + duplex BaseScope ISH across <18–24 mo sALS vs SOD1/FUS-ALS negative-TDP controls (co-assaying ATG4B, CELF5, DN-05 PRUNE2, KCNQ2-DeltaE5, and tSTMN2) plus FACS RT-ddPCR confirms single-MN cryptic-exon penetrance."
            ),
            "kill_gate": (
                "- Negligible Alpha-MN Cryptic Splicing: Cryptic exon PSI <2% in Stage-(ii) partially TDP-43-depleted cervical sALS vs SOD1/FUS-ALS alpha-MNs by BaseScope/LCM RT-ddPCR.\n"
                "- Neuronal Toxicity or Redundant Paralog Buffering: Acute human neuron Ca2+-oscillation/DRG neurotoxicity, or zero rescue of human iPSC-MN ATG4B protein and LC3 delipidation beyond paralog ATG4A/C/D buffering."
            ),
        },
        "related": ["DN-04", "DN-05", "C001", "C023", "S06"],
        "causal": {
            "callout_kind": "RATIONALE",
            "nodes": [
                ("Nuclear TDP-43 Depletion", "Derepresses 111-bp cryptic exon chr2:241668875-241668985(+) after Exon 10 Val319 (PMID:26250685; PMID:29912613; PMID:35197628; DOI:10.1186/s44477-025-00013-w)"),
                ("2 In-Frame TGA PTCs (Codons 33, 35)", "Triggers NMD (-1.55 Ribo-seq) OR C-terminally truncated ATG4B(1–319+32aa)"),
                ("Loss of aa 320–393 LC3B Patch & LIR", "Deletes 27 LC3B contacts (PDB 2Z0D) + FEIL LIR (aa 388–391, PMID:28287329), driving sALS cord LC3ylation (PMID:39305312)"),
                ("IT Steric SSO (Window #2 Lead, 0 <=1-mm)", "chr2:241668970-241668987(+) shifts 10 bp upstream of Torres ASO 3J, clearing spliced and 50bp-SS 1-mm flags (proposed IT route vs. IV Pip8b2)"),
            ],
            "trap_title": "MODALITY & BENCHMARK RATIONALE: Why Intrathecal 2'-MOE Window #2 Improves Off-Target Margins Over ASO 3J & Avoids ChEMBL Inhibitor Polarity",
            "trap_short": "ChEMBL ATG4B records (CHEMBL1741221: 995 activity rows across 665 unique molecules, incl. 42 inactive and 9 undetermined) contain 0 validated small-molecule activators. Torres 16-nt LNA ASO 3J carries 10 spliced 1-mm, 18 splice-site 1-mm, and 5 pLI>=0.96 off-target hits (PMID:39305312), while IV Pip8b2-PMO caused transient renal KIM-1 rise, favoring naked intrathecal 2'-MOE Window #2.",
            "trap_desc": "ChEMBL ATG4B records (CHEMBL1741221: 995 activity rows across 665 unique molecules, including 42 inactive and 9 undetermined rows) contain 0 validated small-molecule activators. In Torres et al. 2024 (PMID:39305312, PMC11416411 Table 3), unconjugated 16-nt 6-LNA/15-PS ASO 3J at chr2:241668980-241668995(+) (heuristic 6-LNA Tm ~80C, 1-mm ~74C) carries 10 spliced 1-mm hits (CLN6, DOCK3), 18 50bp-SS 1-mm hits, and 5 pLI>=0.96 CNS sequence hits. Separate IV 25-nt Pip8b2-ATG4B peptide-PMO caused transient Day-2 mouse urinary KIM-1 elevation, prompting empirical safety testing of naked IT 2'-MOE Window #2.",
        },
        "ev_matrix": {
            "tracks": [
                {"kind": "dpsi", "tone": "disease_gain", "lbl": "Brown i3Neuron CE dPSI (PMID:35197628)", "val": 0.215, "stat": "dPSI = +0.215 (KD PSI 0.243)", "p": "MAJIQ 'FDR' (p_d_psi_0_05)=1.16e-11 · P(|dPSI|>=0.10)=0.998", "tag": "MEASURED"},
                {"kind": "log2fc", "tone": "disease_loss", "lbl": "Brown i3Neuron Ribo-seq ATG4B (PMID:35197628)", "val": -1.550, "stat": "-1.550 log2FC", "p": "adj. p=5.78e-6", "tag": "MEASURED"},
                {"kind": "log2fc", "tone": "disease_loss", "lbl": "Spillman C9-FTD Homogenate DIA (n=20, PMID:42789089)", "val": -0.491, "stat": "-0.491 log2FC", "p": "p=0.0227 · FDR=0.148", "tag": "MEASURED"},
                {"kind": "log2fc", "tone": "disease_loss", "lbl": "NYGC Cervical ALS-Ox OLS (n=139, GSE153960)", "val": -0.270, "stat": "-0.270 log2CPM", "p": "p=1.14e-7", "tag": "MEASURED"},
            ],
            "callouts": [
                {"lbl": "In silico GENCODE v46 scan: Window #2 (18bp 2'-MOE) vs Torres ASO 3J (16bp LNA)", "stat": "0 vs. 10 mRNA, 18 SS, 5 pLI", "p": "1mm/50bp-SS/pLI", "tag": "MEASURED"},
                {"lbl": "NYGC Cervical neuronal-adj tSTMN2 slope (n=162, GSE153960)", "stat": "beta=-0.564 (6.2% tail)", "p": "p=2.16e-6", "tag": "MEASURED"},
                {"lbl": "PDB 2Z0D (aa 320–354) + Q9Y4P1 FEIL LIR (aa 388–391)", "stat": "-27 LC3B contacts + LIR", "p": "min 2.7A", "tag": "MEASURED"},
            ],
        },
        "sig_fig": {
            "kind": "locus_sso",
            "title": "GRCh38 ATG4B Intron 10–11 Cryptic Exon: Window #2 vs Window #1 & Torres 2024 ASO 3J Benchmark (chr2, +)",
            "caption": "Coordinate-only target Window #2 at chr2:241668970-241668987(+) (modeled 2'-MOE Tm ~67.2°C, DNA AVI=16.16) shifts 10 bp upstream of Torres et al. 2024 16-nt LNA ASO 3J at chr2:241668980-241668995(+) (PMID:39305312) into the exonic 5'SS core. This shift lowers off-target flags from 10 to 0 spliced 1-mm, 18 to 0 50bp-SS 1-mm, and 5 to 0 pLI>=0.96 CNS genes while sparing chr2:241668860.",
            "strand": "+", "chrom": "chr2", "win_lo": 241668500, "win_hi": 241670820,
            "zoom_lo": 241668850, "zoom_hi": 241669015,
            "exons": [
                {"lbl": "Exon 10 (Val319)", "lo": 241668540, "hi": 241668685, "kind": "canon"},
                {"lbl": "Cryptic Exon (111bp, PTCs 33/35)", "lo": 241668875, "hi": 241668985, "kind": "ce"},
                {"lbl": "Exon 11", "lo": 241670726, "hi": 241670782, "kind": "canon"},
            ],
            "snps": [{"lbl": "Annotated SNP 241668860 (Spared)", "pos": 241668860}],
            "zoom_spans": [
                {"lbl": "Torres 2024 ASO 3J: 241668980-241668995(+) (16bp LNA)", "sub": "mRNA 1mm=10 · 50bp-SS 1mm=18 · 5 pLI>=0.96 flags", "lo": 241668980, "hi": 241668995, "tone": "hazard"},
            ],
        },
        "safety": [
            ("Het-pLoF Constraint & KO Context", "LOW", "gnomAD v4.1.1 MANE pLI = 0.0003, LOEUF = 0.699 (29/56.6 LoF; Atg4b-/- mice otoconia defects PMID:20577052 & accelerated SOD1 ALS PMID:39305312)"),
            ("Dividing-Line Paralog Buffering", "LOW", "DepMap median Chronos = -0.031 in dividing lines (ATG4A/C/D buffer mitosis, but do not prevent CNS LC3ylation pathology)"),
            ("Proposed IT 2'-MOE vs IV Pip8b2-PMO", "GATE", "GTEx v10 Cervical = 31.93 / BA9 = 44.13 TPM; naked IT 2'-MOE is proposed to mitigate systemic IV cationic Pip8b2-ATG4B 25-nt peptide-PMO transient Day-2 murine urinary KIM-1 exposure (PMID:39305312), requiring empirical IT safety testing"),
            ("Head-to-Head vs ASO 3J & Wild-Type eCLIP Guard", "GATE", "Window #2 clears all 1-mm spliced, 50bp-SS, and pLI>=0.96 off-targets of ASO 3J, but overlaps a native TARDBP eCLIP repressor footprint requiring a formal wild-type bystander splicing and cis-5'SS shunting counter-screen (4 open hurdles; held in Tier 3 pending empirical human iPSC-MN rescue)."),
            ("In Vivo & ASO 3J Directionality Proof", "LOW", "Torres et al. 2024 (PMID:39305312) proved Atg4b-KO accelerates SOD1 ALS and RNAiMAX-transfected 16-nt 6-LNA ASO 3J rescues canonical mRNA in TARDBP-KD HeLa cells"),
        ],
        "safety_meta": {
            "status": "Conditional Watch · eCLIP Counter-Screen",
            "tone": "gate",
            "bluf": "Population constraint is low (LOEUF 0.699) and Window #2 eliminates all four sequence off-target classes of Torres ASO 3J while avoiding IV peptide-PMO renal exposure. The central safety gate is a wild-type bystander splicing counter-screen across its overlapping native TARDBP footprint.",
            "struct_bluf": "Paired wild-type (PDB 2CY7) and LC3B-bound (PDB 2Z0D) crystal structures align with 0.646 Å rigid-core RMSD. Cryptic Val319 truncation exposes 1,281-1,316 Å² of hydrophobic catalytic core, deletes 27 LC3B interface contacts, and severs the C-terminal FEIL LIR, favoring endogenous splice rescue over narrow-bell-curve viral overexpression.",
            "struct_table": {
                "caption": "ATG4B Crystal Structure & Val319 Truncation Impact (PDB 2CY7 / 2Z0D)",
                "cols": ["Structural Feature", "Crystal Coordinate / Metric", "Effect of Exon-10a Truncation"],
                "rows": [
                    ["Rigid Catalytic Core", "PDB 2CY7 (WT) vs 2Z0D (H280A): 0.646 Å RMSD", "Catalytic Cys74/Asp278/His280 sits 2.9 Å from LC3B Gly120"],
                    ["Hydrophobic Core Exposure", "Val319 cutoff (deletes aa 320-393)", "Exposes 1,280.88-1,316.37 Å² (70.4-72.6% apolar); loses 73 core pairs"],
                    ["LC3B Binding & C-Term LIR", "2Z0D aa 320-354 + UniProt FEIL aa 388-391", "Deletes 27 LC3B Val89-Val91 contacts (<=4.5 Å) + FEIL LIR"],
                ],
            },
            "audit_notes": [
                ("Full ASO 3J vs. Window #2 Hybridization & Lipid-Peroxidation Metrics", "Lead Window #2 Caution (sequence scan: mRNA 1-mm=0, 50bp-SS 1-mm=0, 25bp-SS 2-mm=2, 0 pLI flags vs. 16-nt 6-LNA ASO 3J mRNA 1-mm=10 incl. CLN6/DOCK3, 50bp-SS 0-mm=1, 50bp-SS 1-mm=18, 5 pLI flags). Expression-gated ENCODE eCLIP confirms native TARDBP repressor footprint overlap in K562/HepG2 (adult spinal MN threshold unproven), requiring a formal wild-type bystander splicing and cis-5'SS shunting counter-screen (4 open hurdles; held in Tier 3 pending empirical human iPSC-MN rescue) alongside empirical PS protein-binding/DRG screens (PMID:31036929; PMID:39460376) and Tian 2021 i3N KD lipid-peroxidation (+2.4435, p=0.00703, PMID:34031600)."),
            ],
        },
        "struct_note": "Paired WT PDB 2CY7 (Sugawara et al. 2005, PMID:16183633) and H280A PDB 2Z0D (Satoo et al. 2009, PMID:19322194, Thr5–Gln354) align with rigid-core RMSD=0.646 Å (N-tail opening up to 48.41 Å; regulatory loop 259–262 up to 6.221 Å). Catalytic Cys74/Asp278/His280 sits 2.9 Å from LC3B Gly120, while Exon-10 Val319 truncation exposes 1,280.88 Å² (2CY7, 70.4% apolar) to 1,316.37 Å² (2Z0D, 72.6% apolar) of hydrophobic catalytic-core surface. Truncation also deletes 73 intra-chain residue-pair contacts (<=4.0 Å) and 27 heavy-atom contacts (<=4.5 Å, min 2.7 Å) to LC3B Val89–Val91, and severs the disordered C-terminal FEIL LIR (UniProt Q9Y4P1 aa 388–391, PMID:28287329). Across 5 AlphaFold structural complexes spanning human GABARAP, MAP1LC3A/B/C, and mouse Gabarapl2, the Torres 2024 Exon-10 Val319 truncation (aa 320–393) consistently severs 33.3–38.3% of all LC3/GABARAP interface residues (alongside 3/39 = 7.7% on truncated crystal PDB 2Z0D Thr5–Gln354, which lacks the disordered C-terminal LIR tail aa 355–393). Narrow dosage bell-curve sensitivity (PMID:15187094; PMID:18768752) favors endogenous steric splice rescue over viral overexpression.",
        "sections": [
            {
                "key": "target",
                "num": "01",
                "pillar": "Right Target",
                "title": "Causal Biology & Human Genetics",
                "status": "Strong · In Vivo Proof",
                "tone": "strong",
                "bluf": "TDP-43 depletion induces cryptic Exon-10a inclusion and deep translational loss of the autophagy protease ATG4B, converging with human sALS cord LC3ylation and accelerated mouse neurodegeneration on Atg4b knockout.",
                "metrics": [
                    ["i3Neuron Splicing", "Exon-10a dPSI = +0.215 (KD PSI 0.243, ctrl 0.000; MAJIQ 'FDR' 1.16e-11)"],
                    ["i3Neuron Ribo-seq", "-1.550 log2FC (adj. p=5.78e-6)"],
                    ["Human Constraint", "gnomAD v4.1.1 LOEUF 0.699 (29/56.6 LoF)"],
                    ["In Vivo Directionality", "Atg4b-KO accelerates SOD1 ALS (Torres 2024)"],
                ],
                "bullets": [
                    ("Cryptic Exon-10a & Translational Loss", "Nuclear TDP-43 depletion drives cryptic Exon-10a inclusion (dPSI=+0.215, ctrl PSI 0.000 to KD PSI 0.243; Brown 2022 PMID:35197628) and sharp Ribo-seq translational loss (-1.550 log2FC). Independent studies confirm this cryptic splicing across models (PMID:26250685; PMID:29912613; DOI:10.1186/s44477-025-00013-w)."),
                    ("Human Spinal Pathology & In Vivo Causality", "Sporadic ALS spinal cords show ATG4B depletion and insoluble membrane protein LC3ylation, while Atg4b deletion accelerates motor neurodegeneration in mice (Torres et al. 2024, PMID:39305312)."),
                ],
                "audit_notes": [
                    ("Gene Identifiers & Baseline KO Phenotype", "ATG4B (ENSG00000168397, UniProt Q9Y4P1) has gnomAD v4.1.1 MANE LOEUF = 0.699 (29/56.6 LoF). In Torres et al. 2024 (PMID:39305312), sALS spinal-cord ATG4B loss and LC3ylation appear in Fig. 1c and 1e. Baseline Atg4b-/- mice show vestibular otoconia defects (Mariño et al. 2010, PMID:20577052)."),
                ],
            },
            {
                "key": "tissue",
                "num": "02",
                "pillar": "Right Tissue & Exposure",
                "title": "Human CNS Pathology & Tier 3 Discovery Gates",
                "status": "Conditional Watch · 6/8 Cohorts Null",
                "tone": "gate",
                "bluf": "Spinal cord, ventral-horn spatial transcriptomics, and C9-FTLD proteomics confirm ATG4B depletion, but 6/8 postmortem neuronal cohorts are null, CSF detection sits below 50%, and human neuronal ASO rescue remains unexecuted.",
                "metrics": [
                    ["Ventral Horn Visium", "beta=-0.3064 (neuron-adj. p=0.00715)"],
                    ["C9-FTLD / C9-FTD DIA", "-1.273 (FDR=0.006) / -0.491 (p=0.023)"],
                    ["Evidence Watch Gap", "6/8 neuronal cohorts null · CSF <50%"],
                    ["Spinal Cord Abundance", "GTEx v10 31.93 TPM (abundant spinal mRNA)"],
                ],
                "bullets": [
                    ("Retained Spinal & Cortical Protein Signals", "ATG4B drops in TDP-43-KD i3Neuron proteomics (-1.183, adj. p=1.32e-5; PMID:41256508), C9-FTLD cortex (-1.273), C9-FTD homogenate (-0.491; PMID:42789089), NYGC cervical cord (-0.164 to -0.270), and Barretto lumbar ventral-horn Visium (neuron-adjusted p=0.00715)."),
                    ("Compartmental Decay & Motor-Neuron Specificity", "Consistent with cytosolic NMD decay, sorted TDP-43-low L2/3 cortical nuclei stay flat (+0.223, p=0.149; PMID:41803120), whereas TDP-43-KD i3Neuron somata and neurites show steep loss (PMID:40737092). Pure iPSC motor neurons selectively express cryptic ATG4B splicing."),
                    ("Why ATG4B Remains in Tier 3 Discovery", "EALS-034 sits in Tier 3 Exploratory Discovery because human ALS genetics is absent, 6/8 postmortem neuronal cohorts are null, and antemortem CSF detection is rare (Trautwig DIA 4.6%, TMT 0%, NEALS 0%). Human neuronal ASO protein and autophagic-flux rescue also remain unexecuted against the Xie 2025/2026 ATG8ylation rival (PMID:41187061; PMID:41450159)."),
                ],
                "tables": [
                    {
                        "caption": "Human CNS Proteomics & Transcriptomics Concordance",
                        "cols": ["Cohort / Study", "Compartment", "Effect & Significance", "Key Boundary / Caveat"],
                        "rows": [
                            ["Kozareva 2025 (PMID:41256508)", "i3N / C9-FTLD DIA", "-1.183 (FDR=1.3e-5) / -1.273 (FDR=0.006)", "GABARAP -0.972 & GABARAPL2 -0.475 co-drop"],
                            ["Spillman 2026 (PMID:42789089)", "C9-FTD Homogenate DIA (n=20)", "-0.491 log2FC (p=0.0227, FDR=0.148)", "PXD083082; synaptosomes not significant"],
                            ["Miedema & Smeyers", "FTLD-TDP-C / TBK1-KO iN", "0.000 (p=1.00) / +0.064 (p=0.328)", "PMID:41171761 Ser316 undetected; flat bulk"],
                            ["Dargan 2025 (GSE299341)", "i3Neuron Soma / Neurite", "Soma -0.522 / Neurite -0.617", "p=8.26e-4 / p=7.78e-5; post-export decay"],
                            ["NYGC & Barretto Visium", "Cervical / Lumbar VH", "ALS-TDP -0.164 · VH -0.3064 (q=0.0098)", "GSE153960 tSTMN2 p=2.16e-6; 69.7% non-CE also drop"],
                        ],
                    }
                ],
                "audit_notes": [
                    ("Guise LCM, Costa Co-Culture & End-Stage Cord Confounding", "In Guise et al. 2024 single-LCM spinal MNs (PMID:38183652; Table S15, 3 ALS / 75 cells age 74.7 yr vs 2 CTL / 25 cells age 48.0 yr, cell-level), GABARAPL2 dropped -1.571 (adj. p=6.14e-6). Bulk cortical mRNA is flat (p=0.738) despite direct sALS cord protein loss (PMID:39305312). Ruf et al. 2026 (PMID:41803120, n=8 paired LINC00507+ donors) gave exact sign-flip p=0.141. Costa 2026 (Mendeley rd8kt4brt5.2, >=20-read gating) confirmed pure iPSC-MN cryptic splicing that inverts in astrocyte co-culture. Compartment proteomics (PXD063188, PXD055796) partition ATG4B into TDP-43/spinal loss without aggregate capture. In NYGC cervical cord (n=197), ALS-Ox p=1.14e-7 and neuronal-adjusted tSTMN2 p=2.16e-6 (6.2% tail), while small-n ALS-SOD1/FUS (n=9, adj. p=0.270) is underpowered and KALRN leads cortical iNeuron rescue (PMID:42234776 alongside DNAJB2). In Drosophila G4C2-36R, Smeele 2026 (DOI:10.64898/2026.11.09.765393, preprint) shows early Atg1/5/7/8a RNAi suppresses dipeptide-repeat secretion toxicity, yet Atg7 knockdown impairs healthy G4C2-3R control climbing and late-stage Atg1 sign reversal tightens therapeutic window bounds on ATG4B modulation."),
                    ("Guise 2024 Single-MN Proteomics & Ryan 2025 Halo-Tag Firewalls", "In Guise et al. 2024 (PMID:38183652), mmc7.xlsx Column A (UniProt accession) misaligns against Column B (gene symbol) in 2,237/2,238 rows (99.96%; sole match Q1KMD3=HNRNPUL2), while 1,812/2,238 proteins skew negative (80.97%, median r=-0.3297). Raw mmc3.xlsx shows a 37.50% median CTL-to-NON detection drop alongside a +15.8-year Table 1 age gap (71.3 vs 55.5 yr, p=0.00192), collapsing unimputed WithinALS slopes on PSMC4, STUB1, USP14, and HSP90AA1 (p=0.092-0.961). Separately, in Ryan 2025 Table S1 (PMID:40970386), 11/14 (78.6%) Halo-TDP-43 Up boosters invert to Down on endogenous untagged immunofluorescence (only UBA3 and METTL21A stay Up/Up vs 0/6 Halo-Down inversions)."),
                ],
            },
            {
                "key": "modality",
                "num": "04",
                "pillar": "Right Modality & Exposure",
                "title": "Steric SSO Window #2, ASO 3J Comparison & Wild-Type eCLIP Guard",
                "status": "Conditional Watch · eCLIP Counter-Screen",
                "tone": "gate",
                "bluf": "No validated small-molecule ATG4B activators exist in ChEMBL, while intrathecal 2'-MOE Window #2 clears all four sequence off-target classes of Torres ASO 3J but overlaps a native TARDBP footprint requiring a wild-type bystander counter-screen.",
                "metrics": [
                    ["Small Molecules", "0 validated activators (995 rows / 665 mols)"],
                    ["Clinical / Patent ASOs", "0 clinical trials or patents (as of Dec 2026)"],
                    ["Off-Target vs ASO 3J", "0 vs 10 mRNA, 18 SS, 7 bulge, 5 pLI"],
                    ["Native TARDBP Guard", "CLIP + ENCODE eCLIP WT counter-screen"],
                ],
                "bullets": [
                    ("Why Small Molecules Fail", "Across 995 ChEMBL ATG4B records covering 665 molecules (CHEMBL1741221; 42 inactive, 9 undetermined), zero validated activators replace the excised C-terminal LC3B patch (PDB 2Z0D; PMID:19322194) and FEIL LIR motif (PMID:28287329; PMID:41256508). Post-mitotic i3Neuron CRISPRi confirms ATG4B loss elevates lipid peroxidation (+2.4435, p=0.00703; PMID:34031600)."),
                    ("Superior Sequence Selectivity Over Torres ASO 3J", "Shifting 18-bp intrathecal 2'-MOE Window #2 10 bp upstream of Torres 2024 16-nt LNA ASO 3J (PMID:39305312) eliminates off-target hits across spliced mRNA, 50bp splice sites, bulges, and constrained pLI>=0.96 genes. The intrathecal route also avoids systemic IV Pip8b2-PMO transient renal injury (urinary KIM-1 elevation)."),
                    ("Native TARDBP Footprint Requires Wild-Type Bystander Testing", "Both Kozareva neuronal TDP-43 CLIP (70-bp footprint) and expression-gated ENCODE eCLIP (K562/HepG2) confirm Window #2 overlaps a native TARDBP repressor site. Advancing requires a formal wild-type bystander splicing and cis-5'SS shunting counter-screen in TDP-43-intact neurons."),
                ],
                "tables": [
                    {
                        "caption": "ATG4B Oligonucleotide Construct Comparison",
                        "cols": ["Construct", "Chemistry & Route", "Evidence Level", "Off-Target / Safety Profile"],
                        "rows": [
                            ["Lead Window #2", "18-bp IT 2'-MOE (UG=4, Tm ~67.2C)", "In silico lead (0 neuronal rescue yet)", "0 mRNA/SS/bulge/pLI hits; overlaps native TARDBP CLIP/eCLIP"],
                            ["Torres ASO 3J (PMID:39305312)", "16-nt 6-LNA/15-PS mixmer", "HeLa RNAiMAX mRNA rescue (5-100 nM)", "10 mRNA 1-mm (CLN6, DOCK3), 18 50bp-SS, 7 bulge, 5 pLI>=0.96"],
                            ["Pip8b2-ATG4B (PMID:39305312)", "25-nt IV peptide-PMO (10 mg/kg)", "Mouse brain delivery (Fig. 6a,b)", "Transient Day-2 urinary KIM-1 elevation (normalized Day 7)"],
                        ],
                    }
                ],
                "audit_notes": [
                    ("Coordinates, Off-Target Gene List & CLIP Boundaries", "Torres et al. 2024 (PMC11416411 Fig. 6 & Table 3) targeted chr2:241668980-241668995(+), with heuristic 6-LNA Tm ~80.1C and 1-mm ~74.1C [MODEL_PRIOR], hitting 1 exact 0-mm <=50bp splice site and 5 pLI>=0.96 CNS genes (DOCK3, SNRNP200, PSMA5, KHDC4, SNU13). Lead Window #2 sits at chr2:241668970-241668987(+) with an 8-bp cryptic 5'SS overlap at chr2:241668980-241668987(+) (mean 100-vertebrate phyloP=-0.03), overlapping Kozareva's 70-bp neuronal TDP-43 CLIP footprint at chr2:241668943-241669012 (6 entries, 10.1101/2025.09.29.679403, preprint). Adult spinal MN native-repressor eviction threshold remains unproven and serves as an explicit Tier 2 promotion gate."),
                    ("Full-Intron-10 MaxEntScan & WT AlphaGenome Polarity Guard", "Full-Intron-10 MaxEntScan confirms 0 proximal (<250 bp) downstream 5'SS donors >=5 bits (6 distal donors, 2 upstream cryptic-exon donors, 0 IPA PAS hexamers). AlphaGenome UG-ablated max cryptic PSI is 0.575% (below 5% calibration floor) and donor knockout yields max downstream donor probability 0.00044, excluding 4/4 cryptic 3'SS windows. Used strictly as a TDP-43-intact 1-nt WT safety guard, positive control Exon-10 5'SS chr2:241668686 disrupts canonical splicing across 3/3 alleles. Motor neurons, C1 cord, and frontal cortex show 3/3 canonical-enhancing shifts at cryptic 5'SS bases chr2:241668986, 241668987, and 241668990 (serving LeafCutter acceptors 241668782 and 241668875), while Window #2 interior 241668979 stays WT-neutral."),
                ],
            },
            {
                "key": "patient",
                "num": "05",
                "pillar": "Right Patient",
                "title": "Preclinical Translation Gate & Cervical Alpha-MN Penetrance",
                "status": "Preclinical Gate First",
                "tone": "gate",
                "bluf": "Two decisive preclinical gates precede clinical patient stratification: full human iPSC-MN protein and autophagic-flux rescue plus Stage-(ii) pre-inclusion cervical alpha-MN BaseScope penetrance.",
                "metrics": [
                    ["Gate 1 · Human iPSC-MN", "30%, 60%, and 90% KD protein + LC3 flux"],
                    ["Gate 2 · Human Cord ISH", "Stage-(ii) cervical lamina IX alpha-MNs"],
                    ["Lead Window #2 CpG", "CpG = 0 (unmethylated backbone)"],
                    ["CSF PD Limitation", "Requires pre-RT NDEV or bespoke PRM-MS"],
                ],
                "bullets": [
                    ("Graded Human iPSC-MN Protein & Flux Rescue", "Extending Torres 2024 HeLa mRNA rescue, graded 30%, 60%, and 90% TDP-43-CRISPRi human iPSC-MN microwalks compare Window #2, Window #1, and ASO 3J. Passing requires full-length ATG4B protein recovery, LC3ylation normalization after ATG4A/C/D controls, and WT UG=4 neuron safety (PMID:35166597; PMID:39460376)."),
                    ("Pre-Inclusion Cervical Alpha-MN Penetrance Gate", "Progression to GLP IT toxicology requires duplex BaseScope splice-junction ISH paired with ChAT and nuclear TDP-43 in Stage-(ii) cervical (C3-C8) lamina IX alpha-MNs. Short-duration (<18-24 mo) sALS blocks versus SOD1/FUS-ALS controls co-assay ATG4B, CELF5, EALS-038 PRUNE2, KCNQ2-DeltaE5, and tSTMN2."),
                ],
                "audit_notes": [
                    ("ATG4B-Specific CpG & Biofluid PD Notes", "Window #2 carries CpG=0 (shared intrathecal stoichiometry and Poisson NDEV limits are detailed in the Shared Platform Priors drawer below). Because untargeted CSF ATG4B sits below 50% detection, Phase 1b PD requires >=5-10 mL pre-RT NDEV capture or bespoke PRM-MS."),
                ],
                "platform_priors": "it_moe_multiplex",
            },
        ],
    },
    "DN-04": {
        "subtitle": "Transcriptome-Wide Cryptic-Splice Lead: 20-bp Steric SSO (Window #1, Caution: 1 lncRNA 18-mer / 0 Protein-Coding Off-Targets) Rescuing Neuron-Specific Splicing Regulator CELF5",
        "ident": [
            ("Gene / HGNC", "CELF5 (HGNC:14058)"), ("MANE", "ENST00000292672.7 (+)"), ("UniProt / 3D", "Q8N6W0 · AF-Q8N6W0-F1 / CELF1 3NMR"),
            ("Patient Cluster", "Bye clu_25763_+ adj. p=0.0090 (Junction RT-PCR Req.)"), ("IDG TDL · Modality", "Tbio · Intrathecal 2'-MOE SSO"),
            ("Promoted SSO", "Window #1 chr19:3278299-3278318(+)"),
        ],
        "grades": [
            ("Patient Cluster & Cord", "ID-MND Bye sALS N=77 clu_25763_+ adj. p=0.00904 (PMID:41286450, junction RT-PCR req.); Newton 2026 cord/BA4 qPCR"),
            ("Ribo-seq, MS & 3D RRM2", "Ribo-seq -1.375 (PMID:35197628); Seddighi 2024 MS/WB (PMID:38277467) & Kozareva 2025 MS; AF-Q8N6W0 / 3NMR"),
            ("Off-Target & 18-nt EJC", "Window #1 Caution (0 protein-coding <=1-mm/wobble/25bp-SS hits; 1 lncRNA ENSG00000257060 18-mer 697 bp distant); conditional 108-nt codon-30 premature stop sits 18 nt (<50 nt) from the cryptic-exon–Exon 6 junction"),
        ],
        "verdict_box": {
            "exec_bluf": "Neuron-restricted RNA-binding factor CELF5 (pLI 1.00) shows NMD-sensitive TDP-43 cryptic splicing (24.8% to 44.6%), predicted RRM2 loss, and patient motor-neuron cluster shifts (Bye 2025 clu_25763_+, exact junction unmapped). Because its conditional stop codon sits 18 nt from Exon 6, endogenous Exon 1-7+ long-read phasing is required before steric splice-rescue testing.",
            "pass_short": [
                ("Patient Cluster Mapping & Endogenous Rescue", "Test Window #1 versus Window #2 in Australian ID-MND sALS patient iPSC-MNs to resolve unlocalized cluster clu_25763_+ and achieve >=70% cryptic suppression on endogenous multi-exon transcripts."),
                ("Exon 1-7+ Long-Read Phasing & Protein", "Verify via Nanopore or Iso-Seq (>=1,000-5,000 reads) that Exon-5 skipping stays <1-2%, 98-bp micro-intron retention returns to <=WT baseline (~2.8%), upstream 3225618-3244124 is resolved, and CELF5 protein recovers."),
                ("Early Cervical Alpha-MN Penetrance", "Confirm cryptic CELF5 splicing by duplex BaseScope ISH in early pre-inclusion (partially TDP-43-depleted) cervical C3-C8 alpha-MNs (<18-24 mo sALS vs SOD1/FUS controls)."),
            ],
            "kill_short": [
                ("Exon-5 Skip, Micro-Intron, or Upstream Block", "Canonical Exon-5 skipping >5%, post-SSO 98-bp micro-intron rise >5% over WT, or unrescued upstream 3' acceptor blocking >50% protein recovery."),
                ("No Patient Overlap, Toxicity, or Null ISH", "Absent cryptic junction in sALS patient iPSC-MNs, acute neuron Ca2+/DRG toxicity, or null cervical alpha-MN BaseScope ISH."),
            ],
            "pass_gate": (
                "- Patient iPSC-MN Cluster Resolution & Endogenous Rescue: Test SSO Window #1 versus Window #2 (plus a 10-oligo distal CE 5'SS microwalk and Ca2+/Mg2+-formulated Ca2+-oscillation/DRG safety screens) in Australian ID-MND Bye sALS patient iPSC-MNs (PMID:41286450). Determine whether this cryptic junction accounts for unlocalized LeafCutter cluster clu_25763_+ (Bye 2025 Supplementary Table 6 lacks coordinates), testing the conditional 108-bp chr19:3278209-3278316(+) model alongside the Brown et al. 2022 i3Neuron 107-nt donor-exit junction (3278316-3281199, PMID:35197628) and Faura 2025's 267-aa upstream acceptor model. Passing requires >=70% suppression on endogenous multi-exon transcripts: for the specified conditional 108-nt transcript, 3-exon Exon5–CE–Exon6 minigenes score primary splice %PSI choice but evade canonical EJC-NMD because calculated codon-30 premature stop sits 18 nt upstream of the cryptic-exon–Exon 6 junction (<50–55 nt rule, PMID:9671053).\n"
                "- Long-Read Multi-Exon Phasing & Protein Recovery: Single-molecule Exon 1–7+ Oxford Nanopore or Iso-Seq sequencing (>=1,000–5,000 reads, resolving unphased upstream novel 3'-acceptor junction 3225618-3244124 dPSI=+0.1218 vs. CE dPSI=+0.3471) must show canonical Exon-5 skipping <1–2% LOQ, restoration of 98-bp frameshifting micro-intron retention (~2.8% WT to 18.2% TDP-43 KD) to <=WT baseline, and CELF5 protein recovery.\n"
                "- Single-Neuron Cervical Alpha-MN Penetrance: ChAT + nuclear TDP-43 + duplex BaseScope ISH confirms penetrance in Stage-(ii) partially TDP-43-depleted cervical (C3–C8) alpha-MNs (<18–24 mo sALS vs SOD1/FUS-ALS)."
            ),
            "kill_gate": (
                "- Exon-5 Skipping, Micro-Intron Retention, or Upstream Acceptor Block: Canonical Exon-5 skipping >5%, post-SSO 98-bp frameshifting micro-intron retention exceeding WT vehicle baseline by >5% / latent 5'SS shunting >5%, or unrescued upstream novel 3'-acceptor junction 3225618-3244124 splicing blocking >50% functional protein recovery on Exon 1–7+ Nanopore sequencing.\n"
                "- Absent Patient Cluster Overlap, Neurotoxicity, or Null Cord ISH: Absence of cryptic junction splicing in sALS patient iPSC-MNs (unresolved from unlocalized clu_25763_+), acute neuron Ca2+/DRG neurotoxicity, or absent CELF5 cryptic splicing in Stage-(ii) cervical sALS alpha-MNs."
            ),
        },
        "related": ["DN-01", "DN-05", "C001", "C006"],
        "causal": {
            "callout_kind": "CAUTION",
            "nodes": [
                ("TDP-43 Loss in sALS Motor Neurons", "Conditional 108-bp CE chr19:3278209-3278316(+), ID-MND Bye N=77 clu_25763_+ (adj. p=0.00904), & Newton 2026 cord qPCR"),
                ("Codon-30 Stop (18-nt Gap) & RRM2 beta4 Loss", "Endogenous NMD (24.8% to 44.6% on NMD block, PMID:40672339; 38.6% Ribo-seq); conditional Pro201 cut severs 5 beta4–beta1 H-bonds"),
                ("Neuronal RNA-Binding Network Collapse", "#1 sharpest lumbar neuronal-adj tSTMN2 coupling (0.14% tail, p=2.5e-11, GSE153960)"),
                ("20-bp Distal CE 5'SS SSO (Window #1 Lead)", "chr19:3278299-3278318(+) (inside WO2023237638 SEQ ID 463); Exon 1–7+ Oxford Nanopore resolves multi-junction local splicing phasing"),
            ],
            "trap_title": "CONDITIONAL 5'-ACCEPTOR PHASING & 18-NT EJC RULE: Multi-Junction Denominators & Minigene Caveat",
            "trap_short": "Under the conditional 108-nt frame, the codon-30 stop sits 18 nt upstream of Exon 6 (<50-55 nt EJC rule; PMID:9671053), so 3-exon minigenes evade NMD even though endogenous NMD block lifts cryptic PSI from 24.8% to 44.6% (PMID:40672339). Multi-junction phasing requires Exon 1-7+ long-read sequencing.",
            "trap_desc": "Under the conditional 108-nt Exon 5–CE–Exon 6 frame, codon-30 premature stop sits 18 nt upstream of the cryptic-exon–Exon 6 junction (<50–55 nt EJC rule, PMID:9671053), so 3-exon minigenes score splice %PSI but evade EJC-NMD even though endogenous NMD block lifts CE from 24.8% to 44.6% (PMID:40672339). Brown et al. 2022 i3Neuron junctions (107-nt donor-exit 3278316-3281199 +0.3471; upstream novel 3'-acceptor junction 3225618-3244124 +0.1218; cf. Faura 2025 267-aa model) require long-read phasing.",
        },
        "ev_matrix": {
            "tracks": [
                {"kind": "dpsi", "tone": "disease_gain", "lbl": "Brown i3Neuron CE donor LSV (KD PSI=0.367, PMID:35197628)", "val": 0.347, "stat": "dPSI = +0.347", "p": "MAJIQ 'FDR'=2.83e-22", "tag": "MEASURED"},
                {"kind": "log2fc", "tone": "disease_loss", "lbl": "Brown i3Neuron Ribo-seq CELF5 (38.6% residual, PMID:35197628)", "val": -1.375, "stat": "-1.375 log2FC", "p": "adj. p=5.65e-7", "tag": "MEASURED"},
                {"kind": "log2fc", "tone": "disease_loss", "lbl": "Pineda BA4_Exc full-GC OLS (n=32, nominal)", "val": -0.768, "stat": "-0.768 log2FC", "p": "p=0.0133 · FDR=0.136", "tag": "MEASURED"},
                {"kind": "log2fc", "tone": "disease_loss", "lbl": "NYGC Cervical RIN+GC OLS (n=197, GSE153960)", "val": -0.402, "stat": "-0.402 log2CPM", "p": "p=0.0172", "tag": "MEASURED"},
            ],
            "callouts": [
                {"lbl": "ID-MND Bye 2025 sALS clu_25763_+ (Table 6; coordinates unresolved)", "stat": "loglr=12.45 (65 vs. 12)", "p": "adj. p=0.00904", "tag": "MEASURED"},
                {"lbl": "Zeng 2025 NMD-inhibition cryptic PSI rescue (PMID:40672339)", "stat": "24.8% to 44.6% PSI", "p": "FDR=0.0235", "tag": "MEASURED"},
                {"lbl": "Structurally inferred AF-Q8N6W0 / CELF1 3NMR Pro201 cut", "stat": "-5 H-bonds · -6/17 UGUU", "p": "108-nt calc. 18nt EJC", "tag": "MODEL_PRIOR"},
                {"lbl": "NYGC Lumbar neuronal-adj tSTMN2 coupling (n=141, GSE153960)", "stat": "Top 0.14% tail", "p": "p=2.54e-11", "tag": "MEASURED"},
            ],
        },
        "sig_fig": {
            "kind": "locus_sso",
            "title": "GRCh38 CELF5 98-bp Micro-Intron, Conditional 108-bp CE (18-nt EJC Gap) & 20-bp SSO Window #1 (chr19, +)",
            "caption": "Exon 5 (Pro201 inside RRM2; CDS end phase 0) ends at 3,278,110, where Brown 2022 MAJIQ assembles a conditional 108-bp CE box starting at 3,278,209 (preceded by non-canonical CG at 3,278,207-3,278,208) next to the 98-bp retained micro-intron (3,278,111-3,278,208; ~2.8% WT to 18.2% TDP-43 KD). Retaining that 98-bp micro-intron introduces a phase-0 TAG stop at 3,278,210-3,278,212 sitting 104 nt upstream of Exon 6 (>50-55 nt EJC rule even in a 3-exon minigene), whereas the minor canonical AG 3'SS acceptor at 3,278,211-3,278,212 (tdp_kd PSI=0.024) yields a 104-bp isoform (3,278,213-3,278,316) that shifts out of the codon-30 TGA frame. Because the conditional 108-bp codon-30 premature stop sits 18 nt upstream of the cryptic-exon–Exon 6 junction, endogenous Exon 1–7+ Nanopore phasing is required to resolve NMD and upstream-acceptor usage. Target Window #1 at chr19:3278299-3278318(+) (20 bp, inside WO2023237638A1 SEQ ID NO: 463) carries zero protein-coding <=1-mm/wobble/25bp-SS hits (0 bp from splice boundary) and Caution status on 1 non-constrained lncRNA ENSG00000257060 18-mer match (697 bp distant).",
            "strand": "+", "chrom": "chr19", "win_lo": 3277980, "win_hi": 3281400,
            "zoom_lo": 3278020, "zoom_hi": 3278345,
            "iv_notes": {
                "1": "Caution (1 lncRNA 18-mer, 697 bp); Exon 1-7+ Nanopore req.",
                "2": "Alt 18-mer: 50bp-SS 1-mm=1, 25bp-SS 2-mm=15",
            },
            "exons": [
                {"lbl": "Exon 5 (80bp, Pro201/RRM2)", "lo": 3278031, "hi": 3278110, "kind": "canon"},
                {"lbl": "Cryptic Exon (108bp cond., codon-30 stop)", "lo": 3278209, "hi": 3278316, "kind": "ce"},
                {"lbl": "Exon 6 (147bp)", "lo": 3281199, "hi": 3281345, "kind": "canon"},
            ],
            "snps": [{"lbl": "Codon-30 stop (18nt to 5'SS)", "pos": 3278298}],
            "spans": [{"lbl": "98bp Micro-Intron (~2.8% WT)", "lo": 3278111, "hi": 3278208}],
        },
        "safety": [
            ("Restoration on pLI=1.00 Neuronal RBP", "MITIGATED", "gnomAD v4.1.1 MANE pLI = 1.000, LOEUF = 0.216 (6/54.9 LoF); requires <1-2% Exon-5 skip"),
            ("Unliganded Tbio & Dividing-Line Context", "GATE", "Unliganded Tbio RBP (0 clinical drugs as of Dec 2026; dividing-line DepMap Chronos = -0.130 does not certify mature neuronal RBP safety)"),
            ("6.18x GTEx CNS Enrichment", "LOW", "BA9 = 43.1 & Cerebellum = 60.2 TPM vs max non-CNS Testis = 6.97 (Heart/Liver <0.2 TPM)"),
            ("GENCODE v46 Reference Hybridization", "GATE", "20-bp Window #1 Caution (zero protein-coding <=1-mm/wobble/25bp-SS hits, 0 bp from splice boundary; 1 non-constrained lncRNA ENSG00000257060 18-mer match 697 bp distant); empirical PS protein-binding & DRG screens required (PMID:31036929; PMID:39460376)"),
            ("Long-Read Phasing & Endogenous EJC Gate", "GATE", "Exon 1-7+ Nanopore (>=1,000-5,000x; 3-exon minigenes score %PSI only, not EJC-NMD) verifies <1-2% Exon-5 skip, <=WT 98-bp retention (~2.8%), & upstream 3225618-3244124 phasing"),
        ],
        "safety_meta": {
            "status": "Partial · Phasing & Exon-5 Gate",
            "tone": "gate",
            "bluf": "CELF5 is strictly constrained (pLI 1.00) and 6.18x CNS-enriched (Heart/Liver <0.2 TPM). Window #1 carries zero protein-coding off-targets (1 distant lncRNA 18-mer), making endogenous Exon 1-7+ long-read phasing (<1-2% canonical Exon-5 skip) the decisive safety gate.",
            "struct_bluf": "AlphaFold AF-Q8N6W0-F1-v6 paired with paralogous CELF1 crystal PDB 3NMR (no experimental CELF5 structure exists) shows RRM1 and RRM2 are structurally uncoupled (cross-PAE 21.3 Å). Conditional Exon-5 Pro201 truncation severs RRM2 beta-4 and 6/17 projected UGUU contacts, indicating primary loss of function rather than competitive dominant-negativity.",
            "struct_table": {
                "caption": "CELF5 AlphaFold / Paralog CELF1 (PDB 3NMR) RRM2 Truncation Model",
                "cols": ["Domain / Model", "Confidence / Homolog", "Effect of Conditional Pro201 Cut"],
                "rows": [
                    ["RRM1 (aa 46-121)", "AF-Q8N6W0 pLDDT 91.8", "0 contacts <=4.5 Å with RRM2 (cross-PAE 21.3 Å); remains uncoupled"],
                    ["RRM2 (aa 134-214)", "AF pLDDT 90.9 · CELF1 3NMR", "Excises beta-4 (aa 202-214): severs 5 beta4-beta1 H-bonds & 44 core pairs"],
                    ["RNA Recognition & RRM3", "CELF1 3NMR UGUU mapping", "Deletes 6/17 projected UGUU contacts + full RRM3 (primary LoF + chaperone load)"],
                ],
            },
        },
        "struct_note": "Structural modeling pairs AF-Q8N6W0-F1-v6 with paralogous CELF1 crystal homolog PDB 3NMR (Teplova et al. 2010, PMID:20947024, CELF1 RRM1–RRM2:UGUU; no experimental CELF5 RRM2 structure exists). RRM1 (aa 46–121, pLDDT=91.8) and RRM2 (aa 134–214, pLDDT=90.9) make 0 inter-domain contacts <=4.5A (cross-PAE 21.3A). Under the conditional 108-nt Exon 5–CE–Exon 6 frame, Exon-5 Pro201 truncation (230 aa, vs. 267-aa prediction under alternative upstream 5' acceptor usage in Faura et al. 2025, DOI:10.1007/s00401-025-02901-7) excises RRM2 beta-4 (aa 202–214) and RRM3. This severs 5 anti-parallel beta4–beta1 backbone H-bonds (<=3.5A), 44 core packing pairs, and 6/17 projected UGUU-contacting RRM2 residues mapped onto CELF1 3NMR, pointing to primary LoF plus unfolded RRM2 (aa 134–201)+29aa chaperone burden rather than competitive RNA dominant-negativity.",
        "sections": [
            {
                "key": "target",
                "num": "01",
                "pillar": "Right Target",
                "title": "Causal Biology, Patient Cluster & NMD Replication",
                "status": "Partial · Coordinate Gate",
                "tone": "partial",
                "bluf": "CELF5 is a strongly constrained neuronal splicing regulator (pLI=1.00) with cryptic splicing replicated in unperturbed sALS patient iPSC-MNs, postmortem ALS cord/cortex, and Mayo FTLD-TDP, pending exact junction coordinate confirmation.",
                "metrics": [
                    ["Human Constraint", "gnomAD v4.1.1 pLI=1.000, LOEUF=0.216"],
                    ["sALS iPSC-MN Cluster", "Bye clu_25763_+ adj. p=0.00904 (N=77)"],
                    ["Mayo FTLD-TDP Sole Hit", "1/14 cryptic targets (Type A adj. p=0.035)"],
                    ["Endogenous NMD Proof", "PSI 24.8% to 44.6% on NMD block"],
                ],
                "bullets": [
                    ("Constrained Neuronal RNA-Binding Target", "CELF5 (ENSG00000161082, HGNC:14058; gnomAD v4.1.1 LOEUF=0.216) was discovered as a Tdp-43 cryptic target (PMID:29764981) and confirmed in human TDP-43-depleted i3Neurons via cryptic-peptide MS and Western blot (PMID:38277467)."),
                    ("Unperturbed sALS Patient iPSC-MN Cluster Signal", "Australian ID-MND sporadic ALS patient iPSC-MNs (N=77: 65 sALS vs 12 control) show differential CELF5 splicing at LeafCutter cluster clu_25763_+ (adj. p=0.00904; PMID:41286450). Because Supplementary Table 6 omits coordinates and raw BAMs sit on EGA, junction RT-PCR or Nanopore confirmation is mandatory."),
                    ("Postmortem Cord/FTLD & Endogenous NMD Replication", "Cryptic CELF5 replicates by ALS cord/BA4 RT-qPCR (DOI:10.1186/s44477-025-00013-w), ALS Western blot (poster; see audit notes), and Mayo FTLD-TDP LeafCutter as the sole surviving locus among 14 TDP-43 targets (PMID:40478310). NMD inhibition lifts cryptic inclusion from 24.8% to 44.6% (PMID:40672339)."),
                ],
                "audit_notes": [
                    ("Exact Patient Cluster, Mayo FTLD & i3Neuron Ribo-seq Statistics", "gnomAD v4.1.1 MANE reports 6/54.9 LoF (LOEUF=0.216). Bye et al. 2025 (PMID:41286450, DOI:10.1038/s41593-025-02118-7; distinct from US Answer ALS) measured Day-49 loglr=12.45 without bulk nuclear TDP-43 IF depletion (P=0.990). Postmortem Western blot was reported in Liu et al. (Mar 2026, Univ. of Michigan RNA Symposium, Poster 28). Faura et al. 2025 (PMID:40478310, DOI:10.1007/s00401-025-02901-7) showed Type A |dPSI|=0.0751 (adj. p=0.0351 vs pooled 0.0305), with healthy sorted-nuclei FANS Iso-Seq (10.5281/zenodo.20301473) detecting the junction in 1/4 neuronal and 0/4 glial populations. Brown 2022 (PMID:35197628; Humphrey 2023 PMID:36482247) showed RNA-seq -0.887 (54.1% residual) and Ribo-seq -1.375 (38.6% residual, adj. p=5.65e-7). Zeng 2025 (PMID:40672339, PMC12265704 Fig. 2b / Table S8, preprint) gave FDR=0.0235."),
                ],
            },
            {
                "key": "tissue",
                "num": "02",
                "pillar": "Right Tissue & Exposure",
                "title": "Compartment Decay, Spinal tSTMN2 Coupling & RRM2 Loss",
                "status": "Partial · Bulk Cortical Null",
                "tone": "partial",
                "bluf": "CELF5 drops sharply in TDP-43-KD i3Neuron proteomics (-69.6%) and leads lumbar tSTMN2 coupling in NYGC cords (0.14% tail), whereas bulk frontal proteomics is null due to frontal sparing and cytosolic NMD.",
                "metrics": [
                    ["i3Neuron Proteomics", "-1.716 log2FC (-69.6%, adj. p=0.0087)"],
                    ["Lumbar tSTMN2 Coupling", "Rank #1 of 9 cryptic targets (p=2.54e-11, 0.14%)"],
                    ["C9-FTD Frontal DIA", "Null (homogenate adj. p=0.870)"],
                    ["RRM2 Structure Impact", "Pro201 cut severs 5 beta4-beta1 H-bonds"],
                ],
                "bullets": [
                    ("Post-Export Cytoplasmic Decay vs. Flat Bulk Cortical Proteomics", "TDP-43-KD i3Neurons show steep protein (-1.716; PMID:41256508) and compartment RNA loss (Soma -0.979, Neurite -0.588; PMID:40737092). Sorted TDP-43-low L2/3 nuclei stay flat pre-NMD (PMID:41803120), and bulk C9-FTD frontal DIA is null (PMID:42789089)."),
                    ("Tightest Spinal tSTMN2 Coupling Amid Cord Attrition", "BA4 excitatory neurons show nominal loss (-0.768, p=0.0133; PMID:38521060), and neuronal-mass-residualized NYGC lumbar cord CELF5 shows the tightest tSTMN2 coupling among 9 screened cryptic-splicing targets (p=2.54e-11). Because 70.4% of non-cryptic neuronal genes still correlate with tSTMN2, Stage-(ii) cervical alpha-MN ISH is decisive."),
                    ("RRM2 Structural Loss-of-Function Consequence", "Under the conditional 108-nt frame (AF-Q8N6W0-F1 + CELF1 homolog PDB 3NMR; PMID:20947024), truncation after Pro201 severs 5 RRM2 beta4-beta1 H-bonds and 6/17 projected UGUU contacts while leaving RRM1 uncoupled, indicating primary loss-of-function."),
                ],
                "tables": [
                    {
                        "caption": "Human Tissue & Compartment Replication Matrix",
                        "cols": ["Cohort / Study", "Compartment", "Effect & Significance", "Key Boundary / Caveat"],
                        "rows": [
                            ["Kozareva 2025 (PMID:41256508)", "i3Neuron TARDBP-KD DIA", "-1.716 log2FC (-69.6%, adj. p=0.0087)", "Table S1 preprint; strong cellular protein drop"],
                            ["Dargan 2025 (GSE299341)", "i3Neuron Soma / Neurite", "Soma -0.979 / Neurite -0.588", "p=1.53e-7 / p=1.85e-4; SH-SY5Y E-MTAB-15653 NMD"],
                            ["Ruf 2026 (PMID:41803120)", "TDP-43-low L2/3 nuclei (n=8)", "+0.042 (paired p=0.723)", "Pre-NMD nuclear retention (exact p=0.703)"],
                            ["Pineda & NYGC Cord", "BA4 excitatory / Lumbar tSTMN2", "BA4 -0.768 (p=0.013) · Cord p=2.5e-11", "PMID:38521060 FDR=0.136; GSE153960 0.14% tail"],
                            ["Spillman & Miedema", "C9-FTD / FTLD-TDP-C DIA", "Homogenate -0.055 (adj. p=0.87) / Undetected", "PMID:42789089 (PXD083082); frontal sparing"],
                        ],
                    }
                ],
                "audit_notes": [
                    ("Additional Cohort & Structural Alignment Details", "In Spillman 2026 (n=20), synaptosome CELF5 (Q8N6W0) was -0.083 (p=0.616, adj. p=0.834) and homogenate was -0.055 (p=0.720, adj. p=0.870). Rapid-autopsy non-FTD sALS RNA-seq (Cropper 2026, GSE315777, PMID:42141072; 10 donors, 0 healthy controls) shows only a nominal medulla bulbar contrast (0/46 portfolio genes pass genome-wide FDR). NYGC cervical tSTMN2 coupling gives p=2.02e-8 (1.90% tail). RRM1 makes 0 inter-domain contacts with RRM2 (cross-PAE 21.3 A), confirming non-dominant-negative LoF."),
                ],
            },
            {
                "key": "modality",
                "num": "04",
                "pillar": "Right Modality & Exposure",
                "title": "SSO Window #1, Multi-LSV Phasing & the 18-nt EJC Rule",
                "status": "Unvalidated Lead · Phasing Gate",
                "tone": "gate",
                "bluf": "As of Dec 2026, CELF5 has zero clinical compounds or wet-lab SSO rescues. 20-bp IT 2'-MOE Window #1 avoids AAV DRG liabilities but needs Exon 1-7+ Nanopore phasing across three splice junctions and the 18-nt EJC rule.",
                "metrics": [
                    ["Clinical / Wet-Lab ASOs", "0 clinical drugs or SSO rescues (as of Dec 2026)"],
                    ["Patent Overlap", "Inside UCL/KCL U7 SEQ ID 463 (0 wet-lab)"],
                    ["18-nt EJC Minigene Trap", "3-exon minigenes evade EJC-NMD (<50 nt)"],
                    ["Window #1 Off-Targets", "0 protein-coding hits · 1 lncRNA 18-mer (697 bp)"],
                ],
                "bullets": [
                    ("Modality-Differentiated Synthetic SSO Positioning", "UCL/King's U7 snRNA patent (WO2023237638A1) claims the CELF5 cryptic donor region (SEQ ID NO: 463) without CELF5 wet-lab data, while UCSD's dual-U7 preprint tested STMN2+UNC13A only (PMID:41573891). Reversible 20-bp IT 2'-MOE Window #1 carries zero protein-coding off-targets without AAV DRG toxicity."),
                    ("Multi-LSV Phasing & Why 3-Exon Minigenes Miss NMD", "Brown 2022 MAJIQ reveals three unphased local events: the CE donor junction (+0.3471), the 98-bp micro-intron (~2.8% to 18.2%), and an upstream novel 3' acceptor (+0.1218). Under the conditional 108-bp transcript, the codon-30 PTC sits 18 nt from Exon 6 (<50-55 nt EJC rule; PMID:9671053). Consequently, 3-exon minigenes evade NMD, whereas endogenous transcripts trigger NMD via Exon 6-7 (165 nt downstream)."),
                    ("Wild-Type AlphaGenome v1 Canonical Safety Guard", "Used strictly in TDP-43-intact context, AlphaGenome shows 3/3 canonical-enhancing shifts at cryptic 5'SS bases overlapping Window #1 while separating the WT-neutral 3'SS acceptor from a single-allele cryptic artifact."),
                ],
                "audit_notes": [
                    ("Exact Patent, Coordinate & Multi-LSV Phasing Parameters", "UCL/KCL patent WO2023237638A1 / US20250354145A1 covers CELF5 CE (SEQ ID NO: 451) and 40-nt donor SEQ ID NO: 463 at chr19:3278299-3278338(+) (overlapping 20/20 bases of Window #1 and 18/18 of Window #2; compare Roche US20220033818A1). Window #1 sits at chr19:3278299-3278318(+) (Caution: 1 non-constrained lncRNA ENSG00000257060 18-mer 697 bp distant). In Brown 2022 MAJIQ, CE donor chr19:3278316-3281199 (107-nt exit row) gives KD PSI=0.367 vs canonical 3278110-3281199 KD PSI=0.546 (donor LSV) and 0.633 (acceptor LSV); 98-bp micro-intron is 3278111-3278208; upstream novel 3'-acceptor chr19:3225618-3244124 gives KD PSI=0.149 (MAJIQ 'FDR'=3.67e-7; cf. Faura 2025 267-aa model). Endogenous Exon 1-7+ ONT/Iso-Seq (>=1,000-5,000x) plus UPF1/cycloheximide controls resolve phasing."),
                    ("WT AlphaGenome Base-Level Checks", "Positive control Exon-5 5'SS knockout chr19:3278111 disrupts canonical splicing across 3/3 alternate alleles. Cryptic 5'SS bases chr19:3278317, 3278318, and 3278321 (+1/+2 of Window #1) show 3/3 canonical-enhancing shifts. Cryptic 3'SS acceptors split into WT-neutral chr19:3278211-3278212 vs a single-allele artifact at chr19:3278229-3278230."),
                ],
            },
            {
                "key": "patient",
                "num": "05",
                "pillar": "Right Patient",
                "title": "Preclinical Translation Gate & Decisive Cervical ISH",
                "status": "Preclinical Gate First",
                "tone": "gate",
                "bluf": "Bulk frontal proteomics and small-N spinal comparisons cannot separate CELF5 TDP-43 NMD from pan-neuronal attrition, so advancement requires Stage-(ii) cervical alpha-MN BaseScope ISH and patient iPSC-MN long-read phasing.",
                "metrics": [
                    ["Why Bulk Fails", "Spillman frontal adj. p=0.87 · SOD1 n=9 p=0.86"],
                    ["Gate 1 · Cord ISH", "Stage-(ii) cervical lamina IX alpha-MNs"],
                    ["Gate 2 · Patient MNs", "Exon 1-7+ Nanopore in ID-MND sALS MNs"],
                    ["Target Readout", ">=70% CE drop, <1-2% Exon-5 skip, protein recovery"],
                ],
                "bullets": [
                    ("Why Bulk Frontal & Small-N Cord Are Insufficient", "C9-FTD cortical homogenate and synaptosome DIA show no statistically significant difference (adj. p=0.870 and 0.834; PMID:42789089). Small-N ALS-SOD1/FUS spinal cords (n=9, adj. p=0.86) are also underpowered to separate pan-motor attrition from TDP-43 NMD."),
                    ("Decisive Preclinical Go/No-Go Validation Gate", "Pair ChAT, nuclear TDP-43, and duplex BaseScope splice-junction ISH in Stage-(ii) cervical (C3-C8) lamina IX alpha-MNs (<18-24 mo sALS vs SOD1/FUS-ALS). Combine with endogenous Exon 1-7+ Nanopore phasing in ID-MND sALS patient iPSC-MNs."),
                ],
                "audit_notes": [
                    ("Multi-Target Co-Assay & Kill-Switch Alignment", "Running CELF5 duplex BaseScope on the exact same short-duration cervical tissue blocks alongside ATG4B, PRUNE2, KCNQ2-DeltaE5, and tSTMN2 controls for inter-donor TDP-43 staging while directly testing single-MN penetrance before any GLP toxicology commitment."),
                ],
            },
        ],
    },
}
