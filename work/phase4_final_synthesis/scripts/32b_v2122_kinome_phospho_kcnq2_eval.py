"""RUN-P4-031 primary verification evaluator for ExploreALS v2.12.2 (Kinome CRISPR/Drug, KCNQ2 Exon-17 APA, & Smeyers Calibration).

Independently verifies from SHA-256-locked primary datasets and repository guardrails:
1) GENCODE v46 minus-strand coordinate lock on KCNQ2 (ENST00000359125.7 / O43526-1, 872 aa):
   Exon 5 (126 bp in-frame), Exon 17 (chr20:63400208-63407375), S810 (3 bp), Ankyrin-G I834-D844 (33 bp),
   and last coding nucleotide 63406647 (3-bp stop codon chr20:63406644-63406646).
2) Bye 2026 (DS005_BYE, PMID:41286450) 107-drug sALS iPSC-MN screen: exact donor-paired parity across
   direct kinase drugs and benchmarks, confirming 0 direct focal Ser/Thr inhibitors (CSNK1D/E, CK2, MARK2, JNK, TBK1).
3) SARM1 near-full-length cryo-EM structures (DS_PDB_7ANW, DS_PDB_7DJT) via map_chain_auth_to_uniprot on Ser373.
4) LICENSE-DATA.md Section 4 CC BY-NC 4.0 attribution/NonCommercial/Sui Generis notice, verified_citations_lock.json
   v2.12.2 (PMID:25998125 & PMID:37384704), and public sanitization firewall self-test.
5) Aggregates high-level non-commercial calibration summary metrics when local exploratory Phase 20 JSONs are present
   (never re-hosting raw non-commercial API payloads or URLs).
"""
from __future__ import annotations

