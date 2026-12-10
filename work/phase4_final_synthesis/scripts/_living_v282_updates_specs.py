"""ExploreALS v2.8.2 Option 1 Living Research Log Specs (RUN-P4-018, UPD-2026-12-10-10..13).

Strictly Option 1 (0 portfolio count changes; 57 hypotheses and 12 frozen historical ledgers unchanged):
logs primary-source reviews of QRL-201 ANQUR corporate decks (fixing Day-253 vs Day-169 top-NfL
tertile attribution), PXD062419/PXD004863 raw STMN2 CSF peptidomics, Keuss 2026 UNC13A dosing timing
and Nature Fig. 3 rescue figures, Sinha 2025 (preprint) PTPRT/cryptic NMD unmasking and Ensembl GRCh38
translation, Brown 2022 G2E3 terminal-ALE/Ribo-seq boundaries, 3-cohort vascular IL1RL1 dissection,
Reimer 2026 VHA null furosemide plus Saez-Atienzar 2026 GitHub code defects, Poch 2026 (MBoC) CHMP7 vs
SUN1 cytotoxicity, ROPALS Fig. 5F comparator review, and off-portfolio watch YTHDC1 (Ren 2026 Fig. 4u
source-data analysis vs null Pineda BA4 CNS). Expands verified_citations_lock.json to 874 PMIDs,
736 DOIs, and 228 NCTs (0 retractions).
"""
from __future__ import annotations

RUN_P4_018_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-018",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/19_register_living_intake_v282.py;"
        "work/phase4_final_synthesis/scripts/01_build_phase4_unified_portfolio.py;"
        "work/phase4_final_synthesis/scripts/02_render_phase4_synthesis.py"
    ),
    "output_artifacts": (
        "schemas/verified_citations_lock.json;registries/living_evidence_updates.csv;"
        "registries/phase4_unified_portfolio.csv;registries/analysis_runs.csv"
    ),
    "datasets_used": "DS_CRYPTIC;DS003_PB;DS005_BYE",
    "tools_and_skills_used": (
        "pubmed-database;literature-search-europepmc;clinical-trials-database;"
        "ensembl-database;carbon_als.loaders;uv-python"
    ),
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-10T22:15:00Z",
    "summary": (
        "Executed primary-source verification across 10 open-access ALS clinical, proteomics, splicing, "
        "CRISPR, and single-nucleus datasets (UPD-2026-12-10-10 through UPD-2026-12-10-13; 92 total log "
        "entries), correcting QRL-201 ANQUR Day-253 vs March 2026 Day-169 top-NfL-tertile attribution "
        "across active surfaces, inspecting 666.6 MB of raw PXD062419/PXD004863 CSF peptidome mzIdentML "
        "PSMs, verifying Sinha 2025 (preprint) NMD unmasking and Ensembl GRCh38 PTPRT translation, "
        "recomputing 3-cohort vascular IL1RL1 and Reimer 2026 VHA furosemide plus PRO-ACT R code defects, "
        "checking Poch 2026 (MBoC, PMID:42418712) CHMP7 vs SUN1 KO cytotoxicity, and inspecting Ren 2026 "
        "YTHDC1 Fig. 4u source data against GSE234991 and Pineda BA4 CNS while expanding "
        "schemas/verified_citations_lock.json to 874 PMIDs, 736 DOIs, and 228 NCTs (5 net-new "
        "non-retracted PMIDs, 6 DOIs, 0 unexpected retractions; 0 tier, rank, or verdict shifts across "
        "57 hypotheses and 0 diffs across frozen historical ledgers)."
    ),
}

