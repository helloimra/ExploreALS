"""Specifications for ExploreALS v2.19.4 (Conlon LeafCutter Guardrail, ROCK/REAL, PDE4/MIF & ABL/iDReAM Ph2):
  - Prospective active-portfolio guardrail syncs across 3 directly impacted entries:
      EALS-030 (S06), EALS-038 (DN-05), and EALS-045 (DN-12), strictly preserving zero diffs
      on all 10 pre-living frozen stage CSVs and zero tier/rank/verdict shifts across all 62 hypotheses.
  - RUN-P4-052 metadata covering SHA-256-verified Tier-A open datasets (100% offline
    clean-clone reproducible; zero non-commercial files).
  - Net-new clinical trials (319 -> 330 CT.gov NCTs; 28 -> 30 international trials = 360 registry
    records / 355 unique clinical protocols after deduplicating 5 dual-registered pairs: 3 EUCT/NCT
    plus 2 Japanese iDReAM jRCT/NCT pairs jRCT2051190001 and jRCT2051220002 against NCT04744532).
"""
from __future__ import annotations

RUN_P4_052_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-052",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/53a_refresh_citations_lock_v2194.py;"
        "work/phase4_final_synthesis/scripts/53b_v2194_conlon_rock_pde4_abl_guardrails_eval.py;"
        "work/phase4_final_synthesis/scripts/53_register_living_intake_v2194.py"
    ),
    "output_artifacts": (
        "schemas/verified_citations_lock.json;"
        "work/phase4_final_synthesis/outputs/run_p4_052_v2194_conlon_rock_pde4_abl_guardrails_eval.json;"
        "registries/clinical_trials_ledger.csv;"
        "registries/living_evidence_updates.csv;"
        "registries/phase4_unified_portfolio.csv"
    ),
    "datasets_used": (
        "DS_GSE116622_CONLON;DS045_TRAUT;DS_GSE190442_YADAV;DS_GNOMAD_V41_CONSTRAINT"
    ),
    "tools_and_skills_used": (
        "pubmed-database;clinical-trials-database;gnomad-database;openfda-database;"
        "pdb-database;carbon_als.loaders;carbon_als.public_apis;living-evidence-intake"
    ),
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-22T03:00:00Z",
    "summary": (
        "Completed ExploreALS v2.19.4 Conlon 2018 LeafCutter loader hardening and ROCK1/ROCK2, "
        "PDE4B/PDE4D/MIF, and ABL1/ABL2 clinical-trial and PK-PD guardrail sync backed by 4 "
        "SHA-256-verified Tier-A open datasets (offline clean-clone reproducible) and refreshed "
        "schemas/verified_citations_lock.json to 1,357 PMIDs (+28 net-new: 26 primary plus 2 "
        "linked Published Erratum notices 37324497 and 33616612; 0 retractions; 0 unlocked "
        "errata), 1,252 DOIs (+28 incl. CrossRef-verified Nov 14, 2026 BMC Medicine iDReAM Phase 2 "
        "DOI:10.1186/s12916-026-05410-w), and 330 ClinicalTrials.gov NCTs (+11: 4 ALS trials "
        "NCT05218668, NCT01935518, NCT02238626, NCT02714036 plus 7 mechanism/PKPD/safety "
        "comparators; plus 30 international trials adding dual-registered jRCT2051190001 and "
        "jRCT2051220002 = 360 registry records / 355 unique clinical protocols): (1) hardened "
        "DS_GSE116622_CONLON via shared carbon_als.loaders.load_conlon2018_leafcutter() proving "
        "77/77 sample bijection, alphabetical Ref-minus-Case inversion on ALShigh/ALSlow/C9 vs "
        "concordant FTD, Control (n=6) plus SOD1 (n=5) reference pooling (raising |r| to "
        "0.965-0.990 and cutting FTD opposite-sign residual from 7.80% to 4.58%), 2 internal-k "
        "libraries, 604 ratios-absent rows, and 0 inverted prior public ExploreALS entries; "
        "(2) linked ALS Phase 2a oral fasudil REAL (NCT05218668, Pena 2026 PMID:42372734, n=62 "
        "actual vs ClinicalTrials.gov Dec 2026 N=40 ESTIMATED, inverted -15.4% vs -0.4% serum NfL), NCT01935518, "
        "SAFE-ROCK (PMID:38416402), Hanada 2005 CSF (PMID:17903999), belumosudil unbound CNS PK failure "
        "(NDA214783 fu,p=0.000203, plasma Cmax,u=1.072 nM vs <=5.28 nM at label 99.9% HSA; P-gp efflux and clinical P-gp/BCRP DDI inhibition), Bye 2025 Fasudil #39/107 null, Trautwig CSF "
        "ROCK2 null (p=0.937), PDB 2ESM/6ED6/7JNT/7JOV, and PKN1/PRKACA off-targets to EALS-030, "
        "EALS-038, and EALS-045; (3) equipped active COMBAT-ALS (NCT04057898) and GALNERAN-KI "
        "(NCT07321860; CT.gov officialTitle Double-Blind Phase 2a vs structured SINGLE [PARTICIPANT] "
        "Phase 2/3 lacking monotherapy arms) with completed ALS ibudilast NCT02238626 and "
        "NCT02714036 (Babu 2021 PMID:34016561), SPRINT-MS, FIBRONEER-IPF/ILD, JASCAYD Section 6 "
        "GI/weight bounds, PDB 6BOJ/3IJG, PDE4D acrodysostosis-2, MIF compartment polarity, Bye "
        "Ibudilast #58/107 null, and Spillman PDE4B synaptosome/homogenate split; and (4) synced "
        "iDReAM NCT04744532 / jRCT2051190001 / jRCT2051220002 with Nov 14, 2026 BMC Medicine Ph2 "
        "(DOI:10.1186/s12916-026-05410-w), Pagan 2022 0.94 nM DLB CSF PK (NCT03888222), PROSEEK "
        "NCT03655236 (N=513, NfL surge, 62% high-dose [384 mg] dropout), 201 Trial, NILO-PD, Bye Bosutinib #106/107 "
        "toxicity, Spillman ABL1/ABL2 divergence, PDB 3UE4/5MO4, and ABL1/ABL2 paralog boundaries, "
        "logging UPD-2026-12-22-01 through UPD-2026-12-22-04 (188 total; 0 admissions, 0 tier/verdict "
        "shifts, historical archive tables unchanged)."
    ),
}

