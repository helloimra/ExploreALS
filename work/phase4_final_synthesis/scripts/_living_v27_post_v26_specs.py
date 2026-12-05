"""Specifications for ExploreALS v2.7.0 Living-Evidence Synthesis (RUN-P4-013) & Targeted Portfolio Precision Refinements."""
from __future__ import annotations

RUN_P4_013_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-013",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/14_register_living_intake_v27.py;"
        "work/phase4_final_synthesis/scripts/03b_apply_nov2026_retrospective_registries.py;"
        "work/phase4_final_synthesis/scripts/01_build_phase4_unified_portfolio.py;"
        "scripts/build_clinical_trials_ledger.py"
    ),
    "output_artifacts": (
        "registries/living_evidence_updates.csv;registries/analysis_runs.csv;"
        "registries/datasets_manifest.csv;registries/cohort_overlap_map.csv;"
        "registries/clinical_trials_ledger.csv;registries/phase4_unified_portfolio.csv"
    ),
    "datasets_used": (
        "DS_ZENODO_17467446;DS_ZENODO_22701437;DS_PXD043641_KONIG;"
        "DS_PXD058981_SCIALO;DS_PXD061429_COX;DS_PXD054548_NEURITE;"
        "DS_PXD063188_NUCCYTO;DS_PXD035026_NEALS_CSF"
    ),
    "tools_and_skills_used": (
        "pubmed-database;clinical-trials-database;literature-search-europepmc;"
        "carbon_als.finemapping;carbon_als.allostery_pkpd;carbon_als.public_apis;uv-python"
    ),
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-05T15:10:00Z",
    "summary": (
        "Compiled ten focused Living Research Log entries (UPD-2026-12-05-01 through UPD-2026-12-05-10; 66 total "
        "entries), expanded the synchronized ClinicalTrials.gov v2 ledger from 208 to 226 enrolled or active ALS "
        "trials (plus 4 net-new regional interventional trials and 1 German-EU cross-registration), registered "
        "OVL_NEALS_CSF (15 to 16 donor-overlap clusters), and registered 8 fail-closed open datasets (47 to 55 "
        "core datasets; 771 PMIDs, 565 DOIs, and 226 NCTs locked) while preserving all 57 hypothesis ranks, "
        "tiers, hurdle counts, and triage verdicts. Synthesizes 744-citation retraction/errata review (0 unexpected "
        "retractions), cross-ancestry fine-mapping (SARM1 cortical eQTL initial FDR threshold failure and chr14q12 "
        "SCFD1/G2E3 gating), dimer-to-octamer SARM1 washout bounds, Tier-2 intrathecal ASO delivery and NDEV physics, "
        "4 compartment/seeded TDP-43 proteomics cohorts, unimodal CSF BCSFB continuum and PXD035026 longitudinal "
        "slopes, biomarker co-pathology sensitivity, neuroimmune TBK1-IFN-beta-PSMB8 clearance trade-off, symmetric "
        "5-gene screening holding at 57 (SPTLC1/TMEM175 watches), and dual STMN2 ASO clinical crowding."
    ),
}

