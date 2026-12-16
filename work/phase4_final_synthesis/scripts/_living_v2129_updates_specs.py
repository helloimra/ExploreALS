"""v2.12.9 Living Research Log entries (UPD-2026-12-15-08..09; UPD-2026-12-16-01..02) and RUN-P4-038 metadata."""
from __future__ import annotations

RUN_P4_038_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-038",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/39a_refresh_citations_lock_v2129.py;"
        "work/phase4_final_synthesis/scripts/39b_v2129_empirical_qtl_and_audit_guardrails_eval.py;"
        "work/phase4_final_synthesis/scripts/39_register_living_intake_v2129.py"
    ),
    "output_artifacts": (
        "schemas/verified_citations_lock.json;"
        "work/phase4_final_synthesis/outputs/run_p4_038_v2129_empirical_qtl_and_audit_guardrails_eval.json;"
        "registries/living_evidence_updates.csv;"
        "LICENSE-DATA.md"
    ),
    "datasets_used": "DS_NYGC_9REG_QTL;DS_GENCODE_V46_COMP_GTF;DS_PDB_4KC3;DS_PDB_2Z0D",
    "tools_and_skills_used": "pubmed-database;source-provenance-verification;living-evidence-intake",
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-16T01:00:00Z",
    "summary": (
        "Executed v2.12.9 Living Research Log synthesis and SHA-256-verified primary dataset validation "
        "(UPD-2026-12-15-08..09, UPD-2026-12-16-01..02; 140 log entries; 1,111 PMIDs, 981 DOIs, 273 "
        "ClinicalTrials.gov records / 298 total studies; 0 candidate additions; historical archive tables "
        "unchanged across all 58 hypotheses): reconciled chr14q12 (SCFD1 microglia-DOWN vs neuron/protein-UP "
        "across Fujita 2024 PMID:38514782, Bryois, MiGA, Young, Aygun, NYGC, and Wingo 2025 NHW/Hisp pQTLs, "
        "keeping G2E3 open) and chr17q11.2 (resolving Wingo SARM1 SMR -0.068714 to rs739439 p=2.54e-105 "
        "PP.H4=0.9995 vs 0/6 Fujita nuclear cell types, ruling out neighbor proteins, and quarantining "
        "cross-gene TMEM199 LeafCutter readthrough); locked empirical bio-AI calibration firewalls "
        "(CellGemma-E4B, TxGemma-2B, AlphaMissense on PDB 4KC3 and ATG4B Val319 on PDB 2Z0D); added "
        "15-locus ALS GWAS colocalization (6 ROSMAP discovery hits, 0/6 non-ROSMAP SNP coloc, adjacent "
        "CLCN3/NEK1 gene boundary, Wingo S11 TBK1 PWAS Z=-7.32), 14-biomarker QTL firewalls, allele-verified "
        "AlphaGenome 2, and YKT6 non-cryptic APA; and folded 15 returned AlphaFold 3 multimers (unproven "
        "hypotheses; 6LT0 C9orf72 1.30 \u00c5 benchmark; CFAP410-NEK1/FBXO3, KCNQ2 DeltaE5, CYFIP2 WRC, "
        "STMN2 pSer62, YKT6 SNARE, DNAJC7-HSPA8, null CHMP7-SUN1), quarantined rigid Vina and grid pockets, "
        "and verified GENCODE v46 KALRN Kalirin-7 sparing (181.2 kb upstream) plus Hop 2026 3-node "
        "EALS-015 pleiotropy with Section 5 non-commercial license segregation."
    ),
}

