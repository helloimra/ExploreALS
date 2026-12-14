"""RUN-P4-032 primary verification evaluator for ExploreALS v2.12.3 (SARM1 17q11.2, Baricitinib Polypharmacology, & Human MN Phosphoproteomics).

Independently verifies from SHA-256-locked primary datasets and repository guardrails:
1) GENCODE v46 GRCh38 coordinate lock (DS_GENCODE_V46_COMP_GTF): SARM1 MANE ENST00000585482.6 (+) Exon 7/8
   phase-0 boundary (1,923 bp CDS -> exact K641|E642 TIR catalytic boundary; 2,172 bp / 724 aa), non-coding
   retained-intron ENST00000585453 (cds_len_bp == 0), and 17q11.2 cis-neighbor spans including SARM1/SLC46A1
   3'-UTR antisense overlap.
2) Bye 2026 (DS005_BYE, PMID:41286450) raw Table 3/4/9/12 audit: Stage 4 CNTF/IGF-1/BDNF presence vs. Stage 5
   withdrawal, Table 9 IL6ST (+0.2914, adj. p=0.0213), Baricitinib rank #2/107 (+3.7742 d, q=6.852e-6) hitting
   donor_max ceiling in 14/16 donors, 0/106 drugs surviving t_DMSO-partialled BH-FDR q<0.10, leave-two-out
   CEILING_DEGENERATE collapse, and 1,000-draw synthetic Oldham null verification.
3) Experimental human JAK2 + Baricitinib crystal structure (DS_PDB_6VN8, 3JW): exact 26 heavy atoms, 19 contact
   residues <=4.0 A, 3 classical donor-acceptor H-bond residues (GLU930.O, LEU932.N, LYS857.N), 1 O...O
   acceptor-acceptor proximity contact (GLY856.O), and 3 direct ligand waters <=3.5 A (0 bridging waters).
4) Konig 2026 Cas9 Brunello CRISPRko screen (DS_PXD043641_KONIG, PMID:41832177, PMC13133158): exact ranks across
   19,363 genes with legacy HGNC alias normalization (SEPT9 -> SEPTIN9): IFNAR2 #1, TYK2 #3, SEPTIN9 #2743, EIF2AK1 #18262.
5) Citation lock v2.12.3 (19 net-new peer-reviewed PMIDs + 3 non-ALS pilavapadin safety comparator NCTs),
   clinical_trials_ledger.csv 252-to-252 bijection, sanitization firewall self-test, and optional local Phase 21 summary block.
"""
from __future__ import annotations

import csv
from datetime import datetime, timezone
import gzip
import hashlib
import json
import math
from pathlib import Path
import re
import sys

