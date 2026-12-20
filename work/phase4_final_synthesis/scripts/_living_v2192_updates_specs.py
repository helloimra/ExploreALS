"""Specifications for ExploreALS v2.19.2 Living Research Log:
  - 4 atomic v2.19.2 entries (UPD-2026-12-20-06 through UPD-2026-12-20-09; 177 -> 181 total)
    evaluating 18 non-commercial or unspecified-license preprints and companion tables from
    primary full texts, PDF, and staged open-access human ALS datasets (RUN-P4-050; 0 standalone
    admissions, 62 hypotheses unchanged, 0 diffs on all 10 pre-living frozen historical CSVs, and
    0 raw third-party non-commercial or Figshare files redistributed).
"""
from __future__ import annotations

V2192_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-20-06",
        "date_iso": "2026-12-20",
        "release_tag": "v2.19.2",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-030;EALS-002;EALS-039;EALS-054;EALS-053;EALS-058;EALS-019;EALS-055;EALS-009",
        "decision_impact": (
            "Adds full-text mechanistic, chemistry, and pan-ancestry boundaries across SARM1 (EALS-030) "
            "and cGAS-STING (EALS-053), corrects UPD-2026-12-19-05 PFN1 ER-phagy polarity to unproven, "
            "and holds SLC25A51 and NUDT9 off-portfolio (0 tier changes)."
        ),
        "headline": "SLC25A51 SARM1 Modifier, cGAS Chemistry Split, PFN1 Polarity Correction & STING1 HAQ",
        "prior_state_or_assumption": (
            "Abstract-level summaries left Barbar SLC25A51, Liu cGAS inhibitors, Lindamood PFN1 ER-phagy "
            "(previously summarized as protective in UPD-2026-12-19-05), and Aybar-Torres STING1 HAQ "
            "ancestry frequencies unverified against primary full texts."
        ),
        "new_evidence_or_revision": (
            "(1) Barbar SLC25A51 & Liu cGAS Full-Text Audits: Barbar 2026 (PMID:42926506, preprint) shows "
            "mitochondrial NAD+ import via SLC25A51 preserves axonal NAD+ despite sustained SARM1 activity "
            "(cADPR unchanged, p=0.87) in chronic hypomorphic Nmnat2 neuropathy mice (non-ALS; pending "
            "patent COI), yet fails complete axotomy (residual-NMNAT2 threshold with EALS-002 STMN2) and "
            "requires GAPDH glycolytic flux (EALS-039; contrasts with NMN-bypassing EALS-054 NADSYN1; "
            "SLC25A51 and NUDT9 pass 0/3 admission criteria, Hop 2026 P=0.379, Ruf M1 +0.155). Liu 2026 "
            "(PMID:41809005, preprint) splits undisclosed-structure human SS-1386 (IC50=0.071 uM at "
            "0.10 uM hcGAS/0.1 mM ATP; dosed at 10 uM in single-donor iMGL-MN lines) from mouse TDI-6570 "
            "(150 mg/kg chow, null in SOD1-G93A, Q331K obesity confounds rotarod); shared-reference (C-B) "
            "vs (B-A) i.i.d. noise alone induces r=-0.496 (dual p<0.05 r=-0.940 vs independent r=0.016). "
            "STING-independent CTSD clearance remains untested in STING1-/- cells, and stimulated "
            "microglial pTBK1 suppression must be tested against basal neuronal TBK1 substrates (EALS-058). "
            "(2) PFN1 Polarity Correction & Pan-Ancestry STING1 HAQ: Lindamood 2026 "
            "(DOI:10.64898/2026.12.10.773009, preprint; mouse CAD KO + human MDA-MB-231 iKO, 0 human "
            "neurons) shows CK-666 Arp2/3 ER sheets (EALS-055), blunted UPR/ATF4 (NES=-1.92, EALS-009), "
            "and increased aggregation while never testing whether STING blockade SN-011 rescues or worsens "
            "viability, prospectively correcting UPD-2026-12-19-05 polarity to unproven across "
            "EALS-019/053/058. Aybar-Torres & Jin 2026 (DOI:10.64898/2026.09.04.749500, preprint) document "
            "51.61% Native American HAQ/HAQ (82.3% carriers) vs 0/801 AFR (neutral Hardy-Weinberg "
            "equilibrium P=0.949; 40.1% AQ), mandating pan-ancestry HAQ/AQ genotyping and DNA-virus safety "
            "surveillance on EALS-053."
        ),
        "portfolio_and_gate_consequence": (
            "Corrects UPD-2026-12-19-05 PFN1 polarity to unproven, adds species/chemistry, shared-reference, "
            "and pan-ancestry HAQ/AQ guardrails to EALS-053/058/019, logs SLC25A51 residual-NMNAT2 context "
            "on EALS-030/002/039/054, and holds SLC25A51 and NUDT9 off-portfolio (0 tier changes)."
        ),
        "primary_sources": (
            "PMID:42926506;PMID:41809005;DOI:10.64898/2026.12.10.773009;"
            "DOI:10.64898/2026.09.04.749500"
        ),
        "verification_anchor": "RUN-P4-050",
    },
    {
        "update_id": "UPD-2026-12-20-07",
        "date_iso": "2026-12-20",
        "release_tag": "v2.19.2",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-020;EALS-023;EALS-033;EALS-034;EALS-049;EALS-022;EALS-062",
        "decision_impact": (
            "Separates opposing secretory-autophagy modifiers across YKT6/SEC22B (EALS-023), ATG4B "
            "(EALS-034), PIKfyve (EALS-020), and TMEM175 (EALS-062), anchors failed human valproate "
            "trial NCT00136110 (PMID:19743466), and frames HERV-K RNA condensate tests on EALS-033/049/022."
        ),
        "headline": "Secretory Autophagy Modifiers, Failed Valproate Trial & HERV-K RNA Condensates",
        "prior_state_or_assumption": (
            "Non-commercial preprints from Smeele (Drosophila G4C2 lysosomal-secretory DPR release) and "
            "Chang & Dubnau (HERV-K RNA-nucleated TDP-43 nuclear spheres) had not been reconciled with "
            "human valproate trial outcomes or active autophagy and antiretroviral cards."
        ),
        "new_evidence_or_revision": (
            "(1) Smeele Secretory Autophagy & Failed Human Valproate Trial: In Drosophila G4C2-36R (lacks "
            "endogenous C9orf72) and mouse NSC-34 cells, Smeele 2026 (DOI:10.64898/2026.11.09.765393, preprint) "
            "reports presymptomatic 20-40% Mitf and v-ATPase decline (bridging EALS-062 TMEM175), opposing "
            "SNARE genetics where Ykt6 knockdown worsens toxicity while secretory SNARE Sec22 and Rab8 "
            "knockdowns suppress dipeptide-repeat (DPR) spread (mapped under EALS-023 YKT6/SEC22B "
            "comparators, separate from EALS-016 iron sensing), and early autophagosome knockdown "
            "(Atg1/5/7/8a) suppressing G4C2-36R necrosis yet impairing healthy control climbing (Atg7; "
            "stage-dependent Atg1 reversal noted on EALS-034). Lysosomal alkalinization (NH4Cl) increases "
            "extracellular polyGA/p62/LC3 release, sharpening secretory checks on EALS-020 (PIKfyve). "
            "Presymptomatic 1 mM valproic acid fails once symptomatic and contrasts with clinical futility "
            "in the randomized double-blind sequential human ALS trial (Piepers 2009 Ann Neurol "
            "PMID:19743466, NCT00136110; 165 CT.gov enrolled / n=163 analyzed, 1,500 mg/day; 12-month "
            "survival 0.72+/-0.06 vs 0.88+/-0.04 placebo, 16-month 0.59+/-0.07 vs 0.68+/-0.08, null ALSFRS-R). "
            "(2) Chang & Dubnau HERV-K RNA Condensates: Strictly in dividing immortalized lines (HEK293T, "
            "HMC3, SH-SY5Y; 0 human motor neurons; Transposon Therapeutics SAB COI), Chang & Dubnau 2026 "
            "(DOI:10.64898/2026.11.16.767080, preprint) show non-coding HERV-K LTR R-domain RNA nucleates "
            "Hsp70-negative nuclear pTDP-43 spheres (PETANS) that increase +56% under Hsp70 inhibition "
            "(VER155008, p<0.05; EALS-022). Cis primer-binding-site (PBS) deletion increased PETANS while "
            "RNA-degrading Dicer-substrate siRNAs (DsiRNAs) suppressed them (no pharmacological NRTI "
            "tested), framing a direct human motor-neuron NRTI-versus-DsiRNA test for EALS-033 and EALS-049."
        ),
        "portfolio_and_gate_consequence": (
            "Locks Piepers 2009 (PMID:19743466) and NCT00136110 (314 trials), syncs secretory-autophagy "
            "and HERV-K RNA boundaries onto EALS-020, EALS-022, EALS-023, EALS-033, EALS-034, EALS-049, "
            "and EALS-062, and keeps all 62 tiers unchanged."
        ),
        "primary_sources": (
            "PMID:19743466;NCT00136110;DOI:10.64898/2026.11.09.765393;"
            "DOI:10.64898/2026.11.16.767080"
        ),
        "verification_anchor": "RUN-P4-050",
    },
    {
        "update_id": "UPD-2026-12-20-08",
        "date_iso": "2026-12-20",
        "release_tag": "v2.19.2",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-001;EALS-002;EALS-006;EALS-007;EALS-016;EALS-020;EALS-035;EALS-036;EALS-057;EALS-060;EALS-061",
        "decision_impact": (
            "Installs cortical snRNA reproducibility, KALRN control-positivity (EALS-035), c-circUNC13A "
            "washout-lag (EALS-001), AlphaGenome sQTL scope (EALS-007), K82Ac cytotoxicity, synonymous "
            "SpliceAI blind-spot (EALS-057/020), and Takeuchi df=8 Wald guardrails (0 admissions)."
        ),
        "headline": "Cortical snRNA Reproducibility, Splicing Models, K82 Acetylation & Takeuchi Wald",
        "prior_state_or_assumption": (
            "Eight non-commercial or unspecified-license splicing, single-nucleus, genomic foundation "
            "model, K82 acetylation, synonymous-variant, and Figshare companion resources lacked "
            "full-text or empirical reconciliation against active ExploreALS targets."
        ),
        "new_evidence_or_revision": (
            "(1) Cortical snRNA, Long-Read & Cryptic CircRNAs: Yang & Breen 2026 v2 "
            "(DOI:10.1101/2025.11.25.690524, preprint) resolves Iso-Seq donors (3 DLPFC, 4 OFC) and HGMD "
            "splice enrichment. van Dijk 2026 (DOI:10.64898/2026.08.07.743523, preprint; 140 donors, 4 "
            "cohorts) reports 0.00-0.02 DEG Jaccard, control-positive KALRN splicing (P=0.31-0.49; "
            "EALS-035), and pan-model EALS-036 (PTPRT) validation beside GRM3 (Ruf M1 -1.54, p=7.4e-6 vs "
            "Takeuchi spinal MN +0.294, p=0.013, null Spillman protein; 2/3 criteria) and UNC13C (Hop "
            "P=2.80e-7, no drug lever; 2/3). Dattilo 2026 (DOI:10.64898/2026.09.17.752342, preprint) "
            "reports a 4-marker postmortem FTD cortex panel (0.99 AUC vs 21 CTRL and 12 FTD-FUS; 0 ALS "
            "cords, 0 CSF) and 24h 80% c-circUNC13A retention lag (EALS-001 NCT07674667); RPTOR/EHMT1 "
            "drop in SLAM-seq (-0.62/-0.51, p<0.001) and small-N SH-SY5Y KD MaxLFQ (-0.24/-0.44, n=2 vs "
            "3, p_min=0.10) but stay null in seeded-fibril protein (p=0.54/0.66) and NucCyto (1/3). "
            "(2) Foundation Models, K82Ac, Synonymous VUS & Takeuchi Wald: Talukder 2026 "
            "(DOI:10.64898/2026.10.01.756029, preprint) finds zero-shot AlphaGenome cervical sQTL "
            "Spearman r=0.041 (~60% cerebellar leakage; EALS-007). Martin-Linares 2026 (PMID:42926575, "
            "preprint) validates CLDN11 only by FTLD-TDP RT-PCR (0 ALS, 0 protein; Takeuchi sc_Oligo_1 "
            "2,172 vs Yadav 0.09 CPM discrepancy; 1/3). Zhang 2024 PDF (DOI:10.1101/2024.09.04.611121, "
            "preprint) shows 2 vs 20 nM bortezomib toxicity, 6/6 ALS vs 0/4 control lysates (Fisher "
            "p=0.00476; Fig. 5C n=1 vs 1), and 0 KAT/KDAC enzyme (2/3). Saravanan 2026 "
            "(DOI:10.64898/2026.11.30.26368931, preprint) logs 344 synonymous VUS (0/65 ASE FDR; NEK1 "
            "c.642G>A n=1 q=0.20; <=25-nt SpliceAI<0.2 P=0.023 on EALS-057/020). Local, unredistributed "
            "Figshare 29628653 (DOI:10.6084/m9.figshare.29628653.v1, unspecified license) confirms shrunk "
            "log-fold changes with unshrunk Wald tests at df=8 (GRM5 p=8.4e-11 vs df=8 t p=1.9e-4; PMID:41218062)."
        ),
        "portfolio_and_gate_consequence": (
            "Syncs EALS-001, EALS-007, EALS-020, EALS-035, EALS-036, and EALS-057 guardrails, locks "
            "Figshare 29628653 DOI (0 raw files redistributed), holds GRM3, UNC13C, RPTOR, EHMT1, "
            "TDP-43 K82 acetylation, and CLDN11 off-portfolio, and keeps all 62 tiers unchanged."
        ),
        "primary_sources": (
            "PMID:42926575;PMID:41218062;NCT07674667;DOI:10.1101/2025.11.25.690524;"
            "DOI:10.64898/2026.09.17.752342;DOI:10.64898/2026.08.07.743523;"
            "DOI:10.64898/2026.10.01.756029;DOI:10.1101/2024.09.04.611121;"
            "DOI:10.64898/2026.11.30.26368931;DOI:10.6084/m9.figshare.29628653.v1"
        ),
        "verification_anchor": "RUN-P4-050",
    },
    {
        "update_id": "UPD-2026-12-20-09",
        "date_iso": "2026-12-20",
        "release_tag": "v2.19.2",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-031;EALS-017;EALS-045;EALS-024;EALS-033;EALS-057",
        "decision_impact": (
            "Separates circulating muscle-derived blood-stage gelsolin from CSF compartments, "
            "deduplicates Strange Oxford/Tel Aviv and Dhawka CyTOF cohorts (23 overlap groups), "
            "and adds bulk CNS aging-clock and North Indian prevalence context (0 tier changes)."
        ),
        "headline": "Blood-Stage Gelsolin vs CSF Discordance, PBMC Coordination, Aging Clocks & Indian Genetics",
        "prior_state_or_assumption": (
            "Non-commercial preprints on circulating gelsolin stage tracking, PBMC immune coordination, "
            "NYGC bulk transcriptional aging clocks, and North Indian ALS genetics had not been "
            "deduplicated against existing UK/CyTOF/NYGC cohorts or cross-checked in longitudinal CSF."
        ),
        "new_evidence_or_revision": (
            "(1) Blood-Stage Gelsolin vs Four-Cohort CSF & Pre-Symptomatic Firewall: Strange 2026 "
            "(DOI:10.64898/2026.11.18.26368465, preprint) separates NfL rate (-log D50 beta=0.56, "
            "P=1.1e-14) from circulating gelsolin (GSN, rD50 beta=-0.41, P=8.4e-9) and CRTAC1 across "
            "Sheffield (n=94; 68-protein stage score LRT P=0.089 over clinical+NfL; plus 58 CSF "
            "metabolites), AnswerALS (n=129), and Oxford (n=381) plus Tel Aviv (n=349) cohorts that "
            "duplicate Klimovski 2026 (0 independent survival credit). Four independent cross-checks show "
            "GSN and CRTAC1 are symptomatic blood-stage markers (muscle-derived pGSN remodeling, distinct "
            "from choroid-plexus/oligodendrocyte CSF synthesis): non-significant in pre-symptomatic UKB "
            "plasma (PMID:42698373; GSN p=0.610, CRTAC1 p=0.211 vs NEFL +0.86), null in Trautwig CSF "
            "(PMID:40375307; p=0.619), non-significant in NEALS longitudinal CSF (PMID:37646115; n=14, "
            "52 visits: GSN +0.017 permutation p=0.348, CRTAC1 -0.037 permutation p=0.051 vs NPTX2 "
            "-0.267 permutation p=0.0010 and VGF -0.108 permutation p=0.0030; NEFL/CHIT1 flat under "
            "n=14 power ceiling), and opposite-sign elevated for GSN in unpooled Oxford CSF DIA "
            "(PMID:39548852; n=29 vs 39 mutation-negative controls: diff=+0.115, p=0.0175; CRTAC1 p=0.341). "
            "(2) PBMC Coordination, Bulk Aging Clocks & North Indian Genetics: Dhawka 2025/2026 v2 "
            "(DOI:10.1101/2025.08.26.672381, preprint) CyTOF (38 ALS + 11 HC, 9.1M cells) duplicates "
            "Zenodo 21287609 (8 numeric ID collisions verified; simplex sum=1.0; n=11 HC < 29 types; "
            "authors reported only sparse ILC-P surviving FDR, while donor-level MWU+BH re-audit finds "
            "0/29 at FDR<0.05, Treg BH-FDR q=0.554, fast-vs-non-fast minimum q=0.764, 200-permutation "
            "null AUC=0.493 [95th percentile 0.730]). Zhao 2026 (DOI:10.64898/2026.11.19.26368520, "
            "preprint; NYGC 2,235 samples, 0 new donors) shows RNAAgeCalc CHIT1 (-4.33) artifactually "
            "lowers spinal ALS age (EALS-017). Roychowdhury 2026 (DOI:10.64898/2026.11.20.26368383, "
            "preprint; North India n=73, 0 controls) notes 1.37% C9orf72 prevalence and 91.7% sleep morbidity."
        ),
        "portfolio_and_gate_consequence": (
            "Adds the UNC/Duke CyTOF PBMC overlap cluster (23 total), extends UK AMBRoSIA/Oxford and "
            "AnswerALS overlap deduplication, adds blood-stage versus CSF and Treg-null stratification "
            "notes to EALS-031 and EALS-017, and keeps all 62 tiers unchanged."
        ),
        "primary_sources": (
            "PMID:37646115;PMID:39548852;PMID:40375307;PMID:42698373;"
            "DOI:10.64898/2026.11.18.26368465;DOI:10.1101/2025.08.26.672381;"
            "DOI:10.64898/2026.11.19.26368520;DOI:10.64898/2026.11.20.26368383"
        ),
        "verification_anchor": "RUN-P4-050",
    },
]