UPD_2026_11_18_05_PATCH: dict[str, str] = {
    "prior_state_or_assumption": (
        "(1) QRL-201 / STMN2 (EALS-002): headline ANQUR ALSFRS-R or Day-421 OLE plasma NfL summaries do "
        "not separate 3 mg vs. 10 mg CSF pNfH dose dissociation, 10 mg->3 mg washout kinetics, March 2026 "
        "Day-169 top-NfL tertile exclusion, or Day-253 placebo attrition; (2) KCNQ2 (EALS-006) & Multiplex "
        "Dosing: conservation-ranked intronic windows around KCNQ2 Exon 5 lack wet-lab ISS vs. ISE polarity "
        "proof, and extrapolating single-agent ASO doses (12–100 mg) to 2-plex/3-plex combinations risks "
        "cumulative 24–48 mg polyanion DRG radiculotoxicity."
    ),
    "new_evidence_or_revision": (
        "(1) Phase 1 ANQUR (NCT05633459, N=69 total: completed N=17 MAD + N=52 DRF at 3 mg/10 mg vs "
        "placebo, plus N=41 3 mg OLE (ongoing as of Nov 18, 2026)) showed Day-197 CSF pNfH -46% vs "
        "baseline at 3 mg vs ~5% at 10 mg; post-hoc top-baseline-NfL tertile exclusion applied only to "
        "the March 2026 Day-169 interim (QRL-201 n=12 vs placebo n=4), whereas May/Nov 2026 sporadic DRF "
        "Day-253 10 mg ALSFRS-R 50% slowing (mITT N=36, no tertile cut) rested on 13/14 active vs 6/10 "
        "placebo observed (40-50% placebo discontinuation) with 3 mg slowing attenuating from 36% (May) "
        "to 29% (Nov) (corrected v2.8.2; see UPD-2026-12-10-10); (2) Pivotal CONQUR, KCNQ2 & Benchmarks: "
        "US FDA cleared the pivotal CONQUR IND on 16 Nov 2026 (planned H1 2027), while single-agent "
        "intrathecal ASO benchmarks nusinersen (12–50 mg, DEVOTE PMID:41634391), tofersen (100 mg, VALOR "
        "PMID:36129998), and tominersen (PMID:31059641) motivate gating KCNQ2 Exon-5 polarity before "
        "<=3 mg/strand (6–9 mg) multiplex dosing."
    ),
}

