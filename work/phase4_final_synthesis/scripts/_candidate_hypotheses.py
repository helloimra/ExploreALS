"""Evergreen 1-2 sentence biological hypothesis summaries for all 62 ExploreALS portfolio entries."""
from __future__ import annotations

CANDIDATE_HYPOTHESES: dict[str, str] = {
    "C001": (
        "UNC13A (ENSG00000130477) encodes presynaptic Munc13-1, an essential synaptic vesicle-priming protein required for neurotransmitter release at motor synapses. "
        "Nuclear TDP-43 depletion, potentiated by human ALS GWAS risk alleles rs12608932 and rs12973192, unmasks a frameshifting intron 20–21 cryptic exon whose steric splice correction restores human cortical/spinal motor neuron synaptic transmission and network synchrony (citing an earlier mouse-culture >30% protein threshold; DOI:10.1038/s41586-026-11256-2) independently of STMN2 and KCNQ2 mis-splicing, supporting a multiplexed splice-rescue regimen."
    ),
    "C002": (
        "STMN2 (ENSG00000104435) encodes stathmin-2, a dynamic microtubule-regulating phosphoprotein indispensable for motor axon outgrowth, repair, and neuromuscular junction maintenance. "
        "Loss of nuclear TDP-43 triggers premature exon-2a splicing and cryptic polyadenylation that truncates canonical STMN2 across sporadic ALS motor neurons; steric blocking of exon-2a aims to restore full-length axonal stathmin-2."
    ),
    "C003": (
        "Ezogabine (CHEMBL41355) is a first-generation small-molecule opener of neuronal Kv7.2/Kv7.3 (KCNQ2/KCNQ3) potassium channels that hyperpolarizes hyperexcitable motor membranes. "
        "Originally tested to suppress intrinsic cortical and spinal motor neuron hyperexcitability in ALS, it serves strictly as a quantitative human pharmacodynamic benchmark (NCT02450552) for next-generation Kv7 modulators and KCNQ2 splice rescue."
    ),
    "C004": (
        "Ceftriaxone (CHEMBL161) is a beta-lactam cephalosporin antibiotic repurposed from rodent transcriptional screens proposing upregulation of the astrocytic glutamate transporter EAAT2 (SLC1A2). "
        "Its ALS hypothesis proposed that elevating perisynaptic glutamate clearance would prevent excitotoxic motor neuron degeneration."
    ),
    "C005": (
        "Motor neuron excitability in ALS is hypothesized to follow a biphasic trajectory in which early intrinsic hyperexcitability associated with TDP-43-mediated KCNQ2 loss transitions toward late symptomatic synaptic attrition and hypoexcitability. "
        "This companion protocol tests pairing paradigm-locked threshold-tracking cortical TMS (TT-SICI <=5.5% RMT, PMID:42592079), axonal threshold tracking (SDTC), and CLSI EP09c-bridged living-CSF NPTX2 as prospective stage-gating markers for KCNQ2 interventions."
    ),
    "C006": (
        "KCNQ2 (ENSG00000075043) encodes the pore-forming Kv7.2 voltage-gated potassium channel subunit that generates the stabilizing M-current in motor neurons. "
        "Nuclear TDP-43 loss induces in-frame exon-5 skipping (PMID:41174170), producing an NMD-escaping, ER-retained dominant-negative subunit (KCNQ2-DeltaE5) that lacks Trp236 and imposes a surface-channel-density ceiling on small-molecule openers; intrathecal steric splice restoration via Pass-Clean lead Window #5 chr20:63442048-63442065(-) and ASO 13 trim Window #4 chr20:63442120-63442137(-) aims to re-establish native Kv7.2 conductance."
    ),
    "C007": (
        "IL1RL1 (ENSG00000115602) encodes two opposing interleukin-33 receptor isoforms: membrane-bound ST2L, which drives protective Treg and microglial signaling, and secreted soluble sST2, an intron-8-polyadenylated decoy receptor. "
        "Motivated by cortical endothelial and cervical MN-niche gene-level IL1RL1 induction, this isoform-unresolved hypothesis tests whether pre-hypoxic ALS neurovasculature secretes excess decoy sST2 and whether selective sST2 suppression (sparing Treg ST2L) restores neuroprotective IL-33 tone."
    ),
    "C008": (
        "Memantine (CHEMBL807) is an uncompetitive, low-affinity NMDA glutamate receptor channel blocker used clinically in Alzheimer disease. "
        "Its ALS repurposing hypothesis proposed that tonic postsynaptic NMDA receptor blockade would attenuate glutamate-mediated Ca2+ influx and excitotoxic motor neuron death."
    ),
    "C009": (
        "Trazodone (CHEMBL621) is a sedating serotonin antagonist/reuptake inhibitor repurposed from phenotypic screens suggesting downstream restoration of eIF2B-mediated translation during chronic integrated stress response (ISR) activation. "
        "Its ALS hypothesis proposed that alleviating persistent eIF2alpha-phosphorylation translational arrest would rescue stressed motor neurons."
    ),
    "C010": (
        "Ropinirole (CHEMBL589) is a dopamine D2/D3 receptor agonist nominated from patient iPSC motor neuron screens proposing both receptor-dependent neurite protection and receptor-independent antioxidant/cholesterol-biosynthetic rescue. "
        "Its hypothesis tested whether chronic oral dosing could slow functional motor decline and neurofilament release in sporadic ALS."
    ),
    "C011": (
        "Furosemide (CHEMBL35) is a systemic loop diuretic and weak sulfamoylbenzoic inhibitor of Na+-K+-2Cl- cotransporters (NKCC1/SLC12A2). "
        "Its repurposing hypothesis proposed blocking chloride import to restore inhibitory GABAergic/glycinergic chloride gradients across hyperexcitable spinal motor circuits."
    ),
    "C012": (
        "Perampanel (CHEMBL1214124) is a brain-penetrant, non-competitive AMPA-type glutamate receptor antagonist clinically used in epilepsy. "
        "Its ALS hypothesis proposed that blocking postsynaptic GluA-mediated fast excitatory transmission (including Ca2+-permeable GluA2-unedited AMPA receptors) would halt excitotoxic motor neuron loss."
    ),
    "C013": (
        "Riluzole (CHEMBL744) is an approved oral benzothiazole ALS standard-of-care agent that preferentially inhibits persistent voltage-gated Na+ current (INaP via NaV1.6/SCN8A) and dampens presynaptic glutamate release. "
        "Within this portfolio, it serves as the foundational clinical survival reference and positive stage-4 human iPSC motor neuron assay benchmark."
    ),
    "C014": (
        "CHMP7 (ENSG00000147457) and CHMP2B (ENSG00000083937) are ESCRT-III nuclear-envelope surveillance factors that remodel damaged nuclear pore complexes. "
        "In sporadic and C9orf72 ALS, aberrant SUN1-facilitated nuclear retention of CHMP7 initiates nucleoporin stripping upstream of nuclear TDP-43 loss (with partial CHMP2B knockdown mitigating ESCRT-III NPC defects in Keeley et al. 2024 PMID:39709457); this subunit-resolved hypothesis tests selective nuclear-import blockade without ablating essential membrane repair."
    ),
    "C015": (
        "SCFD1 (ENSG00000092108) and G2E3 (ENSG00000092140) span the genome-wide significant human ALS chr14q12 GWAS locus, where risk allele rs229143-A shows opposite-direction SCFD1 expression associations between iPSC motor-neuron eQTLs (PMC12919128) and stimulated/resting iPSC-microglia colocalization (PMID:43045849; Brain Catalog PMID:36243988) alongside TDP-43-regulated G2E3 Intron-1 cryptic polyadenylation. "
        "Because G2E3's Alu-derived cryptic exon fails 0-mismatch transcriptome alignment safety, deep/pan SCFD1 knockdown is catastrophically lethal in post-mitotic human neurons (PMID:34031600, excluding deep/pan SCFD1 knockdown), and net sporadic ALS treatment direction remains open, this hypothesis tests allele-specific motor-neuron and microglial secretory dissection."
    ),
    "C016": (
        "FBXL5 (ENSG00000118564) is a dual-cofactor iron- and oxygen-sensing SCF E3 ubiquitin ligase subunit (PDB 3V5Z / PDB 6VCD, PMID:32126207) that recruits iron-regulatory protein IRP2 (IREB2) when cytosolic iron is replete. "
        "Because TDP-43 loss induces 3'-UTR lengthening across FBXL5 and IREB2 while postmortem neuronal TFRC/IREB2 are depleted and glial FBXL5 rises, this bidirectional sensor-probe hypothesis resolves functional neuronal iron starvation vs. overload before any lead chemistry."
    ),
    "C017": (
        "CHIT1 (ENSG00000133063), GPNMB (ENSG00000136235), CHI3L1, and CHI3L2 are microglial/astroglial chitinase and endolysosomal glycoproteins showing individual symptomatic-ALS vs control associations across antemortem CSF proteomics and case-control studies. "
        "Human genetic null homozygosity (CHIT1 rs3831317) and protective lysosomal function (GPNMB) position this fixed four-protein panel and its proposed symptomatic staging, ALS-Glia enrichment, and treatment-response uses as candidates for prospective validation rather than inhibition targets."
    ),
    "C018": (
        "Complement C1q (encoded by microglial C1QA/C1QB/C1QC, ENSG00000173372) initiates classical synaptic pruning and undergoes C3-independent neuronal uptake into ribonucleoprotein complexes. "
        "Distinct from systemic C3/C5 complement blockade, this exploratory hypothesis tests whether CNS-restricted, half-life-extended intrathecal C1q blockade protects vulnerable motor synapses without depleting systemic serum C1q or protective spinal C-boutons."
    ),
    "C019": (
        "JAK1 and TYK2 mediate pro-inflammatory microglial interferon and cytokine signaling (IL-6, IFN-alpha, IL-23), whereas neuronal JAK2 supports survival and peripheral JAK2 governs thrombopoiesis. "
        "Separating oral baricitinib (2-4 mg daily, limited by low CSF penetration and thrombosis risk) from untested brain-penetrant, JAK2-sparing TYK2-selective or dual TYK2/JAK1 inhibitors, this hypothesis tests whether CNS-selective neuroimmune blockade attenuates microglial toxicity without inducing VCAM1+ reactive astrocytes (PMID:36303069) while preserving cell-autonomous neuronal TBK1-IFN-beta-PSMB8 monomeric TDP-43 clearance (PMID:42834122)."
    ),
    "C020": (
        "Apilimod (CHEMBL4297643; clinical dimesylate salt AIT-101) is a potent lipid kinase inhibitor of endolysosomal PIKfyve (ENSG00000115020), which synthesizes PI(3,5)P2 to regulate autophagosome-lysosome fusion and unconventional secretory clearance. "
        "Because continuous PIKfyve inhibition triggers neuronal ClC-7 vacuolation and +PI(3)P–LRRK2/CASM stress in preclinical models, while separate continuous clinical regimens reported exploratory blood or CSF NfL/GFAP increases alongside C9orf72 CSF poly(GP) reduction, this hypothesis tests whether intermittent pulsed dosing can uncouple net intracellular clearance from endolysosomal stress."
    ),
    "C021": (
        "Icerguastat (Sephin1, CHEMBL2365743) is a chlorobenzylidene aminoguanidine small molecule originally proposed to prolong protective eIF2alpha phosphorylation by selectively inhibiting the stress-inducible phosphatase cofactor PPP1R15A (GADD34). "
        "Its ALS hypothesis tested whether oral dosing could attenuate endoplasmic reticulum proteotoxic stress and slow bulbar/limb progression."
    ),
    "C022": (
        "DNAJB2 (ENSG00000135924, HSJ1) encodes a neuronal Hsp40 co-chaperone with two alternatively spliced isoforms: cytosolic DNAJB2a (ENST00000392086), which clears misfolded ubiquitylated TDP-43, and intron-9-retaining ER-prenylated DNAJB2b, with recessive human loss-of-function mutations (OMIM 614881) causing distal motor neuropathy and juvenile ALS. "
        "Backed by human cortical oligodendrocyte, Ruf 2026 TDP-43-low neuronal, cervical spinal cord, and C9-FTD cortical homogenate DIA loss (with a nominal synaptosomal trend), this hypothesis benchmarks AAV-DNAJB2a cDNA augmentation against lead Pass-Clean internal intron-9 ISS/IPA-competition Window #1 chr2:219285574-219285591(+) (max AVI=24.58, sparing the 3' splice site and mature DNAJB2b ERAD)."
    ),
    "C023": (
        "YKT6 (ENSG00000106636) encodes an autoinhibited Longin R-SNARE required for ER-to-Golgi and autophagosome membrane fusion that harbors an exome-wide rare human ALS missense risk variant (p.Tyr64Cys, rs138273846, PMID:41917433) whose homozygosity causes human neurodevelopmental disease via partial LoF disrupting autophagic flux (PMID:38522068), alongside TDP-43 3'-UTR lengthening and PTAR1 Exon-2 skipping. "
        "Because YKT6 LoF is pathogenic and YKT6/STX5/NSF are pan-essential (DepMap Chronos=-1.546), inhibition is strictly contraindicated and EALS-023 is scoped solely to positive autophagy-fusion restoration / Cys195-retaining Longin stabilization."
    ),
    "C024": (
        "Pegcetacoplan is a subcutaneously administered ~43.5 kDa PEGylated cyclic peptide inhibitor of central complement component C3 (ENSG00000125730) that blocks classical, lectin, and alternative C3 convertase cleavage. "
        "Evaluated clinically in the 249-patient Phase 2 MERIDIAN trial (NCT04579666), its ALS hypothesis proposed that systemic C3 inhibition would halt complement-mediated motor axon and neuromuscular junction injury."
    ),
    "S01": (
        "Dexmedetomidine (CHEMBL778) is a potent intravenous alpha-2A adrenergic receptor agonist clinically restricted to intensive-care sedation and anesthesia. "
        "Nominated after rescuing sporadic ALS patient iPSC motor neurons at 2.5 uM in vitro, its repurposing hypothesis proposed neuroprotective adrenergic or imidazoline signaling."
    ),
    "S02": (
        "CuATSM (CHEMBL4297372) is a brain-penetrant copper(II) bis(thiosemicarbazone) complex proposed to deliver bioavailable copper to metal-deficient superoxide dismutase and scavenge peroxynitrite radicals. "
        "Survival rescue in mutant SOD1 rodent models and 2.5 uM human sALS iPSC motor neuron screens motivated testing oral CuATSM in sporadic ALS."
    ),
    "S03": (
        "Mycophenolate mofetil (CHEMBL1456, prodrug of mycophenolic acid CHEMBL866) is a reversible inhibitor of inosine monophosphate dehydrogenase (IMPDH) that blocks de novo guanosine nucleotide synthesis in proliferating lymphocytes. "
        "Nominated from 2.5 uM iPSC motor neuron survival screens and peripheral neuroimmune hypotheses, it was proposed to suppress adaptive immune-mediated motor neuron injury."
    ),
    "S04": (
        "Tamoxifen (CHEMBL83) is a lipophilic selective estrogen receptor modulator that also inhibits protein kinase C and induces autophagic flux at micromolar concentrations in vitro. "
        "Nominated from sporadic ALS iPSC motor neuron survival screens and historical clinical observations, its repurposing hypothesis proposed neuroprotective autophagy or PKC modulation."
    ),
    "S05": (
        "Lonafarnib (CHEMBL298734) and Tipifarnib (CHEMBL289228) are potent small-molecule inhibitors of protein farnesyltransferase (FTase) developed in oncology and progeria. "
        "Their repurposing hypothesis proposed blocking C-terminal CAAX farnesylation to enhance autophagic protein clearance in neurodegenerative proteinopathies."
    ),
    "S06": (
        "SARM1 (ENSG00000004139) encodes the central NAD+-cleaving TIR-domain executioner enzyme of Wallerian axon degeneration, activated post-translationally when distal axonal NMNAT2 depletion raises the NMN/NAD+ ratio and unlocks its autoinhibitory ARM domain. "
        "Backed by rare human ALS gain-of-function variants and low heterozygous pLoF constraint in gnomAD v4, S06 tests oral allosteric ARM–TIR octamer T-lock inhibitors (benchmarked on PDB 7DJT) to silence motor axonolysis without the sub-inhibitory filament activation seen with orthosteric base-exchange prodrugs (PDB 9TZY)."
    ),
    "S07": (
        "Aldesleukin (CHEMBL1201438) is recombinant human interleukin-2 administered subcutaneously at low doses to selectively expand immunosuppressive CD4+CD25+FOXP3+ regulatory T cells (Tregs) via high-affinity IL2RA receptors without activating effector T cells. "
        "Following the MIROCALS Phase 2b trial (NCT03039673, PMID:40354799), which missed unadjusted overall survival (HR=0.81, p=0.33) while showing SAP-prespecified covariate-adjusted conditional survival (HR=0.32 at reference pNfH=0, p=0.007; interaction p=0.0011) and a 48% mortality hazard reduction in the 750–3,700 pg/mL BioVendor ELISA CSF pNfH stratum, S07 tests prospective calibrated biomarker-gated Treg immunomodulation."
    ),
    "S08": (
        "Methylcobalamin (CHEMBL4297672) is the active coenzyme form of vitamin B12 required by methionine synthase to remethylate neurotoxic homocysteine and sustain neuronal transmethylation. "
        "Validated in the early-window (<=12m onset) Phase 3 JETALS trial (NCT03548311, N=129 FAS, PMID:35532908) and approved broadly for ALS functional slowing in Japan on Sept 24, 2024 (Rozebalamin 50 mg IM 2x/wk), it serves as a regional standard-of-care benchmark whose negative live-imaging screen readout highlights plausible Co-C photolysis risk."
    ),
    "S09": (
        "Censavudine (TPN-101, CHEMBL124363) is an oral nucleoside reverse transcriptase inhibitor of endogenous LINE-1 retrotransposons, which become derepressed upon nuclear TDP-43 loss in the ~13.4–13.5% cortical ALS-TE molecular subtype. "
        "Selected in May 2025 for the Phase 2/3 HEALEY ALS Platform Trial following mixed C9orf72-ALS/FTD Phase 2a biomarker and vital-capacity signals (NCT04993755), this hypothesis tests living-CSF ORF1p/L1HS biomarker-stratified LINE-1 RT inhibition and post-mitotic neuronal triphosphorylation in sporadic ALS-TE."
    ),
    "DN-01": (
        "ATG4B (ENSG00000168397) encodes the primary mammalian cysteine protease (PDB 2Z0D) that primes pro-LC3B and recycles lipidated LC3-II to sustain neuronal autophagosome biogenesis. "
        "Nuclear TDP-43 depletion unmasks a frame-truncating cryptic exon after Val319 that deletes the C-terminal LC3-interacting region and depletes CNS ATG4B protein; intrathecal steric splice-switching aims to restore autophagic proteostasis in motor neurons."
    ),
    "DN-02": (
        "KALRN (ENSG00000160145) encodes Kalirin, a dual-RhoGEF synaptic scaffold whose full-length Kalirin-12/DuET isoforms carry a C-terminal serine/threonine kinase domain regulating dendritic spine stability. "
        "TDP-43 loss induces MANE Select KALRN-226 intron-53 cryptic-exon inclusion across C9orf72-FTD/ALS cortex (with published cortical iNeuron 2'-MOE/PS ASO and FTD-MND BaseScope validation, PMID:42234776) that truncates the C-terminal kinase while sparing Kalirin-7; steric splice blockade tests whether adult spinal motor-neuron penetrance supports motor rescue."
    ),
    "DN-03": (
        "PTPRT (ENSG00000196090) encodes a CNS-restricted receptor protein tyrosine phosphatase that stabilizes trans-synaptic Neuroligin/Fyn adhesion complexes (PMID:19816407) while dephosphorylating STAT3 Tyr705 (PMID:17360477). "
        "Multi-cohort screening revealed Ribo-seq and C9-FTD cortical homogenate protein depletion (alongside null synaptosomal DIA and FDR-non-significant CSF ectodomain trends); this hypothesis tests cellular origin and net functional balance (synaptic adhesion vs. pSTAT3 dephosphorylation) at its published 737-base Intron-26 5'-extended exon (chr20:42098553-42099289(-), predicted codon-10 TAA NMD candidate, DOI:10.1186/s44477-025-00013-w)."
    ),
    "DN-04": (
        "CELF5 (ENSG00000161082) encodes a brain- and motor-system-restricted CUGBP Elav-like RNA-binding factor that regulates neuron-specific alternative splicing. "
        "Depletion of nuclear TDP-43 induces inclusion of a conditional 108-bp nonsense-mediated-decay cryptic exon. Differential CELF5 splicing is also reported at LeafCutter cluster chr19:clu_25763_+ (Bye 2025 Supplementary Table 6) in Australian ID-MND sporadic ALS patient iPSC motor neurons, where unreported cluster coordinates leave overlap with this specific junction unresolved; intrathecal steric splice-switching aims to prevent secondary RNA-processing collapse downstream of TDP-43 loss."
    ),
    "DN-05": (
        "PRUNE2 (ENSG00000106772) encodes a large BNIP2-homology neuronal protein whose C-terminal BCH domain is homologous to RhoA-inhibiting BNIP2-XL in cell-line models (PMID:18445682). "
        "Identified as the sole TDP-43 cryptic-splicing candidate significantly depleted across 55-um human ALS cervical anterior-horn MN-niche Visium spots alongside C9-FTD synaptosomal protein loss, this hypothesis tests resolving and sterically rescuing its Exon 11–12 mis-spliced junction."
    ),
    "DN-06": (
        "PFKP (ENSG00000067057) encodes the platelet isoform of phosphofructokinase-1, a glycolytic gatekeeper partitioning neuronal glucose between ATP generation and the antioxidant pentose phosphate pathway (PPP, PMID:19448625). "
        "Because its TDP-43-regulated exon is an endogenous GENCODE NMD poison exon (ENSE00004576209) with >10% inclusion in control human motor cortex and spinal cord (PMID:41332610 [PREPRINT]), steric blockade tests whether rescuing synaptic PFKP aids bioenergetics without bystander PPP NADPH/glutathione depletion."
    ),
    "DN-07": (
        "TRAPPC12 (ENSG00000171853) encodes an outer subunit of the TRAPPIII tethering complex involved in ER-to-Golgi transport and autophagosome assembly (recessive PEBAS OMIM 617669) upstream of YKT6. "
        "Gene-level TDP-43 Ribo-seq loss, long-read BambuTx8770 confirmation that the 721-bp cryptic exon (+42.0% in TDP-43-KD) functions as an internal 13-exon cassette, and an unlocalized sALS iPSC-MN TRAPPC12 splice cluster (chr2:clu_29117_+ in Bye 2025 Supplementary Table 6; coordinates unreported) accompany high basal control inclusion (82.9% TDP+ vs. 34.0% non-TDP baseline, PMID:41120751; isoform-resolved full-length protein loss unverified). Steric dual-site 3'-splice-site blockade via lead Pass-Clean Window #3 at chr2:3457781-3457800(+) tests whether selective full-length trafficking rescue is achievable."
    ),
    "DN-08": (
        "ELK1 (ENSG00000126767, non-PAR Xp11.23) encodes an ERK-responsive ETS transcription factor with compartment-dependent roles: nuclear SRF co-activation supports neuronal survival, whereas dendritic ELK1 translation promotes apoptosis. "
        "TDP-43 loss derepresses a 3.90-kb terminal 3'-UTR extension that increases neuronal ELK1 protein (PMID:41120751). With RNase H1 gapmers excluded on constrained off-target hits (Window #1: CTNNB1/GTF3C1/XPO4), Pass-Clean 19-nt steric distal-PAS/DSE Window #3 at chrX:47631600-47631618(-) (0/9 direct PAS hexamer overlap, requiring 3'-RACE) benchmarks against cytoplasmic 3'-extension siRNA with Exon 1-6 counter-screens to resolve net functional direction."
    ),
    "DN-09": (
        "DLGAP1 (ENSG00000170579, GKAP) encodes a core postsynaptic density scaffold linking glutamate receptor-associated PSD-95 complexes to Shank cytoskeleton assemblies. "
        "TDP-43 cryptic-polyadenylation discovery identified a pathology-selective 5'-UTR Intron-2 alternative last exon (17/926 TDP+ vs. 0/750 non-TDP NYGC libraries, PMID:41120751) paired with C9-FTLD bulk reduction and inconclusive C9-FTD O14490-6 isoform-group DIA trends; steric 3'-splice-site blockade tests rescuing distal-promoter scaffold expression."
    ),
    "DN-10": (
        "DPP6 (ENSG00000130226) encodes a catalytically inactive S9B dipeptidyl-peptidase homolog (PDB 1XFD 3.00A homodimer: Ser->Asp712 in GKDYGG, PMID:15476821) that assembles with somatodendritic Kv4.2 A-type potassium channels to regulate dendritic excitability. "
        "Identified as the top downregulated untargeted protein in Emory ALS CSF DIA proteomics alongside cortical synaptosome depletion (with MS2-TMTpro omnibus discordance pending PRM bridging), it serves as a pre-validation candidate fluid marker of somatodendritic attrition."
    ),
    "DN-11": (
        "DPP10 (ENSG00000175497) encodes a catalytically inactive neuronal Kv4 potassium-channel auxiliary subunit paralogous to DPP6 (canonical UniProt Q8N608: Ser->Gly651 in GKGYGG [796 aa]; isoform Q8N608-3: Gly655 [800 aa]; gnomAD v4.1.1 LOEUF=0.365) that governs somatodendritic A-type current gating. "
        "Co-depleted with DPP6 in Emory ALS CSF DIA proteomics and primary motor cortex excitatory neurons (with MS2-TMTpro omnibus and WashU non-parametric caveats), it serves as a pre-validation candidate fluid marker of somatodendritic attrition."
    ),
    "DN-12": (
        "CFL1 (ENSG00000172757) encodes cofilin-1, a pan-essential actin-severing protein showing LIMK1-associated Ser3 hyperphosphorylation (inactivation) in postmortem sporadic ALS spinal motor neurons and TDP-43 aggregation in experimental models (Jagaraj et al. 2026, PMID:41804798; opposite in phosphorylation state to dephosphorylated cofilin rods). "
        "Consistently elevated as unmodified pan-CFL1 across antemortem ALS CSF DIA (and corroborated in overlapping Emory TMTpro, surviving erythrocyte/platelet lysis OLS controls) while cellularly pan-essential, CFL1 serves as a pre-validation candidate fluid cytoskeletal injury marker requiring pSer3-vs-total isoform assay bridging."
    ),
    "DN-13": (
        "MAOB (ENSG00000069535) encodes outer-mitochondrial-membrane monoamine oxidase B, an H2O2-generating flavoprotein predominantly expressed in astrocytes. "
        "Nominated from postmortem spinal spatial transcriptomic and cortical homogenate increases, its therapeutic hypothesis proposed irreversible MAO-B inhibition (rasagiline/selegiline class, NCT01879241) to curb glial oxidative stress in ALS."
    ),
    "DN-14": (
        "PMX 205 (ALS-205, PubChem CID:6918845; completed subcutaneous Phase 1a/1b ACTRN12622000927729 incl. N=8 ALS single-dose Ph1b) is a cyclic hexapeptide orthosteric intrahelical Site-2 antagonist of the complement C5a receptor C5aR1 (ENSG00000197405; analog PMX-53 resolved in PDB 6C1R, PMID:29867214, distinct from extrahelical allosteric avacopan CHEMBL3989871). "
        "Identified as a sub-FDR survival candidate (#9/107, q=0.070 in monocultures without exogenous C5/C5a) without a completed human C5aR1 ALS efficacy trial, this exploratory hypothesis tests whether selective C5aR1 blockade acts on-target in MN-microglia co-cultures despite negative upstream C5/C3 ALS trials (PMID:39960672)."
    ),
    "DN-15": (
        "Lamotrigine is an oral phenyltriazine voltage-gated Na+ channel blocker that stabilizes presynaptic membranes and inhibits pathological glutamate release. "
        "Resurfacing as a nominal survival hit in sporadic ALS iPSC motor neuron screening, its repurposing hypothesis proposed attenuating glutamatergic motor hyperexcitability in human ALS (PMID:7906190, PMID:12807386)."
    ),
    "DN-16": (
        "Dolutegravir is an HIV-1 integrase strand-transfer inhibitor evaluated clinically within fixed-dose Triumeq (alongside abacavir/lamivudine, NCT05193994) to suppress endogenous retroviral HERV-K expression implicated in TDP-43 pathology. "
        "Nominated from nominal in vitro iPSC motor neuron survival screening, its hypothesis proposed antiretroviral suppression of retroelement neurotoxicity in unstratified ALS."
    ),
    "DN-17": (
        "Acetylcysteine (N-acetylcysteine) is a thiol-donor prodrug of intracellular glutathione and a scavenger of reactive oxygen species that reaches micromolar human CSF levels at high doses (70 mg/kg oral BID, PMID:25765302). "
        "Following an underpowered 50 mg/kg/d subcutaneous ALS survival trial (HR=0.74 [0.41–1.33], PMID:7763202) and sub-FDR 2.5 uM iPSC motor neuron survival screening, this exploratory hypothesis tests whether high-dose CNS-penetrant NAC restores neuronal glutathione beyond extracellular media thiol buffering."
    ),
    "DN-18": (
        "Coenzyme Q10 (ubiquinone) is an inner-mitochondrial-membrane electron carrier between Complexes I/II and Complex III that also acts as a lipid-soluble antioxidant. "
        "Nominated from marginal survival extension in sporadic ALS iPSC motor neuron screening, its hypothesis proposed high-dose oral supplementation to rescue motor neuron bioenergetics and lipid peroxidation (NCT00243932, PMID:19743457)."
    ),
    "DN-19": (
        "L-Serine is an obligate substrate of serine palmitoyltransferase proposed to competitively suppress neurotoxic 1-deoxysphingolipids in sporadic ALS, whereas specific gain-of-function SPTLC1/SPTLC2 ALS variants impair ORMDL feedback and motivate a proposed prospective genetic/sphingolipid screening safeguard (PMID:34059824; PMID:43025655). "
        "Because fixed 2.5 uM library screening adds only +0.625% atop ~400 uM basal media L-serine and zero randomized placebo-controlled sporadic ALS trials have completed as of Dec 2026 (NCT01835782; NCT03580616), this exploratory hypothesis tests physiological low-serine dose-response and biomarker-monitored supplementation."
    ),
    "L01": (
        "CGAS (ENSG00000164430, UniProt Q8N884) encodes cyclic GMP-AMP synthase, the upstream cytosolic DNA sensor activated by TDP-43-triggered mitochondrial DNA leakage (PMID:33031745) and nuclear DNA damage/retroelement cDNA to synthesize 2'3'-cGAMP and engage STING1; it is hypothesized to spare cGAS-independent neuronal TBK1-STING-IFN-beta-PSMB8 clearance of monomeric TDP-43 pending direct cGAS knockdown testing (PMID:42834122). "
        "Anchored by covariate-adjusted spinal cord ALS-Glia upregulation, human loss-of-function tolerance (gnomAD v4.1.1 LOEUF=1.231), and 2.41A active-site crystal structures (PDB 6MJW, PMID:31113940), this exploratory hypothesis tests brain-penetrant human-selective active-site cGAS inhibition across sporadic and C9orf72 ALS microglia-motor neuron co-cultures against microgliosis confounding, human-mouse pocket divergence, and co-sensor IFI16 redundancy."
    ),
    "L02": (
        "NADSYN1 (ENSG00000172890, UniProt Q6IA69) encodes glutamine-dependent NAD+ synthetase (PDB 6OFB, 2.84A octamer, PMID:31911602), which catalyzes the terminal de novo biosynthesis and Preiss-Handler amidation of NaAD to NAD+ upstream of SARM1 axonolysis, with bi-allelic loss of function causing congenital NAD deficiency (VCRL3, OMIM 618845, PMID:31883644). "
        "With zero independent human CNS protein replications after raw-only proteomics quarantine, this exploratory hypothesis tests covariate-adjusted NYGC motor cortex RNA loss, Brown 2022 TDP-43-induced Intron-15 retention upstream of Exon 16 (6 catalytic NaAD+/AMP contacts in PDB 6OFB), GSE315972 BA46 Iso-Seq, Dargan TDP-43 knockdown compartment RNA, and Tian CRISPRi sensitivity, pending direct human sporadic ALS spinal motor-neuron protein and splicing verification under low-nicotinamide conditions against NAMPT-to-NMNAT2 salvage redundancy."
    ),
    "L03": (
        "CYFIP2 (ENSG00000055163, UniProt Q96F07) encodes an extremely constrained subunit of the Rac1-regulated WAVE regulatory complex (gnomAD v4.1.1 pLI=1.000, LOEUF=0.249, mis_z=8.30; autosomal dominant DEE65 OMIM 618008, PMID:29534297; paralog CYFIP1 WRC PDB 3P8C, PMID:21107423) governing dendritic and axonal actin remodeling. "
        "Backed by severe TDP-43 knockdown translation collapse (Brown Ribo-seq), independent protein depletion across iNeurons and FTLD-TDP cortex (raw-only Spiteri 2025 PXD062542 excluded from evidence grading; Munich BA6 premotor cortex null under an insensitive anatomical bulk ceiling), plus lumbar spinal ventral horn Visium depletion, this exploratory hypothesis tests NMD-blocked cryptic-junction mapping and steric splice rescue against reciprocal CYFIP1 paralog upregulation and dosage bounds."
    ),
    "L04": (
        "DNAJC7 (ENSG00000168259, UniProt Q99615) encodes the Hsp40/J-domain co-chaperone TPR2 (three tetratricopeptide repeats plus a C-terminal J-domain) that hands misfolded clients between Hsp70 and Hsp90, with rare heterozygous truncating and missense variants conferring exome-wide ALS risk (Farhan 2019 PMID:31768050; Hop et al. 2026 PMID:41917433; Elmaleh 2026 PMID:41531269). "
        "This exploratory gene-augmentation hypothesis tests whether graded intrathecal ssAAV restoration of wild-type DNAJC7 (494 aa) clears TDP-43 proteotoxic stress in both variant carriers and sporadic motor neurons without triggering J-domain stoichiometry toxicity."
    ),
    "L05": (
        "CFAP410 (C21ORF2, ENSG00000160226, UniProt O43822) encodes a compact 256-amino-acid ciliary basal-body and DNA-damage-response adaptor that partners with NEK1 to maintain primary cilia and genome stability. "
        "Backed by replicated GWAS and ultra-rare loss-of-function ALS genetics, this exploratory hypothesis tests whether titrated intrathecal CpG-free single-stranded AAV delivery of the 768-bp CFAP410 coding sequence rescues motor-neuron ciliary and DNA-repair defects within recessive ciliopathy and p.V58L protein-stabilization dosage limits."
    ),
    "L06": (
        "TBK1 (ENSG00000183735, UniProt Q9UHD2) encodes a 729-amino-acid serine/threonine kinase governing OPTN/p62 mitophagy, RIPK1 T189 necroptosis restraint, and innate interferon signaling, where heterozygous loss-of-function variants cause ALS/FTD and lower brain TBK1 protein causally increases sporadic ALS risk. "
        "Because kinase inhibition is genetically contraindicated and unstratified RIPK1 inhibition failed in Phase 2 HIMALAYA, this exploratory pre-safety-clearance hypothesis tests whether strictly neuron-restricted physiological single-stranded AAV delivery of the 2,187-bp TBK1 coding sequence rescues motor-neuron pathology independently of neuronal IFNAR loss without provoking glial interferon toxicity."
    ),
    "L07": (
        "KCNMA1 (ENSG00000156113, UniProt Q12791-1) encodes the pore-forming alpha subunit of the large-conductance calcium- and voltage-activated potassium (BK) channel that shapes motor-neuron repolarization and undergoes TDP-43-dependent Exon-1 alternative polyadenylation across human neuronal knockdown models (Bryce-Smith 2025 PMID:41120751; experimental cryo-EM PDB 9JO3/9JO4 PMID:39947888). "
        "With pan-neuronal Exon-1 PAS ASOs and pan-alpha vascular openers deprioritized on constitutive baselines, bidirectional channelopathy ceilings, and human headache provocation, this exploratory hypothesis tests whether CNS beta4-selective BK modulation can safely normalize motor-neuron excitability after direct TDP-43-depleted MN electrophysiology establishes polarity."
    ),
    "L08": (
        "ACTL6B (BAF53b, ENSG00000077080, UniProt O94805) encodes a neuron-enriched SWI/SNF (nBAF) chromatin-remodeling subunit whose loss of nuclear TDP-43 inserts a 69-nt/89-nt cryptic exon inside an antisense FLAM_C Alu monomer between Exons 4 and 5 (+23 aa after Pro123; paralog PDB 9UXC/6LTJ/7VDV), triggering severe neuronal RNA and protein depletion alongside reciprocal ACTL6A upregulation in TDP-43 knockdown models and human ALS motor cortex. "
        "This exploratory hypothesis tests whether resolving nBAF loss-of-function versus +23-aa gain-of-function via a three-arm genetic and non-tryptic proteomics gate justifies tackling the FLAM_C Alu repeat trap and Roche/UCL patent space while sparing essential ACTL6A."
    ),
    "L09": (
        "INSR (ENSG00000171105, UniProt P06213-2) encodes the neuron-dominant short insulin receptor isoform INSR-A (-Exon 11; 3.60 Å cryo-EM PDB 8VJB bound to four IGF-2 chains, PMID:38521788) that mediates insulin and paracrine IGF-2 neurotrophic signaling and undergoes direct TDP-43-dependent 112-nt NMD cryptic splicing between Exons 6 and 7 in cortical ALS and neuronal knockdown models. "
        "This exploratory hypothesis tests whether IGF1R-sparing 3'SS cryptic-exon suppression restores phospho-IR/AKT trophic signaling after resolving reciprocal IGF1R buffering, single-MN lumbar splicing amid oligodendrocyte dilution, peripheral metabolic ceilings, and UCL U7 prior art."
    ),
    "L10": (
        "TMEM175 (ENSG00000127419, UniProt Q9BSA9; open/closed cryo-EM PDB 7UNL/7UNM PMID:35608336) encodes a lysosomal K+ and proton-activated H+ leak channel (LyPAP, Hu 2022 PMID:35750034) anchored by Wingo 2025 brain PWAS/SMR causality (Z=-4.2759, SMR p=0.00261, HEIDI p=0.459), Parkinson's lysosomal deficiency biology (Jinn 2017 PMID:28193887), and a Brown 2022 TDP-43 Exons 2-4 skipping junction chr4:932540-951207(+). "
        "This exploratory hypothesis tests whether lysosomal pH-windowed TMEM175 restoration or allosteric activation rescues neuronal lysosomal homeostasis after resolving chr4p16.3 DGKQ fine-mapping competition (0 multi-ancestry MESuSiE fine-mapped brain cis-pQTLs vs DGKQ PIP=0.9999), null lumbar/single-MN human replication, and ubiquitous LyPAP alkalinization liability."
    ),
}
