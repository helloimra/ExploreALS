"""Programmatic Markdown section builders for reports/CARBON_ALS_FINAL_PORTFOLIO_SYNTHESIS.md."""
from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

from _candidate_contrasts_b import KEY_MECHANISTIC_CONTRASTS_9
from _phase4_helpers import biological_evidence_sort_key
from _public_taxonomy import sanitize_active_csv_prose
from carbon_als.accessions import legacy_to_accession, translate_legacy_tokens_in_prose


def atlas_url(chrom: str, start: str, end: str, pad_bp: int = 250) -> str:
    lo = max(1, int(start) - pad_bp)
    hi = int(end) + pad_bp
    return (
        f"https://deepmind.google.com/science/alphagenome/atlas?q={chrom}:{lo}-{hi}"
        "&m=locus&lItems=avi,section:RNA_SEQ,section:SPLICE_JUNCTIONS,section:DNASE"
    )


def build_exec_and_transition_md(
    summary: dict[str, Any],
    port_rows: list[dict[str, str]],
    intake_map: dict[str, dict[str, str]],
) -> list[str]:
    sha = summary["registry_sha12"]
    cd = summary["counts_by_decision"]
    ce = summary["counts_by_scientific_tier"]
    cp = summary["counts_by_epistemic_state"]
    ox = summary["origin_x_tier_matrix"]
    et_map = summary["explore_tier_to_carbon_decision"]

    n_port = len(port_rows)
    n_liv = sum(1 for r in port_rows if r["origin_phase"] == "LIVING_EVIDENCE_INTAKE")
    by_id_exec = {r["portfolio_id"]: r for r in port_rows}
    t2_rows_exec = [r for r in port_rows if r["scientific_actionability_tier"] == "TIER_2_FOCUSED_GATE_FIRST"]
    t2_core_n = sum(1 for r in t2_rows_exec if r["decision"] == "KEEP_CORE")
    t2_exp_n = sum(1 for r in t2_rows_exec if r["decision"] == "KEEP_EXPLORATORY_UNPROVEN")
    t2_ids_str = ", ".join(f"`#{r['unified_rank']} {r['portfolio_id']}`" for r in t2_rows_exec)
    t4_rows_exec = [r for r in port_rows if r["scientific_actionability_tier"] == "TIER_4_PARKED_INSUFFICIENT_EVIDENCE"]
    t4_rks = [int(r["unified_rank"]) for r in t4_rows_exec]
    t4_span = f"#{min(t4_rks)}–#{max(t4_rks)}" if t4_rks else "#28–#36"
    t4_ids_str = ", ".join(f"`{r['portfolio_id']}`" for r in t4_rows_exec)
    est_ids_str = ", ".join(f"`{r['portfolio_id']}`" for r in port_rows if r["epistemic_state"] == "ESTABLISHED_BENCHMARK")
    cand_bm_ids_str = ", ".join(f"`{r['portfolio_id']}`" for r in port_rows if r["epistemic_state"] == "CANDIDATE_BIOMARKER")
    atg4b_rk = by_id_exec["DN-01"]["unified_rank"]
    celf5_rk = by_id_exec["DN-04"]["unified_rank"]
    il1rl1_rk = by_id_exec["C007"]["unified_rank"]

    reg_dir = Path(__file__).resolve().parents[3] / "registries"
    n_runs_dyn = sum(1 for _ in csv.DictReader((reg_dir / "analysis_runs.csv").open(encoding="utf-8")))
    n_ds_dyn = sum(1 for _ in csv.DictReader((reg_dir / "datasets_manifest.csv").open(encoding="utf-8")))
    n_ext_dyn = max(0, n_ds_dyn - 2)
    lines = [
        "# ExploreALS: Cross-Phase Portfolio & Translational Execution Synthesis",
        "",
        f"<!-- REGISTRY_CONCORDANCE_SHA12: p4_port={sha['phase4_unified_portfolio']} p4_cis={sha['phase4_unified_cis_intervals']} "
        f"p3a_ot={sha['phase3_sso_offtarget_audit']} p3a_rd={sha['phase3_execution_readiness']} "
        f"p3b_cand={sha['phase3b_denovo_candidates']} p3b_sso={sha['phase3b_denovo_sso_intervals']} -->",
        "",
        "> **Programmatically rendered** by `02_render_phase4_synthesis.py` (`RUN-P4-002`) from verified registries "
        f"[phase4_unified_portfolio.csv](../registries/phase4_unified_portfolio.csv) (`{n_port}` hypotheses), "
        f"[phase4_unified_cis_intervals.csv](../registries/phase4_unified_cis_intervals.csv) (`{summary.get('total_unified_cis_intervals', 35)}` `GRCh38` Coordinate-Only Cis-Regulatory Search Windows, `0` chemically modified synthesis-ready ASO sequences), and "
        f"[subnode_dissection.csv](../registries/subnode_dissection.csv) (`18` subunit/comparator dissections). "
        "Synthesizes Phase 1 ([PHASE1_PORTFOLIO_ADJUDICATION_REPORT.md](PHASE1_PORTFOLIO_ADJUDICATION_REPORT.md)), "
        "Phase 2 ([CARBON_ALS_PHASE2_MASTER_PORTFOLIO_SYNTHESIS.md](CARBON_ALS_PHASE2_MASTER_PORTFOLIO_SYNTHESIS.md)), "
        "Phase 3A ([PHASE3A_EXECUTION_SAFETY_AND_EVOI_TRIAGE.md](phase3/PHASE3A_EXECUTION_SAFETY_AND_EVOI_TRIAGE.md)), "
        "Phase 3B ([PHASE3B_DENOVO_UNBIASED_DISCOVERY.md](phase3/PHASE3B_DENOVO_UNBIASED_DISCOVERY.md)), and "
        "Living-Evidence Intake ([living_evidence_candidates.csv](../registries/living_evidence_candidates.csv)).",
        "",
        "## 1. Executive Summary & Portfolio Partition",
        "",
        f"Across four staged computational and clinical-evidence phases plus living-evidence target intake (`{n_runs_dyn}` reproducible runs in `registries/analysis_runs.csv` across `{n_ds_dyn}` SHA-256-locked open-access resources [`{n_ext_dyn}` external accessions + `2` repo-bundled reference maps]), `ExploreALS` evaluates `33` published clinical, genetic, and neuropathological ALS programs (`C001–C024`, `S01–S09`), `18` complex/panel subunits and selectivity comparators, `19` systematic multi-omic screen nominations (`DN-01–DN-19`), and `{n_liv}` living-evidence molecular target intakes (`L01` `CGAS`, `L02` `NADSYN1`, `L03` `CYFIP2`, `L04` `DNAJC7`, `L05` `CFAP410`) (**`{n_port}` unified hypotheses total**):",
        "",
        f"| Scientific Actionability & Decision Partition | Curated Clinical & Genetic (`33`) | Multi-Omic Screen (`19`) | Living Intake (`{n_liv}`) | Unified Total (`{n_port}`) | Epistemic State & Governance Rule |",
        "| :--- | :---: | :---: | :---: | :---: | :--- |",
        f"| **`TIER_1_ACTIONABLE_NOW`** (`0` programs currently qualify) | `{ox['CURATED_CLINICAL_33'].get('TIER_1_ACTIONABLE_NOW', 0)}` | `{ox['PHASE3B_DENOVO_19'].get('TIER_1_ACTIONABLE_NOW', 0)}` | `{ox.get('LIVING_EVIDENCE_INTAKE', {}).get('TIER_1_ACTIONABLE_NOW', 0)}` | **`{ce.get('TIER_1_ACTIONABLE_NOW', 0)}`** | Reserved for programs clearing prospective Phase 1b PK/PD or analytical assay bridging without open mechanism gates |",
        f"| **`TIER_2_FOCUSED_GATE_FIRST`** (`{t2_core_n} KEEP_CORE` + `{t2_exp_n} KEEP_EXPLORATORY`) | `{ox['CURATED_CLINICAL_33'].get('TIER_2_FOCUSED_GATE_FIRST', 0)}` | `{ox['PHASE3B_DENOVO_19'].get('TIER_2_FOCUSED_GATE_FIRST', 0)}` | `{ox.get('LIVING_EVIDENCE_INTAKE', {}).get('TIER_2_FOCUSED_GATE_FIRST', 0)}` | **`{ce.get('TIER_2_FOCUSED_GATE_FIRST', 0)}`** | Focused preclinical/PD/IND gate before clinical commitment ({t2_ids_str}) |",
        f"| **`TIER_3_EXPLORATORY_DISCOVERY`** (`{ce.get('TIER_3_EXPLORATORY_DISCOVERY', 0)} KEEP_EXPLORATORY`) | `{ox['CURATED_CLINICAL_33'].get('TIER_3_EXPLORATORY_DISCOVERY', 0)}` | `{ox['PHASE3B_DENOVO_19'].get('TIER_3_EXPLORATORY_DISCOVERY', 0)}` | `{ox.get('LIVING_EVIDENCE_INTAKE', {}).get('TIER_3_EXPLORATORY_DISCOVERY', 0)}` | **`{ce.get('TIER_3_EXPLORATORY_DISCOVERY', 0)}`** | Active mechanistic discovery triage queue (`UNPROVEN_UNTESTED`, incl. `3` Tier 3 deep-dive monographs `#{atg4b_rk} DN-01` ATG4B, `#{il1rl1_rk} C007` sST2 & `#{celf5_rk} DN-04` CELF5) |",
        f"| **`TIER_4_PARKED_INSUFFICIENT_EVIDENCE`** (`{ce.get('TIER_4_PARKED_INSUFFICIENT_EVIDENCE', 0)} KEEP_EXPLORATORY`) | `{ox['CURATED_CLINICAL_33'].get('TIER_4_PARKED_INSUFFICIENT_EVIDENCE', 0)}` | `{ox['PHASE3B_DENOVO_19'].get('TIER_4_PARKED_INSUFFICIENT_EVIDENCE', 0)}` | `{ox.get('LIVING_EVIDENCE_INTAKE', {}).get('TIER_4_PARKED_INSUFFICIENT_EVIDENCE', 0)}` | **`{ce.get('TIER_4_PARKED_INSUFFICIENT_EVIDENCE', 0)}`** | Parked watchlist (`{t4_span}`: {t4_ids_str}); preserves `UNPROVEN_UNTESTED` (`0` new `DROP`s) |",
        f"| **`COMPANION_PROTOCOL_ONLY`** (`1 KEEP_EXPLORATORY`) | `{ox['CURATED_CLINICAL_33'].get('COMPANION_PROTOCOL_ONLY', 0)}` | `{ox['PHASE3B_DENOVO_19'].get('COMPANION_PROTOCOL_ONLY', 0)}` | `{ox.get('LIVING_EVIDENCE_INTAKE', {}).get('COMPANION_PROTOCOL_ONLY', 0)}` | **`{ce.get('COMPANION_PROTOCOL_ONLY', 0)}`** | `C005` TMS SICI/SDTC + living-CSF `NPTX2` stage-gating protocol for `C006` (never a drug bundle) |",
        f"| **`BIOMARKER_BENCHMARK_ONLY`** (`{ce.get('BIOMARKER_BENCHMARK_ONLY', 0)} RECLASSIFY`) | `{ox['CURATED_CLINICAL_33'].get('BIOMARKER_BENCHMARK_ONLY', 0)}` | `{ox['PHASE3B_DENOVO_19'].get('BIOMARKER_BENCHMARK_ONLY', 0)}` | `{ox.get('LIVING_EVIDENCE_INTAKE', {}).get('BIOMARKER_BENCHMARK_ONLY', 0)}` | **`{ce.get('BIOMARKER_BENCHMARK_ONLY', 0)}`** | `{cp.get('ESTABLISHED_BENCHMARK', 0)} ESTABLISHED_BENCHMARK` ({est_ids_str}) + `{cp.get('CANDIDATE_BIOMARKER', 0)} CANDIDATE_BIOMARKER` ({cand_bm_ids_str}) |",
        f"| **`DROPPED_FALSIFIED_EXCLUDED`** (`{ce.get('DROPPED_FALSIFIED_EXCLUDED', 0)} DROP`) | `{ox['CURATED_CLINICAL_33'].get('DROPPED_FALSIFIED_EXCLUDED', 0)}` | `{ox['PHASE3B_DENOVO_19'].get('DROPPED_FALSIFIED_EXCLUDED', 0)}` | `{ox.get('LIVING_EVIDENCE_INTAKE', {}).get('DROPPED_FALSIFIED_EXCLUDED', 0)}` | **`{ce.get('DROPPED_FALSIFIED_EXCLUDED', 0)}`** | Scoped counterevidence only: `{cp.get('FALSIFIED_CLINICAL', 0)}` clinical + `{cp.get('FALSIFIED_PK_SAFETY', 0)}` PK/safety + `{cp.get('DEPRIORITIZED_TESTED_REGIMEN', 0)}` deprioritized tested regimen + `{cp.get('ARTIFACT_CONFOUNDED', 0)}` artifact |",
        f"| **Total** | **`33`** | **`19`** | **`{n_liv}`** | **`{n_port}`** | **`{cd['KEEP_CORE']}` `KEEP_CORE` · `{cd['KEEP_EXPLORATORY_UNPROVEN']}` `KEEP_EXPLORATORY` · `{cd['RECLASSIFY_BENCHMARK_OR_BIOMARKER']}` `BENCHMARK` · `{cd['DROP']}` `DROP`** |",
        "",
        "### 1.1 Curated Clinical & Genetic Tier Breakdown (`33` Programs)",
        "",
        "| Curated Program Group (`33` Items) | `KEEP_CORE` | `KEEP_EXPLORATORY` | `BENCHMARK` | `DROP` | Key Scientific Adjudication |",
        "| :--- | :---: | :---: | :---: | :---: | :--- |",
    ]
    c019_hc = by_id_exec["C019"]["unsolved_hurdle_count"]
    notes = {
        "Tier_1_White_Space_Core": f"`C013` -> SOC benchmark; `C015` (`chr14q12` `SCFD1/G2E3`) & `C023` (`YKT6` `p.Tyr64Cys`) -> `TIER_3`; `C016` (glial iron) & `C019` (`{c019_hc}`-hurdle Arm B `TYK2`-selective vs dual `TYK2`/`JAK1`; Arm A Baricitinib retired on CNS PK/VTE) -> `TIER_4_PARKED`",
        "Tier_2_Crowded_Clinical_Benchmarks_And_Combinatorial_Anchors": "`C001` (`UNC13A #2`, `#1`) & `C002` (`STMN2 #2`, `#2`) retained as top `KEEP_CORE` (`TIER_2` Stage 2 multiplex anchors; standalone 1-plex crowded)",
        "Tier_3_Subtype_Restricted_Class_Caution_Or_Safety_Hold": f"`C017` -> candidate CSF staging biomarker (`rs3831317` KO null, `GPNMB` protective); `C018` (`C1q` IT watchlist) -> `TIER_3`; `C020` (pulsed PIKfyve) & `C021` (`Icerguastat`, `25 mg BID` unmeasured CSF Kp,uu + cardiac safety gate) -> `TIER_4_PARKED`",
        "Tier_4_Exploratory_Mechanistic_Comparators": f"`C006` (`KCNQ2` exon-5 SSO) -> `KEEP_CORE` (`TIER_2` `#3`); `C007` (`TIER_3` `#{il1rl1_rk}` Deep-Dive), `C022` (`DNAJB2` Mendelian chaperone, `TIER_3`), `C014` (`TIER_3`), `C005` (companion); `C010` (`Ropinirole`) -> `DROP` (`DEPRIORITIZED_TESTED_REGIMEN`)",
        "Tier_5_Parked_Negative_Or_Exposure_Benchmarks": "`C003` (`Ezogabine`) -> TMS SICI PD calibrator; `C004`, `C008`, `C009`, `C011`, `C012`, `C024` (`Pegcetacoplan` MERIDIAN) confirmed `DROP`",
        "Unadopted_Screen_Or_Blind_Survivor": f"`S06` (`SARM1` non-orthosteric T-lock) -> `{by_id_exec['S06']['decision']}` (`TIER_2` `#{by_id_exec['S06']['unified_rank']}`); `S07` (`Aldesleukin` low-pNfH) -> `TIER_2` (`#{by_id_exec['S07']['unified_rank']}`); `S09` (`Censavudine`) -> `TIER_3`; `S02` (`CuATSM` `NCT04082832` unreported) -> `TIER_4_PARKED`; `S08` -> SOC benchmark; `4` `DROP`",
    }
    for et in (
        "Tier_1_White_Space_Core",
        "Tier_2_Crowded_Clinical_Benchmarks_And_Combinatorial_Anchors",
        "Tier_3_Subtype_Restricted_Class_Caution_Or_Safety_Hold",
        "Tier_4_Exploratory_Mechanistic_Comparators",
        "Tier_5_Parked_Negative_Or_Exposure_Benchmarks",
        "Unadopted_Screen_Or_Blind_Survivor",
    ):
        d = et_map.get(et, {})
        lines.append(
            f"| `{et}` | `{d.get('KEEP_CORE', 0)}` | `{d.get('KEEP_EXPLORATORY_UNPROVEN', 0)}` | "
            f"`{d.get('RECLASSIFY_BENCHMARK_OR_BIOMARKER', 0)}` | `{d.get('DROP', 0)}` | {notes[et]} |"
        )
    lines.extend([
        "",
        "### 1.2 Nine Key Mechanistic Contrasts & Translational Falsifications",
        "",
        "| Program(s) | Mechanistic Domain | Naive Field Assumption | Verified Re-Analysis Finding | Pre-Specified Falsification / Gate |",
        "| :--- | :--- | :--- | :--- | :--- |",
        *[
            f"| {', '.join(f'**`{legacy_to_accession(str(x))}`**' for x in row['ids'])} | **{row['domain']}** | {row['naive']} | {row['finding']} | {row['gate']} |"
            for row in KEY_MECHANISTIC_CONTRASTS_9
        ],
    ])
    return [translate_legacy_tokens_in_prose(ln) for ln in lines]