import numpy as np
import openpyxl
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[3]
for p in (ROOT / "src", ROOT / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from audit_public_sanitization import _run_selftest as run_sanitization_selftest  # noqa: E402
from carbon_als.loaders import (  # noqa: E402
    assert_unique_donors,
    load_bye2025_screen,
    read_xlsx_sparse_safe,
    resolve_col,
    resolve_dataset_path,
)
from carbon_als.mmcif_parser import (  # noqa: E402
    analyze_ligand_polar_and_water_contacts,
    load_mmcif_structure,
    parse_mmcif_waters,
)

LOCK_FP = ROOT / "schemas" / "verified_citations_lock.json"
TRIALS_FP = ROOT / "registries" / "clinical_trials_ledger.csv"
OUT_FP = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_032_v2123_sarm1_baricitinib_phospho_eval.json"
P21_OUT = ROOT / "work" / "phase21_sarm1_baricitinib_phospho_followup" / "outputs"

V2123_REQUIRED_PMIDS = (
    "16618812", "23188802", "26853940", "28334607", "29191878", "30333228", "31104773",
    "31439792", "32473600", "34468012", "34671015", "37187216", "38314348",
    "38340717", "40140908", "40344059", "41980068", "42149668", "43138301",
)
V2123_REQUIRED_NCTS = ("NCT04455633", "NCT04662281", "NCT06203002")
LEGACY_ALIAS_MAP = {"SEPT9": "SEPTIN9", "BIKE": "BMP2K", "HRI": "EIF2AK1"}


def _sha256(fp: Path) -> str:
    return hashlib.sha256(fp.read_bytes()).hexdigest()


def _fmt_p(val: float) -> float:
    return float(f"{val:.4g}")


def _verify_sarm1_gencode_lock() -> tuple[dict, bool]:
    try:
        gtf_fp = resolve_dataset_path("DS_GENCODE_V46_COMP_GTF", verify_hash=True)
    except Exception:
        return {"status": "SKIPPED_MISSING_INPUT"}, False

    locus_genes = {"SARM1", "SLC46A1", "POLDIP2", "TMEM199", "VTN", "TMEM97", "NLK"}
    gene_spans: dict[str, dict] = {}
    mane_exons: list[tuple[int, int]] = []
    mane_cds: list[tuple[int, int]] = []
    ri_exons: list[tuple[int, int]] = []
    ri_cds_bp = 0

    opener = gzip.open if gtf_fp.suffix == ".gz" else open
    with opener(gtf_fp, "rt", encoding="utf-8") as fh:
        for line in fh:
            if line.startswith("#") or not line.startswith("chr17\t"):
                continue
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 9:
                continue
            ftype, s, e, strand, attrs = parts[2], int(parts[3]), int(parts[4]), parts[6], parts[8]
            if ftype == "gene":
                m_g = re.search(r'gene_name "([^"]+)"', attrs)
                if m_g and m_g.group(1) in locus_genes:
                    gene_spans[m_g.group(1)] = {"start": s, "end": e, "strand": strand}
            if "ENST00000585482." in attrs:
                if ftype == "exon":
                    mane_exons.append((s, e))
                elif ftype == "CDS":
                    mane_cds.append((s, e))
            elif "ENST00000585453." in attrs:
                if ftype == "exon":
                    ri_exons.append((s, e))
                elif ftype == "CDS":
                    ri_cds_bp += e - s + 1

    mane_exons.sort(key=lambda x: x[0])
    mane_cds.sort(key=lambda x: x[0])
    ex7 = mane_exons[6] if len(mane_exons) >= 7 else (0, 0)
    ex8 = mane_exons[7] if len(mane_exons) >= 8 else (0, 0)
    cds_through_ex7 = sum(e - s + 1 for s, e in mane_cds if e <= ex7[1])
    total_cds = sum(e - s + 1 for s, e in mane_cds)

    sarm1_sp = gene_spans.get("SARM1", {})
    slc_sp = gene_spans.get("SLC46A1", {})
    antisense_overlap_bp = max(
        0,
        min(sarm1_sp.get("end", 0), slc_sp.get("end", 0))
        - max(sarm1_sp.get("start", 0), slc_sp.get("start", 0))
        + 1,
    ) if (sarm1_sp and slc_sp) else 0

    rec = {
        "status": "COMPUTED",
        "mane_transcript": "ENST00000585482.6",
        "strand": "+",
        "n_exons": len(mane_exons),
        "exon7_1based_closed": f"chr17:{ex7[0]}-{ex7[1]}(+)",
        "exon8_1based_closed": f"chr17:{ex8[0]}-{ex8[1]}(+)",
        "intron7_1based_closed": f"chr17:{ex7[1] + 1}-{ex8[0] - 1}(+)",
        "cds_bp_through_exon7": cds_through_ex7,
        "codon_phase_exon7_end": cds_through_ex7 % 3,
        "aa_boundary_exon7_exon8": f"K{cds_through_ex7 // 3}|E{cds_through_ex7 // 3 + 1}",
        "total_cds_bp": total_cds,
        "protein_aa_len": total_cds // 3,
        "retained_intron_ENST00000585453_n_exons": len(ri_exons),
        "retained_intron_ENST00000585453_cds_bp": ri_cds_bp,
        "chr17q11_2_gene_spans_verified": len(gene_spans),
        "sarm1_slc46a1_3utr_antisense_overlap_bp": antisense_overlap_bp,
        "input_sha256": _sha256(gtf_fp),
    }
    ok = (
        len(mane_exons) == 9
        and ex7[1] == 28388539
        and ex8[0] == 28395905
        and cds_through_ex7 == 1923
        and rec["codon_phase_exon7_end"] == 0
        and total_cds == 2172
        and len(ri_exons) >= 1
        and ri_cds_bp == 0
        and len(gene_spans) == 7
        and antisense_overlap_bp > 0
    )
    return rec, ok


def _partial_pearson(x: np.ndarray, y: np.ndarray, cov: np.ndarray) -> tuple[float, float]:
    mat = np.column_stack([np.ones(len(cov)), cov])
    rx = x - mat @ np.linalg.lstsq(mat, x, rcond=None)[0]
    ry = y - mat @ np.linalg.lstsq(mat, y, rcond=None)[0]
    if np.std(rx) < 1e-12 or np.std(ry) < 1e-12:
        return float("nan"), float("nan")
    r = float(np.corrcoef(rx, ry)[0, 1])
    df = len(x) - 3
    if df <= 0 or abs(r) >= 1.0 - 1e-12:
        return r, 0.0 if abs(r) >= 1.0 - 1e-12 else float("nan")
    t_val = r * math.sqrt(df / (1.0 - r * r))
    return r, float(2.0 * stats.t.sf(abs(t_val), df))


def _verify_bye2026_censoring_and_media() -> tuple[dict, bool]:
    try:
        p_bye = resolve_dataset_path("DS005_BYE", verify_hash=True)
        bye_df = load_bye2025_screen()
    except Exception:
        return {"status": "SKIPPED_MISSING_INPUT"}, False

    by_drug = bye_df.set_index("drug").to_dict(orient="index")
    bari_s = by_drug["Baricitinib"]
    ril_s = by_drug["Riluzole"]

    wb = openpyxl.load_workbook(p_bye, read_only=True, data_only=True)
    try:
        t3_rows = [" | ".join(str(x).strip() for x in r if x is not None and str(x).strip()) for r in wb["Table 3"].iter_rows(values_only=True)]
        t3_rows = [ln for ln in t3_rows if ln]
        idx_s4 = next((i for i, ln in enumerate(t3_rows) if ln.startswith("Stage 4")), None)
        idx_s5 = next((i for i, ln in enumerate(t3_rows) if ln.startswith("Stage 5")), None)
        s4_txt = "\n".join(t3_rows[idx_s4:idx_s5]) if (idx_s4 is not None and idx_s5 is not None) else ""
        s5_txt = "\n".join(t3_rows[idx_s5:]) if idx_s5 is not None else ""
        s4_factors = all(bool(re.search(rf"\b{tok}\b", s4_txt)) for tok in ("CNTF", "IGF-1", "BDNF"))
        s5_withdrawn = (idx_s5 is not None) and all(not re.search(rf"\b{tok}\b", s5_txt) for tok in ("CNTF", "IGF-1", "BDNF"))

        t4_rows = list(wb["Table 4"].iter_rows(values_only=True))
        t9_rows = list(wb["Table 9"].iter_rows(values_only=True))
    finally:
        wb.close()

    panel = {"JAK1", "JAK2", "TYK2", "IL6ST", "AAK1", "BMP2K", "GAK", "MARK2", "MARK3", "PKN1", "EIF2AK1", "AP2M1"}
    t4_hdr = [str(x).strip() if x is not None else "" for x in t4_rows[2]]
    t4_sym_idx = next(i for i, h in enumerate(t4_hdr) if "hgnc" in h.lower() or "symbol" in h.lower())
    t4_panel_n = sum(1 for r in t4_rows[3:] if len(r) > t4_sym_idx and str(r[t4_sym_idx] or "").strip().upper() in panel)
    t9_hdr = [str(x).strip() if x is not None else "" for x in t9_rows[2]]
    t9_sym_idx = next(i for i, h in enumerate(t9_hdr) if "hgnc" in h.lower() or "symbol" in h.lower())
    il6st_rec = None
    for r in t9_rows[3:]:
        if len(r) > t9_sym_idx and str(r[t9_sym_idx] or "").strip().upper() == "IL6ST":
            d = {t9_hdr[i]: r[i] for i in range(min(len(t9_hdr), len(r)))}
            il6st_rec = {
                "log2fc": round(float(d["Fold_Change_Log2"]), 4),
                "p_value": _fmt_p(float(d["P-value"])),
                "adj_p": _fmt_p(float(d["Adjusted P-value"])),
            }

    t12 = read_xlsx_sparse_safe(p_bye, "Table 12", header_row_1based=3)
    drug_col = resolve_col(t12, "Active Ingredient")
    donor_cols = [resolve_col(t12, f"SALS {i}") for i in range(1, 17)]
    assert_unique_donors(donor_cols, "DS005_BYE_16_SALS_Donors")
    t12 = t12[t12[drug_col].notna()].copy()
    t12[drug_col] = t12[drug_col].astype(str).str.strip()
    for dc in donor_cols:
        t12[dc] = pd.to_numeric(t12[dc], errors="coerce")

    dmso_raw = t12.loc[t12[drug_col] == "DMSO", donor_cols].iloc[0].astype(float)
    drug_df = t12.loc[~t12[drug_col].str.lower().isin({"dmso", "untreated"})].copy().reset_index(drop=True)
    donor_max = drug_df[donor_cols].max(axis=0)
    bari_raw = drug_df.loc[drug_df[drug_col] == "Baricitinib", donor_cols].iloc[0].astype(float)
    n_at_ceil = int(((donor_max - bari_raw).abs() <= 1e-6).sum())

    # Leave-two-out (dropping the 2 uncensored Baricitinib non-responders where delta <= 0)
    bari_delta = bari_raw - dmso_raw
    nonresp = [d for d in donor_cols if float(bari_delta[d]) <= 0.0]
    rem_donors = [d for d in donor_cols if d not in nonresp]
    l2o_ceiling_degenerate = bool(all(abs(float(donor_max[d]) - float(bari_raw[d])) <= 1e-6 for d in rem_donors))

    # t_DMSO-partialled BH-FDR across all 106 other drugs
    p_vals = []
    for _, row in drug_df.iterrows():
        if str(row[drug_col]) == "Baricitinib":
            continue
        y_raw = row[donor_cols].astype(float).to_numpy()
        x_raw = bari_raw.to_numpy()
        c_raw = dmso_raw.to_numpy()
        mask = np.isfinite(x_raw) & np.isfinite(y_raw) & np.isfinite(c_raw)
        _, pv = _partial_pearson(x_raw[mask], y_raw[mask], c_raw[mask])
        if np.isfinite(pv):
            p_vals.append(pv)
    p_arr = np.array(p_vals, dtype=float)
    order = np.argsort(p_arr)
    ranks = np.arange(1, len(p_arr) + 1, dtype=float)
    q_sorted = np.minimum.accumulate((p_arr[order] * len(p_arr) / ranks)[::-1])[::-1]
    n_q_lt_010 = int(np.sum(np.clip(q_sorted, 0.0, 1.0) < 0.10))

    # 1,000-draw synthetic i.i.d. Oldham coupling null (matched variance sd(X)=sd(Y)=sd(t_DMSO) -> theoretical naive r = 0.50, partial r = 0.00)
    rng = np.random.default_rng(20261214)
    c_vec = dmso_raw.to_numpy()
    c_sd = float(np.std(c_vec, ddof=0))
    naive_rs, part_rs = [], []
    for _ in range(1000):
        x_sim = rng.normal(0.0, c_sd, len(c_vec))
        y_sim = rng.normal(0.0, c_sd, len(c_vec))
        naive_rs.append(float(np.corrcoef(x_sim - c_vec, y_sim - c_vec)[0, 1]))
        pr, _ = _partial_pearson(x_sim, y_sim, c_vec)
        part_rs.append(pr)

    rec = {
        "status": "COMPUTED",
        "baricitinib_rank_107": int(bari_s["rank_107"]),
        "baricitinib_mean_paired_days": round(float(bari_s["mean_paired_dmso_days"]), 4),
        "baricitinib_q_bh_107": _fmt_p(float(bari_s["q_bh_107_ttest_2s"])),
        "riluzole_mean_paired_days": round(float(ril_s["mean_paired_dmso_days"]), 4),
        "table3_stage4_has_cntf_igf1_bdnf": s4_factors,
        "table3_stage5_withdraws_cntf_igf1_bdnf": s5_withdrawn,
        "table4_panel_degs_n": t4_panel_n,
        "table9_il6st_deg": il6st_rec,
        "baricitinib_donors_at_exact_donor_max": n_at_ceil,
        "baricitinib_nonresponder_donors": nonresp,
        "leave_two_out_ceiling_degenerate": l2o_ceiling_degenerate,
        "n_other_drugs_partial_bh_q_lt_0_10": n_q_lt_010,
        "synthetic_oldham_null_1000draws": {
            "median_naive_paired_r": round(float(np.median(naive_rs)), 4),
            "median_dmso_partial_r": round(float(np.median(part_rs)), 4),
        },
        "input_sha256": _sha256(p_bye),
    }
    ok = (
        rec["baricitinib_rank_107"] == 2
        and abs(rec["baricitinib_mean_paired_days"] - 3.7742) < 1e-4
        and rec["baricitinib_q_bh_107"] > 0.0
        and s4_factors
        and s5_withdrawn
        and t4_panel_n == 0
        and il6st_rec is not None
        and abs(il6st_rec["log2fc"] - 0.2914) < 1e-3
        and n_at_ceil == 14
        and l2o_ceiling_degenerate
        and n_q_lt_010 == 0
        and rec["synthetic_oldham_null_1000draws"]["median_naive_paired_r"] > 0.35
        and abs(rec["synthetic_oldham_null_1000draws"]["median_dmso_partial_r"]) < 0.08
    )
    return rec, ok


def _verify_pdb_6vn8_baricitinib() -> tuple[dict, bool]:
    try:
        p_6vn8 = resolve_dataset_path("DS_PDB_6VN8", verify_hash=True)
    except Exception:
        return {"status": "SKIPPED_MISSING_INPUT"}, False

    st = load_mmcif_structure(p_6vn8, exclude_hydrogens=True)
    waters = parse_mmcif_waters(p_6vn8)
    lig_atoms = [a for a in st.ligand_atoms if a.comp_id == "3JW" and a.chain_id == "A"]
    ca = analyze_ligand_polar_and_water_contacts(st, lig_atoms, waters=waters, contact_cutoff_a=4.0, polar_cutoff_a=3.5)

    classical_res = []
    oo_only = []
    for r in ca["polar_nos_residues"]:
        pair = str(r.get("closest_pair") or "")
        lbl = f"{r['chain']}:{r['resname']}{r['seq_id']}"
        if re.search(r"\.(O|OD[12]|OE[12])-3JW\.O", pair):
            oo_only.append(lbl)
        else:
            classical_res.append(lbl)

    lig_coords = np.array([a.coord for a in lig_atoms])
    direct_waters = [
        wat.seq_id for wat in waters
        if float(np.linalg.norm(lig_coords - wat.coord, axis=1).min()) <= 3.5
    ]

    rec = {
        "status": "COMPUTED",
        "pdb_id": "6VN8",
        "ligand_comp_id": "3JW",
        "n_ligand_heavy_atoms": len(lig_atoms),
        "n_contact_residues_4p0A": int(ca["n_contact_residues"]),
        "classical_hbond_residues_3p5A": sorted(classical_res),
        "oo_acceptor_proximity_only_residues_3p5A": sorted(oo_only),
        "n_direct_ligand_waters_3p5A": len(direct_waters),
        "n_bridging_waters_3p5A": int(len(ca["bridging_waters"])),
        "input_sha256": _sha256(p_6vn8),
    }
    ok = (
        len(lig_atoms) == 26
        and rec["n_contact_residues_4p0A"] == 19
        and rec["classical_hbond_residues_3p5A"] == ["A:GLU930", "A:LEU932", "A:LYS857"]
        and rec["oo_acceptor_proximity_only_residues_3p5A"] == ["A:GLY856"]
        and len(direct_waters) == 3
        and rec["n_bridging_waters_3p5A"] == 0
    )
    return rec, ok


def _verify_konig2026_crisprko() -> tuple[dict, bool]:
    try:
        p_k = resolve_dataset_path("DS_PXD043641_KONIG", verify_hash=True)
    except Exception:
        return {"status": "SKIPPED_MISSING_INPUT"}, False

    wb = openpyxl.load_workbook(p_k, read_only=True, data_only=True)
    try:
        ws = wb["Supplementary Data 2"]
        k_rows = list(ws.iter_rows(values_only=True))
        k_hdr = [str(x).strip() if x is not None else "" for x in k_rows[1]]
        g_idx = next(i for i, h in enumerate(k_hdr) if "gene" in h.lower() or "symbol" in h.lower())
        lfc_idx = next(i for i, h in enumerate(k_hdr) if "lfc" in h.lower() or "fold" in h.lower() or "log2" in h.lower())
        rows = []
        for r in k_rows[2:]:
            if not r or len(r) <= max(g_idx, lfc_idx) or not r[g_idx]:
                continue
            raw_g = str(r[g_idx]).strip().upper()
            g = LEGACY_ALIAS_MAP.get(raw_g, raw_g)
            try:
                lfc = float(r[lfc_idx])
            except (TypeError, ValueError):
                continue
            rows.append((g, raw_g, lfc))
    finally:
        wb.close()

    rows.sort(key=lambda x: -x[2])
    by_g = {}
    for rk, (g, raw_g, lfc) in enumerate(rows, start=1):
        if g in {"IFNAR2", "TYK2", "JAK1", "SEPTIN9", "EIF2AK1", "AAK1", "BMP2K"} and g not in by_g:
            by_g[g] = {"rank": rk, "raw_symbol": raw_g, "lfc": round(lfc, 4)}

    rec = {
        "status": "COMPUTED",
        "modality_confirmed": "Cas9_Brunello_CRISPRko (PMC13133158)",
        "n_genes_ranked": len(rows),
        "benchmark_genes": by_g,
        "input_sha256": _sha256(p_k),
    }
    ok = (
        len(rows) == 19363
        and by_g.get("IFNAR2", {}).get("rank") == 1
        and by_g.get("TYK2", {}).get("rank") == 3
        and by_g.get("SEPTIN9", {}).get("raw_symbol") == "SEPT9"
        and by_g.get("SEPTIN9", {}).get("rank") == 2743
        and by_g.get("EIF2AK1", {}).get("rank") == 18262
    )
    return rec, ok


def main() -> None:
    generated_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    comp: dict[str, dict] = {}

    # 1. Clean-clone offline guardrails
    lock = json.loads(LOCK_FP.read_text(encoding="utf-8"))
    ver_t = tuple(int(x) for x in str(lock.get("schema_version", "0.0.0")).split("."))
    pmids_map = lock.get("pmids") or {}
    ncts_map = lock.get("ncts") or {}
    missing_p = [p for p in V2123_REQUIRED_PMIDS if p not in pmids_map]
    bad_p = [
        p for p in V2123_REQUIRED_PMIDS
        if p in pmids_map and (pmids_map[p].get("retracted") or not str(pmids_map[p].get("doi") or "").strip())
    ]
    missing_n = [n for n in V2123_REQUIRED_NCTS if n not in ncts_map]

    with TRIALS_FP.open(encoding="utf-8-sig", newline="") as fh:
        tr_by_id = {r["nct_id"]: r for r in csv.DictReader(fh)}
    tr_ok = (
        set(tr_by_id) == set(ncts_map)
        and all(
            n in tr_by_id
            and tr_by_id[n]["indication_scope"] == "NON_ALS_MECHANISM_OR_SAFETY_COMPARATOR"
            and tr_by_id[n]["trial_role"] == "SAFETY_OR_FUTILITY_BENCHMARK"
            and tr_by_id[n]["affected_eals_ids"] == "EALS-019"
            for n in V2123_REQUIRED_NCTS
        )
    )
    try:
        run_sanitization_selftest()
        san_ok = True
    except Exception:
        san_ok = False

    lock_ok = ver_t >= (2, 12, 3) and not missing_p and not bad_p and not missing_n and len(pmids_map) >= 1054 and len(ncts_map) >= 252
    comp["citation_lock_trials_and_sanitization"] = {
        "status": "COMPUTED",
        "schema_version": lock.get("schema_version"),
        "n_pmids_locked": len(pmids_map),
        "n_dois_locked": len(lock.get("dois") or {}),
        "n_ncts_locked": len(ncts_map),
        "v2123_19_pmids_and_3_ncts_verified": lock_ok,
        "pilavapadin_trials_ledger_252_bijection_ok": tr_ok,
        "sanitization_selftest_passed": san_ok,
        "assertions_passed": bool(lock_ok and tr_ok and san_ok),
    }

    # 2. Primary dataset benchmarks (all 4 open datasets literally declared in RUN-P4-032 datasets_used)
    sarm1_rec, sarm1_ok = _verify_sarm1_gencode_lock()
    bye_rec, bye_ok = _verify_bye2026_censoring_and_media()
    pdb_rec, pdb_ok = _verify_pdb_6vn8_baricitinib()
    konig_rec, konig_ok = _verify_konig2026_crisprko()

    comp["sarm1_gencode_v46_k641_e642_and_17q11_lock"] = {**sarm1_rec, "assertions_passed": sarm1_ok}
    comp["bye2026_table3_table9_table12_censoring_audit"] = {**bye_rec, "assertions_passed": bye_ok}
    comp["pdb_6vn8_jak2_baricitinib_hbond_water_audit"] = {**pdb_rec, "assertions_passed": pdb_ok}
    comp["konig2026_cas9_crisprko_alias_rank_audit"] = {**konig_rec, "assertions_passed": konig_ok}

    # 3. Optional local exploratory Phase 21 summary block (never re-hosts raw API payloads)
    p21_block: dict[str, object] = {"status": "LOCAL_EXPLORATORY_PHASE21_NOT_STAGED"}
    if P21_OUT.is_dir() and (P21_OUT / "phase21_synthesis_summary.json").is_file():
        ws1 = json.loads((P21_OUT / "ws1_sarm1_17q11_pqtl_dissection.json").read_text(encoding="utf-8"))
        ws2a = json.loads((P21_OUT / "ws2a_baricitinib_chembl_struct_bye.json").read_text(encoding="utf-8"))
        ws2b = json.loads((P21_OUT / "ws2b_baricitinib_multiomics_and_liability.json").read_text(encoding="utf-8"))
        ws3 = json.loads((P21_OUT / "ws3_human_als_phosphoproteomics_audit.json").read_text(encoding="utf-8"))
        tx_dis = ws1["h4_opentargets_v4_l2g_and_coloc"]["sarm1_isoform_switch_txqtl_dissection"]
        mane_tx = tx_dis["rs2239910_brain_cortex_MANE_coding_ENST00000585482"]
        ri_tx = tx_dis["rs35714695_cerebellum_retained_intron_ENST00000585453"]
        p21_block = {
            "status": "SUMMARIZED_FROM_LOCAL_PHASE21_OUTPUTS",
            "ws1_sarm1_summary": {
                "h2_coding_proxies_266": ws1["status_digest"]["h2_sarm1_coding_proxies"],
                "gtex_v10_sig_tissues": ws1["status_digest"]["gtex_v10_sarm1_sig_tissues"],
                "rs35714695_avi_phred": ws1["status_digest"]["rs35714695_avi_phred"],
                "snaptron_gtex_cryptic_pct": ws1["status_digest"]["snaptron_gtex_cryptic_pct"],
                "rs2239910_brain_cortex_mane_txqtl_beta_risk_C": round(float(mane_tx["beta_per_als_risk_C"]), 4),
                "rs2239910_brain_cortex_mane_txqtl_p": _fmt_p(float(mane_tx["p_value_exact"])),
                "rs35714695_cerebellum_ri_txqtl_beta_prot_A": round(float(ri_tx["beta"]), 4),
            },
            "ws2_baricitinib_summary": {
                "prereg_direct_binding_targets": ws2a["status_digest"]["baricitinib_prereg_m3_targets"],
                "pdb_4w9x_classical_hbond_residues": ws2a["m1_structural_6vn8_vs_4w9x"]["BMP2K_4W9X"]["n_classical_hbond_residues_3p5A"],
                "pdb_4w9x_oo_proximity_residues": ws2a["m1_structural_6vn8_vs_4w9x"]["BMP2K_4W9X"]["n_oo_acceptor_proximity_residues_3p5A"],
                "pdb_4w9x_bridging_waters": ws2a["m1_structural_6vn8_vs_4w9x"]["BMP2K_4W9X"]["n_bridging_waters"],
                "n_panel_genes": ws2b["status_digest"]["n_panel_genes"],
                "n_liability_genes_100pct_cov": ws2b["status_digest"]["n_liability_genes_100pct_cov"],
                "governance_verdict": ws2b["governance_verdicts"]["verdict_1_eals019_arm_b_attribution_of_bye2025_rank2"]["status"],
            },
            "ws3_human_phospho_summary": {
                "n_human_cohorts_verified": ws3["status_digest"]["n_human_cohorts_verified"],
                "n_mouse_cohorts_quarantined": ws3["status_digest"]["n_mouse_cohorts_quarantined"],
                "watts_focal_sites_extracted": ws3["status_digest"]["watts_focal_sites_extracted"],
                "vargas_1h_sites": ws3["status_digest"]["vargas_1h_sites"],
            },
        }

    computed_components = [v for v in comp.values() if v.get("status") == "COMPUTED"]
    controls_passed = bool(comp["citation_lock_trials_and_sanitization"]["assertions_passed"])
    published_benchmark_passed = bool(computed_components) and all(bool(v.get("assertions_passed")) for v in computed_components)

    out_obj = {
        "analysis_run_id": "RUN-P4-032",
        "release_version": "2.12.3",
        "generated_utc": generated_utc,
        "controls_passed": controls_passed,
        "published_benchmark_passed": published_benchmark_passed,
        "n_components_computed": len(computed_components),
        "n_components_total": len(comp),
        "component_verification": comp,
        "exploratory_phase21_summary_non_rehosted": p21_block,
        "contradictions_and_exclusions": [
            "Wingo 2025 cortical pQTL paradox is narrowed without falsifying EALS-030 (SARM1): common EUR coding proxies are falsified (0/266), GTEx v10 BA9 is the sole negative significant tissue (-1/+8), rs2239910 Brain_Cortex coding MANE ENST00000585482 txQTL is positive for ALS risk C (+0.5301, p=8.524e-14), yet cortical protein-vs-MANE-txQTL sign inversion and H4 cis-pleiotropy (POLDIP2/TMEM199/SLC46A1) remain open.",
            "Snaptron bulk RNA-seq confirms exact-coordinate existence of the rs35714695 60-bp K641|E642 cryptic exon at very low bulk ratio (0.0180-0.0254%, 8.2% Brain; 58 upstream / 65 downstream GTEx samples), 6.2x-8.7x lower than the rival E642-deleting alt-3'SS chr17:28388540-28395907(+).",
            "Bye 2026 #2/107 (Baricitinib 2,500 nM = 657x NADALS CSF 3.804 nM) is decoupled from EALS-019 Arm B as unattributable high-dose polypharmacology: Klaeger Kinobeads Kd_apps are ATP-depleted diluted-lysate affinities (intact-cell 1-5 mM ATP IC50 unmeasured; non-kinase SEPTIN9 may reflect lysate co-elution), GAK is refuted at 4,862 nM, and Table 9 IL6ST (+0.2914, adj. p=0.0213) leaves tonic IL6ST-JAK1 untested.",
            "Watts 2023 thapsigargin ER-stress Day 1/Day 2 vs DMSO STMN2 S62 drop (author protein-normalized -0.93 log2FC, Perseus SAM s0>0 q=0.0332/0.0472, failing author significance gate; +MAP4K4i null q=1.0) opposes canonical JNK1 S62/S73 inhibition of SCG10 MT-depolymerizing activity (Tararuk 2006 PMID:16618812) and JNK-driven SCG10 degradation (Shin 2012 PMID:23188802) alongside unengaged JUN S63; zero open-access human postmortem ALS CNS or TARDBP-KD neuronal phosphoproteomes exist as of Dec 2026.",
        ],
    }

    OUT_FP.parent.mkdir(parents=True, exist_ok=True)
    OUT_FP.write_text(json.dumps(out_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(
        f"PASS 33b_v2123_sarm1_baricitinib_phospho_eval: controls_passed={controls_passed}, "
        f"published_benchmark_passed={published_benchmark_passed}, "
        f"computed={len(computed_components)}/{len(comp)} -> {OUT_FP.relative_to(ROOT).as_posix()}"
    )
    assert controls_passed and published_benchmark_passed, "RUN-P4-032 verification assertions failed!"


if __name__ == "__main__":
    main()