# Verified legacy_id -> EALS accession map for fail-closed assertion in 53_register
V2194_EXPECTED_ACCESSION_MAP: dict[str, str] = {
    "S06": "EALS-030",
    "DN-05": "EALS-038",
    "DN-12": "EALS-045",
}

# Prospective portfolio guardrail syncs for v2.19.4 (0 diffs on all 10 pre-living frozen CSVs)
V2194_PORTFOLIO_CELL_OVERRIDES: dict[str, dict[str, object]] = {
    "S06": {
        "key_quantitative_anchor_append": (
            " Dec 2026 REAL Oral Fasudil & ROCK-ALS Neurophysiology Cross-Check (RUN-P4-052): "
            "Open-label Phase 2a oral fasudil trial REAL (NCT05218668, Pena 2026 PMID:42372734; "
            "n=62 actual published vs ClinicalTrials.gov N=40 estimated as of Dec 2026) reported an inverted serum NfL "
            "dose-response (-15.4% at 180 mg/day vs -0.4% at 300 mg/day) beside ROCK-ALS MUNIX-10 "
            "(NCT03792490, Wolff 2026 PMID:42235092), reinforcing controlled multi-endpoint trial "
            "design (0 tier impact)."
        ),
    },
    "DN-05": {
        "key_quantitative_anchor_append": (
            " Dec 2026 ROCK1/ROCK2 REAL, Prodrug & Belumosudil PKPD Boundaries (RUN-P4-052): "
            "Adding REAL (NCT05218668, PMID:42372734; n=62 open-label inverted serum NfL) and IV "
            "pilot NCT01935518 beside ROCK-ALS (NCT03792490, PMID:39424560), SAFE-ROCK "
            "(PMID:38416402) shows 995.3x hydroxyfasudil prodrug exposure (Hanada 2005 SAH CSF "
            "49.5 nM PMID:17903999; AOX1 species gap PMID:28166443), belumosudil (NDA214783, "
            "fu,p=0.000203, plasma Cmax,u=1.072 nM vs <=5.28 nM at label 99.9% HSA; P-gp efflux and clinical P-gp/BCRP DDI inhibition; PMID:40614122, PMID:40145677) fails unbound CNS PK, and "
            "Bye 2025 Fasudil is null (#39/107, +0.368d, p=0.209; 0 tier impact)."
        ),
    },
    "DN-12": {
        "key_quantitative_anchor_append": (
            " Dec 2026 ROCK Pathway CSF Nullity, Structural Invariance & Kinome Bounds (RUN-P4-052): "
            "Beside ROCK-ALS (NCT03792490) and REAL (NCT05218668, PMID:42372734), Trautwig 2025 "
            "multicenter DIA CSF ROCK2 is null (Pr(>F)=0.937), PDB 2ESM (PMID:16249185)/6ED6/7JNT/"
            "7JOV confirm conserved ATP-pocket geometry, and fasudil/hydroxyfasudil retain potent "
            "PKN1/PRKACA polypharmacology (Davies 2000 PMID:10998351; 0 tier impact)."
        ),
    },
}