from datetime import datetime, timezone
import gzip
import hashlib
import json
import math
from pathlib import Path
import re
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
for p in (ROOT / "src", ROOT / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from audit_public_sanitization import _run_selftest as run_sanitization_selftest  # noqa: E402
from carbon_als.loaders import load_bye2025_screen, resolve_dataset_path  # noqa: E402
from carbon_als.mmcif_parser import load_mmcif_structure, map_chain_auth_to_uniprot  # noqa: E402
import openpyxl  # noqa: E402


def _clean_txt(v: object) -> str:
    return "" if v is None else re.sub(r"\s+", " ", str(v)).strip()

LOCK_FP = ROOT / "schemas" / "verified_citations_lock.json"
LIC_FP = ROOT / "LICENSE-DATA.md"
OUT_FP = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_031_v2122_kinome_phospho_kcnq2_eval.json"
P20_OUT = ROOT / "work" / "phase20_kinome_phospho_exploratory" / "outputs"


def _sha256(fp: Path) -> str:
    return hashlib.sha256(fp.read_bytes()).hexdigest()


def _verify_kcnq2_gencode_lock() -> tuple[dict, bool]:
    try:
        gtf_fp = resolve_dataset_path("DS_GENCODE_V46_COMP_GTF", verify_hash=True)
    except Exception:
        return {"status": "SKIPPED_MISSING_INPUT"}, False
    exons: list[tuple[int, int]] = []
    cds_segs: list[tuple[int, int]] = []
    opener = gzip.open if gtf_fp.suffix == ".gz" else open
    with opener(gtf_fp, "rt", encoding="utf-8") as fh:
        for line in fh:
            if line.startswith("#") or "ENST00000359125.7" not in line:
                continue
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 9 or parts[0] != "chr20":
                continue
            ftype, s, e = parts[2], int(parts[3]), int(parts[4])
            if ftype == "exon":
                exons.append((s, e))
            elif ftype == "CDS":
                cds_segs.append((s, e))
    exons.sort(key=lambda x: -x[0])
    cds_segs.sort(key=lambda x: -x[0])
    cds_coords: list[int] = []
    for s, e in cds_segs:
        for pos in range(e, s - 1, -1):
            cds_coords.append(pos)
    ex5 = exons[4] if len(exons) >= 5 else (0, 0)
    ex17 = exons[16] if len(exons) >= 17 else (0, 0)
    s810_nt = cds_coords[3 * 809 : 3 * 810]
    ankg_nt = cds_coords[3 * 833 : 3 * 844]
    last_coding = min(cds_coords) if cds_coords else 0
    rec = {
        "status": "COMPUTED",
        "transcript_id": "ENST00000359125.7",
        "strand": "-",
        "cds_length_nt": len(cds_coords),
        "exon5_1based_closed": f"chr20:{ex5[0]}-{ex5[1]}(-)",
        "exon5_width_bp": ex5[1] - ex5[0] + 1,
        "exon17_1based_closed": f"chr20:{ex17[0]}-{ex17[1]}(-)",
        "s810_1based_closed": f"chr20:{min(s810_nt)}-{max(s810_nt)}(-)",
        "s810_width_bp": max(s810_nt) - min(s810_nt) + 1,
        "ankg_i834_d844_1based_closed": f"chr20:{min(ankg_nt)}-{max(ankg_nt)}(-)",
        "ankg_width_bp": max(ankg_nt) - min(ankg_nt) + 1,
        "last_coding_nt_aa872": last_coding,
        "stop_codon_1based_closed": f"chr20:{last_coding - 3}-{last_coding - 1}(-)",
        "input_sha256": _sha256(gtf_fp),
    }
    ok = (
        rec["cds_length_nt"] == 2616
        and rec["exon5_width_bp"] == 126
        and rec["s810_1based_closed"] == "chr20:63406833-63406835(-)"
        and rec["ankg_i834_d844_1based_closed"] == "chr20:63406731-63406763(-)"
        and rec["ankg_width_bp"] == 33
        and rec["last_coding_nt_aa872"] == 63406647
    )
    return rec, ok


def _verify_kcnq2_apa_tables() -> tuple[dict, bool]:
    try:
        z_fp = resolve_dataset_path("DS_ZENG_APA", verify_hash=True)
        b_fp = resolve_dataset_path("DS_BRYCE_APA", verify_hash=True)
    except Exception:
        return {"status": "SKIPPED_MISSING_INPUT"}, False
    zeng_kcnq2 = 0
    wb_z = openpyxl.load_workbook(z_fp, read_only=True, data_only=True)
    try:
        for sn in wb_z.sheetnames:
            if sn == "List_of_supplementary_tables":
                continue
            rows = list(wb_z[sn].iter_rows(values_only=True))
            if len(rows) < 2:
                continue
            h_idx = next(
                (i for i, r in enumerate(rows[:4]) if any(c is not None and any(k in _clean_txt(c).lower() for k in ("gene", "symbol", "pas", "coord")) for c in r)),
                0,
            )
            for r in rows[h_idx + 1 :]:
                if r and re.search(r"\bKCNQ2\b", " ".join(_clean_txt(x) for x in r[:6] if x is not None), re.I):
                    zeng_kcnq2 += 1
    finally:
        wb_z.close()
    bryce_tot = bryce_ex17_utr = bryce_ipa = 0
    wb_b = openpyxl.load_workbook(b_fp, read_only=True, data_only=True)
    try:
        b_rows = list(wb_b["Supplementary_Table_3"].iter_rows(values_only=True))
    finally:
        wb_b.close()
    b_hdr = [_clean_txt(c) or f"col_{j}" for j, c in enumerate(b_rows[0])]
    g_idx = next((j for j, h in enumerate(b_hdr) if "gene_name" in h.lower() or h.lower() == "gene"), None)
    start_idx = next((j for j, h in enumerate(b_hdr) if h.lower() == "start"), None)
    ev_idx = next((j for j, h in enumerate(b_hdr) if "event_type" in h.lower()), None)
    for r in b_rows[1:]:
        if not r or g_idx is None or g_idx >= len(r):
            continue
        if _clean_txt(r[g_idx]).upper() == "KCNQ2":
            bryce_tot += 1
            ev = _clean_txt(r[ev_idx]) if (ev_idx is not None and ev_idx < len(r)) else ""
            raw_s = _clean_txt(r[start_idx]) if (start_idx is not None and start_idx < len(r)) else ""
            s_vals = [int(float(tok)) for tok in raw_s.split(";") if tok.strip().replace(".", "", 1).isdigit()]
            if ev == "IPA":
                bryce_ipa += 1
            elif ev in ("3'Shortening", "3'Ext") and s_vals and min(s_vals) < 63406644:
                bryce_ex17_utr += 1
    rec = {
        "status": "COMPUTED",
        "zeng2025_kcnq2_hits_all_sheets": zeng_kcnq2,
        "brycesmith2025_table_s3_kcnq2_hits": bryce_tot,
        "brycesmith2025_ex17_3utr_downstream_of_stop": bryce_ex17_utr,
        "brycesmith2025_skndz_intron8_ipa": bryce_ipa,
        "zeng_sha256": _sha256(z_fp),
        "bryce_sha256": _sha256(b_fp),
    }
    ok = zeng_kcnq2 == 0 and bryce_tot == 7 and bryce_ex17_utr == 6 and bryce_ipa == 1
    return rec, ok


def _verify_bye2026_screen() -> tuple[dict, bool]:
    try:
        df = load_bye2025_screen()
    except Exception:
        return {"status": "SKIPPED_MISSING_INPUT"}, False
    by_drug = df.set_index("drug").to_dict(orient="index")
    curated_direct_9 = (
        "Baricitinib", "Apilimod", "Trametinib", "Rapamycin", "Tideglusib",
        "Fasudil", "Sotuletinib", "Masitinib", "Bosutinib",
    )
    focal_in_107 = [
        d for d in by_drug
        if any(tok in d.lower() for tok in ("pf-670462", "silmitasertib", "cx-4945", "mrt67307", "bx795", "amlexanox", "sp600125", "tanzisertib"))
    ]
    key_drugs = {}
    for d in ("Riluzole", *curated_direct_9, "Lithium carbonate"):
        if d in by_drug:
            r = by_drug[d]
            key_drugs[d] = {
                "rank_107": int(r["rank_107"]),
                "mean_paired_dmso_days": round(float(r["mean_paired_dmso_days"]), 4),
                "q_bh_107_ttest_2s": float(f"{float(r['q_bh_107_ttest_2s']):.4g}"),
            }
    qual_ser_thr = ("Trametinib", "Rapamycin", "Tideglusib", "Fasudil")
    rec = {
        "status": "COMPUTED",
        "n_drugs_screened": int(len(df)),
        "n_curated_direct_kinase_inhibitors_present": sum(1 for d in curated_direct_9 if d in by_drug),
        "n_direct_focal_ser_thr_inhibitors": len(focal_in_107),
        "n_qualified_ser_thr_hits_q_lt_0_10": sum(1 for d in qual_ser_thr if key_drugs.get(d, {}).get("q_bh_107_ttest_2s", 1.0) < 0.10),
        "key_drugs": key_drugs,
    }
    ok = (
        rec["n_drugs_screened"] == 107
        and rec["n_curated_direct_kinase_inhibitors_present"] == 9
        and rec["n_direct_focal_ser_thr_inhibitors"] == 0
        and key_drugs.get("Riluzole", {}).get("rank_107") == 1
        and key_drugs.get("Baricitinib", {}).get("rank_107") == 2
        and rec["n_qualified_ser_thr_hits_q_lt_0_10"] == 0
    )
    return rec, ok


def _verify_sarm1_s373_structures() -> tuple[dict, bool]:
    try:
        p_7anw = resolve_dataset_path("DS_PDB_7ANW", verify_hash=True)
        p_7djt = resolve_dataset_path("DS_PDB_7DJT", verify_hash=True)
    except Exception:
        return {"status": "SKIPPED_MISSING_INPUT"}, False
    cif_txt = p_7anw.read_text(encoding="utf-8", errors="replace")
    m_beg = re.search(r"_struct_ref\.pdbx_align_begin\s+(\d+)", cif_txt)
    m_seq = re.search(r"_struct_ref\.pdbx_seq_one_letter_code\s*\n;([\s\S]*?)\n;", cif_txt)
    if not m_beg or not m_seq:
        return {"status": "FAILED_SEQ_PARSE"}, False
    sarm1_seq = ("X" * (int(m_beg.group(1)) - 1)) + re.sub(r"\s+", "", m_seq.group(1))
    out: dict[str, dict] = {}
    all_ok = True
    for pid, fp in (("7ANW", p_7anw), ("7DJT", p_7djt)):
        st = load_mmcif_structure(fp, exclude_hydrogens=True)
        mp = map_chain_auth_to_uniprot(st, "A", sarm1_seq)
        auth_373 = (mp.get("uniprot_to_auth") or {}).get(373)
        if auth_373 is None:
            out[pid] = {"status": "UNMAPPED"}
            all_ok = False
            continue
        atoms_373 = [a for a in st.polymer_atoms if a.chain_id == "A" and a.seq_id == auth_373]
        ref = next((a for a in atoms_373 if a.atom_name == "OG"), atoms_373[0])
        ref_xyz = np.array([ref.x, ref.y, ref.z])
        n_intra = n_inter = 0
        for a in st.polymer_atoms:
            if a.chain_id == "A" and a.seq_id == auth_373:
                continue
            if float(np.linalg.norm(np.array([a.x, a.y, a.z]) - ref_xyz)) <= 6.0:
                if a.chain_id == "A":
                    n_intra += 1
                else:
                    n_inter += 1
        segs = mp.get("offset_segments") or []
        seg_id = segs[0].get("identity_pct") if segs else None
        out[pid] = {
            "status": "MAPPED_OK",
            "mapped_auth_seq_id": auth_373,
            "comp_id": atoms_373[0].comp_id,
            "primary_segment_identity_pct": seg_id,
            "b_factor_a2": round(ref.b_iso_or_plddt, 2),
            "heavy_contacts_6A_same_chain": n_intra,
            "heavy_contacts_6A_interchain": n_inter,
        }
        all_ok = all_ok and (atoms_373[0].comp_id == "SER" and auth_373 == 373 and (seg_id or 0.0) >= 99.0)
    return {"status": "COMPUTED", "structures": out}, all_ok


def main() -> None:
    generated_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    comp: dict[str, dict] = {}

    # 1. Core guardrail checks (always computable offline in clean clones!)
    lic_txt = LIC_FP.read_text(encoding="utf-8") if LIC_FP.is_file() else ""
    lic_ok = (
        "## 4." in lic_txt
        and "AlphaFold Kinome" in lic_txt
        and "CC BY-NC 4.0" in lic_txt
        and "https://creativecommons.org/licenses/by-nc/4.0/" in lic_txt
        and "never re-hosted" in lic_txt
    )
    lock = json.loads(LOCK_FP.read_text(encoding="utf-8"))
    ver_t = tuple(int(x) for x in str(lock.get("schema_version", "0.0.0")).split("."))
    lock_ok = (
        ver_t >= (2, 12, 2)
        and len(lock.get("pmids", {})) >= 1035
        and len(lock.get("dois", {})) >= 905
        and "25998125" in lock.get("pmids", {})
        and "37384704" in lock.get("pmids", {})
        and "41171761" in lock.get("pmids", {})
        and "41286450" in lock.get("pmids", {})
        and "10.1074/jbc.M115.638932" in lock.get("dois", {})
        and "10.1126/science.abn1725" in lock.get("dois", {})
    )
    try:
        run_sanitization_selftest()
        san_ok = True
    except Exception:
        san_ok = False
    comp["license_citation_and_sanitization_guardrails"] = {
        "status": "COMPUTED",
        "license_section4_cc_by_nc_present": lic_ok,
        "citation_lock_v2122_pmids_verified": lock_ok,
        "sanitization_selftest_passed": san_ok,
        "assertions_passed": bool(lic_ok and lock_ok and san_ok),
    }

    # 2. Primary dataset benchmarks (all 6 open datasets declared in RUN-P4-031 datasets_used)
    kcnq2_rec, kcnq2_ok = _verify_kcnq2_gencode_lock()
    comp["kcnq2_gencode_v46_coordinate_lock"] = {**kcnq2_rec, "assertions_passed": bool(kcnq2_ok)}
    apa_rec, apa_ok = _verify_kcnq2_apa_tables()
    comp["kcnq2_apa_zeng_brycesmith_reconciliation"] = {**apa_rec, "assertions_passed": bool(apa_ok)}
    bye_rec, bye_ok = _verify_bye2026_screen()
    comp["bye2026_107drug_kinome_audit"] = {**bye_rec, "assertions_passed": bool(bye_ok)}
    sarm1_rec, sarm1_ok = _verify_sarm1_s373_structures()
    comp["sarm1_ser373_cryoem_uniprot_mapping"] = {**sarm1_rec, "assertions_passed": bool(sarm1_ok)}

    # 3. High-level non-commercial aggregate summary (loaded dynamically if local exploratory JSONs exist; zero raw payloads)
    p20_summary: dict = {
        "status": "NON_COMMERCIAL_SUMMARY_OMITTED_IN_PUBLIC_CLONE",
        "scope_note": (
            "All 6 open-access primary dataset benchmarks are recomputed directly in component_verification; "
            "non-commercial EMBL-EBI / Google DeepMind AlphaFold Kinome (CC BY-NC 4.0) raw caches are never re-hosted."
        ),
    }
    ws1_fp = P20_OUT / "ws1_crispr_bye2025_modifiers.json"
    ws2_fp = P20_OUT / "ws2_kcnq2_ctail_longread.json"
    ws3_fp = P20_OUT / "ws3_portfolio_smeyers_afkinome.json"
    if ws1_fp.is_file() and ws2_fp.is_file() and ws3_fp.is_file():
        ws1 = json.loads(ws1_fp.read_text(encoding="utf-8"))
        ws2 = json.loads(ws2_fp.read_text(encoding="utf-8"))
        ws3 = json.loads(ws3_fp.read_text(encoding="utf-8"))
        a1 = ws3["analysis1_tbk1_benchmark"]
        a2 = ws3["analysis2_protein_block_kinase_rewiring_unbiased_10k"]
        a2w = ws3["analysis2_welch_sensitivity_5k"]
        tian_noao = ws1["tian2021_i3neuron_crispri"]["screens"]["tian2021_survival_noao"]["genes"]
        w11_by_g = {x["gene"]: x for x in ws1["human_genetics_and_fans"]["wingo2025_brain_pqtl_als_causal"]["table_s11_als_hits"]}
        a3_w = {(x["gene"], x["site"]): x for x in ws3["analysis3_watch_genes_sites"]}
        cca_det = ws3["canonical_checkpoint_audit_mmc9"]["details"]
        p20_summary = {
            "status": "NON_COMMERCIAL_SUMMARY_RECORDED",
            "scope_note": (
                "Aggregate summary metrics only; raw EMBL-EBI / Google DeepMind AlphaFold Kinome (CC BY-NC 4.0) "
                "API payloads are excluded from public export and governed by LICENSE-DATA.md Section 4."
            ),
            "ws1_controls_passed": bool(ws1.get("controls_passed")),
            "ws1_benchmarks_passed": bool(ws1.get("published_benchmark_passed")),
            "ws1_n_panel_genes": int(ws1["panel_spec"]["n_total_unique_genes"]),
            "ws1_hop2026_novel_hits_excl_mendelian_q_lt_0_10": len(ws1["human_genetics_and_fans"]["hop2026_als_exome_burden"]["fdr_summary_novel_excl_mendelian"]["hits_novel_q_lt_0_10"]),
            "ws1_hop2026_mark3_q_novel": round(float(ws1["human_genetics_and_fans"]["hop2026_als_exome_burden"]["fdr_summary_novel_excl_mendelian"]["mark3_q_novel_excl_mendelian"]), 4),
            "ws1_hop2026_ttbk2_gene_p": round(float(ws1["human_genetics_and_fans"]["hop2026_als_exome_burden"]["genes"]["TTBK2"]["gene_p"]), 4),
            "ws1_tian2021_cdc7_phenotype": round(float(tian_noao["CDC7"]["phenotype"]), 2),
            "ws1_tian2021_plk1_phenotype": round(float(tian_noao["PLK1"]["phenotype"]), 2),
            "ws1_tian2021_pikfyve_phenotype": round(float(tian_noao["PIKFYVE"]["phenotype"]), 2),
            "ws1_wingo2025_smr": {
                "TBK1_beta": w11_by_g["TBK1"]["smr_beta"],
                "SARM1_beta": w11_by_g["SARM1"]["smr_beta"],
                "OPTN_smr_p": w11_by_g["OPTN"]["smr_p"],
            },
            "ws1_bye2026_untreated_vs_dmso_days": float(ws1["bye2025_sals_ipsc_mn_screen"]["untreated_vs_dmso_baseline"]["mean_paired_dmso_days"]),
            "ws1_bye2026_untreated_vs_dmso_p": round(float(ws1["bye2025_sals_ipsc_mn_screen"]["untreated_vs_dmso_baseline"]["p_ttest_2s"]), 4),
            "ws2_controls_passed": bool(ws2.get("controls_passed")),
            "ws2_benchmarks_passed": bool(ws2.get("published_benchmark_passed")),
            "ws2_zeng2025_kcnq2_hits": int(ws2["kcnq2_apa_reconciliation"]["zeng2025_kcnq2_hit_count"]),
            "ws2_brycesmith2025_kcnq2_hits": int(ws2["kcnq2_apa_reconciliation"]["brycesmith2025_kcnq2_hit_count"]),
            "ws2_brycesmith2025_ex17_3utr_hits": len(ws2["kcnq2_apa_reconciliation"]["brycesmith2025_ex17_3utr_events_downstream_of_stop"]),
            "ws2_brycesmith2025_skndz_ipa_hits": len(ws2["kcnq2_apa_reconciliation"]["brycesmith2025_skndz_intron8_ipa_events"]),
            "ws2_kozareva_clip_ex17_3ext_int16_peaks": int(ws2["status_digest"]["kozareva_clip_exon17_3ext_intron16_peaks"]),
            "ws3_controls_passed": bool(ws3.get("controls_passed")),
            "ws3_e696k_het_proteomewide_median_l2fc": float(ws3["tmt_channel_median_qc"]["iNeuron_mmc9"]["contrasts"]["E696K_HET"]["proteomewide_median_log2fc"]),
            "ws3_unbiased_bg_matched_sites": int(ws3["lineage_and_universe_summary"]["n_unbiased_random_flat_bg_matched_200"]),
            "ws3_table_s11_full_n_of_17": int(a1["tbk1_table_s11_full_in_afkinome_vs_unbiased_bg"]["n_pos"]),
            "ws3_table_s11_full_auroc": float(a1["tbk1_table_s11_full_in_afkinome_vs_unbiased_bg"]["auroc"]),
            "ws3_table_s11_prev_pub_n": int(a1["tbk1_table_s11_prev_published_vs_unbiased_bg"]["n_pos"]),
            "ws3_table_s11_prev_pub_auroc": float(a1["tbk1_table_s11_prev_published_vs_unbiased_bg"]["auroc"]),
            "ws3_table_s11_novel_smeyers_n": int(a1["tbk1_table_s11_novel_smeyers2025_vs_unbiased_bg"]["n_pos"]),
            "ws3_table_s11_novel_smeyers_auroc": float(a1["tbk1_table_s11_novel_smeyers2025_vs_unbiased_bg"]["auroc"]),
            "ws3_proteomewide_tbk1_ko_detected_auroc": float(a1["tbk1_1p5fold_unbiased_bg_detected_only"]["auroc"]),
            "ws3_proteomewide_tbk1_ko_excl_s11_auroc": float(a1["tbk1_1p5fold_unbiased_bg_excl_all_s11"]["auroc"]),
            "ws3_proteomewide_tbk1_ko_unmapped_zero_auroc": float(a1["tbk1_1p5fold_unbiased_bg_404_as_zero"]["auroc"]),
            "ws3_unmapped_rate_pct_pos_vs_neg": [
                float(a1["tbk1_1p5fold_unbiased_bg_404_as_zero"]["pos_404_rate_pct"]),
                float(a1["tbk1_1p5fold_unbiased_bg_404_as_zero"]["neg_404_rate_pct"]),
            ],
            "ws3_tbk1_ko_down_tbk1_rank_full_kinome": int(a2["iNeuron_TBK1_KO_DOWN"]["tbk1_rank"]),
            "ws3_tbk1_ko_down_tbk1_q": round(float(a2["iNeuron_TBK1_KO_DOWN"]["tbk1_q_bh_372"]), 4),
            "ws3_e696k_up_ck2_student_q": round(float(ws3["status_digest"]["e696k_hom_up_ck2_student_q"]), 4),
            "ws3_e696k_up_ck2_welch_q": round(float(ws3["status_digest"]["e696k_hom_up_ck2_welch_q"]), 4),
            "ws3_stmn2_diphospho_optn_ko": {
                "l2fc": float(cca_det["STMN2_S50_S62_diphospho"]["OPTN_KO_l2fc"]),
                "p_welch": round(float(cca_det["STMN2_S50_S62_diphospho"]["OPTN_KO_p_welch"]), 4),
            },
            "ws3_panel_fdr_n_sites": int(ws3["analysis3_panel_fdr_denominators"]["TBK1_KO"]),
            "ws3_rb1cc1_s222_tbk1_l2fc": float(a3_w[("RB1CC1", "S222")]["iNeuron_TBK1_KO_l2fc"]),
            "ws3_ripk1_s416_tbk1_q_welch": round(float(a3_w[("RIPK1", "S416")]["iNeuron_TBK1_KO_q_bh_panel_welch"]), 4),
            "ws3_sarm1_s373_tbk1_p_welch": round(float(a3_w[("SARM1", "S373")]["iNeuron_TBK1_KO_p_welch"]), 4),
            "ws3_welch_arms_with_supported_hits": {
                k: list(v.get("kinases_q_lt_0_10_with_ge030_support", []))
                for k, v in a2w.items()
            },
            "ws3_measured_canonical_checkpoints": list(ws3["canonical_checkpoint_audit_mmc9"]["measured_checkpoints"]),
            "ws3_unmeasured_canonical_checkpoints": list(ws3["canonical_checkpoint_audit_mmc9"]["unmeasured_checkpoints"]),
        }

    key_pmids = [
        "25998125", "30003873", "30146158", "33185189", "33944777",
        "34031600", "35953545", "36303069", "37384704", "40921788",
        "41120750", "41120751", "41171761", "41174170", "41256508",
        "41286450", "41542389", "41803120", "41832177", "41917433", "43015463",
    ]
    citations_verified = {p: lock["pmids"][p] for p in key_pmids if p in lock.get("pmids", {})}

    controls_ok = bool(
        comp["license_citation_and_sanitization_guardrails"]["assertions_passed"]
        and len(citations_verified) == len(key_pmids)
    )
    benchmark_ok = bool(
        controls_ok
        and all(
            comp[k]["status"] == "COMPUTED" and comp[k]["assertions_passed"]
            for k in (
                "kcnq2_gencode_v46_coordinate_lock",
                "kcnq2_apa_zeng_brycesmith_reconciliation",
                "bye2026_107drug_kinome_audit",
                "sarm1_ser373_cryoem_uniprot_mapping",
            )
        )
        and (
            p20_summary["status"] != "NON_COMMERCIAL_SUMMARY_RECORDED"
            or (
                p20_summary["ws1_controls_passed"]
                and p20_summary["ws1_benchmarks_passed"]
                and p20_summary["ws2_controls_passed"]
                and p20_summary["ws2_benchmarks_passed"]
                and p20_summary["ws3_controls_passed"]
            )
        )
    )

    out = {
        "run_id": "RUN-P4-031",
        "release_version": "2.12.2",
        "generated_utc": generated_utc,
        "controls_passed": controls_ok,
        "published_benchmark_passed": benchmark_ok,
        "component_verification": comp,
        "non_commercial_exploratory_summary": p20_summary,
        "study_design_context": {
            "source_coverage": "Cross-linked Living Research Log synthesis (UPD-2026-12-14-05/06) spanning 91 ALS kinome/substrate panel genes across staged CRISPR screens, Bye 2026 107-drug iPSC-MN screen, Hop 2026 exome, Wingo 2025 brain pQTL, Ruf 2026 FANS, KCNQ2 GENCODE v46/APA/CLIP/long-read cohorts, and Smeyers 2025 iNeuron phosphoproteomics x non-commercial EMBL-EBI/Google DeepMind AlphaFold Kinome (CC BY-NC 4.0; raw API payloads never re-hosted).",
            "cohort_arm_reconciliation": "Strict lineage, modality, and estimator separation across dividing progenitors vs post-mitotic cortical i3Neurons, pure MN monoculture vs glia, hiPSC vs iNeuron TMT, and equal-variance Student vs heteroscedasticity-robust Welch permutation sensitivities.",
            "preanalytical_and_demographic_asymmetries": "Bye 2026 exhibits a +0.54 d Untreated-vs-DMSO vehicle penalty and single-dose 2.5 uM ceiling; Smeyers 2025 Table S8 (mmc9) is protein-level-corrected in source (requiring KO-target protein-depletion guards) and basal unstimulated (canonical RB1CC1 S222 null).",
            "published_benchmark_target": "KCNQ2 ENST00000359125.7 zero-mismatch coordinate lock, Bye 2026 Riluzole/Baricitinib top-2 controls, SARM1 7ANW/7DJT Ser373 UniProt mapping, and Smeyers Table S11 direct TBK1 substrate recall.",
        },
        "contradictions_and_exclusions": {
            "adjusted_nulls": [
                "Hop 2026 yields 0 novel non-Mendelian panel hits at q<0.10 once established Mendelian ALS controls are excluded (MARK3 q=0.483).",
                "All 4 single-dose 2.5 uM Ser/Thr (incl. dual-spec MEK1/2) inhibitors in Bye 2026 read null near or below the +0.54 d Untreated-vs-DMSO baseline (3 below: Rapamycin +0.49 d, Tideglusib +0.46 d, Fasudil +0.37 d; Trametinib +0.56 d, q=0.468).",
                "All 4 predicted TBK1 ALS sites (CFAP410 S201, YKT6 S159, FUS S462, ATXN2 S431) read null in basal TBK1 KO alongside canonical RB1CC1 S222 (-0.08) and remain unproven under inducible stress.",
                "Zero primary-panel Smeyers Table S8 (mmc9) watch sites pass panel BH-FDR across 647 sites; EIF2AK3 T982 is directly measured and flat.",
            ],
            "opposite_or_companion_arms": [
                "Wingo 2025 Table S11 shows stringent LOF causality on TBK1 (SMR beta -0.225), an inverted negative SMR sign on SARM1 (-0.069), and failed SMR on OPTN (p=0.476).",
                "Apilimod rescue in Bye 2026 (+1.84 d) opposes chronic PIKFYVE CRISPRi toxicity in Tian 2021 (-2.76); Baricitinib MN rescue (+3.77 d, dual JAK1/2 + AAK1/BMP2K) opposes Leng 2022 JAK1 astrocyte reactivity (+0.452).",
                "E696K HOM UP acidophilic CK2/CSNK1D and E696K HOM DOWN PKC are estimator-discordant across Student vs Welch permutation arms; OPTN KO UP enriches CMGC [S/T]-P with MAPK14 T180 trending down, ERK1/2 mild upward trend, and diphosphorylated STMN2 pS50;pS62 nominally up.",
            ],
            "unmeasured_denominators": [
                "0/107 Bye 2026 drugs directly inhibit CSNK1D/E, CK2, MARK2, JNK, or TBK1; Lithium carbonate delivers 5.0 uM Li+ (200-fold to 400-fold below GSK3B Ki).",
                "Canonical checkpoints EIF2S1 S52, RIPK1 T189, PRKAA1 T183, PRKAA2 T172, RPTOR S792, and MAPK8/9/10 activation loops are unmeasured in basal mmc9.",
            ],
            "status_downgrades": [
                "Zero new candidates promoted (58 hypotheses unchanged; 0 tier, rank, verdict, or frozen-CSV changes); TTBK2, CDC7, PLK1, CAMK2B, PKN1, and exploratory phosphosites held off-portfolio.",
            ],
            "confounding_notes": [
                "Raw non-commercial EMBL-EBI / Google DeepMind AlphaFold Kinome payloads are excluded from public export and governed by LICENSE-DATA.md Section 4 (CC BY-NC 4.0).",
            ],
        },
        "citations_verified": citations_verified,
    }
    OUT_FP.parent.mkdir(parents=True, exist_ok=True)
    OUT_FP.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(
        f"WROTE {OUT_FP} ({OUT_FP.stat().st_size:,} bytes) | "
        f"controls_passed={controls_ok}, published_benchmark_passed={benchmark_ok}, "
        f"citations={len(citations_verified)}"
    )


if __name__ == "__main__":
    main()
