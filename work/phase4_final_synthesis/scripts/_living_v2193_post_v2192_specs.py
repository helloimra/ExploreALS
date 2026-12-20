"""Specifications for ExploreALS v2.19.3 (Active ALS Clinical, Paralog, PKPD & EU CTIS Guardrails):
  - Prospective active-portfolio guardrail syncs across 3 directly impacted entries:
      EALS-031 (S07), EALS-058 (L06), and EALS-004 (C004), strictly preserving zero diffs
      on all 10 pre-living frozen stage CSVs and zero tier/rank/verdict shifts across all 62 hypotheses.
  - RUN-P4-051 metadata covering 5 SHA-256-verified Tier-A open datasets (100% offline
    clean-clone reproducible; zero non-commercial files).
  - Net-new clinical trials (314 -> 319 CT.gov NCTs; 26 -> 28 international trials = 347 registry
    records / 344 unique clinical protocols after deduplicating 3 dual-registered EUCT/NCT pairs).
"""
from __future__ import annotations

RUN_P4_051_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-051",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/52a_refresh_citations_lock_v2193.py;"
        "work/phase4_final_synthesis/scripts/52b_v2193_clinical_paralog_pkpd_guardrails_eval.py;"
        "work/phase4_final_synthesis/scripts/52_register_living_intake_v2193.py"
    ),
    "output_artifacts": (
        "schemas/verified_citations_lock.json;"
        "work/phase4_final_synthesis/outputs/run_p4_051_v2193_clinical_paralog_pkpd_guardrails_eval.json;"
        "registries/clinical_trials_ledger.csv;"
        "registries/living_evidence_updates.csv;"
        "registries/phase4_unified_portfolio.csv"
    ),
    "datasets_used": (
        "DS_GNOMAD_V41_CONSTRAINT;DS_GSE190442_YADAV;DS001_COUNTS;DS001_META;DS001_FEAT"
    ),
    "tools_and_skills_used": (
        "pubmed-database;clinical-trials-database;gnomad-database;openfda-database;"
        "pdb-database;carbon_als.loaders;carbon_als.public_apis;living-evidence-intake"
    ),
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-20T15:10:00Z",
    "summary": (
        "Completed ExploreALS v2.19.3 active ALS clinical-trial, paralog-selectivity, unbound CNS "
        "PK-PD, secretome, and EU CTIS regulatory guardrail sync backed by 5 SHA-256-verified "
        "Tier-A open datasets (offline clean-clone reproducible) and refreshed "
        "schemas/verified_citations_lock.json to 1,329 PMIDs (+29 net-new: 26 primary plus 3 "
        "auto-locked ErratumIn PMIDs 30496099, 32268078, and 37861274; 0 retractions; 0 unlocked "
        "errata), 1,224 DOIs (+29 PMID-linked DOIs), and 319 ClinicalTrials.gov NCTs (+5: "
        "NCT01786174, NCT01665144, NCT06141486, NCT03435861, NCT02646982; plus 28 international "
        "trials = 347 registry records / 344 unique clinical protocols after deduplicating 3 "
        "dual-registered EUCT/NCT pairs): (1) added completed 4-week ALS Phase 2a fingolimod "
        "NCT01786174 (Berry 2017 PMID:28662296, ALSFRS-R MDE80=2.52 pts/4wk, FOXP3/CD3E FC ratio=0.875 "
        "sequestration artifact), EXPAND NCT01665144 (PMID:29576505), frexalimab nrSPMS "
        "NCT06141486 (PMID:38354138), and NYGC S1PR5 +MOG myelin collapse, linked tegoprubart "
        "NCT04322149 (PMID:39480764) to EALS-031, and separated non-depleting basiliximab and "
        "tegoprubart from B-cell-depleting rituximab and lymphoid-sequestering fingolimod on the "
        "EALS-031 monograph; (2) synced EXPERTS-ALS ISRCTN15525855 Feb 2026 neflamapimod "
        "selection (noting live ISRCTN XML lag), VIP NCT03435861 (PMID:41287056), EALS-058 "
        "TBK1/OPTN MK2-RIPK1 watch (PMID:28920954), PDB 9Z3L zunsemetinib (PMID:43095974), and "
        "dual-registered EU CTIS masitinib Suspended AB23005 (EUCT:2024-511244-12-01 / "
        "NCT07174492) and Halted AB19001 (EUCT:2024-516671-33-00 / NCT03127267) alongside "
        "ALSP/HDLS CSF1R, 3-drug FDA CSF1R safety, and lumbar Schwann IL34/PMP22 confounding; "
        "and (3) installed Acacia digoxin NCT07047209 ATP1A2/ATP1A3/ATP1A1 paralog and 0-0.64 nM "
        "CSF bounds (PDB 9WAJ/9ROG; NYGC ATP1A2 +AQP4 collapse vs SLC1A2 Cervical loss on "
        "EALS-004) plus Sonustun 2025 PXD057067 telmisartan secretome contaminant forensics "
        "(299/1,149 = 26.02%), 0.39-0.67 nM NHP-PET unbound CNS PK, and CEDAR NCT02646982 / "
        "RADAR bounds, logging UPD-2026-12-20-10 through UPD-2026-12-20-12 (184 total; 0 "
        "admissions, 0 tier/verdict shifts, historical archive tables unchanged)."
    ),
}

