"""ExploreALS Translational Monographs — Part 3: EALS-034 (ATG4B) & EALS-037 (CELF5)."""
from __future__ import annotations

MONOGRAPH_SPECS_T2B: dict[str, dict] = {
    "DN-01": {
        "subtitle": "Transcriptome-Wide Cryptic-Splice Lead (Tier 2 · Retention-Gate Watch): Steric SSO (Window #2, 0 <=1-mm Off-Targets) Restoring Autophagy Protease ATG4B & C-Terminal LC3-Interacting Region (LIR)",
        "ident": [
            ("Gene / HGNC", "ATG4B (HGNC:20790)"), ("MANE", "ENST00000404914.8 (+)"), ("UniProt", "Q9Y4P1 (393 aa)"),
            ("3D Crystals", "PDB 2CY7 (WT) · PDB 2Z0D (ATG4B–LC3B)"), ("IDG TDL / ChEMBL", "Tchem (Inh Only) · CHEMBL1741221"),
            ("Promoted SSO", "Window #2 chr2:241668970-241668987(+) · Retention-Gate Watch"),
        ],
        "grades": [
            ("C9-FTD Brain DIA, Spatial & Cord", "Spillman C9-FTD DIA -0.491 (p=0.023, PMID:42789089); Barretto LSC_VH -0.3064 (p=0.00173, neu-adj p=0.00715); spinal 31.9 TPM; 6/8 neuronal cohorts null"),
            ("Ribo-seq, ASO 3J & 3D Crystals", "Ribo-seq -1.550 (PMID:35197628); WT 2CY7 + H280A 2Z0D (+1,281–1,316 Å² core exposure, 70–73% apolar); HeLa ASO 3J mRNA only (0 human neuronal ASO rescue)"),
            ("Retention-Gate Watch & Off-Target", "Lead Window #2 clears spliced/SS/pLI 1-mm flags vs. ASO 3J; Retention-Gate Watch requires human iPSC-MN autophagic-flux rescue (Xie 2025/2026) & CSF PD scoping"),
        ],
        "verdict_box": {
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
            "trap_desc": "All 995 ChEMBL ATG4B records (CHEMBL1741221) are inhibitors (0/995 activators). In Torres et al. 2024 (PMID:39305312, PMC11416411 Table 3), unconjugated 16-nt 6-LNA/15-PS ASO 3J at chr2:241668980-241668995(+) (heuristic 6-LNA Tm ~80.1C, 1-mm ~74.1C) carries 10 spliced 1-mm hits (CLN6, DOCK3), 18 50bp-SS 1-mm hits, and 5 pLI>=0.96 CNS sequence hits. Separate IV 25-nt Pip8b2-ATG4B peptide-PMO caused transient Day-2 mouse urinary KIM-1 elevation, prompting empirical safety testing of naked IT 2'-MOE Window #2.",
        },
        "ev_matrix": {
            "tracks": [
                {"kind": "dpsi", "tone": "disease_gain", "lbl": "Brown i3Neuron CE dPSI (PMID:35197628)", "val": 0.243, "stat": "dPSI = +0.243", "p": "MAJIQ 'FDR'=1.16e-11", "tag": "MEASURED"},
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
            ("Het-pLoF Constraint & KO Context", "LOW", "gnomAD v4.1 MANE pLI = 2.08e-6, LOEUF = 0.851 (29/46.5 LoF; Open Targets / gnomAD v4.1.1 pLI = 3.35e-4, LOEUF = 0.699; Atg4b-/- mice otoconia defects PMID:20577052 & accelerated SOD1 ALS PMID:39305312)"),
            ("Dividing-Line Paralog Buffering", "LOW", "DepMap median Chronos = -0.031 in dividing lines (ATG4A/C/D buffer mitosis, but do not prevent CNS LC3ylation pathology)"),
            ("Proposed IT 2'-MOE vs IV Pip8b2-PMO", "GATE", "GTEx Cervical = 30.3 / BA9 = 41.8 TPM; naked IT 2'-MOE is proposed to mitigate systemic IV cationic Pip8b2-ATG4B 25-nt peptide-PMO transient Day-2 murine urinary KIM-1 exposure (PMID:39305312), requiring empirical IT safety testing"),
            ("Head-to-Head vs ASO 3J Sequence Scan", "GATE", "Lead Window #2 Caution (sequence scan: mRNA 1-mm=0, 50bp-SS 1-mm=0, 25bp-SS 2-mm=2, 0 pLI flags vs. 16-nt 6-LNA ASO 3J mRNA 1-mm=10 incl. CLN6/DOCK3, 50bp-SS 0-mm=1, 50bp-SS 1-mm=18, 5 pLI flags); empirical PS protein-binding/DRG screens required (PMID:31036929; PMID:39460376)"),
            ("In Vivo & ASO 3J Directionality Proof", "LOW", "Torres et al. 2024 (PMID:39305312) proved Atg4b-KO accelerates SOD1 ALS and RNAiMAX-transfected 16-nt 6-LNA ASO 3J rescues canonical mRNA in TARDBP-KD HeLa cells"),
        ],
        "struct_note": "Paired WT PDB 2CY7 (Sugawara et al. 2005, PMID:16183633) and H280A PDB 2Z0D (Satoo et al. 2009, PMID:19322194, Thr5–Gln354) align with rigid-core RMSD=0.646 Å (N-tail opening up to 48.41 Å; regulatory loop 259–262 up to 6.221 Å). Catalytic Cys74/Asp278/His280 sits 2.9 Å from LC3B Gly120, while Exon-10 Val319 truncation exposes 1,280.88 Å² (2CY7, 70.4% apolar) to 1,316.37 Å² (2Z0D, 72.6% apolar) of hydrophobic catalytic-core surface, deletes 73 intra-chain residue-pair contacts (<=4.0 Å) and 27 heavy-atom contacts (<=4.5 Å, min 2.7 Å) to LC3B Val89–Val91, and severs the disordered C-terminal FEIL LIR (UniProt Q9Y4P1 aa 388–391, PMID:28287329). Narrow dosage bell-curve sensitivity (PMID:15187094; PMID:18768752) favors endogenous steric splice rescue over viral overexpression.",
        "sections": [
            ("Right Target: Causal Biology & Human Genetics", (
                "- Cryptic Exon-10a & Translational Loss: ATG4B (ENSG00000168397, Q9Y4P1; gnomAD v4.1 MANE LOEUF = 0.851; Open Targets / gnomAD v4.1.1 LOEUF = 0.699) emerged as a top transcriptome-wide cryptic-splicing lead via cryptic Exon-10a inclusion (+0.243 dPSI, MAJIQ 'FDR'=1.16e-11; Ling et al. 2015 PMID:26250685; Torres et al. 2018 PMID:29912613; Newton et al. 2026 DOI:10.1186/s44477-025-00013-w) and Ribo-seq loss (-1.550 log2FC, adj. p=5.78e-6; Brown et al. 2022, PMID:35197628).\n"
                "- Human sALS Cord Pathology & In Vivo Proof: Converges with sporadic ALS spinal-cord ATG4B depletion and insoluble membrane protein LC3ylation (Fig. 1c, 1e) plus in vivo proof that Atg4b loss accelerates motor neurodegeneration in mice (Torres et al. 2024, PMID:39305312; otoconia baseline phenotype Mariño et al. 2010 PMID:20577052)."
            )),
            ("Right Tissue: Human CNS Pathology & Assay Considerations", (
                "- i3Neuron & Postmortem Proteomics: WTC11 NGN2 cortical i3Neuron TARDBP-KD proteomics confirmed ATG4B depletion (-1.183 log2FC, p=1.10e-7, adj. p=1.32e-5, Table S1; Kozareva et al. 2025, PMID:41256508, preprint) alongside GABARAP (-0.972, adj. p=1.01e-5) and GABARAPL2 (-0.475, adj. p=2.94e-4). In Table S15 reanalysis of Guise et al. 2024 staged single-LCM spinal MNs (PMID:38183652; 3 ALS / 75 cells, mean age 74.7 yr vs. 2 CTL / 25 cells, mean age 48.0 yr; cell-level), GABARAPL2 showed moderate depletion (-1.571, adj. p=6.14e-6), while C9-FTLD frontal cortex confirmed ATG4B depletion (-1.273 log2FC, p=3.68e-4, FDR=0.00600, Table S15).\n"
                "- Cortical DIA, Compartment Decay & Spinal Transcriptomics: Spillman et al. 2026 C9-FTD frontal homogenate DIA showed nominal ATG4B reduction (-0.491 log2FC, p=0.0227, BH-FDR=0.148, n=20; PMID:42789089, PXD083082; no statistically significant synaptosomal difference detected), whereas Miedema et al. 2025 FTLD-TDP-C temporal cortex DIA bulk ATG4B was unchanged (log2FC=0.000, p=1.00, q=1.00) and Smeyers et al. 2025 basal cortical TBK1-KO iNeurons showed unchanged global ATG4B (+0.064, p=0.328; Ser316 undetected, PMID:41171761) despite canonical TBK1-substrate drops. Despite flat bulk cortical mRNA (p=0.738), Torres et al. 2024 (PMID:39305312) reported direct sporadic ALS spinal cord ATG4B loss and LC3ylation. Depth-filtered TDP-43-KD i3Neuron compartment RNA-seq (Dargan et al. 2025, GSE299341, PMID:40737092) confirms cytoplasmic and axonal depletion (Soma -0.522, p=8.26e-4; Neurite -0.617, p=7.78e-5) following non-depletion in sorted TDP-43-low homogeneous L2/3 LINC00507+ excitatory neurons (+0.223, paired p=0.149, exact sign-flip p=0.141 across n=8 QC-passing paired donors; Ruf et al. 2026, PMID:41803120). Independently, joint >=20-read gating in the Costa 2026 iPSC-neuron splicing dataset (Mendeley rd8kt4brt5.2) confirms pure iPSC motor-neuron-selective cryptic ATG4B splicing (inverting in astrocyte co-culture), and compartment proteomics (nucleo-cytoplasmic PXD063188 and spinal PXD055796) partition ATG4B into TDP-43/spinal protein depletion without confirmed aggregate capture.\n"
                "- End-Stage Cord Attrition & Retention-Gate Watch Boundaries: In NYGC cervical cord (GSE153960, n=197), ATG4B drops in ALS-TDP (-0.164, p=0.0010; ALS-Ox p=1.14e-7) and tracks neuronal-mass-adjusted tSTMN2 (p=2.16e-6, 6.2% tail), complemented by Barretto lumbar ventral-horn Visium depletion (Step 2 beta=-0.3064, p=0.00173, q=0.00984; neuron-adjusted p=0.00715) and high adult spinal cord expression (GTEx v10 31.932 TPM vs. KALRN 1.036 TPM). However, EALS-034 is held in Tier 2 under explicit Retention-Gate Watch because 6/8 postmortem neuronal cohorts are null and antemortem CSF detection is <50% reproducible (Trautwig DIA 4.6%, TMT 0%, NEALS 0%). Furthermore, human neuronal ASO protein and completed autophagic-flux rescue remain unexecuted (trailing KALRN cortical iNeuron rescue PMID:42234776 alongside DNAJB2), while Xie 2025 (PMID:41187061) and Xie 2026 (PMID:41450159) highlight protein ATG8ylation feedback requiring full-flux verification. Because 69.7% of non-cryptic neuronal genes remain negatively correlated with tSTMN2 in end-stage cord and small-n ALS-SOD1/FUS (n=9, adj p=0.270) is underpowered, single-neuron Stage-(ii) pre-inclusion cervical alpha-MN BaseScope ISH is decisive."
            )),
            ("Right Modality & Exposure: CNS PK/PD, Selectivity & Clinical Landscape", (
                "- Why Small Molecules Fail: Although ATG4B carries IDG Tchem status via oncology screens, all 995 ChEMBL records (CHEMBL1741221) inhibit catalysis rather than rescuing Exon-10 Val319 truncation (PDB 2Z0D, PMID:19322194; Q9Y4P1 FEIL LIR, PMID:28287329; Kozareva et al. 2025, PMID:41256508, preprint).\n"
                "- Published Rescue Constructs (Torres 2024): Zero specific ATG4B ASO patent families or clinical trials exist as of Dec 2026; Torres et al. 2024 (PMID:39305312, PMC11416411 Fig. 6 & Table 3) tested two preclinical constructs. First, unconjugated 16-nt 6-LNA/15-PS mixmer ASO 3J across the cryptic 5'SS at chr2:241668980-241668995(+) rescued canonical ATG4B mRNA in Lipofectamine RNAiMAX-transfected (5–100 nM) TARDBP-KD HeLa cells (Fig. 6c); second, systemic IV 25-nt peptide-PMO Pip8b2-ATG4B (10 mg/kg, Fig. 6a,b) reached mouse brain while causing transient Day-2 urinary KIM-1 elevation (normalized by Day 7).\n"
                "- Head-to-Head Window #2 Off-Target & CLIP Profile: GENCODE v46 and GGGenome scanning shows 16-nt ASO 3J matches 10 spliced 1-mm genes (CLN6, DOCK3), 1 exact 0-mm <=50bp splice site, 18 1-mm <=50bp splice sites, 7 1-nt bulges, and 5 pLI>=0.96 constrained CNS genes (DOCK3, SNRNP200, PSMA5, KHDC4, SNU13; heuristic 6-LNA Tm ~80.1°C, 1-mm ~74.1°C) [MODEL_PRIOR]. By contrast, 18-bp intrathecal 2'-MOE Window #2 at chr2:241668970-241668987(+), shifted 10 bp upstream with an 8-bp cryptic 5'SS overlap at chr2:241668980-241668987(+) (UG=4, modeled 2'-MOE Tm ~67.2°C), reduces all four off-target hit classes to zero while proposing naked intrathecal CSF dosing for lower renal exposure. Kozareva neuronal TDP-43 CLIP parity narrows its overlapping 70-bp footprint at chr2:241668943-241669012 (6 entries, 10.1101/2025.09.29.679403, preprint) to a focused WT cis-5'SS shunting counter-screen.\n"
                "- Full-Intron-10 MaxEntScan & WT AlphaGenome Polarity Check: Full-Intron-10 MaxEntScan confirms 0 proximal (<250 bp) downstream 5'SS donors >=5 bits (6 distal full-Intron-10 donors, 2 upstream cryptic-exon donors, 0 IPA PAS hexamers; AlphaGenome UG-ablated max cryptic PSI=0.575%, below the 5% calibration floor; in silico donor knockout yields a maximum downstream splice-donor probability of 0.00044). This screen excludes 4/4 cryptic 3'SS windows on WT splicing perturbation and confirms 5'SS Window #2 as lead. Because WT AlphaGenome v1 scores 1-nt DNA substitutions in TDP-43-intact context rather than 20-nt steric oligos (positive control Exon-10 5'SS knockout chr2:241668686 disrupts canonical splicing across 3/3 alternate alleles), it serves strictly as a WT safety guard: motor neurons, C1 spinal cord, and frontal cortex show 3/3 concordant canonical-enhancing shifts at shared cryptic 5'SS bases (chr2:241668986, 241668987, and 241668990, serving both LeafCutter acceptors at 241668782 and 241668875), while the Window #2 interior (241668979) stays WT-neutral."
            )),
            ("Right Patient: Stratification & Combination Positioning", (
                "- Graded Human iPSC-MN Rescue: Extending Torres et al. 2024's HeLa mRNA rescue, graded (30%/60%/90%) TDP-43-CRISPRi human iPSC-MN microwalk testing (Window #2 vs Window #1 and ASO 3J benchmark, plus WT neuron UG=4 cis-eviction and Ca2+-oscillation/DRG checks, PMID:35166597, PMID:39460376) must confirm full-length ATG4B protein recovery and normalization of endogenous LC3ylation after controlling for ATG4A/C/D paralog buffering.\n"
                "- Pre-Inclusion Cervical Alpha-MN Gate: ChAT + nuclear TDP-43 + duplex BaseScope splice-junction ISH in Stage-(ii) partially nuclear-TDP-43-depleted / pre-inclusion cervical (C3–C8) lamina IX alpha-MNs across <18–24 mo short-duration sALS vs SOD1/FUS-ALS negative-TDP controls (co-assaying ATG4B, CELF5, DN-05 PRUNE2, KCNQ2-DeltaE5, and tSTMN2 on the same tissue block) gates progression toward single-entity GLP IT tox. Exact Tier-2 IT-ASO stoichiometry confirms an 8.536:1 divalent-cation margin at 9 mg/5 mL, CpG=0 on lead Window #2, and 12/120 modeled Poisson NDEV dPCR assay scenarios clearing LoD>=95% (requiring >=5–10 mL pre-RT NDEV capture or bespoke PRM-MS)."
            )),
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
            ("Restoration on pLI=1.00 Neuronal RBP", "MITIGATED", "gnomAD v4.1 MANE pLI = 1.00, LOEUF = 0.248 (6/47.7 LoF; Open Targets / gnomAD v4.1.1 LOEUF = 0.216, 6/54.9); requires <1-2% Exon-5 skip"),
            ("Unliganded Tbio & Dividing-Line Context", "GATE", "Unliganded Tbio RBP (0 clinical drugs as of Dec 2026; dividing-line DepMap Chronos = -0.130 does not certify mature neuronal RBP safety)"),
            ("6.18x GTEx CNS Enrichment", "LOW", "BA9 = 43.1 & Cerebellum = 60.2 TPM vs max non-CNS Testis = 6.97 (Heart/Liver <0.2 TPM)"),
            ("GENCODE v46 Reference Hybridization", "GATE", "20-bp Window #1 Caution (zero protein-coding <=1-mm/wobble/25bp-SS hits, 0 bp from splice boundary; 1 non-constrained lncRNA ENSG00000257060 18-mer match 697 bp distant); empirical PS protein-binding & DRG screens required (PMID:31036929; PMID:39460376)"),
            ("Long-Read Phasing & Endogenous EJC Gate", "GATE", "Exon 1-7+ Nanopore (>=1,000-5,000x; 3-exon minigenes score %PSI only, not EJC-NMD) verifies <1-2% Exon-5 skip, <=WT 98-bp retention (~2.8%), & upstream 3225618-3244124 phasing"),
        ],
        "struct_note": "Structural modeling pairs AF-Q8N6W0-F1-v6 with paralogous CELF1 crystal homolog PDB 3NMR (Teplova et al. 2010, PMID:20947024, CELF1 RRM1–RRM2:UGUU; no experimental CELF5 RRM2 structure exists). RRM1 (aa 46–121, pLDDT=91.8) and RRM2 (aa 134–214, pLDDT=90.9) make 0 inter-domain contacts <=4.5A (cross-PAE 21.3A). Under the conditional 108-nt Exon 5–CE–Exon 6 frame, Exon-5 Pro201 truncation (230 aa, vs. 267-aa prediction under alternative upstream 5' acceptor usage in Faura et al. 2025, DOI:10.1007/s00401-025-02901-7) excises RRM2 beta-4 (aa 202–214) and RRM3, severing 5 anti-parallel beta4–beta1 backbone H-bonds (<=3.5A), 44 core packing pairs, and 6/17 projected UGUU-contacting RRM2 residues mapped onto CELF1 3NMR, pointing to primary LoF plus unfolded RRM2 (aa 134–201)+29aa chaperone burden rather than competitive RNA dominant-negativity.",
        "sections": [
            ("Right Target: Causal Biology & Human Genetics", (
                "- Constrained Neuronal Splicing Regulator: CELF5 (ENSG00000161082, HGNC:14058, Q8N6W0; gnomAD v4.1 MANE pLI=1.00, LOEUF=0.248, 6/47.7 LoF; Open Targets / gnomAD v4.1.1 LOEUF=0.216, 6/54.9) was first identified as a murine Tdp-43 cryptic-splicing target by Fratta et al. 2018 (PMID:29764981) and validated in human TDP-43-depleted i3Neurons via cryptic-peptide MS and Western blot by Seddighi et al. 2024 (PMID:38277467).\n"
                "- Patient iPSC-MN Cluster Signal (Unresolved Coordinates): Differential splicing at CELF5 is detected in unperturbed Australian ID-MND sporadic ALS patient iPSC-MNs (distinct from US Answer ALS) at LeafCutter cluster clu_25763_+ (loglr=12.45, adj. p=0.00904 across N=77: 65 sALS vs. 12 control at Day 49, without bulk nuclear TDP-43 IF depletion P=0.990; Bye et al. 2025, PMID:41286450, DOI:10.1038/s41593-025-02118-7). Bye 2025 Supplementary Table 6 omits genomic coordinates and raw BAMs sit on controlled-access EGA, requiring RT-PCR or Nanopore junction confirmation.\n"
                "- Human Postmortem & NMD Replication: Postmortem replication spans ALS lumbar cord and motor cortex cryptic junction RT-qPCR (Newton et al. 2026, DOI:10.1186/s44477-025-00013-w) and ALS cortex/cord Western blot (Liu et al. Mar 2026 University of Michigan RNA Symposium, Poster 28). In cell-type-adjusted Mayo FTLD-TDP frontal cortex LeafCutter (Faura et al. 2025, PMID:40478310, DOI:10.1007/s00401-025-02901-7), CELF5 is the sole TDP-43 splicing target (1 of 14) surviving at its exact locus as a cryptic splicing event (Type A |dPSI|=0.0751, adj. p=0.0351 vs. pooled 0.0305; healthy sorted-nuclei FANS Iso-Seq 10.5281/zenodo.20301473 detected in 1 of 4 neuronal and 0 of 4 glial populations). In human i3Neurons, TDP-43 loss reduces CELF5 RNA-seq (-0.887 log2FC, 54.1% residual) and Ribo-seq (-1.375 log2FC, 38.6% residual, adj. p=5.65e-7; Brown et al. 2022, PMID:35197628; Humphrey et al. 2023, PMID:36482247), while NMD inhibition lifts cryptic inclusion from 24.8% to 44.6% (FDR=0.0235; Zeng et al. 2025, PMID:40672339, PMC12265704 Fig. 2b / Table S8, preprint)."
            )),
            ("Right Tissue: Human CNS Pathology & Assay Considerations", (
                "- i3Neuron Compartment Decay vs Bulk Cortical Proteomics: Kozareva et al. 2025 (PMID:41256508, Table S1, preprint) quantified WTC11 NGN2 cortical i3Neuron TARDBP-KD CELF5 protein depletion (-1.716 log2FC, -69.6%, p=7.27e-4, adj. p=0.00874). Depth-filtered TDP-43-KD i3Neuron compartments mirror this drop (Soma -0.979, p=1.53e-7; Neurite -0.588, p=1.85e-4; Dargan et al. 2025, GSE299341, PMID:40737092), whereas sorted homogeneous L2/3 excitatory neurons (LINC00507+ subtype) show nuclear non-depletion (+0.042, paired p=0.723, exact sign-flip p=0.703 across n=8 QC-passing paired donors; Ruf et al. 2026, PMID:41803120). In Spillman et al. 2026 C9-FTD frontal cortex DIA proteomics (PMID:42789089, PXD083082), CELF5 isoforms (Q8N6W0) showed no statistically significant difference (synaptosome log2FC=-0.083, p=0.616, adj. p=0.834; homogenate log2FC=-0.055, p=0.720, adj. p=0.870, n=20), and CELF5 was undetected in Miedema et al. 2025 FTLD-TDP-C temporal cortex DIA. In rapid-autopsy non-FTD sALS RNA-seq (GSE315777, Cropper et al. 2026, PMID:42141072; 10 donors, 0 healthy controls), CELF5 shows only a nominal medulla bulbar contrast (0/46 portfolio genes pass powered genome-wide FDR), while SH-SY5Y E-MTAB-15653 confirms cytosolic NMD clearance.\n"
                "- Cortical snRNA & Spinal tSTMN2 Coupling: Motor cortex BA4 excitatory neurons show nominal downregulation (-0.768 log2FC, p=0.0133, BH-FDR=0.1357; Pineda et al. 2024, PMID:38521060). Across NYGC ALS-TDP spinal cords (GSE153960), neuronal-mass-residualized CELF5 exhibits the tightest tSTMN2 coupling in the 9-gene cryptic-splicing panel (cervical p=2.02e-8, 1.90% tail; lumbar p=2.54e-11, 0.14% tail), though 70.4% of non-cryptic neuronal genes remain negatively correlated with tSTMN2 in end-stage lumbar cord, making Stage-(ii) cervical alpha-MN BaseScope ISH decisive.\n"
                "- Structural RRM2 Consequence: Under the conditional 108-nt Exon 5–CE–Exon 6 frame (AF-Q8N6W0-F1 + CELF1 homolog PDB 3NMR, PMID:20947024), truncation after Pro201 (230 aa) severs 5 beta4–beta1 backbone H-bonds and 6/17 projected RRM2 UGUU contacts while leaving RRM1 (0 inter-domain contacts, cross-PAE 21.3 Å) uncoupled, indicating primary loss-of-function rather than competitive RNA dominant-negativity."
            )),
            ("Right Modality & Exposure: CNS PK/PD, Selectivity & Clinical Landscape", (
                "- Patent Coordinates & Synthetic SSO Positioning: CELF5 is an unliganded IDG Tbio RBP with zero clinical compounds and zero published wet-lab splice-switching rescue examples as of Dec 2026. UCL/King's modified U7 snRNA patent (WO2023237638A1 / US20250354145A1) claims the CELF5 cryptic exon (SEQ ID NO: 451) and a 40-nt donor splice-site region (SEQ ID NO: 463 at chr19:3278299-3278338 plus strand, without CELF5 wet-lab data) overlapping 20/20 bases of Window #1 and 18/18 bases of Window #2, while UCSD's dual U7smOPT preprint (PMID:41573891, preprint) tested STMN2+UNC13A only (cf. Roche US20220033818A1). Reversible intrathecal 20-bp 2'-O-MOE steric SSO Window #1 at chr19:3278299-3278318(+) (Caution: zero protein-coding <=1-mm/wobble/25bp-SS hits, 0 bp from splice boundary, 1 non-constrained lncRNA ENSG00000257060 18-mer match 697 bp distant) offers a modality-differentiated preclinical candidate without AAV DRG liabilities.\n"
                "- Multi-LSV Phasing & 18-nt EJC Rule: In Brown et al. 2022 MAJIQ local splicing variations, three events belong to distinct local LSV denominators. The CE donor junction chr19:3278316-3281199 (107-nt exit row, dPSI=+0.3471) shows knockdown PSI=0.367 versus canonical 3278110-3281199 knockdown PSI=0.546 in the donor LSV and 0.633 in the acceptor LSV. Meanwhile, the adjacent 98-bp micro-intron 3278111-3278208 rises from ~2.8% WT to 18.2% KD, and an upstream novel 3'-acceptor junction (chr19:3225618-3244124) increases by dPSI=+0.1218 (knockdown PSI=0.149, MAJIQ 'FDR'=3.67e-7, without annotated intron-retention boundaries; cf. Faura 2025's 267-aa model). Resolving phasing therefore requires endogenous Exon 1–7+ Oxford Nanopore or Iso-Seq sequencing (>=1,000–5,000x depth) plus UPF1/cycloheximide NMD controls. Under the conditional 108-bp transcript, the codon-30 PTC sits 18 nt upstream of CE–Exon 6 (<50–55 nt canonical EJC rule, PMID:9671053), so 3-exon minigenes lacking Exon 7 evade NMD; in endogenous multi-exon CELF5 transcripts, however, the next downstream Exon 6–7 junction lies 165 nt past the PTC (18 + 147 nt > 50–55 nt), triggering canonical EJC-dependent NMD.\n"
                "- WT AlphaGenome v1 Polarity Check: Used solely as a WT TDP-43-intact 1-nt canonical-safety guard (positive control Exon-5 5'SS knockout chr19:3278111 disrupts canonical splicing across 3/3 alternate alleles), AlphaGenome shows 3/3 concordant canonical-enhancing shifts at cryptic 5'SS bases chr19:3278317, 3278318, and 3278321 (overlapping +1/+2 bases of lead Window #1). It also separates Brown 2022 cryptic 3'SS AG acceptors into WT-neutral chr19:3278211-3278212 versus a single-allele newly created splice-site artifact at chr19:3278229-3278230."
            )),
            ("Right Patient: Stratification & Combination Positioning", (
                "- Why Bulk Frontal & Small-N Cord Are Insufficient: Spillman C9-FTD cortical homogenate and synaptosome DIA (PMID:42789089, CELF5 Q8N6W0 isoforms: adj. p=0.870 & 0.834) showed no statistically significant bulk frontal difference, and small-n spinal ALS-SOD1/FUS (n=9, adj p=0.86) is underpowered to separate pan-motor neuronal attrition from TDP-43 NMD in bulk cord.\n"
                "- Decisive Validation Gate: ChAT + nuclear TDP-43 + duplex BaseScope splice-junction ISH in Stage-(ii) pre-inclusion cervical (C3–C8) lamina IX alpha-MNs across <18–24 mo sALS vs SOD1/FUS-ALS controls paired with endogenous Exon 1–7+ Nanopore phasing in ID-MND sALS patient iPSC-MNs."
            )),
        ],
    },
}
