"""ExploreALS v2.6.0 Living Research Log entries (UPD-2026-12-04-01 through UPD-2026-12-04-09).

Each entry adheres strictly to Option C atomicity: 1..14-word headline, 1..50-word decision_impact,
<=260-word new_evidence_or_revision, at most 2 sub-points (1)-(2), zero em-dashes, and 100% locked
primary citations verified against raw Wave A-D outputs.
"""
from __future__ import annotations

V26_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-04-09",
        "date_iso": "2026-12-04",
        "release_tag": "v2.6.0",
        "update_category": "CLINICAL_TRIAL",
        "affected_ids": "PORTFOLIO_WIDE;EALS-001;EALS-006;EALS-010",
        "decision_impact": (
            "Expanded the synchronized clinical trials ledger from 192 to 208 ClinicalTrials.gov records alongside "
            "13 international trials registered exclusively outside ClinicalTrials.gov; 0 portfolio verdicts changed."
        ),
        "headline": "Global Clinical Trials Ledger Expanded to 208 Trials; Halt and Futility Updates",
        "prior_state_or_assumption": (
            "The 192-trial clinical ledger tracked ClinicalTrials.gov records without reconciling European CTIS "
            "corrective-measure dossiers, UK ISRCTN arm closures, or international trials registered outside ClinicalTrials.gov."
        ),
        "new_evidence_or_revision": (
            "(1) Expanded 208-Trial Registry & Major Futility Closures: Added 16 verified ClinicalTrials.gov records "
            "(192 to 208 trials as of Dec 2026: 73 active or recruiting, 46 with posted results; live date updates "
            "on NCT04562831 and NCT07660614) alongside 13 international trials outside ClinicalTrials.gov. UK "
            "EXPERTS-ALS (ISRCTN15525855) closed metformin and nifedipine on 4 Aug 2026 and EALS-010 ropinirole on "
            "6 Oct 2026 for Phase 2a blood-NfL futility (reinforcing EALS-010 exclusion; active arms narrowed to "
            "doxycycline and salbutamol). European MAGNET (EUCT:2024-516559-41-00 / NCT06008249, N=88 actual) "
            "terminated at interim analysis for no lithium survival benefit in homozygous UNC13A ALS, and Phase 2 "
            "ASTRALS (VHB937, NCT06643481, N=251 actual) terminated for missing its primary objective. "
            "(2) Live EU-vs-US Regulatory Divergences & Scoping: Reconciled Masitinib AB23005 (EUCT:2024-511244-12-01 / "
            "NCT07174492: EU suspended with 5 Article 77 safety measures vs. listed as 'Not Yet Recruiting' on "
            "ClinicalTrials.gov), AB19001 (NCT03127267: 5 EU sponsor halts vs. recruiting), Usnoflast (NCT07023835: "
            "9 EU member-state safety halts on 6-9 Nov 2026, planned restart 15 Dec 2026), CB03-154 (NCT07082192: "
            "N=255 enrollment completed Oct 2026 per sponsor disclosure [ClinicalTrials.gov lists RECRUITING N=240 "
            "as of Sep 2026], topline Q3 2027), Siplizumab AURORA (NCT06453668: enrollment termination after "
            "resolved 2024 halt), negative Phase 2 ChiCTR2000039689 (N=155, PMID:39992655), and observational "
            "Tofersen long-term safety registry NCT07259980."
        ),
        "portfolio_and_gate_consequence": (
            "Expands clinical_trials_ledger.csv to 208 verified NCTs while separating Phase 2a blood-NfL arm stops "
            "from Phase 3 survival futility and keeping all 57 portfolio ranks and tiers unchanged."
        ),
        "primary_sources": "NCT06008249;NCT06643481;NCT07174492;NCT03127267;NCT07023835;NCT07082192;NCT06453668;NCT07259980;PMID:39992655",
        "verification_anchor": "RUN-P4-012",
    },
    {
        "update_id": "UPD-2026-12-04-08",
        "date_iso": "2026-12-04",
        "release_tag": "v2.6.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "EALS-006;EALS-003",
        "decision_impact": (
            "Reinforces EALS-006 KCNQ2 Exon-5 splice-restoration rationale via PDB 22SA/22SB cryo-EM polarity "
            "mapping, alongside exploratory nominal LATE-NC hippocampal spatial context (1-probe, FDR=0.280); Tier 2 (#3/57) unchanged."
        ),
        "headline": "KCNQ2 Activator-Blocker Switch, Pore-Gate sQTL, and Spatial Cryptic Signal",
        "prior_state_or_assumption": (
            "KCNQ2 Exon-5 structural evidence rested on retigabine-bound PDB 7CR2 alone without next-generation "
            "activator-versus-blocker cryo-EM polarity checks, constitutive human pore-gate sQTLs, or in-situ spatial brain data."
        ),
        "new_evidence_or_revision": (
            "(1) Cryo-EM Activator-Blocker Cliff & Constitutive Pore-Gate sQTL: Direct coordinate audits of Ciaglia "
            "et al. 2026 (PMID:42631357) separate Kv7.2 activator PDB 22SA (c60 plus PIP2, open inner gate S314 "
            "9.91 \u00c5 and L318 14.65 \u00c5, L307 6.32 \u00c5) from opposite-polarity 33.1 nM blocker PDB 22SB (c106, closed "
            "gate S314 3.86 \u00c5 and L318 5.40 \u00c5, L307 4.09 \u00c5; 2.27-2.29 \u00c5 N02-S303 refinement caution). Both require "
            "100% conserved Exon-5 Trp236 (aa 231-272), confirming Exon-5 skipping excises the binding site for "
            "these retigabine-pocket (S5-S6) openers. NYGC sQTL rs6010942 (medial motor cortex q=0.030, temporal "
            "cortex q=0.0087; ALS GWAS p=0.435, PMID:34873335) modulates junction chr20:63438690-63439597, altering "
            "pore-gate residues aa 310-319 (L312/S314/L318) as a potential pharmacogenetic modifier (canonical "
            "in-frame 30-bp deletion vs. low-support TSL-5 ENST00000629498.3 truncation). "
            "(2) Spatial LATE-NC Hippocampal Cryptic Signal (GSE352490): Across 24 donors (499,356 QC cells; 46,656 "
            "exact block permutations), a -41.48% global transcript decline in Stage-2 LATE-NC inflates 73/92 "
            "CPM-normalized probes, whereas denominator-free counts per 1,000 cells yield 0/92 Benjamini-Hochberg "
            "FDR<0.05 and 2/92 nominal hits: cryptic NECAB2 (3 probes, p=0.0166, watch) and cryptic KCNQ2 (1 probe, "
            "2.341-fold, p=0.0402, 60.1% excitatory-neuron share; within-excitatory-neuron partner ratio "
            "delta=+0.0612, p=0.0117, FDR=0.280; preprint DOI:10.1101/2025.04.20.648873)."
        ),
        "portfolio_and_gate_consequence": (
            "Registers DS_PDB_KCNQ2_22SA_22SB (47 core datasets), preserves EALS-006 at Tier 2 (#3/57), flags "
            "rs6010942 pharmacogenetics for Kv7 trials (CB03-154 NCT07082192), and holds NECAB2 as a watch lead."
        ),
        "primary_sources": "PMID:42631357;PMID:32884139;PMID:34873335;DOI:10.1101/2025.04.20.648873;NCT07082192",
        "verification_anchor": "RUN-P4-012",
    },
    {
        "update_id": "UPD-2026-12-04-07",
        "date_iso": "2026-12-04",
        "release_tag": "v2.6.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "EALS-030",
        "decision_impact": (
            "Adds empirically fitted dimeric MWC constants, SLC25A51 mitochondrial resilience context, and NYGC "
            "neocortical inverse eQTL bounds to EALS-030 SARM1; Tier 2 (#4/57) unchanged."
        ),
        "headline": "SARM1 Fitted Dimeric Allostery, SLC25A51 Resilience, and Cortical eQTL Polarity",
        "prior_state_or_assumption": (
            "SARM1 allosteric modeling relied on unfitted sensitivity parameters without measured dimeric MWC "
            "affinities, mitochondrial NAD+ transporter epistasis, or multi-region NYGC spinal-versus-cortical colocalization."
        ),
        "new_evidence_or_revision": (
            "(1) Fitted Dimeric Allostery & Mitochondrial NAD+ Gate: Ro et al. 2026 (npj Drug Discovery, PMID:43106601) "
            "fitted a minimal dimeric (n=2) Monod-Wyman-Changeux model for human SARM1 (conformational equilibrium "
            "L=73 +/- 71, NMN activation KA=0.51 uM, NAD+ inhibition KI=6.6 uM, NB-3 KM=0.58-0.63 uM), supplying "
            "empirical bounds that require refitting before translating to concerted octameric (n=8) washout models. "
            "Independently, Barbar et al. 2026 (bioRxiv preprint, PMID:42926506) showed mitochondrial NAD+ importer "
            "SLC25A51 gates neuronal survival despite active SARM1, nominating a parallel metabolic resilience modifier "
            "rather than replacing direct SARM1 blockade. "
            "(2) Multi-Region NYGC SARM1 eQTL Polarity: Across 9 NYGC European bulk CNS regions (Zenodo 20596444 vs. "
            "van Rheenen 2021 PMID:34873335), the SARM1 cis-eQTL colocalizes only in motor and frontal cortex "
            "(lateral motor cortex PP.H4=0.971, or 0.771 under a conservative p12=1e-6 prior; spinal cord favors "
            "distinct causal variants, PP.H3=0.66-0.88) and shows an inverse mRNA direction (ALS risk allele lowers "
            "SARM1 mRNA, paralleling Wingo 2025 brain cis-pQTL Z=-5.532 across the chr17q11.2 LD block containing "
            "neighboring POLDIP2 and VTN)."
        ),
        "portfolio_and_gate_consequence": (
            "Maintains EALS-030 at Tier 2 (#4/57) with 4 hurdles unchanged, upgrades the MWC calibration roadmap "
            "to measured PMID:43106601 constants, and flags chr17q11.2 cis-neighbor conditioning plus SLC25A51 watch."
        ),
        "primary_sources": "PMID:43106601;PMID:42926506;PMID:34873335;DOI:10.5281/zenodo.20596444",
        "verification_anchor": "RUN-P4-012",
    },
    {
        "update_id": "UPD-2026-12-04-06",
        "date_iso": "2026-12-04",
        "release_tag": "v2.6.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "PORTFOLIO_WIDE;EALS-015;EALS-001",
        "decision_impact": (
            "Maps 11 NYGC CNS QTL regions, confirms 9/10 SuSiE colocalizations splitting G2E3 from SCFD1, "
            "and empirically calibrates AlphaGenome proximal splicing; 0 portfolio tier changes."
        ),
        "headline": "NYGC 11-Region QTLs, SuSiE Colocalization, and AlphaGenome Splicing Calibration",
        "prior_state_or_assumption": (
            "Multi-region human CNS colocalization lacked peak-spanning external-LD SuSiE anti-cancellation guards "
            "across spinal and cortical NYGC regions and had no matched proximal-versus-distal AlphaGenome sQTL benchmark."
        ),
        "new_evidence_or_revision": (
            "(1) 9-Region SuSiE-RSS Colocalization & Anatomical Splits: Audited all 11 NYGC European CNS regions "
            "(583 participants; Zenodo 20596585/20596444; predecessor PMID:36482247; LeafCutter 88.67% canonical) "
            "and ran peak-spanning 1000G European LD colocalization (PMID:24830394; PMID:34587156; PMID:35853082; "
            "shift-null FPR=0.0 across 3 strength tiers) over 28 genes and 9 regions. Across 10 paired SuSiE-RSS "
            "tests, 9 confirmed PP.H4>=0.80: pan-CNS C9orf72 sQTL (0.993; sole GWAS p<5e-8 hit clearing p12=1e-6>=0.80), "
            "pan-CNS G2E3 sQTL (0.951) and eQTL (0.929), cortical-plus-cerebellar spinal-null SCFD1 eQTL (0.932) "
            "and sQTL (0.912), MYO19 (0.972), RESP18 (0.971), spinal-specific ZNHIT3 (0.944), and SLC9A8 (0.923); "
            "C9orf72 eQTL rejected (0.002, PP.H3=0.998) and collinear GPX3 was blocked (L1 max LBF=2.38<4.6). "
            "(2) AlphaGenome Lumbar sQTL Calibration: Across 100 bipartite distance- and MAF-matched lumbar sQTL "
            "SNVs (excluding 61 cross-QTL q<0.05 variants), proximal variants (<=250 bp from splice sites) reached "
            "AlphaGenome merged-splicing AUC=0.6536 (p=0.0638, paired Wilcoxon p=0.0136) and within-significant AVI "
            "vs. absolute sQTL z-score rho=0.670 (p=0.00025), whereas distal >1,000 bp un-fine-mapped leads sat at "
            "chance (AVI AUC=0.4992), matching zero-shot cryptic-exon limits in two bioRxiv preprints (PMID:42926575; "
            "DOI:10.64898/2026.10.01.756029)."
        ),
        "portfolio_and_gate_consequence": (
            "Maintains all 57 portfolio verdicts, motivates formal G2E3 vs. SCFD1 de-bundling on EALS-015 (#18/57), "
            "confirms baseline bulk sQTLs leave TDP-43 cryptic exons unproven, and logs ZNHIT3/MYO19/RESP18/FNBP1 watches."
        ),
        "primary_sources": "PMID:34873335;PMID:35102318;PMID:36482247;PMID:24830394;PMID:34587156;PMID:35853082;PMID:42926575;DOI:10.5281/zenodo.20596444",
        "verification_anchor": "RUN-P4-012",
    },
    {
        "update_id": "UPD-2026-12-04-05",
        "date_iso": "2026-12-04",
        "release_tag": "v2.6.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "EALS-001;EALS-002;EALS-006;EALS-034;EALS-014",
        "decision_impact": (
            "Quantitatively replicates 19/24 TDP-43 cryptic targets across neuronal co-cultures, separates cytosolic "
            "NMD from nuclear STMN2 decay, and corrects Zeng MOESM3 MARCH9; 0 portfolio tier changes."
        ),
        "headline": "TDP-43 Splicing Replication, Cytosolic NMD Rescue, and Zeng APA Erratum",
        "prior_state_or_assumption": (
            "Cross-model TDP-43 splicing validation lacked row-aligned SGSeq co-culture counts, compartment-pure "
            "SMG1-11j NMD controls, length-matched i3LMN effective-length baselines, and cell-level Zenodo deduplication."
        ),
        "new_evidence_or_revision": (
            "(1) Six-Arm SGSeq Splicing & NMD Separation: Row-aligned reanalysis of Mendeley dataset rd8kt4brt5.2 "
            "(DOI:10.17632/rd8kt4brt5.2; Filippa 2026 preprint DOI:10.64898/2026.01.26.700683) reconciles "
            "splice-variant junction ratios to <=5e-6 and resolves legacy alias AARS to AARS1 (21/24 annotated; "
            "boundary-normalized strict replication in 11/24 pure iPSC motor neurons [iMN], 11/24 pure glutamatergic "
            "neurons [iGN], and 19/24 pure ioGN rep4; pure iMN-vs-iGN rho=0.7437; HDGFL2 single-boundary and GPSM2 "
            "low-depth fail all 6 arms; astrocyte co-culture lowers UNC13A 0.824 to 0.574 while raising STMN2 0.284 "
            "to 0.456). In compartment-verified SH-SY5Y neuroblastoma cells (ArrayExpress E-MTAB-15653, 21 files, "
            "MALAT1 purity verified), SMG1-11j raises NMD-biotype reads 2.19-fold and stabilizes cytosolic UNC13A "
            "(difference-in-differences +1.485), ATG4B, ELAVL3, PFKP, and INSR PTC transcripts (confirming NMD "
            "clearance, not protein rescue) while leaving nuclear premature-polyadenylation STMN2 unrescued. "
            "(2) Single-Donor i3LMN, Zeng Date Fix & Seeded Models: Single-donor E-MTAB-15433 retains 3,956 4-way "
            "plate-concordant DE genes (PTAR1 shows 4-arm sign discordance) and bottom 0.05-1.2nd percentile "
            "transcript effective-length shortening (-34.4% to -15.4% vs. genome-wide -0.36%). Zenodo 15637268 "
            "matches Zeng2025_MOESM3.xlsx (PMID:41120750) except for 1 Excel date-conversion error affecting MARCH9 "
            "(Supplementary Table S2); Al-Azzam 2024 (PMID:39486415) is scoped strictly to CHMP7, while Scialo 2025 "
            "(PMID:40157355) lacks publicly staged raw data."
        ),
        "portfolio_and_gate_consequence": (
            "Reinforces EALS-001/002/006/034 splicing and NMD mechanics, documents astrocyte modulation and PTAR1 "
            "discordance, logs the Zeng MARCH9 erratum, and leaves all 57 verdicts unchanged."
        ),
        "primary_sources": "DOI:10.17632/rd8kt4brt5.2;DOI:10.64898/2026.01.26.700683;PMID:41120750;DOI:10.5281/zenodo.15637268;PMID:39486415;PMID:40157355",
        "verification_anchor": "RUN-P4-012",
    },
    {
        "update_id": "UPD-2026-12-04-04",
        "date_iso": "2026-12-04",
        "release_tag": "v2.6.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "EALS-001;EALS-002;EALS-006;EALS-017",
        "decision_impact": (
            "Downgrades confounded peptidomic and plasma proteomics cohorts, holds SIRT1 exploratory on near-zero "
            "cross-line concordance, and adds an unproven ASO RNASET2/DNASE2 monitoring gate; 0 portfolio tier changes."
        ),
        "headline": "Compartment-Separated Proteomics, Batch Artifacts, and Postmortem ASO Safety",
        "prior_state_or_assumption": (
            "Native CSF peptidomics, multi-batch plasma cohorts, microglial and polyphenol proteomics, and human "
            "postmortem intrathecal ASO spinal cord TMT data had not been evaluated with batch-null and HC3 guards."
        ),
        "new_evidence_or_revision": (
            "(1) Peptidomics, Plasma Batch Confound & iPSC Models: Ulm CSF peptidomics PXD062419 (PMID:40681694, "
            "n=24 vs. 24; 8/8 Table 3 parity, r=0.9836) confirms K8-trimethylated MYL1 2-36 as a skeletal-muscle "
            "denervation marker and detects 0 native CHIT1 peptides (proteolytic ceiling), whereas Hannover CE-MS "
            "Zenodo 10716167 (PMID:38687737, n=50 vs. 50) is artifact-confounded by a 20.5-year age gap (67.5 vs. "
            "47.0 yr) and PXD064083 yields 36.89% (529/1,434) healthy-vs-healthy batch-null false positives (0 "
            "non-contaminant T/B-cell FDR hits). VCP microglia PXD057586 (PMID:39593143) shows 0/1,931 proteome "
            "FDR hits and opposite isogenic GPNMB protein (R155C +0.985 vs. R191Q -0.052), while PXD071181 "
            "(DOI:10.1038/s41419-026-09384-8) shows 40.9-65.4% missingness caps and near-zero SRT2104 cross-line "
            "concordance (r=+0.0507 basal, -0.0162 stress; SIRT1 held exploratory). "
            "(2) Postmortem Intrathecal ASO Spinal Safety (PXD055796): In BIIB078 DNA-gapmer spinal TMT proteomics "
            "(PMID:40865525, n=34), 0/9,073 proteins clear Benjamini-Hochberg FDR<0.05; bimodal exposure drives "
            "nominal shifts in RNASET2 (+0.5082 log2FC; standard OLS p=0.00147, robust HC3 p=0.0567; exact 6-dose "
            "permutation rho=0.9429, p=0.0167) and DNASE2 (+0.3891 log2FC; rho=0.8857, p=0.0333), while unbiased "
            "split-control differential-protein replication holds at r=0.5342 (null expectation 0.000)."
        ),
        "portfolio_and_gate_consequence": (
            "Adds an exploratory unproven RNASET2/DNASE2 safety monitoring note on EALS-001/002/006 (flagging "
            "DNA-gapmer vs. uniform 2'-MOE differences and RNASET2 LoF leukoencephalopathy) and keeps SIRT1 off-portfolio."
        ),
        "primary_sources": "PMID:40681694;PMID:38687737;PMID:39593143;DOI:10.1038/s41419-026-09384-8;PMID:40865525",
        "verification_anchor": "RUN-P4-012",
    },
    {
        "update_id": "UPD-2026-12-04-03",
        "date_iso": "2026-12-04",
        "release_tag": "v2.6.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "PORTFOLIO_WIDE;EALS-041",
        "decision_impact": (
            "Decomposes FinnGen R12 ALS into three Finnish founder blocks, flags an empty metabolomics matrix, "
            "and benchmarks the portfolio against PanelApp #263; 0 portfolio tier changes."
        ),
        "headline": "FinnGen R12 Founder-Block Audit, Metabolomics Ceiling, and PanelApp Benchmark",
        "prior_state_or_assumption": (
            "Nordic FinnGen R12 ALS summary statistics, MTBLS13295 serum metabolomics, and Genomics England "
            "PanelApp #263 diagnostic loci had not been evaluated against the 57-hypothesis portfolio."
        ),
        "new_evidence_or_revision": (
            "(1) FinnGen R12 ALS (G6_ALS) & MTBLS13295 Ceiling: Across 667 Finnish cases and 216,760 controls "
            "(PMID:36653562; erratum PMID:36829046; minor allele count >=10, genomic inflation lambda=1.014), all "
            "13 genome-wide significant peaks collapse into 3 founder blocks: proven anchors C9orf72 (rs139185008, "
            "OR=6.00, p=1.41e-50) and SOD1 D90A (rs80265967, OR=4.48, p=6.72e-19), plus suspected SBMA/MND-mimic "
            "spillover at chrX:46.3-68.1 Mb (AR rs775551027, OR=7.23, p=4.55e-11). Non-founder portfolio hits are 0 "
            "(ELK1 and VCP lie inside founder LD shadows; 0/4 PanelApp No-list false positives), while van Rheenen "
            "2021 directional sign replicates 10/11 (p=0.0117; 8/9 excluding founders). MTBLS13295 contains "
            "0/649,386 populated intensity cells (0% Metabolomics Standards Initiative [MSI] annotations; 0 SARM1 "
            "metabolites), remaining unproven. "
            "(2) PanelApp #263 v1.75 & Recent 2026 Literature: Live PanelApp #263 lists 25 Green diagnostic entities "
            "(22 SNV genes plus 3 STRs: C9orf72_GGGGCC, AR_CAG, NOP56_GGCCTG; 13/25 tracked in the Living Research "
            "Log), 1 Amber (NEFH), 11 Red, and 4 No-list removed genes. Review of eight recent 2026 candidate "
            "reports confirmed 2 peer-reviewed studies (CHCHD10 N-of-1 ASO PMID:42735682 / NCT06392126; upper motor "
            "neuron dying-back PMID:42853426) and 6 bioRxiv preprints not yet published in peer-reviewed journals."
        ),
        "portfolio_and_gate_consequence": (
            "Maintains all 57 verdicts, separates Finnish founder shadows (ELK1/VCP) and SNP-array STR ceilings "
            "(ATXN2/NOP56) from sporadic risk, and logs CHCHD10 and circT3 as external watches."
        ),
        "primary_sources": "PMID:36653562;PMID:36829046;PMID:34873335;PMID:42735682;PMID:42853426;NCT06392126",
        "verification_anchor": "RUN-P4-012",
    },
    {
        "update_id": "UPD-2026-12-04-02",
        "date_iso": "2026-12-04",
        "release_tag": "v2.6.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "EALS-002;EALS-017;EALS-053",
        "decision_impact": (
            "Quantifies intra-individual serum NfL volatility, neuronal chitinase expression, and NPTX2 progression "
            "nulls while logging OTUB2, ATAD3A, and SETD5 as watches; 0 portfolio tier changes."
        ),
        "headline": "Serum NfL Volatility, Neuronal Chitinases, and New Upstream Mechanism Watches",
        "prior_state_or_assumption": (
            "Single-draw neurofilament baselines, microglial-only chitinase attribution, and CSF NPTX2 progression "
            "claims lacked 2026 large-cohort volatility, M1 snRNA-seq cell-of-origin, and upstream mechanism checks."
        ),
        "new_evidence_or_revision": (
            "(1) Serum NfL Volatility, NPTX2 Null & Neuronal Chitinases: Across 2,548 patients (9,274 measures, "
            "PMID:43104715), 40.2% of consecutive ALS serum NfL pairs fluctuate >30%, while increasing from 2 to 4 "
            "baseline draws cuts model-based standard error from 14.6 to 6.6 pg/mL (motivating multi-draw baselines "
            "in Phase 2 trials). In n=41 ALS vs. 11 CSF controls (plus 10 unpaired serum controls; limited CSF ELISA "
            "quantifiability; PMID:43119956), CSF NPTX2 drops cross-sectionally yet is null for progression beyond "
            "pNfH (reinforcing exploratory NPTX2 scoping). Gaur et al. 2026 (PMID:41762671, n=39 ALS, 13 "
            "neurodegenerative controls, and 11 non-neurological controls [age-skewed 56.9 vs. 67.4 yr, p=0.015] "
            "plus 98,522-cell M1 snRNA-seq [9 ALS vs. 5 controls]) demonstrated constitutive neuronal CHIT1/CHI3L1 "
            "expression and tight axonal-injury correlation (r=0.71-0.75 with NfL/pNfH), reinforcing EALS-017 "
            "biomarker-only classification. "
            "(2) Upstream Mechanism Watches: Three 2026 studies remain off-portfolio watches pending multi-cohort "
            "human CNS replication: OTUB2 inhibiting K63-ubiquitination of TBK1 to promote RIPK1-dependent cell death "
            "while scaffolding the TBK1-OTUB2-IRF3 neuroinflammation complex (PMID:42953977), TDP-43 depletion "
            "reducing ATAD3A to trigger mtDNA release into EALS-053 cGAS-STING (PMID:43126131), and SETD5 97-nt "
            "cryptic exon splicing (DOI:10.1038/s42003-026-11466-4)."
        ),
        "portfolio_and_gate_consequence": (
            "Strengthens multi-draw NfL trial design guidance, reinforces EALS-017 biomarker-only and exploratory "
            "NPTX2 scoping, and logs OTUB2, ATAD3A, and SETD5 for future evaluation without expanding the active "
            "57-hypothesis portfolio."
        ),
        "primary_sources": "PMID:43104715;PMID:43119956;PMID:41762671;PMID:42953977;PMID:43126131;DOI:10.1038/s42003-026-11466-4",
        "verification_anchor": "RUN-P4-012",
    },
    {
        "update_id": "UPD-2026-12-04-01",
        "date_iso": "2026-12-04",
        "release_tag": "v2.6.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "PORTFOLIO_WIDE;EALS-006",
        "decision_impact": (
            "Expands cohort_overlap_map.csv from 14 to 15 donor clusters, updates Ulm/DZNE overlap accounting, "
            "and adds DS_PDB_KCNQ2_22SA_22SB (47 core datasets); 0 verdict shifts."
        ),
        "headline": "Cohort Overlap Registry Expanded to 15 Clusters With BioFINDER Accounting",
        "prior_state_or_assumption": (
            "Fourteen cohort-overlap clusters tracked postmortem and clinical trial pools without accounting for "
            "shared Nagoya, Bologna, and Swedish BioFINDER CSF biomarker cohorts or Ulm native peptidomics."
        ),
        "new_evidence_or_revision": (
            "(1) New Nagoya/Bologna/BioFINDER Cluster & Ulm Update: Cross-paper XML intersection uncovered shared "
            "Nagoya and Bologna ALS cohorts paired with Swedish BioFINDER non-ALS comparator cohorts (NCT03174938) "
            "across 2026 CSF co-pathology studies: CSF alpha-synuclein seed amplification (n=443 ALS; strong-positive "
            "sporadic ALS 24/443 [5.4%] adjusted survival HR=2.08, weak-positive 13/443 null; medRxiv preprint "
            "PMID:42990486) and CSF amyloid-beta x NfL survival stratification (NfL-to-survival HR=4.02 in the 14% "
            "amyloid-beta-positive ALS subgroup vs. 1.62 in amyloid-beta-negative ALS; PMID:42901819, linked "
            "analysis scripts DOI:10.5281/zenodo.23238345). Registering OVL_NAGOYA_BOLOGNA_BIOFINDER (14 to 15 "
            "clusters) prevents counting overlapping co-pathology survival cohorts as independent replications, while "
            "PXD062419 (PMID:40681694) is appended to OVL_ULM_DZNE_BIOMARKERS. "
            "(2) Structural Dataset Registration: Added SHA-256-locked CC0 cryo-EM bundle DS_PDB_KCNQ2_22SA_22SB "
            "(PDB 22SA, 22SB, 7CR2, 7CR0; PMID:42631357 and PMID:32884139) to datasets_manifest.csv (46 to 47 core "
            "datasets) while keeping non-CC-BY-4.0 trial PDFs (e.g., CC-BY-NC-ND PMID:39992655) outside CC-BY exports."
        ),
        "portfolio_and_gate_consequence": (
            "Prevents biomarker co-pathology double-counting across 15 overlap clusters and locks 47 reproducible "
            "open datasets while leaving all 57 portfolio verdicts and prior evidence records unchanged."
        ),
        "primary_sources": "PMID:42990486;PMID:42901819;NCT03174938;DOI:10.5281/zenodo.23238345;PMID:40681694;PMID:42631357",
        "verification_anchor": "RUN-P4-012",
    },
]
