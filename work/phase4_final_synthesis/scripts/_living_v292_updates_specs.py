"""ExploreALS v2.9.2 Living Research Log Specs (RUN-P4-021, UPD-2026-12-12-01).

Strictly preserves all 58 hypotheses and 12 frozen historical ledgers with zero tier, rank, verdict,
evidence-basis, or hurdle changes:
  - UPD-2026-12-12-01 (EALS-006, KCNQ2 context / EFR3B-PI4KA public multi-omic & 3-cohort TDP-43 eCLIP review):
    100% open-access evaluation of EFR3B vs EFR3A and PI4KIIIalpha across 3 public TDP-43 eCLIP
    cohorts (GSE276985 NGN2, hg19-lifted GSE122648 SH-SY5Y, expression-gated ENCODE K562/HepG2;
    GSE254209 excluded as CHMP7 eCLIP), GSE279980 cytoplasmic TDP-43dNLS 4sU SLAM-seq, i3Neuron
    TDP-43 KD (Brown 2022, Sinha 2025 preprint), 5 adult human CNS snRNA-seq cohorts (Pineda BA4,
    Petrescu/Edinburgh BA44/BA46, Takeuchi LSC, Barretto GSE330130 LSC, Zelic/NIH GSE287257 CSC),
    NYGC spinal cord bulk RNA with symmetric glia/MBP/VIF sensitivities (Humphrey 2023), and
    proteomics (Spillman 2026, PXD055796 McEachin 2025, PXD054548 Dargan 2025, PXD058981 Scialo 2025).
"""
from __future__ import annotations

RUN_P4_021_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-021",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/22_register_living_intake_v292.py;"
        "work/phase4_final_synthesis/scripts/01_build_phase4_unified_portfolio.py;"
        "work/phase4_final_synthesis/scripts/02_render_phase4_synthesis.py"
    ),
    "output_artifacts": (
        "schemas/verified_citations_lock.json;registries/living_evidence_updates.csv;registries/analysis_runs.csv"
    ),
    "datasets_used": (
        "DS001_FLAGSHIP;DS003_PB;DS_EDIN_PB;DS031_ZHANG;DS029_SPILL;DS_CRYPTIC;"
        "DS_GENCODE_V46_COMP_GTF;DS_GNOMAD_V41_CONSTRAINT;"
        "DS_PXD054548_NEURITE;DS_PXD058981_SCIALO"
    ),
    "tools_and_skills_used": (
        "gnomad-database;gtex-database;carbon_als.loaders;carbon_als.io_guards;uv-python"
    ),
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-12T01:30:00Z",
    "summary": (
        "Completed a 100% open-access public multi-omic, 3-cohort TDP-43 eCLIP, and 5-cohort adult "
        "CNS snRNA-seq review of EFR3B and the PI4KIIIalpha complex (UPD-2026-12-12-01 linked to "
        "EALS-006 KCNQ2; 103 total log entries), holding EFR3B off-portfolio as an unproven watch "
        "across 18 locked primary PMIDs and 1 locked bioRxiv DOI (925 PMIDs, 792 DOIs, 231 NCTs; "
        "0 retractions). Preserves all 58 hypotheses and 12 frozen historical ledgers with zero "
        "tier, rank, verdict, or hurdle shifts."
    ),
}

