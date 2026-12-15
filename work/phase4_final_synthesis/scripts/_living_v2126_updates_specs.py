"""v2.12.6 Living Research Log entries (UPD-2026-12-15-03..04) and RUN-P4-035 metadata."""
from __future__ import annotations

RUN_P4_035_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-035",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/36a_refresh_citations_lock_v2126.py;"
        "work/phase4_final_synthesis/scripts/36b_v2126_donor_overlap_qc_and_target_a_eval.py;"
        "work/phase4_final_synthesis/scripts/36_register_living_intake_v2126.py"
    ),
    "output_artifacts": (
        "schemas/verified_citations_lock.json;"
        "registries/cohort_overlap_map.csv;"
        "registries/clinical_trials_ledger.csv;"
        "work/phase4_final_synthesis/outputs/run_p4_035_v2126_donor_overlap_qc_and_target_a_eval.json;"
        "registries/living_evidence_updates.csv"
    ),
    "datasets_used": "DS_GSE190442_YADAV;DS_EDIN_PB;DS001_META;DS001_COUNTS;DS001_FEAT",
    "tools_and_skills_used": "pubmed-database;clinical-trials-database;source-provenance-verification;living-evidence-intake",
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-15T07:50:00Z",
    "summary": (
        "Executed v2.12.6 cross-biobank donor-overlap synchronization, Tier-A multi-omics QC firewalls, "
        "live clinical-trial refresh, and peripheral NMJ/muscle realism calibration (UPD-2026-12-15-03..04): "
        "verified verbatim shared donors SD004/16 (Edinburgh DS_EDIN_PB CGND-HRA-02749_BA44, PMI=93.0 h) and "
        "NEUDM397JGD (NYGC DS001_META, 7 libraries, PMI=6.0 h) in Barretto GSE330130 LSC snRNA (10 NEU* + 1 "
        "SD004/16 ALS vs 7 NY7* + 2 NEU* Controls; within-ALS APOE soup r=+0.838/+0.862) and updated "
        "cohort_overlap_map.csv across 19 clusters; verified Yadav 2023 DS_GSE190442_YADAV pooled-MN 30.96% "
        "microglial AIF1 soup (CD74 58.83, HLA-DRA 35.59 vs CHAT 6.17 CPM) and all-12 / all-11 non-MN IGFBP7 "
        "shares including Pericytes (84.32% / 85.25%), Dargan 2025 PXD054548 6/6 HNRNPA1-Neurite-KD Boyden "
        "leakage, Pineda 2024 BA4 Oligo UMI/SoupScore confounding (p=0.0219, rho=-0.8369), and donor-level "
        "NYGC spinal HC3 OLS (+AIF1+HBB+SNAP25 STMN2 cervical p=3.51e-5 / lumbar p=1.40e-8; +CLDN5_only BSG "
        "collapse p=0.3836/0.9709 vs +PLP1_only p=0.00157/0.0178; IGFBP7 suppression against fibrotic COL1A2 "
        "lumbar r=+0.6031, cervical r=+0.4627); and installed the peripheral NMJ/muscle realism benchmark "
        "(0/5 programs across 7 un-arrested ALS RCTs incl. TERMINATED ARGX-119 ReALiSe NCT06441682 N=60 vs "
        "post-arrest SAPPHIRE pediatric age 2-12 n=156 primary SMA +1.8 HFMSE p=0.019; NMD670 0 ALS trials & "
        "rat denervation -81.4% G_Cl myotonia risk) plus Crayle/Bedlack 2024 & Brown 2026 IGFBP7 Living Watch: "
        "locked 15 net-new PMIDs plus 2 DOI backfills and 9 net-new plus 3 refreshed CT.gov "
        "records to 1,091 PMIDs, 961 DOIs, and 267 CT.gov records (292 total studies) with 0 additions and 0 "
        "frozen-CSV changes across all 58 hypotheses."
    ),
}