V2129_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-15-08",
        "date_iso": "2026-12-15",
        "release_tag": "v2.12.9",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-015;EALS-030",
        "decision_impact": (
            "Validates opposite-sign SCFD1 microglia-down vs neuron/protein-up polarity at chr14q12 "
            "(keeping G2E3 open and barring naive bulk SCFD1 inhibition) and resolves Wingo SARM1 "
            "cortical pQTL SMR to post-transcriptional 3'UTR rs739439 without falsifying axonal "
            "SARM1 NADase inhibition (0 tier or frozen-CSV changes)."
        ),
        "headline": "Empirical Human Microglia, Neuron & Brain pQTL Reconciliation at 14q12 and 17q11.2",
        "prior_state_or_assumption": (
            "Opposite-sign SCFD1 cis-regulation at chr14q12 and Wingo 2025 cortical SARM1 pQTL "
            "negative SMR polarity (-0.0687) at chr17q11.2 remained unresolved against multi-cohort "
            "human microglial, neuronal, spinal LeafCutter, and full brain pQTL summary statistics."
        ),
        "new_evidence_or_revision": (
            "(1) chr14q12 (EALS-015): Allele-aligned cis-eQTLs vs van Rheenen GWAS (PMID:34873335) "
            "confirm SCFD1 drops per risk allele A (rs229143/rs229194/rs7154847) across all 4 "
            "primary human brain microglia cohorts: Fujita 2024 ROSMAP (PMID:38514782, N=424, "
            "b=-0.447, p=2.38e-15, H4=0.936), Bryois (PMID:35915177, H4=0.880), MiGA "
            "(PMID:34992268, H4=0.920/0.930), and Young (PMID:34083789, p=0.0139; plus iMGL "
            "PMID:43045849). Neurons and brain protein shift upward: Fujita Exc/Inh "
            "(p=3.45e-68/6.83e-37, H4=0.940/0.943), Bryois (H4=0.911/0.922), Aygun "
            "(PMID:34416157, H4=0.921), NYGC BA4 (p=6.30e-9), and Wingo NHW/Hisp pQTLs "
            "(PMID:40921788, rs7154847 p=1.61e-56, H4=0.954; Hisp H4=0.936). Bulk spinal cord "
            "cancels (Humphrey PMID:36482247), while G2E3 stays an open rival (down in ROSMAP "
            "PMID:28869584 H4=0.929 and Humphrey cervical spinal cord; null in microglia). "
            "(2) chr17q11.2 (EALS-030): Full Wingo NHW pQTLs solve the Table S3 omission: "
            "rs739439 is absent in African ancestry (dropped by MESuSiE) yet drives NHW SARM1 "
            "protein (b_risk=-1.1235, p=2.54e-105, SuSiE PIP=1.000, H4=0.9995; Hisp p=1.43e-14, "
            "H4=0.9993), matching Table S11 SMR -0.068714 while neighbor proteins are null or "
            "distinct (SLC46A1 p=0.966, TMEM199 p=0.733, POLDIP2 H3=0.903). Zero of 6 Fujita "
            "ROSMAP nuclear cell types show a SARM1 eQTL at rs739439 (p=0.18-0.99) despite "
            "ROSMAP mature bulk polyA b=-0.274 (p=8.54e-6, H4=0.9924), strongly supporting "
            "post-transcriptional 3'UTR decoupling. Humphrey spinal LeafCutter shows 0/3 levels "
            "with rs35714695 p<0.05 (TMEM199 Exon 5-6 readthrough quarantined); eQTL Catalogue "
            "R7 credible-set tables (PMID:34493866) show CommonMind (PMID:27668389) and BrainSeq "
            "(PMID:30050107) txrev led by rs2239910."
        ),
        "portfolio_and_gate_consequence": (
            "Syncs EALS-015 and EALS-030 anchors, locks 8 cohort/compendium PMIDs (incl. Fujita "
            "2024 PMID:38514782), and keeps EALS-015 guarded against pan-CNS SCFD1 inhibition "
            "without falsifying EALS-030 axonal NADase inhibition (historical archive tables unchanged)."
        ),
        "primary_sources": (
            "PMID:34873335;PMID:35915177;PMID:36482247;PMID:38514782;PMID:40921788;"
            "PMID:34992268;PMID:34083789;PMID:34416157;PMID:28869584;PMID:27668389;"
            "PMID:30050107;PMID:34493866;PMID:43045849"
        ),
        "verification_anchor": "RUN-P4-038",
    },
    {
        "update_id": "UPD-2026-12-15-09",
        "date_iso": "2026-12-15",
        "release_tag": "v2.12.9",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-007;EALS-019;EALS-020;EALS-034",
        "decision_impact": (
            "Establishes empirical calibration firewalls for CellGemma-E4B, TxGemma-2B, and "
            "AlphaMissense on human ALS datasets: blocks neuronal CellGemma and memorized BBB "
            "models from ranking targets, flags AlphaMissense immune-receptor blind spots on "
            "IL1RL1/IL33, and preserves non-commercial license segregation."
        ),
        "headline": "Empirical Bio-AI Calibration Firewalls for CellGemma, TxGemma & AlphaMissense",
        "prior_state_or_assumption": (
            "Pretrained single-cell perturbation models (CellGemma), ADMET foundation models "
            "(TxGemma), and missense interface predictors (AlphaMissense) had not been "
            "head-to-head calibrated against human ALS perturbation ground truth, unbound CNS "
            "Kp,uu benchmarks, or cognate PDB receptor complexes."
        ),
        "new_evidence_or_revision": (
            "(1) CellGemma-E4B & TxGemma-2B Empirical Bounds: In human PBMC interferon benchmarks, "
            "CellGemma-E4B recovers canonical myeloid/NK stimulation (15 enriched panels p<0.001), "
            "yet fails ALS CNS transfer with Baricitinib ISG sign inversion (predicting IRF/IFIT "
            "upregulation instead of JAK1/2 suppression on EALS-019 microglia) and neuronal "
            "manifold collapse (Riluzole rho=-0.452 in full BF16 vs human iPSC-MN ground truth), "
            "classifying CNS perturbation predictions as domain-shift unproven. Across 36 drugs "
            "with measured unbound CNS Kp,uu, TxGemma-2B BBB_Martins (PMID:22612593) drops from "
            "memorized AUROC 1.000 (12 in-TDC BBB_Martins drugs) to held-out 0.771 (24 prospective drugs, "
            "below Wager CNS MPO 0.778; 0.754 vs 0.758 across 22 human-measured drugs), while "
            "Pgp_Broccatelli (PMID:21341745) measures P-gp inhibition rather than efflux transport "
            "(all-36 AUROC 0.717 vs Wager 0.772; TDC BBB_Martins subset 0.484; flagging CNS-penetrant "
            "EALS-020 Apilimod at 0.971) and DILI AUROC sits at 0.570. "
            "(2) AlphaMissense Blind Spot & ATG4B Interface Severing: Across 79 scored AFDB "
            "complexes (PMID:37733863; AF3 PMID:38718835; Borzoi PMID:39779956), AlphaMissense "
            "shows zero enrichment on the AFDB IL1RL1/IL33 complex anchored to crystal PDB 4KC3 "
            "(interface 0.355 vs surface 0.365, p=0.625), barring AlphaMissense from excluding "
            "EALS-007 binding sites. Conversely, Torres 2024 (PMID:39305312) ATG4B Exon-10 Val319 "
            "truncation (aa 320-393) severs 33.3-38.3% of LC3/GABARAP interface residues across 5 "
            "AFDB complexes (4 human + mouse Gabarapl2; truncated crystal PDB 2Z0D 3/39 = 7.7%). "
            "Zero raw non-commercial payloads are re-hosted."
        ),
        "portfolio_and_gate_consequence": (
            "Syncs EALS-007, EALS-019, EALS-020, and EALS-034 method guardrails, adds the HAI-DEF "
            "and AlphaMissense non-commercial notice across LICENSE-DATA.md, CITATION.cff, and "
            "README.md, and locks 5 benchmark PMIDs (0 tier changes; historical archive tables unchanged)."
        ),
        "primary_sources": (
            "PMID:21341745;PMID:22612593;PMID:37733863;PMID:38718835;PMID:39779956;PMID:39305312"
        ),
        "verification_anchor": "RUN-P4-038",
    },
    {
        "update_id": "UPD-2026-12-16-01",
        "date_iso": "2026-12-16",
        "release_tag": "v2.12.9",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-006;EALS-007;EALS-017;EALS-023;EALS-031;EALS-043;EALS-044;EALS-045;EALS-058",
        "decision_impact": (
            "Surfaces 6 overlapping ROSMAP GWAS discovery candidates (0/6 non-ROSMAP coloc; "
            "Wingo S11 confirms TBK1), establishes symmetric 14-biomarker brain/spinal QTL "
            "firewalls, and adds allele-verified AlphaGenome 2 and YKT6 non-cryptic APA anchors "
            "(0 tier or historical archive table changes)."
        ),
        "headline": "ALS GWAS Colocalization, 14-Biomarker QTL Firewall & Allele-Verified AlphaGenome 2",
        "prior_state_or_assumption": (
            "Multi-locus ALS GWAS colocalization outside chr14q12/chr17q11.2, systematic brain "
            "and spinal cis-QTL confounding across 14 ALS CSF biomarkers, and allele-verified "
            "single-cell AlphaGenome 2 cis-interval rescoring had not been integrated."
        ),
        "new_evidence_or_revision": (
            "(1) GWAS Colocalization & 14-Biomarker QTL Firewall: Stratified coloc.abf across "
            "van Rheenen GWAS (PMID:34873335), Fujita N=424 snRNA (PMID:38514782), Wingo 2025 "
            "pQTLs (PMID:40921788), and Humphrey cord QTLs (PMID:36482247) surfaces 6 ROSMAP "
            "hits (PP.H4>=0.50: CLCN3 0.9696, SPATA2 0.9604, MOBP 0.9598, GPX3 0.8109, XPOT "
            "0.5941, ZDHHC6 0.5908; 0/6 non-ROSMAP coloc; coloc.susie needed). At rs62333164, "
            "NEK1 drops (Fujita Inh b=-0.226, p=6.22e-8) yet fails single-causal coloc "
            "(H3=0.9948) across the adjacent CLCN3/NEK1 GENCODE v46 boundary (0-bp gap; MANE "
            "TSSs 8.0 kb), while XPOT fails brain pQTL coloc (H4=0.0069) and Wingo S11 confirms "
            "TBK1 (PWAS Z=-7.32, P=2.54e-13, HEIDI=0.745), MOBP, SPATA2, and CLCN3. Across 14 "
            "biomarkers, genome-wide DLPFC tryptic cis-pQTLs modulate brain protein (candidate "
            "CSF confounders) for GPNMB (rs858239 p=2.41e-68), DPP10 (rs6735355 p=5.45e-54), "
            "CFL1 (rs1939212 p=1.41e-37), and CHI3L1 (rs10399931 p=1.19e-9), with DPP6 RNA "
            "(Fujita Oli 1.84e-40) and spinal QTLs on DLPFC-absent CHIT1 (Cervical sQTL "
            "1.06e-21), IL1RL1 (Lumbar 3.48e-17), IL2RA (1.27e-11), and CHI3L2 (1.56e-6; CCL2 "
            "and IL2RB null spinal FDR); cis-Bonferroni NEFL (1.12e-6), NEFH (3.20e-6), NPTX2 "
            "(2.08e-5), and MS-vs-immunoassay firewalls bar certifying living CSF markers clean. "
            "(2) Allele-Verified AlphaGenome 2 & APA: AG2 recovers IL1RL1 rs1420101 endothelial "
            "splicing (216.8x vs BA4 excitatory), MOBP rs631312 (+0.0327), GPNMB (expression "
            "-0.330, splice-junction 0.351), CFL1 (splice-junction 0.4175, polyA 0.0419), CHI3L1 "
            "(-0.0531), and TNIP1 rs10463311 (0.3569 vs <0.01 GPX3). Across 35 cis-intervals "
            "(13 genes), WT AG1-vs-AG2 rho=0.3844 (p=0.0226; N=13 rho=0.3516, p=0.2387) shows "
            "KCNQ2 BA4 max |splice/polyA| score on Window #3 (0.0901) exceeds Lead #5 (0.0270). "
            "Zeng (PMID:41120750) and Bryce-Smith (PMID:41120751) confirm YKT6 non-cryptic "
            "3'UTR lengthening (+0.1417; GSE296716 -0.2634, 8 h t1/2 3.91 to 3.69 h)."
        ),
        "portfolio_and_gate_consequence": (
            "Syncs EALS-006, EALS-007, EALS-017, EALS-023, EALS-031, EALS-043, EALS-044, EALS-045, "
            "and EALS-058 anchors, keeping all 6 ROSMAP coloc loci off-portfolio pending coloc.susie "
            "and non-ROSMAP replication (0 tier or historical archive table changes)."
        ),
        "primary_sources": (
            "PMID:34873335;PMID:36482247;PMID:38514782;PMID:40921788;PMID:41120750;PMID:41120751"
        ),
        "verification_anchor": "RUN-P4-038",
    },
    {
        "update_id": "UPD-2026-12-16-02",
        "date_iso": "2026-12-16",
        "release_tag": "v2.12.9",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-002;EALS-006;EALS-014;EALS-015;EALS-023;EALS-035;EALS-039;EALS-053;EALS-055;EALS-056;EALS-057",
        "decision_impact": (
            "Integrates 15 AlphaFold 3 multimers as strictly unproven structural hypotheses, "
            "quarantines rigid Vina docking (Apilimod decoy failure) and grid pockets, verifies "
            "KALRN Kalirin-7 sparing (181.2 kb upstream) and Hop 2026 3-node EALS-015 pleiotropy "
            "(0 tier or historical archive table changes)."
        ),
        "headline": "15 AlphaFold 3 Multimers, Rigid-Docking Quarantine & Exon-Truncation / Rare-Burden Audits",
        "prior_state_or_assumption": (
            "Portfolio protein complexes, rigid-receptor Vina selectivity benchmarks, cryptic "
            "exon-truncation domain overlays across 9 genes, and phenotype-deconfounded rare "
            "exome/ClinVar audits across 22 genes had not been systematically scored."
        ),
        "new_evidence_or_revision": (
            "(1) 15 AlphaFold 3 Multimers (Unproven) & Docking Quarantine: Non-commercial AF3 "
            "models (PMID:38718835; .cif/PAE excluded) recover 6LT0 C9orf72 (1.30/1.31 \u00c5; "
            "trimer 4.71/4.47 \u00c5, SMCR8 hinge) and yield unproven models: CFAP410-NEK1 CID "
            "(ipSAE=0.8504, ipTM=0.63; full-length 0.7843, 23/29 CID) occludes 16/18 (88.9%) of "
            "FBXO3 (ipSAE=0.3863; p.V58L 13.93-14.36 \u00c5 away); KCNQ2 DeltaE5 (1:2:1) drops "
            "ipTM 0.73 to 0.58 and widens TIGYGD Thr asymmetry 0.09 to 1.82 \u00c5; CYFIP2 "
            "Ex19-20 loses 80.24% NCKAP1 (167 to 33) and 69.52% WASF1 (187 to 57; ipTM 0.81 to "
            "0.70); STMN2 pSer62 (ipTM=0.83, pLDDT=86.14) forms a 2.80 \u00c5 H-bond to TUBA4A "
            "Asp345; STX17-SNAP29-YKT6 (ipTM=0.67) places Tyr64 8.11 \u00c5 from STX17 (10 Longin "
            "contacts; Cys195 3.31 \u00c5); DNAJC7 E425 (4.08 \u00c5 to HSPA8) binds HSPA8-ATP "
            "(0.61/0.97; TDP-43 ipSAE=0.0); CHMP7-SUN1 is null (ipTM 0.14-0.18; full-length 29/29 "
            "luminal >250 aa artifact). Rigid Vina (22/22, 12 PDBs) fails Apilimod decoy (-9.75 "
            "vs cross-docked G150 -8.06 kcal/mol in cGAS 9MDC PMID:39691514; 6MJW PMID:31113940), "
            "and grid pockets (4,087-7,650 \u00c5\u00b3; YKT6 WT/Y64C 35.12 \u00c5) are quarantined. "
            "(2) Truncation & Rare-Variant Audits: Conditional on NMD escape (PMID:35197628), "
            "CYFIP2 (69.84%, 213/305) and PFKP (20.0%, 13/65) sever AFDB interfaces; GENCODE v46 "
            "Kalirin-7 (ENST00000240874, 1,663 aa) ends 181.2 kb upstream of cryptic exon "
            "124,701,092 (spared; Kalirin-12 loses 10.7% aa 2,666-2,986; Spillman PMID:42789089 "
            "MOESM3 iPSC-N synaptosome p=0.802 vs MOESM1 brain p=0.0921; GSE296716 PMID:41120751 "
            "log2FC=-0.1807). Hop 2026 (PMID:41917433) flags EALS-015 ARHGAP5 (P=0.001045) and "
            "G2E3 (P=0.01268, PHD P=0.000938) vs SCFD1 (P=0.4217); ClinVar removes 582 non-ALS "
            "KIF5A hits (195 <=350); Zhou 2026 (PMID:41986690 Tables 5/7) flags 3 TUBA4A SNVs; "
            "SOD1 2C9V dimer sites sit 5/6 on CN10>=18 beta-edges (CN10<=17 OR=0.547)."
        ),
        "portfolio_and_gate_consequence": (
            "Syncs EALS-002, EALS-006, EALS-014, EALS-015, EALS-023, EALS-035, EALS-039, EALS-053, "
            "EALS-055, EALS-056, and EALS-057 guardrails and logs follow-up review criteria on "
            "KALRN, EALS-015, and YKT6 under Section 5 non-commercial terms (0 tier or historical "
            "archive table changes)."
        ),
        "primary_sources": (
            "PMID:31113940;PMID:35197628;PMID:38718835;PMID:39691514;PMID:41120751;PMID:41917433;PMID:41986690;PMID:42789089"
        ),
        "verification_anchor": "RUN-P4-038",
    },
]
