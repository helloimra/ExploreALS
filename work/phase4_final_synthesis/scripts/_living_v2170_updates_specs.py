"""ExploreALS v2.17.0 atomic Living Research Log entries (UPD-2026-12-19-08..09)."""
from __future__ import annotations

V2170_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-19-08",
        "date_iso": "2026-12-19",
        "release_tag": "v2.17.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-062",
        "decision_impact": (
            "Retires Wingo NHW DGKQ primary brain pQTL confounding on EALS-062 and resolves 5'-UTR "
            "Kozak-proximal rs2290402 as a distinct 3rd axis, yet exposes sub-genome-wide GWAS, FinnGen R12 "
            "Signal 1 sign reversal, SuSiE-RSS p.Q65P exclusion, and unresolved GAK/IDUA spinal QTL competition."
        ),
        "headline": "TMEM175 chr4p16.3 Fine-Mapping: DGKQ Retired, FinnGen Flip & GAK/IDUA Limits",
        "prior_state_or_assumption": (
            "EALS-062 (TMEM175) carried unresolved chr4p16.3 DGKQ brain pQTL competition (0 MESuSiE "
            "fine-mapped TMEM175 pQTLs vs DGKQ PIP=0.9999) without multi-signal COJO, SuSiE-RSS, "
            "FinnGen R12, or AlphaGenome 2 cis-splicing dissection."
        ),
        "new_evidence_or_revision": (
            "(1) DGKQ Brain pQTL Retired & 5'-UTR rs2290402 Paradox Resolved: Across Wingo 2025 NHW brain "
            "pQTLs (PMID:40921788) and van Rheenen 2021 EUR GWAS (PMID:34873335; 859 to 855 to 852 core SNPs), "
            "primary DGKQ brain pQTL rs3755958 (p=1.061e-53) is retired on Signal 1 (PP.H3=0.8530, max CS "
            "PP.H4=0.1999 at 1e-5 / 0.0244 at 1e-6) and collapses under p.M393T COJO (p=0.3989; joint "
            "p=0.4144), whereas conditioning on rs873786 peaks at TMEM175 p.M393T (rs34311866, "
            "p_cond=2.043e-6; Jinn 2019 PMID:31261387; p.M393T/p.Q65P synucleinopathy genetics Krohn 2020 "
            "PMID:31658403). Wingo TMEM175 pQTL has 0 missingness, clears protein-altering variant artifacts, "
            "and peaks at 5'-UTR (c.-10C>T, Kozak-proximal) rs2290402 (p=2.429e-9), a distinct 3rd "
            "splicing/protein axis (PP.H3=0.8376) missed by MESuSiE on AA/Hisp power. WT AlphaGenome 2 "
            "(non-commercial research use only) confirms p.Q65P abolishes distal NAGNAG acceptor 950424 "
            "(-99.6% FC / -99.9% CSC SSU; observed SJ=4.6523 on MANE Ex3-Ex4 NAGNAG 1-based junction "
            "chr4:948154-950424(+) / AlphaGenome 0-based intron 948154-950423, a minor 1.94-2.58% GTEx CNS "
            "isoform vs 100% coding p.Q65P). "
            "(2) Unresolved Sub-GWS, FinnGen Flip & GAK/IDUA Blockers: Both EUR GWAS peaks remain "
            "sub-genome-wide (1.257e-7, 5.844e-7). FinnGen R12 (n=667 ALS cases; Kurki 2023 PMID:36653562) "
            "is opposite sign on Signal 1 (rs873786 beta_T=+0.1897 p_het=0.0189; p.Q65P rs34884217 "
            "beta_C=+0.2013 p_het=0.0191; concordant only on p.M393T p=0.1474 and GAK rs11248057 "
            "p=0.0983). SuSiE-RSS excludes p.Q65P (PIP=0.0229) from the 95% CS by 38.2:1 behind rs873786 "
            "(PIP=0.8729, +3.92 SD Z-gap; 0 CSs for Signal 2), and Humphrey 2023 (PMID:36482247) CSC "
            "GAK eQTL (S2 PP.H4=0.3221 > H3=0.1210; COJO tie 0.0173 vs 0.0648) plus LSC IDUA sQTL "
            "(1 QTL credible set, S2 PP.H4=0.3155 > H3=0.2877) remain unresolved Signal 2 competitors."
        ),
        "portfolio_and_gate_consequence": (
            "Narrows EALS-062 Hurdle 1 from DGKQ pQTL confounding to sub-genome-wide GWAS, FinnGen R12 "
            "Signal 1 heterogeneity, rs873786 vs p.Q65P in-sample LD, and GAK/IDUA spinal QTL "
            "competition, informing Tier 4 parking in UPD-2026-12-19-09 and locking PMID:31261387 and PMID:31658403."
        ),
        "primary_sources": (
            "PMID:40921788;PMID:34873335;PMID:31261387;PMID:31658403;PMID:36653562;PMID:36482247"
        ),
        "verification_anchor": "RUN-P4-046",
    },
    {
        "update_id": "UPD-2026-12-19-09",
        "date_iso": "2026-12-19",
        "release_tag": "v2.17.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-062",
        "decision_impact": (
            "Parks EALS-062 (TMEM175) from Tier 3 to Tier 4 Watchlist (23 Tier 3 / 11 Tier 4; preserving "
            "Unproven status and historical archive tables unchanged) on postmortem splicing/proteomics "
            "nulls, null CRISPR screens, and an ALS-vs-PD lysosomal alkalinization polarity hazard."
        ),
        "headline": "EALS-062 (TMEM175) Parked to Tier 4 on Postmortem Nulls & Alkalinization Hazard",
        "prior_state_or_assumption": (
            "EALS-062 held Tier 3 Discovery on Brown 2022 TDP-43 Exons 2-4 skipping and PD lysosomal "
            "biology without stratified postmortem splicing, eCLIP, proteomics, CRISPR, or ALS lysosomal "
            "pH-polarity evaluation."
        ),
        "new_evidence_or_revision": (
            "(1) Cell-Model Ex1-Ex5 Skip Unconfirmed Postmortem & Proteomics/CRISPR Nulls: TMEM175 "
            "Ex1-to-Ex5 skipping chr4:932540-951207(+) replicates across Brown 2022 (PMID:35197628 "
            "+14.4-17.4%), Mendeley SGSeq (iMN 18.6%, iGN 20.4%, non-NMD), and Rummens GSE284828 "
            "aggregate-sorted cells (3/3 vs 0/3, exact permutation p=0.10), escaping canonical EJC-NMD "
            "via an in-frame Exon-6 ATG (388 aa deleting TM1-TM2/I46; E-MTAB-15653 whole-gene TPM "
            "difference-in-differences +0.1364 ceiling-blind) with 0/2 NGN2 and 0/3 ENCODE Introns 1-4 "
            "eCLIP peaks (0 (TG)>=4 tracts across 17,657 bp Introns 1-3 vs 4 downstream peaks). "
            "Postmortem confirmation fails: Faura 2025 S10 C9orf72 (PMID:40478310) cluster FDR=0.0243 "
            "ranks Ex1-Ex5 #7 (+0.518%) and fails Table S20 cell-type adjustment (DGKQ survives Table "
            "S18 FDR=0.0281; GAK Table S5 FDR=9.33e-7); absent in Ma 2022 FACS (PMID:35197626, 3/3 "
            "positive controls), Humphrey cord, and Conlon cerebellum (GTEx BA9 0.009%). Despite Yadav "
            "2023 spinal MNs (38.49 CPM; PMID:36731429), Spillman 2026 (PMID:42789089) Homogenate fails "
            "STMN2/NEFL controls (Synaptosome null p=0.571), PXD031964 has 1 peptide, Scialo 2025 "
            "(PMID:40157355) detects 0/11 runs, and Konig 2026 (PMID:41832177) / Ryan 2025 "
            "(PMID:40970386) CRISPR screens are null. "
            "(2) ALS Lysosomal Alkalinization Hazard & Reopen Triggers: ALS/FTD models show severe "
            "lysosomal vulnerability (Papadopoulos 2017 PMID:27753622; Clarke 2024 PMID:39593143; Tian "
            "2021 PMID:34031600; Hilton 2026 PMID:43161380), so blunt H+-leak agonism (Hu 2022 "
            "PMID:35750034; LAMP-1/2 Zhang 2023 PMID:37390818; drug- and LAMP-free K+-bound 7UNL/7UNM "
            "Oh 2022 PMID:35608336; pore blocker 4-AP vs DCPIB activator Oh 2022 PMID:36279431) risks "
            "hydrolase failure versus AKT-gated K+ stabilization (Wie 2021 PMID:33505021; K+-over-H+ "
            "selectivity unproven). Parked in Tier 4 pending genome-wide GWAS (p<5e-8) or human ALS "
            "iPSC-MN K+-selective rescue."
        ),
        "portfolio_and_gate_consequence": (
            "Parks EALS-062 (TMEM175) from Tier 3 to Tier 4 Parked Watchlist (23 Tier 3 / 11 Tier 4; "
            "preserving Unproven status and historical archive tables unchanged), syncs EALS-062 dossier "
            "and triage card, and locks PMID:33505021 (ErratumIn PMID:33790472) in RUN-P4-046."
        ),
        "primary_sources": (
            "PMID:35197628;PMID:40478310;PMID:35197626;PMID:36731429;PMID:42789089;PMID:40157355;"
            "PMID:41832177;PMID:40970386;PMID:27753622;PMID:39593143;PMID:34031600;PMID:43161380;"
            "PMID:35750034;PMID:37390818;PMID:35608336;PMID:36279431;PMID:33505021;PMID:33790472"
        ),
        "verification_anchor": "RUN-P4-046",
    },
]