# Verified legacy_id -> EALS accession map for fail-closed assertion in 52_register
V2193_EXPECTED_ACCESSION_MAP: dict[str, str] = {
    "S07": "EALS-031",
    "L06": "EALS-058",
    "C004": "EALS-004",
}

# Prospective portfolio guardrail syncs for v2.19.3 (0 diffs on all 10 pre-living frozen CSVs)
V2193_PORTFOLIO_CELL_OVERRIDES: dict[str, dict[str, object]] = {
    "S07": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Lymphoid-Sequestration & Costimulatory Comparator Boundaries (RUN-P4-051): "
            "Completed 4-week ALS Phase 2a fingolimod trial NCT01786174 (Berry 2017 PMID:28662296; "
            "N=30 randomized, 28 analyzed; 0/18 vs 0/10 SAEs; Weeks 0-4 ALSFRS-R MDE80=2.52 pts/4wk unproven) "
            "illustrates a whole-blood PAXgene FOXP3/CD3E FC ratio=0.875 (0.196/0.224) lymphoid-sequestration "
            "artifact orthogonal to active Treg expansion, alongside EXPAND SPMS NCT01665144 (PMID:29576505, "
            "erratum PMID:30496099; non-relapsing HR=0.87, T25W p=0.44) and NYGC S1PR5 +MOG myelin collapse "
            "(Lumbar p=0.546, Cervical p=0.619; PDB 7EVY/7EW1 PMID:34526663). Fc-silenced non-depleting "
            "anti-CD40LG tegoprubart (NCT04322149, PMID:39480764; 0 CSF/BBB sampling) and opposite-polarity "
            "non-depleting 4-class/5-drug anti-CD25 basiliximab (NCT01884571, PMID:29308669) are separated "
            "from B-cell-depleting rituximab (DRKS00030948, PMID:42902402) and monitored beside "
            "frexalimab nrSPMS NCT06141486 (PMID:38354138; PDB 6PE8/6PE9 PMID:31382872; 0 tier impact)."
        ),
    },
    "L06": {
        "key_quantitative_anchor_append": (
            " Dec 2026 EXPERTS-ALS Neflamapimod & MK2-RIPK1 Genotyping Watch (RUN-P4-051): "
            "UK-MNDRI/CervoMed selected oral p38-alpha inhibitor neflamapimod (VX-745) for "
            "EXPERTS-ALS (ISRCTN15525855; live XML lag as of Dec 2026; VIP AD NCT03435861 "
            "PMID:41287056 CSF GFAP/sTREM2/pleocytosis; PDB 9Z3L zunsemetinib PMID:43095974); "
            "because p38-alpha/MK2 blockade suppresses TNF-alpha synthesis while removing the "
            "inhibitory MK2 brake on RIPK1 (Menon 2017 PMID:28920954) parallel to TBK1, TBK1/OPTN "
            "carrier genotyping stays an unproven clinical monitoring watch (0 tier impact)."
        ),
    },
    "C004": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Per-Astrocyte (+AQP4) ATP1A2-vs-SLC1A2 Spinal Deconvolution Note (RUN-P4-051): "
            "In NYGC postmortem spinal cord adjusted for AQP4 (testing per-astrocyte shifts beyond "
            "unadjusted bulk homogenate), pre-readout Acacia digoxin (NCT07047209; Gallardo 2014 "
            "PMID:25344630; Iyer 2023 PMID:38015828; Ruegsegger 2016 PMID:26619836; PDB 9WAJ "
            "PMID:42377349; PDB 9ROG PMID:42669691) target ATP1A2 is null (Lumbar p=0.535, Cervical "
            "p=0.544) whereas EAAT2 (SLC1A2) shows per-astrocyte spinal loss (Lumbar p=0.011, "
            "Cervical beta=-0.516, p=8.6e-4; 0 tier impact)."
        ),
    },
}
