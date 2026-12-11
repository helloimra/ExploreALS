"""ExploreALS v2.9.0 Atomic Living Research Log Specs (UPD-2026-12-11-01 through UPD-2026-12-11-07).

Implements the Owner-approved Recommended Sporadic-SMR Parity Package (P16-B1..B5 + P16-B6a +
P16-B7b + P16-B8b + P16-B9): adds TBK1 (EALS-058) as a Tier 3 Pre-Safety-Clearance Restoration
Hypothesis (57 -> 58 hypotheses; 0 tier or decision flips across EALS-001..EALS-057) and logs
6 atomic Option-1 Living Research Log entries across NMD splicing preprints, neuronal TDP-43 eCLIP
and CHMP7 GEO QC, cervical spinal snRNA and organ-chips, CSF native peptidomics / Olink / live
microglia, the 5 held Mendelian ALS loci, and symmetric OPTN + KIF5A Living Watch Holds.
"""
from __future__ import annotations

V290_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-11-07",
        "date_iso": "2026-12-11",
        "release_tag": "v2.9.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "EALS-058;EALS-053;EALS-019;EALS-034",
        "decision_impact": (
            "Added TBK1 (EALS-058) to Tier 3 Discovery as a Pre-Safety-Clearance Restoration Hypothesis "
            "(58 total hypotheses; existing verdicts unchanged across EALS-001 through EALS-057), anchored "
            "by Mendelian LoF and dual sporadic brain pQTL causality behind 4 mandatory safety, IFNAR, "
            "and protein hurdles."
        ),
        "headline": "Added TBK1 (EALS-058) as Pre-Safety-Clearance Restoration Hypothesis",
        "prior_state_or_assumption": (
            "TBK1 appeared only as a cross-referenced Mendelian haploinsufficiency benchmark on EALS-019, "
            "EALS-034, and EALS-053 without standalone evaluation across dual sporadic brain pQTL SMR "
            "and PMR-Egger, 3D structures, HIMALAYA RIPK1i clinical futility, and IFNAR-loss collisions."
        ),
        "new_evidence_or_revision": (
            "(1) Dual Mendelian + Sporadic Brain pQTL Proof & 3D Boundaries (PMID:41917433, PMID:40921788, "
            "PMID:34873335, PMID:27620379, PMID:30842653, PMID:31859507): Across 8 evaluated canonical "
            "Mendelian ALS genes, TBK1 (ENSG00000183735, 2,187-bp CDS requiring ssAAV/non-scAAV) is the "
            "sole gene passing BOTH Tier-1 LoF (Hop 2026 ACAT P=1e-16 [reported table floor], URV pLoF "
            "OR=18.47, singleton PTV OR=38.84; 104 ClinVar P/LP; gnomAD v4.1.1 pLI=0.978, LOEUF=0.487; "
            "gnomAD v4.1 LOEUF=0.505) AND dual Wingo 2025 DLPFC brain pQTL causality (Table S11 PWAS Z=-7.317, "
            "SMR beta=-0.2247 p=0.000930, HEIDI p=0.745, passes SMR causal filter; Table S14 PMR-Egger "
            "-0.1414, FDR=2.81e-8; van Rheenen rs61931525 P=1.12e-8). Staged PDB 5EOA (2.50 Å OPTN-TBK1), "
            "PDB 6NT9 (3.30 Å human TBK1 D135N + chicken STING), and PDB 6RSU (2.75 Å compound 35 analog "
            "KJB, distinct from BAY-985) confirm kinase inhibition is genetically contraindicated. "
            "(2) HIMALAYA Futility & 4 Mandatory Hurdles (NCT05237284, PMID:42716044, PMID:42834122, "
            "PMID:30146158, PMID:34363755): Phase 2 HIMALAYA (N=305) proved oral RIPK1 inhibitor "
            "SAR443820 futile (Week 24 ALSFRS-R LS diff=-0.414, p=0.5289; CAFS p=0.6999; serious liver "
            "enzymes 5/202 vs 0/102 placebo). NYGC bulk (+0.204 to +0.433 log2FC) and GSE287257 cervical "
            "astrocytes (8 ALS vs 4 Ctrl; sex-adj beta=+0.3509, p=0.00156) confirm glial inducibility, "
            "direct sALS MN protein is unproven (Miedema FTLD-TDP-C not differentially abundant; Spillman "
            "C9-FTD synaptosomes padj=0.212), and Sakai 2026 neuronal IFNAR loss mandates IFNAR-independent "
            "neuron-restricted titration."
        ),
        "portfolio_and_gate_consequence": (
            "Adds EALS-058 (TBK1) to Tier 3 Discovery (Keep, Exploratory / Unproven) behind 4 safety, "
            "IFNAR-independence, ssAAV-delivery, and sALS-protein hurdles; links NCT05237284 (HIMALAYA) "
            "and three staged human TBK1 structures (PDB 5EOA, 6NT9, 6RSU); existing 57 verdicts unchanged."
        ),
        "primary_sources": "PMID:41917433;PMID:40921788;PMID:34873335;PMID:42716044;PMID:42834122;PMID:27620379;PMID:30842653;PMID:31859507;NCT05237284",
        "verification_anchor": "RUN-P4-019",
    },
    {
        "update_id": "UPD-2026-12-11-06",
        "date_iso": "2026-12-11",
        "release_tag": "v2.9.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-034;EALS-053;EALS-001;EALS-002;EALS-006",
        "decision_impact": (
            "Held OPTN (single-SNP brain pQTL SMR failure, GoF foci hazard) and carrier-only KIF5A "
            "Delta-Exon27 gapmer (zero sporadic anchor, pLI=1.0 selectivity ceiling) as Living Watch "
            "Holds under symmetric sporadic-SMR parity; 0 new accessions."
        ),
        "headline": "Symmetric Living Watch Holds for OPTN Restoration and KIF5A Delta-Exon27 Gapmer",
        "prior_state_or_assumption": (
            "OPTN (scAAV-compatible 1,731-bp CDS) and KIF5A (toxic-GoF Exon-27 skipping) lacked unified "
            "parity scoring against TBK1 across single-SNP vs multi-SNP brain pQTL causality, ClinVar "
            "variant-class partitioning, and preclinical GoF or allele-selectivity safety gates."
        ),
        "new_evidence_or_revision": (
            "(1) OPTN Watch Hold (PMID:41917433, PMID:40921788, PMID:27620379): OPTN carries Tier-1 LoF "
            "(Hop 2026 ACAT P=1.56e-5), a compact 1,731-bp scAAV-compatible CDS, PDB 5EOA E50K-TBK1 "
            "contacts (25 polar H-bonds + B:LYS50-D:GLU698 salt bridge), Brown Ribo-seq drop (-0.9102, "
            "padj=0.0066), and FTD protein depletion (Spillman -0.6869; Miedema -0.4709). However, OPTN "
            "passes Wingo Table S14 PMR-Egger (FDR=0.00844) and Table S11 PWAS (FDR=0.00515) yet FAILS "
            "Table S11 single-SNP SMR (p=0.4761, fails SMR causal filter), trends up in Pineda cortical Exc (+0.2651) "
            "and Mic (+1.4204) and Zhang TDP-43 niche (+0.4176), and carries high GoF insoluble-foci and "
            "retinal/DRG toxicity risk, holding promotion pending brain cis-pQTL COLOC PP.H4 and safety "
            "titration. (2) KIF5A Carrier-Only Watch Hold (PMID:40921788, PMID:41917433): Closed ClinVar "
            "partition (108/108 single-gene variants) shows all 8 P/LP Exon-27 splice alleles converge on "
            "the Exon 26-28 neo-junction replacing the 34-aa tail of WT 1,032-aa KIF5A with an aberrant "
            "39-aa neopeptide (1,037 aa). With rs113247976 (p.Pro986Leu) quarantined outside Delta-Exon27 "
            "scope and extreme pLI=1.0 (LOEUF=0.328; SPG10/CMT2/NEIMY; Wingo S14 positive-sign SCZ "
            "+0.2268 / MDD +0.0269 pleiotropy), KIF5A stays held pending >=10x mutant-over-WT selectivity "
            "and chronic 50% WT tolerance."
        ),
        "portfolio_and_gate_consequence": (
            "Holds both OPTN and KIF5A off the active portfolio under uniform sporadic-SMR and safety "
            "parity with explicit reopen triggers (OPTN brain cis-pQTL COLOC PP.H4; KIF5A >=10x "
            "allele-selective gapmer safety); existing portfolio verdicts unchanged."
        ),
        "primary_sources": "PMID:41917433;PMID:40921788;PMID:27620379;PMID:35197628;PMID:40713859",
        "verification_anchor": "RUN-P4-019",
    },
    {
        "update_id": "UPD-2026-12-11-05",
        "date_iso": "2026-12-11",
        "release_tag": "v2.9.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "EALS-014;EALS-017;EALS-022;EALS-030;EALS-034;EALS-057",
        "decision_impact": (
            "Logged Living Watch dispositions for 5 non-promoted Mendelian ALS loci (SQSTM1, VCP, NEK1 "
            "as packaging proxy onto EALS-057, TUBA4A, ANXA11) plus explicit deferred Mendelian scope "
            "boundaries; 0 new accessions and existing verdicts unchanged."
        ),
        "headline": "Mendelian ALS Parity Watch for SQSTM1, VCP, NEK1, TUBA4A, and ANXA11",
        "prior_state_or_assumption": (
            "Five canonical Mendelian ALS genes (SQSTM1, VCP, NEK1, TUBA4A, ANXA11) and deferred "
            "Mendelian loci lacked a unified genetic, structural, proteomics, and clinical-trial "
            "parity ledger clarifying why none warrant standalone portfolio accessions."
        ),
        "new_evidence_or_revision": (
            "(1) Autophagy, AAA+ ATPase & Cilia/Kinase Holds (NCT03693781, NCT07813858, NCT05136885, "
            "NCT03359538, NCT02223598, NCT04402541, PMID:39291166, PMID:40409314, PMID:37591957, "
            "PMID:39593143): SQSTM1 shows Tier-2 genetic burden (Hop P=0.6046), null Trautwig CSF (TMT ANOVA "
            "p=0.077; DIA p=0.777), and regimen-scoped autophagy futility across RAP-ALS, 2-dose Co-ALS "
            "(0.005 and 0.01 mg/kg/day; Modena follow-on NCT07813858), and HEALEY Regimen E (deaths "
            "6/120 vs 0/41 reg-matched placebo). VCP faces extreme pan-essentiality (DepMap -2.672, "
            "LOEUF=0.138; CB-5083 PDE6/GI toxicity NCT02223598/NCT02243917; PDE6-sparing CB-5339 "
            "NCT04402541 never entered ALS). NEK1 (3,858-bp CDS, 183 ClinVar P/LP) is proxy-held onto "
            "partner EALS-057 (CFAP410 768-bp ssAAV) as a packaging-pragmatic hold (reopen if CFAP410 "
            "fails to rescue NEK1 kinase-domain PTVs). (2) Cytoskeletal, Annexin & Scope Boundaries "
            "(NCT03713892, NCT07660614, PMID:38183652, PMID:39260416, PMID:42349418): TUBA4A shows "
            "Tier-2 genetic burden (Hop P=0.359), Guise single-MN loss (-2.187, p=0.00178) opposing sALS KD, "
            "and Huntington's-program CKD-504 (Phase 1 healthy-volunteer SAD/MAD NCT03713892; 0 ALS trials). "
            "ANXA11 FTLD-TDP-C fibrils (PDB 9FOF/9FOR) do not generalize to sALS and carrier pan-KD is "
            "contraindicated (Heffner 2026 PMID:42349418). SIGMAR1 ALS16 LoF, SPTLC1 (LTX-002 NCT07660614), "
            "CYLD, FIG4, CHCHD10, and MATR3 remain deferred."
        ),
        "portfolio_and_gate_consequence": (
            "Retains SQSTM1, VCP, NEK1, TUBA4A, and ANXA11 on Living Watch (adding NCT02223598, "
            "NCT03693781, and NCT03713892 to Tab 4) and documents exact Mendelian deferral boundaries; "
            "existing portfolio counts and tiers unchanged."
        ),
        "primary_sources": "PMID:39291166;PMID:40409314;PMID:37591957;PMID:39593143;PMID:38183652;PMID:39260416;PMID:42349418;NCT03693781;NCT07813858;NCT05136885;NCT03359538;NCT02223598;NCT02243917;NCT04402541;NCT03713892;NCT07660614",
        "verification_anchor": "RUN-P4-019",
    },
    {
        "update_id": "UPD-2026-12-11-04",
        "date_iso": "2026-12-11",
        "release_tag": "v2.9.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "EALS-002;EALS-011;EALS-018;EALS-024;EALS-043;EALS-044;EALS-045",
        "decision_impact": (
            "Completed 101-gene PXD062419 CSF peptidome sweep (C3/EALS-024 +2.7544; SLC12A5/EALS-011 "
            "target-only FDR=0.2036; DPP6/DPP10/CFL1 null), audited Chia 2025 Olink muscle/MR/base-rate "
            "limits, and quarantined control-free GSE204704 microglia; existing verdicts unchanged."
        ),
        "headline": "CSF Peptidome 101-Gene Sweep, Chia 2025 Olink Audit, and GSE204704 Microglia",
        "prior_state_or_assumption": (
            "PXD062419 Ulm CSF native peptidomics had been checked only for STMN2, Chia 2025 Olink "
            "plasma ALS panels lacked skeletal-muscle and UK Biobank base-rate checks, and GSE204704 "
            "live microglia lacked donor-level purity and control audits."
        ),
        "new_evidence_or_revision": (
            "(1) Ulm Native CSF Peptidome 101-Gene Sweep (PXD062419, Muqaku 2025 PMID:40681694; 48/48 "
            "run bijection, 7/7 published controls recovered): Partition across 101 targets yields 16 "
            "direct MS2 >=2, 2 mzIdentML exporter omissions (SQSTM1/OPTN), 2 LFQ-only, and 81 "
            "undetected native-fragment ceilings. C3 (EALS-024, C3f fragment) surges strongly "
            "(log2FC=+2.7544, MWU p=7.08e-7, 48/48 MS2), whereas SLC12A5 (EALS-011) is only nominal "
            "(-0.4344, p=0.0204, target-only BH-FDR=0.2036, 48/48 MS2), DPP6 (Simes p=0.803), DPP10 "
            "(p=0.210), and CFL1 (p=0.695) are null in native fragments, and C4B is shared-group "
            "ambiguous. (2) Chia 2025 Olink Plasma & GSE204704 Microglia (PMID:40830661, PMID:40728732): "
            "In Chia 2025, 19/33 differentially abundant proteins (17-protein core ML panel) are skeletal-muscle "
            "enriched, 0/13 tested proteins show MR causality (20 untested), only NEFL tracks presymptomatic "
            "time-to-onset alone (n=110), Discovery/Replication other neurological disease (OND) controls include "
            "0 neuromuscular mimics, and author Zenodo UK Biobank validation tables report random-forest precision "
            "0.0126 (vs glmnet 0.1429) at 13/23,614 (0.055%) prevalence. GSE204704 "
            "(7 confirmed ALS + 1 quarantined PSP, 0 controls) shows -0.4937 log2 DESeq2 compression "
            "and spinal lymphocyte infiltration (15.95% vs 0.51% BA4, Wilcoxon p=0.0156)."
        ),
        "portfolio_and_gate_consequence": (
            "Confirms C3f CSF elevation alongside EALS-024 clinical-futility decoupling, keeps native "
            "peptidome nulls and control-free GSE204704 outside falsification votes, and flags plasma "
            "Olink neuromuscular-mimic and base-rate limits; 0 tier changes."
        ),
        "primary_sources": "PMID:40681694;PMID:40830661;PMID:40728732",
        "verification_anchor": "RUN-P4-019",
    },
    {
        "update_id": "UPD-2026-12-11-03",
        "date_iso": "2026-12-11",
        "release_tag": "v2.9.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-007;EALS-001;EALS-002;EALS-006;EALS-058",
        "decision_impact": (
            "Audited GSE287257 cervical spinal snRNA (8 ALS vs 4 Ctrl) and GSE255606 organ-chips: "
            "EALS-007 IL1RL1 stays Unproven / Untested (strict sex-adjusted null, 1-donor capillary "
            "concentration, isoform-blind), and cervical RIPK1 mRNA is null; existing verdicts unchanged."
        ),
        "headline": "Cervical Spinal snRNA IL1RL1 Concentration, Null RIPK1, and Organ-Chip Limits",
        "prior_state_or_assumption": (
            "Liao 2026 reported opposite-sign spinal vs cortical endothelial IL1RL1 shifts using "
            "cell-level differential tests without donor-collapsed sex-adjusted models, capillary donor "
            "concentration checks, or paired RIPK1 and organ-chip cryptic-splicing audits."
        ),
        "new_evidence_or_revision": (
            "(1) GSE287257 Cervical Spinal snRNA (Zelic 2025 PMID:40132594; Liao 2026 PMID:42864685; "
            "8 ALS vs 4 Ctrl NIH donors, minimum exact permutation p=0.00202, MDE80=2.059 SD): EALS-007 "
            "IL1RL1 shows suggestive, donor-concentrated endothelial elevation (broad log2CPM +2.9434, "
            "Welch p=0.0456, BH-FDR=0.1904, exact perm p=0.0889, sex-adj HC3 p=0.0523; strict DESeq2 "
            "+3.337, Welch p=0.0345, sex-adj HC3 p=0.1139; 4/8 broad vs 3/8 strict ALS donors >=10%). "
            "Pooled capillary positivity (10/59 [16.95%] vs 1/96 [1.04%]) is driven 8/10 (80.0%) by "
            "one donor (5724; 5/8 ALS donors have 0 strict capillary IL1RL1+ nuclei), venous is 15/89 "
            "(16.85%) vs 1/37 (2.70%), and arterial is 0/26. The dataset is isoform-blind (sST2 vs "
            "ST2L), lacks terminal ventilation/hypoxia covariates, and opposes pseudoreplicated Liao/"
            "Pineda cortex (-1.385). Cervical RIPK1 mRNA is null in microglia (-0.0941, perm p=0.267) "
            "and strict endothelium (-0.3331, p=0.298; RNA != pS166 activity). (2) GSE255606 Organ-"
            "Chips (Lall 2025 PMID:40562033): 16 unique male Answer ALS iPSC lines (0 BMEC libraries; "
            "bulk GSE255602 + snRNA GSE255605 linked in the Answer ALS iPSC overlap cluster) lack basal "
            "TDP-43 cryptic splicing."
        ),
        "portfolio_and_gate_consequence": (
            "Keeps EALS-007 (IL1RL1/sST2) Unproven / Untested behind isoform-resolved sST2 vs ST2L "
            "human spinal verification, adds the 19th overlap group (NIH cervical spinal snRNA) and "
            "extends the MIT/Pineda cortex and Answer ALS iPSC overlap clusters; existing tiers unchanged."
        ),
        "primary_sources": "PMID:40132594;PMID:42864685;PMID:40562033",
        "verification_anchor": "RUN-P4-019",
    },
    {
        "update_id": "UPD-2026-12-11-02",
        "date_iso": "2026-12-11",
        "release_tag": "v2.9.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-001;EALS-002;EALS-006;EALS-014;EALS-034;EALS-037;EALS-039;EALS-040",
        "decision_impact": (
            "Closed 15/19 cancer-line TDP-43 eCLIP blindspots with human neuronal eCLIP (6/12 promoted "
            "leads hit at 0 bp; EALS-006 peak-free) and quarantined GSE254209 CHMP7 public Control IP "
            "on rDNA/sex/lineage mismatch; existing verdicts unchanged."
        ),
        "headline": "Human Neuronal TDP-43 eCLIP Map and GSE254209 CHMP7 Control IP Quarantine",
        "prior_state_or_assumption": (
            "Nineteen of 35 cis-regulatory SSO windows sat unexpressed in K562/HepG2 ENCODE eCLIP, "
            "and public GSE254209 CHMP7 eCLIP BigWigs had not been audited for donor sex, cell-lineage "
            "identity, or 45S rDNA contamination."
        ),
        "new_evidence_or_revision": (
            "(1) Human Neuronal TDP-43 eCLIP Across 35 SSO Windows (GSE276985 Rhine 2025 PMID:40456907 "
            "+ GSE122648 Tam 2019 PMID:31665631, SH-SY5Y liftover 36,697/36,716 = 99.95%): Closed "
            "15/19 previously unexpressed windows (4 DLGAP1/PTPRT windows remain sensitivity-bounded). "
            "Partition across 35 windows: 7 unstressed NGN2 0 bp + 5 SH-SY5Y 0 bp with NGN2 +/-50 bp "
            "+ 4 SH-SY5Y-only 0 bp + 3 arsenite-only 0 bp + 9 well-covered no-peak + 7 low-count "
            "bounded. Six of 12 promoted leads show 0-bp neuronal TDP-43 binding (EALS-001 UNC13A, "
            "EALS-002 STMN2, EALS-034 ATG4B, EALS-037 CELF5, EALS-039 PFKP, EALS-040 TRAPPC12; "
            "cryptic-3'SS mimicry prudent WT check), whereas EALS-006 KCNQ2 lead is peak-free and "
            "backup #3 hits arsenite-only under enhancer-displacement risk. (2) GSE254209 CHMP7 eCLIP "
            "Forensic Quarantine (Al-Azzam 2024 PMID:39486415): Public GEO Control IPs contain 83.76% "
            "and 87.0% 45S rDNA and exhibit an epithelial/female lineage-sex mismatch against male XY "
            "Control Input, quarantining all 11/11 (0/11 passing) public ALS-minus-Control intron comparisons; "
            "matched within-group fALS/sALS pairs preserve RNU6 enrichment (+0.7537/+0.5541)."
        ),
        "portfolio_and_gate_consequence": (
            "Resolves neuronal TDP-43 occupancy across 31/35 SSO windows while retaining WT bystander "
            "checks, keeps EALS-014 (CHMP7) RNA-binding safety Unproven / Untested until clean donor-"
            "matched controls post, and links GSE276985 into the in vitro TDP-43 knockdown overlap cluster; "
            "existing tiers unchanged."
        ),
        "primary_sources": "PMID:40456907;PMID:31665631;PMID:39486415",
        "verification_anchor": "RUN-P4-019",
    },
    {
        "update_id": "UPD-2026-12-11-01",
        "date_iso": "2026-12-11",
        "release_tag": "v2.9.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-015;EALS-001;EALS-002;EALS-030;EALS-056",
        "decision_impact": (
            "Audited Sinha 2025 and Zeng 2025 NMD-inhibited TDP-43 splicing preprints, identifying "
            "TARDBP KD-depth confounding in both studies, confirming G2E3 coding-transcript loss "
            "with triple-KD paradox (EALS-015), and holding DNMT3A as CHIP-confounded Watch."
        ),
        "headline": "NMD Splicing Preprints, TARDBP Depth Confounding, and G2E3 Coding-Loss Audit",
        "prior_state_or_assumption": (
            "Two 2025 bioRxiv preprints reporting hundreds of NMD-masked TDP-43 cryptic exons had not "
            "been audited with comprehensive-GTF NMD-excluded DESeq2 size factors, TARDBP knockdown-"
            "depth parity checks, or full-transcript G2E3 coding-loss verification."
        ),
        "new_evidence_or_revision": (
            "(1) Comprehensive-GTF NMD-Excluded Reanalysis & KD-Depth Kill-Switch (Sinha 2025 "
            "GSE307054 PMID:40667039 + local-only Zeng 2025 PMID:40672339, both bioRxiv preprints): "
            "Excluding 7,883 GENCODE v46 NMD transcripts (12,181 non-NMD protein-coding genes used) "
            "triggers a TARDBP knockdown-depth parity alert in BOTH preprints (GSE307054 2.02x and "
            "1.939x deeper TARDBP KD under NMD inhibition; Zeng TARDBP log2FC=-0.6147 alongside whole-gene "
            "STMN2 bulk RNA +0.7058 [opposite to GSE307054 depletion] plus ISR stress). Partitioning yields "
            "421 Sinha rows (89 strict NMD-masked, 96 known-enhanced, 109+19 WT-NMDi quarantined, 103 "
            "low-delta, 5 NA), 2,565 Zeng Table S10 events (1,116 scrambled+SMG1i overlap: 966 independent, "
            "85 intermediate, 65 potentiated; 1,449 clean), and 12 cross-study genes (7 exact +/-3 bp + "
            "5 distant). (2) EALS-015 G2E3 & DNMT3A Watch (PMID:41917433): Zero full-length GENCODE v46 "
            "G2E3 coding transcripts bypass the Intron-1 cryptic exon, yet inclusion paradoxically falls "
            "from 38.3% to 3.2% under TDP-43+XRN1+UPF1 triple KD (vs. 30.6% under UPF1/SMG6 double KD) "
            "with flat/up bulk mRNA and nominal Hop 2026 exome burden (P=0.0127, URV OR=1.695). DNMT3A "
            "carries gnomAD somatic clonal-hematopoiesis (CHIP) outlier LoF (LOEUF=1.998)."
        ),
        "portfolio_and_gate_consequence": (
            "Adds 0 NMD-only portfolio candidates, records the G2E3 coding-loss vs triple-KD paradox "
            "on EALS-015, holds DNMT3A/KIAA1549L/KIF21A on Watch, and links both preprints into the "
            "in vitro TDP-43 knockdown overlap cluster; existing tiers and ranks unchanged."
        ),
        "primary_sources": "PMID:40667039;PMID:40672339;PMID:41917433",
        "verification_anchor": "RUN-P4-019",
    },
]
