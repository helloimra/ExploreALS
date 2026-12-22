"""ExploreALS Translational Monographs — Part 1: EALS-030 (SARM1), EALS-031 (Aldesleukin), EALS-006 (KCNQ2)."""
from __future__ import annotations

MONOGRAPH_SPECS_T1: dict[str, dict] = {
    "S06": {
        "subtitle": "Non-Covalent Inter-Protomer ARM–TIR Octamer T-Lock Inhibitor (PDB 7ANW/7DJT Structural Class; Non-BEXi NADase Silencing)",
        "ident": [
            ("Gene / HGNC", "SARM1 (HGNC:17074)"), ("MANE", "ENST00000585482.6 (+)"), ("UniProt", "Q6SZW1 (724 aa)"),
            ("3D Cryo-EM", "10 cryo-EM structures (incl. 7ANW, 7DJT, 9TZY, 9UGJ)"), ("ALS Trials", "NCT07883590 (Not yet recruiting as of Dec 2026) · NCT07369076 · ACTRN12626000441314"),
            ("IDG TDL · Modality", "Tchem · Non-Covalent Oral T-Lock"),
        ],
        "grades": [
            ("Human Genetics & Trials", "Rare ALS GoF variants (3D clustering NULL q=0.078); LY3873862 NCT07883590, NB-4746 NCT07369076 & SIR2501 ACTRN12626000441314"),
            ("10-Structure Cryo-EM & BEXi Class", "Spillman iPSC-N +0.675 (p=0.027); 10 structures map latch vs. 3-chain TIR bridge (7CM5-33GI-7ANW-7DJT-9UGJ); 15/15 Lundback & 122/122 Leahey BEXi compounds activate sub-IC50"),
            ("Biophysical Allosteric Prior", "[MODEL_PRIOR] Stylized single-Kd 8-protomer Monod-Wyman-Changeux (MWC) washout schematic (L0=8 ALS vs. 120 WT; true 0.5x baseline IC50) illustrating biphasic BEXi activation alongside Leahey 2025's empirical 8.6x median IC50/C_act separation"),
        ],
        "verdict_box": {
            "exec_bluf": "SARM1 target biology is supported as the central NAD+-cleaving executioner of Wallerian motor axonolysis (rare ALS gain-of-function variants and tolerated heterozygous loss of function). However, the named non-covalent ARM-TIR octamer T-lock chemistry remains preclinical and unproven (0/57 RCSB PDB human SARM1 co-crystals). It is therefore held as Keep Exploratory at preclinical modality discovery rather than borrowing clinical Phase 1 readiness from other sponsors.",
            "pass_short": [
                ("Monotonic Washout & Non-Covalency", "Suppress NADase and axonal cADPR monotonically from 0.01x to 10x IC50 across 48-72 h washout (zero >1.05x spike), with Cys311Ala and intact-protein MS ruling out covalency against EV-99, NB-9402, SIR2501, LY3873862, and NB-4746."),
                ("Ecto-CD38 Counter-Screen", "Verify selective SARM1 blockade without ecto-CD38/BST1 cross-inhibition, since human plasma cADPR source shares remain unmeasured (stylized 5-10% SARM1 prior assigns 90-95% to non-SARM1 sources)."),
                ("TDP-43 Enrichment & Soma-Axon PD", "Achieve CSF Kpuu >= 0.30 and Ctrough,u >= IC80 in non-SOD1 TDP-43-spectrum ALS, pairing co-primary MScanFit MUNE/CMAP (N=152 Phase 2 sizing) with washout NfL/pNfH and exploratory CSF NPTX2."),
            ],
            "kill_short": [
                ("Sub-IC50 Washout Spike", "Any bell-shaped sub-IC50 axonal cADPR or 48-72 h oral washout CSF pNfH / plasma NfL activation spike."),
                ("Thiol-Covalent Off-Target Reactivity", "Chronic Cys311 or off-Cys311 covalent protein adduction in intact-protein MS or proteome profiling."),
                ("Insufficient Unbound CNS Exposure", "Human unbound CSF trough concentration Ctrough,u < IC80 at the maximum tolerated oral dose."),
            ],
            "pass_gate": (
                "- Washout & Non-Covalency Verification: Achieve monotonic NADase and axonal cADPR suppression from 0.01x–10x IC50 and across 48–72 h simulated oral CNS washout (5x down to 0.03x IC50, modeling missed doses in bulbar dysphagia across the ~40–80 h modeled sub-IC50 activation dwell band at t1/2=12–24 h, with zero >1.05x baseline spike). Run assays in microfluidic wild-type, Cys311Ala, and isogenic SARM1 p.L223P ARM-GoF negative-control sALS motor axons, pairing Cys311Ala with intact-protein MS to rule out off-Cys311 covalency against PDB 7DJT S-modified Cys311 VI3–H8L, stereoselective EV-99 (PMID:35994671; WO2023235719A2), and Nura Phase 1 healthy-volunteer covalent allosteric NB-9402 (ACTRN12626000650392; WO2025090514A1). Benchmark head-to-head against clinical allosteric SIR2501 (ACTRN12626000441314; NCT07765446; WO2026086928A1; distinct from Sironax's NAMPT activator SIR4156, CTR20253552), preclinical ASHA-624, Disarm-lineage BEXi LY3873862 (cf. CIPN protection in Bosanac et al. 2021, PMID:33964142, DOI:10.1093/brain/awab184), and reversible orthosteric NB-4746.\n"
                "- Ecto-CD38 Counter-Screening: Run enzymatic ecto-CD38/BST1 counter-screening because human plasma cADPR source fractions remain unmeasured and CIPN DRGs lie outside the BBB. SIR2501 ASCO 2026 abstract #12148 (DOI:10.1200/JCO.2026.44.16_suppl.12148) reported a circulating cADPR drop without source splits, and a stylized 5–10% SARM1 prior motivated by murine tissue KOs (PMID:32087251; PMID:16750163) assigns 90–95% to non-SARM1 sources including CD38/BST1.\n"
                "- TDP-43-Spectrum Enrichment & Soma–Axon PD Panel: Enrich prospective trials for non-SOD1 TDP-43-spectrum ALS and pair axonal biomarkers with physiological soma–synapse monitoring. Preclinical knockouts show soma–axon decoupling: in Collins et al. 2022 (PMID:35863521), Sarm1KO lowered Simoa serum NfL and GFAP and protected sciatic axons and VGluT2+ puncta without rescuing uninjured mSOD1G93A MN somata or survival, while White et al. 2019 (PMID:31661035) saw TDP-43Q331K anatomical axon/NMJ protection without rotarod rescue (contrasting with TBI-accelerated SOD1G93A rescue, PMID:39791335). Because decoupled NfL-only drops (-30% to -40% at 0% MUNE) trigger ~96–100% modeled false-go rates, size Phase 2 on co-primary intersection-union testing (exact-t N=152 total enrolled, 64 completers/arm; two-look O'Brien-Fleming harm boundary z=2.96) pairing MScanFit MUNE/distal CMAP with exploratory CSF NPTX2 (classified strictly as exploratory per PMID:40781905). Target Kpuu >= 0.30, Ctrough,u >= IC80, zero washout pNfH/NfL spike, exploratory NDEV cADPR:NAD+, and caution against unguarded NR/NMN co-dosing under low NMNAT2 (PMID:39352636; NOPARK Parkinson's MDS-UPDRS +2.72 pts, P=0.02, PMID:42848371)."
            ),
            "kill_gate": (
                "- Sub-IC50 Washout Activation: Any bell-shaped sub-IC50 axonal cADPR or washout CSF pNfH / plasma NfL activation spike during 48–72 h oral washout (0.05x–0.30x Kd).\n"
                "- Covalent Off-Target Liability: Chronic Cys311 or off-Cys311 thiol-covalent reactivity in intact-protein MS or human proteome profiling.\n"
                "- Inadequate Unbound CNS Exposure: Human unbound CSF trough concentration Ctrough,u < IC80 at the maximum tolerated oral dose."
            ),
        },
        "related": ["C002", "C006", "DN-01"],
        "causal": {
            "callout_kind": "HAZARD",
            "nodes": [
                ("Distal Axonal NMNAT2 Depletion", "Elevates axonal NMN/NAD+ ratio (co-varies with STMN2 in BA4 Exc r=+0.928, PMID:38521060; parallel to Stmn2 KO PMID:35767949)"),
                ("SARM1 Octamer Latch Breaks", "Inter-protomer ARM(A)–TIR(H) 3.07A latch opens in multidomain octamers (PDB 7ANW/7DJT vs. 7NAL ring and 9TZY filament), shifting n=8 protomers from T to R [MODEL_PRIOR]"),
                ("2-Stranded TIR NADase Filament", "Catastrophic NAD+ depletion, cADPR surge & Wallerian motor axonolysis"),
                ("Non-Covalent ARM–TIR T-Lock (S06)", "Inter-protomer octamer latch stabilization (PDB 7ANW/7DJT; distinct from covalent Cys311 & undisclosed ASHA-624): designed to avoid trough agonism (washout untested)"),
            ],
            "trap_title": "REJECTED CHEMOTYPE HAZARD: Orthosteric Base-Exchange (BEXi / Adduct 17)",
            "trap_short": "All 122/122 orthosteric BEXi prodrugs across 7 series paradoxically activate SARM1 below IC50 (median 8.6x IC50/C_act shift; PMID:42380237). Cryo-EM PDB 9TZY shows BEXi adduct 17 bridges 3 TIR chains across 33 residues, nucleating active filaments during oral washout troughs (PMID:42156967).",
            "trap_desc": "Lundback et al. 2026 (PMID:42156967, PDB 9TZY: BEXi adduct 17 / A1JZ0) and Leahey et al. 2025 (PMID:42380237) show that all 122/122 BEXi scaffolds across 7 series activate below IC50, with a median 8.6x (IQR 5.1–9.7) IC50/C_act separation. BEXi adducts bridge 3 TIR chains across 33 residues within 5A, nucleating active filaments at sub-IC50 washout troughs (stylized single-Kd 8-protomer MWC schematic: 4.73x peak at L0=8 ALS to 45.0x at L0=120 WT; true 0.5x baseline IC50=17.0x) [MODEL_PRIOR].",
        },
        "ev_matrix": {
            "tracks": [
                {"kind": "log2fc", "tone": "disease_gain", "lbl": "Spillman C9-FTD iPSC-N DIA (n=3 vs 3, unadjusted / low weight, PMID:42789089)", "val": 0.675, "stat": "+0.675 log2FC", "p": "p=0.0268", "tag": "MEASURED"},
                {"kind": "log2fc", "tone": "disease_loss", "lbl": "NYGC Frontal GC+comp end-stage dropout (n=103, GSE153960)", "val": -0.307, "stat": "-0.307 log2FC", "p": "p=1.24e-6", "tag": "MEASURED"},
            ],
            "callouts": [
                {"lbl": "Pineda BA4_Exc STMN2–NMNAT2 co-variation (n=32, PMID:38521060)", "stat": "Pearson r = +0.928", "p": "p=1.95e-14", "tag": "MEASURED"},
                {"lbl": "PDB 9TZY BEXi adduct-17 3-chain TIR bridge (PMID:42156967)", "stat": "33 contacts <=5A", "p": "2.94A EM", "tag": "MEASURED"},
                {"lbl": "Leahey 2025 BEXi sub-IC50 IC50/C_act shift (PMID:42380237)", "stat": "122/122 (8.6x med)", "p": "IQR 5.1–9.7x", "tag": "MEASURED"},
                {"lbl": "PDB 7DJT/7ANW inter-protomer ARM(A)–TIR(H) latch vs intra-chain", "stat": "3.07–5.47A vs 37.8–65.4A", "p": "Octamer-only", "tag": "MEASURED"},
                {"lbl": "gnomAD v4.1 validated ALS GoF sum vs benign P332Q", "stat": "AF=0.00038 (~0.076% carriers)", "p": "vs 0.986% P332Q", "tag": "MEASURED"},
                {"lbl": "MWC T-Lock @ 0.30x Kd (ALS axon, n=8 protomers)", "stat": "~-81% NADase (0 spike)", "p": "IC90 ~0.45x Kd", "tag": "MODEL_PRIOR"},
                {"lbl": "Stylized single-Kd 8-mer BEXi washout amplitude (c=0.01)", "stat": "4.73x (L0=8) / 45.0x (L0=120)", "p": "True IC50=17.0x (L0=8)", "tag": "MODEL_PRIOR"},
            ],
        },
        "sig_fig": {
            "kind": "mwc_sarm1",
            "title": "Stylized Single-Kd 8-Protomer MWC Washout Schematic: BEXi Spike, T-Lock & ARM-GoF Floor",
            "caption": "[MODEL_PRIOR] Stylized single-Kd 8-protomer Monod-Wyman-Changeux (MWC) schematic (shared K_R, c=0.01; L0=8 ALS vs. L0=120 WT vs. L0=0 control; T-lock K_T=1.0, K_R=6.5) comparing monotonic ARM-TIR T-lock suppression against sub-IC50 BEXi activation. At L0=8 ALS, BEXi peaks at 4.73x (x=0.66x K_R) with true 0.5x baseline IC50=17.0x K_R, shown alongside Leahey 2025's empirical 8.6x median separation (122 compounds, PMID:42380237) and heterozygous ARM gain-of-function residual activity (~36% floor). Lower panel brackets STMN2 + SARM1 co-targeting from parallel additivity (Branch A) to NMNAT2-coupled dose sparing (Branch B).",
            "caption_detail": "Sensitivity curves plot the exact single-Kd n=8-protomer MWC schematic (shared R-state K_R, c=0.01) across ALS (L0=8: 4.73x peak at 0.66x K_R, true 0.5x baseline IC50=17.0x K_R, 25.73x IC50/peak), intact WT (L0=120: 45.0x peak), and monotonic L0=0 control (1.0x peak, IC50=1.0x). These pair with monotonic T-Lock suppression and Binomial hetero-octamer kinetics (WT_k:GoF_8-k, d_lock=6.5; empirical BEXi IQR 5.1-9.7x across 122 compounds). Independently, Ro et al. 2026 (npj Drug Discovery, PMID:43106601) fitted a minimal dimeric (n=2) MWC model (L=73 +/- 71, NMN KA=0.51 uM, NAD+ KI=6.6 uM, NB-3 KM=0.58-0.63 uM). Modeled dimer-to-octamer washout extrapolation across 48 parameter regimes yields 0 h paradoxical dwell for ARM-TIR T-locks and state-neutral c=1.0 scaffolds (pure 2-state MWC identity, human washout unmeasured; ~3% n=2 1:1 floor compresses to 0% at n=8). By contrast, across 28 switching regimes BEXi reaches ~160 h median full-curve dwell (distinct from the ~40-80 h 10x sub-IC50 band at t1/2=12-24 h) and R-preferring c=0.10 reaches ~84 h (20/28 regimes). Barbar et al. 2026 (PMID:42926506, preprint) linked mitochondrial NAD+ importer SLC25A51 to resilience despite active SARM1 (NYGC ALS-only OLS shows positive SLC25A51-NAMPT coupling in 3/3 regions, motor cortex p=0.00162; negative SLC25A51-SARM1 trend 0/3 HC3 p<0.05). Structurally anchored by PDB 9TZY (BEXi adduct-17 filament), PDB 7DJT, and NAD+-bound autoinhibited PDB 7ANW (PMID:33185189; 3.07 A inter-protomer ARM-TIR latch, yielding ~95% basal to ~37% at 100x to ~36% residual NADase floor in ~0.076% ARM-GoF heterozygotes). Branch A spans alpha=0 SARM1-independent microtubule regeneration (1.0x Kd shift; Krus et al. 2022, PMID:35767949; Matson & Holzbaur 2026, preprint) versus Branch B alpha>0 NMNAT2 co-transport (~2-7x, median ~3x floor-dose sparing; Beccari et al. 2025, PMID:40392845).",
        },
        "safety": [
            ("Het-pLoF Population Constraint", "LOW", "gnomAD v4.1.1 MANE pLI = 2.75e-19, LOEUF = 1.143 (obs/exp 60/65.1; no strong het-pLoF depletion; distinct from biallelic KO phenotyping)"),
            ("Dividing-Line & Mouse KO Context", "LOW", "Non-essential in dividing lines (DepMap); Sarm1-/- protects TDP-43Q331K axons/NMJs without rotarod rescue (PMID:31661035), rescues TBI-SOD1G93A (PMID:39791335), and lowers mSOD1G93A serum NfL/GFAP without soma/survival rescue (PMID:35863521)"),
            ("Non-Covalent T-Lock Selectivity", "GATE", "Prospective check on inter-protomer ARM–TIR octamer latch hypothesis (7ANW/7DJT): requires Cys311Ala Cys311-dependence + intact-protein MS non-covalency testing vs covalent EV-99 PMID:35994671, Phase 1 healthy-volunteer NB-9402 ACTRN12626000650392/WO2025090514A1, SIR2501 & preclinical ASHA-624"),
            ("Unbound CNS PK & CD38-Aware PD", "GATE", "4 clinical SARM1 inhibitors as of Dec 2026 (LY3873862 healthy-volunteer NCT05492201/ALS NCT07883590, NB-4746, healthy-volunteer Phase 1 NB-9402, SIR2501); human plasma cADPR source shares remain unmeasured, and a stylized 5-10% SARM1 prior assigns 90-95% to non-SARM1 sources such as CD38/BST1 [MODEL_PRIOR], requiring CSF Kpuu >= 0.30, Ctrough,u >= IC80, MScanFit MUNE/CMAP & NDEV cADPR"),
            ("Rare ARM-Broken GoF Alleles (<0.1%)", "MITIGATED", "gnomAD v4.1 validated GoF sum ~0.076% carriers (Class I latch E252K/R249C 3.07–3.09 Å; Class II Cys311-wall L223P/del226-232/R267W; 0/12 ClinVar single-gene SARM1, 6 3' SLC46A1 records)"),
        ],
        "safety_meta": {
            "status": "Partial · Chemotype & PK Gates",
            "tone": "gate",
            "bluf": "SARM1 heterozygous loss of function is well tolerated in human populations (gnomAD v4.1.1 LOEUF 1.143) and mouse knockouts spare survival. Key safety gates are eliminating covalent thiol reactivity, avoiding BEXi sub-IC50 washout agonism, and verifying CD38-independent CNS exposure.",
            "struct_bluf": "Ten-structure cryo-EM alignment spans autoinhibited octamers (7CM5, 9UGA, 7CM6, 33GI, 7ANW), covalent Cys311 dHNN (7DJT), and activated 3-chain TIR filaments (9TZY, 9UGJ). Primary ARM-TIR cavity volume varies from 62.4 to 201.2 Å³ across refinements (requiring NAD+-stripped apo MD), whereas the secondary BB-loop seam is pre-formed at 148.9-170.9 Å³.",
            "struct_table": {
                "caption": "Four-State SARM1 Cryo-EM Structural Benchmark (10 Structures)",
                "cols": ["State / PDB", "Resolution / Ligand", "Key Structural Metric", "Design Implication"],
                "rows": [
                    ["Apo Autoinhibited (7CM5 / 9UGA)", "Apo-modeled (0 NAD+ in 9UGA)", "Primary seam 175.5-201.2 Å³; 7CM5 (40% BB-loop resolved)", "Refinement spread requires apo MD before docking"],
                    ["NAD+ Autoinhibited (7ANW / 33GI / 7CM6)", "2.25-2.68 Å; NAD+ bound", "Primary seam 62.4-157.4 Å³; BB seam 148.9-170.9 Å³", "Pre-formed secondary BB-loop seam needs α > 1"],
                    ["Covalent Allosteric (7DJT)", "2.80 Å; Cys311 VI3-H8L", "Cys311 S-N bond 2.12 Å; cavity 226.5 Å³", "Non-covalent EALS-030 must prove Cys311Ala selectivity"],
                    ["Activated Filaments (9TZY / 9UGJ)", "2.94 Å; BEXi-17 / SIR3-ADPR", "12.59 Å BB shift; 3-chain TIR bridge (33 contacts)", "1-chain TIR crystals (10RA-9MW2) miss BEXi agonism"],
                ],
            },
        },
        "struct_note": "Four-state 10-structure cryo-EM alignment spans apo-modeled autoinhibited PDB 7CM5 (40.0% BB-loop resolved) and 9UGA (0 modeled NAD+ atoms in deposited coordinates, PMID:41138726) alongside NAD+-bound autoinhibited 7CM6, 33GI (2.25 Å HEK293F, 100% ARM/TIR/BB resolved, 0.43 deg hinge vs. 7ANW), and 7ANW (2.68 Å, PMID:33185189). It further aligns covalent dHNN PDB 7DJT (2.80 Å, PMID:33944777; Cys311 VI3-H8L 2.12 Å) against activated filaments 9TZY (2.94 Å, PMID:42156967) and 9UGJ (12.59 Å BB shift vs. 7ANW, 0.597 Å TIR RMSD vs. 9TZY, 3-chain SIR3-ADPR bridge). Primary ARM(A)–TIR(B/H) bridge cavity volumes span 62.4 to 201.2 Å³ across autoinhibited 7ANW through 7CM5 (7ANW 62.4, 33GI 79.3, 7CM6 157.4, 9UGA 175.5, 7CM5 201.2 vs. 226.5 Å³ in covalent 7DJT). This inter-study resolution and refinement spread requires NAD+-stripped apo MD, whereas the secondary ARM(A)–TIR(C) BB-loop seam is pre-formed (170.9 Å³ in 33GI and 148.9 Å³ in 7ANW; requiring ARM cooperativity alpha > 1). All 5 isolated TIR crystal structures (10RA/10RB/10RC/9MW1/9MW2, RMSD 0.48–0.60 Å) bridge only 1 TIR chain versus 3 chains in filaments (9TZW/9TZY/9UGJ).",
        "sections": [
            {
                "key": "target",
                "num": "01",
                "pillar": "Right Target",
                "title": "Disease Mechanism & Human Genetics",
                "status": "Partial · Post-Translational Axis",
                "tone": "partial",
                "bluf": "Rare ALS ARM-ring gain-of-function alleles and post-translational NMN/NAD+ activation drive Wallerian axonolysis, whereas common-variant eQTL, exome burden, and 3D seam-clustering tests are null or discordant.",
                "metrics": [
                    ["Human Genetic Signal", "Rare ALS ARM GoF (~0.076% gnomAD)"],
                    ["Population Constraint", "gnomAD v4.1.1 LOEUF 1.143 (60/65.1 LoF)"],
                    ["Spinal Colocalization", "0/5 chr17q11.2 genes (SARM1 PP.H3=0.883)"],
                    ["Cortical pQTL & Nuclear eQTL", "Wingo rs739439 p=2.5e-105 · 0/6 Fujita nuclear"],
                ],
                "bullets": [
                    ("Post-Translational Axonal Trigger", "Distal axonal NMNAT2 loss elevates the NMN/NAD+ ratio and unlocks SARM1's autoinhibitory ARM ring. Because this catalytic switch occurs post-translationally in distal axons, bulk cortical soma RNA-seq cannot detect it."),
                    ("Rare GoF Enrichment vs. Tolerated Het-pLoF", "Rare-variant ALS cohorts enrich for constitutively active ARM gain-of-function alleles, while gnomAD v4.1.1 shows no population depletion of heterozygous loss-of-function variants (ENSG00000004139, ENST00000585482.6; distinct from biallelic KO phenotyping)."),
                    ("Wingo Cortical pQTL Resolved to Post-Transcriptional 3'UTR rs739439", "Full Wingo 2025 NHW/Hisp brain pQTLs solve the Table S3 omission: rs739439 drives cortical SARM1 protein (b=-1.1235, p=2.54e-105, H4=0.9995; Hisp H4=0.9993) while neighbor proteins are null or distinct (SLC46A1, TMEM199, POLDIP2). Zero of 6 Fujita ROSMAP N=424 nuclear cell types show a rs739439 SARM1 eQTL (p=0.18-0.99) despite ROSMAP bulk polyA b=-0.274, strongly supporting post-transcriptional 3'UTR decoupling without falsifying axonal NADase inhibition."),
                ],
                "tables": [
                    {
                        "caption": "Human Genetic, QTL & Proteomics Boundary Checks",
                        "cols": ["Study / Method", "Tissue / Cohort", "Result", "Interpretation"],
                        "rows": [
                            ["Bryois & Humphrey Coloc", "Brain sc-eQTL / Spinal sQTL", "Max PP.H4 = 0.106 (vs PMID:34873335)", "Null common-variant colocalization"],
                            ["Hop 2026 Exome Burden", "ALS whole-exome (PMID:41917433)", "Gene P=0.8592 · Domain Bonf. P=0.4358", "Null rare-variant burden across gene"],
                            ["NYGC 9-Region Coloc", "Zenodo 20596444 (chr17q11.2)", "0/5 spinal coloc (SARM1 PP.H3=0.883)", "Lateral M1 PP.H4=0.971 fails eQTL q=0.2099"],
                            ["Wingo 2025 Full Brain pQTLs", "NHW & Hisp cortex (PMID:40921788)", "rs739439 b=-1.1235, p=2.54e-105 (H4=0.9995)", "Solves SMR -0.068714; neighbor proteins null/H3"],
                            ["Fujita 2024 ROSMAP snRNA", "N=424 nuclear eQTL (PMID:38514782)", "0/6 cell types at rs739439 (p=0.18-0.99)", "Strongly supports post-transcriptional 3'UTR decoupling (bulk polyA b=-0.274)"],
                            ["17q11.2 Splicing & txQTL", "Humphrey cord · EBI · Snaptron", "0/3 spinal rs35714695 · MANE txQTL +0.530", "TMEM199 Exon 5-6 readthrough quarantined; cryptic 0.02%"],
                            ["MetaBrain Spinal MR", "Single-SNP Wald (rs13469 POLDIP2)", "beta=+0.0459 (clumped FDR=0.0465)", "1 of 4 druggable hits; coloc unconfirmed"],
                            ["3D Clustering & Smeyers", "ARM seam / TBK1 iN (PMID:41171761)", "Mann-Whitney q=0.0783 · 40-90% maturation", "Null 3D clustering; maturation-confounded"],
                        ],
                    }
                ],
                "audit_notes": [
                    ("Exact Multi-Locus QTL, Wingo Full pQTL & Fujita Decoupling Statistics", "gnomAD v4.1.1 MANE reports obs/exp 60/65.1 (LOEUF=1.143). Across NYGC European bulk CNS regions (Zenodo 20596444 vs van Rheenen et al. 2021, PMID:34873335), lateral motor cortex SARM1 fails initial cis-eQTL FDR (q=0.2099, 0 SuSiE credible sets). Among 5 regionally FDR-passing chr17q11.2 genes, 3/5 (SARM1, POLDIP2, TMEM199) are spinal PP.H3-distinct and 2/5 (VTN, NLK) are spinal low or null. Full Wingo 2025 cortical pQTLs (PMID:40921788) solve the Table S3 omission: rs739439 and rs35714695 fail African-ancestry MAF filtering and were dropped by 3-ancestry MESuSiE. Yet rs739439 drives NHW SARM1 protein (b_risk=-1.1235, p=2.54e-105, SuSiE PIP=1.000, H4=0.9995; Hisp b=-0.9976, p=1.43e-14, H4=0.9993), matching Table S11 SMR -0.068714 identically (+0.0772 / -1.1235). Neighbor proteins are null or distinct (SLC46A1 p=0.966 H4=0.039, TMEM199 p=0.733 H3=0.714, VTN p=0.334 H4=0.044, POLDIP2 distinct peak rs2071379 H3=0.903). In Fujita 2024 ROSMAP N=424 nuclear snRNA-seq (PMID:38514782, same biobank), 0/6 expressed cell types show a nuclear SARM1 eQTL at rs739439 (p=0.18-0.99; Exc H3=0.938, H4=0.0016). Contrasted with ROSMAP mature bulk polyA mRNA (b=-0.274, p=8.54e-6, H4=0.9924), this strongly supports post-transcriptional 3'UTR decoupling without falsifying axonal NADase inhibition. Humphrey full-nominal spinal LeafCutter shows 0/3 levels with rs35714695 p<0.05 after quarantining TMEM199 Exon 5-6 (chr17:28360847-28361157) cross-gene readthrough in clu_26919_+. eQTL Catalogue Release 7 credible-set tables show CommonMind (PMID:27668389) and BrainSeq (PMID:30050107) txrev led by rs2239910. OpenCRAVAT (PMID:32228266) and GENCODE v46 confirm rs739439 (chr17:28,396,803) spans dual overlapping SARM1 (+) and SLC46A1 (-) 3'-UTRs (SpliceAI=0.0; curated OmniPath=0 enzyme edges), while Genebass UKB 394K exomes (PMID:36778668) timed out at 90s on SARM1 (unmeasured, never treated as zero). 3D seam-clustering gives combined MWU p=0.0534 (BH q=0.0783) and missense-only p=0.1285 (q=0.1713), while Smeyers et al. 2025 iNeurons (PMID:41171761) show 40-90% maturation confounding."),
                    ("17q11.2 pQTL Paradox, Isoform txQTL & Snaptron Cryptic-Exon Calibration", "Across 266 unique 1000G EUR proxies (r2>=0.20 or |D'|>=0.80), 0/266 are SARM1 coding, indel, or canonical splice variants (7/7 exonic proxies sit in 3'-UTR), falsifying common coding-epitope artifacts while leaving isoform shifts and turnover open. In GTEx v10 (54 tissues), SARM1 reaches genome-wide significance in 9 tissues (+8 positive vs 1 negative), with Brain_Frontal_Cortex_BA9 (NES=-0.2368, p=1.85e-5; Brain_Cortex -0.1586, p=0.00987) the sole negative significant tissue versus positive Putamen (+0.2300), Tibial Nerve (+0.1506, Schwann/stromal bulk), Whole Blood (+0.0742), and cervical spinal cord (+0.0783, NS). At Wingo L1 rs2239910 (PIP=0.9998; gene-level BA9 eQTL null p=0.976), Open Targets v4 Brain_Cortex txQTL shows ALS risk C increases coding MANE ENST00000585482 (beta=+0.5301, p=8.524e-14). Conversely, protective A at rs35714695 increases non-coding retained-intron ENST00000585453 (cds=0 bp, beta=+0.6203, p=2.62e-8) in cerebellum. AlphaGenome v1 (29 CNS biosamples, zero non-CNS tracks) predicts rs35714695 (chr17:28392769:G>A, AVI=15.86) activates an in-frame 60-bp cryptic exon chr17:28392765-28392824(+) (20 aa, 0 stops) between K641 and catalytic E642 (PMID:28334607; PMID:31439792; expression-scaled SPLICE_JUNCTIONS raw=+1.881 cerebellum, not a 0-to-1 probability). Snaptron confirms exact-coordinate existence (58 upstream / 65 downstream GTEx samples; 297 upstream / 406 downstream SRAv3h samples) at very low bulk ratio (0.0180-0.0254%; 9/110=8.2% Brain), 6.2x-8.7x below rival E642-deleting alt-3'SS chr17:28388540-28395907(+) (436 GTEx / 2,369 SRAv3h). Whereas cortical protein-level neighbor pleiotropy is ruled out above, mRNA-level protein-vs-MANE-txQTL sign inversion and multi-tissue cis-eQTL pleiotropy remain open (POLDIP2 19/19 positive, BA9 +0.245 p=1.73e-7; TMEM199 6/6; SLC46A1 top L2G 0.2139 on GCST004901)."),
                ],
            },
            {
                "key": "tissue",
                "num": "02",
                "pillar": "Right Tissue & Exposure",
                "title": "Human CNS Pathology, NAD+ Salvage & CD38-Aware PK/PD",
                "status": "Partial · CD38 Biomarker Trap",
                "tone": "gate",
                "bluf": "Postmortem SARM1 protein is flat, consistent with post-translational activation, while human plasma cADPR source shares remain unmeasured. Under a stylized 5-10% SARM1 sensitivity prior, 90-95% maps to non-SARM1 sources (CD38/BST1), making CSF exposure and enzymatic CD38 counter-screening mandatory.",
                "metrics": [
                    ["iPSC-N vs Bulk RNA", "Spillman +0.675 (n=3 vs 3, low weight) · NYGC -0.307"],
                    ["CD38 Plasma Trap", "Unmeasured shares (5-10% SARM1 prior)"],
                    ["Phase 1b CNS Target", "Kpuu >= 0.30 · CSF Ctrough,u >= IC80"],
                    ["Axonal NMNAT2", "0/3 human CNS proteomes detect protein"],
                ],
                "bullets": [
                    ("Neuronal Protein vs. End-Stage Cell Dropout", "C9orf72-FTD iPSC neurons show elevated SARM1 protein (+0.675, p=0.0268; PMID:42789089), whereas end-stage NYGC frontal bulk RNA (-0.307; GSE153960) reflects projection-neuron loss. Flat bulk FTLD-TDP-C SARM1 (log2FC=0.000; PMID:40713859) alongside rising NAMPT (+0.519) matches post-translational activation."),
                    ("Ecto-CD38 Confounds Plasma cADPR Readouts", "Human plasma cADPR source shares remain unmeasured: Sasaki (PMID:32087251) and Young (PMID:16750163) measured mouse tissue cADPR, and SIR2501 ASCO 2026 #12148 lacked source splits. Under a stylized 5-10% basal SARM1 prior, 90-95% maps to CD38/BST1 or other sources, mandating enzymatic CD38 counter-screening without claiming an exact off-target percentage."),
                    ("Unproven NAD+ Precursor & NAMPT Co-Blockade Boundary", "Labile axonal NMNAT2 protein is undetected across 3/3 human CNS proteomes while somatic NMNAT2 mRNA is flat (0/8 snRNA checks). CNM-Au8 failed HEALEY Regimen C (NCT04414345; PMID:40067821), and completed NO-ALS (NCT04562831, N=394 actual) and EH301 lack posted results as of Dec 2026. Oral NAMPT co-blockade therefore remains unproven."),
                ],
                "tables": [
                    {
                        "caption": "Three-Pillar Phase 1b PK, TE, and PD Requirements (CD38-Aware)",
                        "cols": ["Pillar", "Biomarker / Metric", "Required Threshold", "Critical Assay Trap"],
                        "rows": [
                            ["Pillar 1 · Unbound CNS PK", "Human ALS CSF Ctrough,u & Kpuu", "Kpuu >= 0.30; Ctrough,u >= IC80", "CIPN DRGs lie outside BBB; peripheral PK insufficient"],
                            ["Pillar 2 · Target Engagement", "Enzymatic CD38 screen + NDEV cADPR:NAD+", "Selective SARM1 block; zero CD38 cross-hit", "Plasma cADPR shares unmeasured (5-10% SARM1 prior; ASCO #12148)"],
                            ["Pillar 3 · Axonal / Soma PD", "Washout pNfH/NfL + MScanFit MUNE/CMAP", "Zero 48-72 h washout spike; co-primary MUNE", "NfL-only drops can decouple from MN soma survival"],
                        ],
                    }
                ],
                "audit_notes": [
                    ("Postmortem Bulk, ONT Knockdown & NAMPT Salvage Details", "Spillman et al. 2026 (PMID:42789089, PXD083082) spans n=3 vs 3 C9-FTD (1/10 FTD-MND) iPSC neurons. Single-donor ONT TDP-43 knockdown (Tanaka et al. 2025, PMID:40670663) showed whole-gene SARM1 loss (-1.0054, adj. p=4.85e-49) with zero cryptic exons. Miedema et al. 2025 FTLD-TDP-C DIA (PMID:40713859) reported NAMPT +0.519 (p=1.12e-6, q=4.20e-6) and SARM1 log2FC=0.000 (p=1.00, q=1.00). In ALS lumbar cord, covariate-adjusted NAMPT mRNA (beta=+0.207, p=0.271; raw +0.585) flips negative after 5-marker deconvolution (beta=-0.287, p=0.189). Six human NAMPT homodimer structures (PDB 8TM7, 8F7L, 8Y55, 9WDD, 8IVU, 9IWT) and recessive NMNAT1 blindness (LCA9, PMID:22842230) highlight salvage trade-offs."),
                    ("STMN2-NMNAT2 Co-Variation & NAD+ Clinical Trial Boundaries", "STMN2 and NMNAT2 mRNA co-vary in BA4 excitatory neurons (r=+0.9284, p=1.95e-14; Pineda et al. 2024, PMID:38521060), yet Stmn2 deletion did not lower axonal NMNAT2 or activate SARM1 in mice (Krus et al. 2022, PMID:35767949). In Ruf 2026 L2/3 LINC00507+ neurons, somatic NMNAT2 rises (+0.145, exact p=0.0234) while nuclear NMNAT1 drops (-0.507 in 8/8 donors, p=0.00781). Axonal NMNAT2 is undetected in Guise, Feneberg, and Munich proteomes (raw-only Spiteri 2025 PXD062542 lacks processed human TMT tables). CNM-Au8 HEALEY Regimen C (NCT04414345, N=161, PMID:40067821) yielded DRR=0.98 (95% CrI 0.797-1.188). NO-ALS (NCT04562831, COMPLETED Oct 19, 2026, N=394 actual) and EH301 (NCT03489200) lack posted results as of Dec 2026, and SIR4156 is CTR20253552. Separately, NOPARK early-PD oral NR worsening (MDS-UPDRS +2.72 P=0.02, NMSS +4.22 P=0.009, lower SAEs 17/205 vs 29/205; PMID:42848371) reflects PD levodopa/COMT methyl-donor confounding on stable dopaminergic therapy rather than proven ALS SARM1 toxicity. Meanwhile, 0/4 SIRT3 PDBs supply a native-peptide small-molecule allosteric ternary template (binary PDB 9KTK PMID:40454347; fluorogenic p53-AMC PDB 8V15/8V5U; protein-complex PDB 8BBK). EALS-030 co-blockade requirement stays unproven. Separately, Barbar 2026 (PMID:42926506, preprint) shows mitochondrial NAD+ importer SLC25A51 preserves axonal NAD+ despite sustained SARM1 catalytic activity (cADPR unchanged, p=0.87) in chronic hypomorphic Nmnat2 neuropathy mice (non-ALS; pending patent COI), fails complete axotomy, and requires GAPDH glycolytic flux."),
                    ("Human Motor-Neuron SARM1 Phosphosite Observability & Axonal Protease/Species Bounds", "Zero open-access human postmortem ALS spinal/BA4 or TARDBP-knockdown neuronal phosphoproteomes exist as of Dec 2026. In Watts et al. 2023 ALS patient iPSC-MN ER-stress phosphoproteomics (PMID:38314348, canonical UniProt Isoform-1 verified), regulatory SARM1 S548 (Murata 2018 PMID:30333228) is directly observable and flat (+0.045, q=0.828; JUN S63 unengaged), while Vargas et al. 2026 WT human i3 LMNs (PMID:41980068) detect basal SARM1 S54 and S572. In Smeyers et al. 2025 cortical iNeurons (PMID:41171761), SARM1 pS373 stays exploratory and non-significant across the 647-site panel (Welch p=0.086, opposite-direction E696K, 0 interchain contacts in PDB 7DJT PMID:33944777 vs 3 in PDB 7ANW PMID:33185189). For downstream axonal protease comparators, rodent Capn1 diverges at three human active-site selectivity residues (S209C/M260L/R347K, conserved in macaque; human CAPN2-selective NA-184 PMID:38429943), while CypD S2 exo-site macrocycles bypass active-site paralog homology (PMID:36163383). Raw PXD062419 native CSF peptidomics (PMID:40681694; n=16 unique axonal-tail bonds after MAP1B:747 deduplication, 0/6 passing BH-FDR < 0.05) leaves protease cleavage unproven, and METABALS confirms NfL dominance (AUC=0.86, PMID:42207242)."),
                ],
            },
            {
                "key": "modality",
                "num": "04",
                "pillar": "Right Modality & Exposure",
                "title": "BEXi Washout Hazard, Clinical Rivals & Non-Covalent T-Lock Design",
                "status": "High Risk · BEXi Class Liability",
                "tone": "risk",
                "bluf": "All 122/122 tested orthosteric BEXi scaffolds paradoxically activate SARM1 below IC50 (median 8.6x shift, ~40-80 h dysphagia washout risk), pointing to a non-covalent ARM-TIR octamer T-lock distinct from covalent Cys311 inhibitors.",
                "metrics": [
                    ["BEXi Class Hazard", "122/122 activate sub-IC50 (8.6x median)"],
                    ["Clinical SARM1 Rivals", "4 assets across Lilly, Nura Bio & Sironax"],
                    ["Washout Risk Window", "~40-80 h modeled dwell (t1/2=12-24 h, 10x band)"],
                    ["Modality Readiness", "Preclinical / unproven non-covalent T-lock (0/57 RCSB co-crystals)"],
                    ["Design Differentiator", "Non-covalent ARM-TIR T-lock (zero spike)"],
                ],
                "bullets": [
                    ("Universal Orthosteric BEXi Sub-IC50 Activation Trap", "Cryo-EM filaments (PDB 9TZY/9TZW/9UGJ; PMID:42156967) and 122-compound profiling (PMID:42380237) demonstrate that BEXi prodrugs bridge 3 TIR chains and trigger sub-IC50 activation. Sub-saturating washout accelerates neurite loss (median 8.6x IC50-to-activation-EC50 ratio, IQR 5.1-9.7x), while 1-chain TIR crystals miss this filament liability."),
                    ("Active 4-Asset Clinical Landscape Across 3 Sponsors", "As of Dec 2026, four SARM1 inhibitors are in human trials: Lilly LY3873862 (BEXi), Nura Bio NB-4746 (reversible orthosteric) and NB-9402 (covalent allosteric), and Sironax SIR2501 (undisclosed allosteric). Preclinical comparators include ASHA-624 and covalent Cys311 EV-99 (PMID:35994671)."),
                    ("Two-Seam Structural & Washout Verification Gate", "Because primary ARM-TIR cavity volumes vary across cryo-EM refinements (62.4-201.2 Å³ vs 226.5 Å³ in 7DJT), EALS-030 requires NAD+-stripped apo MD and positive cooperativity (α > 1) on the pre-formed 148.9-170.9 Å³ BB-loop seam. Advancement also requires 48-72 h washout curves (5x to 0.03x IC50) plus Cys311Ala and intact-protein MS non-covalency checks."),
                ],
                "tables": [
                    {
                        "caption": "Clinical & Preclinical SARM1 Inhibitor Landscape (as of Dec 2026)",
                        "cols": ["Program", "Sponsor", "Mechanism / Chemotype", "Stage / Registry", "Key Differentiation / Caveat"],
                        "rows": [
                            ["LY3873862", "Eli Lilly (Disarm)", "Orthosteric BEXi prodrug", "Healthy volunteer complete (NCT05492201, N=84) · ALS Ph1 (NCT07883590)", "BEXi sub-IC50 washout risk; 5-drug CYP DDI; PMID:33406435"],
                            ["NB-4746", "Nura Bio", "Reversible orthosteric", "Ph1b/2a ALS recruiting as of Dec 2026 (NCT07369076, n=80)", "Active clinical reversible orthosteric rival"],
                            ["NB-9402", "Nura Bio", "Covalent allosteric", "Ph1 healthy volunteer (ACTRN12626000650392; WO2025090514A1)", "Chronic thiol-covalent off-target monitoring needed"],
                            ["SIR2501", "Sironax", "Oral allosteric (undisclosed)", "ALS/CIPN (ACTRN12626000441314) · Ph2 CIPN (NCT07765446, n=18)", "Healthy volunteer ANZCTR 387449 (N=82); ASCO 2026 plasma cADPR CD38 caveat"],
                            ["ASHA-624 / EV-99", "Asha / Academic", "Undisclosed / Covalent Cys311", "Preclinical (0 trials; PMID:35994671; WO2023235719A2)", "EV-99 tryptoline acrylamide Cys311 covalent comparator"],
                        ],
                    },
                    {
                        "caption": "SARM1 Modality & Chemotype Trade-Off Matrix",
                        "cols": ["Chemotype", "Binding Site", "Washout Agonism", "Main Translational Risk"],
                        "rows": [
                            ["Orthosteric BEXi", "TIR catalytic pocket (3-chain ADPR bridge)", "122/122 activate sub-IC50", "~40-80 h modeled dysphagia washout spike (4.73x ALS to 45.0x WT single-Kd MWC)"],
                            ["Covalent ARM (dHNN / EV-99)", "ARM Cys311 S-N adduct (PDB 7DJT)", "Monotonic suppression", "Chronic proteome thiol-covalent reactivity; Class II GoF"],
                            ["Non-Covalent T-Lock (EALS-030)", "Inter-protomer ARM-TIR octamer latch", "0 spike by design (untested)", "Needs apo MD, alpha>1 BB-loop cooperativity & 48-72 h proof"],
                        ],
                    },
                ],
                "audit_notes": [
                    ("BEXi Structural & Medchem Audit (22-Structure Comparison)", "Lundback et al. 2026 (PMID:42156967) profiled 15/15 Table 2 compounds (31.6x cross-system potency shift; NB-3 hNGN2 vs Leahey 12.6x). Five isolated TIR crystals (10RA/10RB/10RC/9MW1/9MW2) bridge 1 chain vs 3 chains in filaments (PDB 9TZY/9TZW/9UGJ). Across 10 SARM1 and 3 hCD38 structures (within a 22-structure SARM1/hCD38/cGAS/hOAS1 audit), BEXi bases (Wager v1 MPO 4.29-5.66) form 768.6-891.7 Da ADPR/ADPRP adducts (PDB 7NAK/8D0C/8D0G/9UGJ/9TZW/9TZY). Covalent dHNN reduces to H8L on ARM Cys311 across 8/8 chains (PDB 7DJT S-N bond 2.123-2.125 A), while ecto-CD38 (PDB 1YH3/2I65/3DZK) shares Glu226 chemistry without TIR homology. Orthosteric inhibitors protected peripheral axons in paclitaxel CIPN (Bosanac et al. 2021, PMID:33964142, DOI:10.1093/brain/awab184). Stylized single-Kd 8-protomer MWC washout amplitude spans 4.73x (L0=8 ALS; true 0.5x baseline IC50=17.0x) to 45.0x (L0=120 WT), alongside Leahey's empirical 8.6x median IC50/C_act (~37-75 h dwell at t1/2=12-24 h) [MODEL_PRIOR]."),
                    ("SIR2501 Patents, Cryo-EM Alignment & Disambiguation", "Sironax SIR2501 SAD/MAD tested up to 600 mg/150 mg QD (ASCO 2026 10.1200/JCO.2026.44.16_suppl.12148; SfN 2026 PSTR091; WO2024125624A1, WO2024222835A1, WO2026086928A1; Phase 2 CIPN 30, 45, and 60 mg) and is distinct from Sironax's NAMPT activator SIR4156 (CTR20253552). Ten-structure alignment compares apo-modeled 7CM5 and 9UGA (0 modeled NAD+ atoms, PMID:41138726), NAD+-bound 7CM6/33GI/7ANW, covalent 7DJT, and activated 9UGJ."),
                    ("Exhaustive 57-Structure Partition, Ro 2026 NAD+ Cooperativity & Tonic CNS Safety", "All 57 RCSB human SARM1 entries partition into 24 TIR orthosteric/BEXi complexes, 3 ARM NMN-mimic agonists (9L2D, 9L2F, 9L2G), 1 covalent Cys311 dHNN (7DJT), 1 unmodeled 4.02 A duplex (7QG0, PMID:36564647, PMID:36814037), 8 buffer/crosslinker, 20 NAD/NMN/apo, and 0 non-covalent ARM-inhibitor co-crystals. Inter-protomer locks Arg216-Glu689 (2.67-3.25 A) and Asp325-Arg403 (2.74-2.76 A in 33GI/34BH) break above 8 A in active 9L2E, 9L2F, and 7NAL (Huang 2025, PMID:39964720), whereas SAM-ring Arg468-Asp439 stays static. Ro et al. 2026 SPR (PMID:43106601) shows Genentech allosteric Compound 1 (WO2026080488A1, Wager v1=3.792) co-binds positively with NAD+, tightening NAD+ KD 10.7x (96.3 to 9.0 uM) while weakening NMN KD to 4.7 uM. Adult human CNS safety of reversible T-state locking stays unproven symmetrically across Lin 2014 developmental shRNA (PMID:24744698), Li 2025 constitutive KO (PMID:39489288; passenger-gene confounding in Uccellini 2020, PMID:32268088), and Ademi 2022 unphenotyped gnomAD alleles (PMID:35974060)."),
                ],
            },
            {
                "key": "patient",
                "num": "05",
                "pillar": "Right Patient",
                "title": "TDP-43 Enrichment, Soma-Axon Decoupling & Combination Design",
                "status": "Partial · Soma-Axon Guard",
                "tone": "partial",
                "bluf": "Prospective trials must enrich for non-SOD1 TDP-43-spectrum ALS, pair blood NfL with MScanFit MUNE/CMAP to prevent false-positive go decisions, exclude <0.1% germline SARM1 GoF carriers, and combine with intrathecal splice rescue.",
                "metrics": [
                    ["Enrichment Population", "Non-SOD1 TDP-43-spectrum ALS"],
                    ["GoF Carrier Exclusion", "~0.076% carriers (Class I/II vs P332Q)"],
                    ["Branch A (STMN2)", "Parallel SARM1-independent (no dose sparing)"],
                    ["Branch B (NMNAT2)", "~2-7x (median ~3x) MWC dose sparing"],
                ],
                "bullets": [
                    ("Mouse KO Soma-Axon Decoupling Shapes Trial Endpoints", "Sarm1 deletion protected axons and NMJs in TDP-43Q331K (PMID:31661035) and TBI-accelerated models (PMID:38124145; PMID:39791335), yet lowered NfL in uninjured mSOD1G93A mice without saving motor-neuron somata or survival (PMID:35863521). Trials therefore require non-SOD1 enrichment and co-primary MScanFit MUNE/distal CMAP alongside NfL and exploratory CSF NPTX2."),
                    ("Two-Branch Combination with Intrathecal Splice Rescue", "Oral EALS-030 pairs with intrathecal KCNQ2 (EALS-006), STMN2 (EALS-002), and stratified UNC13A (EALS-001) across complementary axonal pathways. Branch A covers SARM1-independent STMN2 microtubule regeneration (PMID:35767949; PMID:37996528), while Branch B models vesicular NMNAT2 transport stress (PMID:40392845) [MODEL_PRIOR]."),
                    ("Germline SARM1 GoF Carrier Exclusion (<0.1%)", "Validated germline ALS GoF alleles (~0.076% of gnomAD v4.1; PMID:34796871; PMID:34991663) split into Class I latch breakers (~36% hetero-octamer residual NADase floor) and Class II Cys311-wall deformers. A SARM1 knockdown ASO backup (PMID:40473123) targets outside the 3' SLC46A1 overlap."),
                ],
                "audit_notes": [
                    ("NPTX2 Heterogeneity, GoF Variant Classes & Structural Coordinates", "CSF NPTX2 is classified strictly as exploratory per PMID:40781905, with cross-cohort albumin-adjusted CSF MS heterogeneity (Dellar p=0.00747 vs Trautwig DIA p=0.0758 and TMT p=0.364). Matson & Holzbaur 2026 (preprint) confirmed STMN2 promotes plus-end microtubule dynamicity independently of SARM1 (1.0x potency shift). Across cryo-EM structures (NAD+-bound 7ANW aa 26-724, 7DJT aa 27-724, 7NAL NMN-bound ARM-SAM ring, companion 7NAK PMID:35334231, and 9TZY), benign P332Q shows AF=0.986% (97 homozygotes). Class I latch breakers include E252K (3.07 A) and R249C (3.09 A; ~36% Binomial hetero-octamer residual floor at 100x Kd, modeled estimate); Class II Cys311-wall deformers include L223P, del226-232 (AC=52), and R267W (AC=137 near Arg224/Glu264)."),
                    ("Downstream SARM1-BAX Metabolic Death & Soma-vs-NMJ Decoupling", "Pan et al. 2025 (PMID:41364765) mapped SARM1-driven BAX activation and HERC4-mediated APAF1 loss via eHAP screens with axonal validation, aligning with Tian 2021 human i3Neuron BAX CRISPRi survival rescue (+AO +2.237, p=0.0104; PMID:34031600). By contrast, neuronal BAK1 CRISPRi is null (p=0.455), consistent with PTBP1 N-Bak silencing in mature neurons (Lin 2020, PMID:32710818). In SOD1-G93A mice, Bax deletion rescues somata and delays onset/lifespan without preventing eventual NMJ denervation (Gould 2006, PMID:16928866). Separately, Bax/Bak loss leaves TDP-43 cytokines intact (Yu 2020, PMID:33031745), and covalent BAX blocker CBI-3 protects healthy and ALS human iPSC-MNs without human CNS PK (Shi 2026, PMID:42665659)."),
                    ("Multi-Year Post-Arrest Motor-Unit Recovery & >=18-36-Month Trial Calibration", "In 3-year VALOR+OLE (Miller 2026 PMID:41661214, NCT03070119), early-start tofersen achieved 27.3% ITT HHD stability or gain (>=0) at 148 weeks, with 0% simulated probability across 1 million 72-patient 1-year EMPOWER-modeled untreated trials (p<0.001; EMPOWER HHD ran only to 1 year; randomized ALSFRS-R p=0.14). In adult severe SMA on 36-month risdiplam (Vermeer 2026 PMID:42534524), low-floor ATEND median shifted from 24 to 25 (p=0.0023, distinct from uncontrolled post-hoc +1-point 33/55 = 60.0%), and 10/11 persistent RULM=0 completers gained on ATEND (vs 16/72 baseline RULM=0). Over 4.5 years of adult SMA nusinersen (Bjelica 2025 PMID:41174958), distal CMAP showed no significant net gain (peroneal p=0.056, median p=0.059 peaking 7.8 to 8.4 mV at 18 mo then declining, ulnar p=0.366), while pediatric MScanFit MUNE (p=0.001) rose with flat sprouting LSMUP (p=0.99; Kariyawasam 2020 PMID:33106369). Cross-sectional pre-DMT SMA (>=12 yr; Ros 2025 PMID:41369146) showed 38% (39/102) >=5% RNS decrement overall and 51% (27/53) in non-sitters (reversibility untested), while cross-sectional D50-model ALS MUNIX M50 (14.9 mo) preceded D50 (28.4 mo) by 13.8 months in 83.8% (186/222, reported 84%; Ebersbach 2023 PMID:36894607). In ROCK-ALS (NCT03792490, Wolff 2026 PMID:42235092), fasudil/placebo-pooled MUNIX-10 declined 831 to 705 to 637 (fasudil attenuated decline; informative dropout p=0.002), and age-, sex-, and fasudil-adjusted log(NfL/MUNIX-10) AUC=0.80 (95% CI 0.70-0.91 vs NfL 0.74; 5-fold CV 0.73, 95% CI 0.45-0.98) supports >=18-36-month pivotal horizons. By contrast, open-label oral fasudil REAL (NCT05218668, Pena 2026 PMID:42372734; n=62 actual published vs ClinicalTrials.gov N=40 estimated as of Dec 2026) reported an inverted serum NfL dose-response (-15.4% at 180 mg/day vs -0.4% at 300 mg/day), reinforcing controlled multi-endpoint trial calibration."),
                ],
            },
        ],
    },
    "C006": {
        "subtitle": "Intrathecal Steric-Blocking 2'-MOE SSO Restoring KCNQ2 Canonical Exon-5 Inclusion in Kv7.2 Channels",
        "ident": [
            ("Gene / HGNC", "KCNQ2 (HGNC:6296)"), ("MANE", "ENST00000359125 (-)"), ("UniProt", "O43526 (Kv7.2, 872 aa)"),
            ("3D Cryo-EM", "PDB 24VI/24VJ/24VK (3:1 PIP2 Gate) · 22SA/22SB · 7CR2/7CR0"), ("Promoted SSO", "Window #5 chr20:63442048-63442065(-) (Pass-Clean Anchor)"),
            ("IDG TDL · Modality", "Tclin (WT Kv7.2 Pore) · Intrathecal 2'-MOE SSO"),
        ],
        "grades": [
            ("Human Pathology & Excitability", "NYGC cord p=2.84e-4 (GSE153960); Ezogabine Ph2 NCT02450552 SICI p=0.009 (PMID:33226425); QRL-101 NCT06714396 mNETT+ (sponsor disclosure)"),
            ("i3Neuron Splicing & 3D Cryo-EM", "Brown dPSI=+0.214 (PMID:35197628); Joseph smKCNQ2/ASO 9/ASO 13 rescue & ER trap (PMID:41174170); PDB 7CR2 Trp236"),
            ("Off-Target & WT-ISE Screen", "Pass-Clean anchor Window #5 (WT-neutral -0.35%) & ASO 13 trim Window #4 (Caution, -0.18%) clear off-target and WT ISE screens; Windows #1-#3 excluded"),
        ],
        "verdict_box": {
            "exec_bluf": "TDP-43 depletion induces in-frame KCNQ2 Exon-5 skipping (Brown i3Neuron dPSI +0.214), excising Trp236 and trapping Kv7.2-DeltaE5 in the ER; heterologous 1:1 CHO-KCNQ3 co-expression cuts Kv7 current by 43.8% (calibrated to ~19-21% loss at dPSI +0.214). Intrathecal steric splice restoration via Pass-Clean Window #5 and ASO 13 trim Window #4 aims to rebuild native channel density without systemic Kv7 opener side effects.",
            "pass_short": [
                ("Intron-5 Exon-Inclusion Microwalk", "Benchmark Pass-Clean Window #5 and ASO 13 trim Window #4 head-to-head against intact ASO 13 and shifted 16-mer ASO 9 across 30%, 60%, and 90% TDP-43-KD iPSC-MNs and wild-type PV+/DRG neurons (>=60% skip suppression, zero WT ISE loss)."),
                ("NHP Bridging & Excitability PD", "Confirm NHP cervical (C3-C5) and BA4 cortical EC80 rescue (<=3 mg/strand), complete standalone ICH M3(R2) GLP intrathecal toxicology, and pair with human EALS-005 TMS SICI/SDTC readouts."),
                ("Multiplex Mass & Safety Ceiling", "Pass factorial 2-plex versus 3-plex uptake, DRG, and Ca2+-oscillation safety at 6-9 mg total intrathecal dose (<=3 mg/strand; excluding unvalidated 24-48 mg loads)."),
            ],
            "kill_short": [
                ("No Inclusion Gain or Paradoxical Skip", "Zero Exon-5 inclusion rescue or worsened skipping across the Intron-4/Intron-5 microwalk."),
                ("Wild-Type TDP-43 Eviction or Off-Target", "Induction of KCNQ2-DeltaE5 in healthy wild-type neurons, PV+ interneurons, or DRGs, or 18-mer UG-repeat toxicity."),
                ("Uptake Saturation or Acute Neurotoxicity", ">30% endosomal-escape competition loss in multiplex dosing or acute PS-oligo Ca2+-oscillation suppression."),
            ],
            "pass_gate": (
                "- Head-to-Head Intron-5 Exon-Inclusion Microwalk: Run a preclinical microwalk across graded (30%/60%/90%) TDP-43-CRISPRi human iPSC-MNs and TDP-43-intact wild-type neurons (PV+ cortical interneurons implicated in DEE7, oculomotor MNs, and primary human DRGs). Benchmark lead Pass-Clean anchor Window #5 at chr20:63442048-63442065(-) (18 bp, Tm=65.96C, hnRNP A1/A2 ISS, CLIP-free, WT-neutral -0.35%, 0 bp null-ASO overlap) and Window #4 18-nt ASO 13 trim at chr20:63442120-63442137(-) (Caution, Tm=58.99C, WT-neutral -0.18%). Test both head-to-head against intact 21-nt Joseph ASO 13 (-57.8% skip), shifted 16-mer ASO 9 at chr20:63442383-63442398(-) (-1.50% WT safe, avoiding ASO 9's -4.31% WT ISE hazard), and Joseph smKCNQ2 (PMID:41174170; fails on 65 pre-mRNA 0-mm hits). Passing candidates must suppress Exon-5 skipping >=60% without WT ISE loss or Ca2+/TLR9/DRG neurotoxicity.\n"
                "- NHP Biodistribution, GLP Tox & Human Excitability PD: Verifies NHP cervical (C3–C5 phrenic) & BA4 Betz cortical EC80 rescue (testing <=3 mg lumbar-to-BA4 rostral delivery), dedicated single-agent ICH M3(R2) GLP intrathecal toxicology, and human EALS-005 TMS SICI/SDTC target engagement.\n"
                "- Genotype-Stratified Combination Dosing: Passes factorial, genotype-stratified 2-plex vs. 3-plex uptake/DRG/Ca2+ safety targeting a 6–9 mg (<=3 mg/strand) total intrathecal ASO dose (classifying unvalidated 24–48 mg loads as a DRG/radiculotoxicity hazard)."
            ),
            "kill_gate": (
                "- Enhancer Masking Failure: Zero Exon-5 inclusion gain or paradoxical Exon-5 skipping exacerbation across the dense Intron-4/Intron-5 microwalk (avoiding the excluded Intron-5 ISE zone around excluded Window #3).\n"
                "- WT TDP-43 Cis-Eviction or Sub-18-Mer Toxicity: Steric competition with endogenous WT TDP-43 inducing KCNQ2-DeltaE5 in healthy TDP-43-intact neurons, PV+ interneurons, or DRGs, or off-target 18-mer UG-repeat toxicity.\n"
                "- Combination Uptake or Neuronal Toxicity: >30% 2-plex/3-plex endosomal-escape loss or acute PS-oligo Ca2+-oscillation suppression."
            ),
        },
        "related": ["C005", "C001", "C002", "C003", "S06"],
        "causal": {
            "callout_kind": "RATIONALE",
            "nodes": [
                ("Nuclear TDP-43 Depletion", "Loss of intronic UG-repeat splicing control at KCNQ2 Exon 5 (PMID:35197628)"),
                ("In-Frame Exon-5 Skip (126 bp, 42 aa)", "Excises 42 aa (Glu231-Leu272: S5–turret–pore helix & Trp236 pocket), yielding translated KCNQ2-DeltaE5 protein (PMID:41174170)"),
                ("ER Retention & Dominant-Negative Trap", "KCNQ2-DeltaE5 accumulates in the ER and cuts heterologous CHO-KCNQ3 Kv7 current by 43.8% pooled at 1:1 input (117.3 vs 208.6 pA/pF; PMID:41174170; calibrated to 18.7-20.8% pooled / 12.8-31.0% 3-recording span at Brown dPSI +0.214)"),
                ("Lead Clean Window #5 & ASO 13 Trim Window #4", "Candidate Windows #1–#3 fail off-target or wild-type enhancer screens; Pass-Clean Window #5 at 63442048-63442065(-) (WT-neutral -0.35%) & ASO 13 trim Window #4 advance vs. intact ASO 13 & shifted 16-mer ASO 9"),
            ],
            "trap_title": "MODALITY RATIONALE: Why Kv7 Openers Alone (C005 / C003) Face a Surface-Density Ceiling",
            "trap_short": "Small-molecule Kv7 openers bind Trp236 inside Exon 5 (PDB 7CR2, 3.00 Å H-bond; PMID:32884139) and remain acutely active on residual WT channels (ezogabine SICI p=0.009; QRL-101 mNETT+). However, ER-retained KCNQ2-DeltaE5 imposes a surface-density ceiling and systemic CNS AEs favor intrathecal splice restoration.",
            "trap_desc": "PDB 7CR2 (Li et al. 2021, PMID:32884139) shows retigabine/ezogabine requires a 3.00 Å NE1-O3 H-bond (2.97 Å closest CZ2-O3 contact) to Trp236 inside Exon 5. Residual WT Kv7.2/Kv7.3 heteromers respond acutely to small-molecule openers, including ezogabine (NCT02450552, SICI p=0.009, PMID:33226425) and QRL-101 (NCT06714396 mNETT+ with 0 SAEs per sponsor disclosure; CT.gov results unposted as of Dec 2026; BHV-7000 confirmed not in ALS as of Dec 2026). However, KCNQ2-DeltaE5 ER retention (PMID:41174170) and systemic Kv7 CNS AEs favor intrathecal splice restoration.",
        },
        "ev_matrix": {
            "tracks": [
                {"kind": "dpsi", "tone": "disease_gain", "lbl": "Brown i3Neuron Exon-5 skip (PMID:35197628)", "val": 0.214, "stat": "dPSI = +0.214", "p": "MAJIQ 'FDR'=4.15e-24", "tag": "MEASURED"},
                {"kind": "log2fc", "tone": "disease_loss", "lbl": "NYGC Cervical Cord GC+cell OLS (n=87, GSE153960)", "val": -0.465, "ci": [-0.705, -0.225], "stat": "-0.465 log2FC", "p": "p=2.84e-4", "tag": "MEASURED"},
                {"kind": "log2fc", "tone": "disease_loss", "lbl": "Pineda BA4_Exc GC-adj OLS (n=32, PMID:38521060)", "val": -0.302, "stat": "-0.302 log2FC", "p": "p=0.0357", "tag": "MEASURED"},
                {"kind": "log2fc", "tone": "null_or_diluted", "lbl": "Spillman C9-FTD P2 Synaptosome DIA (n=19, PMID:42789089)", "val": 0.247, "stat": "+0.247 log2FC", "p": "p=0.527 NS", "tag": "MEASURED"},
            ],
            "callouts": [
                {"lbl": "Joseph-calibrated heteromer interpolation (LSV1 0.214; 3-rec span 12.8–31.0%)", "stat": "18.7–20.8% pooled (LSV2 14.9–16.7%)", "p": "CHO 1:1 43.8% (2 electrop., 3 rec.)", "tag": "MODEL_PRIOR"},
                {"lbl": "Lead Windows #5 / #4 WT AlphaGenome canonical inclusion", "stat": "-0.35% / -0.18%", "p": "WT-neutral (vs ASO 9 -4.31%)", "tag": "MODEL_PRIOR"},
                {"lbl": "PDB 7CR2 Exon-5 partner res <=5A & Trp236 NE1–O3 H-bond", "stat": "26 res · 3.00A (2.97A min)", "p": "42/42 aa", "tag": "MEASURED"},
            ],
        },
        "sig_fig": {
            "kind": "locus_sso",
            "title": "GRCh38 KCNQ2 Exon-5 Skipping Locus: Lead Windows #5 / #4 & Excluded Windows #1–#3 (chr20, - strand)",
            "caption": "1-based closed GRCh38 locus map of the KCNQ2 Exon-5 skipping region. Candidate KCNQ2 Splice Windows #1–#3 fail off-target or wild-type enhancer screens (Window #3 fails PPA2 and 3/3 WT ISE; Window #1 fails 14 protein-coding 18-mer genes; Window #2 carries a PTCH1 warning). Backup Window #4 at chr20:63442120-63442137(-) (Caution, 18-nt trim of active Joseph ASO 13 with -57.8% skip, WT-neutral -0.18%) and lead Pass-Clean anchor Window #5 at chr20:63442048-63442065(-) (Tm=65.96°C, hnRNP A1/A2 ISS, CLIP-free, WT-neutral -0.35%, 0 bp null-ASO overlap) advance for head-to-head microwalk testing. Comparators include intact ASO 13 and shifted 16-mer ASO 9 at chr20:63442383-63442398(-) (-1.50% WT safe).",
            "strand": "-", "chrom": "chr20", "win_lo": 63439550, "win_hi": 63444900,
            "zoom_lo": 63442030, "zoom_hi": 63442640,
            "iv_notes": {
                "5": "Lead Anchor (ISS block, Exon-5 inclusion): WT-neutral (-0.35%), CLIP-free",
                "4": "ASO 13 Trim (ISS block, Exon-5 inclusion): WT-neutral (-0.18%), CLIP-free",
                "3": "FAIL (Excluded): PPA2 0-mm + 3/3 WT ISE",
                "1": "FAIL (Excluded): 14 PC 18-mer 0-mm + 1 CLIP",
                "2": "WARN (Excluded): PTCH1 1-nt bulge + 2 CLIP",
            },
            "exons": [
                {"lbl": "Exon 6", "lo": 63439598, "hi": 63439708, "kind": "canon"},
                {"lbl": "Exon 5 (Skipped 126bp / Trp236)", "lo": 63442406, "hi": 63442531, "kind": "skip"},
                {"lbl": "Exon 4", "lo": 63444659, "hi": 63444834, "kind": "canon"},
            ],
            "snps": [{"lbl": "3'SS AVI=54.8", "pos": 63442531}, {"lbl": "5'SS AVI=33.7", "pos": 63442405}],
        },
        "safety": [
            ("Restoration on Constrained Gene", "MITIGATED", "gnomAD v4.1.1 MANE Select pLI = 1.000, LOEUF = 0.258 (14/84.8 LoF, mis_z = 5.61; gnomAD v2.1.1 gene LOEUF = 0.158; SSO restores WT Exon 5)"),
            ("Dividing-Line Context (DepMap)", "GATE", "Mean Chronos = +0.041 in dividing tumor lines (which lack M-current; human het LoF causes DEE7 epilepsy)"),
            ("CNS-Restricted Intrathecal Route", "MITIGATED", "IT 2'-MOE bypasses systemic bladder Kv7 urinary retention (CHEMBL41355) & systemic Kv7 CNS AEs (BHV-7000 confirmed not in ALS as of Dec 2026)"),
            ("Off-Target & WT-ISE Screen", "GATE", "Windows #1-#3 fail off-target or WT enhancer screens; Pass-Clean Window #5 (WT-neutral -0.35%) & ASO 13 trim Window #4 (WT-neutral -0.18%; Joseph ASO 2 fails 65 pre-mRNA 0-mm hits, ASO 9 -4.31% WT ISE) advance for head-to-head microwalk + PS/DRG screens"),
            ("WT TDP-43 Cis-Eviction & CLIP Guard", "GATE", "Both Intron-5 anchors (Window #5 & Window #4) are 100% Kozareva CLIP-free and have 0 bp overlap with Joseph 2025 null ASOs, requiring empirical preclinical TDP-43-KD + WT PV+/DRG screening"),
        ],
        "safety_meta": {
            "status": "Partial · WT-ISE & CLIP Guard",
            "tone": "gate",
            "bluf": "Because KCNQ2 is strictly loss-of-function intolerant (pLI 1.000; human haploinsufficiency causes DEE7 epilepsy), splice restoration must prove zero wild-type enhancer disruption in healthy neurons. Pass-Clean Window #5 and Window #4 are CLIP-free and bypass systemic bladder Kv7 toxicity via intrathecal delivery.",
            "struct_bluf": "Homomeric (7CR2, 7CR0, 22SA, 22SB) and 3:1 KCNQ2/KCNQ3 heterotetramer (24VI, 24VJ, 24VK) cryo-EM structures resolve all 42 Exon-5 residues including Trp236. Opening the inner pore gate strictly requires canonical PIP2 co-binding alongside retigabine-site openers, whereas KCNQ2-DeltaE5 lacks the entire S5-pore drug pocket.",
            "struct_table": {
                "caption": "KCNQ2 Homomer & 3:1 KCNQ2/KCNQ3 Cryo-EM Structural Profile",
                "cols": ["Structure (PDB)", "Stoichiometry / Ligand", "Inner Pore Gate (S314 / L318)", "Translational Relevance"],
                "rows": [
                    ["7CR2 / 7CR0 (PMID:32884139)", "Homomer · Retigabine / Apo", "Trp236 NE1-O3 H-bond 3.00 Å", "Confirms retigabine pocket lies inside skipped Exon 5"],
                    ["22SA / 22SB (PMID:42631357)", "Homomer · c60+PIP2 vs c106", "Open 9.91 / 14.65 Å vs Closed 3.86 / 5.40 Å", "Maps opposite-polarity opener vs 33.1 nM blocker gate"],
                    ["24VI / 24VJ (Wang 2026)", "3:1 Heteromer · Apo / CLM142", "Closed 4.755 Å (apo) / 4.838 Å (CLM142)", "CLM142 alone (4 pockets, MPO 4.395) leaves pore shut"],
                    ["24VK (Wang 2026)", "3:1 Heteromer · CLM142 + PIP2", "Open 8.399 Å (Ser314/Ser353)", "Pore opening depends on PIP2 co-binding; 2:2 unstaged"],
                ],
            },
        },
        "struct_note": "Cryo-EM structural coverage spans homomeric PDB 7CR2 (retigabine, PMID:32884139), apo PDB 7CR0, and activator PDB 22SA (c60 + PIP2, 3.10 Å, open inner pore gate S314 9.91 Å and L318 14.65 Å, L307 6.32 Å). It also includes opposite-polarity 33.1 nM blocker PDB 22SB (c106, 3.00 Å, closed gate S314 3.86 Å and L318 5.40 Å, L307 4.09 Å, with 2.27–2.29 Å N02–S303 refinement caution; Ciaglia et al. 2026, PMID:42631357). Complementing these homomers, 3:1 KCNQ2/KCNQ3 heterotetramers PDB 24VI, 24VJ, and 24VK (Wang 2026 Vita, 10.15302/vita.2026.05.0032) confirm CLM142 (Wager CNS MPO v1=4.395) occupies 4 pockets (3 KCNQ2 Exon-5 Trp236 plus 1 KCNQ3). Opening Ser314/Ser353 remains strictly dependent on canonical Kv7 PIP2 co-binding: apo 24VI measures 4.755 Å, CLM142 alone in 24VJ stays closed at 4.838 Å, and CLM142 plus PIP2 in 24VK opens to 8.399 Å. Static wild-type cryo-EM does not separate dominant-negative assembly from ER retention, and 2:2 heteromers 24VU and 24VY remain unstaged. In exploratory AlphaFold 3 modeling (PMID:38718835; strictly unproven), introducing one KCNQ2-DeltaE5 subunit into a 1:2:1 KCNQ2/KCNQ3 heteromer drops ipTM from 0.73 to 0.58 (DeltaE5 ipSAE 0.026-0.029) and widens TIGYGD inner Thr cross-pore asymmetry from 0.09 to 1.82 Å. Separately, WT AlphaGenome 2 BA4 excitatory max |splice/polyA| score confirms failed Window #3 (0.0901) exceeds Lead Window #5 (0.0270). All 42 Exon-5 residues (Glu231–Leu272, 100% conserved human/mouse/rat) are resolved, confirming that retigabine-pocket (S5–S6) modulators depend on Exon-5 Trp236. Expression-gated ENCODE eCLIP marks KCNQ2 unexpressed in K562/HepG2, whereas gene-wide ENCORI CLIP-seq (starBase 2.0 lineage, PMID:24297251) confirms TARDBP occupancy on KCNQ2 in human motor neurons (11 clusters, 49 sites across 21 CLIP experiments; HBB negative control=0; Exon-5 overlap untested). Separately, NYGC constitutive sQTL rs6010942 (medial motor cortex q=0.030, temporal cortex q=0.0087; ALS GWAS p=0.435) modulates splicing of pore-gate residues aa 310–319 (L312/S314/L318) as a potential pharmacogenetic modifier, while Tian 2021 CRISPRa protects against ferroptosis (+3.5683, PMID:34031600) and Boggess 2026 CRISPRi knockdown splits evoked (+0.3111, p=0.0081) versus spontaneous (-0.1951) firing (PMID:42669708).",
        "sections": [
            {
                "key": "target",
                "num": "01",
                "pillar": "Right Target",
                "title": "Disease Mechanism & Human Genetics",
                "status": "Strong",
                "tone": "strong",
                "bluf": "Nuclear TDP-43 loss triggers in-frame skipping of KCNQ2 Exon 5 (126 bp, 42 pore residues; Brown i3Neuron dPSI +0.214), trapping Kv7.2-DeltaE5 in the ER; heterologous 1:1 CHO-KCNQ3 expression reduces Kv7 current by 43.8%.",
                "metrics": [
                    ["Measured CHO Current", "56.2% residual WT (-43.8% loss at 1:1)"],
                    ["Human Constraint", "gnomAD v4.1.1 pLI=1.000, LOEUF=0.258"],
                    ["Exon-5 Excision", "42 aa (Glu231-Leu272; includes Trp236)"],
                    ["Calibrated RNA Model", "18.7-20.8% pooled (3-rec. 12.8-31.0%)"],
                ],
                "bullets": [
                    ("Direct ER-Trap Electrophysiology", "Joseph et al. 2025 (PMID:41174170) showed ER-retained KCNQ2-DeltaE5 cuts +40 mV Kv7 current from 208.62 to 117.30 pA/pF (43.8% pooled loss at 1:1 CHO-KCNQ3 input). That 1:1 anchor spans 2 electroporations and 3 recordings, while splice-modulating smKCNQ2 rescued TDP-43-depleted human neuronal firing."),
                    ("Partial Dominant-Negative vs. Haploinsufficiency Bound", "Strict complete single-subunit poisoning at 1:1 plasmid input predicts 75.0% (2:2) to 93.8% (4:0) loss versus measured 43.8%, ruling out complete ablation and consistent with partial dominant-negative ER retention or buffered haploinsufficiency (1-point p=0.50 anchor)."),
                    ("Joseph-Calibrated Heteromer Interpolation", "Calibrating to Joseph's 43.8% pooled loss at p=0.50 projects 18.7-20.8% loss at Brown LSV 1 (dPSI=0.2139) and 14.9-16.7% at LSV 2 (dPSI=0.1697) across linear, 2:2, and 3:1 heteromers. Repeating this RNA-proxy interpolation across all three Fig. 3h recording means spans 12.8-31.0% (sensitivity span, not a confidence interval) [MODEL_PRIOR]."),
                    ("Exon-17 CK2 AIS Guardrail & EFR3B Paralog Flip", "Retained Exon-17 CK2 anchoring at S839/S843 (Xu 2015, PMID:25998125) plus microglial activation under CSNK2A1/2 knockdown (PMID:35953545) bar CNS CK2 inhibition. Upstream PIP2 co-factor EFR3B flips to adult EFR3A dominance in human cortex and spinal motor neurons, keeping direct KCNQ2 Exon-5 splice rescue ahead of EFR3B modulation."),
                ],
                "audit_notes": [
                    ("Calibrated Heteromer Model Equations & Retired Uncalibrated Bound", "Anchoring (1 - gamma * p)^k = 117.30 / 208.62 = 0.5623 at p=0.50 (Joseph et al. 2025, PMID:41174170, Fig. 3h CHO-KCNQ3 heteromers) solves gamma=0.5003 (2:2 heteromer) and gamma=0.3493 (3:1 cryo-EM heteromer, PDB 24VI). At Brown LSV 1 (dPSI=0.2139), pooled-scenario loss is 18.7% (linear), 20.3% (2:2), and 20.8% (3:1); at LSV 2 (dPSI=0.1697), 14.9% (linear), 16.3% (2:2), and 16.7% (3:1). Across the three individual Fig. 3h replicate recording means across 2 electroporations (241.38/93.31 = 61.3%, 179.69/126.12 = 29.8%, and 203.34/116.48 = 42.7%), the same three formulas span 12.8-31.0% at LSV 1 and 10.2-25.2% at LSV 2, an exploratory sensitivity span rather than a confidence interval or patient current measurement. Uncalibrated complete single-subunit poisoning is retired because it predicts 75.0-93.8% loss at p=0.50, contradicting the measured 43.8%."),
                    ("Exon-17 APA Coordinates, CK2 AIS Liability & EFR3B-PI4KA Paralog Flip", "GENCODE v46 locks KCNQ2 S810 at chr20:63406833-63406835(-) and Ankyrin-G I834-D844 at chr20:63406731-63406763(-), with 0 Zeng 2025 (PMID:41120750) and 0 Kozareva 2025 preprint (PMID:41256508) CLIP peaks in Exon 17, 3'-Ext, or Intron 16. Bryce-Smith 2025 Table S3 (PMID:41120751) logs 7 KCNQ2 APA rows: 6 cortical 3'-UTR rows downstream of stop chr20:63406644-63406646(-) plus 1 SK-N-DZ Intron-8 IPA. Retained Exon-17 CK2 S839/S843 anchoring (Xu 2015, PMID:25998125) alongside dominant-negative KCNQ2-DeltaE5 (PMID:41174170) preserves CNS CK2 AIS-destabilization liability, reinforced by microglial activation upon CSNK2A1/2 knockdown (Drager 2022, PMID:35953545). For upstream PI(4)P/PIP2 synthesis via EFR3-PI4KA (PMID:26571211) gating KCNQ2/3 (PMID:12670425), i3Neurons express 10.4x-10.5x molar EFR3B over EFR3A, whereas adult cortex flips to 2.9x-3.4x EFR3A (Pineda PMID:38521060; Petrescu PMID:42551425) and lumbar motor neurons stay 1.27x-1.73x EFR3A-dominant (Takeuchi PMID:41218062; Barretto preprint PMID:42619860). Spinal EFR3B loss tracks glia in cervical GSE287257 (Zelic PMID:40132594) and attenuates in NYGC cord under MBP adjustment (Humphrey PMID:36482247), while NGN2 cortical-neuron eCLIP GSE276985 (PMID:40456907) and Scialo 2025 proteomics (PMID:40157355) are null on EFR3B."),
                ],
            },
            {
                "key": "tissue",
                "num": "02",
                "pillar": "Right Tissue & Exposure",
                "title": "Human CNS Pathology & Three-Pillar Translational PD",
                "status": "Partial · Key PK-PD Path",
                "tone": "partial",
                "bluf": "Exon-5 skipping replicates in ALS motor cortex (29.5%), lumbar cord (17.3%), and Mayo FTLD-TDP (P<0.0001 with pTDP-43), paired with uniquely actionable human TMS SICI/SDTC target engagement.",
                "metrics": [
                    ["Human CNS Skip Rate", "29.5% motor cortex · 17.3% lumbar cord"],
                    ["Mayo FTLD-TDP qPCR", "beta=4.994 (P<0.0001; pTDP-43 P<0.0001)"],
                    ["Cortical / Cord RNA", "Cervical -0.465 · Ruf L2/3 -0.275"],
                    ["Human Clinical PD", "TMS SICI <=5.5% RMT & axonal SDTC"],
                ],
                "bullets": [
                    ("Human Junction & RT-qPCR Replication", "TDP-43-dependent Exon-5 skipping replicates in i3Neurons (dPSI=+0.214; PMID:35197628), 6/6 sorted C9orf72 neuronal nuclei (PMID:35197626), 29.5% of Target ALS/NYGC motor cortices, and 17.3% of lumbar cords. Mayo FTLD-TDP RT-qPCR tracks biochemical pTDP-43 (P<0.0001; PMID:41174170)."),
                    ("Translated ER-Retained Isoform & Shared-Peptide Proteomics", "Because whole-gene Ribo-seq cannot separate isoforms, Joseph 2025 confirmed translated ER-retained KCNQ2-DeltaE5 by biotinylation immunoblots and spinal motor-neuron GRP78/ubiquitin-B inclusions. Postmortem shared-peptide DIA confirms cortical protein loss in Kozareva (-0.635, FDR=0.0226) and Miedema (-0.361, p=3.90e-6), while Spillman P2 synaptosomes are null."),
                    ("Three-Pillar Human PK, TE, and PD Cascade", "Phase 1b bridges strand-specific CSF PK to NHP C3-C5/BA4 splice EC80 (Pillar 1) and tracks >=16-24 week CSF pNfH/NfL (Pillar 3). Pillar 2 pairs cortical TMS SICI (<=5.5% RMT; PMID:42592079) and median-nerve SDTC calibrated to ezogabine (PMID:33226425) with pre-amplified NDEV dPCR."),
                ],
                "tables": [
                    {
                        "caption": "Multi-Cohort Splicing, Expression & Proteomics Concordance",
                        "cols": ["Cohort / Assay", "System / Compartment", "Effect & Significance", "Interpretation / Caveat"],
                        "rows": [
                            ["Brown 2022 (PMID:35197628)", "WTC11 i3Neuron RNA-seq", "LSV1 dPSI=+0.2139 (LSV2 +0.1697)", "MAJIQ 'FDR'=4.15e-24; P(|dPSI|>=0.10)=0.999994"],
                            ["Ma 2022 / Joseph 2025", "Sorted C9 nuclei (GSE126543)", "LeafCutter +0.243 / MAJIQ +0.451", "BH-FDR=1.45e-5; detected in 6/6 coverage-passing C9"],
                            ["Mayo Brain Bank (n=116)", "Frontal isoform RT-qPCR", "beta=4.994 vs Ctrl (P<0.0001)", "89 FTLD-TDP vs 27 Ctrl; pTDP-43 beta=0.835 (P<0.0001)"],
                            ["NYGC & Pineda & Ruf", "Cervical / BA4 / L2/3 nuclei", "-0.465 / -0.302 / -0.275 log2FC", "GSE153960 p=2.84e-4; PMID:38521060; PMID:41803120"],
                            ["Kozareva & Miedema", "FTLD cortical homogenate DIA", "-0.635 (FDR=0.023) / -0.361 (p=3.9e-6)", "PMID:41256508 & PMID:40713859; Spillman P2 null p=0.527"],
                            ["Dargan 2025 (GSE299341)", "i3Neuron Soma / Neurite RNA", "Soma +0.150 / Neurite +0.741", "Escapes acute NMD (in-frame 126-bp skip); isoform-blind"],
                        ],
                    },
                    {
                        "caption": "Three-Pillar Clinical Translational Framework (PK, TE, and PD)",
                        "cols": ["Pillar", "Measurement / Biomarker", "Target Threshold / Calibration", "Critical Assay Caveat"],
                        "rows": [
                            ["Pillar 1 · CNS Exposure", "Strand-specific CSF PK bridged to NHP C3-C5 & BA4", "Confirm <=3 mg lumbar IT overcomes BA4 dilution", "0.15-0.58 mg-eq/strand modeled at BA4 for 6-9 mg"],
                            ["Pillar 2 · Target Engagement", "Cortical TT-SICI + axonal SDTC + NDEV dPCR", "SICI <=5.5% RMT (1-7 ms ISI); APB CMAP >=1.0 mV", "Unfractionated CSF EVs sit at Cq>35; needs pre-amp + ISEV"],
                            ["Pillar 3 · Proximal PD", ">=16-24 wk CSF pNfH/NfL + exploratory NPTX2", "Post-loading decline; NPTX2 strictly exploratory", "SOD1 NPTX2 divergence (PMID:40781905)"],
                        ],
                    },
                ],
                "audit_notes": [
                    ("NYGC Shared-Project Sensitivity, Dargan QC & LATE-NC Spatial Checks", "Joseph et al. 2025 (PMID:41174170) evaluated 1,124 RNA-seq samples from 252 donors (Fig. 2a-e), Mayo RT-qPCR (Fig. 2f-i, 31 MND + 58 non-MND FTLD-TDP, 95% CI 3.809-6.179; pTDP-43 95% CI 0.599-1.071), and CHO/iPSC immunoblots (Fig. 3j-l, 4b-f, 7a-g). Whole-gene Brown Ribo-seq is isoform-blind (+0.2350, adj. p=0.9828; RNA adj. p=0.2286). Spillman et al. 2026 (PMID:42789089) C9-FTD Type A P2 synaptosomes showed +0.247 (p=0.527, BH-FDR=0.785, n=19). Ruf et al. 2026 (PMID:41803120, n=8 QC-passing paired donors of 10 M1 FANS-seq) showed L2/3 LINC00507+ KCNQ2 -0.275 (paired p=0.00926, exact p=0.00781) and pooled KCNQ2 -0.2419 (p=0.00746) + KCNQ3 -0.3669 (p=0.00149) with ANK3 preserved (p=0.416). In NYGC shared-project fixed-effects OLS, an apparent cerebellar drop resolves as a site/GC artifact (-0.7668, p=7.15e-6 to -0.0269, p=0.797, n=94), lumbar cord is flat (+0.169, p=0.520, n=119), and cervical retains -0.343 (p=0.157, n=119; underpowered below 0.68 log2FC vs full prep-adjusted n=200 -0.864, p=7.44e-5 and GC+cell n=87 -0.465, p=2.84e-4). Dargan et al. 2025 (PMID:40737092) excluded failed 541-read library TDP43.20 (DESeq2 normalization; synaptic control SYP Soma p=0.443, Neurite p=0.457; KCNQ2 Soma p=0.032, Neurite p=7.25e-5). Xenium LATE-NC hippocampus (GSE352490, 24 donors / 499,356 QC cells; DOI:10.1101/2025.04.20.648873) shows a nominal 1-probe cryptic KCNQ2 rise (60.1% excitatory share; canonical partner-ratio delta=+0.0612, permutation p=0.0117, BH-FDR=0.280)."),
                    ("Phase 1b NDEV Calibration, L1CAM Boundary & ISEV Controls", "Pre-amplified L1CAM+/ATP1A3+ neuron-derived extracellular vesicle (NDEV) dPCR with ISEV controls (PMID:38158550) is required because unfractionated CSF EVs sit at <3-10 copies/mL (exact Poisson modeling clears LoD>=95% in 12/120 scenarios and LoQ CV<=20% in 4/120 scenarios, requiring >=5-10 mL pre-RT capture or bespoke PRM-MS). Biofluid L1CAM studies conflict on EV association: Norman 2021 (PMID:34092791) and Kadam 2025 (PMID:40210837) find most CSF and plasma L1CAM is free/non-vesicular, whereas Nogueras-Ortiz 2024 (PMID:38868956) reports single-EV validation in blood. Phase 1b must therefore document vesicle enrichment, free-protein clearance, target copy numbers, failed-assay counts, and orthogonal neuronal confirmation before interpreting a negative CSF NDEV sample as lack of target engagement."),
                ],
            },
            {
                "key": "modality",
                "num": "04",
                "pillar": "Right Modality & Exposure",
                "title": "Kv7 Openers vs. Unvalidated Clean SSO Anchor Window #5",
                "status": "Unvalidated Lead · 0 Clinical ASOs",
                "tone": "gate",
                "bluf": "Zero clinical KCNQ2 ASOs exist as of Dec 2026, small-molecule Kv7 openers hit a surface-channel ceiling driven by ER retention and Trp236 loss, and Lead Window #5 needs head-to-head wet-lab potency.",
                "metrics": [
                    ["Clinical KCNQ2 ASOs", "0 clinical ASO trials (as of Dec 2026)"],
                    ["Lead Maturity", "Window #5: 0 cellular potency tested yet"],
                    ["WT-ISE / Off-Target", "Window #5 -0.35% · Window #4 -0.18% (ASO 9 -4.31%)"],
                    ["Opener Ceiling", "4/4 clinical openers lack peer-reviewed W236L"],
                ],
                "bullets": [
                    ("Small-Molecule Kv7 Openers Face a Surface Ceiling", "Ezogabine (NCT02450552; PMID:33226425) demonstrated human Kv7 excitability engagement, supported by sponsor-disclosed QRL-101 Phase 1b data (NCT06714396; CT.gov unposted as of Dec 2026). CB03-154 (NCT07082192) completed N=255 enrollment for Q3 2027 topline, but ER retention and Trp236 loss cap fixed-Gmax conductance and 4/4 openers lack peer-reviewed W236L mutagenesis."),
                    ("Lead Window #5 vs. Published Benchmarks", "Windows #1-#3 fail off-target or WT enhancer screens, Joseph ASO 2 (smKCNQ2) fails on 65 pre-mRNA 0-mm hits, and ASO 9 carries a -4.31% WT ISE hazard. Pass-Clean Window #5 (-0.35%, CLIP-free) and 18-nt ASO 13 trim Window #4 (-0.18%) advance as clean anchors. Both require head-to-head cellular testing against intact ASO 13 (-57.8% skip) and shifted 16-mer ASO 9 (-1.50% WT safe)."),
                    ("Preclinical Patent Landscape", "Zero clinical ASOs target KCNQ2 as of Dec 2026, though preclinical patent walks cover parts of the locus (QurAlis WO2023102548A1 overlaps excluded Window #1 and Window #3; Northwestern/UMass WO2024206195A1)."),
                ],
                "tables": [
                    {
                        "caption": "KCNQ2 Small-Molecule Opener & Preclinical Oligo Landscape (as of Dec 2026)",
                        "cols": ["Asset / Patent", "Sponsor / Source", "Modality", "Stage / Registry", "Key Differentiation / Caveat"],
                        "rows": [
                            ["Ezogabine", "Academic (MGH)", "Oral Kv7 opener", "Ph2 Complete (NCT02450552, N=65)", "SICI p=0.009, SDTC p<0.001 (PMID:33226425); withdrawn"],
                            ["QRL-101", "QurAlis", "Oral Kv7.2/7.3 opener", "Ph1b Complete (NCT06714396, N=12)", "Sponsor mNETT+ / 0 SAEs; CT.gov unposted as of Dec 2026; no Ph2 yet"],
                            ["CB03-154", "Shanghai Zhimeng Biopharma", "Oral Kv7 opener", "Ph2/3 (NCT07082192, N=255)", "Sponsor Oct 2026 enrollment complete; projected Q3 2027 topline"],
                            ["XEN1101 / BHV-7000", "Xenon / Biohaven", "Oral Kv7 openers", "Epilepsy / MDD (0 ALS trials)", "PMID:39853501 / PMID:42396991; BHV-7000 not in ALS"],
                            ["WO2023102548A1", "QurAlis", "Preclinical ASO patent", "Preclinical (iMN Tables 7-9)", "SEQ ID 758/759 & 465/460 overlap excluded Window #3 and Window #1"],
                            ["WO2024206195A1 / Joseph", "Northwestern / UMass", "Preclinical smASO", "PMID:41174170 (PMC12672377)", "ASO 2 fails 65 0-mm hits; ASO 9 -4.31% WT ISE; ASO 13 active"],
                        ],
                    }
                ],
                "audit_notes": [
                    ("Concatemer Opener Biophysics & Fixed-Gmax Ceilings", "Yau et al. 2018 (PMID:30166314) showed KCNQ3* A315T WFFF 1-of-4 Trp shifts reach -48.5 mV (82.2% of WWWW -59.0 mV), Wang et al. 2018 (PMID:30166313) required 4/4 VSD subunits for ICA-069673, and Kim et al. 2015 (PMID:26333338) measured ~-40 mV KCNQ2/3 heteromer shifts. Retigabine-pocket openers depend on Exon-5 Trp236 (PDB 7CR2, 22SA, 22SB). In fixed-Gmax Boltzmann modeling, resting Po(-60 mV) rises 3.73x (-15 mV) to 9.23x (-40 mV) at Joseph 1:1 surface density (0.56). That restores resting M-current yet hits threshold (-45 mV: 1.54x) and depolarized (-20 mV: 0.62x) fixed-Gmax ceilings plus 1.79-2.67x WT clamped resting conductance. Off-target conductance is attenuated on KCNQ5/3-rich M1 PV interneurons (Takeuchi M1) and Bladder KCNQ4 (14.694 TPM) under KCNQ2/3-preferring scaffolds. Clinical openers rely on Kv7.3/Kv7.5 heteromer sparing; QRL-101 healthy-volunteer crossover NCT06681441 and FIH PK NCT05667779 precede NCT06714396 (Dec 2025)."),
                    ("All-17 Joseph Review, Window Coordinates & BIIB078 Monitoring", "Windows #1-#3 fail PPA2 0-mm + 3/3 WT ISE (Win #3), 14 PC 18-mer genes (Win #1), and PTCH1 (Win #2). Shifted 16-mer ASO 9 at chr20:63442383-63442398(-) resolves ASO 9's Exon-5 +6..+15 bp -4.31% WT ISE hazard (-1.50% WT safe, 5/5 ISS-concordant), while intact ASO 13 (-57.8% skip) warns on deep-intronic non-gapmer hits only (-0.18% WT-neutral). Backup Window #4 sits at chr20:63442120-63442137(-) (18-nt ASO 13 trim, Tm=58.99C) and Pass-Clean anchor Window #5 sits at chr20:63442048-63442065(-) (341 bp downstream of Exon-5 5'SS, hnRNP A1/A2 ISS, CLIP-free, 0 bp null-ASO overlap). In Joseph 2025 Supp Table 4 (PMC12672377), main-table chr20:63442265..63442532 oligos are RIP-qPCR/CRISPR primers, not ASOs. Postmortem BIIB078 DNA-gapmer spinal proteomics (PXD055796, PMID:40865525, n=34) showed 0/9,073 BH-FDR<0.05 with nominal RNASET2 (+0.5082, HC3 p=0.0567) and DNASE2 (+0.3891) shifts as an exploratory safety monitor."),
                    ("Perturbation Excitability Polarity & Four-Subunit VSD Cooperativity", "Guo et al. 2026 (PMID:42234776) reported that total KCNQ2 shRNA knockdown reduces MEA firing in NGN2 cortical iNeurons, contrasting with Joseph 2025 dominant-negative KCNQ2-DeltaE5 hyperexcitability across both cortical and spinal iPSC neurons (PMID:41174170). Separately, Wang et al. 2018 (PMID:30166313) proved voltage-sensor opener ICA-069673 requires all 4 drug-sensitive KCNQ2 subunits for maximal activation, whereas companion Yau et al. 2018 (PMID:30166314) showed 1-of-4 Trp gating for retigabine on KCNQ3* (KCNQ2 Exon-5 Trp236 pore site in PDB 7CR2)."),
                    ("Heteromer Pore Denominators, Selectivity Discipline & Oral U1 Splice-Glue Ceiling", "Direct PDB 7CR2 parsing (3.2 \u00c5, retigabine homotetramer) verifies 11 contacts including cross-subunit chain B Ile300 (90.9% KCNQ4 identity) versus XEN1101 3:1 heteromer 22BF (2.5 \u00c5; 9 KCNQ2 plus 4 KCNQ3 contacts) and the orthogonal 7CR1 VSD escape pocket. This bars blanket KCNQ2/KCNQ4 exclusions and aligns with equilibrium Kd+Ki selectivity benchmarking (such as VCP CB-5083 PMID:30591537 vs PDE6 PMID:33931547). For oral splicing modulators, first-generation U1 snRNP nGA/GU glues (risdiplam 8R62, branaplam 8R63 PMID:38554107; Evrysdi plasma Cavg,u=23.63 nM) hit 0/8 flagship ALS loci and 0/78 Brown 2022 novel exon-skipping MANE exons. Because Lenkeit 2026 (PMID:42401536) shows reprogramming exon-end specificity required manipulating U1 snRNA, intrathecal steric SSO delivery remains the primary validated path over first-generation oral U1 glues for KCNQ2 Exon 5."),
                ],
            },
            {
                "key": "patient",
                "num": "05",
                "pillar": "Right Patient",
                "title": "Excitability Enrichment & Combination Positioning",
                "status": "Partial · Single-Agent Gate First",
                "tone": "partial",
                "bluf": "This trial strategy enriches sporadic ALS patients by baseline cortical hyperexcitability (TT-SICI <=5.5% RMT) and anchors factorial 2-plex (KCNQ2 + STMN2) versus 3-plex (+UNC13A) dosing at <=3 mg/strand.",
                "metrics": [
                    ["Physiological Screen", "Cortical TT-SICI <=5.5% RMT (1-7 ms ISI)"],
                    ["Peripheral Fallback", "Median-nerve SDTC (APB CMAP >=1.0 mV)"],
                    ["Combination Design", "2-plex (KCNQ2+STMN2) vs 3-plex (+UNC13A)"],
                    ["Dose Target", "EC80 <=3 mg/strand (6-9 mg Q8W-Q12W)"],
                ],
                "bullets": [
                    ("Physiological Hyperexcitability Stratification", "Cortical threshold-tracking TMS SICI (<=5.5% RMT; PMID:42592079) with median-nerve axonal SDTC fallback provides a non-invasive, same-day functional biomarker directly tied to Kv7.2/7.3 restoration and calibrated to ezogabine Phase 2 (PMID:33226425)."),
                    ("Factorial Multiplex Co-Administration", "After standalone ICH M3(R2) GLP intrathecal toxicology, Phase 2 tests factorial 2-plex (KCNQ2 + STMN2) versus 3-plex (+UNC13A) across UNC13A rs12973192/rs12608932 genotypes. Dosing uses a hypothetical 6-9 mg total Q8W-Q12W mass ceiling informed by sponsor-disclosed ANQUR interim 3 mg versus 10 mg pNfH dissociation (unposted as of Dec 2026)."),
                ],
                "audit_notes": [
                    ("Clinical Mass Precedent Citations", "Single-agent intrathecal benchmarks (nusinersen 12-50 mg, PMID:41634391; tofersen 100 mg, PMID:36129998) and shared divalent-cation and BA4-distribution stoichiometry are detailed in the Shared Platform Priors drawer below; unvalidated 24-48 mg 3-plex loads remain a radiculotoxicity hazard."),
                    ("Two-Axis IT PS-ASO CSF Sentinel & >=18-36-Month Neurophysiology Horizon", "Across N=34 non-overlapping adult SMA patients on 12 mg steric 2'-MOE nusinersen (Heidelberg Cebulla 2025 PMID:40085221 n=24, dropping to n=11 at 42 mo; Milan Faravelli 2023 PMID:37543540 n=10; Kessler 2020 PMID:31903607 Heidelberg overlap separated), Axis A non-blood CSF macrophage remodeling replicates VALOR tofersen (PMID:41850233). Essen Lu 2024 Cohort 2 (PMID:38750052, n=10) remained unaltered at 6 months, while pediatric ENDEAR (NCT02193074, stopped early for efficacy) and CHERISH (NCT02292537) anchor steric-SSO clinical benefit. Axis A is therefore not a steric-SSO kill-switch, whereas Axis B selective VALOR IGHM (11.66x, t_pred=+4.136, leverage 0.7215, p=1.45e-4) and JCHAIN (3.28x) track 3-year VALOR+OLE safety (Miller 2026 PMID:41661214, NCT03070119: 83/104 WBC>10, 60/68 baseline-normal high protein shift, 28/104 protein-increased TEAE, 9/104 serious neuro AEs). Because chemistry is confounded with 8.3x mass dose (100 vs 12 mg) and disease, Phase 1b requires prospective CSF IGHM/JCHAIN/WBC/protein monitoring, while post-arrest human MUNIX/MUNE kinetics (Ebersbach 2023 PMID:36894607; Wolff 2026 PMID:42235092; Vermeer 2026 PMID:42534524) calibrate pivotal horizons to >=18-36 months."),
                ],
                "platform_priors": "it_moe_multiplex",
            },
        ],
    },
    "S07": {
        "subtitle": "Biomarker-Gated Low-Dose Subcutaneous Aldesleukin (IL-2) in Calibrated Low/Moderate CSF pNfH ALS",
        "ident": [
            ("Drug / ChEMBL", "Aldesleukin (CHEMBL1201438)"), ("Receptor", "IL2RA/B/G (ENSG00000134460)"),
            ("Phase 2b RCT", "MIROCALS NCT03039673 (N=220)"), ("Lancet 2025", "PMID:40354799 (BioVendor ELISA)"),
            ("Candidate Enrichment Stratum", "BioVendor <=3,700 pg/mL (n=173/220)"), ("IDG TDL · Modality", "Tclin · Low-Dose SC Biologic"),
        ],
        "grades": [
            ("Human Phase 2b RCT", "MIROCALS unadjusted ITT HR=0.81 (p=0.33 NS); reference-conditional interaction Cox HR=0.32 (p=0.0070, interaction p=0.0011); <=3,700 pg/mL HR=0.57 (p=0.037)"),
            ("TRICALS & Immunoassays", "Al Khleifat 2026 PMID:42836993 (r²=12.7%, delta-chi-square 14.24 vs 4.76); NfL–pNfH rho=0.64–0.71"),
            ("Event-Driven Sizing Prior", "[MODEL_PRIOR] Schoenfeld 247 deaths at true HR=0.70 (80% power, HR_crit=0.779; N~650–750 over 36–42 months)"),
        ],
        "verdict_box": {
            "exec_bluf": "Low-dose subcutaneous aldesleukin selectively expands FOXP3+ Tregs and missed unadjusted survival in Phase 2b MIROCALS (HR=0.81, p=0.33), yet showed significant survival separation in CSF pNfH <=3,700 pg/mL (HR=0.57, p=0.037; interaction p=0.0011). Advancement strictly requires pre-Phase-3 CLSI EP09c bridging across 1.8x-4.5x commercial pNfH calibrator offsets before an event-driven survival RCT.",
            "pass_short": [
                ("CLSI EP09c Analytical Bridging", "Complete Passing-Bablok bridging across N>=40 paired ALS CSFs from BioVendor ELISA to automated CLIA immunoassays (CV <10% at the <=3,700 pg/mL cutoff; resolving 1.8x-4.5x scale offsets) before enrolling Phase 3."),
                ("Event-Driven Biomarker-Gated Phase 3", "Run a randomized survival trial in calibrated CSF pNfH <=3,700 pg/mL sized for 247 fixed deaths (or 150 interim / 249 final; N~650-750 over 36-42 mo) requiring two-sided p<0.05 overall-survival superiority and sustained Treg TSDR stability."),
            ],
            "kill_short": [
                ("Phase 3 Survival Futility", "Null overall survival in a prospectively calibrated low/moderate CSF pNfH (<=3,700 pg/mL) Phase 3 cohort."),
                ("Analytical Bridging Failure", "Failure of CLSI EP09c BioVendor-to-CLIA CSF pNfH analytical calibration across clinical laboratories."),
                ("Treg Exhaustion or Cellular Sink", "Collapse of ex vivo Treg suppressive durability via FOXP3 TSDR methylation or CD56bright NK cellular sink expansion."),
            ],
            "pass_gate": (
                "- Pre-Phase-3 CLSI EP09c Analytical Bridging: Complete Passing-Bablok bridging across N>=40 paired ALS CSFs spanning the measuring interval from MIROCALS BioVendor ELISA CSF pNfH to automated CLIA immunoassays (Ella/Euroimmun/Simoa/MSD; CV <10% at the bridged cutoff, resolving ~1.8x–4.5x inter-platform calibrator offsets, PMID:31251725, PMID:29054919). The MIROCALS <=3,700 pg/mL cutoff (~79th percentile; n=173/220 randomized, or 78.6% post-run-in LP and 173/304 = 56.9% of all 304 screened) was described via the Lancet supplement (pp. 13, 23) visual baseline distribution splitting alongside 2024 patent WO2024121173A1 iterative survival cutoff exploration. Require paired immunoassay validation before substituting blood NfL or pNfH for CSF pNfH.\n"
                "- Event-Driven Biomarker-Gated Phase 3 Survival RCT: Conduct a randomized Phase 3 trial in calibrated CSF pNfH <=3,700 pg/mL sized for 247 fixed-design deaths [MODEL_PRIOR]. Two-look O'Brien-Fleming group-sequential sizing requires 150 interim and 249 final deaths for 80.01% power at true HR=0.70 (38/40 bridging agreement gives an 83.08% lower 95% confidence bound; N~650–750 across 36–42 months variable follow-up or N~850–1,050 at 24 months, <5% censoring). Winner's-curse shrinkage cuts final power to 61.75% at HR=0.75 and 41.73% at HR=0.80, while the baseline CSF pNfH >3,700 pg/mL stratum (HR=1.37) remains an open mechanistic risk. PMID:40354799 and PMID:42836993 analyze the same N=220 cohort, and any exploratory intrathecal antiviral antibody-index readouts (Reiber CMV antibody index, AI_CMV) require polyspecific measles-rubella-zoster (MRZ) negative controls to exclude nonspecific intrathecal B-cell activation. Passing requires two-sided p<0.05 overall-survival superiority (critical boundary HR_crit <= 0.779 at 247 deaths; 50% probability of a point estimate <=0.70 at true HR=0.70) alongside sustained Treg TSDR stability."
            ),
            "kill_gate": (
                "- Phase 3 Survival Futility: Null overall survival in a prospectively calibrated low/moderate CSF pNfH (<=3,700 pg/mL) Phase 3 cohort.\n"
                "- Analytical Bridging Failure: Failure of CLSI EP09c BioVendor-to-CLIA CSF pNfH analytical bridging.\n"
                "- Treg Exhaustion or Cellular Sink: Collapse of ex vivo Treg suppressive durability via FOXP3 TSDR methylation or CD56bright NK cellular sink expansion."
            ),
        },
        "related": ["C007", "C019", "C018"],
        "causal": {
            "callout_kind": "HAZARD",
            "nodes": [
                ("Calibrated Baseline CSF pNfH", "MIROCALS BioVendor ELISA (Lancet supplement split; cf. WO2024121173A1): 750–3,700 (n=154) + <750 LLOQ (n=19, 0 deaths) = 173/220"),
                ("Low-Dose SC IL-2 (2 MIU x5d q4w)", "Selectively engages 10 pM trimeric CD25/CD122/CD132 on FOXP3+ Tregs"),
                ("Durable Trough Treg & CCL2 PD", "Day-112 trough Treg expansion (p<0.0001) & plasma CCL2 drop (p<0.05; Days 8/120 p<0.0001) [MEASURED]"),
                ("Biomarker-Gated Survival Signal", "Biomarker-dependent survival benefit restricted to <=3,700 pg/mL CSF pNfH (interaction p=0.0011; unadjusted ITT p=0.33 NS)"),
            ],
            "trap_title": "BIOANALYTICAL CAUTION: ~1.8x–4.5x pNfH Calibrator Offsets, TRICALS r²=12.7% & MS vs. Immunoassay",
            "trap_short": "Clinical TRICALS explains only 12.7% of CSF pNfH variance (PMID:42836993), while commercial pNfH immunoassays differ 1.8x-4.5x in pg/mL scale (PMID:31251725; PMID:29054919). Tryptic CSF MS (r=0.278) also misses KSP phosphorylation unlike clinical immunoassays (rho=0.64-0.71).",
            "trap_desc": "Al Khleifat et al. 2026 (PMID:42836993, MIROCALS N=220) showed that TRICALS shares only r²=12.7% variance with CSF pNfH, with smaller treatment-interaction fit (nested pNfH-by-treatment delta-chi-square=14.24 vs. TRICALS-by-treatment 4.76). Commercial pNfH immunoassays differ ~1.8x–4.5x in pg/mL scale (PMID:31251725; PMID:29054919), and tryptic CSF MS NEFL–NEFH correlation (r=0.278) reflects KSP phosphorylation rather than clinical immunoassay concordance (rho=0.64–0.71, PMID:38683209; blood NfL outperforms blood pNfH on slope, PMID:32385188).",
        },
        "ev_matrix": {
            "tracks": [
                {"kind": "hr", "tone": "null_or_diluted", "lbl": "MIROCALS Primary Unadjusted ITT (N=220, NCT03039673)", "val": 0.81, "ci": [0.54, 1.22], "stat": "HR = 0.81 (null)", "p": "p=0.33 NS", "tag": "MEASURED"},
                {"kind": "hr", "tone": "clinical_benefit", "lbl": "MIROCALS BioVendor pNfH 750–3,700 (n=154, NCT03039673)", "val": 0.52, "ci": [0.30, 0.89], "stat": "HR = 0.52 (-48%)", "p": "p=0.016", "tag": "MEASURED"},
                {"kind": "hr", "tone": "clinical_benefit", "lbl": "MIROCALS Pooled <=3,700 pg/mL (n=173, 57/90 deaths)", "val": 0.57, "ci": [0.33, 0.97], "stat": "HR = 0.57 (-43%)", "p": "p=0.037", "tag": "MEASURED"},
                {"kind": "hr", "tone": "clinical_benefit", "lbl": "MIROCALS Ref-Conditional Interaction Cox (N=220, PMID:40354799)", "val": 0.32, "ci": [0.14, 0.73], "stat": "HR = 0.32 (model @ pNfH=0; int. p=0.0011)", "p": "p=0.0070", "tag": "MODEL_PRIOR"},
                {"kind": "hr", "tone": "null_or_diluted", "lbl": "MIROCALS High pNfH >3,700 pg/mL (n=47, 33/90 deaths)", "val": 1.37, "ci": [0.68, 2.75], "stat": "HR = 1.37 (unproven)", "p": "p=0.38 NS", "tag": "MEASURED"},
                {"kind": "log2fc", "tone": "disease_loss", "lbl": "Spillman C9-FTD Synaptosome NEFH (n=20, PXD083082)", "val": -0.895, "stat": "-0.895 log2FC", "p": "p=0.0111", "tag": "MEASURED"},
            ],
            "callouts": [
                {"lbl": "Trautwig tryptic CSF MS NEFL–NEFH (vs immunoassay rho=0.64–0.71)", "stat": "MS r=0.278 (n=77)", "p": "p=0.0144", "tag": "MEASURED"},
                {"lbl": "Phase 3 Schoenfeld @ HR=0.70 (CLSI EP09c bridged)", "stat": "247 deaths (N~650–750)", "p": "80% power", "tag": "MODEL_PRIOR"},
            ],
        },
        "sig_fig": {
            "kind": "il2_strat",
            "title": "MIROCALS 21-Month Survival by BioVendor CSF pNfH Stratum & Tryptic CSF MS NEFH/NEFL Comparison",
            "caption": "Left: Published Lancet 2025 (Bensimon et al., PMID:40354799) BioVendor ELISA results (primary unadjusted ITT HR=0.81 NS; 750–3,700 pg/mL n=154 HR=0.52; pooled <=3,700 n=173 HR=0.57; <750 LLOQ n=19 had 0 deaths; >3,700 n=47 with 33/90 deaths HR=1.37 NS). Right: Trautwig 2025 tryptic CSF MS total NEFH vs. NEFL (n=77 DIA; n=51 overlapping Emory TMT; vs. clinical immunoassay rho=0.64–0.71, PMID:38683209).",
        },
        "safety": [
            ("Low-Dose vs Oncology Exposure & IL2RB PheWAS", "GATE", "2 MIU SC sits >20x below oncology mass (~200x below IV peak linked to FAERS capillary-leak ROR=360.251; PMID:11828828). Open Targets v4 PheWAS flags 6 thyroid/allergic/dermatitis IL2RB risk chains (H4=0.873-0.987; PMID:39657122) requiring routine autoimmune monitoring."),
            ("Treg TSDR & Cellular Sink Durability", "GATE", "Tracks ex vivo Treg suppression, FOXP3 TSDR demethylation (PMID:17694575), CD56bright NK/eosinophil sink & serum sCD25 (PMID:32651161; PMID:22343569)"),
            ("High-pNfH Stratum Uncertainty Gate", "MITIGATED", "Prospective gating on calibrated CSF pNfH <=3,700 pg/mL avoids unproven >3,700 pg/mL stratum (n=47, HR=1.37, 95% CI 0.68–2.75)"),
            ("CLSI EP09c BioVendor-to-CLIA Bridging", "GATE", "Pre-Phase-3 CLSI EP09c (N>=40 paired ALS CSFs) Passing-Bablok pNfH bridging & paired immunoassay validation"),
            ("JAK1 Antagonism Co-Dosing Check", "MITIGATED", "Never co-dose simultaneously with JAK1/3 inhibitors (CHEMBL2105759 blocks IL-2Rbeta/JAK1)"),
        ],
        "safety_meta": {
            "status": "Partial · Monitoring & Bridging",
            "tone": "gate",
            "bluf": "Subcutaneous 2 MIU dosing avoids oncology capillary-leak toxicity (>20x lower mass), shifting clinical safety focus to prospective <=3,700 pg/mL CSF pNfH gating, IL2RB autoimmune/thyroid surveillance, Treg durability, and strict exclusion of simultaneous JAK1 blockade.",
            "audit_notes": [
                ("Full Open Targets v4 IL2RB PheWAS & Oncology Exposure Margin", "2 MIU SC is >20x below oncology single-bolus mass (OpenFDA FAERS capillary-leak ROR=360.251 reflects ~200x higher peak IV oncology systemic exposure, PMID:11828828). Open Targets v4 PheWAS (PMID:39657122) resolves 6 harmonized IL2RB allergic/thyroid/dermatitis risk chains where higher genetically predicted IL2RB expression increases risk (+eQTL/+risk, aligned with IL-2R agonism: dermatitis H4=0.987, hypothyroidism 0.968, rhinosinusitis/nasal polyps 0.873-0.890, respiratory 0.902; asthma sQTL-unresolved; low-dose SC Treg IL2RA/B/G vs IL-15R pleiotropy noted)."),
            ],
        },
        "struct_note": "Recombinant human IL-2 biologic (CHEMBL1201438, UniProt P60568) engaging trimeric IL-2R (CD25/CD122/CD132); pairs mechanistically with C007 (preserving neurovascular IL-33-to-ST2L+ Treg homeostasis).",
        "sections": [
            {
                "key": "target",
                "num": "01",
                "pillar": "Right Target",
                "title": "Human Phase 2b RCT & Modality-Scoped NfL Benchmark",
                "status": "Partial · Biomarker-Gated Signal",
                "tone": "partial",
                "bluf": "MIROCALS (N=220) missed primary unadjusted survival (HR=0.81, p=0.33), but demonstrated durable Treg expansion and significant biomarker-gated survival separation in baseline CSF pNfH <=3,700 pg/mL (HR=0.57, p=0.037; interaction p=0.0011).",
                "metrics": [
                    ["Primary Unadjusted ITT", "HR=0.81 (95% CI 0.54-1.22, p=0.33 NS)"],
                    ["Interaction Cox Model", "HR=0.32 (p=0.0070; interaction p=0.0011)"],
                    ["Calibrated <=3,700 Stratum", "HR=0.57 (p=0.037; 750-3,700 HR=0.52)"],
                    ["High >3,700 Stratum", "HR=1.37 (p=0.38 NS; open risk)"],
                ],
                "bullets": [
                    ("Durable Treg Target Engagement vs. Unadjusted ITT", "In Phase 2b MIROCALS (NCT03039673, N=220 of 304 screened, 90 deaths; PMID:40354799), low-dose subcutaneous aldesleukin (CHEMBL1201438) expanded CD4+FOXP3+ Tregs (Day-112 trough p<0.0001) and lowered plasma CCL2. Primary unadjusted log-rank survival missed significance (HR=0.81, p=0.33)."),
                    ("Biomarker-Gated Survival & Functional Separation", "SAP covariate-adjusted Cox modeling showed a strong CSF pNfH-by-treatment interaction (p=0.0011; reference-conditional HR=0.32, p=0.0070). Survival separated in 750-3,700 pg/mL (HR=0.52, p=0.016) and pooled <=3,700 pg/mL (HR=0.57, p=0.037; ALSFRS-R win ratio 1.55, p=0.021)."),
                    ("Modality-Scoped Neurofilament Kinetics", "Early neurofilament collapse is not a universal prerequisite for survival benefit. Unlike SOD1-lowering tofersen (VALOR plasma NfL GMR=0.33), low-dose IL-2 separated survival without an early CSF pNfH drop, whereas HEALEY eIF2B activators fosigotifator and DNL343 failed to slow clinical progression despite CNS target engagement."),
                ],
                "audit_notes": [
                    ("MIROCALS Stratum Funnels & Exploratory Cutoff Provenance", "Pooled <=3,700 pg/mL captures n=173/220 randomized (78.6% post-LP; 56.9% of 304 screened; 57/90 deaths): <750 pg/mL LLOQ (n=19) had 0 deaths and 750-3,700 pg/mL (n=154) had 57 deaths. High >3,700 pg/mL (n=47, 33/90 deaths) showed HR=1.37 (95% CI 0.68-2.75, p=0.38; ALSFRS-R win ratio 0.72, p=0.35; overall slope interaction F=3.95, df=1 and 216, p=0.048). Plasma CCL2 fell at Day-112 trough (p<0.05) and Days 8/120 peak (p<0.0001; CSF CCL2/pNfH flat at Day 112). Reference HR=0.32 carries 95% CI 0.14-0.73 (Table 2 p=0.0009; continuous interaction HR=1.0003/pg/mL). Cutoffs trace to the Lancet supplement visual baseline split (pp. 13, 23) alongside WO2024121173A1 iterative survival cutoff exploration."),
                    ("Tofersen & HEALEY eIF2B Comparator Breakdown", "VALOR tofersen (NCT02623699) lowered plasma NfL to GMR=0.33. Fosigotifator (NCT05740813, PMID:43071379) gave 120 mg DRR=1.06 (NfL ratio 1.092, p=0.0253; regimen-only +11.29%, p=0.01) and smaller n=78 240 mg DRR=0.96 (NfL ratio 1.073, p=0.1364; overlapping 95% CIs). DNL343 (NCT05842941, PMID:42771346) gave published DRR=1.04 (CT.gov 1.05) and independent regimen-only NfL +0.058 (p=0.15 after removing 90.6% shared-placebo overlap)."),
                ],
            },
            {
                "key": "tissue",
                "num": "02",
                "pillar": "Right Tissue & Exposure",
                "title": "Bioanalytical pNfH Bridging, TRICALS & Immune Phenotyping",
                "status": "High Risk · Platform Offset Trap",
                "tone": "risk",
                "bluf": "Neither clinical TRICALS (r²=12.7%) nor unbridged pNfH/NfL assays can substitute directly for BioVendor CSF pNfH, because commercial immunoassays differ 1.8x-4.5x in scale and tryptic MS misses KSP-phosphorylated NEFH.",
                "metrics": [
                    ["TRICALS vs CSF pNfH", "r² = 12.7% (Δχ² 4.76 vs 14.24)"],
                    ["pNfH Platform Offset", "~1.8x-4.5x pg/mL across commercial kits"],
                    ["MS vs Immunoassay", "Tryptic MS r=0.278 vs clinical rho=0.64-0.71"],
                    ["PBMC IL2RA / IL2RB", "15.4x Treg IL2RA vs 10.3x CD56bright NK"],
                ],
                "bullets": [
                    ("TRICALS Cannot Replace CSF pNfH Stratification", "Inside MIROCALS (N=220), clinical TRICALS risk shares only r²=12.7% (r=0.357) variance with CSF pNfH and delivers weaker treatment-interaction fit (Δχ² 4.76 vs 14.24; PMID:42836993). Combining both yields reference HR=0.28 (p=0.002)."),
                    ("Commercial Calibrator Offsets & KSP-Phosphorylation Firewall", "Commercial pNfH immunoassays vary 1.8x-4.5x in pg/mL calibration (PMID:31251725; PMID:29054919), requiring prospective CLSI EP09c Passing-Bablok bridging (N>=40 CSFs). Bottom-up tryptic CSF MS shows weak NEFL-NEFH correlation (r=0.278; PMID:40375307) due to KSP phosphorylation, unlike clinical immunoassays (rho=0.64-0.71; PMID:38683209)."),
                    ("Peripheral Immune Phenotyping & Open >3,700 Mechanism", "ALS PBMC scRNA-seq (N=40; PMID:39731185) confirms 15.4x higher IL2RA on Tregs versus 10.3x higher IL2RB on CD56bright NK cells alongside elevated activated Teffs, while plasma sCD25 shows null survival hazard (PMID:42698373). Five candidate mechanisms for >3,700 pg/mL non-response (sCD25 sink, sST2 decoy, Treg/NK skew, CNS myeloid load, or axonal-velocity ceiling; detailed in audit notes) remain unproven."),
                ],
                "tables": [
                    {
                        "caption": "Biofluid, Proteomics & Peripheral Immune Concordance",
                        "cols": ["Study / Platform", "Analyte / System", "Key Quantitative Metric", "Translational Implication"],
                        "rows": [
                            ["Al Khleifat 2026 (PMC13642438)", "MIROCALS TRICALS vs pNfH", "r²=12.7%; Δχ² 4.76 vs 14.24", "Adding pNfH to TRICALS yields Δχ²=44.39"],
                            ["Trautwig 2025 (PMC12082929)", "Tryptic CSF DIA/TMT (n=77/51)", "NEFL-NEFH r=0.2779 (p=0.0144)", "KSP phosphorylation breaks tryptic MS correlation"],
                            ["Clinical Immunoassays", "Serum NfL vs CSF pNfH", "rho=0.64-0.71 (PMID:38683209)", "Serum NfL outperforms pNfH on slope (PMID:32385188)"],
                            ["Pan 2026 Olink (PMID:42698373)", "Plasma NEFL vs sCD25", "NEFL HR=1.71 · sCD25 HR=1.01 (p=0.88)", "sCD25 case-ctrl +0.40 NPX (FDR=0.016) but null OS"],
                            ["Itou 2024 PBMC (GSE244263)", "ALS PBMC scRNA-seq (N=40)", "15.4x Treg IL2RA vs 10.3x NK IL2RB", "40/40 donors (p=1.82e-12); within-Treg FOXP3 -0.375"],
                            ["Caggiano 2025 (GSE307705)", "Plasma cfDNA methylation", "0.0% FOXP3 TSDR (conserved non-coding sequence 2) coverage", "cfDNA cannot replace PBMC TSDR assay (PMID:41094691)"],
                        ],
                    }
                ],
                "audit_notes": [
                    ("Platform Bridging, TMT Normalization & CSF Myeloid Correlations", "De Schaepdryver et al. 2018 (PMID:29054919) measured paired ALS CSF-serum pNfH r=0.652; compare BioVendor ELISA (PMID:40354799) vs MSD ECLIA (PMID:42836993, J Neurol 273:643; combined 95% CI 0.12-0.63; TRICALS LRT p=0.029, Wald p=0.025). Post-hoc NX210c SEALS (NCT06365216) tested NfL <=95 pg/mL (p=0.062). Elecsys ECLIA vs Simoa shows 6.566x blood-NfL scaling (PMID:42698124) alongside Olink Target 96 EPIC plasma NfL (PMID:42825398). In Trautwig 2025 (PMID:40375307), TMT constant-sum normalization across 95 channels (CV=0.0000) leaves human albumin at 20.11-40.67% of reporter intensity; continuous NEFL tracks CHIT1 (rho=0.4933, HC3 p=0.00286, FDR=0.0134), CHI3L1 (rho=0.4566), and GPNMB (rho=0.372), mirrored in Vu 2023 PXD035026 (n=14: CHIT1 rho=0.8066, NPTX2 rho=-0.7231). However, tryptic NEFH-NEFL is weak (rho=0.2759, p=0.150), binary top-quartile NEFL contrasts are null for CHIT1 (p=0.140) and CHI3L1 (p=0.127), Pan ST9 CSF survival fails BH-FDR (GPNMB 0.201, CHI3L1 0.418), and Dergai SomaScan is flat. Separately, Humphrey spinal QTLs (PMID:36482247) identify a strong IL2RA Lumbar eQTL (p=1.27e-11), while Wingo European DLPFC tryptic cis-pQTLs (PMID:40921788) reach cis-Bonferroni on NEFL (1.12e-6) and NEFH (3.20e-6) without certifying living-CSF pNfH immunoassays clean pending direct CSF pQTL data."),
                    ("PBMC Sub-Strata & Five Unproven >3,700 pg/mL Hypotheses", "In Itou & Izumi 2024 (PMID:39731185, GSE244263), within-Treg FOXP3 drops (OLS beta=-0.375, p=0.030) while non-rapid progressors (n=23 vs 10 Ctrl) show higher strict-Treg % (p=0.024; overall ALS Treg% p=0.0191) alongside elevated activated CD25+FOXP3- Teff cells (p=0.00611). Rapid (n=7) vs non-rapid separation is null (strict-Treg p=0.131, 0/44 BH-FDR; confounded by age, sex, and FTD). Five candidate explanations for >3,700 pg/mL non-response (H1 sCD25 sink, H2 sST2, H3 Treg/NK/Teff skew, H4 CNS myeloid load, H5 axonal-velocity ceiling) remain unproven pending stratum-stratified on-treatment tables. In Dhawka 2025/2026 v2 peripheral blood CyTOF (DOI:10.1101/2025.08.26.672381, preprint; identical to Zenodo 21287609 with 8 numeric ID collisions and 0 new donors), 0/29 PBMC populations pass donor-level MWU BH-FDR < 0.05 (Treg BH-FDR q=0.554; fast-vs-non-fast minimum q=0.764; 200-permutation null AUC=0.493, 95th percentile 0.730). Meanwhile, blood-stage gelsolin in Strange 2026 (DOI:10.64898/2026.11.18.26368465, preprint) diverges from CSF (NEALS longitudinal CSF n=14 / 52 visits, permutation p=0.348; unpooled Dellar Oxford CSF +0.115, p=0.0175)."),
                ],
            },
            {
                "key": "modality",
                "num": "04",
                "pillar": "Right Modality & Exposure",
                "title": "Low-Dose SC IL-2 Pharmacology & Treg Clinical Landscape",
                "status": "Partial · Active Treg Competition",
                "tone": "partial",
                "bluf": "At 2 MIU subcutaneously for 5 days every 4 weeks (>20x below oncology mass), aldesleukin selectively saturates trimeric Treg IL-2R, facing active Phase 2/3 COYA 302 competition as of Dec 2026.",
                "metrics": [
                    ["Clinical Regimen", "2 MIU SC x5d q4w (Kd ~10 pM Treg IL-2R)"],
                    ["Oncology Exposure Gap", ">20x lower mass (~200x below IV peak)"],
                    ["Lead Clinical Rival", "COYA 302 Ph2/3 (N=137, projected Q2 2027)"],
                    ["IL2RB Genetic Signal", "Thyroid/allergic PheWAS (H4=0.87–0.99)"],
                ],
                "bullets": [
                    ("Selective Low-Dose Receptor Saturation", "Intermittent subcutaneous 2 MIU dosing saturates trimeric CD25/CD122/CD132 (Kd ~10 pM) across the 23-day cycle while staying ~200x below IV oncology peak exposure linked to capillary-leak syndrome (PMID:11828828). See 03 Right Safety for Open Targets v4 IL2RB thyroid/allergic PheWAS surveillance (PMID:39657122)."),
                    ("Patented Stratification & Dual-Biologic COYA 302 Competition", "AP-HP/Sorbonne patents licensed to ILTOO Pharma (ILT-101; no Phase 3 registered as of Dec 2026) cover low-dose IL-2 plus neurofilament/CCL2 gating. As of Dec 2026, Coya's Phase 2/3 ALSTARS (NCT07161999, N=137 actual; projected Q2 2027 topline) pairs 1 MIU rhIL-2 with CTLA4-Ig without CSF pNfH exclusion or an IL-2-only arm."),
                    ("Adjacent Treg & Opposite-Polarity Immune Comparators", "Autologous/cord-blood Treg cell therapies (RAPA-501, CK0803) and underpowered oral rapamycin (RAP-ALS; P-gp MW 914 ceiling) explore overlapping pathways. Orthogonal comparators span four distinct mechanisms: opposite-polarity non-depleting 4-class/5-drug anti-CD25 basiliximab (NCT01884571), Fc-silenced non-depleting anti-CD40LG tegoprubart (NCT04322149; 0 CSF sampling), B-cell-depleting rituximab (DRKS00030948), and lymphoid-sequestering fingolimod (NCT01786174)."),
                ],
                "tables": [
                    {
                        "caption": "ALS Treg & Immune Modulator Clinical / Patent Landscape (as of Dec 2026)",
                        "cols": ["Program / Patent", "Sponsor / Mechanism", "Stage / Registry", "Key Differentiation / Caveat"],
                        "rows": [
                            ["ILT-101 (MIROCALS IP)", "AP-HP / ILTOO · Low-dose SC IL-2", "WO2021176044A1 · WO2024121173A1", "Covers IL-2 + NfH/CCL2 gating; no Ph3/EMA filing as of Dec 2026"],
                            ["COYA 302 (ALSTARS)", "Coya · 1 MIU rhIL-2 + 125 mg CTLA4-Ig", "Ph2/3 Active as of Dec 2026 (NCT07161999, N=137; US12312389B2)", "Serum NfL tiers on 24-wk ALSFRS-R (projected Q2 2027); 0 IL-2-only arm"],
                            ["RAPA-501 / CK0803", "Rapa / Cellenkos · Treg cell therapies", "NCT04220190 · REGALS NCT05695521 · NCT04055623", "Ex vivo / cord-blood Treg infusion programs"],
                            ["RAP-ALS (Sirolimus)", "Academic · Oral mTOR inhibitor", "Ph2 Complete (NCT03359538, N=63; PMID:37591957)", "Underpowered Treg RR=2.36 p=0.24; MW 914 P-gp ceiling"],
                            ["Basiliximab Regimen", "Academic · Opposite-polarity anti-CD25 + Steroids/Tac/MMF", "Ph2 Complete (NCT01884571, N=31; PMID:29308669)", "4-class/5-drug non-depleting suppression (incl. Day-1 IV methylprednisolone); 0/31 responders (p=0.200)"],
                            ["Tegoprubart (AT-1501)", "Eledon · Fc-silenced non-depleting anti-CD40LG", "Ph2a Complete (NCT04322149, N=54; PMID:39480764)", "Blood CD40L/CXCL13 PD only (0 CSF/BBB sampling); Phase 3 nrSPMS rival NCT06141486"],
                            ["Rituximab (ABCD-Trial)", "DZNE · Anti-CD20 B-cell depletion", "Ph2 Recruiting as of Dec 2026 (DRKS00030948 · EUCT:2022-502743-35-00)", "True B-cell depletion comparator (PMID:42902402)"],
                            ["Fingolimod (FTY720)", "MGH · S1PR1/5 lymphoid sequestration", "Ph2a Complete (NCT01786174, N=30; PMID:28662296)", "4-wk safety (0 SAEs); PAXgene FOXP3/CD3E FC ratio=0.875; Weeks 0-4 MDE80=2.52 pts/4wk"],
                        ],
                    }
                ],
                "audit_notes": [
                    ("COYA 302 Regimens, RAP-ALS Confounding & Opposite-Polarity Citations", "COYA 302 ALSTARS (CT.gov planned N=120, sponsor SEC actual N=137) compares synchronous q14d Regimen 2 (PMID:38915796) vs staggered q28d Regimen 1 (<0.5% BBB entry; CD28 blockade PMID:30683697, PMID:36920087 vs IL-2 STAT5 rescue PMID:42086904). RAP-ALS C9 subgroup (De Nardi 2026, PMID:42760861, n=6) is confounded by baseline ALSFRS-R imbalance (41.0 vs 38.4). Orthogonal comparators separate opposite-polarity non-depleting 4-class/5-drug anti-CD25 basiliximab (NCT01884571, PMID:29308669) and B-cell-depleting rituximab (DRKS00030948, PMID:42902402) from Fc-silenced non-depleting anti-CD40LG tegoprubart (NCT04322149, PMID:39480764; 0 CSF/BBB sampling). Anti-CD40LG is tracked beside frexalimab nrSPMS (NCT06141486; RMS PMID:38354138), Hyper-IgM boundaries, and anti-CD40 Fab agonist cliffs (PDB 6PE8/6PE9, PMID:31382872). Lymphoid-sequestering fingolimod (4-week ALS Phase 2a NCT01786174, Berry 2017 PMID:28662296, N=30 randomized / 28 analyzed, PAXgene FOXP3/CD3E FC ratio=0.875, Weeks 0-4 MDE80=2.52 pts/4wk unproven) pairs with EXPAND SPMS (NCT01665144, Kappos 2018 PMID:29576505, erratum PMID:30496099, non-relapsing HR=0.87, T25W p=0.44), PDB 7EVY/7EW1 (PMID:34526663), and NYGC S1PR5 +MOG null. Bulk CNS CD247 colocalization is null (PP.H4=0.07755; peripheral Tregs untested)."),
                ],
            },
            {
                "key": "patient",
                "num": "05",
                "pillar": "Right Patient",
                "title": "Phase 3 Stratification, Sizing & Unbridged Cutoff Power Collapse",
                "status": "High Risk · Mandatory CLSI Bridging",
                "tone": "risk",
                "bluf": "An unbridged 1.8x-4.5x BioVendor-to-CLIA pNfH calibrator offset admits 74-99% of >3,700 pg/mL non-responders and collapses Phase 3 survival power from 80% down to 14-23%, making CLSI EP09c bridging non-negotiable before enrollment.",
                "metrics": [
                    ["Bridged Ph3 Sizing", "247 deaths / N~650-750 (36-42 mo, HR=0.70)"],
                    ["Winner's Curse HR=0.75", "380 deaths / N=1,086 (power drops to 61.8%)"],
                    ["Unbridged Cutoff Risk", "Power collapses 80% to 14-23% (high-pNfH HR=1.37)"],
                    ["Combination Guard", "Complements EALS-007; excludes JAK1 (EALS-019)"],
                ],
                "bullets": [
                    ("Calibrated Enrollment & Prespecified Sub-Strata", "Phase 3 enrolls riluzole-treated ALS patients gated by CLSI EP09c BioVendor-bridged CLIA CSF pNfH <=3,700 pg/mL (preserving <750 pg/mL LLOQ and 750-3,700 pg/mL strata alongside TRICALS adjustment while excluding >3,700 pg/mL)."),
                    ("Event-Driven Phase 3 Power & Winner's-Curse Sensitivity", "Calibrated <=3,700 pg/mL accrues deaths 2.13x more slowly than >3,700 pg/mL (33.0% vs 70.2% 21-month mortality). Reaching 247 Schoenfeld deaths for 80% power at HR=0.70 requires N~650-750 over 36-42 months, expanding to 380 deaths / N=1,086 under HR=0.75 [MODEL_PRIOR]."),
                    ("Unbridged Offset Power Collapse & Co-Dosing Rules", "Unbridged 1.8x-4.5x lower cutoffs admit 74-99% of high-pNfH patients and slash power from 80% to 43-50% (if high-pNfH HR=1.00) or 14-23% (if high-pNfH HR=1.37) [MODEL_PRIOR]. Mechanistically complements sST2 clearance (EALS-007) while strictly excluding simultaneous JAK1 inhibition (EALS-019)."),
                ],
                "audit_notes": [
                    ("Fixed-Follow-Up Sizing & Modeled Co-Pathology Event Inflation", "At HR=0.62, 80% power requires 138 deaths; at HR=0.70 with fixed 24-month follow-up (<5% censoring), sample size rises to N~850-1,050. Modeled mixture survival sensitivity across overlapping Nagoya, Bologna, and BioFINDER co-pathology cohorts (14% amyloid-beta PMID:42901819; 5.4% strong alpha-synuclein preprint PMID:42990486; assuming independent prevalence and non-response, while MIROCALS did not exclude co-pathology) bounds event inflation at +39.3% (14% Abeta non-responsive), +65.2% (combined 18.6% non-responsive), and +30.0% (partial-response HR=0.85)."),
                ],
            },
        ],
    },
}