V292_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-12-01",
        "date_iso": "2026-12-12",
        "release_tag": "v2.9.2",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-006",
        "decision_impact": (
            "Retains EALS-006 (KCNQ2, #3/58 Tier 2) and holds EFR3B outside the 58-hypothesis "
            "portfolio (unproven exploratory watch, 0 tier or rank shifts); weighs spinal EFR3B "
            "glial/bulk loss against adult neuronal EFR3A dominance, non-replicated neuronal "
            "TDP-43 eCLIP, and zero genetic or druggable anchors."
        ),
        "headline": "EFR3B-PI4KA TDP-43 eCLIP, Adult EFR3A Paralog Flip, and Spinal snRNA Review",
        "prior_state_or_assumption": (
            "Plasma-membrane PI4P synthesis by the EFR3B-PI4KA-TTC7B-FAM126A complex (PMID:26571211) "
            "maintains the PI(4,5)P2 pool required for neuronal Kv7.2/KCNQ2 gating (PMID:12670425; "
            "ALS KCNQ2 splicing context in EALS-006, PMID:41174170), and i3Neuron TDP-43 knockdown "
            "models suggested EFR3B loss without testing neuronal TDP-43 eCLIP replication, adult "
            "human CNS snRNA paralog stoichiometry, or bulk spinal composition confounding."
        ),
        "new_evidence_or_revision": (
            "(1) Paralog Flip, 5-Cohort CNS snRNA & NYGC Composition (PMID:35197628, PMID:40667039, "
            "PMID:38521060, PMID:42551425, PMID:41218062, PMID:42619860, PMID:40132594, PMID:36482247): "
            "i3Neurons (Brown -0.315 log2FC, padj=4.43e-9, 0 cryptic exons; Sinha preprint -0.314, "
            "p=0.0022) show 10.4x-10.5x molar EFR3B>EFR3A (14.4x counts; MANE 7,486/5,433 bp). "
            "Adult cortex flips to 2.9x-3.4x EFR3A (Pineda BA4 n=16/16 -0.078 p=0.602, L5 -0.197 "
            "p=0.102, 8 lineages null; Petrescu/Edinburgh n=27/7 Exc -0.370 p=0.0396, glia -0.736 to -1.156). "
            "In 2 lumbar (Takeuchi, Barretto preprint GSE330130) and 1 cervical (Zelic GSE287257) spinal "
            "snRNA cohorts, lumbar MNs stay EFR3A-dominant (1.27x-1.73x; MN null p=0.26-0.93; cervical "
            "Neuron p=0.147), Oligodendrocytes enrich EFR3B (1.37x-1.86x), and cervical GSE287257 loss "
            "is glial (OPC -0.698 p=0.0034, Astro -0.322 p=0.0083, Oligo -0.412 p=0.022). Humphrey/NYGC "
            "spinal RNA (age/sex/RIN/prep/site-adjusted; SOD1/FUS, ALS-AD/FTD, singleton excluded) "
            "neuronal+glial HC3-t OLS gives Cervical -0.545 log2TPM (p=2.67e-7) and Lumbar -0.417 "
            "(p=4.84e-8), attenuating under +MBP (VIF 2.03-2.19: Cervical -0.125 p=0.100, Lumbar -0.208 "
            "p=0.0091); Lumbar EFR3A (+0.198) collapses with glia (+0.054 p=0.514). (2) 3-Cohort "
            "TDP-43 eCLIP, Proteomics & Hold (PMID:40456907, PMID:31665631, PMID:40157355, PMID:40737092, "
            "PMID:42789089, PMID:40865525, PMID:42135512, DOI:10.1101/2024.01.31.572110): SH-SY5Y GSE122648 "
            "calls 5 peaks (2 3'UTR), NGN2 GSE276985 fails (0/4 3'UTR/introns; 1 CDS vs PI4KA 4/4), ENCODE "
            "K562/HepG2 lack EFR3B, and Krispin preprint TDP-43 (delta-NLS) SLAM-seq GSE279980 is null "
            "(+0.082 new-to-total RNA, p=0.0784). Dargan PXD054548 enriches neurites (+1.444 log2); Spillman "
            "C9-FTD synaptosomes dip nominally (-0.430 p=0.0087, padj=0.225; homogenate +0.164 p=0.424); "
            "Scialo SH-SY5Y PXD058981 (STMN2 -2.771) is null in KD (+0.269 p=0.441) and aggregates "
            "(-0.242 p=0.461); Zhang spatial RNA omits EFR3B; McEachin C9-ALS spinal TMT PXD055796 hits "
            "ceiling (-0.130 p=0.154; controls null). gnomAD v4.1 pLI=0.0 (LOEUF=0.753, misZ=4.27) and 0 "
            "genetic/SSO anchors hold EFR3B."
        ),
        "portfolio_and_gate_consequence": (
            "Retains EALS-006 (KCNQ2) at #3/58 (Tier 2 Core) with zero rank or hurdle-count changes "
            "and holds EFR3B outside the 58-hypothesis portfolio pending TDP-43-stratified human "
            "spinal motor-neuron PI4P rescue tests."
        ),
        "primary_sources": (
            "PMID:26571211;PMID:12670425;PMID:41174170;PMID:35197628;PMID:40667039;PMID:38521060;"
            "PMID:42551425;PMID:41218062;PMID:42619860;PMID:40132594;PMID:36482247;PMID:40456907;"
            "PMID:31665631;PMID:40157355;PMID:40737092;PMID:42789089;PMID:40865525;PMID:42135512;"
            "DOI:10.1101/2024.01.31.572110"
        ),
        "verification_anchor": "RUN-P4-021",
    },
]
