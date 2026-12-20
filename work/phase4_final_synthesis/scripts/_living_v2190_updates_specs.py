"""Specifications for ExploreALS v2.19.0 Living Research Log:
  - 3 atomic v2.19.0 entries (UPD-2026-12-20-01, UPD-2026-12-20-02, UPD-2026-12-20-03)
    completing full primary-source evaluation across 10 previously deferred non-commercial
    datasets, preprints, and publications (0 standalone promotions; 62 hypotheses unchanged;
    0 diffs on all 10 pre-living frozen historical CSVs).
"""
from __future__ import annotations

V2190_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-20-01",
        "date_iso": "2026-12-20",
        "release_tag": "v2.19.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "EALS-011;EALS-005;EALS-006;EALS-059;EALS-060;EALS-013",
        "decision_impact": (
            "Registers direct-fetch non-commercial source datasets for Shibata 2026 SETD5 and "
            "Zussa 2026 ZFHX3 (72 total datasets; never redistributed), holds KCC2 (SLC12A5), "
            "SETD5, and ZFHX3 off-portfolio under uniform three-criterion admission rules, adds "
            "the Project MinE WGS/exome overlap cluster, and logs SALSPPD as 1987-1989 context."
        ),
        "headline": "Full Non-Commercial Evaluation of KCC2 (SLC12A5), SETD5, ZFHX3 GGC & SALSPPD",
        "prior_state_or_assumption": (
            "Khademullah 2023 bioRxiv, Shibata 2026 SETD5 source data, Zussa 2026 Zenodo ZFHX3 "
            "genotypes, and Mendeley SALSPPD had been held at abstract or metadata review due to "
            "non-commercial licenses."
        ),
        "new_evidence_or_revision": (
            "(1) KCC2 (SLC12A5) Preprint vs Published Review: Separates open Khademullah 2023 "
            "bioRxiv full text (DOI:10.1101/2023.08.24.554410 [preprint]) from paywalled 2026 "
            "Sci Transl Med (PMID:43159451; main text unverified). The 2023 preprint assayed "
            "human CSF and plasma on a mouse ELISA kit (LS-F65788, uncorroborated by native "
            "peptidomics PXD062419 PMID:40681694) and calpain-cleavable Millipore 07-432 "
            "(PMID:22895718). Prochlorperazine carries an FDA Boxed Warning and cellular doses "
            "(5-10 uM) exceed ChEMBL DRD2 Ki=3.608 nM by 1,386-2,772x; CLP290 carries a GABA_A "
            "caveat (PMID:29216042). Adult spinal MNs enrich SLC12A5 76.28x (KCC2:NKCC1 2.141x) "
            "and Cl-loaded MNs (15-25 mM) keep export equilibrium ([K+]o,rev=16.8-28.0 mM), yet "
            "IV OV350 (retired for oral OV4071) and oral AXN-027 stay unproven in ALS beside "
            "ATP-bound human KCC2b PDB 9RNJ (paralog KCC3 GoF neuropathy caution) and EALS-005 "
            "TMS-SICI (1/3 criteria; watch-only). (2) SETD5, ZFHX3 GGC & SALSPPD: Registers "
            "Shibata 2026 SETD5 direct-fetch source data (DOI:10.1038/s42003-026-11466-4, CC "
            "BY-NC-ND 4.0; publisher HTML blocked automated retrieval; 42 numeric sheets, 17/17 "
            "author p-values matched; WT overexpression pre-rRNA FC=1.454, Welch p=0.0244, "
            "permutation p=0.10). Despite SETD5 canonical-loss splicing (PMID:35197628, "
            "dPSI=-0.391), Brown Ribo-seq (adjusted p=0.983), Bryce-Smith SLAM-seq (PMID:41120751, "
            "log2FC=+0.042), and Scialo SH-SY5Y proteomics (p=0.773) are null (1/3 criteria; rRNA "
            "link on EALS-060). Registers Zussa 2026 Zenodo ZFHX3 genotypes (DOI:10.5281/zenodo.18931240, "
            "CC BY-NC 4.0; 7,552 samples: MinE 4,983 ALS vs 1,767 controls + 802 Australian ALS): "
            "0/5,785 ALS carry >=42 SCA4 repeats (max 30; short-read sensitivity unverified), MinE "
            "cutoffs null (Holm p=1.0), motif fields 100% country-confounded (0/3 criteria; gnomAD "
            "v4.1 LOEUF=0.189; Project MinE WGS/exome cluster). Metadata-only Mendeley SALSPPD "
            "(DOI:10.17632/stcztggnnp.3) stays 1987-1989 pre-riluzole context on EALS-013."
        ),
        "portfolio_and_gate_consequence": (
            "Registers direct-fetch non-commercial Shibata 2026 SETD5 and Zussa 2026 ZFHX3 "
            "datasets (72 total datasets), adds the Project MinE WGS/exome overlap cluster, locks "
            "PMID:22895718 and DataCite DOIs, and updates EALS-005, EALS-006, and EALS-060 (0 tier changes)."
        ),
        "primary_sources": (
            "PMID:43159451;PMID:22895718;PMID:29216042;PMID:40681694;PMID:35197628;PMID:41120751;"
            "DOI:10.1101/2023.08.24.554410;DOI:10.1038/s42003-026-11466-4;"
            "DOI:10.5281/zenodo.18931240;DOI:10.17632/stcztggnnp.3"
        ),
        "verification_anchor": "RUN-P4-048",
    },
    {
        "update_id": "UPD-2026-12-20-02",
        "date_iso": "2026-12-20",
        "release_tag": "v2.19.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": (
            "EALS-001;EALS-002;EALS-006;EALS-034;EALS-035;EALS-036;EALS-037;EALS-038;"
            "EALS-039;EALS-040;EALS-041;EALS-042;EALS-055;EALS-059;EALS-060;EALS-061"
        ),
        "decision_impact": (
            "Completes full-text reviews of four upstream TDP-43 mechanism preprints (Kokes "
            "ACE-339, Wu circT3, Zbinden NTD oligomerization, Choi polyampholyte amyloid "
            "decoupling), routing all four as exploratory benchmarks across 16 active splicing "
            "loci with no oligonucleotide sequence disclosures and 0 tier changes."
        ),
        "headline": "Full-Text Upstream TDP-43 Analysis: ACE-339, circT3, NTD Oligomerization & Phase-Separation",
        "prior_state_or_assumption": (
            "Four 2026 non-commercial TDP-43 biology and therapeutic preprints (ACE-339, circT3, "
            "Zbinden, and Choi) had been logged at abstract level without full-text assay, "
            "stoichiometry, or structure-disclosure reviews."
        ),
        "new_evidence_or_revision": (
            "(1) ACE-339 Small Molecule & circT3 Circular Aptamer Benchmarks: Full-text review of "
            "Kokes 2026 (DOI:10.64898/2026.11.14.766688 [preprint], main text plus 26-page "
            "supplement) verifies ACE-339 targets TDP-43 hexamers, rescuing arsenite-stressed "
            "STMN2, UNC13A, KALRN, and CDK7 splicing at 10-100 uM and improving rNLS8 survival "
            "and NfL. However, it discloses no chemical structure (SMILES or IUPAC), no unbound "
            "brain Kp,uu, no randomization, and no human brain fibril (Type B PDB 7PY2; Type A "
            "PDB 8CG3) or N-terminal domain (NTD) checks (benchmarked beside Clip34 PMID:42096556, "
            "nTRD22 PMID:33044808, VTx-002 NCT07287397, CTx1000 NCT07401121, IFB-088 NCT05508074, "
            "ORARIALS-01 NCT03491462, and 20-RBP PMID:43199574). Wu 2026 "
            "(DOI:10.64898/2026.06.01.729436 [preprint]) reports 116-nt circular RNA circT3-M3 "
            "binding RRM1 at 10:1 protein:RNA molar ratio (11.6 nt/protein, matching ~1:1 tandem "
            "RRM1-RRM2 footprint), testing PKR, KCNQ2, and STMN2 without UNC13A, RIG-I/MDA5/TLR3/7/8 "
            "innate profiling, cytoplasmic sequestration-sink controls, or human intrathecal "
            "delivery; it stays exploratory unproven (no oligonucleotide sequences disclosed). "
            "(2) Oligomerization & Amyloid Decoupling Models: Zbinden 2026 "
            "(DOI:10.64898/2026.10.01.755875 [preprint]) maps NTD-dependent splicing across "
            "dispersed UG repeats relevant to EALS-006 KCNQ2 (qualified by N-terminal GFP and "
            "6-point NTD steric caveats), opposing ACE-339 hexamer disruption and requiring "
            "unstressed KCNQ2 and TARDBP autoregulation checks. Choi 2026 "
            "(DOI:10.64898/2026.10.15.759291 [preprint]) shows in yeast and U2OS overexpression "
            "(without human iPSC-MN or PDB 7PY2 fibril testing) that polyampholyte motif (PAM) "
            "net charge and phosphorylation govern amyloidogenesis independently of FRAP solidification."
        ),
        "portfolio_and_gate_consequence": (
            "Updates contextual benchmark notes on EALS-001, EALS-002, and EALS-006 across all 16 "
            "active TDP-43 splicing loci, keeps ACE-339 and circT3 as exploratory unproven watches, "
            "and leaves all tiers and historical archive tables unchanged."
        ),
        "primary_sources": (
            "DOI:10.64898/2026.11.14.766688;DOI:10.64898/2026.06.01.729436;"
            "DOI:10.64898/2026.10.01.755875;DOI:10.64898/2026.10.15.759291;"
            "PMID:42096556;PMID:33044808;PMID:43199574;NCT07287397;NCT07401121;"
            "NCT05508074;NCT03491462"
        ),
        "verification_anchor": "RUN-P4-048",
    },
    {
        "update_id": "UPD-2026-12-20-03",
        "date_iso": "2026-12-20",
        "release_tag": "v2.19.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-005;EALS-017;EALS-018;EALS-031;EALS-042;EALS-043;EALS-044;EALS-045;EALS-055;EALS-061",
        "decision_impact": (
            "Completes full-text and code reviews of Saloner 2026 ALLFTD CSF (N=566) and "
            "Klimovski 2026 circulating survival proteomics, registering UCSF/ALLFTD CSF and UK "
            "Biobank Olink plasma overlap groups, linking NCT04363684 and NCT05184569 (313 CT.gov / "
            "339 total records), and adding passive-cytolysis and Trautwig CSF checks (0 tier changes)."
        ),
        "headline": "ALLFTD Multi-Platform CSF & Circulating ALS Survival Proteomics Full-Text Reviews",
        "prior_state_or_assumption": (
            "Saloner 2026 ALLFTD CSF and Klimovski 2026 circulating ALS survival preprints lacked "
            "full-text table extraction, MIT GitHub pipeline review, cross-cohort overlap mapping, "
            "and antemortem ALS CSF verification."
        ),
        "new_evidence_or_revision": (
            "(1) Saloner 2026 ALLFTD/UCSF CSF (N=566) & Passive-Cytolysis Check: Full 44-page "
            "review (DOI:10.64898/2026.09.29.755483 [preprint]; 274 FTLD, 171 AD, 95 controls, 26 "
            "Other; SomaScan v4.1 n=498 plus Olink; 19/44 [43.2%] genetic GRN/C9orf72 among "
            "A/B/C-subtyped autopsy FTLD-TDP; 4/48 unsubtyped) confirms MMP10 classifies 3R-tau "
            "Pick's disease (AUC=0.98, not TDP-43) and secreted NPTX2 (EALS-005) is top severity "
            "correlate (kME=0.83 SomaScan / 0.70 Olink). Postsynaptic HOMER1 (AUC=0.89), "
            "DLG4/SHANK3, NPDC1 (TDP-B 0.83), and ISG15 (TDP-C 0.87) rise in FTLD-TDP CSF beside "
            "mitochondrial ATP5PF (0.88) and NEFL (passive-cytolysis rival) while showing only "
            "sub-FDR Spillman C9-FTD synaptosome depletion (HOMER1/DLG4/EALS-042 DLGAP1 adjusted "
            "p=0.28-0.33, panel q=0.085-0.100); 0/5 pass Trautwig DIA ANOVA QC (raw DIA sparse "
            "null DLG4 n=82/187, p=0.870; 0/4 others; NEALS PXD035026 0/5). Links UCSF/ALLFTD CSF "
            "overlap group (Oh 2023 CSF proteomics, NCT04363684) and NCT05184569 (Veri-T); confirms "
            "no SPTLC1/serine links. (2) Klimovski 2026 Serum Survival & MIT Code Review: Full v4 "
            "XML, media-1.xlsx, and MIT code review (DOI:10.64898/2026.07.20.26354798 [preprint]) "
            "verifies Tel Aviv serum DIA (n=350; PXD088390 unavailable [HTTP 404]; NfL unmeasured), "
            "Oxford serum Olink (n=380; 630 shared proteins; 37.4% ALSFRS-R missing; linked to UK "
            "AMBRoSIA/Oxford biofluid pool), and UKB EDTA plasma (n=259 pre-diagnostic MND vs "
            "4,567 controls; UKB-PPP Olink plasma cluster with PMID:42698373 and PMID:40830661, "
            "distinct from UKB WGS PMID:40682810). Tel Aviv/Oxford HRs (GSN 0.77/0.70, IGFBP2 "
            "1.27/1.36, MEGF10 1.29/1.27) raise Oxford C-index +0.059 over clinical and +0.038 "
            "(95% CI 0.016-0.058) over clinical plus serum NfL, bounded by omitted BMI (UKB "
            "pre-diagnostic IGFBP2 null) and pre-resampling bootstrap z-scoring; Trautwig "
            "center-adjusted CSF nulls (PMID:40375307; IGFBP2 p=0.227, GSN p=0.619, MEGF10 "
            "p=0.771) are cross-sectional case-control checks that do not test within-ALS survival."
        ),
        "portfolio_and_gate_consequence": (
            "Adds the UCSF/ALLFTD CSF and UK Biobank Olink plasma overlap groups (22 clusters), "
            "extends the UK AMBRoSIA/Oxford biofluid cluster, links NCT04363684 and NCT05184569 "
            "(313 CT.gov / 339 registry records / 338 unique protocols), and updates EALS-005, "
            "EALS-031, and EALS-042 cards (0 tier changes)."
        ),
        "primary_sources": (
            "DOI:10.64898/2026.09.29.755483;DOI:10.64898/2026.07.20.26354798;"
            "PMID:40375307;PMID:42698373;PMID:40830661;PMID:40682810;NCT04363684;NCT05184569"
        ),
        "verification_anchor": "RUN-P4-048",
    },
]