V2126_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-15-03",
        "date_iso": "2026-12-15",
        "release_tag": "v2.12.6",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-001;EALS-002;EALS-007;EALS-018;EALS-022;EALS-053;EALS-055",
        "decision_impact": (
            "Syncs Barretto cross-biobank overlaps (SD004/16 Edinburgh; NEUDM397JGD NYGC) into "
            "cohort_overlap_map.csv and installs four multi-omics QC firewalls across 3 monographs "
            "(EALS-001, EALS-002, EALS-007) and 4 candidate cards (EALS-018, EALS-022, EALS-053, "
            "EALS-055) without altering tiers or ranks."
        ),
        "headline": "Barretto Cross-Biobank Donor Overlaps & Four Human ALS Multi-Omics QC Firewalls",
        "prior_state_or_assumption": (
            "Barretto GSE330130 LSC snRNA donor overlaps with Edinburgh and NYGC were not yet cross-linked "
            "in cohort_overlap_map.csv, and Yadav pooled-MN microglial soup, Dargan HNRNPA1 Boyden leakage, "
            "Pineda BA4 Oligo UMI/soup drift, and NYGC spinal +CLDN5/COL1A2 suppression were not codified."
        ),
        "new_evidence_or_revision": (
            "(1) Cross-Biobank Overlaps & Barretto/Pineda/Dargan Firewalls: Direct Tier-A metadata checks "
            "confirm Barretto GSE330130 LSC snRNA (DOI:10.64898/2026.07.24.740361; 11 ALS vs 9 Ctrl) shares "
            "verbatim ALS donors SD004/16 with Edinburgh DS_EDIN_PB (CGND-HRA-02749_BA44, PMI=93.0 h; "
            "PMID:42551425) and NEUDM397JGD with NYGC DS001_META (7 libraries, PMI=6.0 h). Barretto LSC "
            "diagnosis is nearly 100% confounded with brain bank and ~3x median PMI (NEU* ALS 6-22 h + 1 SD004/16 "
            "93.0 h vs 7 NY7* 21-56 h + 2 NEU* Controls) plus within-ALS Oligo APOE glial "
            "soup (r=+0.838/+0.862; 4-cohort normal-Z DL Oligo meta 207 FDR genes collapses to 0/8,153 under "
            "truncated HKSJ t[df=3]). Pineda 2024 BA4 Oligo (PMID:38521060) shows UMI/nuc drop (p=0.0219) "
            "anti-correlated with SoupScore (rho=-0.8369), and Dargan 2025 PXD054548 (PMID:40737092) quarantines "
            "6/6 HNRNPA1-Neurite-KD proteomics runs for Boyden soma leakage (WT_NS rho=-0.566, LMNB1=+0.504; "
            "FUS-Soma-KD_5 4,437 vs 5,472-5,654 proteins). "
            "(2) Yadav Pooled-MN Soup & NYGC Spinal HC3 Firewalls: Tier-A DS_GSE190442_YADAV (PMID:36731429; "
            "55,289 nuclei, 12 lineages) shows 30.96% microglial AIF1 soup inside pooled Motoneurons (CD74 58.83, "
            "HLA-DRA 35.59 vs CHAT 6.17 CPM), barring intrinsic MN MHC claims, and requires full 11-lineage "
            "non-MN denominators (incl. Pericytes, 145 nuclei). In donor-level NYGC spinal HC3 OLS (cervical "
            "n=193, lumbar n=177), +AIF1+HBB+SNAP25 restores STMN2 loss (p=3.51e-5 / 1.40e-8), while severe "
            "CLDN5 loss (-0.889/-0.745) collapses spinal BSG under +CLDN5_only (p=0.384/0.971 vs +PLP1_only "
            "p=0.00157/0.0178) and amplifies IGFBP7 via suppression against fibrotic COL1A2 (lumbar r=+0.603)."
        ),
        "portfolio_and_gate_consequence": (
            "Updates OVL_BARRETTO_LSC_MTC, OVL_EDINBURGH_SNRNA, and OVL_NYGC_POSTMORTEM in "
            "cohort_overlap_map.csv (19 clusters) and syncs 3 monographs (EALS-001, EALS-002, EALS-007) "
            "plus 4 candidate cards (EALS-018, EALS-022, EALS-053, EALS-055) with multi-omics QC and "
            "donor-overlap guardrails (0 tier, rank, or frozen-CSV changes)."
        ),
        "primary_sources": (
            "PMID:36731429;PMID:38521060;PMID:40737092;PMID:42551425;DOI:10.64898/2026.07.24.740361"
        ),
        "verification_anchor": "RUN-P4-035",
    },
    {
        "update_id": "UPD-2026-12-15-04",
        "date_iso": "2026-12-15",
        "release_tag": "v2.12.6",
        "update_category": "CLINICAL_TRIAL",
        "affected_ids": "PORTFOLIO_WIDE",
        "decision_impact": (
            "Installs a portfolio-wide peripheral NMJ/muscle realism benchmark showing 0/5 program efficacy "
            "across 7 un-arrested ALS RCTs (incl. TERMINATED ARGX-119 NCT06441682) versus pediatric "
            "post-arrest SMA gains, and logs Crayle/Bedlack 2024 & Brown 2026 IGFBP7 on off-portfolio "
            "Living Watch (0 candidate additions)."
        ),
        "headline": "Peripheral NMJ/Muscle Benchmark (0/5 Programs, 7 RCTs) & IGFBP7 Living Watch",
        "prior_state_or_assumption": (
            "Historical peripheral skeletal-muscle/NMJ ALS futility trials (reldesemtiv, tirasemtiv, "
            "ozanezumab, rhIGF-1, terminated ARGX-119) had not been benchmarked against post-arrest SMA "
            "comparators (apitegromab, NMD670) or IGFBP7 ALS-reversal genetics inside the trials ledger."
        ),
        "new_evidence_or_revision": (
            "(1) Peripheral Un-Arrested ALS Graveyard (0/5 Programs, 7 RCTs) vs Pediatric Post-Arrest SMA "
            "& NMD670 Physics: Live CT.gov v2 confirms ARGX-119 ReALiSe ALS (NCT06441682; van Bragt 2026 "
            "FIH PMID:42153453) is TERMINATED at N=60 for futility (non-ALS SMA Sparkle NCT07287982 "
            "recruiting), joining reldesemtiv FORTITUDE-ALS (NCT03160898 PMID:32969758) and TERMINATED "
            "COURAGE-ALS (NCT04944784 N=489, PMID:40126464 n=486, ALSFRS-R -1.1 P=0.04 favoring placebo), "
            "tirasemtiv BENEFIT-ALS (NCT01709149 PMID:26982815) and VITALITY-ALS (NCT02496767 "
            "PMID:31081694, linked published erratum), ozanezumab (NCT01753076 N=304; PMID:28139349 n=303), "
            "and SC rhIGF-1 (NCT00035815 PMID:19029516). Only post-arrest SMA SAPPHIRE apitegromab "
            "(NCT05156320 N=188 total; n=156 pediatric age 2-12 primary pooled 10+20 mg/kg; Crawford 2025 "
            "PMID:40818473) improved HFMSE (+1.8, p=0.019; 10 mg/kg +2.2 p=0.0121; 20 mg/kg +1.4 p=0.11 NS). "
            "ClC-1 inhibitor NMD670 (Skov 2024 PMID:38507469; Ruijs 2025 PMID:39651850 myotonia at "
            "1,200-1,600 mg) holds 0 ALS trials (non-ALS NCT05794139, NCT06482437, NCT06414954), faces "
            "-81.4% rat surgical-denervation G_Cl loss (Camerino & Bryant 1976 PMID:1271053), and human "
            "muscle CLCN1 is RT-PCR null (Kimura 2000 PMID:11090982) and underpowered HKSJ-NS (g=-1.257, "
            "p=0.086 after GSE41414 PMID:23469062 and GSE3307 PMID:16478798 QC). "
            "(2) Off-Portfolio IGFBP7 Living Watch: Crayle & Bedlack 2024 (PMID:39079071; unreplicated "
            "n=22 ALS reversals, OR=12.0, 0/3 PMA among rs4242007 CC) and Brown 2026 (PMID:40944442; "
            "blood protein, spinal/iPSC-MN mRNA & IGFBP7-AS1) pair with negative GTEx v10 brain eQTLs "
            "(3 regions), Nerve_Tibial 1,073.45 TPM, residual NYGC +AllGV elevation, and Yadav non-MN "
            "dominance (84.32% all-12 / 1.09% MN), remaining off-portfolio pending replication."
        ),
        "portfolio_and_gate_consequence": (
            "Adds 9 net-new interventional NCTs and refreshes 3 comparators in clinical_trials_ledger.csv "
            "(267 CT.gov / 292 total studies) and locks 15 net-new PMIDs plus 2 DOI backfills (1,091 PMIDs, "
            "961 DOIs) while holding IGFBP7 and peripheral NMJ enhancers off-portfolio (0 candidate additions "
            "and 0 frozen-CSV changes)."
        ),
        "primary_sources": (
            "PMID:1271053;PMID:11090982;PMID:16478798;PMID:19029516;PMID:23469062;PMID:26982815;"
            "PMID:28139349;PMID:31081694;PMID:32969758;PMID:38507469;PMID:39079071;PMID:39651850;"
            "PMID:40126464;PMID:40818473;PMID:40944442;PMID:42153453;NCT00035815;NCT01709149;"
            "NCT01753076;NCT02496767;NCT03160898;NCT04944784;NCT05156320;NCT05794139;NCT06414954;"
            "NCT06441682;NCT06482437;NCT07287982"
        ),
        "verification_anchor": "RUN-P4-035",
    },
]
