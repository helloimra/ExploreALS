"""Gate tests for scripts/check_work_outputs.py using fresh, phase-explicit synthetic repos."""

from __future__ import annotations

import copy
import json
import os
import tempfile
import unittest
from pathlib import Path
from typing import Any

from tests._bootstrap import ensure_paths

ensure_paths()

import check_work_outputs as cwo  # noqa: E402
from carbon_als.io_guards import (  # noqa: E402
    build_adversarial_ledger,
    build_calibration_gate,
    build_study_design_context,
    write_work_json,
)


def make_clean_work_repo(
    tmp_dir: Path,
    *,
    phase: str,
    output_name: str = "wave1_demo.json",
    script_name: str | None = "01_demo.py",
    script_src: str = "def main():\n    return True\n",
    payload_overrides: dict[str, Any] | None = None,
    lock_pmids: dict[str, Any] | None = None,
    lock_dois: dict[str, Any] | None = None,
    lock_ncts: dict[str, Any] | None = None,
    include_portfolio_csv: bool = False,
    staging_files: dict[str, str] | None = None,
    sibling_outputs: dict[str, dict[str, Any]] | None = None,
) -> tuple[Path, Path, Path | None, dict[str, Any]]:
    """Build a fresh, clean synthetic workspace passing audit_work_outputs(root, scope='active')."""
    root = tmp_dir
    (root / "schemas").mkdir(parents=True, exist_ok=True)
    pmids = {
        "34873335": {
            "title": "Common and rare variant association analyses in amyotrophic lateral sclerosis.",
            "first_author": "van Rheenen W",
            "journal": "Nat Genet",
            "pubdate": "2021 Dec",
            "year": 2021,
            "doi": "10.1038/s41588-021-00973-1",
        }
    }
    if lock_pmids:
        pmids.update(lock_pmids)
    lock_obj = {"pmids": pmids, "dois": dict(lock_dois or {}), "ncts": dict(lock_ncts or {})}
    (root / "schemas" / "verified_citations_lock.json").write_text(json.dumps(lock_obj), encoding="utf-8")

    if include_portfolio_csv:
        (root / "registries").mkdir(parents=True, exist_ok=True)
        (root / "registries" / "phase4_unified_portfolio.csv").write_text(
            "accession_id,portfolio_id,gene_or_drug\n"
            "EALS-007,C007,IL1RL1 / sST2 Decoy Suppression\n"
            "EALS-012,C012,Perampanel\n",
            encoding="utf-8",
        )

    if staging_files:
        for rel_p, body in staging_files.items():
            fp = root / "data" / rel_p
            fp.parent.mkdir(parents=True, exist_ok=True)
            fp.write_text(body, encoding="utf-8")

    scr_fp: Path | None = None
    if script_name is not None:
        scr_fp = root / "work" / phase / "scripts" / script_name
        scr_fp.parent.mkdir(parents=True, exist_ok=True)
        scr_fp.write_text(script_src, encoding="utf-8")

    out_dir = root / "work" / phase / "outputs"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_fp = out_dir / output_name

    payload: dict[str, Any] = {
        "_meta": {
            "script": script_name or "demo.py",
            "generated_utc": "2026-12-08T00:00:00Z",
            "controls_passed": True,
            "controls_summary": {"synthetic_self_test": True},
            "strict_rfc8259": True,
            "has_adversarial_ledger": True,
        },
        "controls_passed": True,
        "study_design_context": build_study_design_context(
            source_coverage="SYNTH",
            cohort_arm_reconciliation={"n": 20},
            preanalytical_and_demographic_asymmetries=["Balanced synthetic arms"],
            published_benchmark_target="Synthetic benchmark",
        ),
        "calibration_gate": build_calibration_gate(
            synthetic_self_test_passed=True,
            synthetic_self_test_summary={"passed": True},
            published_benchmark_passed=True,
            published_benchmark_summary={"ok": True},
        ),
        "status_digest": {
            "n_genes": 2,
            "n_citations": 1,
            "summary": "Clean biological digest citing van Rheenen PMID:34873335.",
        },
        "sanity_checks": {"ok": True},
        "citations_verified": {
            "vanrheenen2021": {
                "pmid": "34873335",
                "doi": "10.1038/s41588-021-00973-1",
                "title": pmids["34873335"]["title"],
                "first_author": "van Rheenen W",
                "journal": "Nat Genet",
                "pubdate": "2021 Dec",
                "year": 2021,
            }
        },
        "contradictions_and_exclusions": build_adversarial_ledger(
            adjusted_nulls=["Synthetic null arm"],
            opposite_or_companion_arms=["Synthetic companion arm"],
            unmeasured_denominators=["Synthetic unmeasured stratum"],
            status_downgrades=["Synthetic hold"],
        ),
    }
    if payload_overrides:
        payload.update(payload_overrides)

    out_fp.write_text(json.dumps(payload), encoding="utf-8")

    if sibling_outputs:
        for sib_name, sib_over in sibling_outputs.items():
            sib_doc = copy.deepcopy(payload)
            sib_doc.update(sib_over)
            (out_dir / sib_name).write_text(json.dumps(sib_doc), encoding="utf-8")

    return root, out_fp, scr_fp, payload


