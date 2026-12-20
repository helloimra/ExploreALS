"""Curated structured triage_v2 specs — Wave 2B: 24 Tier 4 Parked Watchlist & Excluded (DROP) Dossiers."""
from __future__ import annotations

TRIAGE_V2_SPECS_B: dict[str, dict] = {
    "EALS-050": {
        "status": "Parked · Unproven High-Dose CNS",
        "tone": "gate",
        "hyp_short": "N-acetylcysteine (NAC) is a thiol glutathione precursor reaching micromolar human CSF concentrations at high oral doses (70 mg/kg BID), distinct from low-dose <=600 mg/day oral regimens.",
        "bluf": "Acetylcysteine missed 107-drug iPSC-MN screen FDR (+0.95 days, FDR=0.094) where extracellular media thiol buffering confounds monoculture survival, and NCT07414212 (recruiting as of Dec 2026) uses low-dose 600 mg/day oral NAC with EH301. Because Louwerse 1995 (N=110, HR=0.74) was underpowered and high-dose NAC reaches 9.26 uM human CSF, CNS glutathione rescue remains unproven.",
        "kpis": [
            ("iPSC-MN Screen (2.5 uM)", "+0.95d (FDR=0.094 NS; media caveat)"),
            ("1995 Subcutaneous RCT", "N=110 HR=0.74 (0.41-1.33, underpowered)"),
            ("High-Dose Human CSF", "9.26 uM at 70 mg/kg PO BID (Katz 2015)"),
            ("Active Combo Trial", "NCT07414212 (600 mg/d + EH301)"),
        ],
        "proves_bullets": [
            ("High-Dose Human CSF Penetration", "Katz 2015 (PMID:25765302) demonstrated that high-dose oral NAC (70 mg/kg BID) achieves 9.26 +/- 1.62 uM human CSF concentrations (p<0.001)."),
            ("Nominal Screen & Underpowered SC Signal", "NAC ranked #12/107 in Bye 2025 (+0.946d, nominal p=0.020), while subcutaneous 50 mg/kg/d NAC showed an underpowered limb-onset HR=0.50 (p=0.06; overall HR=0.74; PMID:7763202)."),
        ],
        "disproves_bullets": [
            ("Media Buffering, First-Pass Loss & Prodrug Hydrolase Bounds", "NAC misses screen FDR (0.094) where 2.5 uM thiol buffers media cystine/ROS, oral NAC undergoes 90-94% first-pass deacetylation, and NCT07414212 delivers 5.8x lower mass than 1995 SC dosing. Next-generation CNS cysteine prodrugs face oligodendrocyte-dominated spinal FAAH, liver-skewed human FAAH2 (PMID:17015445), extracellular ACHE L-cysteine excitotoxicity risk (PMID:2185543), and common FAAH rs324420 P129T variability (21.5% global AF; PMID:15254019; PMID:26036940)."),
            ("Ex Vivo CSF Redox Oxidation Confounding", "Reconstructed Sheffield CSF redox data (PMID:40624572) reveal baseline ex vivo oxidation (control GSSG/GSH 1.60) and single-donor outlier collapse (Cook's D 3.38-6.67), mandating bedside-NEM trapping."),
        ],
        "next_short": "Separate extracellular thiol buffering from neuronal GSH rescue in sALS iPSC-MNs (with GCLC-inhibition controls) and require bedside-NEM CSF free-NAC plus 7T/3T MRS GSH target engagement.",
    },
    "EALS-052": {
        "status": "Parked · Uncontrolled & Media Gap",
        "tone": "gate",
        "hyp_short": "Oral L-serine is an obligate SPT substrate proposed to suppress neurotoxic 1-deoxysphingolipids in sporadic ALS, requiring genetic screening to exclude ceramide-overproducing SPTLC1/SPTLC2 variants.",
        "bluf": "Adding 2.5 uM L-serine shifts 400 uM basal culture media by only 0.625% (FDR=0.171), and zero placebo-controlled sporadic ALS efficacy trials have completed as of Dec 2026. Rare gain-of-function SPTLC1/SPTLC2 variants drive excess ceramide synthesis (PMID:34059824; PMID:43025655), mandating prospective genetic and sphingolipid screening before any controlled trial.",
        "kpis": [
            ("Media Dilution Artifact", "+0.625% atop 400 uM basal media"),
            ("iPSC-MN Screen (2.5 uM)", "+0.71d (p=0.042, FDR=0.171 NS)"),
            ("Placebo-Controlled RCTs", "0 completed as of Dec 2026"),
            ("Genetic Safeguard", "Exclude SPTLC1/SPTLC2 GoF variants"),
        ],
        "proves_bullets": [
            ("Phase 1 Historical-Control Tolerability", "Double-blind 4-dose Phase 1 NCT01835782 (N=20; PMID:27589995) showed oral L-serine tolerability up to 15 g BID (30 g/day) compared against historical controls."),
            ("Nominal Unadjusted Screen Shift", "L-Serine ranked #20/107 in Bye 2025 (+0.712d, unadjusted p=0.0419), though heavily diluted by basal BrainPhys/DMEM-F12 L-serine."),
        ],
        "disproves_bullets": [
            ("Basal Media Noise & Zero Placebo-Controlled RCTs", "Fixed 2.5 uM addition shifts media serine by only 0.625% (FDR=0.171), open-label Phase 2a NCT03580616 posted 32.4% all-cause SAEs before IRB termination, and BMAA remains unconfirmed in sALS."),
            ("Monogenic SPTLC1/SPTLC2 Ceramide Hazard & Downstream UGCG/GBA2 Bounds", "Gain-of-function SPTLC1/SPTLC2 ALS variants impair ORMDL feedback and overproduce canonical ceramides (PMID:34059824; PMID:43025655; IT SPTLC1 ASO LTX-002 NCT07660614), requiring prospective sequencing and sphingolipid safeguards. Downstream, the Nov 18, 2026 US FDA INFILBRAY label (venglustat, NDA221144, GD3 Study 1 / LEAP2MONO NCT05222906) carries Section 5.1 Suicidal Ideation and Behavior and Section 5.3 rat embryofetal toxicity warnings. Section 6.1 pooled adult unapproved-population data (another venglustat formulation 15 mg/d) report depression in 28/362 (7.7%) vs 19/340 (label-reported 5.7%; raw 5.6%) placebo. Suicidal ideation/behavior occurred in 4/362 vs 0/340, and GD3 Study 1 depression in 2/21 vs 0/22. Terminated MOVES-PD (NCT02906020), STAGED-PKD (NCT03523728), and AMETHIST (NCT04221451), active, not recruiting Fabry PERIDOT (NCT05206773, unposted), and primate UGCG Tyr196 (PDB 26QI/26QH/26QJ; PMID:42649293) further bar naive repurposing. Critically, 52 ClinVar P/LP recessive SPG46 variants plus nominal Hop 2026 GBA2 singleton LoF risk (OR=4.41, P=0.000729; ACAT P=0.00275, PMID:41917433) invert mouse GBA2-inhibition polarity on AMBALS (NCT05959850, unposted)."),
        ],
        "next_short": "Measure 1-deoxysphingolipid versus C18-C22 ceramide flux in physiological CSF-like low-serine (25-40 uM) sALS iPSC-MN media and mandate SPTLC1/SPTLC2 genetic screening before any placebo-controlled trial.",
    },
    "EALS-016": {
        "status": "Parked · Directionality Untested",
        "tone": "gate",
        "hyp_short": "Iron- and oxygen-sensing E3 ligase subunit FBXL5 recruits IRP2 (IREB2) under iron repletion, with TDP-43 3'-UTR lengthening juxtaposed against neuronal iron-transporter depletion and microglial FBXL5 elevation.",
        "bluf": "Zero human ALS genetics and zero independent CNS protein replications accompany single-cohort microglial FBXL5 elevation (+0.46, p=0.0033) versus flat excitatory neurons (p=0.18), where TFRC and IRP2 are already depleted. Failed bulk iron chelation (FAIRPARK-II, PMID:36449420) and non-resolving QSM iron imaging (PMID:43108579) hold causal iron-sensor polarity untested.",
        "kpis": [
            ("Human Genetics / Protein", "0 ALS GWAS · 0 CNS FBXL5 protein"),
            ("Microglia vs Neuron RNA", "Microglia +0.46 vs Exc flat (p=0.18)"),
            ("Chelation Precedent", "PD FAIRPARK-II worsened · FAIR-ALS II unposted"),
            ("Starvation Risk", "Irp2-/- causes adult MN loss (OMIM 618451)"),
        ],
        "proves_bullets": [
            ("Coordinated TDP-43 3'-UTR Lengthening", "TDP-43 depletion lengthens distal 3'-UTRs across FBXL5 (adj. p=4.45e-4), substrate IREB2 (adj. p=3.02e-24), FTH1, and ACO1, alongside GC-adjusted NYGC bulk FBXL5 elevation across 3 regions."),
            ("Dual Iron-Cofactor Structural Architecture", "Crystal PDB 3V5Z (di-iron degron) and cryo-EM PDB 6VCD (2Fe-2S LRR cradle; PMID:32126207) prove FBXL5 requires dual iron cofactors to recruit IRP2."),
        ],
        "disproves_bullets": [
            ("Neuronal Iron-Starvation Polarity Risk", "FBXL5 is flat in excitatory neurons (p=0.18-0.63) where TFRC (-1.21 synaptosome) and IREB2 (-0.62) are depleted, while Irp2-/- mice develop adult spinal MN degeneration via Fe-S insufficiency (PMID:22003390)."),
            ("Negative Chelation & Ferroptosis Clinical Precedents", "Deferiprone failed in sALS iPSC-MNs (p=0.375) and worsened Parkinson's FAIRPARK-II (FAIR-ALS II NCT03293069 remains unreported as of Dec 2026), and Phase 2 CARDINALS utreloxastat missed CAFS (p=0.516)."),
        ],
        "next_short": "Run bidirectional cell-type-resolved CRISPRi/CRISPRa and non-chelating sensor probes across human sALS iPSC-MNs and iron-loaded iMGL co-cultures to separate neuronal iron starvation from overload.",
    },
    "EALS-019": {
        "status": "Parked · Baricitinib Excluded (PK/VTE)",
        "tone": "risk",
        "hyp_short": "Glial TYK2 and JAK1 drive interferon and cytokine signaling, separating excluded oral baricitinib (PK/VTE limits) from untested brain-penetrant JAK2-sparing TYK2-selective or dual TYK2/JAK1 inhibitors.",
        "bluf": "Oral baricitinib (2-4 mg daily) is excluded by a 657-fold CNS exposure gap (3.804 nM ALS CSF), 90% peripheral JAK2 occupancy, and thrombosis risk (PE ROR 7.19, DVT ROR 7.28). Bye 2026 #2/107 rescue (2,500 nM = 657x CSF) is decoupled as unattributable high-dose polypharmacology spanning 22 diluted-lysate non-JAK hits and 14/16 ceiling censoring. Untested brain-penetrant JAK2-sparing leads stay parked on the Tier 4 Watchlist pending a mandatory JAK1-knockdown VCAM1+ astrocyte counter-screen (PMID:36303069) and neuronal TDP-43 clearance check.",
        "kpis": [
            ("Oral Baricitinib CSF", "3.804 nM (0.095x IC50; excluded)"),
            ("Bye #2/107 (2.5 uM)", "Decoupled · 22 lysate hits / 14/16 ceil"),
            ("Glial Screen Split", "TYK2 #3 Cas9 KO vs JAK1 +0.45 VCAM1+"),
            ("CNS Safety Comparators", "PE ROR 7.19 · Pilavapadin 200/20 26.4%"),
        ],
        "proves_bullets": [
            ("ALS-Glia Enrichment & Cas9/CRISPRi TYK2 Support", "NYGC ALS-Glia enriches gp130-JAK-STAT (AUC 0.72-0.79), Konig 2026 Cas9 CRISPRko ranks TYK2 #3 (PMID:41832177), and human microglial CRISPRi TYK2 knockdown suppresses IFIT1 (-0.93, q=1.89e-8; PMID:42694111)."),
            ("Brain-Penetrant JAK2-Sparing Modality Precedent", "Untested in ALS as of Dec 2026, dual TYK2/JAK1 inhibitor BHV-8000 (PD NCT06976268) reports sponsor Kp,uu 0.539 (~172 nM unbound brain), separating CNS-penetrant chemistry from P-gp-limited baricitinib."),
        ],
        "disproves_bullets": [
            ("CNS Exposure Deficit, Polypharmacology & Efflux Bounds", "P-gp efflux caps baricitinib CSF at 3.804 nM with PE/DVT risk and null CXCL10 (p=0.643), while Bye 2026 #2/107 (2,500 nM) reflects 22-hit polypharmacology (pilavapadin 16.0-26.4% AE withdrawals). Foundation-model benchmarks fail ALS CNS transfer: CellGemma inverts Baricitinib ISGs and TxGemma BBB_Martins (PMID:22612593) misclassifies Baricitinib as penetrant (0.818; held-out 0.771 < Wager 0.778). By contrast, SwissADME (PMID:28256516; 0/7 FP, 95% CI 59-100%, 6/10 sens, native BBB AUROC 0.800) flags Baricitinib and Deucravacitinib efflux, and Pharos (PMID:36624666) recovers 7 Baricitinib targets incl. AAK1/BMP2K."),
            ("JAK1 Reactive-Astrocyte, Upstream IL6R/IL6ST & TYK2 Risks", "Human CRISPRi JAK1 knockdown induces VCAM1+ astrocytes (+0.452, p=0.0041; PMID:36303069), while JAK1/TYK2 blockade risks impairing neuronal TBK1-IFNAR-PSMB8 TDP-43 clearance (PMID:42834122). Upstream, ALS tocilizumab NCT02469896 (N=22, underpowered), gMG LUMINESCE (NCT04963270, PMID:39862880; modest Wk24 MG-ADL -1.02 p=0.0120 before sponsor OLE halt), and constrained IL6ST/ADAM17 (LOEUF 0.370/0.527) bound cytokine blockade. Trautwig ALS DIA CSF sgp130 (5-group omnibus p=0.000285: C9-vs-asym -0.233, sALS -0.100 nominal p=0.0362, PMID:40375307; TMT/Dellar NS), null rs2228145 (p=0.322), and Pan UKB ST7 null (p=0.233-0.821) reinforce caution. Together with Edinburgh microglial IL6R/IL6ST loss (-0.660/-0.566), these data favor TYK2-selective sparing while holding UC-only olamkicept (NCT03235752) off-portfolio. Protective IFN-gamma/STAT1-3 axon survival (PMID:37187216) and homozygous TYK2 P1104A mycobacterial risk add further bounds."),
        ],
        "next_short": "Compare brain-penetrant JAK2-sparing TYK2-selective versus dual TYK2/JAK1 leads in sALS iPSC-MN plus microglia/astrocyte co-cultures with mandatory VCAM1+ astrocyte and neuronal PSMB8 TDP-43 turnover counter-screens.",
    },
    "EALS-020": {
        "status": "Parked · Washout Window Narrow",
        "tone": "risk",
        "hyp_short": "Lipid kinase inhibitor apilimod (AIT-101) blocks endolysosomal PIKfyve to drive secretory poly(GP) clearance, testing whether intermittent q48h-q72h pulsing avoids continuous vacuolation and axonal injury.",
        "bluf": "Continuous PIKfyve inhibition causes neuronal ClC-7 osmotic vacuolation and LRRK2-CASM stress (PMID:42900584; PMID:42994990), alongside exploratory NfL elevations in AIT-101. Comparator VRG50635 (NCT06215755) was terminated for lack of risk-benefit data, with 8/50 treatment-related SAEs reported separately at AAN 2026. Qualitative PK/PD regimes separate a decoupled osmotic vacuolation window from a narrow or absent window under coupled stress kinetics, requiring an empirical 14-day washout falsification gate.",
        "kpis": [
            ("AIT-101 C9 Phase 2a", "-73% CSF poly(GP) · 0 drug SAEs (N=15)"),
            ("AIT-101 Exploratory NfL", "Wk12 plasma +39% · Wk24 OLE CSF +50%"),
            ("VRG50635 ALS Ph1b", "8/50 drug SAEs · NfL/GFAP rise (halted)"),
            ("Pulsed Regime Split", "Decoupled osmotic vs coupled CASM"),
        ],
        "proves_bullets": [
            ("C9orf72 Phase 2a CSF PK & Poly(GP) Engagement", "In C9orf72-ALS Phase 2a NCT05163886 (N=15; PMID:38606777), AIT-101 reached 3.89 nM CSF at 1h Week 12 (CSF/total-plasma ratio 0.00576; proxy Kp,uu ~0.72 assuming fu,p=0.008 and fu,CSF=1.0). Across fu,p=0.005-0.010 this spans 0.58-1.15, alongside 73% CSF poly(GP) reduction, 2.31x plasma sGPNMB induction, and 0 drug-related SAEs."),
            ("Patient iPSC-MN Screen & Basal AP-MS Support", "Apilimod rescued Bye 2025 sALS iPSC-MNs (+1.84d, 12/16 lines, q=0.0173), following C9orf72 (PMID:29400714) and sporadic TDP-43 (PMID:36754049) discoveries."),
        ],
        "disproves_bullets": [
            ("Vacuolation, CASM Stress & Clinical NfL/SAE Signals", "Preclinical blockade triggers ClC-7 vacuolation and +PI(3)P-LRRK2/CASM stress (PIKFYVE i3Neuron CRISPRi -3.27), AIT-101 showed exploratory NfL rises with flat CSF sGPNMB (0.92x), and VRG50635 halted after 16% SAEs plus NfL/GFAP rises."),
            ("Sporadic Biomarker Gap, Efflux-Model & Trafficking Bounds", "25% (4/16) of sALS lines worsened at 2.5 uM, Trautwig CSF GDI2 is null (p=0.504), and coupled kinetics narrow pulsed windows. TxGemma Pgp_Broccatelli (PMID:21341745) scores CNS-penetrant Apilimod (1h Wk12 CSF/plasma proxy Kp,uu ~0.72 assuming fu,p=0.008, PMID:38606777) at 0.971 because that dataset measures P-gp inhibition rather than efflux. SwissADME (PMID:28256516) misses Apilimod (BBB=No/P-gp=No; BOILED-Egg TPSA 84.8 > 79 Å² boundary), while Pharos (PMID:36624666) recovers PIKFYVE pAct=7.85. Sortilin blockade in INFRONT-3 (NCT04374136, PMID:42934864; IGF2R/LRP1 bypass excluding M6PR PMID:26370502) and equilibrium Kd+Ki audits (CB-5083 PMID:30591537 vs PDE6 PMID:33931547) further bound lysosomal priors."),
        ],
        "next_short": "Run a 14-day postmitotic human C9/sALS iPSC-MN q48h-q72h pulsed apilimod washout gate requiring <5% ClC-7 vacuolation, baseline CASM/pRab10 recovery (<24 h), net intracellular DPR clearance, and zero NfL/GFAP rise.",
    },
    "EALS-047": {
        "sub_short": "Cyclic-Peptide C5aR1 Antagonist (Glia-Free Screen Signal)",
        "status": "Parked · Target Deconvolution Gate",
        "tone": "gate",
        "hyp_short": "Subcutaneous cyclic hexapeptide PMX 205 (ALS-205) antagonizes complement C5aR1 (Site-2) downstream of failed systemic C3 and C5 cleavage inhibitors.",
        "bluf": "PMX 205 completed single-dose Phase 1b safety testing in ALS (ACTRN12622000927729, N=8), but its sub-FDR survival gain (+1.31 days, FDR=0.070) occurred in monocultures lacking exogenous C5a. Given three failed upstream C3/C5 ALS trials (including HEALEY zilucoplan, DRR 1.08), C5AR1-knockout target deconvolution and human CSF Kp,uu proof are required.",
        "kpis": [
            ("iPSC-MN Screen (2.5 uM)", "+1.31d (FDR=0.070 NS; no C5a/glia)"),
            ("Clinical Progress", "N=8 single-dose Ph1b (0 efficacy RCTs)"),
            ("Upstream C5/C3 RCTs", "3 failed (ravulizumab, zilucoplan, pegcetacoplan)"),
            ("Human CSF Exposure", "Unpublished peer-reviewed Kp,uu"),
        ],
        "proves_bullets": [
            ("Single-Dose ALS Phase 1b Safety & Ex Vivo Blood PD", "Alsonex completed open-label subcutaneous Phase 1b ACTRN12622000927729 (N=8 ALS) with preliminary ex vivo blood C5a-challenge inhibition (conference abstract DOI:10.1016/j.imbio.2025.153003)."),
            ("Sub-FDR Screen Trend & Spinal Cord C5AR1 Rise", "PMX 205 ranked #9/107 (+1.31d, nominal p=0.014, FDR=0.070) and NYGC spinal cords upregulate C5AR1 (cervical +1.09, lumbar +0.69), following SOD1-G93A mouse rescue (PMID:28128456)."),
        ],
        "disproves_bullets": [
            ("Glia-Free Monoculture Off-Target Alternative", "Bye 2025 monocultures lack microglia and exogenous C5a, and excitatory neuron C5AR1 RNA is flat (p=0.893), making ligand-independent 2.5 uM peptide off-target activity a major rival explanation."),
            ("Upstream Complement Clinical Futility & Missing CSF PK", "Phase 2/3 systemic C5/C3 trials (ravulizumab, zilucoplan DRR 1.08, pegcetacoplan) failed in ALS, while peer-reviewed human ALS CSF Kp,uu remains unpublished."),
        ],
        "next_short": "Compare PMX 205 versus allosteric avacopan in WT and C5AR1-KO human iPSC-MNs (+/- C5a and microglia) to prove on-target rescue, paired with peer-reviewed unbound human ALS CSF Kp,uu quantification.",
    },
    "EALS-054": {
        "status": "Parked · Zero CNS Protein Proof",
        "tone": "gate",
        "hyp_short": "Glutamine-dependent NAD+ synthetase NADSYN1 (PDB 6OFB; recessive VCRL3 OMIM 618845) catalyzes terminal de novo biosynthesis and Preiss-Handler NAD+ synthesis upstream of SARM1 axonolysis.",
        "bluf": "Quarantine of raw-only proteomics leaves zero independent human CNS protein replications for NADSYN1, leaving NYGC motor-cortex RNA loss (-0.255) and Brown Intron-15 retention upstream of Exon 16 (PDB 6OFB; alternative product unmeasured). Direct spinal protein proof and NAMPT-NMNAT2 salvage comparisons are required before advancing.",
        "kpis": [
            ("Human CNS Protein", "0 independent replications (quarantined)"),
            ("NYGC Motor Cortex RNA", "-0.255 log2CPM (adj. p=3.81e-4)"),
            ("i3Neuron Intron-15 IR", "dPSI=+0.426 (Ribo-seq null +0.33)"),
            ("Spinal ALS-Glia OLS", "Null after 4-lineage adj (p=0.33-0.63)"),
        ],
        "proves_bullets": [
            ("Motor-Cortex Bulk RNA & Intron-15 Retention", "NYGC motor cortex loses NADSYN1 mRNA (-0.255, adj. p=3.81e-4), while Brown TDP-43 KD triggers Intron-15 retention (+0.426 dPSI) immediately preceding Exon 16's 6 catalytic NaAD+/AMP contacts (PDB 6OFB)."),
            ("Compartment Shift, CRISPRi Sensitivity & Open IP", "Matched-control Dargan TDP-43 knockdown elevates Soma RNA (+0.497, p=0.0010) with non-significant Neurite change (-0.236, p=0.079; interaction -0.785, p=2.23e-4), alongside Tian CRISPRi survival sensitivity (-2.92) and open SSO IP."),
        ],
        "disproves_bullets": [
            ("Zero Protein Replications & Null Acute Translation", "Raw-only Spiteri PXD062542 is quarantined, Spillman C9-FTD DIA (p=0.30-0.50), lumbar Visium (p=0.437), and Trautwig CSF (0% detected) are null, and Brown i3Neuron total RNA (+0.48) and Ribo-seq (+0.33) do not drop."),
            ("NAMPT-NMNAT2 Salvage Redundancy, NOPARK Separation & Cord Collapse", "Neurons primarily synthesize NAD+ via NAMPT-NMNAT2 salvage (governing SARM1 NMN/NAD+ gating), NYGC spinal ALS-Glia collapses after cell-type adjustment (p=0.33-0.63), and intron-retention SSO tractability is unproven. Separately, early-PD NOPARK NR worsening (MDS-UPDRS +2.72 P=0.02, NMSS +4.22 P=0.009, SAEs 17/205 vs 29/205; PMID:42848371) reflects PD levodopa/COMT methyl-donor confounding distinct from NO-ALS (NCT04562831, N=394, no posted results as of Dec 2026). Meanwhile, 0/4 SIRT3 PDBs supply a native-peptide small-molecule allosteric ternary template (binary PDB 9KTK PMID:40454347; fluorogenic p53-AMC PDB 8V15/8V5U; protein-complex PDB 8BBK)."),
        ],
        "next_short": "Measure mature versus intron-15-retained RNA and absolute NADSYN1 protein across soma and distal processes in sporadic ALS cord, and test low-nicotinamide metabolic flux against NAMPT-NMNAT2 salvage and SARM1 blockade.",
    },
    "EALS-026": {
        "status": "Parked · Unreported Ph2/3 & 47x PK Gap",
        "tone": "risk",
        "hyp_short": "Copper(II) bis(thiosemicarbazone) complex CuATSM delivers copper to metal-deficient SOD1 and traps peroxynitrite radicals, rescuing mutant SOD1 mice and 2.5 uM sporadic ALS iPSC-MNs.",
        "bluf": "CuATSM extended sALS motor-neuron survival at 2.5 uM (+1.38 days, FDR=0.034), yet randomized Phase 2/3 NCT04082832 and its 55-patient OLE (NCT04313166) have no posted clinical results as of Dec 2026 after sponsor discontinuation. Null pathology in a small mixed autopsy series (Yang 2023) and a modeled 47-fold unbound CNS exposure deficit (53 nM) keep it parked.",
        "kpis": [
            ("Phase 2/3 & OLE Status", "Unposted as of Dec 2026 (discontinued)"),
            ("Modeled Unbound CNS", "53.2 nM (~47x below 2.5 uM screen)"),
            ("Treated Autopsy (Yang)", "Null pTDP-43 (5 vs 4 ALS-TDP, p=0.1)"),
            ("Bye 2025 Screen (2.5 uM)", "+1.38d (12/15 lines, q=0.0338)"),
        ],
        "proves_bullets": [
            ("Sporadic iPSC-MN Survival Screen Hit", "CuATSM ranked #8/107 in Bye 2025 at 2.5 uM (+1.379d across 15 sALS lines, 12/15 positive, q=0.0338), complementing preclinical SOD1/ferroptosis rescue (PMID:31655003)."),
            ("Absence of Published Powered RCT Futility", "Because Phase 2/3 NCT04082832 (72 mg/d, N=80 est.) and OLE NCT04313166 (N=55) lack posted results as of Dec 2026, clinical efficacy remains formally unreported rather than published futile."),
        ],
        "disproves_bullets": [
            ("47-Fold Modeled CNS Deficit & 144 mg MTD Ceiling", "Bounded by 144 mg/day Phase 1 transaminitis (NCT02870634), modeled unbound CNS exposure (53.2 nM) sits 47-fold below 2.5 uM, while 62/64Cu-ATSM PET reflects hypoxic Cu(I) transchelation rather than intact drug."),
            ("Null Mixed-Autopsy Pathology & SOD1 Origin", "Yang 2023 (N=12 brains; PMID:37317638) found no significant pTDP-43 or MN reduction (5 vs 4 sALS, p=0.1) alongside higher cortical p62+ astrocytes, and sporadic TDP-43 ALS lacks SOD1 copper-chaperone genetics."),
        ],
        "next_short": "Require public statistical release of unblinded NCT04082832 outcomes alongside 10-100 nM versus 2.5 uM intact CuATSM ferroptosis deconvolution in TDP-43-depleted human iPSC-MNs.",
    },
    "EALS-004": {
        "status": "Excluded · Phase 3 Futile & Toxicity",
        "tone": "risk",
        "hyp_short": "Intravenous beta-lactam antibiotic ceftriaxone was repurposed to transcriptionally upregulate astrocytic glutamate transporter EAAT2 (SLC1A2) and curb excitotoxicity.",
        "bluf": "Randomized Stage 3 testing of 4 g/day IV ceftriaxone plus ursodiol failed to slow decline or extend survival across 513 analyzed ALS patients (PMID:25297012) while triggering biliary SAEs in 12.1% versus 0% on placebo. Stage 1/2 CSF levels (2-6 uM) cleared the 1.0 uM rodent target, yet human EAAT2 potency exceeds 10 uM and human SLC1A2 loss is regionally restricted (reactive cervical astrocytes; null cortex/lumbar snRNA). Exclusion applies strictly to IV ceftriaxone, distinct from catalytic EAAT2 enhancers.",
        "kpis": [
            ("Phase 3 RCT (N=513)", "ALSFRS-R p=0.237 · OS HR=0.90 (p=0.415)"),
            ("Biliary Toxicity", "62% AEs · 12.1% SAEs vs 0% placebo"),
            ("Human CSF vs EAAT2", "2-6 uM CSF vs >10 uM 5-min MDCK"),
            ("ALS SLC1A2 mRNA", "Regional (cervical astrocyte -1.75; M1 null)"),
        ],
        "proves_bullets": [
            ("Rodent-Target-Exceeding Stage 1/2 CSF PK", "Stage 1/2 ALS PK (N=66; PMID:24771634; erratum DOI:10.1002/jcph.412) confirmed 2-4 g/day IV ceftriaxone sustained 2-6 uM CSF levels above the 1.0 uM rodent target."),
            ("Cultured Fetal Astrocyte Activation", "Lee 2008 (PMID:18326497) reported NF-kappaB-mediated EAAT2 transcription and glutamate uptake in cultured human fetal astrocytes."),
        ],
        "disproves_bullets": [
            ("Definitive Phase 3 Futility & Biliary SAEs", "Stage 3 RCT NCT00349622 (N=513 analyzed at 4 g/d IV + ursodiol; PMID:25297012) halted early for futility on ALSFRS-R (+0.09 pts/mo, p=0.237) and survival (HR=0.90, p=0.415) with 12.1% vs 0% biliary SAEs."),
            ("No Acute EAAT2 Activation & Regional SLC1A2 Deficit", "Acute catalytic human EAAT2 activation is absent (EC50 > 10 uM in 5-min MDCK reuptake assay CHEMBL5130945, PMID:36262387; distinct from 24-72 h NF-kB astrocyte transcription, PMID:18326497). Astrocyte-free Bye 2025 motor-neuron survival was null (+0.27d, p=0.257), and SLC1A2 loss is regional (-1.75 log2 in cervical reactive astrogliosis vs. null M1/BA44/BA46, lumbar astrocytes, and bulk NYGC cord)."),
        ],
        "next_short": "",
    },
    "EALS-008": {
        "status": "Excluded · 3 Negative Placebo RCTs",
        "tone": "risk",
        "hyp_short": "Uncompetitive NMDA channel blocker memantine was repurposed to reduce tonic postsynaptic Ca2+ influx and excitotoxic motor-neuron injury in ALS.",
        "bluf": "Oral memantine failed three placebo-controlled ALS trials: Phase 3 MND-SMART (n=355, p=0.36; PMID:39307154), double-dose 40 mg/day Phase 2b TAME (n=83, p=0.94; blood NfL/pNfH/CHIT1 null; PMID:39511965), and MEDALS (N=63, p=0.53). Achieving plausible CSF levels (0.25-1.2 uM) without slowing decline clinically refutes tested oral memantine regimens.",
        "kpis": [
            ("Ph3 MND-SMART (n=355)", "ALSFRS-R +0.033/mo (one-sided p=0.36)"),
            ("Ph2b TAME 40 mg (n=83)", "ALSFRS-R p=0.94 · blood NfL p=0.28"),
            ("MEDALS RCT (N=63)", "12-mo ALSFRS p=0.53 (null)"),
            ("Human CSF Exposure", "0.25-1.2 uM (vs NMDA Ki 0.54-1.0 uM)"),
        ],
        "proves_bullets": [
            ("High-Ranked 2.5 uM iPSC-MN Screen Hit", "Memantine ranked #3/107 in Bye 2025 at 2.5 uM (+3.25d across 14/15 sALS lines, q=5.54e-5; PMID:41286450), plausibly reflecting culture-media excitotoxicity."),
            ("Pharmacologically Plausible Human CSF Exposure", "Oral 20-40 mg/day reaches ~0.25-1.2 uM human CSF matching in vitro NMDA Ki (0.54-1.0 uM; direct patient receptor occupancy unmeasured)."),
        ],
        "disproves_bullets": [
            ("Three Independent Negative Placebo-Controlled RCTs", "MND-SMART 20 mg/d (p=0.36; 49 vs 48 follow-up deaths), TAME 40 mg/d (p=0.94; blood NfL p=0.28, pNfH p=0.99, CHIT1 p=0.79; tau unposted as of Dec 2026), and MEDALS (p=0.53) all failed."),
            ("Endogenous Corticospinal GRIN1 Depletion", "Human ALS motor-cortex and cervical neurons already downregulate GRIN1 (-0.737 log2FC, p=0.0017), consistent with synaptic loss rather than treatable NMDA excess."),
        ],
        "next_short": "",
    },
    "EALS-009": {
        "status": "Excluded · Ph3 Futile & eIF2B Nulls",
        "tone": "risk",
        "hyp_short": "Sedating 5-HT2A/alpha1 antagonist trazodone was repurposed from 20-40 uM integrated stress response (ISR) screens to restore eIF2B-dependent neuronal translation.",
        "bluf": "Oral trazodone (200 mg/day) proved futile in Phase 3 MND-SMART (n=355, p=0.24; PMID:39307154), where 5-HT2A/alpha1A sedation and mCPP anorexia cap modeled unbound brain exposure 71- to 330-fold below 20-40 uM ISR assays. Negative Phase 2/3 HEALEY trials with brain-penetrant eIF2B activators fosigotifator (DRR 0.96-1.06) and DNL343 (DRR 1.04) reinforce exclusion.",
        "kpis": [
            ("Ph3 MND-SMART (n=355)", "ALSFRS-R +0.065/mo (p=0.24; 90% AEs)"),
            ("Modeled Brain vs ISR", "120-280 nM (71-330x below 20-40 uM)"),
            ("HEALEY Fosigotifator", "120 mg DRR 1.06 · 240 mg DRR 0.96"),
            ("HEALEY DNL343", "DRR 1.04 (regimen-only NfL p=0.15)"),
        ],
        "proves_bullets": [
            ("Patient iPSC-MN Screen & Prion Precedent", "Trazodone ranked #4/107 in Bye 2025 at 2.5 uM (+1.85d, 13/15 lines, q=0.016), following 20-40 uM cellular ISR screening and murine prion/tauopathy neuroprotection (PMID:28430857)."),
            ("Peripheral AD Plasma sST2 Observation", "Wong 2026 (PMID:42446992) noted lower AD plasma sST2, though requiring 10-30 uM in endothelial cells (23-160x above 200 mg/d human unbound plasma) with zero CSF measurements."),
        ],
        "disproves_bullets": [
            ("Phase 3 MND-SMART Futility & Sedative PK Ceiling", "MND-SMART missed primary slope (p=0.24; 52 vs 48 follow-up deaths; AEs 90% vs 77%), while modeled unbound brain levels (120-280 nM) exceed 5-HT2A/alpha1A Ki by 6-16x yet sit 71-330x below ISR rescue."),
            ("Negative Brain-Penetrant Selective eIF2B Trials", "Both HEALEY Regimen F fosigotifator (N=310; serum NfL GMR 1.092 p=0.025 at 120 mg; PMID:43071379) and Regimen G DNL343 (N=249; DRR 1.04; PMID:42771346) missed primary progression endpoints."),
        ],
        "next_short": "",
    },
    "EALS-012": {
        "status": "Excluded · Ph2 Functional Harm",
        "tone": "risk",
        "hyp_short": "Brain-penetrant non-competitive AMPA receptor antagonist perampanel was tested to block postsynaptic GluA excitotoxicity in sporadic ALS.",
        "bluf": "In randomized Phase 2 NCT03019419 (N=65; PMID:34191081), oral perampanel at 8 mg/day significantly worsened 48-week ALSFRS-R decline by 8.4 points (p=0.0145) while increasing SAEs (p=0.048). Severe dropout (only 33% completed 8 mg/day vs. 82% placebo), null 4 mg/day results (p=0.148), and two halted companion trials refute studied oral regimens.",
        "kpis": [
            ("Ph2 8 mg/d ALSFRS-R", "-8.4 pts worse vs placebo (p=0.0145)"),
            ("48-Wk Completion Rate", "33% (8 mg) · 64% (4 mg) vs 82% pbo"),
            ("Ph2 4 mg/d & SAEs", "4 mg p=0.148 NS · SAEs higher (p=0.048)"),
            ("Companion Trials", "2 halted (AE & dropout) · screen null"),
        ],
        "proves_bullets": [
            ("Acute Single-Dose Human Motor-Cortex TMS Engagement", "Perampanel blocks AMPA receptors (IC50 243-623 nM) and raised acute resting motor threshold after a single dose in exploratory ALS TMS study NCT03793868 (PMID:34008857; N=22 enrolled: 4 mg n=10 p=0.02, 8 mg n=5 p=0.10). That acute single-dose pharmacodynamic study is distinct from chronic 48-week Phase 2 NCT03019419 intolerance."),
        ],
        "disproves_bullets": [
            ("Randomized Functional Worsening & 67% Dropout", "Phase 2 NCT03019419 (N=65 ITT; PMID:34191081) showed significant 8 mg/d worsening (-17.4 vs -9.0 ALSFRS-R, p=0.0145; bulbar p=0.021), higher SAEs (p=0.048), and 67% discontinuation."),
            ("Halted Companion Trials, Boxed Warning & Null Screen", "NCT03377309 halted for AEs, NCT03020797 halted for dropouts, prior AMPA blocker talampanel failed Phase 2, NDA202834 carries a psychiatric Boxed Warning, and Bye 2025 survival was null (p=0.761)."),
        ],
        "next_short": "",
    },
    "EALS-024": {
        "status": "Excluded · Ph2 MERIDIAN Futile",
        "tone": "risk",
        "hyp_short": "Subcutaneous ~43.5 kDa PEGylated peptide pegcetacoplan inhibits systemic complement C3 to block classical, lectin, and alternative complement cascades.",
        "bluf": "Subcutaneous pegcetacoplan (1,080 mg twice weekly) missed Week-52 primary CAFS in Phase 2 MERIDIAN (NCT04579666, N=247; LS mean difference -3.0, p=0.72), while exploratory ALSAQ-40 worsened (+6.5 points, nominal p=0.0069). Combined with negative systemic C5 trials ravulizumab and zilucoplan, tested systemic complement regimens are clinically refuted.",
        "kpis": [
            ("Ph2 MERIDIAN (N=247)", "Wk52 CAFS diff -3.0 (p=0.7205 futile)"),
            ("Secondary Endpoints", "ALSFRS-R p=0.645 · ALSAQ-40 +6.5 worse"),
            ("Systemic C5 Comparators", "Ravulizumab & Zilucoplan both failed"),
            ("CNS Penetration", "~43.5 kDa PEGylated · CSF PK unmeasured"),
        ],
        "proves_bullets": [
            ("Focal Spinal C3 Spatial Transcript Elevation", "Zhang 2026 TDP-43+ cervical anterior-horn 55-um Visium spots elevate C3 (+1.29 log2FC, spot MAST FDR=5.82e-23; PMID:42135512), motivating complement blockade."),
        ],
        "disproves_bullets": [
            ("Phase 2 MERIDIAN Futility & Worse Exploratory QoL", "NCT04579666 (N=247 mITT) terminated for futility on primary CAFS (p=0.721), ALSFRS-R (p=0.645), %SVC (-6.6%, p=0.095), and HHD (p=0.094), with nominal ALSAQ-40 worsening (+6.5 pts, p=0.0069)."),
            ("Class-Wide Systemic Failure, Unmeasured CSF Entry & Native C3f Artifact", "Phase 3 ravulizumab (PMID:37695623) and HEALEY zilucoplan (PMID:39960672) also failed, CSF C3 misses proteome FDR (q=0.071), and ~43.5 kDa pegcetacoplan has unmeasured CNS penetration. Raw pre-TIC LFQ reanalysis of PXD062419 native CSF peptidomics (PMID:40681694) refutes within-ALS C3 (CO3) vs NEFL (raw rho=-0.1617, p=0.4502; 97.87% ex-vivo Factor I C3f tracking donor TIC, FIBA2, and ALBU)."),
        ],
        "next_short": "",
    },
    "EALS-046": {
        "status": "Excluded · 3 Negative RCTs (PET Blockade)",
        "tone": "risk",
        "hyp_short": "Astroglial mitochondrial enzyme MAOB generates H2O2 and rises in postmortem ALS tissue, motivating irreversible MAO-B inhibition (rasagiline/selegiline) to curb glial oxidative stress.",
        "bluf": "Postmortem spatial and cortical MAOB elevation reflects reactive astrogliosis rather than causal neuronal drive. Irreversible MAO-B inhibitors with near-complete relative [11C]-L-deprenyl PET blockade (reduced to white-matter background in N=3 volunteers, PMID:16204711) failed three double-blind ALS RCTs (RAS-ALS N=251, Statland N=80, Lange N=133) plus one open-label study.",
        "kpis": [
            ("RAS-ALS Ph2 (N=251)", "18-mo survival HR=0.91 (p=0.31)"),
            ("Statland 2 mg & Lange", "N=80 (NfL null n=65) & N=133 null"),
            ("Human PET Blockade", "Relative tracer block to background (N=3)"),
            ("Biological Mechanism", "Reactive astroglial expansion marker"),
        ],
        "proves_bullets": [
            ("Postmortem Spatial & Homogenate Elevation", "Cervical MN Visium (+1.18, BH=0.0024) and C9-FTD frontal homogenate DIA (+1.16, adj. p=0.028) show elevated MAOB consistent with reactive astrogliosis."),
        ],
        "disproves_bullets": [
            ("Three Negative Double-Blind RCTs After PET Target Blockade", "In N=3 healthy volunteers, clinical MAO-B doses showed near-complete relative [11C]-L-deprenyl PET blockade, though absolute residual uptake was unquantified (PMID:16204711). Yet rasagiline 1 mg/d missed primary survival in RAS-ALS (N=251, HR=0.91, p=0.31; PMID:29934198), with a null post-hoc MAOB SNP interaction beside an unadjusted fast-progressor subgroup signal (Schuster 2024 PMID:38240416). Rasagiline 2 mg/d (Statland N=80 null; Witzel 2024 PMID:37975796 plasma NfL null in n=65, 48 active vs 17 placebo), selegiline 10 mg/d (N=133), and open-label Mazzini (N=111) also missed primary endpoints."),
            ("Low & Discordant Glia-Free Neuronal Signal", "Glia-free cortical excitatory snRNA is discordant (Pineda -0.51, FDR=0.16 vs Edinburgh +0.21), supporting astroglial reactivity rather than neuronal MAOB drive alongside the negative trials."),
        ],
        "next_short": "",
    },
    "EALS-011": {
        "status": "Excluded · >1,000x CNS PK Deficit",
        "tone": "risk",
        "hyp_short": "Loop diuretic furosemide weakly inhibits NKCC1 (SLC12A2) and was nominated from healthcare claims and 100 uM mouse slices to restore spinal chloride inhibition.",
        "bluf": "Active OAT3/MRP4 blood-brain efflux and 91-99% albumin binding cap modeled unbound CNS furosemide below 1-5 nM, over 1,000- to 5,800-fold below human NKCC1 IC50 (5.15-5.82 uM; zero ALS trials as of Dec 2026). Furosemide also counterproductively inhibits depleted neuronal KCC2 and carbonic anhydrases while impairing human spinal inhibition.",
        "kpis": [
            ("Modeled Unbound CNS", "<1-5 nM (91-99% bound + OAT3 efflux)"),
            ("Human NKCC1 IC50", "5.15-5.82 uM (>1,000-5,800x deficit)"),
            ("KCC2 Off-Target", "Blocks depleted neuronal KCC2 & CA1/2"),
            ("Human Spinal Reflex", "Reduces Ia & sural inhibition (p<0.04)"),
        ],
        "proves_bullets": [
            ("Observational Claims & 100 uM Mouse Slice Signal", "Saez-Atienzar 2026 (DOI:10.1038/s41746-026-03225-w) reported observational PRO-ACT (18 vs 90 patients, p=0.02) and Medicare incidence (OR=0.75) associations paired with 100 uM mouse midbrain slices."),
        ],
        "disproves_bullets": [
            ("Insurmountable >1,000-Fold Unbound CNS PK Deficit", "At oral 40 mg, unbound plasma (30-150 nM) and OAT3/MRP4-effluxed CNS (<1-5 nM) sit 1,000-5,800x below human hNKCC1A/B IC50 (5.15-5.82 uM; PMID:29959396), bounded by dehydration/hypokalemia Boxed Warnings."),
            ("Null VHA Survival, PRO-ACT Code Defects & KCC2 Block", "In N=11,003 US VHA ALS records, matched furosemide showed null survival (Reimer 2026 PMID:41813498, n=370 HR=0.93, 95% CI 0.78-1.10; imprecise riluzole n=66 HR=0.73, 0.49-1.07). Public PRO-ACT code also omits random slopes, drops monotherapy, and leaks post-enrollment duration, while furosemide blocks depleted neuronal KCC2 and impairs human spinal inhibition (PMID:24835171)."),
        ],
        "next_short": "",
    },
    "EALS-021": {
        "status": "Parked · Unmeasured CSF PK & Safety",
        "tone": "gate",
        "hyp_short": "Aminoguanidine small molecule icerguastat (IFB-088 / Sephin1) was proposed to modulate proteostasis stress responses, with exploratory Phase 2 PD shifts offset by unmeasured human CSF PK and an unresolved cardiac safety signal.",
        "bluf": "Held in Tier 4 Watchlist rather than excluded: in bulbar Phase 2 TRIALS (NCT05508074, N=51; PMID:43152665), 25 mg BID oral icerguastat showed identical overall SAEs (23.5%: 8/34 vs 4/17) and exploratory PD shifts. However, human CSF Kp,uu stays unmeasured (61 nM total plasma Cmax), ITT ALSFRS-R was null, PPP1R15A inhibition is disputed, and 2 sudden deaths prompted cardiac monitoring.",
        "kpis": [
            ("Ph2 SAEs & Mortality", "SAEs 23.5% vs 23.5% · deaths p=1.00"),
            ("ALS Total Plasma Cmax", "61.0 nM (human CSF Kp,uu unmeasured)"),
            ("Ph2 Bulbar RCT (N=51)", "ITT ALSFRS-R p=0.923 · NfL p=0.609"),
            ("Unresolved Safety Gate", "2 sudden deaths · falls 8/34 vs 0/17"),
        ],
        "proves_bullets": [
            ("Identical Overall SAEs & Exploratory Phase 2 PD Shifts", "Bulbar Phase 2 TRIALS (NCT05508074, N=51; Brain Dec 2026 PMID:43152665) showed identical overall SAE incidence (23.5%: 8/34 vs 4/17) and exploratory shifts in plasma TGF-beta1, urinary p75ECD, and EV-DNAJC7 amid baseline imbalance."),
            ("Nominal 2.5 uM Patient iPSC-MN Rescue", "Icerguastat modestly extended Bye 2025 sALS iPSC-MN survival at 2.5 uM (+1.62d, 13/16 lines, q=0.0173), alongside TDP-43 PPP1R15A 3'-UTR lengthening."),
        ],
        "disproves_bullets": [
            ("Unmeasured Human CSF PK, Low Plasma Cmax & Disputed Mechanism", "High oral clearance (CL/F 580-1,388 L/h) yields 35-61 nM total plasma (modeled 5-20 nM unbound brain; CSF Kp,uu unmeasured), while reconstituted assays refute direct PPP1R15A inhibition (PMID:28447936)."),
            ("Unresolved Sudden-Death Cardiac Signal, Falls & Null ITT", "Phase 2 TRIALS showed null ITT ALSFRS-R (p=0.923), flat GDF15, null NfL (p=0.609), elevated falls (8/34 vs 0/17, p=0.041), and 2 unexplained sudden deaths prompting added cardiac monitoring."),
        ],
        "next_short": "Measure paired human plasma and lumbar CSF unbound PK (Kp,uu), adjudicate prospective cardiac/QT safety on the 2 sudden deaths, and verify target engagement beyond disputed PPP1R15A before any larger trial.",
    },
    "EALS-025": {
        "status": "Excluded · >6,000x CNS PK Deficit",
        "tone": "risk",
        "hyp_short": "Intravenous ICU sedative dexmedetomidine is a potent alpha-2A adrenergic agonist nominated after rescuing sporadic ALS iPSC-MNs at 2.5 uM.",
        "bluf": "In Talke 1997 (N=8 women; PMID:9356115), lumbar CSF dexmedetomidine was 4% +/- 1% of plasma (0.120 nM at the 600 pg/mL target), 20,863-fold below 2.5 uM. Separately, FDA NDA 021038 unbound steady-state plasma spans 0.081-0.410 nM (6,091- to 30,907-fold gap), strictly capped by central alpha-2A sedation, hypotension, and bradycardia.",
        "kpis": [
            ("Human Lumbar CSF (Talke)", "0.120 nM target (20,863x below 2.5 uM)"),
            ("FDA Unbound Plasma Css", "0.081-0.410 nM (6,091-30,907x gap)"),
            ("Dose-Limiting Toxicity", "ADRA2A Ki 1-2 nM · sedation & arrest"),
            ("Oral Alpha-2 Precedent", ">30% ALS AE dropout (ProMISe guanabenz)"),
        ],
        "proves_bullets": [
            ("High-Concentration 2.5 uM iPSC-MN Rescue", "Dexmedetomidine ranked #7/107 in Bye 2025 at 2.5 uM (+1.40d across 12/16 sALS lines, q=0.0303; minimum effective concentration unmeasured)."),
        ],
        "disproves_bullets": [
            ("Insurmountable >6,000-Fold Human PK Gap", "Paired human lumbar CSF (4% +/- 1% of plasma = 0.120 nM target; cross-study 3-5% projection 0.205-0.342 nM) and NDA 021038 unbound plasma (0.081-0.410 nM, 94% bound) sit 6,091-30,907x below 2.5 uM."),
            ("Locus Coeruleus Unconsciousness & Cardiac Toxicity", "Central ADRA2A agonism (Ki 1-2 nM) enforces ICU-restricted sedation, hypotension (25-54%), and sinus bradycardia/arrest, echoed by >30% oral alpha-2 intolerability in ALS ProMISe (PMID:33905493)."),
        ],
        "next_short": "",
    },
    "EALS-027": {
        "status": "Excluded · 45-165x PK Gap & Boxed",
        "tone": "risk",
        "hyp_short": "Mycophenolate mofetil (prodrug of mycophenolic acid) inhibits lymphocyte IMPDH2 to suppress adaptive immune proliferation and rescued sALS iPSC-MNs at 2.5 uM.",
        "bluf": "Active mycophenolic acid is 97% albumin-bound and OAT3/MRP-effluxed, facing a modeled 45- to 165-fold unbound CNS exposure deficit (15-55 nM vs. 2.5 uM) at transplant dosing ceilings. FDA Boxed Warnings (malignancy, serious infections, teratogenicity), PML risk, and 0/31 responders in four-drug ALS testing (p=0.20) exclude this regimen.",
        "kpis": [
            ("Modeled Unbound CNS", "15-55 nM (45-165x below 2.5 uM)"),
            ("Lymphoid IMPDH2 Ki", "7-10 nM (>35x below Cu,plasma)"),
            ("4-Drug ALS Ph2 (N=31)", "0/31 responders (p=0.200; 58% compl.)"),
            ("FDA Safety Label", "Boxed Warnings + PML risk"),
        ],
        "proves_bullets": [
            ("2.5 uM Patient iPSC-MN Screen Hit", "Mycophenolate ranked #10/107 in Bye 2025 at 2.5 uM (+1.28d across 12/15 sALS lines, q=0.0209)."),
        ],
        "disproves_bullets": [
            ("Anionic BBB Efflux & Peripheral Cytostasis Ceiling", "At 1,000 mg BID, 97% albumin binding and OAT3/MRP efflux of anionic MPA (pKa 4.5; Wager MPO blindspot) restrict modeled unbound brain exposure to 15-55 nM while saturating lymphoid IMPDH2."),
            ("Boxed Warnings & Null 4-Drug ALS Trial", "NDA050722 carries Boxed Warnings for lymphoma, serious infections, and teratogenicity plus PML, while 4-drug ALS Phase 2 NCT01884571 (PMID:29308669) saw 0/31 responders (p=0.200) and 42% non-completion."),
        ],
        "next_short": "",
    },
    "EALS-028": {
        "status": "Excluded · 165-800x PK Gap & VTE",
        "tone": "risk",
        "hyp_short": "Lipophilic SERM tamoxifen modulates PKC and autophagy at micromolar concentrations in vitro and was tested in small historical ALS studies.",
        "bluf": "Extensive lysosomal lipid trapping (fu,brain <<0.0002) restricts modeled unbound aqueous brain tamoxifen and active metabolites to 3-15 nM (Lien 1991), 165- to 800-fold below the 2.5 uM phospholipidosis screen regime. Clinical ALS testing recorded 2 pulmonary embolisms and 3 DVTs across 38 recipients (PMID:31608711) alongside null 12-month efficacy.",
        "kpis": [
            ("Modeled Unbound Brain", "3-15 nM (165-800x below 2.5 uM)"),
            ("ALS Selection RCT (N=60)", "2 PE & 3 DVT events across 38 treated"),
            ("12-Mo ALS RCT (N=18)", "Transient 3-6m signal, null at 12 mo"),
            ("FDA Safety Label", "Boxed: stroke, PE, uterine cancer"),
        ],
        "proves_bullets": [
            ("2.5 uM Patient iPSC-MN Screen Hit", "Tamoxifen ranked #11/107 in Bye 2025 at 2.5 uM (+1.27d across 13/16 sALS lines, q=0.0210)."),
        ],
        "disproves_bullets": [
            ("Lipid Trapping & Cationic-Amphiphilic Screen Regime", "Despite high total brain partitioning (cLogP >6.0), free aqueous brain exposure (3-15 nM; PMID:2021551) sits 165-800x below the 2.5 uM low-protein phospholipidosis regime (PMID:34326236)."),
            ("Thromboembolic SAEs, Boxed Warnings & Null 12-Mo Outcomes", "NDA021807 carries stroke/PE/uterine-cancer Boxed Warnings, NCT01257581 (N=60; PMID:31608711) logged 2 PEs, 3 DVTs, and 23.5% T80 deaths, and Chen 2020 (N=18) attenuated to null at 12 months."),
        ],
        "next_short": "",
    },
    "EALS-029": {
        "status": "Excluded · PK, Tox & YKT6 Conflict",
        "tone": "risk",
        "hyp_short": "Farnesyltransferase inhibitors lonafarnib and tipifarnib were proposed to boost autophagy via CAAX inhibition based on non-ALS tauopathy and progeria models.",
        "bluf": "Lonafarnib and tipifarnib face modeled unbound brain deficits (2-13 nM vs 70-500 nM cellular lonafarnib IC50) alongside ALS-hostile weight loss (37% in progeria), severe GI toxicity (81-90%), and myelosuppression. Mechanistically, inhibiting FTase is predicted to block mandatory YKT6 Cys195 farnesylation atop TDP-43 PTAR1 Exon-2 skipping.",
        "kpis": [
            ("Modeled Unbound Brain", "Lonafarnib 2-8 nM (vs 70-500 nM IC50)"),
            ("Zokinvy Clinical Tox", "37% weight loss · 81-90% GI · 35% myelosuppression"),
            ("Mechanistic Polarity", "Predicted antagonism of YKT6 Cys195"),
            ("ALS Screen / Trials", "Untested in Bye 2025 · 0 ALS trials"),
        ],
        "proves_bullets": [
            ("Biochemical FTase Potency & Non-ALS Precedent", "Lonafarnib (IC50 1.9 nM) and tipifarnib (0.57-0.90 nM) potently block FTase and reduced progerin/Rhes prenylation in non-ALS tauopathy/progeria models (PMID:30918111)."),
        ],
        "disproves_bullets": [
            ("Predicted Antagonism of Mandatory YKT6 Diprenylation", "Human GGTase-III (PTAR1, PDB 6J74; PMID:32128853) requires prior FTase Cys195 farnesylation to geranylgeranylate pan-essential YKT6, predicting harm atop TDP-43 PTAR1 Exon-2 skipping."),
            ("Unbound CNS Deficit & ALS-Hostile Systemic Toxicities", "At 150 mg/m2 BID (>=99% bound), modeled brain lonafarnib (2.1-8.4 nM) sits far below cellular potency while causing 37% weight loss, 90% vomiting, 35% myelosuppression, and +19 ms QTcF (NDA213969)."),
        ],
        "next_short": "",
    },
    "EALS-010": {
        "sub_short": "Oral Dopamine D2/D3 Agonist (CSF Exposure Gap & Negative Trials)",
        "status": "Deprioritized · Tested Oral Regimen",
        "tone": "risk",
        "hyp_short": "Dopamine D2/D3 agonist ropinirole was nominated from iPSC-MN screens proposing receptor-dependent and receptor-independent antioxidant or cholesterol-pathway neuroprotection.",
        "bluf": "At 16 mg/day ER, human ALS total CSF ropinirole (18-68.7 nM; unbound lower) sits 14.6- to 55.6-fold below 1 uM neurite assays and 146- to 556-fold below 10 uM TDP-43 rescue, with minimum sALS potency unestablished. Absent spinal DRD3, sALS iPSC-MN harm (-0.69d, FDR=0.021), null randomized ROPALS (p=0.533), and Oct 2026 EXPERTS-ALS blood-NfL futility deprioritize this regimen.",
        "kpis": [
            ("ALS Week-24 Total CSF", "18-68.7 nM (14.6-556x below 1-10 uM)"),
            ("Bye 2025 sALS Screen", "Harm: -0.69 days (12/15 lines worse, q=0.021)"),
            ("Randomized ROPALS (N=20)", "ALSFRS-R +1.46 pts (p=0.533; DB p=0.915)"),
            ("EXPERTS-ALS Ph2a (Oct 2026)", "Closed for blood-NfL futility (ISRCTN)"),
        ],
        "proves_bullets": [
            ("iPSC-MN Precedent & Open-Label ROPALS Observations", "Fujimori 2018 (PMID:30127392; 1 uM neurite/caspase precedent, 0.1-10 nM mutant FUS/TDP-43 partial shift), ROPALS OLE observations (PMID:37267913), and 10 uM TARDBP M337V MEA assays (PMID:40826812) motivated clinical testing."),
        ],
        "disproves_bullets": [
            ("Conditional 14.6-556x CSF Gap & Absent Spinal DRD3", "Week-24 ALS total CSF (18-68.7 nM at 16 mg/d ER; 76.9% GI AEs) sits far below 1-10 uM assay precedents. Human spinal cord also lacks DRD3 (0% >=1 CPM) while lumbar DRD2 is flat (p=0.432)."),
            ("Sporadic iPSC-MN Harm, Null ROPALS & EXPERTS-ALS Stop", "Bye 2025 showed sALS motor-neuron harm (-0.688d, q=0.021), and UK Phase 2a EXPERTS-ALS halted 16 mg/d ropinirole on blood-NfL futility (Oct 2026). Randomized ROPALS missed ALSFRS-R (p=0.533; DB p=0.915), and Fig. 5F compared 13 active RR patients without placebo, confounding response with baseline prognosis."),
        ],
        "next_short": "",
    },
    "EALS-048": {
        "sub_short": "Oral Sodium-Channel Blocker (Null Human ALS Trials)",
        "status": "Deprioritized · Tested Oral Regimens",
        "tone": "risk",
        "hyp_short": "Oral voltage-gated sodium-channel blocker lamotrigine stabilizes presynaptic membranes to dampen glutamate release, resurfacing as a sub-FDR iPSC-MN screen hit.",
        "bluf": "Lamotrigine missed screen significance (+0.90 days, FDR=0.070) and failed to lower human ALS CSF glutamate/aspartate or improve four clinical scales at 300 mg/day (Ryberg 2003, N=30; PMID:12807386) or 100 mg/day (Eisen 1993, N=67). Comparator oral sodium-channel blockers mexiletine (N=60) and flecainide (N=54) likewise failed to slow ALSFRS-R decline.",
        "kpis": [
            ("Ryberg 2003 (300 mg/d)", "N=30 crossover: null CSF Glu & 4 scales"),
            ("Eisen 1993 (100 mg/d)", "N=67 (D=12): null clinical progression"),
            ("Bye 2025 Screen (2.5 uM)", "+0.90d (FDR=0.070 NS)"),
            ("Class Comparators", "Mexiletine & Flecainide ALSFRS-R null"),
        ],
        "proves_bullets": [
            ("Sub-FDR Screen Hit & Excitability Rationale", "Lamotrigine ranked #13/107 in Bye 2025 (+0.899d, nominal p=0.014, FDR=0.070), sharing a presynaptic Na+-channel anti-glutamatergic rationale."),
        ],
        "disproves_bullets": [
            ("Null High-Dose CSF & Clinical ALS Trials", "Paired serial-LP crossover testing at 300 mg/d (N=30 completers; PMID:12807386) found neither CSF amino-acid reduction nor clinical benefit, alongside null 100 mg/d testing (N=67; PMID:7906190)."),
            ("Null Na+ Comparator Trials & Safety Warnings", "Neither mexiletine (N=60, cramps only) nor flecainide (N=54, primary ALSFRS-R p=0.50) slowed functional decline, while FDA SJS/TEN and cardiac NaV1.5 warnings weigh against tested oral regimens."),
        ],
        "next_short": "",
    },
    "EALS-049": {
        "sub_short": "HIV-1 Integrase Inhibitor Tested Inside Fixed-Dose Triumeq",
        "status": "Deprioritized · Triumeq Futile & PK",
        "tone": "risk",
        "hyp_short": "HIV-1 integrase inhibitor dolutegravir was evaluated inside fixed-dose Triumeq (with abacavir/lamivudine) to suppress HERV-K retroviral expression in unstratified ALS.",
        "bluf": "Fixed-dose Triumeq stopped early for survival futility in Phase 3 LIGHTHOUSE II (NCT05193994, N=419), though that 3-drug combo does not isolate dolutegravir alone. Single-agent dolutegravir faces a 58- to 263-fold measured human HIV CSF exposure gap (9.5-42.9 nM; PMID:24944232), and autonomous human LINE-1 encodes zero integrase.",
        "kpis": [
            ("Ph3 LIGHTHOUSE II (N=419)", "Triumeq halted for survival futility"),
            ("Human HIV CSF (Wk16)", "9.5-42.9 nM (58-263x below 2.5 uM)"),
            ("LINE-1 Target Match", "0 integrase encoded by human LINE-1"),
            ("FDA Monotherapy Label", "0 standalone boxed warnings (combo only)"),
        ],
        "proves_bullets": [
            ("Phase 2a Safety & Nominal Screen Readout", "Open-label Phase 2a LIGHTHOUSE (N=40; PMID:31284774) confirmed Triumeq safety, while Bye 2025 showed a nominal unadjusted 2.5 uM readout (+0.746d, p=0.043)."),
        ],
        "disproves_bullets": [
            ("Phase 3 LIGHTHOUSE II Interim Survival Futility", "Phase 3 NCT05193994 (N=419, 2:1 Triumeq vs placebo in unstratified ALS) stopped early in April 2025 for interim survival futility."),
            ("58-263x CSF Exposure Deficit & Missing Integrase Target", "Measured total human HIV CSF dolutegravir (median 31.0 nM; PMID:24944232; free fraction lower) sits 58-263x below 2.5 uM, and autonomous human LINE-1 lacks an integrase (preserving LINE-1 RT EALS-033)."),
        ],
        "next_short": "",
    },
    "EALS-051": {
        "status": "Deprioritized · Ph2 QALS Futile",
        "tone": "risk",
        "hyp_short": "Inner-mitochondrial electron carrier Coenzyme Q10 (ubiquinone) was tested at high oral doses (1,800-2,700 mg/day) to protect motor-neuron bioenergetics and curb lipid peroxidation.",
        "bluf": "Coenzyme Q10 missed screen significance (+0.74 days, FDR=0.183) and failed to benefit ALS in Phase 2 QALS at 2,700 mg/day (NCT00243932, Stage 2 n=150; PMID:19743457), where GI absorption plateaued. Primary analysis (p=0.14) was inconclusive after coding Month-9 deaths as zero, whereas prespecified mortality sensitivity crossed formal futility (p=0.025 vs. 0.10).",
        "kpis": [
            ("Ph2 QALS Primary (n=150)", "p=0.14 (driven by death=0 imputation)"),
            ("Prespecified Sensitivity", "Death=16 crossed futility (p=0.025 < 0.10)"),
            ("Oral Absorption Limit", "GI plateau between 1,800-2,700 mg/d"),
            ("Bye 2025 Screen (2.5 uM)", "+0.74d (FDR=0.183 NS; cLogP 19.4)"),
        ],
        "proves_bullets": [
            ("Marginal Unadjusted Screen Shift & Bioenergetic Rationale", "CoQ10 ranked #19/107 in Bye 2025 (+0.743d, unadjusted p=0.0495) alongside mitochondrial Complex I-III electron-transport rationale."),
        ],
        "disproves_bullets": [
            ("Phase 2 QALS Prespecified Futility & Null Secondaries", "In NCT00243932 (N=185 / Stage 2 n=150; PMID:19743457), prespecified death=16 sensitivity crossed formal futility (p=0.025 < 0.10; 13/17 death scores futile; linear slope p=0.097) with null secondary endpoints."),
            ("Screen FDR Miss & Saturated GI Absorption", "CoQ10 missed screen FDR (0.183, extreme cLogP 19.4 colloid dispersion) and oral human GI absorption saturated between 1,800 and 2,700 mg/day (PMID:16344537)."),
        ],
        "next_short": "",
    },
}