def build_roadmaps_and_tables_md(
    summary: dict[str, Any],
    port_rows: list[dict[str, str]],
    cis_rows: list[dict[str, str]],
    sub_rows: list[dict[str, str]],
) -> list[str]:
    celf = summary["dn04_celf5_deep_profile"]
    gl = celf["gene_liability_profile"]
    ny_c = celf["celf5_nygc_multiregion"]["Spinal_Cord_Cervical"]
    ny_l = celf["celf5_nygc_multiregion"]["Spinal_Cord_Lumbar"]
    ny_m = celf["celf5_nygc_multiregion"]["Cortex_Motor"]
    pan = celf["phase3b_f1_f2_nygc_panel_summary"]

    bio_rk_map = {r["portfolio_id"]: i for i, r in enumerate(sorted(port_rows, key=biological_evidence_sort_key), 1)}
    by_id = {r["portfolio_id"]: r for r in port_rows}

    def _trl_short(pid: str) -> str:
        raw = by_id[pid]["clinical_readiness_trl"]
        return "_".join(raw.split("_")[:2]) if raw.startswith("TRL_") else raw

    def _rk(pid: str) -> str:
        return by_id[pid]["unified_rank"]

    def _hc(pid: str) -> str:
        return by_id[pid]["unsolved_hurdle_count"]

    def _tier(pid: str) -> str:
        return by_id[pid]["scientific_actionability_tier"]

    def _dec(pid: str) -> str:
        return by_id[pid]["decision"]

    t2_rm = [r for r in port_rows if r["scientific_actionability_tier"] in {"TIER_1_ACTIONABLE_NOW", "TIER_2_FOCUSED_GATE_FIRST"}]
    t2_rm_ids = ", ".join(f"`#{r['unified_rank']} {r['portfolio_id']}`" for r in t2_rm)
    t3_deep = [by_id[pid] for pid in ("DN-01", "C007", "DN-04") if pid in by_id and by_id[pid]["scientific_actionability_tier"] == "TIER_3_EXPLORATORY_DISCOVERY"]
    t3_deep_str = ", ".join(f"`#{r['unified_rank']} {r['portfolio_id']}` `{r['gene_or_drug'].split()[0]}`" for r in t3_deep)
    roadmap_rows = [*t2_rm, *t3_deep]
    lines = [
        "",
        f"## 2. Monograph Translational Execution Roadmaps (`TIER_2` `#1–#{len(t2_rm)}` & `{len(t3_deep)}` `TIER_3` Deep-Dive Monographs)",
        "",
        f"Currently, **`0` programs occupy `TIER_1_ACTIONABLE_NOW`**. All `{len(t2_rm)}` `TIER_2_FOCUSED_GATE_FIRST` programs ({t2_rm_ids}) plus the `{len(t3_deep)}` `TIER_3` Deep-Dive Monographs ({t3_deep_str}, alongside deterministic `TIER_3` row `#{_rk('DN-05')} DN-05` `PRUNE2`) separate **measured** primary empirical evidence from **modeled-estimate** order-of-magnitude structural/thermodynamic/ODE assumptions (`COARSE_PRIOR_ONLY`), order all active tiers purely deterministically (`tier -> KEEP_CORE -> primary evidence basis -> open hurdles -> accession_id`, with zero editorial within-tier overrides), enforce `ICH M3(R2)` / `21 CFR 312.23(b)` sponsor-owned single-entity GLP intrathecal tox/PD before Stage 2 `21 CFR 300.50` genotype-stratified `2`-plex (`KCNQ2 + STMN2 #2`) vs `3`-plex (`+ UNC13A #2`) contribution testing across `rs12973192`/`rs12608932` genotypes, and enumerate atomic unsolved hurdles:",
        "",
        "| Row (`Evid`) | ID & Program | Origin | Decision (`State`) | Specific Modality & Lead `GRCh38` Interval | `TRL` & Experimental Gate | Model-Prior Dependency | Hurdles |",
        "| :---: | :--- | :---: | :--- | :--- | :--- | :--- | :---: |",
    ]
    for r in roadmap_rows:
        brk = bio_rk_map[r["portfolio_id"]]
        acc_id = r.get("accession_id") or legacy_to_accession(r["portfolio_id"])
        lines.append(
            f"| `#{r['unified_rank']}` (`#{brk}`) | **`{acc_id}`** ({r['gene_or_drug']}) | `{r['origin_phase']}` | **`{r['decision']}`** (`{r['epistemic_state']}`) | "
            f"`{r['primary_modality_specific']}` (Lead: `{r['lead_cis_interval_id']}` `{r['lead_offtarget_safety_status']}`) | "
            f"`{r['clinical_readiness_trl']}` · `{r['next_gate_experimental_class']}` | `{r['model_prior_dependency']}` | **`{r['unsolved_hurdle_count']}`** |"
        )

    lines.extend([
        "",
        f"### 2.1 Execution Highlights & Kill-Gates for `TIER_2` Leads (`#1–#{len(t2_rm)}`), `TIER_3` Splicing Case Studies (`#{_rk('DN-01')} DN-01`, `#{_rk('DN-04')} DN-04`, `#{_rk('DN-05')} DN-05`), and `TIER_4` Parked Case Study (`#{_rk('C019')} C019`)",
        "",
        f"1. **`#{_rk('S06')} S06` `SARM1` Non-Covalent `ARM–TIR` T-Lock (`{_tier('S06')}`, `{_dec('S06')}`, `{_trl_short('S06')}`, `{_hc('S06')}` hurdles):** "
        "Cryo-EM `PDB 9TZY` (`PMID:42156967`) and `122`-scaffold profiling (`PMID:42380237`; originating isoquinoline BEIs in `Bosanac et al. 2021` `PMID:33964142`) demonstrate that orthosteric `BEXi` adduct-`17` prodrugs (`LY3873862`: completed HV `NCT05492201` `N = 84`, ALS `NCT07883590` Phase 1 Not Yet Recruiting as of Dec 2026; `DSRM-3716`) bridge `3` `TIR` chains (`122/122` sub-`IC50` activation across `7` series with median `8.6-fold` [`IQR 5.1–9.7`] `IC50/C_act` concentration separation; stylized single-`Kd` 8-protomer MWC schematic `4.73x` peak at `L0 = 8` ALS, true `0.5x` baseline `IC50 = 17.0x`, `45.0x` at `L0 = 120` WT) at trough washout. Full-length autoinhibited `PDB 7ANW` (`2.68 Å`)/`7DJT` (`2.80 Å`) octamers resolve inter-protomer `ARM(A)–TIR(H)` polar/electrostatic interface contacts (`3.07–5.47 Å` vs `37.8–65.4 Å` intra-chain; `p.E252K` `Glu252–Gln585` `3.19–3.26 Å` heavy-atom/polar proximity; Class II `Cys311`-wall deformers `p.L223P`/`del226-232`/`p.R267W` near `Arg224`/`Glu264`; `0/12` single-gene `SARM1` `ClinVar` P/LP with `6` opposite-strand `3' SLC46A1` records), and clinical `SARM1` testing spans four clinical-stage small-molecule candidates across three sponsors as of Dec 2026: `LY3873862`, Nura Bio's reversible orthosteric `NB-4746` (`NCT07369076`) plus Phase 1 healthy-volunteer covalent allosteric `NB-9402` (`ACTRN12626000650392`, `WO2025090514A1`), and Sironax's undisclosed oral allosteric inhibitor **`SIR2501`** (`ACTRN12626000441314` open-label ALS `SIR2501-GLB-201`, `NCT07765446` US CIPN Phase 2 `n = 18`, `ANZCTR 387449` HV `N = 82` up to `600 mg`/`150 mg QD`, `ASCO 10.1200/JCO.2026.44.16_suppl.12148`, `SfN 2026 Session PSTR091/PSTR357` `15 Nov 2026` unreviewed congress poster; `WO2024125624A1`/`WO2024222835A1`/`WO2026086928A1`; distinct from Sironax's NAMPT activator `SIR4156`, `CTR20253552`), alongside preclinical covalent `Cys311` `EV-99` (`PMID:35994671`) and intramolecular `ASHA-624`. Crucially, mouse `Sarm1` deletion diverges across ALS models: attenuating motor axon/NMJ loss without improving rotarod latency in `TDP-43Q331K` (`White et al. 2019` `PMID:31661035`) and rescuing TBI-accelerated `SOD1G93A` (`PMID:39791335`), while failing to extend 20-week survival or rescue lumbar motor-neuron somata in uninjured `mSOD1G93A` despite lowering `Simoa` serum `NfL` and `GFAP` and protecting sciatic axons and spinal `VGluT2+` puncta (`Collins et al. 2022`, `PMID:35863521`). Because undisclosed `SIR2501` could be either a chronic thiol-reactive `Cys311` electrophile (`PDB 7DJT` class, `PMID:33944777`) or a reversible `ARM`/`ARM–TIR` lock, and healthy-volunteer circulating plasma `cADPR` (`ASCO #12148`) is estimated at `>90–95%` ecto-`CD38`/`BST1`-generated (modeled from murine `Cd38`/`Sarm1` KO `PMID:32087251`; `PMID:16750163`, capping `90%` selective `SARM1` blockade at `~5–10%` cell-free fluid drop so a `-50%` plasma drop implies `~45–50%` off-target `CD38` blockade) while CIPN DRGs lie outside the BBB, this synthesis prioritizes prospectively `Cys311Ala`-gated reversible non-covalent inter-protomer (intra-octamer) `ARM–TIR` T-locks (`PDB 7ANW` `Arg249–Glu686` latch vs intramolecular `ASHA-624`; spanning the **`1.0x` parallel microtubule-remodeling Bliss lower bound** [`10.64898/2026.11.07.764673`, preprint; `PMID:35767949`] to **`~2–7x` [`med ~3x`] `NMNAT2`-coupled MWC upper bound** [modeled estimate] in `SARM1` T-lock +/- `STMN2` SSO washout curves), excludes `<0.1%` (`~0.076%` in `gnomAD v4.1`, `PMID:34796871`/`PMID:34991663`, vs benign `P332Q` `AF = 0.986%`, `97` homozygotes) constitutive `ARM`-broken GoF carriers via sequencing (`35.95%` [`~30–40%`] Binomial hetero-octamer residual NADase ceiling at `100x Kd` under `d_lock = 6.5`, modeled estimate), and deploys enzymatic `CD38` counter-screening plus a prospective soma-synapse-aware PK/TE/PD hypothesis panel: unbound CSF $C_{\\text{trough},u} \\ge \\text{IC}_{80}$ ($K_{p,\\text{uu}} \\ge 0.30$), `MScanFit MUNE` / distal `CMAP` + bridged `CSF NPTX2` alongside neuron-derived EV (`L1CAM`/`ATP1A3+`) `cADPR:NAD+` (monitoring for `Collins 2022`'s blood `NfL`-vs-soma decoupling), and zero washout `CSF pNfH`/`NfL` spike.",
        f"2. **`#{_rk('S07')} S07` Low-Dose Aldesleukin (`{_tier('S07')}`, `{_dec('S07')}`, `{_trl_short('S07')}`, `{_hc('S07')}` hurdles; Highest Clinical Proximity in Portfolio):** "
        "MIROCALS (`NCT03039673`, `PMID:40354799`, `N = 220`, `90` deaths; primary unadjusted ITT `HR = 0.81, p = 0.33`; commercial rights licensed to `ILTOO Pharma` as `ILT-101` under `WO2021176044A1` & `WO2024121173A1`) SAP pre-specified covariate-adjusted Cox (`conditional adj HR = 0.32` at reference `pNfH = 0`, `95% CI 0.14–0.73`, `p = 0.0070`; continuous interaction `HR = 1.0003/pg/mL`, `p = 0.0011`; secondary `ALSFRS-R` slope interaction `F = 3.95, p = 0.048`; sustained Day-112 trough Treg expansion `p < 0.0001` & plasma `CCL2` `p < 0.05` vs Day-8/120 `p < 0.0001`, CSF `CCL2`/`pNfH` null) and `BioVendor ELISA` `CSF pNfH 750–3,700 pg/mL` stratum (`n = 154`, `57` deaths, `HR = 0.52`, `95% CI 0.30–0.89`, `p = 0.016`; `<750 pg/mL` LLOQ `n = 19` had `0` deaths; `<=3,700 pg/mL` cutpoint [described via the Lancet Supplementary Appendix p. 13/23 visual baseline split alongside `WO2024121173A1` iterative survival cutoff exploration] `n = 173/220` randomized [`78.6%` post-run-in LP; `173/304` = `56.9%` of all `304` screened] `HR = 0.57`, `p = 0.037` vs `>3,700 pg/mL` `n = 47` [`33/90` deaths] `HR = 1.37, p = 0.38`). Inside `MIROCALS` (`N = 220`), `Al Khleifat et al. 2026` (`PMID:42836993`, `PMC13642438`, *J Neurol* `273:643`) showed clinical `TRICALS` risk shares only `r² = 12.7%` (`r = 0.357`) of variance with `CSF pNfH` and contributes less interaction fit (`Δχ² = 4.76`, LRT `p = 0.029` / Wald `p = 0.025` vs `Δχ² = 14.24` for `pNfH x trt`; adding `pNfH` to `TRICALS` `Δχ² = 44.39`; combined model reference `HR = 0.28, p = 0.002`), while commercial `pNfH` immunoassays span `~1.8x–4.5x` inter-platform `pg/mL` offsets (`PMID:31251725`, `PMID:29054919`; where hypothetical unbridged `1.8x–4.5x` lower `CSF` cutoffs admit `74–99%` of `>3,700 pg/mL` patients and reduce `247`-death two-sided superiority power from `80%` to `~43–50%` at `HR_high = 1.00` or `~14–23%` at `HR_high = 1.37`, modeled estimate) and bottom-up tryptic CSF MS (`r = 0.278` across `n = 77` DIA / `n = 51` overlapping Emory TMT in `Trautwig 2025` `PMC12082929`) reflects KSP phosphorylation vs clinical immunoassays (`rho = 0.64–0.71` `PMID:38683209`; serum `NfL` > serum `pNfH` on `ALSFRS-R` slope `PMID:32385188`). Event-driven Phase 3 (`247` deaths at conservative unadjusted `HR = 0.70`, `80%` two-sided superiority power with critical `HR_crit = 0.779` vs `50%` probability of `HR_hat <= 0.70` at true `HR = 0.70`; `138` deaths at `HR = 0.62`, modeled estimate; `N ~ 724` over `36–42 mo` follow-up; zero confirmatory Phase 3 trials completed as of Nov 2026) mandates `CLSI EP09c` (`N >= 40`) Passing-Bablok bridging to `MIROCALS`'s `~79th BioVendor percentile` (noting enrolled `N = 137` Phase 2/3 `ALSTARS NCT07161999` stratifies `3` serum `NfL` tiers on `24`-wk `ALSFRS-R` with dual `rhIL-2 + CTLA4-Ig` and no single-agent `IL-2` arm) plus longitudinal `FOXP3` TSDR Treg demethylation and `CD56bright` NK / serum `sCD25` monitoring.",
        f"3. **`#{_rk('C006')} C006` `KCNQ2` Exon-5 Steric SSO (`{_tier('C006')}`, `{_dec('C006')}`, `{_trl_short('C006')}`, `{_hc('C006')}` hurdles; Clinically Uncrowded Splice-SSO Lead Alongside `#{_rk('C001')} C001` & `#{_rk('C002')} C002`):** "
        "Clinically uncrowded (`NCT = 0` for `KCNQ2` splice SSOs as of Nov 2026; preclinical patent estates in QurAlis `WO2023102548A1` [`SEQ IDs 758/759, 465, 460`] & Northwestern/UMass `WO2024206195A1` [`smKCNQ2`]) single-entity intrathecal `2'-O-MOE` mixed-`PO/PS` `5-MeC` exon-inclusion microwalk: screening across all 17 `Joseph et al. 2025` (`PMID:41174170`) smASOs alongside a 40-window Intron-4/5 scan keeps Windows `#1–#3` excluded while prioritizing Clean anchor **`Window #5 chr20:63442048-63442065(-)`** (`PASS_CLEAN_GE2MM`, `18 bp`, `Tm = 65.96 °C`, `hnRNP A1/A2 ISS`, CLIP-free, WT AlphaGenome neutral `-0.35%`, `0 bp` null-ASO overlap; pending cellular potency testing) and **`Window #4 chr20:63442120-63442137(-)`** (`CAUTION`, `18-nt` trim of active `Joseph ASO 13` [`-57.8%` skip], WT-neutral `-0.18%`), whereas `ASO 2` (`smKCNQ2`) fails on `65` `0-mm` pre-mRNA genes and `ASO 9` (`-90.1%`) hits a `-4.31%` WT ISE drop resolved by shifted `16-mer chr20:63442383-63442398(-)` (`-1.50%` WT neutral), counter-screened against spontaneous human iPSC-neuron `Ca2+`-oscillation, `TLR9`, and primary `DRG` neurotox, benchmarked against `QRL-101` (`PDB 7CR2 Trp236` + `KCNQ2-DeltaE5` ER retention; completed `NCT06714396` positive `SDTC` & `NCT07421778`), and paired with companion `C005` research stratification (`TMS SICI <= 5.5% RMT` [`PMID:42592079`] + preserved `CSF NPTX2`) plus `ICH M3(R2)` single-entity GLP IT tox and NHP cervical (`C3–C5`) / motor-cortex (`BA4` Betz, checking `<=3 mg` lumbar-to-BA4 rostral dilution) biodistribution before Stage 2 `21 CFR 300.50` **genotype-stratified co-delivery**, comparing `2`-plex (`KCNQ2 #5` + **`#2 C002` `STMN2 #2 chr8:79616829-79616846(+)`** [with Pass-Clean backup `Window #4 chr8:79616821-79616839(+)`]) vs `3`-plex (`+` **`#1 C001` `UNC13A #2 chr19:17642537-17642554(-)`** [with Pass-Clean backup `Window #4 chr19:17642553-17642571(-)`], where `Brown 2022` `MAJIQ` Intron-31 retention `dPSI = +0.3543, FDR = 1.82e-15` sets a modeled `46.1–55.6%` raw PSI [`~58.3–61.6%` WT-normalized] Intron-20-only mRNA ceiling under severe TDP-43 KD that still exceeds `Keuss et al. 2026` `PMID:43015463` `>30%` human synaptic rescue alongside `STMN2` & `KCNQ2` via distinct downstream machinery) across `rs12973192`/`rs12608932` genotypes, targeting a multiplex polyanion/DRG margin of `EC80 <= 3 mg/strand` (**`6 mg` `2`-plex to `9.0 mg` `3`-plex** `Q8W–Q12W`, calibrated to `QRL-201 ANQUR NCT05633459` `3 mg` `-46%` vs `10 mg` `~5%` Day-197 `CSF pNfH` dissociation while noting single-agent nusinersen `12–50 mg` `PMID:41634391` & tofersen `100 mg` `PMID:36129998` tolerate higher single-ASO IT masses and reclassifying unvalidated `24–48 mg` `3`-plex loads as a radiculotoxicity hazard).",
        f"4. **`#{_rk('DN-01')} DN-01` `ATG4B` (`{_tier('DN-01')}`), `#{_rk('DN-04')} DN-04` `CELF5` (`{_tier('DN-04')}` Deep-Dive Monograph), & `#{_rk('DN-05')} DN-05` `PRUNE2` (`TIER_3`):** "
        f"`ATG4B` promotes off-target-cleaner `#2 chr2:241668970-241668987(+)` (`CAUTION`, `sp1=0, pm1_50=0, pm2_25=2`, `0` constrained CNS flags, shifted `-10 bp` into the exonic `5'SS` core vs `Torres et al. 2024` `PMID:39305312` unconjugated `16-nt` `6-LNA/15-PS` mixmer `ASO 3J` `chr2:241668980-241668995(+)` [`sp1=10` (`CLN6`/`DOCK3`), `pm0_50=1`, `pm1_50=18`, `5` `pLI>=0.96` flags (`DOCK3`, `SNRNP200`, `PSMA5`, `KHDC4`, `SNU13`), unmeasured heuristic `6-LNA` `Tm ~ 80.1 °C` / `1-mm ~ 74.1 °C`, modeled estimate] and `#1 chr2:241668981-241668998(+)` `sp1=2, pm1_50=1, pm2_25=18`), pairing `Torres 2024` sporadic ALS spinal cord LC3ylation + HeLa RNAiMAX `ASO 3J` mRNA rescue (proposing naked IT `2'-MOE` dosing over separate systemic IV `25-nt` peptide-PMO `Pip8b2-ATG4B`, which caused transient Day-2 mouse urinary `KIM-1` elevation, pending empirical IT safety testing), `Spillman` `C9-FTD` homogenate DIA protein loss (`-0.4905, nominal p = 0.0227, FDR = 0.148, PMID:42789089`, indirect `C9-FTD` proxy while synaptosomal `ATG4B` is unchanged and paralogs `ATG4A/C/D` require graded `30%/60%/90%` TDP-43-CRISPRi checks), `PDB 2Z0D` `Val319` substrate-patch (`27` `LC3B` contacts) + `Q9Y4P1` `FEIL` LIR truncation, and `NYGC` cervical loss (`beta = {pan['ATG4B']['Spinal_Cord_Cervical']['adj_beta_tdp_vs_ctrl']}, p = {pan['ATG4B']['Spinal_Cord_Cervical']['adj_p_tdp_vs_ctrl']:.4f}`, neuronal-mass-residualized `tSTMN2` tail `{pan['ATG4B']['Spinal_Cord_Cervical']['mn_adj_neuronal_tail_pct']}%`, small `n=9` `ALS-SOD1/FUS adj_p = {pan['ATG4B']['Spinal_Cord_Cervical']['adj_p_tdp_vs_sod1fus']:.4f}` underpowered for equivalence). "
        f"`CELF5` (`Window #1 chr19:3278299-3278318(+)`, `CAUTION_1MM_OR_WOBBLE_NONCONSTRAINED`: `0` protein-coding `<=1-mm`/wobble/`25-bp` splice-proximal/`18-mer` hits [`boundary_dist_bp=0, pm2_25=0`], `1` non-constrained deep-intronic lncRNA `ENSG00000257060` `18-mer` match `697 bp` distant; inside `WO2023237638A1` `SEQ ID NOs: 451 & 463` with `0` wet-lab CELF5 rescue data as of Nov 2026; preceded by `Fratta 2018` `PMID:29764981`, `Seddighi 2024` `PMID:38277467`, `Newton 2026` `DOI:10.1186/s44477-025-00013-w`, & `Faura 2025` `DOI:10.1007/s00401-025-02901-7`, alongside null `Spillman` `MOESM1` row `6733` `Q8N6W0;Q8N6W0-2`) replicates across `Brown` conditional `108-bp` (`in-frame`, PTC codon `30/36` [`18 nt` `< 50–55 nt` EJC rule `PMID:9671053` upstream of `CE–Exon 6`, so 3-exon minigenes score splice `%PSI` but evade EJC-NMD!] after Exon-5 `Pro201` inside `RRM2` [`AF-Q8N6W0-F1` / `CELF1` homolog `PDB 3NMR` `PMID:20947024`: severing `5` `beta4–beta1` H-bonds & `6/17` projected `UGUU` contacts], `98-bp` upstream micro-intron) `LeafCutter clu_25763_+` CE (`FDR = 2.83e-22`), Australian ID-MND `Bye 2025` `N=77` sALS patient iPSC-MN cluster `clu_25763_+` (`padj = 0.00904`, `PMID:41286450`, raw BAMs on controlled-access EGA; junction-level RT-PCR required), `Pineda BA4_Exc` (`-0.7684, nominal p = 0.0133, FDR = 0.136`), and `NYGC` cervical cord (`RIN+GC beta = {ny_c['adj_beta_tdp_vs_ctrl']}, p = {ny_c['adj_p_tdp_vs_ctrl']:.4f}`; `ALS-Ox beta = {ny_c['oneill_motor_subtypes']['ALS-Ox']['adj_beta_vs_ctrl']}, p = {ny_c['oneill_motor_subtypes']['ALS-Ox']['adj_p_vs_ctrl']:.4f}`, vs reactive-glia-masked bulk lumbar `{ny_l['adj_beta_tdp_vs_ctrl']:+.4f}, p = {ny_l['adj_p_tdp_vs_ctrl']:.4f}` & motor cortex `{ny_m['adj_beta_tdp_vs_ctrl']:+.4f}, p = {ny_m['adj_p_tdp_vs_ctrl']:.4f}`, and small `n=9` `ALS-SOD1/FUS` `adj_p = {ny_c['adj_p_tdp_vs_sod1fus']:.4f}` underpowered for equivalence), exhibiting the **sharpest neuronal-mass-residualized `mn_neur_z` `tSTMN2` coupling in the `9`-gene panel** (`{ny_c['within_tdp_mn_adj_pct_more_neg_noncryptic_neuronal']}%` cervical `p = {ny_c['within_tdp_mn_adj_log2_tSTMN2_p']:.2e}`; `{ny_l['within_tdp_mn_adj_pct_more_neg_noncryptic_neuronal']}%` lumbar `p = {ny_l['within_tdp_mn_adj_log2_tSTMN2_p']:.2e}`), strong CNS restriction (`GTEx v8 Cerebellum = {gl['max_cns_gtex_tpm']:.2f}`, `BA9 = {gl['gtex_cns_ba9_tpm']:.2f}`, `Cervical = {gl['gtex_cns_spinal_cervical_tpm']:.2f}` vs max non-CNS `Testis = {gl['max_non_cns_gtex_tpm']:.2f} TPM`, `{gl['cns_enrichment_ratio_ba9_vs_max_non_cns']}x` `BA9` enrichment), `DepMap` non-essentiality (`Chronos = {gl['depmap_median_chronos']}`), and `gnomAD v4.1 MANE pLI = 1.00` / `LOEUF = {gl['gnomad_v41_loeuf']}` (`Open Targets / legacy gene constraint LOEUF = 0.216`). `Brown 2022` `MOESM11` local LSVs (`3278316-3281199` `107-nt` exit row `dPSI = +0.3471, KD PSI = 0.367`; upstream `3225618-3244124` `novel_acceptor` `dPSI = +0.1218, KD PSI = 0.149`; donor vs acceptor canonical `0.546` vs `0.633`), `Ribo-seq = 38.6%` residual translation (`RNA-seq = 54.1%`), and `Zeng et al. 2025` (`PMID:40672339`, `PMC12265704`) NMD-inhibition proof (`24.8% -> 44.6%`, `FDR = 0.0235`) motivate **endogenous multi-exon Exon 1–Exon 7+ Oxford Nanopore / Iso-Seq phasing** to quantify whole-molecule rescue while verifying `<1–2% LOQ` canonical Exon-5 (`chr19:3278031-3278110(+)`) skipping AND `<=WT` baseline (`~2.8%` vs `18.2%` TDP-43 KD) **`98-bp` upstream micro-intron retention (`98 mod 3 = 2` frameshift)**. "
        f"Alongside `TIER_3` cis-target `#{_rk('DN-04')} DN-04` `CELF5`, **`#{_rk('DN-05')} DN-05` `PRUNE2`** (`Zhang 2026` `55-um` multicellular Visium Seurat MAST spot-level DE across `N=18` donors `-1.2260, BH = 0.01885`, `Kozareva 2025` `Table S15` cell-level reanalysis of `Guise et al. 2024` `PMID:38183652` staged single-LCM ALS spinal MNs `non -2.37, mod -3.65, padj = 1.81e-6` across `3` ALS donors [`75` cells] vs `2` CTL donors [`25` cells], + `Spillman` synaptosome `-0.4943, p = 0.00681, BH-FDR = 0.2121`) sits in the `3`-hurdle `TIER_3` discovery band, co-embedding `PRUNE2` Exon 11–12 (`chr9:76644739-76644909(-)` / `chr9:76638186-76638288(-)`) Nanopore RT-PCR directly into the **`ChAT + nuclear TDP-43 + duplex BaseScope` ISH gate across early pre-inclusion (partially nuclear-TDP-43-depleted) cervical (`C3–C8`) lamina IX alpha-MNs** (`<18–24 mo` short-duration sALS vs `SOD1/FUS`-ALS negative-TDP controls, bypassing `69.7%/70.4%` end-stage cord attrition and glial shifts on `PFKP` `+{pan['PFKP']['Spinal_Cord_Cervical']['adj_beta_tdp_vs_ctrl']}` [`>10%` control CNS poison-exon FPR `PMID:41332610`, preprint] / `DLGAP1` lumbar `+{pan['DLGAP1']['Spinal_Cord_Lumbar']['adj_beta_tdp_vs_ctrl']}`).",
        f"5. **`#{_rk('C019')} C019` Baricitinib / Selective `JAK1 JH1` (`{_tier('C019')}`, `{_dec('C019')}`, `{_trl_short('C019')}`, `{_hc('C019')}` hurdles; Arm A Oral Baricitinib 2–4 mg QD Excluded, Arm B Brain-Penetrant `JAK1`/`TYK2` Parked):** "
        "Evaluated as two distinct arms: **(1) Arm A (Oral Baricitinib `2–4 mg QD`, `CHEMBL2105759`) is excluded as `FALSIFIED_PK_SAFETY`**: `NADALS` (`NCT05189106`) `4 mg QD` achieved only `3.804 nM` 2h ALS CSF (`15.03%` unbound `IL-6` / `16.32%` `IL-2` / `7.27–10.62%` primary `IFN-alpha` `pSTAT1` / `1.13–2.72%` cellular `dsRNA-IFN` vs peripheral `89.99% Cmax` / `77.01% Cavg` / `53.76% Cmin` `TPO-JAK2` thrombopoietic occupancy under FDA Boxed Warning for thrombosis/MACE; `1 PE SAE` + `1 Hypersensitivity SAE` + `1 DVT AE`, `4/9` non-completion; flat `CSF NfL -0.35%` & `CCL2 -4.95%`; endothelial `CSF CXCL10` drop while `Dellar 2025` UK ALS CSF DIA `CXCL10` is null plate-adj `p = 0.643` [unadj `p = 0.595`] & `Ruf 2026` neuronal ISGs are null); **(2) Arm B (brain-penetrant `JAK2`-sparing selective `JAK1` vs dual `TYK2/JAK1`, e.g., `BHV-8000` PD-only `NCT06976268`, `0` ALS trials as of Nov 2026) stays `KEEP_EXPLORATORY_UNPROVEN` (`TIER_4_PARKED`)** across "
        f"`{_hc('C019')}` hurdles: human iPSC-MN + microglia `TBK1 -> IFN-beta -> IFNAR -> PSMB8` monomeric `TDP-43` clearance safety (`Sakai et al. 2026` `PMID:42834122`; lumbar ventral horn `IRF1 +1.144 p = 0.00250` & `PSMB8 +0.625 p = 0.00322`; germline `TBK1` LoF exclusion `PMID:25700176`/`PMID:25803835`), unbound CSF `Kp,uu` & parenchymal PD proof, and `CHIT1`-abundance-adjusted (`rs3831317`-robust) European/US chitinase-axis CSF glial stratification (`Emory` OOF `AUC = 0.8188`, `MGH`-recalibrated LOO `0.8801`, `Dellar 2025` UK DIA replicated) beyond null `CXCL10`.",
        "",
        f"## 3. Complete `{len(port_rows)}`-Hypothesis Unified Portfolio Ledger (`Ranks #1–#{len(port_rows)}`)",
        "",
        "| Act (`Bio`) | ID | Origin (`Subcohort`) | Track | Gene / Drug | Decision (`Epistemic State`) | Scientific Tier | `TRL` | Hurdles | Lead `GRCh38` Interval (`Safety`) |",
        "| :---: | :--- | :--- | :---: | :--- | :--- | :--- | :--- | :---: | :--- |",
    ])
    for r in port_rows:
        pid = r["portfolio_id"]
        acc_id = r.get("accession_id") or legacy_to_accession(pid)
        brk = bio_rk_map[pid]
        link = (
            f"[{acc_id}](candidates/{pid}.md)"
            if r["origin_phase"] == "CURATED_CLINICAL_33"
            else (
                f"[{acc_id}](../registries/living_evidence_candidates.csv)"
                if r["origin_phase"] == "LIVING_EVIDENCE_INTAKE"
                else f"[{acc_id}](phase3/PHASE3B_DENOVO_UNBIASED_DISCOVERY.md)"
            )
        )
        iv_disp = f"`{r['lead_cis_interval_id']}` (`{r['lead_offtarget_safety_status']}`)" if r["lead_cis_interval_id"] != "NONE" else "`NONE`"
        lines.append(
            f"| `#{r['unified_rank']}` (`#{brk}`) | **{link}** | `{r['origin_phase']}` (`{r['origin_subcohort']}`) | `{r['track']}` | "
            f"{r['gene_or_drug']} | **`{r['decision']}`** (`{r['epistemic_state']}`) | `{r['scientific_actionability_tier']}` | "
            f"`{r['clinical_readiness_trl']}` | `{r['unsolved_hurdle_count']}` | {iv_disp} |"
        )

    lines.extend([
        "",
        "## 4. Subunit & Pathway Gene Dissection Ledger (`18` Subunits Across `EALS-014`, `EALS-015`, `EALS-023`, `EALS-017`, `EALS-018`)",
        "",
        "*Scope Note:* Multi-subunit complexes, genetic loci, and biofluid panels (`EALS-014 CHMP7/CHMP2B`, `EALS-015 chr14q12 SCFD1/G2E3`, `EALS-023 YKT6` + `5` cis-Golgi SNARE selectivity comparators, `EALS-017` `4`-protein CSF panel, and `EALS-018` `C1QA/B/C` + `C4B` RCCX comparator; systemic `C3` / pegcetacoplan is evaluated independently as `EALS-024`) are evaluated at the individual gene level below.",
        "",
        "| Sub-Node | Parent | Gene | Molecular Role | Human Constraint & Essentiality (`gnomAD v4` / `DepMap`) | Single-Gene Verdict |",
        "| :--- | :---: | :--- | :--- | :--- | :--- |",
    ])
    for s in sub_rows:
        v_short = s["subnode_verdict"].split(":")[0].strip()
        gn_clean = sanitize_active_csv_prose(s["gnomad_essentiality_check"])
        gn_short = gn_clean.split(";")[0] + "; " + (gn_clean.split(";")[1].strip() if ";" in gn_clean else "")
        if gn_short.count("(") > gn_short.count(")"):
            gn_short += ")" * (gn_short.count("(") - gn_short.count(")"))
        lines.append(f"| `{legacy_to_accession(s['subnode_id'])}` | `{legacy_to_accession(s['parent_carbon_id'])}` | **`{s['gene_symbol']}`** | {s['molecular_role']} | {gn_short} | **`{v_short}`** |")

    lines.extend([
        "",
        f"## 5. Unified Coordinate-Only `GRCh38` Cis-Regulatory Ledger (`{len(cis_rows)}` Search Windows, `0` Chemically Modified Synthesis-Ready ASO Sequences)",
        "",
        f"*Off-Target Column & Search-Window Anchor Key:* All `{len(cis_rows)}` `GRCh38` coordinates define sequence-clean **Coordinate-Only Cis-Regulatory Search Windows** (`0` chemically modified synthesis-ready ASO sequences; biosecurity guardrail) requiring empirical `1-nt` cellular microwalks and human iPSC-neuron spontaneous `Ca2+`-oscillation, `TLR9`, and primary `DRG` counter-screens (`GENCODE v46` reference alignment cleanliness does not exclude sequence-specific phosphorothioate protein-binding toxicity, and `AlphaGenome AVI` scores DNA-variant conservation/splicing impact rather than steric `2'-MOE` potency; on `DN-08 ELK1`, full intronic pre-mRNA `RNase-H` gapmer scanning excluded both `#1 chrX:47631681-47631698(-)` (`CTNNB1`/`GTF3C1`/`XPO4` `WARN`) and `#2` (`ERBB4`/`KCND3`/`DAB1` `WARN`), so the `19-nt` steric distal-PAS/DSE window `#3 chrX:47631600-47631618(-)` (`PASS_CLEAN_GE2MM`, `Tm = 65.29 °C`, `0` constrained CNS flags) advances alongside cytoplasmic `3'Ext` siRNA with mandatory `3'-RACE` and Exon 1–6 counter-screens in hemizygous `Xp11.23` `XY` motor neurons). `sp0/sp1/wob` = spliced exonic `0-mm` / `1-mm` / `G:U`-wobble-only protein-coding genes (`GENCODE v46`). `pm0/1_50/wob/2_25/blg/s18` = nascent pre-mRNA `0-mm` sense / `1-mm <=50 bp` splice / wobble-only `<=50 bp` splice / `2-mm <=25 bp` splice / `1-nt` bulge steric / `18-bp` sub-core steric protein-coding genes (`GGGenome hg38`). Under the harmonized 6-tier criterion across all `{len(cis_rows)}` intervals, `PASS_CLEAN_GE2MM` requires `0` hits across `sp0`, `sp1`, `wob`, `pm0`, `pm1_50`, `wob_50`, `pm2_25`, `blg`, and `s18` plus `0` constrained neuronal (`pLI >= 0.9`) flags (`UNC13A #2` `pm2_25=4` and `STMN2 #2` `pm2_25=2` have `0` `<=1-mm`/wobble/bulge/sub18 hits and carry `CAUTION_1MM_OR_WOBBLE_NONCONSTRAINED`; `G2E3 #1` saturated `GGGenome max_mm=1` and records `pm2_25=NA`).",
        "",
        "| `#` | ID (`Gene #Rk`) | Lead? | `1`-Based `GRCh38` Interval | Len | Mode | `Tm_phys` (°C) | `max_AVI` | `sp0/sp1/wob` | `pm0/1_50/wob/2_25/blg/s18` | Constrained CNS Flags | Off-Target Safety Status | Atlas |",
        "| :---: | :--- | :---: | :--- | :--- | :--- | :--- | :--- | :---: | :---: | :--- | :--- | :---: |",
    ])
    for c in cis_rows:
        lead_tag = "**YES**" if c["is_promoted_lead"] == "True" else "No"
        fl = c["flagged_constrained_neuronal_hits"]
        if len(fl) <= 68:
            fl_short = fl
        else:
            fl_core = fl[:65]
            fl_short = fl_core + (")" * max(0, fl_core.count("(") - fl_core.count(")"))) + "..."
        a_link = f"[Atlas]({atlas_url(c['chrom'], c['grch38_start'], c['grch38_end'])})"
        sc_acc = c.get("subnode_accession_id") or legacy_to_accession(c["subnode_or_cand_id"])
        lines.append(
            f"| `{c['unified_interval_order']}` | `{sc_acc}` (`{c['gene_symbol']}` #{c['rank_within_gene']}) | {lead_tag} | "
            f"`{c['interval_id']}` | `{c['length_bp']}` | `{c['cis_mechanism_or_mode']}` | `{c['tm_phys_pops_c']}` | `{c['max_avi_phred']}` | "
            f"`{c['spliced_0mm_genes']}/{c['spliced_1mm_genes']}/{c['spliced_wobble_only_pc_genes']}` | "
            f"`{c['premRNA_0mm_sense_genes']}/{c['premRNA_1mm_splice50bp_genes']}/{c['premRNA_wobble_only_splice50bp_pc_genes']}/{c['premRNA_2mm_splice25bp_pc_genes']}/{c['bulge_1nt_steric_pc_genes']}/{c['sub18_core_steric_pc_genes']}` | "
            f"`{fl_short}` | **`{c['offtarget_safety_status']}`** | {a_link} |"
        )
    return [translate_legacy_tokens_in_prose(ln) for ln in lines]