class TestCoreAndPhase5to8Gates(unittest.TestCase):
    def test_core_rfc8259_biosecurity_mtime_posctrl_swallowed_error_and_controls(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tr = Path(td)
            (tr / "src" / "carbon_als").mkdir(parents=True)
            (tr / "work" / "phase5_pack_c_expansion" / "scripts").mkdir(parents=True)
            (tr / "work" / "phase5_pack_c_expansion" / "outputs").mkdir(parents=True)
            dep_py = tr / "src" / "carbon_als" / "dummy_mod.py"
            dep_py.write_text("X = 1\n", encoding="utf-8")
            scr_py = tr / "work" / "phase5_pack_c_expansion" / "scripts" / "99_demo.py"
            scr_py.write_text("from carbon_als.dummy_mod import X\nOUT_FP = 'v15_followup_demo.json'\n", encoding="utf-8")
            out_fp = tr / "work" / "phase5_pack_c_expansion" / "outputs" / "v15_followup_demo.json"
            out_fp.write_text(
                json.dumps(
                    {
                        "summary_table": [{"role": "CANON_5SS_POSCTRL", "polarity_mn": "DISRUPTS_EXISTING_OR_CANONICAL_SPLICING", "mn_canon_pct": -95.0}],
                        "intervals": [{"interval_id": "chr1:1-20(+)", "on_target_0mm_self_hits": 1, "premRNA_0mm": 0, "offtarget_safety_status": "PASS_CLEAN_GE2MM"}],
                    }
                ),
                encoding="utf-8",
            )
            os.utime(dep_py, (1000, 1000))
            os.utime(scr_py, (1000, 1000))
            os.utime(out_fp, (2000, 2000))
            ok_rep = cwo.audit_work_outputs(tr, scope="active", strict_mtime=True)
            self.assertTrue(ok_rep["passed"], ok_rep)

            # Closed historical phase (phase5) suppresses noisy historical mtime staleness by default,
            # while --include-frozen-mtime still reports it and active phases (phase19+) always enforce strict_mtime.
            os.utime(dep_py, (3000, 3000))
            frozen_rep = cwo.audit_work_outputs(tr, scope="active", strict_mtime=True)
            self.assertTrue(frozen_rep["passed"], frozen_rep)
            self.assertEqual(frozen_rep["stale"], [])
            inc_rep = cwo.audit_work_outputs(tr, scope="active", strict_mtime=True, include_frozen_mtime=True)
            self.assertTrue(any("STALE_OUTPUT" in e for e in inc_rep["errors"]), inc_rep["errors"])

            (tr / "work" / "phase19_active_demo" / "scripts").mkdir(parents=True)
            (tr / "work" / "phase19_active_demo" / "outputs").mkdir(parents=True)
            p19_scr = tr / "work" / "phase19_active_demo" / "scripts" / "01_active.py"
            p19_scr.write_text("from carbon_als.dummy_mod import X\nOUT_FP = 'p19_active.json'\n", encoding="utf-8")
            p19_out = tr / "work" / "phase19_active_demo" / "outputs" / "p19_active.json"
            p19_out.write_text(json.dumps({"ok": True}), encoding="utf-8")
            os.utime(p19_scr, (1000, 1000))
            os.utime(p19_out, (2000, 2000))
            st_rep = cwo.audit_work_outputs(tr, scope="active", strict_mtime=True)
            self.assertTrue(any("STALE_OUTPUT" in e and "p19_active.json" in e for e in st_rep["errors"]), st_rep["errors"])
            os.utime(dep_py, (1000, 1000))

            # Non-RFC8259 NaN
            out_fp.write_text('{"x": NaN}', encoding="utf-8")
            self.assertTrue(any("INVALID_RFC8259_JSON" in e for e in cwo.audit_work_outputs(tr, scope="active")["errors"]))

            # Biosecurity leak (>=15-nt assembled dynamically)
            out_fp.write_text(json.dumps({"leak": "ACGT" * 4}), encoding="utf-8")
            self.assertTrue(any("BIOSECURITY_HIT" in e for e in cwo.audit_work_outputs(tr, scope="active")["errors"]))

            # Misclassified POSCTRL & masked 0mm off-target
            out_fp.write_text(
                json.dumps(
                    {
                        "summary_table": [{"role": "CANON_5SS_POSCTRL", "polarity_mn": "GAINS_CRYPTIC_SPLICE_SITE_OR_JUNCTION", "mn_canon_pct": None}],
                        "intervals": [{"interval_id": "chr1:1-20(-)", "on_target_0mm_self_hits": 0, "premRNA_0mm": 1, "offtarget_safety_status": "CAUTION"}],
                    }
                ),
                encoding="utf-8",
            )
            self.assertGreaterEqual(len(cwo.audit_work_outputs(tr, scope="active")["errors"]), 4)

            # Swallowed error key + BH-FDR < p
            out_fp.write_text(
                json.dumps({"stratum_a": {"error": "Stratum not found"}, "stats": {"G1": {"covariate_adjusted_nominal_p": 0.051, "q_bh_ws3": 0.049}}}),
                encoding="utf-8",
            )
            rec_errs = cwo.audit_work_outputs(tr, scope="active")["errors"]
            self.assertTrue(any("SWALLOWED_ERROR_KEY" in e for e in rec_errs) and any("BH_FDR_LESS_THAN_P" in e for e in rec_errs))

            # controls_passed=False
            write_work_json(out_fp, {"ok": 1}, script="99_demo.py", controls_passed=False)
            self.assertTrue(any("CONTROLS_FAILED" in e for e in cwo.audit_work_outputs(tr, scope="active")["errors"]))

    def test_phase6_wave2_wave4_ast_and_structural_gates(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root, out_fp, scr_fp, payload = make_clean_work_repo(
                Path(td),
                phase="phase6_post_v20",
                output_name="cp6_demo.json",
                script_name="06_demo.py",
                script_src="def f(df):\n    row0 = df.iloc[0]\n    return df[['A', 'B']]\n",
            )
            self.assertTrue(cwo.audit_work_outputs(root, scope="active")["passed"])
            assert scr_fp is not None
            scr_fp.write_text(
                "import pandas as pd\ndef f(df):\n    a = pd.read_csv('x.tsv', usecols=[1, 2])\n"
                "    b = df.iloc[:, 1:4]\n    controls = {'hard': True}\n    try:\n        return a, b, controls\n    except Exception:\n        pass\n",
                encoding="utf-8",
            )
            bad = copy.deepcopy(payload)
            bad["q8_rows"] = [{"interval_id": "chr1:1-18(+)", "offtarget_status_v060": "PASS", "gggenome_max_mm_queried": 0, "premRNA_1mm_sense_genes": 0}]
            bad["sanity_checks"] = {"loo": {"lrt_p": 0.0}, "apms": {"pd_log2_ratio": 99.0}}
            bad["status_digest"]["note"] = "Rule 8 check passed"
            bad["citations_verified"] = {"paper1": {"title": "Missing ID"}}
            del bad["contradictions_and_exclusions"]
            out_fp.write_text(json.dumps(bad), encoding="utf-8")
            errs = cwo.audit_work_outputs(root, scope="active")["errors"]
            for tag in (
                "POSITIONAL_USECOLS_INT",
                "POSITIONAL_ILOC_COL_INDEX",
                "SILENT_EXCEPT_PASS",
                "HARDCODED_TRUE_CONTROL",
                "INTERVAL_MISSING_BIOPHYSICS",
                "CENSORED_1MM_ZERO_LEAK",
                "MISSING_ADVERSARIAL_LEDGER",
                "ROUNDED_P_ZERO_UNDERFLOW",
                "NUMERIC_SENTINEL_LEAK",
                "MISSING_VERIFIED_CITATIONS",
                "DIGEST_WORKFLOW_JARGON",
            ):
                self.assertTrue(any(tag in e for e in errs), f"Missing {tag} in {errs}")

    def test_phase7_and_phase8_hygiene_vif_zero_var_citation_and_epistemic_gates(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root, out_fp, scr_fp, payload = make_clean_work_repo(Path(td), phase="phase8_post_v22", output_name="cp4_demo.json", script_name="04_demo.py")
            self.assertTrue(cwo.audit_work_outputs(root, scope="active")["passed"])
            assert scr_fp is not None
            scr_fp.write_text("def f(w):\n    w(controls_summary={'ok': True})\n", encoding="utf-8")
            bad = copy.deepcopy(payload)
            bad["contradictions_and_exclusions"] = {"bespoke_key": ["bad"]}
            bad["citations_verified"] = {"c1": {"title": "Wrong &lt;i&gt;title&lt;/i&gt;", "pmid": "34873335", "journal": None}}
            bad["leaked_html"] = "Role of <i>SOD1</i> &lt;i&gt;SLCO1A2&lt;/i&gt; DDR \\<1 p==0.9203"
            bad["bad_ols"] = {"status": "OK", "max_vif": 5.42, "beta": -1.2, "p_value": 0.04}
            bad["bad_welch"] = {"diff_mean": 2.5, "p_welch": 1.0}
            bad["bad_repr"] = "{'publisher': 'medRxiv'}"
            bad["bad_times"] = "<2.0 \u2a09 10-16"
            bad["bad_stray_cit"] = "Unlocked PMID:40349717 and NCT98765432"
            bad["panel_8rows"] = [{"gene": f"G{i}", "dead_col": None, "val": float(i)} for i in range(8)]
            bad["status_digest"]["epistemic_decision"] = "KEEP_EXPLORATORY_UNPROVEN"
            bad["status_digest"]["verdict"] = "MONOTHERAPY_CONTRAINDICATED_TEST"
            bad["guise_bad"] = {"G1": {"stages": {"S": {"neg_log10_p": 0.0, "p_value": 1.0}}}, "G2": {"stages": {"S": {"neg_log10_p": 0.0, "p_value": 1.0}}}}
            out_fp.write_text(json.dumps(bad), encoding="utf-8")
            errs = cwo.audit_work_outputs(root, scope="active")["errors"]
            for tag in (
                "HARDCODED_TRUE_CONTROL",
                "NON_CANONICAL_ADVERSARIAL_LEDGER",
                "CITATION_TITLE_LOCK_MISMATCH",
                "CITATION_HTML_ENTITY_LEAK",
                "CITATION_MISSING_JOURNAL",
                "HTML_ENTITY_LEAK",
                "RAW_HTML_TAG_LEAK",
                "ESCAPED_CTGOV_MARKDOWN_LEAK",
                "DOUBLE_EQUALS_FORMAT_LEAK",
                "VIF_GE_5_UNBLOCKED",
                "SEPARATED_ZERO_VAR_PWELCH_ONE",
                "RAW_PYTHON_REPR_LEAK",
                "ALL_NULL_EMITTED_COLUMN",
                "UNLOCKED_CITATION_IN_JSON",
                "UNPROVEN_CONTRADICTS_FALSIFIED_VERDICT",
                "CENSORED_ZERO_NEG_LOG10_P_AS_RAW_P",
            ):
                self.assertTrue(any(tag in e for e in errs), f"Missing {tag} in {errs}")


class TestPhase9to15DurableGates(unittest.TestCase):
    def test_phase9_and_phase10_scientific_and_xml_gates(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root, out_fp, _, payload = make_clean_work_repo(
                Path(td),
                phase="phase10_v25",
                output_name="cp3a_demo.json",
                lock_pmids={"28388050": {"title": "Retracted", "journal": "J", "retracted": True, "retraction_notice_pmid": "30717590"}},
            )
            self.assertTrue(cwo.audit_work_outputs(root, scope="active")["passed"])
            bad = copy.deepcopy(payload)
            bad["calibration_gate"]["published_benchmark_summary"]["synthetic_self_test"] = True
            bad["bad_rank"] = "Linked to EALS-030 (SARM1 #4)"
            bad["bad_retracted"] = "Based on PMID:28388050"
            bad["foo_primary_xml"] = {"citation": "Unopened XML"}
            bad["nbsp_tbl"] = {"Triton\u00a0X": "val\u00a0x"}
            bad["bad_conc"] = {"ponpc_degs_spearman_p": 0.086, "ponpc_degs_same_sign_pct": 29.1, "concordance_gate_passed": True}
            bad["bad_med"] = {"non_basic_pka_warning": "NON_BASIC_MOLECULE_PKA_BASE_MISMATCH"}
            bad["bad_none_prose"] = "Trial p=None and BA9=None"
            bad["status_digest"]["n_program_label_mismatches"] = 1
            bad["status_digest"]["summary"] = "CP-2 Wave 2 v2 remediation Gate-0 Gate C2"
            bad["sanity_checks"]["pmids_with_errata"] = {"34873335": ["99999999"]}
            bad["contradictions_and_exclusions"]["adjusted_nulls"] = []
            bad["contradictions_and_exclusions"]["opposite_or_companion_arms"] = []
            bad["panel_rows"] = [{"gene": f"G{i}", "muscle_detected": False} for i in range(5)]
            bad["corr_check"] = {"rho": 1.0, "p": 0.0, "p_kruskal": 0.0}
            bad["vif_check"] = {"status": "BLOCKED_HIGH_VIF", "max_vif": 999999.0, "beta": None, "p_value": None}
            bad["cojo_block"] = {"ld_adjusted_ivw_unconditioned": {"se_fe": 0.05}, "ld_adjusted_ivw_cond_X": {"se_fe": 0.03}}
            bad["ag_window"] = {"worst_canonical_rel_pct": 0.0, "wt_safety_pass_lt_5pct": True}
            bad["stub_xml"] = {"xml_scope": "ABSTRACT_STUB_XML", "has_body_tag": False, "file_bytes": 500, "claimed_fulltext": True}
            bad["pdb_audit"] = {"organisms_detected": ["_entity_src_gen.pdbx_gene_src_ncbi_taxonomy_id"]}
            bad["gnomad_row"] = {"gene": "SBF1", "chromosome": "nan"}
            bad["gene_liability_panel"] = [{"gene": f"G{i}", "dimensions": {"dim3_gtex": {"points": None}}} for i in range(5)]
            out_fp.write_text(json.dumps(bad), encoding="utf-8")
            errs = cwo.audit_work_outputs(root, scope="active")["errors"]
            for tag in (
                "SYNTHETIC_KEY_IN_PUBLISHED_BENCHMARK",
                "HARDCODED_PORTFOLIO_RANK_IN_WORK_JSON",
                "RETRACTED_CITATION_UNFLAGGED",
                "UNVERIFIED_PRIMARY_XML_BLOCK",
                "NBSP_UNICODE_LEAK",
                "CONCORDANCE_GATE_POLARITY_BUG",
                "NON_BASIC_PKA_BASE_MISMATCH",
                "PROSE_NONE_INTERPOLATION_LEAK",
                "PROGRAM_LABEL_MISMATCH_UNRESOLVED",
                "ERRATUM_PMID_UNLOCKED",
                "EMPTY_ADVERSARIAL_BUCKET",
                "ALL_FALSE_BOOLEAN_JOIN_COL",
                "EXACT_ZERO_PVAL_FIELD",
                "LARGE_NUMERIC_VIF_SENTINEL",
                "COJO_CONDITIONAL_SE_SHRINKAGE",
                "ALPHAGENOME_CLAMPED_ZERO_MISSING_SIGNED_RANGE",
                "XML_ABSTRACT_STUB_CLAIMED_FULLTEXT",
                "STATUS_DIGEST_WORKFLOW_TOKEN_LEAK",
                "LITERAL_NAN_OR_NONE_STRING",
                "HIGH_NULLNESS_SCORING_DIMENSION",
                "MMCIF_RAW_TAG_IN_ORGANISM",
            ):
                self.assertTrue(any(tag in e for e in errs), f"Missing {tag} in {errs}")

    def test_phase11_and_phase12_ballot_nested_preprint_perm_and_panel_gates(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root, out_fp, scr_fp, payload = make_clean_work_repo(
                Path(td),
                phase="phase12_v27_execution",
                output_name="wave4_test.json",
                script_name="04b_ballot_test.py",
                lock_pmids={"99999999": {"title": "Orphan", "first_author": "Orphan X", "journal": "Cell", "pubdate": "2025 May"}},
                lock_dois={"10.1016/j.demo.2025.0001": {"title": "Abs1", "first_author": "Fung I", "journal": "Immuno", "year": "2025"}},
                lock_ncts={"NCT03174938": {"title": "BioFINDER"}},
            )
            self.assertTrue(cwo.audit_work_outputs(root, scope="active")["passed"])
            assert scr_fp is not None
            scr_fp.write_text(
                'citations_verified = {"PMID:34873335": {"pmid": "34873335", "title": "Hard"}}\n'
                "def build_ballot_rows(rows):\n    return [r for r in rows if r['gene'] != 'EHMT2' and (lambda g: g == 'CFAP410')(r['gene'])]\n"
                "def main():\n    return 'all 5 FDR-passing genes H4=0.876 p=1.26e-7'\n",
                encoding="utf-8",
            )
            nested_scr = root / "work" / "phase12_v27_execution" / "sub" / "nested.py"
            nested_scr.parent.mkdir(parents=True, exist_ok=True)
            nested_scr.write_text("x = 1\n", encoding="utf-8")
            nested_out = root / "work" / "phase12_v27_execution" / "sub" / "outputs" / "nested.json"
            nested_out.parent.mkdir(parents=True, exist_ok=True)
            nested_out.write_text("{}", encoding="utf-8")

            bad = copy.deepcopy(payload)
            bad["orphan_table"] = [{"gene": f"G{i}", "gtex_concordance_note": "EXACT (-31.0%)", "rel_diff_pct": -31.0, "snrna_summary": {}} for i in range(4)]
            bad["citations_verified"]["vanrheenen2021"]["pubdate"] = None
            bad["citations_verified"]["vanrheenen2021"]["doi"] = ""
            bad["citations_verified"]["DOI:10.1016/j.demo.2025.0001"] = {"doi": "10.1016/j.demo.2025.0001", "title": "Abs1", "first_author": None, "journal": "Immuno", "year": "2025"}
            bad["citations_verified"]["PMID:99999999"] = {"pmid": "99999999", "title": "Orphan", "first_author": "Orphan X", "journal": "Cell", "pubdate": "2025 May", "doi": "10.1000/o"}
            bad["citations_verified"]["PMC11850491"] = {"pmcid": "PMC11850491", "doi": "10.1007/s40263-024-01155-3", "title": "Perucca", "first_author": "Perucca E", "journal": "CNS Drugs", "pubdate": "2025 Mar", "year": 2025}
            bad["structures"] = {"22SB": {"pharmacology_verified": {"functional_polarity": "KV7_BLOCKER", "primary_pmid": ""}}}
            bad["pmc_fulltext_details"] = {"PMC1": {"accessions_in_xml": ["NCT03174938"]}, "PMC2": {"accessions_in_xml": ["NCT03174938"]}}
            bad["papers"] = [{"journal": "bioRxiv", "pub_types": ["Preprint"], "is_preprint": False}]
            bad["trials"] = [{"modality_class": "THERAPEUTIC_DRUG_ALS", "ctgov_live": {"study_type": "OBSERVATIONAL"}, "eu_ctis_live": {"temporary_halt_count": 9, "temporary_halts": [{}]}}]
            bad["contrast_perm"] = {"exact_permutation_min_p": 0.2, "genes": {"UNC13A": {"exact_perm_p": 0.1}}}
            bad["zero_p"] = {"descriptive_pooled_reads_fisher_p_ge_1e300": 0.0}
            bad["cross_wave_join"] = [{"gene": f"G{i}", "wave_c_summary": {"pure_iMN": True, "n_replicated_arms": None}} for i in range(5)]
            bad["panel_results"] = {"NON_GENE_HYPOTHESIS": {"detected": False}}
            bad["cohort_primary"] = {"ols_hc3_bcsfb_effect": {"status": "BLOCKED_RANK_DEFICIENT"}}
            bad["cross_cohort_transfer_and_specificity"] = {"iid_gaussian_noise_negative_control_auc": 0.99, "transfer_to_b": {"auc_predicting_out": 0.85}}
            bad["status_digest"]["summary"] = "G2E3 undetected in 0/6 cohorts; hallucinated DOI:10.1093/brain/awag062 and PMID:34873335."
            bad["gene_liability_5dim"] = {"gene": "SETD5", "modality_assumed": "steric_splice_rescue_sso", "rubric_mode": "LOF_INHIBITION_RUBRIC", "liability_score_0_100": 75.0}
            out_fp.write_text(json.dumps(bad), encoding="utf-8")
            errs = cwo.audit_work_outputs(root, scope="active")["errors"]
            for tag in (
                "HARDCODED_CANDIDATE_BALLOT_BRANCH",
                "HARDCODED_CITATIONS_VERIFIED_DICT",
                "HARDCODED_STAT_IN_SYNTHESIS_SCRIPT",
                "NESTED_PHASE_SCRIPT_BYPASS",
                "NESTED_PHASE_OUTPUT_BYPASS",
                "CONCORDANCE_LABEL_DRIFT_MISMATCH",
                "ALL_EMPTY_NESTED_DICT_COLUMN",
                "CITATION_MISSING_PUBDATE",
                "CITATION_MISSING_DOI",
                "CITATION_DOI_INCOMPLETE_METADATA",
                "UNCITED_ORPHAN_CITATION",
                "NON_PREPRINT_JOURNAL_CITATION_MISSING_PMID",
                "PDB_POLARITY_UNVERIFIED_CITATION",
                "SHARED_COHORT_OVERLAP_UNLOGGED",
                "PUBMED_PREPRINT_MISCLASSIFIED",
                "OBSERVATIONAL_TRIAL_MISCLASSIFIED_INTERVENTIONAL",
                "SAFETY_ARRAY_TRUNCATION_DETECTED",
                "PERM_P_BELOW_MIN_FLOOR",
                "LITERAL_ZERO_PVALUE_UNDERFLOW",
                "ALL_NULL_NESTED_SUBFIELD",
                "NON_GENE_SENTINEL_IN_GENE_PANEL",
                "SILENT_BLOCKED_PRIMARY_OLS",
                "TAUTOLOGICAL_TRANSFER_MISSING_NOISE_NULL",
                "DOUBLE_NEGATIVE_DETECTION_PHRASE",
                "INLINE_DOI_UNVERIFIED_OR_MISMATCH",
                "SPLICE_RESCUE_MISSCORED_AS_LOF_LIABILITY",
            ):
                self.assertTrue(any(tag in e for e in errs), f"Missing {tag} in {errs}")

    def test_phase13_to_phase15_durable_gates_including_wave5_license_firewall(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root, out_fp, scr_fp, payload = make_clean_work_repo(
                Path(td),
                phase="phase15_unmined_modalities",
                output_name="wave5_synthesis_demo.json",
                script_name="05a_wave5_synthesis_and_ballot.py",
                include_portfolio_csv=True,
                lock_pmids={"32884139": {"title": "KCNQ2", "first_author": "Li X", "journal": "Cell Res", "pubdate": "2021 Jan"}},
                staging_files={
                    "expansion_2026_12_p15/PHASE15_STAGING_MANIFEST.csv": "file\na\n",
                    "expansion_2026_12_p15/f1.tsv": "x\n1\n",
                    "expansion_2026_12_p15/f2.tsv": "x\n2\n",
                    "expansion_2026_12_p15/wave3/f3.xml": "<doc/>",
                },
                sibling_outputs={
                    "wave3_sib.json": {
                        "screen_inventory": [{"screen_id": "bad_screen_nc", "pmid": "99999999", "is_non_cc_by_nc_or_nd": True}],
                        "staged_oa_pmc_xml_audit": {"study_nc_PMC7777777.xml": {"is_non_cc_by_nc_or_nd": True}},
                    }
                },
                payload_overrides={
                    "license_firewall": {
                        "n_staged_files_on_disk_total": 3,
                        "n_non_cc_by_local_only_quarantines": 2,
                        "non_cc_by_local_only_quarantines": [
                            {"asset_key": "w3:bad_screen_nc", "study_or_asset": "bad_screen_nc"},
                            {"asset_key": "w4:study_nc_PMC7777777.xml", "study_or_asset": "study_nc_PMC7777777.xml"},
                        ],
                    }
                },
            )
            self.assertTrue(cwo.audit_work_outputs(root, scope="active")["passed"])
            assert scr_fp is not None
            scr_fp.write_text(
                "def fetch_pages(api_fn):\n    cursor = 0\n    while cursor < 200:\n        batch = api_fn(cursor)\n        cursor += 100\n"
                "def run(sm, y, X, art, rec, w4b, tmem_res, urgent_erratum_required, n_t12_direct):\n"
                '    doi_x = rec.get("doi") or "10.1038/s41586-020-2703-0"\n'
                '    res = sm.OLS(y, X).fit(cov_type="HC3")\n'
                "    per_track_ok = True and True and False or True\n"
                '    adv = build_adversarial_ledger(adjusted_nulls=["Null (p=0.68-1.0)."])\n'
                '    ids = art.findall(".//PubmedData/ArticleIdList/ArticleId")\n'
                '    note = f"Calibration {w4b[\'n_pass\']}/{w4b[\'n_pass\']} controls"\n'
                "    assert tmem_res['eligible'] is False\n"
                "    controls = {'urgent_bad': urgent_erratum_required is False and n_t12_direct == 0}\n"
                "    return doi_x, res, per_track_ok, adv, ids, note, controls\n"
                "def render_ballot_markdown(rows):\n"
                "    lines = []\n"
                "    for r in rows:\n"
                '        lines.append(f"| {r[\'gene\']} | {\'; \'.join(r[\'opposite_flags\'][:2])} | {r[\'sha256\'][:12]} |")\n'
                '    return "\\n".join(lines)\n'
                "def _run_synthetic_self_tests():\n    return {'ok': (0.045 < 2.0)}\n",
                encoding="utf-8",
            )
            (scr_fp.parent / "01_wave1_analysis.py").write_text(
                'def main():\n    return {"eals053_synthesis": {"note": "High TPSA=146.35 blocks BBB."}}\n',
                encoding="utf-8",
            )
            bad = copy.deepcopy(payload)
            bad["genes"] = {"BAD_NULL": {"detected": True, "als_vs_ctrl_l2fc": None, "als_vs_ctrl_p": None}}
            bad["mojibake_row"] = {"Trait": "ALS\u00ac\u2020", "nan": None}
            bad["models"] = {"SNAP25": {"status": "BLOCKED_RANK_DEFICIENT", "beta_case": 0.0, "p_hc3": 1.0}}
            bad["myeloid_panel"] = {g: {"within_patient": {"exact_signflip_p": 0.05}} for g in ("G1", "G2", "G3", "G4", "G5", "G6")}
            bad["curated_watch_items"] = [{"record_id": "P1", "verified_finding": "Diamagnetic (|chi_dia|) shift."}]
            bad["status_digest"]["summary"] = "Excluded IL1RL1 (EALS-012); trigger 4-to-5x shunting (+237% to +418%); fails 0/5 controls; PMID:34873335."
            bad["bad_bh_row"] = {"welch_p": 0.995412, "panel_bh_fdr": 0.995410}
            bad["bad_small_sp"] = {"n_proteins": 3, "spearman_rho": -1.0, "spearman_p": 1e-300}
            bad["citations_verified"]["feneberg2025"] = {
                "pmid": "34873335",
                "pmcid": "6323933",
                "doi": "10.1038/s41588-021-00973-1",
                "title": payload["citations_verified"]["vanrheenen2021"]["title"],
                "first_author": "van Rheenen W",
                "journal": "Nat Genet",
                "pubdate": "2021 Dec",
            }
            bad["citations_verified"]["kcnq2_7cr2"] = {
                "pmid": "32884139",
                "doi": "10.1038/s41586-020-2703-0",
                "title": "KCNQ2",
                "first_author": "Li X",
                "journal": "Cell Res",
                "pubdate": "2021 Jan",
            }
            bad["license_firewall"] = {"n_staged_files_on_disk_total": 2, "n_non_cc_by_local_only_quarantines": 0, "non_cc_by_local_only_quarantines": []}
            out_fp.write_text(json.dumps(bad), encoding="utf-8")
            errs = cwo.audit_work_outputs(root, scope="active")["errors"]
            for tag in (
                "FIXED_CURSOR_STRIDE_IN_PAGINATION",
                "INLINE_FALLBACK_DOI_LITERAL",
                "HC3_OLS_MISSING_USE_T_TRUE",
                "AMBIGUOUS_OR_PRECEDENCE_IN_CONTROL_GATE",
                "STATIC_PROSE_PVALUE_RANGE_LITERAL",
                "UNSCOPED_PUBMED_ARTICLEID_XPATH",
                "TAUTOLOGICAL_SELF_DENOMINATOR_IN_SYNTHESIS",
                "SILENT_TABLE_SLICE_IN_SYNTHESIS",
                "HARDCODED_STAT_IN_DIGEST_OR_SPEC",
                "EMPIRICAL_OUTCOME_IN_BALLOT_CONTROL",
                "VACUOUS_CONSTANT_SYNTHETIC_TEST",
                "DETECTED_TRUE_ALL_NULL_STATS",
                "JSON_MOJIBAKE_OR_NAN_KEY",
                "NON_OK_MODEL_NUMERIC_STAT_LEAK",
                "UNCORRECTED_MULTI_TARGET_PVAL_PANEL",
                "UNESCAPED_PIPE_IN_TABLE_CELL_STRING",
                "ACCESSION_GENE_MISMATCH_IN_WORK_JSON",
                "FOLD_PCT_ARITHMETIC_MISMATCH",
                "DOUBLE_NEGATIVE_DETECTION_PHRASE",
                "GENERIC_BH_FDR_MONOTONICITY_VIOLATION",
                "SMALL_N_SPEARMAN_BELOW_EXACT_FLOOR",
                "CITATION_ALIAS_SURNAME_MISMATCH",
                "MALFORMED_PMCID_FORMAT",
                "UNVERIFIED_DOI_PATCHED_ONTO_LOCKED_PMID",
                "SYNTHESIS_LICENSE_FIREWALL_DISK_DRIFT",
                "SYNTHESIS_LICENSE_FIREWALL_MISSING_QUARANTINE",
            ):
                self.assertTrue(any(tag in e for e in errs), f"Missing {tag} in {errs}")

    def test_phase_version_gating_boundaries(self) -> None:
        """Verify explicit phase-threshold boundaries: Phase 6 cp3 vs cp4, Phase 7/8/9 null-table min rows (20/8/4), and archived scope."""
        # 1. Phase 6 cp3_* does NOT require adversarial ledger, whereas cp4_* DOES
        with tempfile.TemporaryDirectory() as td:
            root, out_fp, _, payload = make_clean_work_repo(Path(td), phase="phase6_post_v20", output_name="cp3_early.json", script_name="03_early.py")
            p_no_adv = copy.deepcopy(payload)
            del p_no_adv["contradictions_and_exclusions"]
            out_fp.write_text(json.dumps(p_no_adv), encoding="utf-8")
            self.assertTrue(cwo.audit_work_outputs(root, scope="active")["passed"])
            out_fp.unlink()
            (out_fp.parent / "cp4_late.json").write_text(json.dumps(p_no_adv), encoding="utf-8")
            errs_cp4 = cwo.audit_work_outputs(root, scope="active")["errors"]
            self.assertTrue(any("MISSING_ADVERSARIAL_LEDGER" in e for e in errs_cp4), errs_cp4)

        # 2. ALL_NULL table thresholds: Phase 7 >= 20, Phase 8 >= 8 (ALL_NULL_EMITTED_COLUMN), Phase 9 >= 4 (ALL_NULL_SMALL_REGRESSION_TABLE)
        for phase_dir, n_pass, n_fail, null_col, expected_tag in (
            ("phase7_post_v21", 19, 20, "dead_metric", "ALL_NULL_EMITTED_COLUMN"),
            ("phase8_post_v22", 7, 8, "dead_metric", "ALL_NULL_EMITTED_COLUMN"),
            ("phase9_post_v23", 3, 4, "beta_case", "ALL_NULL_SMALL_REGRESSION_TABLE"),
        ):
            with tempfile.TemporaryDirectory() as td:
                root, out_fp, _, payload = make_clean_work_repo(Path(td), phase=phase_dir, output_name="cp2_thr.json", script_name="02_thr.py")
                p_ok = copy.deepcopy(payload)
                p_ok["tbl"] = [{"gene": f"G{i}", null_col: None, "ok": float(i)} for i in range(n_pass)]
                out_fp.write_text(json.dumps(p_ok), encoding="utf-8")
                self.assertFalse(any(expected_tag in e for e in cwo.audit_work_outputs(root, scope="active")["errors"]), f"{phase_dir} n={n_pass}")

                p_bad = copy.deepcopy(payload)
                p_bad["tbl"] = [{"gene": f"G{i}", null_col: None, "ok": float(i)} for i in range(n_fail)]
                out_fp.write_text(json.dumps(p_bad), encoding="utf-8")
                self.assertTrue(any(expected_tag in e for e in cwo.audit_work_outputs(root, scope="active")["errors"]), f"{phase_dir} n={n_fail}")

        # 3. _pass2_ scripts are exempted from Phase 13+ prose-literal AST linting
        with tempfile.TemporaryDirectory() as td:
            root, _, _, _ = make_clean_work_repo(
                Path(td),
                phase="phase13_pre_dec15",
                output_name="wave1_p2.json",
                script_name="_pass2_audit.py",
                script_src="status_digest = {'summary': 'Hardcoded p=0.032 across all 5 cohorts'}\n",
            )
            self.assertTrue(cwo.audit_work_outputs(root, scope="active")["passed"])

    def test_phase16_wave1_retrospective_gates(self) -> None:
        """Verify all 5 Phase 16 Wave 1 Layer-1 CWO gates fire on defects and stay silent on clean payloads."""
        with tempfile.TemporaryDirectory() as td:
            root, out_fp, scr_fp, payload = make_clean_work_repo(
                Path(td),
                phase="phase16_demo",
                output_name="wave1_demo.json",
                script_name="01a_demo.py",
                script_src=(
                    "GTF = 'gencode.v46.annotation.gtf.gz'\n"
                    "BIOTYPE = 'nonsense_mediated_decay'\n"
                ),
            )
            # Clean baseline with quarantined_delta_* and negated reproduces (0/11) MUST PASS
            clean = copy.deepcopy(payload)
            clean["part2_demo"] = {
                "qc": {"verdict_enum": "GEO_CONTROL_IP_LINEAGE_AND_SEX_MISMATCH_CONFOUNDED", "control_ip_vs_in_mismatched": True},
                "summary": {"RNU6": {"quarantined_delta_fals_minus_ctrl": 1.1}},
                "note": "Does not reproduce Fig. 6 shift (0/11 genes) due to mismatch.",
            }
            clean["part3_dnmt3a"] = {
                "gnomad_v41": {"lof_oe_ci_upper_loeuf": 1.998, "constraint_flags": ["outlier_lof"], "is_outlier_lof_flagged": True},
                "note": "DNMT3A is not strongly LoF-constrained in gnomAD due to somatic CHIP confounding.",
            }
            out_fp.write_text(json.dumps(clean), encoding="utf-8")
            self.assertTrue(cwo.audit_work_outputs(root, scope="active")["passed"])

            # Mutate script + JSON to trigger all 5 Phase 16 Wave 1 gates
            assert scr_fp is not None
            scr_fp.write_text(
                "GTF = 'gencode.v46.basic.annotation.gtf.gz'\n"
                "BIOTYPE = 'nonsense_mediated_decay'\n",
                encoding="utf-8",
            )
            bad = copy.deepcopy(clean)
            bad["part1_bad"] = {"note": "Event triggered equally in WT SCR_11j (None -> None)."}
            bad["part2_demo"]["summary"]["RNU6"]["matched_delta_fals_minus_ctrl"] = 1.1
            bad["part2_demo"]["note"] = "Normalization reproduces Al-Azzam Fig. 6 relocalization (0/11 genes)."
            bad["part3_dnmt3a"]["note"] = "DNMT3A is strongly LoF-constrained in gnomAD v4.1."
            out_fp.write_text(json.dumps(bad), encoding="utf-8")
            errs = cwo.audit_work_outputs(root, scope="active")["errors"]
            for tag in (
                "BASIC_GTF_USED_FOR_NMD_EXCLUSION",
                "PROSE_NONE_INTERPOLATION_LEAK",
                "REPRODUCES_ZERO_FRACTION_CONTRADICTION",
                "QUARANTINED_CONTROL_MATCHED_KEY_CONFLICT",
                "OUTLIER_LOF_CLAIMED_CONSTRAINED",
            ):
                self.assertTrue(any(tag in e for e in errs), f"Missing {tag} in {errs}")

    def test_phase16_wave2_retrospective_gates(self) -> None:
        """Verify all 4 Phase 16 Wave 2 Layer-1 CWO gates fire on defects and stay silent on clean payloads."""
        with tempfile.TemporaryDirectory() as td:
            root, out_fp, scr_fp, payload = make_clean_work_repo(
                Path(td),
                phase="phase16_w2_demo",
                output_name="wave2_demo.json",
                script_name="02a_demo.py",
                script_src=(
                    "import json, re\n"
                    "def main():\n"
                    "    out = {'sanity_checks': {'emitted_json_15nt_biosecurity_hits': 0}}\n"
                    "    out['sanity_checks']['emitted_json_15nt_biosecurity_hits'] = len(re.findall(r'[ACGTU]{15,}', json.dumps(out)))\n"
                    "    return out\n"
                ),
            )
            clean = copy.deepcopy(payload)
            clean["pmi_range_confirmed_als"] = ["8:24", "14:19", "36:08"]
            clean["study_design_context"]["preanalytical_and_demographic_asymmetries"] = (
                "PMI spans 8:24 to 36:08; exact format-vs-disease ratio is 0.67x."
            )
            clean["gene_row"] = {"welch_p": 1.4e-7, "bh_fdr_welch": 2.8e-6}
            out_fp.write_text(json.dumps(clean), encoding="utf-8")
            self.assertTrue(cwo.audit_work_outputs(root, scope="active")["passed"])

            assert scr_fp is not None
            scr_fp.write_text(
                "def main():\n"
                "    return {'sanity_checks': {'emitted_json_15nt_biosecurity_hits': 0}}\n",
                encoding="utf-8",
            )
            bad = copy.deepcopy(clean)
            bad["pmi_range_confirmed_als"] = ["14:19", "36:08", "8:24"]
            bad["study_design_context"]["preanalytical_and_demographic_asymmetries"] = (
                "PMI spans 14:19 to 8:24; culture shifts exceed disease by ~5-10x."
            )
            bad["gene_row"] = {"welch_p": 0.0, "bh_fdr_welch": 0.0}
            out_fp.write_text(json.dumps(bad), encoding="utf-8")
            errs = cwo.audit_work_outputs(root, scope="active")["errors"]
            for tag in (
                "HARDCODED_ZERO_BIOSECURITY_METRIC",
                "LEXICOGRAPHIC_TIME_RANGE_INVERSION",
                "APPROXIMATE_FOLD_RANGE_IN_PROSE",
                "EXACT_ZERO_PVAL_OR_FDR_LEAK",
            ):
                self.assertTrue(any(tag in e for e in errs), f"Missing {tag} in {errs}")

    def test_phase16_wave3_retrospective_gates(self) -> None:
        """Verify all 5 Phase 16 Wave 3 Layer-1 CWO gates fire on defects and stay silent on clean payloads."""
        with tempfile.TemporaryDirectory() as td:
            root, out_fp, scr_fp, payload = make_clean_work_repo(
                Path(td),
                phase="phase16_w3_demo",
                output_name="wave3_demo.json",
                script_name="03a_demo.py",
                lock_ncts={"NCT05237284": {"title": "HIMALAYA Study", "brief_title": "HIMALAYA Study"}},
                script_src=(
                    "import re\n"
                    "def parse(res_mod, art, title):\n"
                    "    om_res = res_mod.get('outcomeMeasures') or []\n"
                    "    prim = [m for m in om_res if m.get('type') == 'PRIMARY']\n"
                    "    sec = [m for m in om_res if m.get('type') != 'PRIMARY']\n"
                    "    kept = prim + sec[:4]\n"
                    "    is_spl = bool(re.search(r'c\\.\\d+[+-][12](?!\\d)', title))\n"
                    "    aids = extract_pubmed_article_ids(art)\n"
                    "    return kept, is_spl, aids.get('pmcid')\n"
                ),
            )
            clean = copy.deepcopy(payload)
            clean["struct_9fof"] = {
                "chains": ["A", "B", "C", "D", "q", "r"],
                "interface_audit": {
                    "chain_groups_compared": {"group1": ["A", "C", "q"], "group2": ["B", "D", "r"]},
                },
            }
            out_fp.write_text(json.dumps(clean), encoding="utf-8")
            self.assertTrue(cwo.audit_work_outputs(root, scope="active")["passed"])

            # Mutate script, lock, and JSON to trigger all 5 Wave 3 Layer-1 gates
            assert scr_fp is not None
            scr_fp.write_text(
                "def parse(res_mod, art, title):\n"
                "    om_res = res_mod.get('outcomeMeasures') or []\n"
                "    kept = om_res[:4]\n"
                "    is_spl = any(x in title for x in ('+1', '+2', '-1', '-2'))\n"
                "    aids = extract_pubmed_article_ids(art)\n"
                "    return kept, is_spl, aids.get('pmc')\n",
                encoding="utf-8",
            )
            lock_fp = root / "schemas" / "verified_citations_lock.json"
            lock_obj = json.loads(lock_fp.read_text(encoding="utf-8"))
            lock_obj["ncts"]["NCT07813858"] = {"title": "", "brief_title": ""}
            lock_fp.write_text(json.dumps(lock_obj), encoding="utf-8")
            bad = copy.deepcopy(clean)
            bad["struct_9fof"]["interface_audit"]["chain_groups_compared"] = {
                "group1": ["A", "C"],
                "group2": ["B", "D"],
            }
            out_fp.write_text(json.dumps(bad), encoding="utf-8")
            errs = cwo.audit_work_outputs(root, scope="active")["errors"]
            for tag in (
                "CTGOV_OUTCOME_HEAD_SLICE_OMITS_PRIMARY",
                "UNSCOPED_SPLICE_DINUC_SUBSTRING_MATCH",
                "PUBMED_EXTRACT_IDS_WRONG_PMC_KEY",
                "VERIFIED_CITATIONS_LOCK_EMPTY_NCT_TITLE",
                "INCOMPLETE_CHAIN_PARTITION_IN_IFACE_AUDIT",
            ):
                self.assertTrue(any(tag in e for e in errs), f"Missing {tag} in {errs}")

    def test_phase16_wave4_retrospective_gates(self) -> None:
        """Verify all 5 Phase 16 Wave 4 Layer-1 CWO gates fire on defects and stay silent on clean payloads."""
        with tempfile.TemporaryDirectory() as td:
            root, out_fp, scr_fp, payload = make_clean_work_repo(
                Path(td),
                phase="phase16_w4_demo",
                output_name="wave4_demo.json",
                script_name="04a_demo.py",
                lock_pmids={
                    "34873335": {"title": "van Rheenen", "doi": "10.1038/s41588-021-00973-1", "first_author": "van Rheenen W", "journal": "Nat Genet", "pubdate": "2021 Dec", "year": "2021"},
                    "40921788": {"title": "Wingo", "doi": "10.1038/s41593-025-00001-1", "first_author": "Wingo AP", "journal": "Nat Neurosci", "pubdate": "2025 Sep", "year": "2025"},
                },
                script_src=(
                    "import re\n"
                    "def build(UPDATES_FP, mi_t, w, r):\n"
                    "    upd_rows = _read_csv_rows(UPDATES_FP)\n"
                    "    last_id = max(x['update_id'] for x in upd_rows)\n"
                    "    dap_str = str(mi_t['is_dap_q_lt_0_01'])\n"
                    "    is_0bp = w.get('verdict') in {'DIRECT_NGN2_UNSTRESSED_0BP'}\n"
                    "    is_opt2 = bool(re.search(r'OPTION_?2', str(r.get('watch_status') or '')))\n"
                    "    return last_id, dap_str, is_0bp, is_opt2\n"
                ),
            )
            bmd_rel = "work/phase16_w4_demo/outputs/DEMO_BALLOT.md"
            bmd_fp = root / bmd_rel
            bmd_fp.write_text("# Ballot\nRef PMID:34873335 and PMID:40921788.\n", encoding="utf-8")
            clean = copy.deepcopy(payload)
            clean["_meta"]["ballot_markdown"] = bmd_rel
            clean["body_refs"] = ["PMID:34873335", "PMID:40921788"]
            clean["citations_verified"] = {
                "pmid_34873335": {"pmid": "34873335", "doi": "10.1038/s41588-021-00973-1", "title": "van Rheenen", "first_author": "van Rheenen W", "journal": "Nat Genet", "pubdate": "2021 Dec", "year": 2021},
                "pmid_40921788": {"pmid": "40921788", "doi": "10.1038/s41593-025-00001-1", "title": "Wingo", "first_author": "Wingo AP", "journal": "Nat Neurosci", "pubdate": "2025 Sep", "year": 2025},
            }
            out_fp.write_text(json.dumps(clean), encoding="utf-8")
            self.assertTrue(cwo.audit_work_outputs(root, scope="active")["passed"])

            # Mutate script, JSON, and ballot MD to trigger all 5 Wave 4 Layer-1 gates
            assert scr_fp is not None
            scr_fp.write_text(
                "def build(UPDATES_FP, mi_t, w, r):\n"
                "    upd_rows = _read_csv_rows(UPDATES_FP)\n"
                "    last_id = upd_rows[-1]['update_id']\n"
                "    dap_b = bool(mi_t['is_dap_q_lt_0_01'])\n"
                "    is_0bp = '0BP' in str(w.get('verdict') or '')\n"
                "    is_opt2 = 'OPTION2' in str(r.get('watch_status') or '')\n"
                "    return last_id, dap_b, is_0bp, is_opt2\n",
                encoding="utf-8",
            )
            bmd_fp.write_text("# Ballot\nRef PMID:34873335 only.\n", encoding="utf-8")
            bad = copy.deepcopy(clean)
            bad["citations_verified"]["pmid_40921788"]["year"] = "2025"
            out_fp.write_text(json.dumps(bad), encoding="utf-8")
            errs = cwo.audit_work_outputs(root, scope="active")["errors"]
            for tag in (
                "REVERSE_CHRON_LIVING_UPDATES_TAIL_INDEX",
                "BOOL_CAST_ON_YESNO_STRING_FIELD",
                "UNBOUNDED_ENUM_SUBSTRING_MATCH",
                "MIXED_YEAR_TYPE_IN_CITATIONS_VERIFIED",
                "BALLOT_MD_MISSING_VERIFIED_PMID",
            ):
                self.assertTrue(any(tag in e for e in errs), f"Missing {tag} in {errs}")

    def test_phase19_wave1_retrospective_gates(self) -> None:
        """Verify all 3 Phase 19 Wave 1 Layer-1 CWO gates fire on defects and stay silent on clean payloads."""
        with tempfile.TemporaryDirectory() as td:
            root, out_fp, scr_fp, payload = make_clean_work_repo(
                Path(td),
                phase="phase19_w1_demo",
                output_name="wave1_demo.json",
                script_name="01b_demo.py",
                include_portfolio_csv=True,
                script_src=(
                    "import csv, openpyxl\n"
                    "from pathlib import Path\n"
                    "PORTFOLIO_CSV = Path('registries/phase4_unified_portfolio.csv')\n"
                    "SUBNODE_CSV = Path('registries/subnode_dissection.csv')\n"
                    "TRIALS_CSV = Path('registries/clinical_trials_ledger.csv')\n"
                    "def load_all(root_dir):\n"
                    "    out = []\n"
                    "    for fp, cols in ((PORTFOLIO_CSV, ['gene_or_drug']), (SUBNODE_CSV, ['gene_symbol'])):\n"
                    "        with open(fp, 'rt', encoding='utf-8') as fh:\n"
                    "            for row in csv.DictReader(fh):\n"
                    "                for c in cols:\n"
                    "                    out.append(row[c])\n"
                    "    with open(TRIALS_CSV, 'rt', encoding='utf-8') as tf:\n"
                    "        for r in csv.DictReader(tf):\n"
                    "            out.append(r.get('nct_id', ''))\n"
                    "    xlsx_fp = root_dir / '41588_2026_2570_MOESM4_ESM.xlsx'\n"
                    "    wb = openpyxl.load_workbook(xlsx_fp, read_only=False, data_only=True)\n"
                    "    return out, wb\n"
                ),
            )
            (root / "registries" / "subnode_dissection.csv").write_text(
                "subnode_id,parent_carbon_id,gene_symbol\nC015-N1,C015,SCFD1\n",
                encoding="utf-8",
            )
            (root / "registries" / "clinical_trials_ledger.csv").write_text(
                "nct_id,brief_title,overall_status\nNCT05633459,ANQUR,COMPLETED\n",
                encoding="utf-8",
            )
            clean = copy.deepcopy(payload)
            clean["arm_1c_slamseq"] = {
                "portfolio_genes": {
                    "ELK1": {
                        "passes_expr_gate_ge100rc_and_ge5tpm": True,
                        "ctrl_hl_raw_h": 1.4,
                        "tdpkd_hl_raw_h": 3.2,
                        "delta_log2_hl_corr": 1.18,
                        "delta_log2_hl_centered": 1.10,
                        "ctrl_rep_hls_h": [1.3, 1.5],
                        "tdpkd_rep_hls_h": [3.1, 3.3],
                    },
                    "C3": {
                        "passes_expr_gate_ge100rc_and_ge5tpm": False,
                        "ctrl_hl_raw_h": None,
                        "tdpkd_hl_raw_h": None,
                        "delta_log2_hl_raw": None,
                        "ctrl_hl_corr_h": None,
                        "tdpkd_hl_corr_h": None,
                        "delta_log2_hl_corr": None,
                        "delta_log2_hl_centered": None,
                        "ctrl_rep_hls_h": [],
                        "tdpkd_rep_hls_h": [],
                    },
                }
            }
            out_fp.write_text(json.dumps(clean), encoding="utf-8")
            res_clean = cwo.audit_work_outputs(root, scope="active")
            self.assertTrue(res_clean["passed"], f"Clean Phase 19 fixture failed: {res_clean['errors']}")

            # Mutate script + JSON to trigger all 3 Phase 19 Wave 1 Layer-1 gates
            assert scr_fp is not None
            scr_fp.write_text(
                "import csv, openpyxl, pandas as pd\n"
                "from pathlib import Path\n"
                "PORTFOLIO_CSV = Path('registries/phase4_unified_portfolio.csv')\n"
                "SUBNODE_CSV = Path('registries/subnode_dissection.csv')\n"
                "TRIALS_CSV = Path('registries/clinical_trials_ledger.csv')\n"
                "def load_all(root_dir):\n"
                "    out = []\n"
                "    for fp, cols in ((PORTFOLIO_CSV, ['target_gene']), (SUBNODE_CSV, ['subnode_gene'])):\n"
                "        with open(fp, 'rt', encoding='utf-8') as fh:\n"
                "            for row in csv.DictReader(fh):\n"
                "                for c in cols:\n"
                "                    out.append(row.get(c, ''))\n"
                "    with open(TRIALS_CSV, 'rt', encoding='utf-8') as tf:\n"
                "        for r in csv.DictReader(tf):\n"
                "            out.append(r.get('nonexistent_trial_col', ''))\n"
                "    df = pd.read_csv(PORTFOLIO_CSV)\n"
                "    _ = df['bad_df_col']\n"
                "    xlsx_fp = root_dir / '41588_2026_2570_MOESM4_ESM.xlsx'\n"
                "    wb = openpyxl.load_workbook(xlsx_fp, read_only=True, data_only=True)\n"
                "    return out, wb\n",
                encoding="utf-8",
            )
            bad = copy.deepcopy(clean)
            bad["arm_1c_slamseq"]["portfolio_genes"]["C3"]["delta_log2_hl_corr"] = 2.657
            bad["arm_1c_slamseq"]["portfolio_genes"]["C3"]["ctrl_rep_hls_h"] = [0.8, 1.9]
            out_fp.write_text(json.dumps(bad), encoding="utf-8")
            errs = cwo.audit_work_outputs(root, scope="active")["errors"]
            for tag in (
                "REGISTRY_CSV_NONEXISTENT_COL_REF",
                "EXCEL_READ_ONLY_ON_SUPPLEMENT",
                "FAILING_GATE_NONNULL_KINETICS",
            ):
                self.assertTrue(any(tag in e for e in errs), f"Missing {tag} in {errs}")
            # Verify all 4 nonexistent column refs were caught (tuple loop x2 + DictReader .get + DataFrame subscript)
            col_errs = [e for e in errs if "REGISTRY_CSV_NONEXISTENT_COL_REF" in e]
            for bad_col in ("target_gene", "subnode_gene", "nonexistent_trial_col", "bad_df_col"):
                self.assertTrue(any(bad_col in e for e in col_errs), f"Missing {bad_col} in {col_errs}")

    def test_phase19_wave3_retrospective_gates(self) -> None:
        """Verify all 4 Phase 19 Wave 3 Layer-1 CWO gates fire on defects and stay silent on clean payloads."""
        with tempfile.TemporaryDirectory() as td:
            root, out_fp, scr_fp, payload = make_clean_work_repo(
                Path(td),
                phase="phase19_w3_demo",
                output_name="wave3_demo.json",
                script_name="03a_demo.py",
                include_portfolio_csv=True,
                lock_pmids={
                    "25297012": {
                        "title": "Safety and efficacy of ceftriaxone for amyotrophic lateral sclerosis.",
                        "first_author": "Cudkowicz ME",
                        "journal": "Lancet Neurol",
                        "pubdate": "2014 Nov",
                        "year": 2014,
                        "doi": "10.1016/S1474-4422(14)70222-4",
                    }
                },
                script_src=(
                    "def build_payload(n_hits):\n"
                    "    controls_detail = {'zero_leaks': bool(n_hits == 0)}\n"
                    "    return {'controls_detail': controls_detail, 'sanity_checks': {'ok': bool(n_hits == 0)}}\n"
                ),
            )
            # Extend synthetic portfolio CSV with drug accessions (EALS-004 Ceftriaxone, EALS-008 Memantine, EALS-048 Lamotrigine)
            (root / "registries" / "phase4_unified_portfolio.csv").write_text(
                "accession_id,portfolio_id,gene_or_drug\n"
                "EALS-004,C004,Ceftriaxone\n"
                "EALS-008,C008,Memantine\n"
                "EALS-011,C011,Furosemide\n"
                "EALS-012,C012,Perampanel\n"
                "EALS-048,C048,Lamotrigine\n",
                encoding="utf-8",
            )
            clean = copy.deepcopy(payload)
            clean["drug_notes"] = (
                "Verified Ceftriaxone (EALS-004) and Furosemide EALS-011 alongside Perampanel (EALS-012) "
                "and distinct from Talampanel EALS-008; see van Rheenen PMID:34873335."
            )
            clean["optional_audit_expected_empty"] = {}
            out_fp.write_text(json.dumps(clean), encoding="utf-8")
            res_clean = cwo.audit_work_outputs(root, scope="active")
            self.assertTrue(res_clean["passed"], f"Clean Phase 19 Wave 3 fixture failed: {res_clean['errors']}")

            # Mutate script + JSON to trigger all 4 Phase 19 Wave 3 Layer-1 gates
            assert scr_fp is not None
            scr_fp.write_text(
                "def build_payload():\n"
                "    controls_detail = {'zero_leaks': True}\n"
                "    return {'controls_detail': controls_detail, 'sanity_checks': {'ok_inline': True}}\n",
                encoding="utf-8",
            )
            bad = copy.deepcopy(clean)
            bad["drug_notes"] = "Linked Troriluzole (EALS-048) and Talampanel EALS-008; orphan Cudkowicz PMID:25297012."
            bad["upstream_lookup_receipt"] = {}
            out_fp.write_text(json.dumps(bad), encoding="utf-8")
            errs = cwo.audit_work_outputs(root, scope="active")["errors"]
            for tag in (
                "HARDCODED_TRUE_CONTROL",
                "ACCESSION_GENE_MISMATCH_IN_WORK_JSON",
                "EMPTY_NESTED_DICT_IN_WORK_JSON",
                "INLINE_PMID_MISSING_IN_CITATIONS_VERIFIED",
            ):
                self.assertTrue(any(tag in e for e in errs), f"Missing {tag} in {errs}")
            # Confirm BOTH controls_detail and inline sanity_checks hardcoded True were caught
            ht_errs = [e for e in errs if "HARDCODED_TRUE_CONTROL" in e]
            self.assertTrue(any("zero_leaks" in e for e in ht_errs) and any("ok_inline" in e for e in ht_errs), ht_errs)
            # Confirm BOTH Troriluzole (EALS-048) and Talampanel EALS-008 drug mismatches were caught
            acc_errs = [e for e in errs if "ACCESSION_GENE_MISMATCH_IN_WORK_JSON" in e]
            self.assertTrue(any("Troriluzole" in e for e in acc_errs) and any("Talampanel" in e for e in acc_errs), acc_errs)

    def test_phase19_wave4_retrospective_gates(self) -> None:
        """Verify Phase 19 Wave 4 gates: sibling renderer HARDCODED_STAT and PROPOSED_PDB_MISSING_ON_DISK."""
        with tempfile.TemporaryDirectory() as td:
            root, out_fp, scr_fp, payload = make_clean_work_repo(
                Path(td),
                phase="phase19_w4_demo",
                output_name="wave4_synthesis.json",
                script_name="04a_synthesis_demo.py",
                script_src="def main():\n    return 0\n",
            )
            stage_pdb = root / "data" / "expansion_2026_12_p19" / "structures_mmcif"
            stage_pdb.mkdir(parents=True, exist_ok=True)
            (stage_pdb / "9JVX.cif.gz").write_bytes(b"\x1f\x8b")
            (stage_pdb / "7D8Z.cif.gz").write_bytes(b"\x1f\x8b")

            rend_fp = root / "work" / "phase19_w4_demo" / "scripts" / "_p19_md_renderer.py"
            rend_fp.write_text("def render(d):\n    return f\"p={d['p']}\"\n", encoding="utf-8")

            clean = copy.deepcopy(payload)
            clean["license_firewall"] = {
                "staging_dir_rel": "data/expansion_2026_12_p19",
                "n_staged_files_on_disk_total": 2,
                "n_non_cc_by_local_only_quarantines": 0,
                "non_cc_by_local_only_quarantines": [],
            }
            clean["ballot_summary"] = {
                "proposed_new_datasets": [
                    {"dataset_id": "DS_PDB_DEMO", "accession": "RCSB_PDB:7D8Z;9JVX"},
                ]
            }
            out_fp.write_text(json.dumps(clean), encoding="utf-8")
            res_clean = cwo.audit_work_outputs(root, scope="active")
            self.assertTrue(res_clean["passed"], f"Clean Phase 19 Wave 4 fixture failed: {res_clean['errors']}")

            # Mutate sibling renderer + JSON PDB manifest to trigger both Layer-1 Wave 4 gates
            rend_fp.write_text("def render(d):\n    return 'IL1RL1 attenuates to p=0.283 on adjustment'\n", encoding="utf-8")
            bad = copy.deepcopy(clean)
            bad["ballot_summary"]["proposed_new_datasets"][0]["accession"] = "RCSB_PDB:9JVX;7D99(+5)"
            out_fp.write_text(json.dumps(bad), encoding="utf-8")
            errs = cwo.audit_work_outputs(root, scope="active")["errors"]
            self.assertTrue(any("HARDCODED_STAT_IN_SYNTHESIS_SCRIPT" in e and "_p19_md_renderer.py" in e for e in errs), errs)
            pdb_errs = [e for e in errs if "PROPOSED_PDB_MISSING_ON_DISK" in e]
            self.assertTrue(any("7D99" in e for e in pdb_errs) and any("ellipsis" in e for e in pdb_errs), pdb_errs)

    def test_phase_filtering_and_producer_isolation(self) -> None:
        """Verify --phase/--since-phase/--exclude-phase filtering and phase*-only producer indexing (no worktree shadowing)."""
        with tempfile.TemporaryDirectory() as td:
            tr = Path(td)
            (tr / "src" / "carbon_als").mkdir(parents=True)
            dep_py = tr / "src" / "carbon_als" / "mod_a.py"
            dep_py.write_text("A = 1\n", encoding="utf-8")
            # Non-phase lab directory sorting alphabetically BEFORE phase* must NOT shadow producers
            (tr / "work" / "a11y_prototype" / "scripts").mkdir(parents=True)
            lab_scr = tr / "work" / "a11y_prototype" / "scripts" / "01_shadow.py"
            lab_scr.write_text("OUT_FP = 'wave1_shared_name.json'\n", encoding="utf-8")

            scr_body = "from carbon_als.mod_a import A\nOUT_FP = 'wave1_shared_name.json'\n"
            _, o19, s19, _ = make_clean_work_repo(tr, phase="phase19_demo", output_name="wave1_shared_name.json", script_name="01_run.py", script_src=scr_body)
            _, o20, s20, _ = make_clean_work_repo(
                tr,
                phase="phase20_demo",
                output_name="wave1_shared_name.json",
                script_name="01_run.py",
                script_src=scr_body,
                payload_overrides={"leak": "ACGT" * 4},
            )
            assert s19 is not None and s20 is not None
            for s, o in ((s19, o19), (s20, o20)):
                os.utime(s, (1000, 1000))
                os.utime(o, (2000, 2000))
            os.utime(dep_py, (3000, 3000))
            os.utime(lab_scr, (500, 500))

            # Producer lookup must ignore a11y_prototype and bind each phase to its own script + mod_a dep
            prods = cwo._index_script_producers(tr / "work", tr / "src")
            self.assertIn(("phase19_demo", "wave1_shared_name.json"), prods)
            self.assertIn(("phase20_demo", "wave1_shared_name.json"), prods)
            self.assertEqual(prods[("phase19_demo", "wave1_shared_name.json")][0].parent.parent.name, "phase19_demo")
            self.assertEqual(prods[("phase20_demo", "wave1_shared_name.json")][0].parent.parent.name, "phase20_demo")

            # --phase 19 isolates phase19 (clean of phase20's biosecurity hit, still catches phase19 stale dep)
            r19 = cwo.audit_work_outputs(tr, scope="active", phases={19}, strict_mtime=True)
            self.assertEqual(r19["n_outputs_checked"], 1)
            self.assertTrue(any("STALE_OUTPUT" in e and "phase19_demo" in e for e in r19["errors"]), r19["errors"])
            self.assertFalse(any("BIOSECURITY_HIT" in e for e in r19["errors"]), r19["errors"])

            # --exclude-phase 20 drops phase20 biosecurity failure cleanly
            r_ex20 = cwo.audit_work_outputs(tr, scope="active", exclude_phases={20})
            self.assertEqual(r_ex20["n_outputs_checked"], 1)
            self.assertTrue(r_ex20["passed"], r_ex20)

            # --since-phase 20 includes only phase20 and flags its biosecurity hit
            r_s20 = cwo.audit_work_outputs(tr, scope="active", since_phase=20)
            self.assertEqual(r_s20["n_outputs_checked"], 1)
            self.assertTrue(any("BIOSECURITY_HIT" in e and "phase20_demo" in e for e in r_s20["errors"]), r_s20["errors"])

    def test_phase25_wave1_retrospective_gates(self) -> None:
        """Verify all 4 Phase 25 Wave 1 CWO gates fire on defects and stay silent on clean payloads."""
        with tempfile.TemporaryDirectory() as td:
            root, out_fp, scr_fp, payload = make_clean_work_repo(
                Path(td),
                phase="phase25_w1_demo",
                output_name="wave1_demo.json",
                script_name="01a_demo.py",
                script_src=(
                    "import csv\n"
                    "from pathlib import Path\n"
                    "from carbon_als.loaders import parse_nygc_reported_mutation_genotype\n"
                    "OVL_CSV = Path('registries/cohort_overlap_map.csv')\n"
                    "def build(retracted_flag, mut_s):\n"
                    "    out = []\n"
                    "    with open(OVL_CSV, 'rt', encoding='utf-8') as fh:\n"
                    "        for row in csv.DictReader(fh):\n"
                    "            if 'BARRETTO' in row['overlap_group_id']:\n"
                    "                out.append(row['donor_accounting_and_anti_pseudoreplication_rule'])\n"
                    "    geno = parse_nygc_reported_mutation_genotype(mut_s)\n"
                    "    return {'out': out, 'geno': geno, 'has_retraction_notice': bool(retracted_flag)}\n"
                ),
            )
            (root / "registries").mkdir(parents=True, exist_ok=True)
            (root / "registries" / "cohort_overlap_map.csv").write_text(
                "overlap_group_id,cluster_name,donor_accounting_and_anti_pseudoreplication_rule\n"
                "OVL_BARRETTO_LSC_MTC,Barretto,Deduplicate NEUDM397JGD\n",
                encoding="utf-8",
            )
            clean = copy.deepcopy(payload)
            clean["governance_state"] = "UNPROVEN_UNTESTED"
            out_fp.write_text(json.dumps(clean), encoding="utf-8")
            res_clean = cwo.audit_work_outputs(root, scope="active")
            self.assertTrue(res_clean["passed"], f"Clean Phase 25 fixture failed: {res_clean['errors']}")

            assert scr_fp is not None
            scr_fp.write_text(
                "import csv\n"
                "from pathlib import Path\n"
                "OVL_CSV = Path('registries/cohort_overlap_map.csv')\n"
                "def build(mut_s):\n"
                "    out = []\n"
                "    with open(OVL_CSV, 'rt', encoding='utf-8') as fh:\n"
                "        for row in csv.DictReader(fh):\n"
                "            if 'BARRETTO' in str(row.get('cluster_id') or ''):\n"
                "                out.append(row.get('overlap_note', ''))\n"
                "    geno = 'C9orf72' if 'c9orf72' in mut_s else 'Non_C9_SOD1'\n"
                "    return {'out': out, 'geno': geno, 'has_retraction_notice': False}\n",
                encoding="utf-8",
            )
            bad = copy.deepcopy(clean)
            bad["governance_state"] = "HANDOFF_TO_WAVE4_TIER_A_BALLOT_STRONG_PK_LOW_LIABILITY_ZERO_HUMAN_ALS_GENETICS_UNPROVEN"
            out_fp.write_text(json.dumps(bad), encoding="utf-8")
            errs = cwo.audit_work_outputs(root, scope="active")["errors"]
            for tag in (
                "REGISTRY_CSV_NONEXISTENT_COL_REF",
                "HARDCODED_RETRACTION_FALSE_LITERAL",
                "NAIVE_GENOTYPE_SUBSTRING_MATCH",
                "OVERLONG_PSEUDO_ENUM_IN_WORK_JSON",
            ):
                self.assertTrue(any(tag in e for e in errs), f"Missing {tag} in {errs}")

    def test_phase25_wave2_retrospective_gates(self) -> None:
        """Verify Phase 25 Wave 2 CWO gates catch post-selection GWAS BH-FDR, below-floor CPM ratios, and toy liability scores."""
        with tempfile.TemporaryDirectory() as td:
            root, out_fp, _, payload = make_clean_work_repo(
                Path(td),
                phase="phase25_w2_demo",
                output_name="wave2_demo.json",
                script_name="02b_demo.py",
            )
            clean = copy.deepcopy(payload)
            clean["gwas_locus"] = {"raw_min_p_in_window": 0.0012, "p_bonf_window_variants": 0.35}
            clean["yadav_tia1"] = {"microglia_cpm": 0.19, "motoneurons_cpm": 0.0, "micro_to_mn_cpm_ratio": None}
            clean["safety_canonical"] = {
                "overall_liability_score": 45.0,
                "dimensions": {"dim1_genetic_constraint": {"points": 20}},
            }
            out_fp.write_text(json.dumps(clean), encoding="utf-8")
            res_clean = cwo.audit_work_outputs(root, scope="active")
            self.assertTrue(res_clean["passed"], f"Clean Wave 2 fixture failed: {res_clean['errors']}")

            bad = copy.deepcopy(clean)
            bad["gwas_locus"]["q_bh_panel"] = 0.04
            bad["yadav_tia1"]["micro_to_mn_cpm_ratio"] = 19.0
            bad["tia1_toy_block"] = {"tia1_liability_score": 80.3, "note": "ad-hoc single-gene score"}
            out_fp.write_text(json.dumps(bad), encoding="utf-8")
            errs = cwo.audit_work_outputs(root, scope="active")["errors"]
            for tag in (
                "POST_SELECTION_GWAS_BH_FDR",
                "BELOW_FLOOR_CPM_RATIO",
                "UNGROUNDED_AD_HOC_LIABILITY_SCORE",
            ):
                self.assertTrue(any(tag in e for e in errs), f"Missing {tag} in {errs}")

    def test_phase25_wave3_retrospective_gates(self) -> None:
        """Verify Phase 25 Wave 3 CWO gates catch prose null fallback leaks, missing pub_types, and unlabeled preprint DOIs."""
        with tempfile.TemporaryDirectory() as td:
            root, out_fp, _, payload = make_clean_work_repo(
                Path(td),
                phase="phase25_w3_demo",
                output_name="wave3_demo.json",
                script_name="03a_demo.py",
            )
            clean = copy.deepcopy(payload)
            for cv in clean["citations_verified"].values():
                if isinstance(cv, dict):
                    cv["pub_types"] = ["Journal Article"]
            clean["preprint_watch"] = {
                "doi": "10.64898/2026.12.07.26355857",
                "preprint_status": "UNREFEREED_PREPRINT",
                "summary": "Pan ST7 plasma risk P=0.189.",
            }
            out_fp.write_text(json.dumps(clean), encoding="utf-8")
            res_clean = cwo.audit_work_outputs(root, scope="active")
            self.assertTrue(res_clean["passed"], f"Clean Wave 3 fixture failed: {res_clean['errors']}")

            bad = copy.deepcopy(clean)
            for cv in bad["citations_verified"].values():
                if isinstance(cv, dict):
                    cv.pop("pub_types", None)
            bad["preprint_watch"] = {
                "doi": "10.64898/2026.12.07.26355857",
                "summary": "Pan ST7 plasma risk P=null.",
            }
            out_fp.write_text(json.dumps(bad), encoding="utf-8")
            errs = cwo.audit_work_outputs(root, scope="active")["errors"]
            for tag in (
                "PROSE_NULL_FALLBACK_LEAK",
                "CITATION_MISSING_PUB_TYPES",
                "UNLABELED_PREPRINT_DOI",
            ):
                self.assertTrue(any(tag in e for e in errs), f"Missing {tag} in {errs}")

    def test_phase25_wave4_retrospective_gates(self) -> None:
        """Verify Phase 25 Wave 4 CWO gates catch evaluate_candidate_ballot_row carve-outs, uncited synthesis PMIDs, and mislabeled AAIC abstracts."""
        with tempfile.TemporaryDirectory() as td:
            root, out_fp, scr_fp, payload = make_clean_work_repo(
                Path(td),
                phase="phase25_w4_demo",
                output_name="wave4_demo_synthesis_and_ballot.json",
                script_name="04a_demo.py",
                script_src=(
                    "from carbon_als.io_guards import evaluate_candidate_ballot_row\n"
                    "def main(genes, mods, mn_flags):\n"
                    "    out = {}\n"
                    "    for sym in genes:\n"
                    "        postmortem_mn_ok = bool(mn_flags[sym] and 'restoration' in mods[sym])\n"
                    "        out[sym] = evaluate_candidate_ballot_row(\n"
                    "            candidate=sym,\n"
                    "            modality=mods[sym],\n"
                    "            gwas_p=1e-9,\n"
                    "            replication_same_sign=True,\n"
                    "            ld_or_mhc_resolved=True,\n"
                    "            plof_polarity_concordant=True,\n"
                    "            cns_beta=-0.3,\n"
                    "            cns_p=0.01,\n"
                    "            splice_or_stoichiometry_consistent=postmortem_mn_ok,\n"
                    "            safety_and_oe_controls_clear=True,\n"
                    "            primary_source_verified_open=True,\n"
                    "        )\n"
                    "    return out\n"
                ),
            )
            clean = copy.deepcopy(payload)
            for cv in clean["citations_verified"].values():
                if isinstance(cv, dict):
                    cv["pub_types"] = ["Journal Article"]
            clean["citations_verified"]["PubMed_35750034"] = {
                "pmid": "35750034",
                "first_author": "Hu M",
                "year": 2022,
                "pubdate": "2022 Jun",
                "journal": "Cell",
                "doi": "10.1016/j.cell.2022.05.021",
                "title": "TMEM175 LyPAP channel",
                "pub_types": ["Journal Article"],
            }
            clean["citations_verified"]["PubMed_43184217"] = {
                "pmid": "43184217",
                "first_author": "Demo A",
                "year": 2026,
                "pubdate": "2026 Dec",
                "journal": "Alzheimers Dement",
                "doi": "10.1002/alz71966_006083",
                "title": "WRAP CSF HDGFL2 abstract",
                "pub_types": ["Conference Abstract Supplement"],
                "doc_class_3tier": "CONFERENCE_ABSTRACT_ONLY",
            }
            clean["module2_summary"] = {
                "text": "Hu 2022 (PubMed 35750034) and AAIC abstract (PubMed 43184217); erratum PubMed 29451032 and deleted PubMed 43168363 reconciled.",
            }
            clean["module4_citation_delta"] = {
                "errata": [{"erratum_pmid": "29451032"}],
                "phase25_deleted_or_unreleased_ncbi_uid_reconciled": {"pubmed_id_numeric": "43168363"},
            }
            out_fp.write_text(json.dumps(clean), encoding="utf-8")
            res_clean = cwo.audit_work_outputs(root, scope="active")
            self.assertTrue(res_clean["passed"], f"Clean Wave 4 fixture failed: {res_clean['errors']}")

            assert scr_fp is not None
            scr_fp.write_text(
                "from carbon_als.io_guards import evaluate_candidate_ballot_row\n"
                "def main(genes, mods):\n"
                "    out = {}\n"
                "    for sym in genes:\n"
                "        splice_ok = (sym == 'TMEM175')\n"
                "        out[sym] = evaluate_candidate_ballot_row(\n"
                "            candidate=sym,\n"
                "            modality=mods[sym],\n"
                "            replication_same_sign=(sym == 'RILP'),\n"
                "            splice_or_stoichiometry_consistent=splice_ok,\n"
                "        )\n"
                "    return out\n",
                encoding="utf-8",
            )
            bad = copy.deepcopy(clean)
            bad["citations_verified"]["PubMed_43184217"]["pub_types"] = ["Journal Article"]
            bad["module2_summary"]["text"] += " MERIDIAN (PubMed 43183117) missing from citations_verified."
            out_fp.write_text(json.dumps(bad), encoding="utf-8")
            errs = cwo.audit_work_outputs(root, scope="active")["errors"]
            for tag in (
                "HARDCODED_CANDIDATE_BALLOT_BRANCH",
                "SYNTHESIS_PROSE_PMID_MISSING_FROM_CV",
                "CONFERENCE_ABSTRACT_MISLABELED_JOURNAL_ARTICLE",
            ):
                self.assertTrue(any(tag in e for e in errs), f"Missing {tag} in {errs}")

    def test_phase27_fastq_ena_and_spearman_gates(self) -> None:
        """Verify Phase 27+ & exploratory ENA AST, small-N Spearman exact-floor, and FASTQ hygiene gates."""
        with tempfile.TemporaryDirectory() as td:
            root, out_fp, scr_fp, payload = make_clean_work_repo(
                Path(td),
                phase="phase27_fastq_demo",
                output_name="fastq_demo.json",
                script_name="01_fetch_demo.py",
                script_src=(
                    "from carbon_als.public_apis import filter_ena_rnaseq_runs, pick_ena_fastq_url\n"
                    "URL = 'https://www.ebi.ac.uk/ena/portal/api/filereport'\n"
                    "def run(rows):\n"
                    "    kept, _ = filter_ena_rnaseq_runs(rows)\n"
                    "    return [pick_ena_fastq_url(r['fastq_ftp'], r['library_layout']) for r in kept]\n"
                ),
            )
            clean = copy.deepcopy(payload)
            for cv in clean["citations_verified"].values():
                if isinstance(cv, dict):
                    cv["pub_types"] = ["Journal Article"]
            # Valid 4-decimal rounded exact two-sided Spearman at n=3 (2/6=0.333333 -> 0.3333) & n=5 (2/120=0.0167)
            clean["spearman_n3_rounded"] = {"rho": 1.0, "p": 0.3333, "n_pairs": 3}
            clean["spearman_n5_exact"] = {"rho": 1.0, "p_exact": 0.0167, "n_pairs": 5}
            clean["spearman_n4_onesided"] = {"rho": 1.0, "p_one_sided": 0.0417, "n_pairs": 4}
            # Clean FASTQ slice records (one with nested read_len_mean, one with sibling read_len_mean + exempt enum)
            clean["runs"] = {
                "illumina_1": {
                    "run_accession": "SRR111",
                    "slice_sha256": "abc123",
                    "n_reads_total": 500000,
                    "library_hygiene": {"adapter_dimer_frac": 0.01, "n_chroms_hit": 23, "read_len_mean": 150.0},
                    "mollicute_rpm": 4.0,
                },
                "ont_1": {
                    "run_accession": "SRR222",
                    "slice_sha256": "def456",
                    "reads_screened": 100000,
                    "read_len_mean": 820.0,
                    "library_hygiene": {"adapter_frac": 0.0, "n_chroms_hit_30k": 22},
                    "mollicute_screen_exempt_reason": "nanopore_direct_rna",
                },
            }
            # Bare ENA metadata manifest (no reads_screened/n_reads_total) must NEVER trigger Gate 3
            clean["ena_manifest"] = [{"run_accession": "SRR333", "slice_mb": 45, "fastq_ftp": "ftp.sra.ebi.ac.uk/x"}]
            out_fp.write_text(json.dumps(clean), encoding="utf-8")
            res_clean = cwo.audit_work_outputs(root, scope="active")
            self.assertTrue(res_clean["passed"], f"Clean Phase 27 FASTQ fixture failed: {res_clean['errors']}")

            # Mutate script (variable-assigned ftps[0] + omitted library_strategy/source) & JSON (below floor + missing hygiene)
            assert scr_fp is not None
            scr_fp.write_text(
                "URL = 'https://www.ebi.ac.uk/ena/portal/api/filereport'\n"
                "def download_one(r):\n"
                "    ftps = r['fastq_ftp'].split(';')\n"
                "    fastq_url = 'https://' + ftps[0]\n"
                "    return fastq_url\n",
                encoding="utf-8",
            )
            bad = copy.deepcopy(clean)
            bad["spearman_n5_asymp"] = {"rho": 1.0, "p": 1.4e-24, "n_pairs": 5}
            bad["spearman_n10_zero"] = {"rho": 1.0, "p_two_sided": 0.0, "n_pairs": 10}
            bad["runs"]["illumina_bad"] = {
                "run_accession": "SRR999",
                "slice_sha256": "zzz999",
                "n_reads_total": 400000,
            }
            out_fp.write_text(json.dumps(bad), encoding="utf-8")
            errs = cwo.audit_work_outputs(root, scope="active")["errors"]
            for tag in (
                "ENA_BLIND_FASTQ_FTP_INDEX0",
                "ENA_UNFILTERED_RNASEQ_STRATEGY",
                "SMALL_N_SPEARMAN_BELOW_EXACT_FLOOR",
                "FASTQ_AUDIT_MISSING_HYGIENE",
            ):
                self.assertTrue(any(tag in e for e in errs), f"Missing {tag} in {errs}")

            # Verify identical enforcement inside audit_exploratory_dir (covers work/wave_* directories!)
            exp_res = cwo.audit_exploratory_dir(root, root / "work" / "phase27_fastq_demo")
            self.assertFalse(exp_res["passed"])
            for tag in (
                "ENA_BLIND_FASTQ_FTP_INDEX0",
                "ENA_UNFILTERED_RNASEQ_STRATEGY",
                "SMALL_N_SPEARMAN_BELOW_EXACT_FLOOR",
                "FASTQ_AUDIT_MISSING_HYGIENE",
            ):
                self.assertTrue(any(tag in e for e in exp_res["errors"]), f"Missing exploratory {tag} in {exp_res['errors']}")

    def test_rule3_unproven_untested_sensitivity_ceiling_clause(self) -> None:
        """Honest Rule-3 UNPROVEN_UNTESTED sensitivity ceilings pass without faking published_benchmark_passed=True,
        while any incomplete or contradictory published_benchmark_passed=False payload still fails closed."""
        with tempfile.TemporaryDirectory() as td:
            root, out_fp, _, payload = make_clean_work_repo(
                Path(td),
                phase="phase29_raw_read_demo",
                output_name="w1_ceiling_demo.json",
            )
            # 1. Valid Rule-3 honest sensitivity-ceiling quarantine MUST PASS
            honest = copy.deepcopy(payload)
            for cv in honest["citations_verified"].values():
                cv["pub_types"] = ["Journal Article"]
            honest["published_benchmark_passed"] = False
            honest["calibration_gate"] = {
                "synthetic_self_test_passed": True,
                "published_benchmark_passed": False,
                "epistemic_verdict": "UNPROVEN_UNTESTED_POISSON_DEPTH_FLOOR",
                "discriminating_upgrade_if_uncalibrated": "Upgrade from 1.8M-read slices to >=60M full reads per arm with RNase-R enrichment.",
            }
            out_fp.write_text(json.dumps(honest), encoding="utf-8")
            res_ok = cwo.audit_work_outputs(root, scope="active")
            self.assertTrue(res_ok["passed"], f"Honest Rule-3 sensitivity ceiling should pass: {res_ok['errors']}")

            # 2. Abuse case A: synthetic_self_test_passed=False -> MUST FAIL
            bad_a = copy.deepcopy(honest)
            bad_a["calibration_gate"]["synthetic_self_test_passed"] = False
            out_fp.write_text(json.dumps(bad_a), encoding="utf-8")
            self.assertTrue(any("MISSING_CALIBRATION_GATE" in e for e in cwo.audit_work_outputs(root, scope="active")["errors"]))

            # 3. Abuse case B: non-UNPROVEN_UNTESTED verdict -> MUST FAIL
            bad_b = copy.deepcopy(honest)
            bad_b["calibration_gate"]["epistemic_verdict"] = "FALSIFIED_CLINICAL"
            out_fp.write_text(json.dumps(bad_b), encoding="utf-8")
            self.assertTrue(any("MISSING_CALIBRATION_GATE" in e for e in cwo.audit_work_outputs(root, scope="active")["errors"]))

            # 4. Abuse case C: missing or short (<30 char) discriminating upgrade -> MUST FAIL
            bad_c = copy.deepcopy(honest)
            bad_c["calibration_gate"]["discriminating_upgrade_if_uncalibrated"] = "Need more data."
            out_fp.write_text(json.dumps(bad_c), encoding="utf-8")
            self.assertTrue(any("MISSING_CALIBRATION_GATE" in e for e in cwo.audit_work_outputs(root, scope="active")["errors"]))

            # 5. Abuse case D: contradictory root published_benchmark_passed=True -> MUST FAIL
            bad_d = copy.deepcopy(honest)
            bad_d["published_benchmark_passed"] = True
            out_fp.write_text(json.dumps(bad_d), encoding="utf-8")
            self.assertTrue(any("MISSING_CALIBRATION_GATE" in e for e in cwo.audit_work_outputs(root, scope="active")["errors"]))

    def test_phase29_wave4_retrospective_hardening_gates(self) -> None:
        """Verify CP_BENCHMARK_ROLLUP_MISMATCH (wave-scoped), ZERO_MARGINAL_HALDANE_OR, consolidated
        family-aware/bool-safe BH-FDR monotonicity, and Wave 5+ AST FLOAT_PVAL_OR_TRUTHY_FALLBACK."""
        with tempfile.TemporaryDirectory() as td:
            root, out_fp, scr_fp, payload = make_clean_work_repo(
                Path(td),
                phase="phase29_raw_read_demo",
                output_name="w4_p20_demo.json",
                script_name="30a_wave5_demo.py",
                script_src=(
                    "def score(row, p_val, upf1_pct):\n"
                    "    parsed = float(row.get('p_val') or 1.0)\n"
                    "    pct = upf1_pct or 0.0\n"
                    "    safe_p = p_val if p_val is not None else 1.0\n"
                    "    return parsed, pct, safe_p\n"
                    "def _self_test_helper(p_val):\n"
                    "    return p_val or 1.0\n"
                ),
            )
            # Clean multi-wave outputs: cp0=True alongside w4_p20=False (honest Rule-3 ceiling) MUST PASS!
            clean_w4 = copy.deepcopy(payload)
            for cv in clean_w4["citations_verified"].values():
                cv["pub_types"] = ["Journal Article"]
            clean_w4["published_benchmark_passed"] = False
            clean_w4["calibration_gate"] = {
                "synthetic_self_test_passed": True,
                "published_benchmark_passed": False,
                "epistemic_verdict": "UNPROVEN_UNTESTED_SAMPLE_FLOOR",
                "discriminating_upgrade_if_uncalibrated": "Expand cohort from 5 to >=30 matched pairs across independent biobanks.",
            }
            # Zero-marginal Fisher with clean null Haldane/exact OR + self_test exempt
            clean_w4["fisher_zero_clean"] = {
                "table_2x2": [[0, 0], [4, 8]],
                "odds_ratio_exact": None,
                "odds_ratio_haldane": None,
                "ci95_haldane": None,
                "p_fisher_two_sided": 1.0,
            }
            clean_w4["self_test_zero_exempt"] = {
                "table_2x2": [[0, 0], [4, 8]],
                "odds_ratio_haldane": 1.8889,
            }
            # Family-aware + stem-aware + bool-safe + metadata-safe BH-FDR dict MUST PASS!
            clean_w4["bh_clean"] = {
                "auto_fisher_p": 0.01,
                "auto_bh_fdr": 0.05,
                "fusion_fisher_p": 0.90,
                "fusion_bh_fdr": 0.95,
                "bh_fdr_passed": False,
                "bh_fdr_n_hits": 0,
                "core16_m_tested_for_bh_fdr": 13,
                "spearman_p": 0.25,
                "continuous_nf_hc3_ols": {"p_hc3": 0.004},
                "continuous_nf_bh_fdr": 0.03,
            }
            out_fp.write_text(json.dumps(clean_w4), encoding="utf-8")

            # Sibling cp0 summary (wave 0 = True) must NOT collide with w4_p20 (wave 4 = False)!
            cp0 = copy.deepcopy(payload)
            for cv in cp0["citations_verified"].values():
                cv["pub_types"] = ["Journal Article"]
            cp0["published_benchmark_passed"] = True
            cp0["calibration_gate"] = {"synthetic_self_test_passed": True, "published_benchmark_passed": True}
            (out_fp.parent / "cp0_hostile_audit_summary.json").write_text(json.dumps(cp0), encoding="utf-8")

            # Legacy Wave 4 script (28_wave4_legacy.py) with `or 1.0` stays exempt from Wave 5+ AST gate
            (out_fp.parent.parent / "scripts" / "28_wave4_legacy.py").write_text(
                "def legacy(p_val):\n    return p_val or 1.0\n",
                encoding="utf-8",
            )
            res_ok = cwo.audit_work_outputs(root, scope="active")
            self.assertTrue(res_ok["passed"], f"Clean Phase 29 hardening fixture failed: {res_ok['errors']}")

            # Now inject ALL 4 defect classes
            assert scr_fp is not None
            scr_fp.write_text(
                "def bad_score(p_fisher, res):\n"
                "    a = p_fisher or 1.0\n"
                "    b = res.get('bh_fdr') or 1.0\n"
                "    return a, b\n",
                encoding="utf-8",
            )
            bad_w4 = copy.deepcopy(clean_w4)
            bad_w4["fisher_zero_bad"] = {
                "table_2x2": [[0, 0], [4, 8]],
                "odds_ratio_haldane": 1.8889,
                "ci95_haldane": [0.03, 108.0],
            }
            bad_w4["bh_bad"] = {
                "auto_fisher_p": 0.25,
                "auto_bh_fdr": 0.10,
                "fusion_fisher_p": 0.01,
            }
            out_fp.write_text(json.dumps(bad_w4), encoding="utf-8")

            # Wave 4 summary claiming published_benchmark_passed=True while w4_p20 is False -> MUST FAIL!
            cp4_bad = copy.deepcopy(cp0)
            cp4_bad["empirical_benchmarks_by_moonshot"] = {"w4_p20": False}
            (out_fp.parent / "cp4_hostile_audit_summary.json").write_text(json.dumps(cp4_bad), encoding="utf-8")

            errs = cwo.audit_work_outputs(root, scope="active")["errors"]
            for tag in (
                "CP_BENCHMARK_ROLLUP_MISMATCH",
                "ZERO_MARGINAL_HALDANE_OR",
                "BH_FDR_LESS_THAN_P",
                "FLOAT_PVAL_OR_TRUTHY_FALLBACK",
            ):
                self.assertTrue(any(tag in e for e in errs), f"Missing {tag} in {errs}")

            # Verify identical enforcement inside audit_exploratory_dir (--dir mode)
            exp_res = cwo.audit_exploratory_dir(root, root / "work" / "phase29_raw_read_demo")
            self.assertFalse(exp_res["passed"])
            for tag in (
                "CP_BENCHMARK_ROLLUP_MISMATCH",
                "ZERO_MARGINAL_HALDANE_OR",
                "BH_FDR_LESS_THAN_P",
                "FLOAT_PVAL_OR_TRUTHY_FALLBACK",
            ):
                self.assertTrue(any(tag in e for e in exp_res["errors"]), f"Missing exploratory {tag} in {exp_res['errors']}")

    def test_pre_wave6b_all_null_small_n_fdr_and_preprint_server_gates(self) -> None:
        """Verify consolidated dict-table all-null (>=5 rows w/ scalar siblings), small-N FDR floor, and preprint server gates."""
        with tempfile.TemporaryDirectory() as td:
            root, out_fp, _, payload = make_clean_work_repo(
                Path(td),
                phase="phase29_raw_read_w6b_demo",
                output_name="w6b_demo.json",
                script_name="40_w6b_demo.py",
                script_src="def run():\n    return True\n",
            )
            clean = copy.deepcopy(payload)
            clean["citations_verified"] = {
                "klimovski2026": {
                    "pmid": None,
                    "doi": "10.64898/2026.07.20.26354798",
                    "title": "Circulating protein profiling in ALS",
                    "first_author": "Klimovski H",
                    "journal": "medRxiv (preprint)",
                    "pubdate": "2026-07-23",
                    "year": 2026,
                    "pub_types": [],
                    "is_preprint": True,
                    "preprint_server": "medRxiv",
                },
                "upgraded_vor": {
                    "pmid": "34873335",
                    "doi": "10.1038/s41588-021-00973-1",
                    "title": "Common and rare variant association analyses in amyotrophic lateral sclerosis",
                    "first_author": "van Rheenen W",
                    "journal": "Nat Genet",
                    "pubdate": "2021 Dec",
                    "year": 2021,
                    "pub_types": ["Journal Article"],
                    "is_preprint": False,
                    "preprint_server": "medRxiv",
                    "peer_reviewed_journal_doi": "10.1038/s41588-021-00973-1",
                },
            }
            clean["body_refs"] = ["Klimovski", "van Rheenen", "34873335"]
            # Clean 5-row dict table with scalar sibling + conditionally null underpowered stat columns MUST PASS
            clean["regions_clean"] = {
                "n_regions": 5,
                **{
                    f"reg_{i}": {
                        "af": 0.31,
                        "status": "UNDERPOWERED_N_LT_2",
                        "welch_p": None,
                        "mde80": None,
                        "is_exact": False,
                        "exact_perm_p": None,
                    }
                    for i in range(5)
                },
            }
            clean["small_n_clean"] = {
                "min_possible_p": 0.0556,
                "p_primary": 0.0556,
                "bh_fdr_q": 0.50,
            }
            out_fp.write_text(json.dumps(clean), encoding="utf-8")
            # Lock the PMID referenced in upgraded_vor
            lock_fp = root / "schemas" / "verified_citations_lock.json"
            lock_obj = json.loads(lock_fp.read_text(encoding="utf-8"))
            lock_obj["pmids"]["34873335"] = {
                "title": "Common and rare variant association analyses in amyotrophic lateral sclerosis",
                "doi": "10.1038/s41588-021-00973-1",
                "first_author": "van Rheenen W",
                "journal": "Nat Genet",
                "pubdate": "2021 Dec",
                "year": 2021,
            }
            lock_fp.write_text(json.dumps(lock_obj), encoding="utf-8")

            ok_w = cwo.audit_work_outputs(root, scope="active")
            self.assertTrue(ok_w["passed"], f"Clean Pre-Wave-6B fixture failed: {ok_w['errors']}")
            ok_d = cwo.audit_exploratory_dir(root, root / "work" / "phase29_raw_read_w6b_demo")
            self.assertTrue(ok_d["passed"], f"Clean exploratory fixture failed: {ok_d['errors']}")

            # Inject all 3 defect classes: (1) 5-row dict w/ scalar sibling & all-null maf_nygc,
            # (2) small-N parametric FDR < 0.05 below min_possible_p >= 0.05 (direct & nested),
            # (3) medRxiv server contradicting bioRxiv journal + Research Square DOI labeled bioRxiv.
            bad = copy.deepcopy(clean)
            bad["regions_clean"] = {
                "n_regions": 5,
                **{f"reg_{i}": {"af": 0.31, "maf_nygc": None} for i in range(5)},
            }
            bad["small_n_bad_flat"] = {"min_possible_p": 0.0556, "welch_p": 1e-5, "bh_fdr_q": 0.0001}
            bad["small_n_bad_nested"] = {"perm": {"min_possible_p": 0.05}, "fdr_q": 0.02}
            bad["citations_verified"]["klimovski2026"]["journal"] = "bioRxiv (preprint)"
            bad["citations_verified"]["rs_bad"] = {
                "pmid": None,
                "doi": "10.21203/rs.3.rs-999/v1",
                "title": "Research Square study",
                "first_author": "Tester A",
                "journal": "bioRxiv (preprint)",
                "pubdate": "2026-01-01",
                "year": 2026,
                "pub_types": [],
                "is_preprint": True,
            }
            bad["body_refs"].append("Tester")
            out_fp.write_text(json.dumps(bad), encoding="utf-8")

            errs_w = cwo.audit_work_outputs(root, scope="active")["errors"]
            errs_d = cwo.audit_exploratory_dir(root, root / "work" / "phase29_raw_read_w6b_demo")["errors"]
            for mode_lbl, errs in (("work", errs_w), ("--dir", errs_d)):
                for tag in (
                    "ALL_NULL_EMITTED_COLUMN",
                    "SMALL_N_PARAMETRIC_FDR_BELOW_PERM_FLOOR",
                    "PREPRINT_SERVER_LABEL_MISMATCH",
                ):
                    self.assertTrue(any(tag in e for e in errs), f"[{mode_lbl}] Missing {tag} in {errs}")

    def test_post_wave6b_outputs_expand_ftp_ast_sentinel_and_synthesis_gates(self) -> None:
        """Verify safe --dir .../outputs expansion, AST FTP check, L4940 cp* staleness exemption,
        FAILED_BENCHMARK_PROMOTED_IN_SYNTHESIS, SYNTHESIS_CP_SELF_INCLUSION_OR_NULL_CHECKS, and SINGLE_EXON_SENTINEL_STRING_LEAK."""
        with tempfile.TemporaryDirectory() as td:
            root, out_fp, scr_fp, payload = make_clean_work_repo(
                Path(td),
                phase="phase29_raw_read_w6b_post",
                output_name="w6b_leaf_demo.json",
                script_name="40_w6b_clean.py",
                script_src=(
                    '"""Docstring mentioning ftp://ftp.example.org/ignored.gz."""\n'
                    "def _self_test_ftp():\n"
                    '    return "ftp://ftp.test.org/file.gz"\n'
                    "def check_src(src):\n"
                    '    return "ftp://" in src\n'
                ),
            )
            pdir = out_fp.parent.parent
            # Legacy Wave 0-4 script in phase29_* with `or 1.0` must stay exempt in --dir mode too
            (pdir / "scripts" / "04_legacy_w0.py").write_text(
                "def legacy(p_val):\n    return p_val or 1.0\n",
                encoding="utf-8",
            )
            (pdir / "cache").mkdir(exist_ok=True)
            (pdir / "cache" / "ok_cache.json").write_text('{"ok": true}\n', encoding="utf-8", newline="\n")

            clean_leaf = copy.deepcopy(payload)
            for cv in clean_leaf["citations_verified"].values():
                cv["pub_types"] = ["Journal Article"]
            clean_leaf["_meta"]["generated_utc"] = "2026-12-21T10:00:00Z"
            clean_leaf["published_benchmark_passed"] = False
            clean_leaf["calibration_gate"] = {
                "synthetic_self_test_passed": True,
                "published_benchmark_passed": False,
                "epistemic_verdict": "UNPROVEN_UNTESTED_SAMPLE_FLOOR",
                "discriminating_upgrade_if_uncalibrated": "Expand to >=30 independent human donors across biobanks.",
            }
            clean_leaf["offtarget_clean"] = "SOX2(spliced:2mm,d=NA_SINGLE_EXON,pLI=0.99); CNTNAP2(premRNA:1mm,d=1250000nt)"
            clean_leaf["self_test_sentinel_exempt"] = "999999nt synthetic sentinel test"
            out_fp.write_text(json.dumps(clean_leaf) + "\n", encoding="utf-8", newline="\n")

            # Clean synthesis referencing prior-wave cp6a + negative CONFIRMED_NULL on failed leaf MUST PASS
            clean_synth = copy.deepcopy(payload)
            for cv in clean_synth["citations_verified"].values():
                cv["pub_types"] = ["Journal Article"]
            clean_synth["_meta"]["generated_utc"] = "2026-12-21T10:05:00Z"
            clean_synth["source_leaves"] = ["w6b_leaf_demo.json", "cp6a_hostile_audit_summary.json"]
            clean_synth["task_rollups"] = {
                "demo": {
                    "leaf_file": "w6b_leaf_demo.json",
                    "published_benchmark_passed": False,
                    "verdict": "CONFIRMED_NULL_SENSITIVITY_CEILING",
                }
            }
            (out_fp.parent / "w6b_synthesis_summary.json").write_text(json.dumps(clean_synth) + "\n", encoding="utf-8", newline="\n")

            # Newer cp6b_hostile_audit_summary.json MUST NOT trigger STALE_SYNTHESIS_OLDER_THAN_LEAF (L4940 fix!)
            clean_cp = copy.deepcopy(payload)
            for cv in clean_cp["citations_verified"].values():
                cv["pub_types"] = ["Journal Article"]
            clean_cp["_meta"]["generated_utc"] = "2026-12-21T10:10:00Z"
            clean_cp["published_benchmark_passed"] = False
            clean_cp["calibration_gate"] = {
                "synthetic_self_test_passed": True,
                "published_benchmark_passed": False,
                "epistemic_verdict": "UNPROVEN_UNTESTED_SAMPLE_FLOOR",
                "discriminating_upgrade_if_uncalibrated": "Expand to >=30 independent human donors across biobanks.",
            }
            (out_fp.parent / "cp6b_hostile_audit_summary.json").write_text(json.dumps(clean_cp) + "\n", encoding="utf-8", newline="\n")

            # 1. Clean run via BOTH audit_work_outputs and --dir .../outputs auto-expansion
            res_w = cwo.audit_work_outputs(root, scope="active")
            self.assertTrue(res_w["passed"], f"Clean work audit failed: {res_w['errors']}")
            res_exp = cwo.audit_exploratory_dir(root, out_fp.parent)
            self.assertTrue(res_exp["passed"], f"Auto-expanded --dir outputs failed: {res_exp['errors']}")
            self.assertTrue(res_exp["auto_expanded_from_outputs"])
            self.assertEqual(res_exp["n_scripts_checked"], 2)
            self.assertEqual(res_exp["n_caches_checked"], 1)

            # 2. --outputs-only opts out of parent expansion
            res_only = cwo.audit_exploratory_dir(root, out_fp.parent, outputs_only=True)
            self.assertTrue(res_only["passed"])
            self.assertFalse(res_only["auto_expanded_from_outputs"])
            self.assertEqual(res_only["n_scripts_checked"], 0)

            # 3. Top-level <root>/outputs MUST NOT hijack <root>/scripts!
            (root / "scripts").mkdir(exist_ok=True)
            (root / "scripts" / "repo_script.py").write_text("x = 'ftp://ftp.bad.org/a.gz'\n", encoding="utf-8", newline="\n")
            (root / "outputs").mkdir(exist_ok=True)
            (root / "outputs" / "tiny.json").write_text('{"ok": true}\n', encoding="utf-8", newline="\n")
            res_root_out = cwo.audit_exploratory_dir(root, root / "outputs")
            self.assertFalse(res_root_out["auto_expanded_from_outputs"])
            self.assertEqual(res_root_out["n_scripts_checked"], 0)

            # 4. Inject all new defect classes
            assert scr_fp is not None
            scr_fp.write_text(
                "def bad_urls(host):\n"
                '    u1 = "ftp://ftp.sra.ebi.ac.uk/vol1/a.fastq.gz"\n'
                '    u2 = f"ftp://{host}/b.fastq.gz"\n'
                '    u3 = "ftp://" + host\n'
                "    return u1, u2, u3\n",
                encoding="utf-8",
                newline="\n",
            )
            bad_leaf = copy.deepcopy(clean_leaf)
            bad_leaf["offtarget_bad"] = "SOX2(spliced:2mm,d=999999nt,pLI=0.99)"
            out_fp.write_text(json.dumps(bad_leaf) + "\n", encoding="utf-8", newline="\n")

            bad_synth = copy.deepcopy(clean_synth)
            bad_synth["source_leaves"].append("cp6b_hostile_audit_summary.json")
            bad_synth["cp_audit_summary"] = {"checks_passed": None, "total_checks": 9}
            bad_synth["task_rollups"]["demo"]["verdict"] = "PORTFOLIO_UPGRADE_CANDIDATE"
            (out_fp.parent / "w6b_synthesis_summary.json").write_text(json.dumps(bad_synth) + "\n", encoding="utf-8", newline="\n")

            errs_w = cwo.audit_work_outputs(root, scope="active")["errors"]
            errs_d = cwo.audit_exploratory_dir(root, out_fp.parent)["errors"]
            for tag in (
                "SINGLE_EXON_SENTINEL_STRING_LEAK",
                "FAILED_BENCHMARK_PROMOTED_IN_SYNTHESIS",
                "SYNTHESIS_CP_SELF_INCLUSION_OR_NULL_CHECKS",
            ):
                self.assertTrue(any(tag in e for e in errs_w), f"[work] Missing {tag} in {errs_w}")
                self.assertTrue(any(tag in e for e in errs_d), f"[--dir] Missing {tag} in {errs_d}")
            ftp_errs = [e for e in errs_d if "FTP_URL_IN_SCRIPT" in e]
            self.assertEqual(len(ftp_errs), 3, f"Expected 3 AST FTP catches (Constant, JoinedStr, BinOp), got {ftp_errs}")


if __name__ == "__main__":
    unittest.main()
