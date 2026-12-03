"""ExploreALS v2.5.0 Living Research Log entries (UPD-2026-12-03-01 through UPD-2026-12-03-12).

Each entry covers one cohesive scientific or clinical topic (up to 2 sub-findings), concise
headline and summary bounds, and verified primary citations.
"""
from __future__ import annotations

V25_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-03-12",
        "date_iso": "2026-12-03",
        "release_tag": "v2.5.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "EALS-057",
        "decision_impact": (
            "Added ciliary/DNA-repair adaptor CFAP410 (EALS-057) at Tier 3 (#27/57) with 3 mandatory "
            "safety and stoichiometry hurdles; the other 16 evaluated non-portfolio genes remain off-portfolio."
        ),
        "headline": "CFAP410 (EALS-057) Added to Tier 3 After 17-Gene Expansion Review",
        "prior_state_or_assumption": (
            "Recent 2026 exome, MHC-locus, and cryptic-splicing screens nominated 17 non-portfolio single-gene "
            "targets (including EHMT2, CFAP410, UNC13C, CAPN2, and altSFPQ) without modality-symmetric "
            "LD-conditioning, replication-direction, or human CNS polarity adjudication."
        ),
        "new_evidence_or_revision": (
            "(1) Sole Survivor CFAP410 (EALS-057): Replicated European ALS GWAS rs75087725 (p.V58L, beta=+0.4179, "
            "P=2.65e-11, N_eff=69,810, PMID:34873335) and concordant Hop 2026 ultra-rare high-impact pLoF "
            "burden (OR=7.17, P=0.00169, PMID:41917433) align with 3-region NYGC CNS downregulation (cervical cord "
            "-0.428, lumbar cord -0.459, motor cortex -0.348 log2(DESeq2 norm + 1)), compact 768-bp ssAAV coding sequence, "
            "LoF tolerance (LOEUF=1.453), PDB 8AXR (1.50 \u00c5, 60 modeled residues across chains A/B, PMID:39255848), "
            "and AF-O43822-F1 (Val58 pLDDT=94.00); 3 open hurdles remain: recessive ciliopathy biology (PMID:39516462), "
            "p.V58L SCF-FBXO3 hyper-stabilization risk (PMID:32891887), and single-motor-neuron protein confirmation. "
            "(2) Barred 16/17 Targets: Exact-COJO European LD conditioning collapses EHMT2 into MHC Class III BAG6 "
            "rs2077492 alongside high constraint (LOEUF=0.492) and CNS downregulation; UNC13C flips opposite-direction "
            "in replication (OR=0.750, P=0.190; pLoF P=0.439); CAPN2 (AMX0114 NCT06665165, recruiting N=48 as of "
            "Dec 2026) fails replication (P=0.169) and carries embryonic-lethality/LTP risk; altSFPQ 5'-donor "
            "windows block on intron-retention and NMD shunting risk."
        ),
        "portfolio_and_gate_consequence": (
            "Registers EALS-057 (CFAP410, #27/57, Tier 3 Exploratory Discovery, 3 hurdles) behind graded ssAAV "
            "stoichiometry titration and single-motor-neuron protein confirmation while leaving ranks #1-#26 unchanged; "
            "holds EHMT2, UNC13C, CAPN2/AMX0114, and altSFPQ off-portfolio."
        ),
        "primary_sources": "PMID:34873335;PMID:41917433;PMID:39255848;PMID:32891887;PMID:39227882;PMID:39703094;PMID:40933646;PMID:39516462;NCT06665165",
        "verification_anchor": "EV-LIV-009;EV-LIV-010;RUN-P4-011",
    },
    {
        "update_id": "UPD-2026-12-03-11",
        "date_iso": "2026-12-03",
        "release_tag": "v2.5.0",
        "update_category": "CLINICAL_TRIAL",
        "affected_ids": "PORTFOLIO_WIDE;EALS-026",
        "decision_impact": (
            "Published a synchronized 192-trial clinical registry aligned to ClinicalTrials.gov v2 and reviewed "
            "63 active or monitored ALS trials; 0 existing portfolio verdicts changed."
        ),
        "headline": "192-Trial Clinical Ledger Published and 63 ALS Trials Reviewed",
        "prior_state_or_assumption": (
            "Clinical trial statuses, enrollment counts, and completion dates were scattered across dossier prose "
            "without a single machine-readable clinical trials registry synchronized to ClinicalTrials.gov v2."
        ),
        "new_evidence_or_revision": (
            "(1) Synchronized 192-Trial Registry: Compiled a machine-readable clinical trials table synchronized "
            "to ClinicalTrials.gov v2 (192 verified trials as of Dec 2026: 64 active or recruiting, 43 with posted "
            "results, 87 historical trials integrated, and 4 mismatched external trial identifiers corrected). "
            "(2) Monitored Trial Review (63 Trials): Verified recruiting trials AMX0114 (NCT06665165, N=48 as of "
            "Dec 2026), LTX-002 (NCT07660614), and MND-SMART (NCT04302870); active non-recruiting trials FUSION "
            "ulefnersen (NCT04768972) and DAZALS (NCT05407324); not-yet-recruiting NI112 (NCT07906665); completed "
            "unposted PrimeC (NCT05357950); and EALS-026 CuATSM (NCT04082832 status unknown on ClinicalTrials.gov, "
            "no posted results as of Dec 2026)."
        ),
        "portfolio_and_gate_consequence": (
            "Expands public registries from 20 to 21 CSV tables with automated one-to-one ClinicalTrials.gov "
            "cross-checks; EALS-026 remains parked in Tier 4 pending posted Phase 2/3 results, and 0 of 63 "
            "reviewed trials change portfolio tiers."
        ),
        "primary_sources": "NCT06665165;NCT07660614;NCT04768972;NCT05357950;NCT04302870;NCT05407324;NCT07906665;NCT04082832",
        "verification_anchor": "RUN-P4-011",
    },
    {
        "update_id": "UPD-2026-12-03-10",
        "date_iso": "2026-12-03",
        "release_tag": "v2.5.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "PORTFOLIO_WIDE",
        "decision_impact": (
            "Expanded the cohort overlap registry from 8 to 14 verified donor-overlap clusters and locked exact "
            "small-sample permutation floors across shared postmortem, biofluid, and trial pools."
        ),
        "headline": "Cohort Overlap Registry Expanded to 14 Verified Donor Clusters",
        "prior_state_or_assumption": (
            "Eight cohort overlap clusters tracked core NYGC, Pineda, Edinburgh, and Trautwig pools, while "
            "ROSMAP/Banner QTLs, CReATe/Pre-fALS, Ulm/DZNE, Guise nanoPOTS, MIROCALS, and HEALEY shared-placebo "
            "pools lacked formal anti-double-counting records."
        ),
        "new_evidence_or_revision": (
            "(1) Six New Overlap Clusters: Registered ROSMAP/Banner cortical QTLs (Wingo/ter Kuile/Fujita) and "
            "CReATe/Pre-fALS longitudinal biofluids (Dergai PMC12894501/Ran Pre-fALS); added Ulm/DZNE clinical and "
            "autopsy cohorts (Michels/Ruf/Feneberg/Steffke) alongside Guise single-motor-neuron nanoPOTS proteomics "
            "(Pilot 3 vs 3 minimum exact p=0.10; TDP-43 3 vs 2 minimum exact p=0.20, +26.7 yr age gap sharing ALS "
            "#1/#3); locked MIROCALS (PMID:40354799/PMID:42836993 single N=220 cohort) and HEALEY Regimens F/G "
            "shared-placebo pools (126/139 = 90.65% shared placebo, correlation rho=0.5349/0.4471). "
            "(2) Locked Subtype Denominators: Verified O'Neill spinal ALS-Glia-cord at 68.88% donor prevalence "
            "(228/331) versus cortical ALS-Glia 9.24% and ALS-TE 13.53%; paired cortex-cord subtype concordance is "
            "31.58% (84/266 donors)."
        ),
        "portfolio_and_gate_consequence": (
            "Retains all 8 prior overlap clusters while preventing single-center biobanks, shared-placebo arms, "
            "and sub-floor single-motor-neuron proteomics from being counted as independent replications."
        ),
        "primary_sources": "PMID:38183652;PMID:40354799;PMID:42836993;PMID:41020397;PMID:42222887;PMID:40921788",
        "verification_anchor": "RUN-P4-011",
    },
    {
        "update_id": "UPD-2026-12-03-09",
        "date_iso": "2026-12-03",
        "release_tag": "v2.5.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "EALS-019;EALS-053;EALS-017;EALS-043",
        "decision_impact": (
            "Leukocyte deconvolution nullifies whole-blood SIGLEC1 stratification, SomaScan replicates 5/21 CSF "
            "markers while missing MS synaptic targets, and serum cfDNA CpG-island methylation fails nested validation."
        ),
        "headline": "Deconvolution Nullifies Blood SIGLEC1; Biofluid Mimics and cfDNA Reviewed",
        "prior_state_or_assumption": (
            "Peripheral blood RNA clusters, 7,000-aptamer SomaScan biofluid panels, and serum cfDNA methylation "
            "signatures were proposed as living surrogates for CNS glial subtyping and disease progression."
        ),
        "new_evidence_or_revision": (
            "(1) Whole-Blood RNA (GSE234297, 96 ALS vs 48 controls, 45.9% globin): Neutrophil-to-lymphocyte ratio "
            "rises (beta=+0.503, p=0.00142) and drives cluster separation (p=2.2e-11), whereas SIGLEC1 (p=0.526, "
            "unimodal dip p=0.994), IFN-I (p=0.158), C5AR1 (p=0.934), and PARP1 (p=0.116) collapse after 5-lineage "
            "leukocyte deconvolution. "
            "(2) Biofluid SomaScan & cfDNA: Dergai 2026 (PMID:41020397, PMC12894501, 7,287 aptamers, no disease-mimic "
            "control arm) replicates 115/345 plasma and 5/21 CSF markers (NEFL, CHIT1, NEFH, GFAP, GPNMB; 0 longitudinal "
            "CSF ALSFRS-R hits), flags blood-tap CA3 (hemoglobin r=+0.53) and riluzole-confounded KCNIP3, and misses "
            "MS-replicated CHI3L1/UCHL1/NPTX2. Michels 2026 serum cfDNA CpG-island methylation (PMID:42222887, "
            "19 sALS vs 21 neuro-clinic controls) yields 0/24,874 Welch FDR hits, nested AUC=0.600 vs non-nested "
            "AUC=0.997, and CpG-pooled pseudoreplication."
        ),
        "portfolio_and_gate_consequence": (
            "Bars unadjusted blood SIGLEC1, hemolysis-sensitive CA3, riluzole-confounded KCNIP3, and serum cfDNA "
            "CpG-island scores from trial stratification while keeping monocyte-intrinsic early SIGLEC1 and EDTA "
            "non-CpG-island cfDNA explicitly unproven."
        ),
        "primary_sources": "PMID:41020397;PMID:42222887;PMID:41740345",
        "verification_anchor": "RUN-P4-011",
    },
    {
        "update_id": "UPD-2026-12-03-08",
        "date_iso": "2026-12-03",
        "release_tag": "v2.5.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "EALS-054;EALS-001;EALS-002",
        "decision_impact": (
            "Bulk spinal NADSYN1 fails as an Intron-15 splicing proxy, skeletal-muscle HDGFL2-CE plasma leakage "
            "stays unproven, and genome-wide sex-by-diagnosis interactions yield 0 FDR hits."
        ),
        "headline": "Bulk NADSYN1 Fails Intron-15 Proxy; Genome-Wide Sex Interactions Null",
        "prior_state_or_assumption": (
            "Bulk NYGC spinal NADSYN1 depletion was proposed to route EALS-054 specifically to ALS-Ox, skeletal "
            "muscle was proposed as a plasma HDGFL2-CE confounder, and 5 unadjusted genes were proposed as a "
            "sex-stratified therapeutic rule."
        ),
        "new_evidence_or_revision": (
            "(1) NADSYN1 Subtypes & HDGFL2-CE Ceiling: In NYGC spinal cord, apparent ALS-Glia-cord NADSYN1 "
            "depletion collapses under 4-lineage cell-type composition adjustment (cervical cord p=0.325, lumbar "
            "cord p=0.629), cortical ALS-Ox retains residual depression (p=0.0036/0.0079), yet Brown 2022 TDP-43 "
            "KD increases total NADSYN1 RNA (+0.481) opposite to Intron-15 retention (chr11:71484448-71485541(+), "
            "dPSI=+0.4255). Available bulk muscle RNA-seq sets lack splice-junction quantification, keeping "
            "skeletal-muscle HDGFL2-CE leakage (PMID:39757935 inclusion-body myositis histology context) unproven. "
            "(2) Genome-Wide Sex-by-Diagnosis Review: Across NYGC cervical cord, lumbar cord, and motor cortex, "
            "0 genes survive GC-corrected genome-wide FDR<0.05 (CAMTA1 passes a 5-gene panel only in cervical cord "
            "q=0.0180 and fails lumbar, cortex, and Pineda; SYT13 ranks top 27.31% with 80%-power detectable effect "
            "2.282 log2FC; bulk chrY splits KDM5D down vs RPS4Y1/DDX3Y up)."
        ),
        "portfolio_and_gate_consequence": (
            "Retains EALS-054 (#16/57) gated on direct spinal Intron-15 splicing quantification rather than bulk "
            "gene proxies, preserves pan-TDP-43 HDGFL2-CE caution, and rejects unadjusted 5-gene sex-stratified rules."
        ),
        "primary_sources": "PMID:35197628;PMID:39757935;PMID:38568048;PMID:41437053",
        "verification_anchor": "RUN-P4-011",
    },
    {
        "update_id": "UPD-2026-12-03-07",
        "date_iso": "2026-12-03",
        "release_tag": "v2.5.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-031;EALS-030;EALS-001;EALS-005;EALS-006;EALS-050;EALS-043",
        "decision_impact": (
            "Refined MIROCALS shrinkage bounds, SARM1 co-primary intersection-union sizing (N=152 total enrolled), "
            "exploratory CSF NPTX2 qualification across 5 dossiers, thiol QC on EALS-050, and PRO-ACT bias warnings."
        ),
        "headline": "MIROCALS Shrinkage, SARM1 Co-Primary Sizing, and Exploratory NPTX2 Updated",
        "prior_state_or_assumption": (
            "Phase 2/3 power models needed explicit winner's-curse shrinkage for MIROCALS, decoupled-NfL false-go "
            "bounds for SARM1, unified CSF NPTX2 qualification across EALS-005, thiol auto-oxidation QC on EALS-050, "
            "and non-double-counted ANCOVA and PRO-ACT bias calibration."
        ),
        "new_evidence_or_revision": (
            "(1) MIROCALS & SARM1 Co-Primary Sizing: Exact two-look O'Brien-Fleming group-sequential design "
            "reproduces 150 interim and 249 final deaths (80.01% power at HR=0.70; 38/40 bridging agreement gives "
            "83.08% lower 95% confidence bound), but winner's-curse shrinkage cuts final power to 61.75% (HR=0.75) "
            "and 41.73% (HR=0.80); baseline CSF pNfH >3,700 pg/mL (HR=1.37) remains an open risk, and intrathecal "
            "CMV antibody-index readouts (Reiber AI_CMV) require polyspecific measles-rubella-zoster (MRZ) controls. "
            "For SARM1, decoupled NfL-only drops (-30% to -40% without motor unit number estimation [MUNE] rescue) "
            "trigger 96.4-99.97% false-go rates, requiring co-primary intersection-union sizing (exact-t N=152 total "
            "enrolled [64 completers/arm]; harm boundary z=2.9626). "
            "(2) Exploratory CSF NPTX2, External Controls & Thiol QC: Non-TDP-43 SOD1 tofersen blood-up versus "
            "CSF-down divergence (PMID:40781905, PMC12682945) and SomaScan blind spots scope CSF NPTX2 strictly as "
            "exploratory across EALS-001/005/006/030/043; non-double-counted ANCOVA expands ENCALS+NfL enrollment "
            "from 278 to 310 (30% residual-noise share), +1-2 pt PRO-ACT external-control drift inflates Type-I "
            "error to 26.5-94.4% (distinct from FDA-qualified concurrent prognostic covariate adjustment [PROCOVA]), "
            "and thiol auto-oxidation QC is logged on EALS-050 (PMID:23928499)."
        ),
        "portfolio_and_gate_consequence": (
            "Updates EALS-031, EALS-030, EALS-001, EALS-005, EALS-006, EALS-050, and EALS-043 precision gates and "
            "Translational Monographs with zero tier or decision changes."
        ),
        "primary_sources": "PMID:40354799;PMID:42836993;PMID:40781905;PMID:33166726;PMID:23928499;NCT04414345",
        "verification_anchor": "FLAGSHIP-EALS-031;FLAGSHIP-EALS-030;RUN-P4-011",
    },
    {
        "update_id": "UPD-2026-12-03-06",
        "date_iso": "2026-12-03",
        "release_tag": "v2.5.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-001;EALS-002;EALS-006;EALS-022;EALS-056",
        "decision_impact": (
            "UNC13A common 5'-donor off-target windows failed screening (0/5 clean), spinal Unc13a multi-target "
            "context was logged, and DNAJC7/DNAJB2a were standardized on 4.0-4.4 kb CpG-free ssAAV over scAAV."
        ),
        "headline": "UNC13A Common 5'-Donor Window Fails Off-Target Screen; DNAJC7/DNAJB2a Use ssAAV",
        "prior_state_or_assumption": (
            "A common UNC13A 5'-donor steric SSO window (chr19:17642405-17642423(-)) was proposed to block both "
            "128-bp and 178-bp cryptic isoforms, and self-complementary AAV (scAAV) was cited as marginally "
            "feasible for DNAJC7 and DNAJB2a."
        ),
        "new_evidence_or_revision": (
            "(1) UNC13A 5'-Donor Off-Target Failure & Spinal Sufficiency: All 5 windows across chr19:17642405-17642423(-) "
            "and +/-1-2 nt shifts fail 6-tier off-target screening (3 exact 0-mismatch NOX3 hits plus an exonic "
            "DNAL1 match at -2 nt; modeled 2'-MOE Tm=93.43 °C; 5 alternative donors; wild-type AlphaGenome signed "
            "[+0.03%, +1.04%]). Mouse spinal-motor-neuron TDP-43 knockout data (10.64898/2026.09.11.751082, preprint) "
            "show single-target Unc13a rescue alone is insufficient, reinforcing multi-target evaluation alongside "
            "STMN2 and KCNQ2. "
            "(2) ssAAV Standardization: Full regulatory DNAJC7 cassettes (~3.09 kb with 3x miR-183) exceed scAAV "
            "limits and bare DNAJB2a (~1.72 kb) excludes scAAV on TLR9/snapback immunogenicity, standardizing "
            "both on 4.0-4.4 kb CpG-free ssAAV while scoping TfR1-mediated blood-brain barrier enzyme delivery "
            "(PMID:41467650) to mucopolysaccharidosis II (MPS II) rather than adult CNS AAV."
        ),
        "portfolio_and_gate_consequence": (
            "Keeps the 35-window splice registry unchanged (12 promoted leads), preserves Tier 2 leads UNC13A, "
            "STMN2, and KCNQ2 (#1-#3), and standardizes EALS-056 and EALS-022 packaging on CpG-free ssAAV."
        ),
        "primary_sources": "10.64898/2026.09.11.751082;PMID:41467650;PMID:41210171;NCT05633459;NCT04768972",
        "verification_anchor": "FLAGSHIP-EALS-001;FLAGSHIP-EALS-002;FLAGSHIP-EALS-006;RUN-P4-011",
    },
    {
        "update_id": "UPD-2026-12-03-05",
        "date_iso": "2026-12-03",
        "release_tag": "v2.5.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "EALS-001;EALS-002",
        "decision_impact": (
            "Gain-of-function cryptic peptide PKN1-5a1/PKN207 and Guo 2026 RAP1GAP/SYT7 remain off-portfolio "
            "watches pending WT-overexpression-controlled replication and human ALS brain protein proof."
        ),
        "headline": "Cryptic Peptide PKN1-5a1 and Guo 2026 Splicing Hits Held on Watch",
        "prior_state_or_assumption": (
            "A Feb 2026 report (Yang 2026, PMID:41720774) proposed cryptic exon PKN1-5a1 encoding toxic peptide "
            "PKN207 as a gain-of-function TDP-43 target, alongside Guo 2026 (PMID:42234776) RAP1GAP and SYT7 "
            "cryptic splicing hits."
        ),
        "new_evidence_or_revision": (
            "(1) PKN1-5a1 Coordinate & Confound Review: Resolved Yang 2026's published 5-kb coordinate error to "
            "Intron 4 chr19:14450088-14450214(+) (AG/GT), replicated in Rummens 2025 (3 vs 3) and Yang Suppl. Data 4 "
            "Fig. 2B (detectable inclusion [>0] in 60.2% of motor cortex and 51.7% of lumbar cord). Blocking the 5'SS "
            "shunts to an alternative 3'SS still encoding PKN207, whereas shifted 3'SS chr19:14450074-14450092(+) "
            "passes 6-tier off-target and wild-type AlphaGenome safety ([+0.11%, +3.31%]). However, wild-type "
            "full-length PKN1 (AAV-PKFL) overexpression phenocopied toxicity and primary ALS brain protein tissue was "
            "unavailable (tested in 2/6 Alzheimer's hippocampi only; source dataset carries a non-redistributable "
            "CC BY-NC-ND 4.0 license). "
            "(2) Guo 2026 Splicing Watch: Paywalled RAP1GAP shows non-significant Ribo-seq (adjusted p=0.102) and "
            "SYT7 encodes a 90-bp in-frame NMD-escaping exon."
        ),
        "portfolio_and_gate_consequence": (
            "Holds PKN1-5a1, RAP1GAP, and SYT7 off-portfolio (0 new splice windows added) until independent "
            "second-lab human ALS motor-neuron protein and wild-type PKN1-controlled toxicity data are published."
        ),
        "primary_sources": "PMID:41720774;PMID:42234776",
        "verification_anchor": "RUN-P4-011",
    },
    {
        "update_id": "UPD-2026-12-03-04",
        "date_iso": "2026-12-03",
        "release_tag": "v2.5.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "EALS-053;EALS-019;EALS-034",
        "decision_impact": (
            "Added CGAS 9MDC/9C8T Thr321 structural context on EALS-053 and Smeyers 2025 TBK1-KO null ATG4B "
            "context on EALS-034; held LYPLA1, HDAC6, SYT13, and A-005 on watch."
        ),
        "headline": "CGAS 9MDC/9C8T Thr321 Shift Mapped; LYPLA1, HDAC6, SYT13, and A-005 Held",
        "prior_state_or_assumption": (
            "New structural, S-acylation, deacetylase, and cortical-resilience nominations (CGAS 9MDC/9C8T, "
            "LYPLA1/zDHHC23/PARP1, HDAC6, SYT13, and TYK2-JH2 A-005) required primary-source polarity and "
            "structural adjudication."
        ),
        "new_evidence_or_revision": (
            "(1) CGAS, A-005 & ATG4B Updates: High-resolution human CGAS co-crystals 9MDC (1.25 \u00c5, Mn2+, "
            "PMID:39691514) and 9C8T (1.47 \u00c5, Mg2+, PMID:40121343, C-alpha RMSD=0.423 \u00c5) reveal ATP-to-GTP "
            "subpocket relocation contacting human-specific Thr321 (2.624 \u00c5 vs 7.634 \u00c5 in 6MJW; CNS MPO scoring "
            "uses Wager 2010/2016 rather than retracted Rankovic CNS MPO v2), while sALS 2'3'-cGAMP remains unmeasured. "
            "A-005 (NCT07442149, N=135 healthy volunteers, completed with no posted ClinicalTrials.gov results as of "
            "Dec 2026, 0 peer-reviewed CSF PK) keeps selective brain-penetrant JAK1/TYK2 parked alongside Drager "
            "2022 human iPSC microglia nominal TYK2-KD shifts (p=0.039/0.027); Smeyers 2025 basal TBK1-KO iNeurons "
            "show unchanged global ATG4B (+0.064, p=0.328). "
            "(2) Barred Watch Nominations: Xu 2026 (PMID:42127907) is paywalled and reports zDHHC23/PARP1 without "
            "LYPLA1; HDAC6 (chrX pLI=1.0, LOEUF=0.118) suffers TDP-43 Exon-22 skipping (+0.1323) and 3-region CNS "
            "depletion; SYT13 lacks second-lab human TDP-43 rescue and carries pituitary (33.96 TPM)/oncology containment bars."
        ),
        "portfolio_and_gate_consequence": (
            "Updates EALS-053, EALS-019, and EALS-034 dossiers without changing tiers; confirms Wager 2010/2016 "
            "CNS MPO scoring (zero reliance on retracted Rankovic MPO v2) and holds LYPLA1, HDAC6 (FUS/SOD1 watch), "
            "and SYT13 off-portfolio."
        ),
        "primary_sources": "PMID:39691514;PMID:40121343;PMID:42127907;PMID:25556531;PMID:32065260;PMID:39097602;PMID:35953545;NCT07442149",
        "verification_anchor": "FLAGSHIP-EALS-034;RUN-P4-011",
    },
    {
        "update_id": "UPD-2026-12-03-03",
        "date_iso": "2026-12-03",
        "release_tag": "v2.5.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "EALS-056;EALS-022;EALS-030;EALS-013;EALS-020",
        "decision_impact": (
            "Scoped DNAJC7 carrier context, DNAJB2a/2b isoform/chr2q35 LD bounds, and four portfolio-colliding "
            "drug-interaction and safety boundaries (NR/NMN, CBD, HDAC6 PROTAC, VRG50635)."
        ),
        "headline": "DNAJC7 Carriers, DNAJB2 Isoforms, and Four Drug Interactions Scoped",
        "prior_state_or_assumption": (
            "Chaperone augmentation windows for DNAJC7 and DNAJB2 required primary carrier-prevalence, isoform, "
            "and chr2q35 LD scoping alongside four pharmacological interactions colliding directly with active "
            "ExploreALS portfolio mechanisms."
        ),
        "new_evidence_or_revision": (
            "(1) Chaperone Scoping: EALS-056 (DNAJC7) rare-variant burden (<1% carriers: PTV-only OR=7.612 at "
            "0.061% vs moderate-plus-high OR=2.87 at 0.44%; biallelic LoF Yamashita 2025 PMID:40802071) leaves "
            "large-cohort sALS protein sequestration unproven and faces Hsp90 stoichiometry poisoning "
            "(PMID:12853476/PMID:18620420). EALS-022 (DNAJB2) GENCODE v46 verifies 324-aa DNAJB2b vs 277-aa DNAJB2a, "
            "Bolger Iso-Seq has sparse full-length reads (6-14/arm), and Wingo 2025 (PMID:40921788) maps shared "
            "chr2q35 causality across CYP27A1, DNAJB2, ATG9A, and TUBA4A. "
            "(2) Four Portfolio Collisions: NR/NMN raises NMN:NAD+ to activate SARM1 under low NMNAT2 "
            "(PMID:39352636; NOPARK Parkinson's MDS-UPDRS worsening +2.72 pts, P=0.02, PMID:42848371; NO-ALS "
            "NCT04562831 unposted as of Dec 2026); prescription CBD advises CYP1A2/UGT1A9 dose reduction with "
            "riluzole (EALS-013); HDAC6 PROTACs risk ZnF-UBP/TDP-43 K145 loss (PMID:25556531) and off-target SBF1 "
            "degradation (PMID:42248829; biallelic SBF1/MTMR5 causes recessive CMT4B3 neuropathy, PMID:42627996); "
            "terminated continuous-dosing VRG50635 (NCT06215755) contrasts with completed Phase 2a biomarker trial "
            "LAM-002A (NCT05163886)."
        ),
        "portfolio_and_gate_consequence": (
            "Refines EALS-056, EALS-022, EALS-030, EALS-013, and EALS-020 safety and isoform annotations with "
            "0 tier or decision changes."
        ),
        "primary_sources": "PMID:40802071;PMID:12853476;PMID:18620420;PMID:40921788;PMID:39352636;PMID:42848371;PMID:25556531;PMID:42248829;PMID:42627996;NCT04562831;NCT05163886;NCT06215755",
        "verification_anchor": "FLAGSHIP-EALS-030;RUN-P4-011",
    },
    {
        "update_id": "UPD-2026-12-03-02",
        "date_iso": "2026-12-03",
        "release_tag": "v2.5.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-047;EALS-020;EALS-035;EALS-041",
        "decision_impact": (
            "EALS-047 (C5AR1) and EALS-020 (PIKfyve) remain parked in Tier 4, all 10 reviewed Tier 3 targets "
            "(including KALRN and ELK1) remain concordant under GTEx v10 and gnomAD v4.1.1, and SLC12A5 KCC2a is bounded."
        ),
        "headline": "C5AR1 and PIKfyve Remain Parked; 10 Reviewed Tier 3 Targets Confirmed",
        "prior_state_or_assumption": (
            "Parked Tier-4 programs EALS-047 (PMX 205/C5AR1) and EALS-020 (PIKfyve), plus 10 Tier 3 exploratory "
            "hypotheses, required GTEx v10, gnomAD v4.1.1, complement-bypass, and Mendelian safety reviews."
        ),
        "new_evidence_or_revision": (
            "(1) Tier-4 Parking Confirmed: EALS-047 (C5AR1) shows NYGC cord induction (cervical +1.089, lumbar "
            "+0.694 vs flat motor cortex p=0.799) amid surging local C3 (75.8 TPM)/C1QB (111.3 TPM) and proximal "
            "C3-over-C5 efficacy (PMID:42492371), flat Drager C5AR1 after LPS stimulation (adjusted p=0.407; absent "
            "from CRISPRi library), 3 failed systemic complement RCTs (NCT04436497, NCT04248465, NCT04579666), and "
            "conference-abstract-only PMX 205 human data (DOI:10.1016/j.imbio.2025.153003). EALS-020 (PIKfyve) "
            "records GPNMB surge (cervical +2.726), 3-region FIG4 rise (ALS11 PMID:19118816), VAC14/CLCN7 loss, "
            "and shared CLCN7 p.Y715C GoF vacuolation risk. "
            "(2) 10/10 Tier 3 Targets & SLC12A5: All 10 reviewed Tier 3 targets (including KALRN and ELK1) hold "
            "existing tiers and hurdle counts (KALRN GTEx v10 cervical spinal cord [C1]=1.04 TPM preserves a 14.9x "
            "BA9 gradient; ELK1 lacks expected LoF counts in gnomAD v4.1.1, missense Z=2.784); adult brainstem/spinal "
            "SLC12A5 KCC2a (~15-20%, PMID:28888841/PMID:30406192) remains unproven in human ALS motor neurons."
        ),
        "portfolio_and_gate_consequence": (
            "Maintains EALS-047 and EALS-020 in Tier 4 Watchlist and confirms hurdle and splice-window integrity "
            "across all 10 reviewed Tier 3 targets."
        ),
        "primary_sources": "PMID:42492371;PMID:39960672;PMID:37695623;PMID:19118816;PMID:28888841;PMID:30406192;DOI:10.1016/j.imbio.2025.153003;NCT04436497;NCT04248465;NCT04579666",
        "verification_anchor": "RUN-P4-011",
    },
    {
        "update_id": "UPD-2026-12-03-01",
        "date_iso": "2026-12-03",
        "release_tag": "v2.5.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "EALS-032;EALS-054;EALS-009;EALS-024",
        "decision_impact": (
            "Consolidated 5-tier symmetric negative safety benchmarks, 7 portfolio-adjacent pathway cross-links, "
            "and 9 cell-of-origin controls plus 5 unproven watchlist safeguards without adding unvalidated candidates."
        ),
        "headline": "Negative Safety Benchmarks, Pathway Cross-Links, and Cell Controls Consolidated",
        "prior_state_or_assumption": (
            "External futility trials, preclinical knockout hazards, portfolio-adjacent pathway links, and "
            "multi-cohort cell-of-origin artifacts required unified epistemic classification separating proven "
            "clinical futility from assay ceilings and underpowered nulls."
        ),
        "new_evidence_or_revision": (
            "(1) Safety Benchmarks & Pathway Cross-Links: Separated 6 controlled ALS clinical futility trials "
            "(MND-SMART PMID:39307154, COURAGE-ALS NCT04944784, PHOENIX NCT05021536, HEALEY Regimens A/B/D) from "
            "uncontrolled Phase 2a NfL screen stop EXPERTS-ALS (ISRCTN15525855), 4 preclinical knockout or toxicity "
            "hazards (EPHA4, SIRT2, intracellular PPIA, BSG/CD147), Alzheimer's worsening trial VALAD (NCT03282916), "
            "and untested extracellular PPIA (PMID:28011744). Cross-linked 7 adjacent mechanisms: MTRR TDP-43 "
            "missplicing (dPSI=-0.2095, EALS-032), spinal NMRK1 induction (+0.473, EALS-054), BBB shuttles "
            "TFRC/SLC3A2, kinases TTBK1/2, mitophagy-ferroptosis pair NLRX1-NCOA4 (rho=-0.573), creatine "
            "transporter SLC6A8 (NCT07050316), and sodium channel SCN8A. "
            "(2) Cell-of-Origin & Constraint Safeguards: Verified 9 multi-cohort controls (motor-neuron expression "
            "floors for IL18BP [0.00 nCPM] and ESRRB with STAT3 loss; astrocytic GJA1-AQP4 endfoot coupling rho=0.654; 5-gene "
            "pleiotropy at rs11827437 PMID:38101904; divergent SENP3/TNFSF13 signals; MINK1-HDAC6 co-expression "
            "rho=0.837; non-TDP ALDH3A2 scoping; Betz-cell GPC6 separated from GDPD5 PMID:41381859; and gnomAD "
            "v4.1.1 pLI shifts in DCHS1, ESRRB, and SUMO1) while keeping 5 unproven mechanisms on watch (MAP4K4 "
            "NCT05279755, SUMO2 PMID:41946996, LAMP2A, HSPB8:BAG3, BORCS8)."
        ),
        "portfolio_and_gate_consequence": (
            "Embeds symmetric negative-control and cell-of-origin guardrails without adding unvalidated portfolio "
            "rows or misclassifying assay ceilings as falsified."
        ),
        "primary_sources": "PMID:39307154;PMID:28011744;PMID:38101904;PMID:41381859;PMID:41946996;NCT04944784;NCT05021536;NCT03282916;NCT07050316;NCT05279755",
        "verification_anchor": "RUN-P4-011",
    },
]