V282_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-10-10",
        "date_iso": "2026-12-10",
        "release_tag": "v2.8.2",
        "update_category": "CLINICAL_TRIAL",
        "affected_ids": "EALS-002;EALS-001;EALS-006",
        "decision_impact": (
            "Corrected ANQUR Day-253 vs Day-169 NfL-tertile attribution across active surfaces, documented "
            "sparse MS2 STMN2 CSF peptidomics (PXD062419/PXD004863), Keuss 2026 UNC13A dosing timing, "
            "and Seddighi 2024 C9orf72-only CSF scope; all Tier-2 verdicts unchanged."
        ),
        "headline": "ANQUR Attribution Fix, STMN2 CSF Peptidomics, and UNC13A Timing Boundary",
        "prior_state_or_assumption": (
            "Earlier ANQUR summaries attributed top-baseline-NfL tertile exclusion to Day-253 10 mg "
            "ALSFRS-R slowing, untargeted CSF peptidomics was unverified at the raw MS2 spectrum level "
            "for STMN2, and Keuss 2026 UNC13A ASO timing was not separated from post-deficit rescue."
        ),
        "new_evidence_or_revision": (
            "(1) Primary QurAlis ANQUR Decks (NCT05633459, N=69 active not recruiting, results unposted): "
            "Post-hoc top-baseline-NfL tertile exclusion applied strictly to the March 2026 pooled Day-169 "
            "interim (QRL-201 n=12 vs placebo n=4, p<0.05). May/Nov 2026 sporadic DRF Day-253 10 mg 50% "
            "slowing (mITT N=36, no tertile cut) rested on 13/14 active vs 6/10 placebo observed (40-50% "
            "placebo discontinuation), while 3 mg dropped 36% (May) to 29% (Nov, 10/12). Nov OLE plasma "
            "NfL completers were n=6 (3 mg, 11 mo, -31% vs PBO p=0.069) and n=5 (10 mg, 14 mo, -36% "
            "p=0.01); 20 mg 5-dose loading transiently raised Day 57-113 neurofilaments; C9orf72 DRF "
            "(N=15) was unbalanced (10 mg N=11 age 47.6 vs PBO N=4 age 66.0); MAD+DRF drug-related TEAEs "
            "were 23% (3 mg), 36% (10 mg), and 29% (20 mg) vs 11% PBO (0 drug-related DRF SAEs; 1 blinded "
            "MAD TESAE); non-QCed autopsy cortex showed 1.2x (FL:Cryptic <LOD). (2) STMN2 Peptidome, "
            "UNC13A Timing & KCNQ2 CSF Scope (PMID:40681694, PMID:28044435, PMID:43015463, PMID:38277467): "
            "Streaming 666.6 MB of PXD062419 DiscoveryCohort.mzid (n=48) yields 11 direct MS2 PSMs (9/48 "
            "runs; 27/36=75.0% MBR LFQ; log2FC=-0.060, p=0.937) for STMN2 aa 78-105 and 1 PSM (1/48) for "
            "N-terminal AKTAMAYKEKMKE, with 0 STMN2 PSMs in 600 uL CSF and PXD004863. In Keuss 2026 "
            "(>90% splicing Fig. 3b,e; 30-50% / >50% M18-17 protein Fig. 3c,f), DIV33 cortical KD started "
            "M18-17 at DIV14 (19 d prior) and spinal iMNs (1 line GM25256) co-dosed M21-6 at DIV45; "
            "Seddighi 2024 EALS-006 KCNQ2 CSF spanned 15/15 C9orf72 carriers."
        ),
        "portfolio_and_gate_consequence": (
            "Fixes ANQUR attribution across active surfaces, reinforces pre-amplified NDEV tSTMN2 or "
            "bespoke PRM-MS over untargeted STMN2 CSF peptidomics (EALS-002), and flags post-deficit "
            "sporadic ALS MN splice rescue as untested (EALS-001); 0 tier or rank changes."
        ),
        "primary_sources": "NCT05633459;PMID:40681694;PMID:28044435;PMID:43015463;PMID:38277467",
        "verification_anchor": "RUN-P4-018",
    },
    {
        "update_id": "UPD-2026-12-10-11",
        "date_iso": "2026-12-10",
        "release_tag": "v2.8.2",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-036;EALS-015;EALS-007",
        "decision_impact": (
            "Quantified UPF1/SMG6 NMD masking of PTPRT (17.4% to 86.6%) and 13 portfolio genes "
            "(Sinha 2025 preprint), clarified G2E3 terminal-ALE and low-depth Ribo-seq boundaries, and "
            "verified 3-cohort vascular IL1RL1 nulls across endothelial and pericyte nuclei."
        ),
        "headline": "PTPRT NMD Masking, G2E3 ALE Boundaries, and Three-Cohort Vascular IL1RL1 Analysis",
        "prior_state_or_assumption": (
            "PTPRT cryptic splicing lacked genetic NMD-blockade quantification and dual-isoform "
            "stop-codon phasing, G2E3 Intron-1 polyadenylation lacked NMD and Ribo-seq depth checks, "
            "and Barretto/Pineda/Takeuchi vascular IL1RL1 signals were not split by endothelial vs "
            "pericyte sub-lineages."
        ),
        "new_evidence_or_revision": (
            "(1) Genetic NMD Unmasking of PTPRT & G2E3 ALE Boundaries (Sinha 2025 preprint PMID:40667039, "
            "DOI:10.1101/2025.06.28.661837; Brown 2022 PMID:35197628): Across 421 cryptic events (13 "
            "ExploreALS portfolio/subnode genes plus KCNQ2 Exon-5 skip), UPF1/SMG6 knockdown lifts PTPRT "
            "CE298 (chr20:42099129-42099289(-), 161 bp) from 17.4% (sgTARDBP alone; Ctrl 0%) to 86.6% "
            "(+69.2 pp; XRN1/SMG6 85.4%). Ensembl GRCh38 translation (ENST00000373187, 1,441 aa) proves "
            "both 161-bp CE298 and Newton's 737-bp extension hit the same phase-0 TAA stop at codon "
            "1,248 (1,247 aa) inside the C-terminal D2 pseudophosphatase domain. NMD masking also lifts "
            "DLGAP1 (44.2% to 85.7%), PFKP (34.6% to 82.1%), CELF5 (21.3% to 79.0%), UNC13A (42.6% to "
            "72.9%), ATG4B (23.5% to 61.2%), and CYFIP2 (1.9% to 11.9%). By contrast, terminal ALE G2E3 "
            "CE152 polyA (38.3% to 30.6%) is biologically expected to escape NMD (like STMN2); isoform-"
            "blind aggregate RNA rises (Brown MOESM12 +0.282, adjusted p=0.0193) without separating full-"
            "length vs truncated ALE, while Ribo-seq (baseMean=9.67, adjusted p=0.818) sits at a low-depth "
            "sensitivity floor. (2) Three-Cohort Vascular IL1RL1 Split (PMID:38521060, PMID:41218062): "
            "Barretto LSC (GSE330130, 20/20 donors: 11 ALS vs 9 Ctrl) localizes IL1RL1 to Ven/Cap "
            "Endothelial (22.03% vs 25.74%, p=0.769) and Pericytes (32.07% vs 19.25%, p=0.216; Arterial "
            "1.23% vs 2.38%; Perivascular Microglia 0.00% vs 0.36%). Pineda BA4 (16 vs 16 Endo/Mural) is "
            "null in Endo (+0.335, p=0.749) and Mural (+0.660, p=0.480) despite 3.96x/2.44x higher SALS "
            "nuclear capture; Takeuchi 2026 M1 Endothelial_1 (21.34% vs 29.64%, p=0.688) and underpowered "
            "Pericyte_1 (n=6 vs 4, p=0.100) are likewise null."
        ),
        "portfolio_and_gate_consequence": (
            "Retains EALS-036 (PTPRT) behind pSTAT3 vs Neuroligin directionality while showing NMD "
            "degradation explains low bulk detection, flags G2E3 full-length protein loss as unproven "
            "(EALS-015), and adds 3-cohort vascular sub-lineage nulls to EALS-007; 0 tier changes."
        ),
        "primary_sources": "PMID:40667039;DOI:10.1101/2025.06.28.661837;PMID:35197628;PMID:38521060;PMID:41218062",
        "verification_anchor": "RUN-P4-018",
    },
    {
        "update_id": "UPD-2026-12-10-12",
        "date_iso": "2026-12-10",
        "release_tag": "v2.8.2",
        "update_category": "CLINICAL_TRIAL",
        "affected_ids": "EALS-011;EALS-014;EALS-010",
        "decision_impact": (
            "Reinforced EALS-011 exclusion with null VHA furosemide replication (n=370, HR=0.93) and "
            "5 PRO-ACT R code defects, reinforced EALS-014 SUN1-CHMP7 blockade via Poch 2026 (MBoC) "
            "cytotoxicity, and documented ROPALS Fig. 5F prognostic confounding."
        ),
        "headline": "Null VHA Furosemide, PRO-ACT Code Review, CHMP7 Cytotoxicity, and ROPALS Comparator",
        "prior_state_or_assumption": (
            "EALS-011 exclusion rested on >1,000x unbound CNS PK deficit and KCC2/CA off-targets "
            "without independent EHR survival replication or PRO-ACT source-code inspection; CHMP7 "
            "lacked genome-wide KO cytotoxicity vs SUN1; ROPALS Fig. 5F lacked comparator review."
        ),
        "new_evidence_or_revision": (
            "(1) VHA Null & PRO-ACT Code Review for Furosemide (Reimer 2026 PMID:41813498, "
            "DOI:10.1016/j.landig.2025.100963; Saez-Atienzar 2026 DOI:10.1038/s41746-026-03225-w): "
            "In N=11,003 male-predominant US VHA ALS records, 1:1 matched furosemide (Table S2, n=370, "
            "3.36%, ATC C03CA01) showed null survival (HR=0.93, 95% CI 0.78-1.10; median 3.08 vs 2.44 yr), "
            "while the riluzole subgroup was underpowered/imprecise (Table S4, n=66, HR=0.73, 0.49-1.07). "
            "Inspecting sarasaezALS/ALS-Drug-Repositioning exposes 5 code defects: left_join(ALSFRS_earliest) "
            "(L139-140) fails to exclude respiratory-compromised subjects; Start_Delta < 0 & (Stop_Delta - "
            "Start_Delta > 60 | is.na(Stop_Delta)) (L158/253-269) leaks post-enrollment continuation and "
            "admits <60-day pre-enrollment exposure; Riluzole (L296-297) lacks a baseline filter; "
            "filter(Other_drug == 'yes') (L361) drops monotherapy; and random-intercept-only lmer "
            "(L551-554) omits random slopes. (2) CHMP7 Cytotoxicity & ROPALS Comparator (Poch 2026 MBoC "
            "PMID:42418712, DOI:10.1091/mbc.e26-06-0256; Morimoto 2023 PMID:37267913): In HeLa MLF2-"
            "condensate CRISPR KO (19,016 genes, Zenodo 18895640 TableS2.xlsx), CHMP7 KO cut relative "
            "cell count -47.30% (3.75th pct; condensate Z=-0.93, marginal Plate Z'=0.39) vs SUN1 KO "
            "(condensate Z=+1.82, relative viability +21.8% above baseline, Plate Z'=0.78), supporting "
            "primary neuron CRISPRi (PMID:34031600). Verbatim ROPALS text confirms Fig. 5F compared only "
            "13 active RR patients (9 vs 4, zero placebo arm), confounding response with baseline prognosis."
        ),
        "portfolio_and_gate_consequence": (
            "Strengthens EALS-011 exclusion with independent VHA null survival and verbatim PRO-ACT code "
            "defects, reinforces EALS-014 SUN1-CHMP7 blockade over pan-CHMP7 knockdown, and sharpens "
            "EALS-010 ROPALS comparator scrutiny; 0 tier changes."
        ),
        "primary_sources": (
            "PMID:41813498;DOI:10.1016/j.landig.2025.100963;DOI:10.1038/s41746-026-03225-w;"
            "PMID:42418712;DOI:10.1091/mbc.e26-06-0256;PMID:34031600;PMID:37267913"
        ),
        "verification_anchor": "RUN-P4-018",
    },
    {
        "update_id": "UPD-2026-12-10-13",
        "date_iso": "2026-12-10",
        "release_tag": "v2.8.2",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "PORTFOLIO_WIDE",
        "decision_impact": (
            "Locked PMID:42680774 and PMID:42418712 (874 PMIDs, 736 DOIs total) and held YTHDC1 "
            "off-portfolio after verifying Ren 2026 Fig. 4u plotted raw FUS-only fibroblast counts "
            "alongside completely null human ALS motor-cortex snRNA-seq (Pineda BA4)."
        ),
        "headline": "Off-Portfolio Watch: YTHDC1 Fig. 4u Source-Data Analysis vs. Null ALS CNS",
        "prior_state_or_assumption": (
            "Ren et al. 2026 (Nature Communications) proposed essential nuclear m6A reader YTHDC1 as "
            "an ALS chaperone rescuing mutant hnRNPA1 aggregation and cited reduced YTHDC1 (log2 TPM) "
            "in GSE234991 dermal fibroblasts (Fig. 4u) without human ALS CNS validation."
        ),
        "new_evidence_or_revision": (
            "(1) Primary Source-Data Analysis of Ren 2026 Fig. 4u (PMID:42680774, "
            "DOI:10.1038/s41467-026-77016-y): Fig. 4u reports reduced YTHDC1 (labeled log2 TPM) in "
            "n=12 healthy versus n=11 ALS dermal fibroblasts from GSE234991. Matching MOESM4 Source "
            "Data verbatim against raw GSE234991_read_counts.csv.gz (61,552 genes) proves the plotted "
            "values are exact log2(raw integer read counts) with a 1-sample-per-group legend miscount: "
            "actual columns are n=13 Healthy (H1-H13) versus n=12 FUS-ALS (F1-F12), with 0/11 sporadic "
            "ALS lines included. Recomputing library-size-normalized log2(CPM) shows FUS vs Healthy "
            "-0.357 (-21.9%, Welch p=0.0073), whereas sporadic ALS (n=11) vs Healthy (n=13) is null on "
            "raw counts (-0.188, Welch p=0.177) and modest after normalization (-0.214 log2CPM, -13.8%, "
            "Welch p=0.0266, Mann-Whitney U p=0.0127). (2) Null Human ALS Motor-Cortex CNS Replication "
            "(Pineda BA4, PMID:38521060): Donor-level sporadic ALS BA4 snRNA-seq shows completely null "
            "YTHDC1 across L5 excitatory (-0.108 log2CPM, Welch p=0.253, n=14 vs 14 of 32 donors), "
            "L2_L3 (-0.015, p=0.834), Astro (-0.001, p=0.992), Micro (-0.648, p=0.181), Endo (+0.548, "
            "p=0.272), and Mural (-1.253, p=0.068). Functional rescue tested rare mutant hnRNPA1 "
            "D262N/V without sporadic TDP-43 pathology or human ALS genetics."
        ),
        "portfolio_and_gate_consequence": (
            "Holds essential nuclear m6A reader YTHDC1 off-portfolio (0 additions across 57 hypotheses; "
            "874 PMIDs, 736 DOIs, 228 NCTs locked); reopen only if human ALS CNS protein loss and "
            "sporadic TDP-43 motor-neuron rescue are demonstrated."
        ),
        "primary_sources": "PMID:42680774;DOI:10.1038/s41467-026-77016-y;PMID:38521060",
        "verification_anchor": "RUN-P4-018",
    },
]