# Targeted v2.7.0 precision annotations for existing portfolio records (0 tier, decision, rank, or hurdle flips across all 57 rows)
V27_PORTFOLIO_CELL_OVERRIDES: dict[str, dict[str, object]] = {
    "C001": {
        "key_quantitative_anchor_replacements": [
            (
                "DNA-gapmer RNASET2/DNASE2 shifts stay an unproven monitoring gate for DNA-free 2'-MOE SSOs)",
                "DNA-gapmer RNASET2/DNASE2 shifts stay an unproven monitoring gate for DNA-free 2'-MOE SSOs; Tier-2 IT-ASO stoichiometry confirms 8.536:1 divalent-cation margin at 9 mg/5 mL [0.15-0.58 mg-equivalent per strand at BA4], 12/120 modeled NDEV dPCR assay scenarios clearing LoD>=95%, CpG=0 on lead Window #2, baseline neurite enrichment in PXD054548 PMID:40737092, and DEVOTE nusinersen NfL erratum PMID:42026265 on PMID:41634391)",
            ),
        ],
    },
    "C002": {
        "key_quantitative_anchor_replacements": [
            (
                "BIIB078 RNASET2/DNASE2 monitoring stays unproven for DNA-free 2'-MOE SSOs)",
                "BIIB078 RNASET2/DNASE2 monitoring stays unproven for DNA-free 2'-MOE SSOs; dual intrathecal STMN2 ASO clinical crowding spans QRL-201 NCT05633459 and Biogen/Ionis BIIB147 NCT07855211 [N=69 recruiting as of Dec 2026, 12-20 wk MAD + OLE; STMN2 target per Biogen SEC disclosures] alongside pan-TDP-43 VectorY ICM AAV5 intrabody VTx-002 NCT07287397; promoted STMN2 Window #2 carries the sole CpG=1 5-methylcytosine motif among Tier-2 leads, seeded SH-SY5Y TDP-43 DIA PXD058981 PMID:40157355 confirms STMN2 loss [-0.976 log2FC], and DEVOTE erratum PMID:42026265 is noted)",
            ),
        ],
    },
    "C006": {
        "key_quantitative_anchor_replacements": [
            (
                "detects sparse 1-probe cryptic KCNQ2 within excitatory neurons [partner-ratio p=0.0117, FDR=0.280]).",
                "detects sparse 1-probe cryptic KCNQ2 within excitatory neurons [partner-ratio p=0.0117, FDR=0.280]; primary literature review confirms all 4 clinical small-molecule openers [XEN1101 PMID:39853501 / PMID:42396991, BHV-7000, CB03-154 NCT07082192, QRL-101] lack peer-reviewed W236L mutagenesis, while Tier-2 IT-ASO stoichiometry confirms 8.536:1 divalent-cation margin at 9 mg/5 mL and 12/120 modeled NDEV assay scenarios clearing LoD>=95%).",
            ),
        ],
    },
    "S06": {
        "key_quantitative_anchor_replacements": [
            (
                "and NYGC neocortical-only inverse SARM1 eQTL polarity (lateral motor cortex PP.H4=0.971 vs. spinal distinct PP.H3=0.66-0.88).",
                "while cross-ancestry NYGC fine-mapping shows lateral motor cortex SARM1 cis-eQTL [PP.H4=0.9712] fails the initial cis-eQTL FDR threshold [q=0.2099, 0 SuSiE QTL CS; across 5 regionally FDR-passing chr17q11.2 locus genes, 3/5 [SARM1/POLDIP2/TMEM199] are spinal PP.H3-distinct, 2/5 [VTN/NLK] are spinal low/null, and 0/5 colocalize in spinal cord]; modeled extrapolation from Ro n=2 fit [L=73 +/- 71, no octamer refit] across 48 parameter regimes yields 0.0 h paradoxical dwell for T-lock and state-neutral c=1.0 [algebraic property of pure 2-state MWC, human washout unmeasured; 3.13% n=2 catastrophic 1:1 floor compresses to 0.0% at n=8] vs. 163.2 h BEXi median full-curve dwell across 28 viable regimes [distinct from illustrative 39.9-79.7 h 10x sub-IC50 band at t1/2=12-24 h].",
            ),
        ],
    },
    "S07": {
        "key_quantitative_anchor_replacements": [
            (
                "require polyspecific measles-rubella-zoster (MRZ) negative controls",
                "require polyspecific measles-rubella-zoster (MRZ) negative controls; bulk CNS CD247 colocalization is null [PP.H4=0.07755, peripheral Tregs untested], commercial Elecsys ECLIA vs. Simoa 6.566x blood-NfL scaling [PMID:42698124] and Olink Target 96 EPIC prediagnostic plasma NfL [PMID:42825398] reinforce the blood-NfL vs. CSF-pNfH firewall, modeled mixture sensitivity [assuming independent prevalence and non-response; PMID:42990486 preprint; MIROCALS did not exclude co-pathology] bounds Phase 3 event inflation [+39.3% Abeta-14% alone, +65.2% combined 18.6% non-responsive, +30.0% partial HR=0.85], and opposite-polarity 4-class/5-drug immunosuppression comparator basiliximab NCT01884571 plus tegoprubart NCT04322149 [PMID:39480764] and rituximab DRKS00030948/EUCT:2022-502743-35-00 [PMID:42902402] provide comparator context",
            ),
        ],
    },
    "DN-01": {
        "key_quantitative_anchor_replacements": [
            (
                "despite canonical TBK1-substrate drops.",
                "despite canonical TBK1-substrate drops; joint >=20-read gating in Costa 2026 iPSC-neuron splicing [Mendeley rd8kt4brt5.2] confirms pure iPSC motor-neuron-selective cryptic ATG4B [inverting in astrocyte co-culture], nucleo-cytoplasmic PXD063188 and spinal proteomics place ATG4B in protein depletion without confirmed aggregate capture, and Tier-2 IT-ASO stoichiometry confirms 8.536:1 divalent-cation margin at 9 mg/5 mL with CpG=0 on lead Window #2.",
            ),
        ],
    },
    "DN-04": {
        "key_quantitative_anchor_replacements": [
            (
                "(conditional 108-bp CE mod3=0 carries in-frame PTC at codon [30]).",
                "(conditional 108-bp CE mod3=0 carries in-frame PTC at codon [30]); GSE315777 rapid-autopsy sALS medulla shows only a nominal bulbar contrast [0 genome-wide FDR hits across 46 portfolio genes, PMID:42141072], while compartment-fractionated SH-SY5Y cells [E-MTAB-15653] confirm cytosolic NMD clearance.",
            ),
        ],
    },
    "C015": {
        "key_quantitative_anchor_replacements": [
            (
                "separates pan-CNS G2E3 sQTL/eQTL (PP.H4=0.951/0.929) from cortical-plus-cerebellar spinal-null SCFD1 eQTL (PP.H4=0.932).",
                "separates cortical/cerebellar G2E3 from SCFD1 while rs229243-to-rs10142331 LD drops from European r2=0.895 to African 0.2361 yet shared rs10142331 retains opposite cortical signs, G2E3 spinal eQTL fails the initial cis-eQTL FDR threshold in cervical [q=0.5112] and lumbar [q=0.1997] cord, and G2E3 protein is detected in 0/6 untargeted shotgun proteomics cohorts [mass-spectrometry detectability ceiling], leaving chr14q12 in Tier 3 with non-Alu 67-bp G2E3 SSO chr14:30564019-30564085 deferred pending targeted PRM-MS/IP-immunoblot plus paired CRISPRi/CRISPRa SCFD1-vs-G2E3 dissection.",
            ),
        ],
    },
    "C007": {
        "key_quantitative_anchor_replacements": [
            (
                "GTEx Lung 140.1 TPM & pan-ST2 astegolimab (ARNASA p=0.068 PMID:42150581) excluded.",
                "GTEx Lung 140.1 TPM & pan-ST2 astegolimab (ARNASA p=0.068 PMID:42150581) excluded; Liao 2026 vascular profiling [PMID:42864685, 0 IL1RL1 mentions in main text, not highlighted rather than confirmed null DE] plus complete-covariate NYGC spinal endothelial/agonal OLS [cervical p=0.851, lumbar p=0.092] and unimodal CSF blood-CSF barrier continuum [Hartigan dip p=0.292-0.859] leave Tier 3 exploratory status pending normoxic isoform-resolved CSF proof [CD98hc shuttle scale-bar erratum PMID:41986322 on PMID:39979268].",
            ),
        ],
    },
    "L01": {
        "key_quantitative_anchor_replacements": [
            (
                "sparing neuronal TBK1->IFN-beta->PSMB8 monomeric TDP-43 turnover PMID:42834122",
                "hypothesized to spare upstream neuronal TBK1-IFN-beta-PSMB8 monomeric TDP-43 turnover pending direct cGAS-KD testing [siSting abolishes clearance; cGAS KD untested in PMID:42834122]",
            ),
            (
                "nested AUC=0.600 vs non-nested 0.997, PMID:42222887).",
                "nested AUC=0.600 vs non-nested 0.997, PMID:42222887); Sakai 2026 [PMID:42834122] demonstrates neuronal TBK1-STING-IRF3-IFN-beta-IFNAR/JAK-PSMB8 clears monomeric TDP-43 [requiring neuronal PSMB8 counter-screening], while PDB 22UK NF023 [PMID:42810574] is a CNS-impermeant polyanionic tool and VENT-03 NCT07260877 remains lupus-only without CSF endpoints as of Dec 2026.",
            ),
        ],
    },
    "C019": {
        "key_quantitative_anchor_replacements": [
            (
                "blood SIGLEC1 collapse after 5-lineage leukocyte deconvolution (p=0.526).",
                "blood SIGLEC1 collapse after 5-lineage leukocyte deconvolution (p=0.526), Konig 2026 CRISPRi [PMID:41832177, PXD043641; Alzheimer's disease with TDP-43 pathology, extrapolated to ALS; TYK2 rank #3 vs. NYGC downregulated TYK2 motor cortex -0.391 / cervical -0.277 / lumbar -0.270], and Sakai 2026 [PMID:42834122] showing tofacitinib-sensitive IFNAR/JAK-PSMB8 mediates neuronal monomeric TDP-43 clearance.",
            ),
        ],
    },
    "S09": {
        "key_quantitative_anchor_replacements": [
            (
                "gates MN vs glial TPN-101-TP phosphorylation & ALS-validated ORF1p/L1HS enrichment.",
                "gates MN vs glial TPN-101-TP phosphorylation & ALS-validated ORF1p/L1HS enrichment; Zenodo 22701437 C9orf72 R-loop DRIP-seq confirms S9.6 RNase H specificity [99.47% matched iPSC ipsAls2 / 94.84% matched neural stem-cell nsAls3 ablation] yet yields null disease contrasts [iPSC p=0.286, neural stem cells p=0.933, 0 vs. 0 C9orf72 locus peaks].",
            ),
        ],
    },
    "L03": {
        "key_quantitative_anchor_replacements": [
            (
                "including unadjusted Visium composition and microglial ambient RNA) unproven.",
                "including unadjusted Visium composition and microglial ambient RNA) unproven; Miedema 2025 semantic dementia proteomics wording erratum PMID:41137098 on PMID:40713859 carries 0 data changes.",
            ),
        ],
    },
}
