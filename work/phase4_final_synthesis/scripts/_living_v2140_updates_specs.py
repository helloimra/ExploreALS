"""ExploreALS v2.14.0 atomic Living Research Log entries (UPD-2026-12-17-01 through UPD-2026-12-17-04)."""
from __future__ import annotations

V2140_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-17-01",
        "date_iso": "2026-12-17",
        "release_tag": "v2.14.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "EALS-060;EALS-001;EALS-002;EALS-055",
        "decision_impact": (
            "Admits single-gene ACTL6B (EALS-060) into Tier 3 Exploratory Discovery for FTO-differentiated "
            "69-nt cryptic-exon splice rescue, bounded by Roche ASO patent WO2023104693, non-TDP-43 "
            "baseline leakiness, reciprocal ACTL6A swap biology, and paralog selectivity."
        ),
        "headline": "ACTL6B Added in Tier 3: 69-nt Exon, Roche FTO & ACTL6A Gate",
        "prior_state_or_assumption": (
            "Prior log UPD-2026-12-01-02 recorded Koide 2026 RT-qPCR detection of the ACTL6B cryptic "
            "exon in ALS cortex without full single-gene structural, paralog, postmortem proteomics, "
            "or patent-FTO adjudication."
        ),
        "new_evidence_or_revision": (
            "(1) 69-nt In-Frame Insertion, Protein Collapse & nBAF Geometry: GENCODE v46 ENST00000160382.10 "
            "places ACTL6B (ENSG00000077080; GTEx BA9 66.83 vs Heart 0.00 TPM; Yadav PMID:36731429 MN 27.24 CPM, "
            "4.26x all-10 non-neuronal / 14.99x mature glia-vascular; OMN-enriched recount3 G026 +2.66 q=0.038, GSE93939 author counts +1.63) cryptic exon "
            "chr7:100650575-100650643(-) between Exons 4 and 5 after 369-nt Phase-0 CDS (+23 aa after Pro123; "
            "Brown MOESM11 prints a merged 88-nt [89-nt 1-based] span absorbing a 2.2% minor 3'SS 100650663). "
            "Zero human ACTL6B PDBs exist; AF-O94805-F1 (mean pLDDT 91.01, Pro123 96.38, Trp124 95.88) and "
            "paralog ACTL6A cryo-EM PDB 9UXC (2.74 Å, PMID:41657245) place conserved Trp128 6.924 Å from ATP. "
            "Brown 2022 (PMID:35197628) measures MOESM11 dPSI=+0.395/+0.426 (source MAJIQ 'FDR'=1.47e-20/"
            "1.36e-19) and MOESM12 RNA -0.544 (adjusted p=6.18e-27), matched by GSE296716 12h total RNA readcount "
            "log2FC -0.982 (PMID:41120751; mechanism of mRNA drop despite 0 PTCs unresolved), neuronal protein "
            "loss in Kozareva 2025 preprint (-1.702 adj. p=3.22e-7, PMID:41256508) and peer-reviewed Scialo "
            "2025 Neuron PXD058981 (-0.917 KD n=2 vs 3; -1.006 seeded, PMID:40157355), NYGC M1 (74/174 vs 5/32, "
            "adjusted OR=4.059 p=0.00946; 0/7 SOD1/FUS; 0/44 lumbar controls), and Koide 2026 (3.85x p=0.0303, "
            "PMID:41121980). "
            "(2) FTO, Leakiness & Paralog Bounds: Roche WO2023104693 preempts canonical ASO FTO. NYGC "
            "Frontal SOD1/FUS (2/5 = 40.0%) and M1 controls (15.6%) show baseline leakiness, while bulk "
            "C9-FTLD (-0.091 p=0.64), Spillman homogenate (-0.327 BH-adjusted p=0.322, PMID:42789089), "
            "and Miedema FTLD-TDP-C (0.000 p=1.0, PMID:40713859) proteins are flat. Dual Mendelian "
            "DEE76/IDDCA (Bell 2019 PMID:31031012; gnomAD v4.1.1 LOEUF=0.964, missense Z=3.96) and reciprocal "
            "ACTL6A surge (+0.882 i3N; Spillman RNA +0.686; essential LOEUF=0.178) gate rescue."
        ),
        "portfolio_and_gate_consequence": (
            "Adds EALS-060 (ACTL6B) in Tier 3 Exploratory Discovery (4 hurdles; 0 tier changes to "
            "EALS-001 through EALS-059) and stages Tier-A DS_PDB_ACTL6B_BAF (AF-O94805-F1 + paralog 9UXC)."
        ),
        "primary_sources": (
            "PMID:31031012;PMID:35197628;PMID:36731429;PMID:40157355;PMID:40713859;PMID:41120751;"
            "PMID:41121980;PMID:41256508;PMID:41657245;PMID:42789089;WO2023104693"
        ),
        "verification_anchor": "RUN-P4-042",
    },
    {
        "update_id": "UPD-2026-12-17-02",
        "date_iso": "2026-12-17",
        "release_tag": "v2.14.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "EALS-061;EALS-001;EALS-002;EALS-055",
        "decision_impact": (
            "Admits single-gene INSR (EALS-061) into Tier 3 Exploratory Discovery (59 to 61 hypotheses "
            "with EALS-060) strictly gated on resolving healthy lumbar acceptor-only background, ubiquitous "
            "metabolic safety, reciprocal IGF1R buffering, and UCL U7 snRNA prior art."
        ),
        "headline": "INSR Exploratory Addition: 112-nt NMD Exon, 8VJB & Lumbar Background",
        "prior_state_or_assumption": (
            "Prior log UPD-2026-12-04-05 noted SMG1-11j NMD stabilization of the INSR cryptic exon in "
            "SH-SY5Y cells without evaluating human INSR-A/IGF-2 cryo-EM PDB 8VJB, postmortem spinal "
            "control background, synaptosome proteomics, or IGF1R buffering."
        ),
        "new_evidence_or_revision": (
            "(1) 112-nt NMD Exon, PDB 8VJB & Cortical Replication: GENCODE v46 ENST00000302850.10 confirms "
            "INSR (ENSG00000171105) cryptic exon chr19:7169720-7169831(-) between Exons 6 and 7 (pre-CE "
            "CDS 1,483 nt, Phase 1) creates a TGA stop at codon 500 (2,409/2,406 nt upstream of last EJC). "
            "Neurons express short INSR-A (-Exon 11; Brown i3N 0/123 Exon-11-inclusion [INSR-B] reads = "
            "100% Exon-11-skipping INSR-A), resolved in 3.60 Å cryo-EM PDB 8VJB (PMID:38521788) bound "
            "symmetrically to four IGF-2 chains (+27 signal-peptide offset; preproreceptor Ser494 maps to "
            "PDB 8VJB Ser467, truncating ahead of the transmembrane/kinase domains). Brown 2022 "
            "(PMID:35197628) shows MOESM11 dPSI=+0.506 (source MAJIQ 'FDR'=1.40e-13), MOESM12 RNA -0.651 "
            "(adjusted p=2.89e-23), and Ribo-seq -1.298 (p=0.0077, adjusted p=0.211), matched by GSE296716 "
            "12h total RNA readcount log2FC -1.589 (PMID:41120751; 12h NTR saturated 0.970 to 0.955), Klim "
            "2019 hMN -0.482 (PMID:30643292), Dargan 2025 Soma -1.473 (PMID:40737092), NYGC M1 (42/174 "
            "[24.1%] vs 1/32 [3.1%], adjusted OR=11.337 p=0.0198; STMN2 OR=4.17), Liu 2019 FANS (7/7 pairs "
            "p=0.0156, PMID:31042469), and Spillman C9-FTD synaptosomes (-0.389 nominal p=0.0110, "
            "BH-adjusted p=0.2336, PMID:42789089). "
            "(2) Lumbar Control Background & Rivals: Healthy NYGC lumbar controls show 9/44 (20.5%, 0/44 "
            "dual) acceptor-only reads matching ALS (28/181 = 15.5%, p=0.66; STMN2 OR=1.25) with 9.2x higher "
            "spinal INSR-B ratio (0.0644 vs 0.0070 M1) scaling with INSR depth (rho=+0.413) and lower RIN "
            "(rho=-0.311). Ubiquitous expression (Spleen 90.9, Pancreas 43.1 vs BA9 9.0 TPM; Yadav PMID:36731429 Endothelial "
            "394.7 vs MN 116.9 CPM; gnomAD v4.1.1 LOEUF=0.576 missense Z=5.83), reciprocal IGF1R rise (Brown "
            "Ribo-seq +0.750; Miedema +0.445 reported q=0.0, PMID:40713859), and UCL WO2023237638A1 gate progress."
        ),
        "portfolio_and_gate_consequence": (
            "Adds EALS-061 (INSR) in Tier 3 Exploratory Discovery (4 hurdles; 59 to 61 hypotheses; 0 "
            "historical archive diffs) and stages Tier-A DS_PDB_INSR_IRA (PDB 8VJB; 68 datasets)."
        ),
        "primary_sources": (
            "PMID:30643292;PMID:31042469;PMID:35197628;PMID:36731429;PMID:38521788;PMID:40713859;"
            "PMID:40737092;PMID:41120751;PMID:42789089;WO2023237638A1"
        ),
        "verification_anchor": "RUN-P4-042",
    },
    {
        "update_id": "UPD-2026-12-17-03",
        "date_iso": "2026-12-17",
        "release_tag": "v2.14.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-059;EALS-006;EALS-003;EALS-005",
        "decision_impact": (
            "Retires the adult human LCM-seq oculomotor IGF2 RNA enrichment claim as artifact-confounded, "
            "segregating it from paracrine IGF2 protein biology, and logs KCNMB4, KCNQ3, KCNC1, and "
            "GABRA1/SYT13 oculomotor excitability bounds without altering portfolio ranks."
        ),
        "headline": "Adult Oculomotor IGF2 LCM-seq RNA Claim Retired; Excitability Bounds",
        "prior_state_or_assumption": (
            "Oculomotor-versus-spinal LCM-seq literature cited IGF2 RNA enrichment alongside KCNMB4, "
            "KCNQ3, KCNC1, GABRA1, and SYT13 resilience markers without read-level INS-IGF2 unmasking "
            "or cross-channel safety synthesis."
        ),
        "new_evidence_or_revision": (
            "(1) IGF2 Adult Human LCM-seq Artifact Closure & Trophic Bounds: Unfiltered recount3 G026 "
            "bigWigs and exhaustive dual-strand raw ENA FASTQ 25-mer scans across GSE93939 (Nichterwitz "
            "2016 PMID:27387371) and GSE115130 (Nichterwitz 2020 PMID:32820007) detect 0/53 runs with "
            "internal IGF2 coding-exon (Exons 2-4) reads (0/5.17M CDS reads vs 49 high-complexity 3'UTR "
            "reads in OMN SRR8602387; 1,299 low-complexity repeat reads in SC SRR8602379; 0 splice "
            "junctions across chr11:2128000-2163000; INS-IGF2 artifact Wernersson 2015 PMID:26220792). "
            "This retires the adult LCM-seq OMN>SC IGF2 RNA claim as artifact-confounded while keeping "
            "paracrine Allodi 2016 IHC protein (PMID:27180807) separate; clinical subcutaneous rhIGF-1 "
            "failed in ALS (NCT00035815, Sorenson 2008 PMID:19029516), and exogenous IGF2/IGF1R carries "
            "mitogenic, hypoglycemia, and IGF2R hypertrophy liabilities. "
            "(2) Oculomotor Excitability Bounds (KCNMB4, KCNQ3, KCNC1, GABRA1/SYT13): Beta4 subunit "
            "KCNMB4 forms an extracellular crown over KCNMA1 (EALS-059) in cryo-EM PDB 6V22 (Tao 2019 "
            "PMID:31815672) supporting CNS beta4-selective BK screening, whereas KCNQ3 heteromerizes "
            "directly with KCNQ2 (EALS-006/EALS-003). Fast-spiking Kv3.1 (KCNC1; cryo-EM PDB 8QUD + AUT5, "
            "Chi 2024 PMID:38514618; mouse ALS agonist Marabita 2025 PMID:40653481) carries bidirectional "
            "LoF/GoF human epilepsy constraint (EPM7/DEE, pLI=1.0, LOEUF=0.333) and lacks spinal TDP-43 "
            "loss proof. GABRA1 sedation limits and SYT13 unproven second-lab human TDP-43 augmentation "
            "rescue plus pituitary/oncology bars (UPD-2026-12-03-04, distinct from Lehmann 2024 "
            "PMID:39097602 LoF vulnerability) hold them off-portfolio."
        ),
        "portfolio_and_gate_consequence": (
            "Adds structural and clinical context to EALS-059, EALS-006, EALS-003, and EALS-005 while "
            "holding IGF2, KCNMB4, KCNQ3, KCNC1, GABRA1, and SYT13 off-portfolio (0 rank or tier changes)."
        ),
        "primary_sources": (
            "NCT00035815;PMID:19029516;PMID:26220792;PMID:27180807;PMID:27387371;PMID:31815672;"
            "PMID:32820007;PMID:38514618;PMID:39097602;PMID:40653481"
        ),
        "verification_anchor": "RUN-P4-042",
    },
    {
        "update_id": "UPD-2026-12-17-04",
        "date_iso": "2026-12-17",
        "release_tag": "v2.14.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-017;EALS-013;EALS-006;EALS-019",
        "decision_impact": (
            "Holds SEMA3A, CACNA1G, PDK4, NPY2R, PPARGC1A, and HSPB1 off-portfolio on primary human "
            "safety and clinical-failure bounds, logs CSF SPP1/B2M/NTNG1 biomarker watches, and reinforces "
            "AD-only scoping of Konig 2026 TYK2 data for EALS-019."
        ),
        "headline": "Human Safety Limits Hold 6 Axes Off-Portfolio; CSF & TYK2",
        "prior_state_or_assumption": (
            "Spinal-vulnerability and oculomotor-enrichment leads (SEMA3A, CACNA1G, PDK4, NPY2R, HSPB1, "
            "PPARGC1A) and CSF candidate markers (SPP1, B2M, NTNG1) had not been systematically bounded "
            "against human on-target toxicity and clinical trial failures."
        ),
        "new_evidence_or_revision": (
            "(1) Human Safety & Clinical Bounds on 6 Off-Portfolio Axes: SEMA3A blockade (De Winter 2006 "
            "PMID:16677822; Venkova 2014 PMID:24918638; ALS muscle GSE215364 flat -0.0012; IBM +0.80 "
            "PMID:39757935) faces cardiac Kv4.3/Brugada (Ieda 2007 PMID:17417650; Boczek 2014 "
            "PMID:24963029), osteopenia (Hayashi 2012 PMID:22522930), and preclinical podocyte dosage "
            "(Reidy 2009 PMID:19906865; indirect anti-NRP1 VEGF-domain MNRP1685A+bevacizumab 54% "
            "proteinuria NCT00954642 PMID:24633809 is VEGF-confounded, not selective SEMA3A blockade). "
            "NPY2R agonist BI 1820237 (NCT04903509, Beetz 2025 PMID:39373311; Augustin 2025 PMID:40619099) "
            "showed 39.0% (n=23) Parts 1+2 monotherapy GI/nausea AEs plus on-target anorexigenic weight "
            "loss, barring ALS cachexia use. CACNA1G (pLI=1.0, LOEUF=0.406, dominant missense SCA42 ataxia; "
            "ulixacaltamide NCT05021991; suvecaltamide NCT05122650 missed ET primary) collides under "
            "pan-Cav3 blockade with OMN-enriched CACNA1H where rare LoF variants link to ALS (Steinberg "
            "2015 PMID:25773295; Rzhepetskyy 2016 PMID:27331657). PDK4 is 14.5x pericyte-enriched (1,450.4 "
            "TPM muscle; DCA MELAS neuropathy NCT00068913 [CT.gov status UNKNOWN; terminated early] "
            "Kaufmann 2006 PMID:16476929 via GSTZ1 Squirewell 2020 PMID:32873593). Pioglitazone "
            "(NCT00690118 Dupuis 2012 PMID:22715372) and arimoclomol (NCT03491462 Benatar 2024 "
            "PMID:38782015; HSPB1) failed ALS efficacy; Hop 2026 (PMID:41917433) exomes are null. "
            "(2) Biomarker Watches & AD Scoping: CSF SPP1 (Dellar q=3.5e-5 PMID:39548852; Trautwig "
            "q=0.012 PMID:40375307) and B2M (q=0.023; MHC-I Nardo 2016 PMID:27379008) remain reactive "
            "biomarkers alongside EALS-017, with NTNG1 (Dellar q=0.046) as a synaptic watch. Bye 2025 "
            "(PMID:41286450) iPSC screening and Konig 2026 AD-TDP-43 TYK2 CRISPR data (PMID:41832177) "
            "remain scoped without altering EALS-013, EALS-006, or EALS-019 tiers."
        ),
        "portfolio_and_gate_consequence": (
            "Locks 6 net-new ClinicalTrials.gov safety/futility benchmarks (284 CT.gov / 309 total "
            "studies) and keeps all evaluated non-splicing vulnerability leads and CSF markers off-portfolio (0 tier changes)."
        ),
        "primary_sources": (
            "NCT00068913;NCT00690118;NCT00954642;NCT03491462;NCT04903509;NCT05021991;NCT05122650;"
            "PMID:16476929;PMID:16677822;PMID:17417650;PMID:19906865;PMID:22522930;PMID:22715372;"
            "PMID:24633809;PMID:24918638;PMID:24963029;PMID:25773295;PMID:27331657;PMID:27379008;"
            "PMID:32873593;PMID:38782015;PMID:39373311;PMID:39548852;PMID:39757935;PMID:40375307;"
            "PMID:40619099;PMID:41286450;PMID:41832177;PMID:41917433"
        ),
        "verification_anchor": "RUN-P4-042",
    },
]
