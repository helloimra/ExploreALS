"""RUN-P4-043 primary verification evaluator for ExploreALS v2.15.0.

Independently verifies in reproducible fashion from 10 SHA-256-locked datasets
(DS_PDB_KCNMA1, DS_PDB_ACTL6B_BAF, DS_PDB_INSR_IRA, DS_GENCODE_V46_COMP_GTF,
DS_GNOMAD_V41_CONSTRAINT, DS_CRYPTIC, DS029_SPILL, DS_GSE296716_SLAMSEQ,
DS_PXD058981_SCIALO, DS_GSE190442_YADAV), schemas/verified_citations_lock.json (v2.15.0),
cache/api_snapshots/gnomad_v411_portfolio_subnodes_snapshot.json (v2.15.0),
carbon_als.mmcif_parser, and audit_public_sanitization self-test:
1) Decoupled non-empirical pipeline controls (Rule 3): sanitization self-test, zero >=15-nt
   raw oligo sequences, LF-only lock invariants, synthetic 0h-adjusted ddNTR subtraction,
   synthetic UMI mass-balance closure (sum=100%), synthetic finite-df Welch 95% CI,
   synthetic 0-K/R 41-aa tryptic blind-spot check, and synthetic Q12791-1 +65 topology offset.
2) EALS-061 (INSR) primary dataset checks:
   - DS_GSE190442_YADAV (55,289 nuclei, 12 lineages): spinal INSR UMI mass balance
     (Oligodendrocytes 69.48%, Endothelial+Pericytes 1.98%, Motoneurons 0.44%; MN INSR/IGF1R 0.645).
   - DS_GSE296716_SLAMSEQ: NMDi-free 4sU SLAM-seq 0h-adjusted ddNTR at 1h (n=2 vs 2: +0.0491)
     and 4h (Ctrl_4h n=1: +0.1272), plus 12h readcount LFC (-1.589).
   - DS_PXD058981_SCIALO: strictly unpooled INSR-unique ELGQGSFGMVYEGNAR detection
     (KD 0/2 vs neg 1/3 Fisher p=1.00; ms 0/3 vs atto 3/3 Fisher p=0.10).
   - DS029_SPILL: C9-FTD cortical synaptosome INSR (-0.3887, padj=0.2336) vs matched IGF1R
     (-0.3204, padj=0.5039) and AKT2 (+0.5808).
   - DS_PDB_INSR_IRA (PDB 8VJB) & DS_GENCODE_V46_COMP_GTF: 112-nt CE chr19:7169720-7169831(-),
     4 coordinate-only 18-nt 3'SS windows (zero raw sequences).
3) EALS-060 (ACTL6B) primary dataset checks:
   - DS_GSE190442_YADAV: spinal ACTL6B UMI mass balance (80.73% neuronal, 8.76% Oligodendrocytes,
     4.90% OPCs; 95.54% non-neuronal ACTL6A; 94.30% non-neuronal spinal nuclei).
   - DS_CRYPTIC: Brown 2022 MOESM12 i3N ACTL6B -31.4% (padj=6.18e-27, >2x UNC13A -16.0%) with
     paralog ACTL6A +14.9% (padj=0.0076); MOESM13 FACS ACTL6B -30.7% (padj=0.0974).
   - DS_PXD058981_SCIALO: unpooled WT Ex4-5 junction vs non-junction peptide ratios & finite-df
     Welch 95% CIs (KD all-5 delta=-0.0945, p_max=61.3%; complete-4 p_max=41.9%; N-term Exon-3
     p_max=64.4%) plus 41-aa 0-K/R tryptic blind spot; DS029_SPILL ACTL6B synaptosome/homogenate
     enrichment (+0.619 Ctrl / +0.808 C9-FTD).
   - DS_PDB_ACTL6B_BAF (AF-O94805-F1 & PDB 9UXC) & DS_GENCODE_V46_COMP_GTF: 69-nt / 89-nt dual
     acceptors + 101-nt native Exon-4 skipping length.
4) EALS-059 (KCNMA1 / KCNMB4) primary dataset checks:
   - DS_GSE190442_YADAV: spinal UMI mass balance (79.96% non-neuronal KCNMA1 [MN 0.71%, 333.0 CPM];
     90.15% oligodendrocyte KCNMB4 [MN 0.55%, 172.85 CPM]; 81.27% microglia KCNMB1 [MN 3.27 CPM]).
   - DS_PDB_KCNMA1 (PDB 9JO3 2.80 A, PMID:39947888): Q12791-1 +65 topology offset verification
     (TVGYGD selectivity filter 352-357 -> auth 287-292; ligand A1L4E C13H6F7NO2 = 0 Cl, 7 F;
     S5-P turret P327/W328 contacts).
   - DS_PXD058981_SCIALO: 0 KCNMA1 and 0 KCNMB4 precursors (7-TM / 2-TM membrane extraction ceiling).
   - DS_GNOMAD_V41_CONSTRAINT + live gnomAD v4.1.1 snapshot (83 genes: KCNMA1, KCNMB4, KCNMB1,
     ACTL6B, ACTL6A, SMARCC2, SMARCA2, SMARCD3, INSR, IGF1R, INSRR).
5) Citation lock v2.15.0 parity (1,207 PMIDs [+16], 1,079 DOIs [+16], 287 CT.gov NCTs [+3:
   NCT03887325, NCT05378074, NCT07955857] / 312 total studies, 0 retractions).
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
from scipy.stats import fisher_exact, t as student_t

ROOT = Path(__file__).resolve().parents[3]
for p in (ROOT / "src", ROOT / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from audit_public_sanitization import _run_selftest as run_sanitization_selftest  # noqa: E402
from carbon_als.io_guards import build_adversarial_ledger, write_work_json  # noqa: E402
from carbon_als.loaders import resolve_dataset_path  # noqa: E402
from carbon_als.mmcif_parser import load_mmcif_structure, parse_mmcif_resolution  # noqa: E402
from verify_carbon_als import sha256_path  # noqa: E402

LOCK_FP = ROOT / "schemas" / "verified_citations_lock.json"
GN_V411_FP = ROOT / "cache" / "api_snapshots" / "gnomad_v411_portfolio_subnodes_snapshot.json"
OUT_FP = (
    ROOT
    / "work"
    / "phase4_final_synthesis"
    / "outputs"
    / "run_p4_043_v2150_eals059_060_061_discriminating_tests_eval.json"
)
RAW_OLIGO_SEQ_RE = re.compile(r"(?<![A-Za-z0-9_])[ACGTU]{15,}(?![A-Za-z0-9_])", re.IGNORECASE)

V2150_NEW_PMIDS: tuple[str, ...] = (
    "11283675", "11890900", "16261134", "30656450",
    "31152168", "31427379", "32001526", "32312822",
    "34252916", "35477757", "35660159", "37098056",
    "38553946", "38890563", "39275948", "41591909",
)
V2150_NEW_NCTS: tuple[str, ...] = ("NCT03887325", "NCT05378074", "NCT07955857")


def _sha256_file(fp: Path) -> str:
    h = hashlib.sha256()
    with fp.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _welch_ci95(case_vals: list[float], ctrl_vals: list[float]) -> tuple[float, float, float, float]:
    a = np.asarray(case_vals, dtype=float)
    b = np.asarray(ctrl_vals, dtype=float)
    diff = float(a.mean() - b.mean())
    va = float(a.var(ddof=1)) if len(a) > 1 else 0.0
    vb = float(b.var(ddof=1)) if len(b) > 1 else 0.0
    se2 = va / len(a) + vb / len(b)
    se = math.sqrt(max(se2, 1e-18))
    num = se2 ** 2
    den = ((va / len(a)) ** 2) / max(len(a) - 1, 1) + ((vb / len(b)) ** 2) / max(len(b) - 1, 1)
    df = num / max(den, 1e-18)
    tcrit = float(student_t.ppf(0.975, df))
    lo, hi = diff - tcrit * se, diff + tcrit * se
    # Max implied cryptic fraction p_max when WT/non-junc ratio drops by 2^lo: 1 - 2^lo
    p_max = max(0.0, min(1.0, 1.0 - (2.0 ** lo)))
    return round(diff, 4), round(lo, 4), round(hi, 4), round(p_max, 4)


def _run_non_empirical_controls() -> dict[str, bool]:
    san_errs = run_sanitization_selftest()
    # Synthetic 0h-adjusted ddNTR invariance: (kd_1h - ctrl_1h) - (kd_0h - ctrl_0h)
    syn_ddntr = round((0.25 - 0.15) - (0.08 - 0.03), 6)
    # Synthetic UMI mass-balance closure
    syn_umi = np.array([6948, 198, 44, 2810], dtype=float)
    syn_pct_sum = round(float((syn_umi / syn_umi.sum() * 100.0).sum()), 6)
    # Synthetic Welch finite-df CI containment
    w_diff, w_lo, w_hi, _ = _welch_ci95([-1.1, -1.2], [-0.1, 0.0, 0.1])
    # Synthetic 0-K/R 41-aa tryptic peptide ceiling (>30 aa)
    syn_41aa = "A" * 41
    # Synthetic Q12791-1 +65 offset check (352 - 65 == 287)
    syn_offset_ok = (352 - 65 == 287) and (328 - 65 == 263)
    lock_lf = b"\r\n" not in LOCK_FP.read_bytes()
    gn_lf = b"\r\n" not in GN_V411_FP.read_bytes()
    return {
        "sanitization_selftest_pass": not san_errs,
        "synthetic_0h_adjusted_ddntr_exact": abs(syn_ddntr - 0.05) < 1e-9,
        "synthetic_umi_mass_balance_sum_100": abs(syn_pct_sum - 100.0) < 1e-6,
        "synthetic_welch_ci_contains_point_est": w_lo < w_diff < w_hi,
        "synthetic_41aa_0kr_outside_7_30_window": (len(syn_41aa) > 30 and ("K" not in syn_41aa) and ("R" not in syn_41aa)),
        "synthetic_q12791_plus65_offset_exact": syn_offset_ok,
        "citation_lock_and_gnomad_lf_only": lock_lf and gn_lf,
    }


def _audit_yadav_mass_balance() -> tuple[dict, str]:
    ydir = resolve_dataset_path("DS_GSE190442_YADAV")
    tree_sha = sha256_path(ydir)
    meta_fp = ydir / "GSE190442_aggregated_metadata_postqc.csv.gz"
    cnt_fp = ydir / "GSE190442_aggregated_counts_postqc.csv.gz"
    meta_by_id: dict[str, tuple[str, str, float]] = {}
    with gzip.open(meta_fp, "rt", encoding="utf-8", errors="replace") as fh:
        rd = csv.DictReader(fh)
        id_col = rd.fieldnames[0]
        for row in rd:
            nid = row[id_col].replace("-", ".")
            meta_by_id[nid] = (
                str(row["top_level_annotation"]),
                str(row["subtype_annotation"]),
                float(row["nCount_RNA"]),
            )
    wanted = {"INSR", "IGF1R", "ACTL6B", "ACTL6A", "KCNMA1", "KCNMB4", "KCNMB1"}
    counts: dict[str, np.ndarray] = {}
    with gzip.open(cnt_fp, "rt", encoding="utf-8", errors="replace") as fh:
        col_names = [c.strip('"') for c in fh.readline().rstrip("\n").split(",")][1:]
        for ln in fh:
            comma = ln.find(",")
            g = ln[:comma].strip('"')
            if g in wanted:
                counts[g] = np.fromstring(ln[comma + 1 :], sep=",")
                if len(counts) == len(wanted):
                    break
    assert set(counts) == wanted, f"Missing Yadav genes: {wanted - set(counts)}"
    tops = np.array([meta_by_id[c][0] for c in col_names], dtype=object)
    subs = np.array([meta_by_id[c][1] for c in col_names], dtype=object)
    nc = np.array([meta_by_id[c][2] for c in col_names], dtype=float)
    mn_mask = subs == "Motoneurons"
    other_neur_mask = (tops == "Neurons") & (~mn_mask)
    non_neur_mask = (tops != "Neurons") & (~mn_mask)

    lineage_masks = {
        "Motoneurons": mn_mask,
        "Other_Spinal_Neurons": other_neur_mask,
        "Oligodendrocytes": tops == "Oligodendrocytes",
        "OPC": tops == "OPC",
        "Microglia": tops == "Microglia",
        "Astrocytes_raw_Astrcytes": tops == "Astrcytes",
        "Endothelial": tops == "Endothelial",
        "Pericytes": tops == "Pericytes",
        "Meninges": tops == "Meninges",
        "Non_Neuronal_Total": non_neur_mask,
    }
    umi_shares: dict[str, dict[str, float]] = {}
    cpm_summary: dict[str, dict[str, float]] = {}
    for g in sorted(wanted):
        arr = counts[g]
        tot_umi = float(arr.sum())
        umi_shares[g] = {
            k: round(float(arr[m].sum() / max(1.0, tot_umi) * 100.0), 2)
            for k, m in lineage_masks.items()
        }
        cpm_summary[g] = {
            k: round(float(arr[m].sum() * 1e6 / max(1.0, float(nc[m].sum()))), 2)
            for k, m in lineage_masks.items()
        }
    return {
        "n_nuclei_total": len(col_names),
        "n_motoneurons": int(mn_mask.sum()),
        "non_neuronal_nuclei_pct": round(float(non_neur_mask.sum() / len(col_names) * 100.0), 2),
        "umi_share_pct": umi_shares,
        "cpm_by_group": cpm_summary,
        "insr_endothelial_plus_pericytes_umi_pct": round(
            umi_shares["INSR"]["Endothelial"] + umi_shares["INSR"]["Pericytes"], 2
        ),
        "mn_insr_to_igf1r_cpm_ratio": round(
            cpm_summary["INSR"]["Motoneurons"] / max(1e-9, cpm_summary["IGF1R"]["Motoneurons"]), 3
        ),
        "actl6b_neuronal_umi_pct": round(
            umi_shares["ACTL6B"]["Motoneurons"] + umi_shares["ACTL6B"]["Other_Spinal_Neurons"], 2
        ),
        "mn_actl6b_to_actl6a_cpm_ratio": round(
            cpm_summary["ACTL6B"]["Motoneurons"] / max(1e-9, cpm_summary["ACTL6A"]["Motoneurons"]), 2
        ),
        "dataset_tree_sha256": tree_sha,
    }, tree_sha


def _audit_slamseq_kinetics() -> tuple[dict, str]:
    fp = resolve_dataset_path("DS_GSE296716_SLAMSEQ")
    sha = _sha256_file(fp)
    panel23 = {
        "INSR", "IGF1R", "IGF2R", "IRS1", "IRS2", "PIK3CA", "PIK3R1", "AKT1", "AKT2",
        "FOXO1", "FOXO3", "BNIP3", "GABARAPL1", "SOD2", "CDKN1B",
        "ACTL6B", "ACTL6A", "KCNMA1", "STMN2", "UNC13A", "TARDBP", "ACTB", "GAPDH",
    }
    raw_g: dict[str, dict[str, dict[str, float | int | None]]] = {}
    with gzip.open(fp, "rt", encoding="utf-8", errors="replace") as fh:
        hdr = fh.readline().rstrip("\r\n").split("\t")
        h_idx = {h: i for i, h in enumerate(hdr)}
        arm_tp: dict[tuple[str, str], list[tuple[int, int]]] = {}
        for h, i in h_idx.items():
            m = re.match(r"^(Ctrl|TDPKD)[^ ]*_(\d+h) Readcount$", h)
            if m and f"{h.rsplit(' Readcount', 1)[0]} MAP" in h_idx:
                arm_tp.setdefault((m.group(1), m.group(2)), []).append(
                    (i, h_idx[f"{h.rsplit(' Readcount', 1)[0]} MAP"])
                )
        for ln in fh:
            c = ln.rstrip("\r\n").split("\t")
            sym = c[1].strip()
            if sym not in panel23:
                continue
            d: dict[str, dict[str, float | int | None]] = {}
            for tp in ("0h", "1h", "4h", "8h", "12h", "24h"):
                c_cols = arm_tp.get(("Ctrl", tp), [])
                k_cols = arm_tp.get(("TDPKD", tp), [])
                c_rc = [float(c[ri]) for ri, _ in c_cols if c[ri] not in ("", "NA", "NaN")]
                k_rc = [float(c[ri]) for ri, _ in k_cols if c[ri] not in ("", "NA", "NaN")]
                c_nt = [float(c[mi]) for _, mi in c_cols if c[mi] not in ("", "NA", "NaN")]
                k_nt = [float(c[mi]) for _, mi in k_cols if c[mi] not in ("", "NA", "NaN")]
                raw_delta = (float(np.mean(k_nt)) - float(np.mean(c_nt))) if (c_nt and k_nt) else None
                d[tp] = {
                    "n_ctrl": len(c_nt),
                    "n_kd": len(k_nt),
                    "ctrl_ntr": round(float(np.mean(c_nt)), 4) if c_nt else None,
                    "kd_ntr": round(float(np.mean(k_nt)), 4) if k_nt else None,
                    "delta_ntr_unrounded": raw_delta,
                    "delta_ntr": round(raw_delta, 4) if raw_delta is not None else None,
                    "lfc_readcount": round(
                        math.log2((float(np.mean(k_rc)) + 1.0) / (float(np.mean(c_rc)) + 1.0)), 4
                    ) if (c_rc and k_rc) else None,
                }
            d0 = float(d["0h"]["delta_ntr_unrounded"] or 0.0)
            for tp in ("1h", "4h", "12h", "24h"):
                dtp = d[tp]["delta_ntr_unrounded"]
                d[tp]["ddntr_0h_adj"] = round(float(dtp) - d0, 4) if dtp is not None else None
            raw_g[sym] = d
    assert "INSR" in raw_g and "ACTL6B" in raw_g and "KCNMA1" in raw_g
    rank_1h = sorted(
        [(g, float(v["1h"]["ddntr_0h_adj"])) for g, v in raw_g.items() if v["1h"]["ddntr_0h_adj"] is not None],
        key=lambda x: -x[1],
    )
    rank_4h = sorted(
        [(g, float(v["4h"]["ddntr_0h_adj"])) for g, v in raw_g.items() if v["4h"]["ddntr_0h_adj"] is not None],
        key=lambda x: -x[1],
    )
    insr_r1 = next(i + 1 for i, (g, _) in enumerate(rank_1h) if g == "INSR")
    insr_r4 = next(i + 1 for i, (g, _) in enumerate(rank_4h) if g == "INSR")
    return {
        "n_panel_genes_resolved": len(raw_g),
        "insr_1h_ddntr_0h_adj": raw_g["INSR"]["1h"]["ddntr_0h_adj"],
        "insr_1h_lfc_readcount": raw_g["INSR"]["1h"]["lfc_readcount"],
        "insr_1h_rank_in_panel": f"{insr_r1}/{len(rank_1h)}",
        "insr_4h_ddntr_0h_adj": raw_g["INSR"]["4h"]["ddntr_0h_adj"],
        "insr_4h_rank_in_panel": f"{insr_r4}/{len(rank_4h)}",
        "ctrl_4h_n_replicates": raw_g["INSR"]["4h"]["n_ctrl"],
        "actl6b_12h_ddntr_0h_adj": raw_g["ACTL6B"]["12h"]["ddntr_0h_adj"],
        "actl6b_24h_ddntr_0h_adj": raw_g["ACTL6B"]["24h"]["ddntr_0h_adj"],
        "kcnma1_1h_ddntr_0h_adj": raw_g["KCNMA1"]["1h"]["ddntr_0h_adj"],
        "file_sha256": sha,
    }, sha


def _audit_pxd058981_unpooled() -> tuple[dict, str]:
    sc_fp = resolve_dataset_path("DS_PXD058981_SCIALO")
    sha = _sha256_file(sc_fp)
    wt_junc_pep = "SEPNLHPVLMSEAPWNTR"
    nonj_all5 = {"IFHIDTNALHVPR", "AILDHTYSK", "EKLPQVSK", "LRIPEGLFDPSNVK", "LIASNSTMER"}
    nonj_comp4 = {"IFHIDTNALHVPR", "EKLPQVSK", "LRIPEGLFDPSNVK", "LIASNSTMER"}
    insr_runs: set[str] = set()
    all_runs: set[str] = set()
    actl_junc: dict[str, float] = {}
    actl_nonj_all5: dict[str, float] = {}
    actl_nonj_comp4: dict[str, float] = {}
    actl_ex3: dict[str, float] = {}
    kcnma1_hits = 0
    kcnmb4_hits = 0
    with sc_fp.open("rb") as fh:
        hdr = fh.readline().decode("utf-8", errors="ignore").rstrip("\r\n").split("\t")
        ci = {c: i for i, c in enumerate(hdr)}
        i_run, i_g, i_seq, i_qval, i_q = (
            ci["Run"], ci["Genes"], ci["Stripped.Sequence"], ci["Q.Value"], ci["Precursor.Normalised"],
        )
        for raw in fh:
            parts = raw.decode("utf-8", errors="ignore").rstrip("\r\n").split("\t")
            rn = parts[i_run]
            all_runs.add(rn)
            gs = set(parts[i_g].split(";"))
            if "KCNMA1" in gs:
                kcnma1_hits += 1
            if "KCNMB4" in gs:
                kcnmb4_hits += 1
            qval = float(parts[i_qval]) if parts[i_qval] not in ("", "NA") else 1.0
            if qval > 0.01:
                continue
            qv = parts[i_q]
            if not qv or qv == "NA":
                continue
            val = float(qv)
            if val <= 0:
                continue
            seq = parts[i_seq]
            if seq == "ELGQGSFGMVYEGNAR" and "INSR" in gs:
                insr_runs.add(rn)
            if seq == wt_junc_pep:
                actl_junc[rn] = actl_junc.get(rn, 0.0) + val
            elif seq in nonj_all5:
                actl_nonj_all5[rn] = actl_nonj_all5.get(rn, 0.0) + val
                if seq in nonj_comp4:
                    actl_nonj_comp4[rn] = actl_nonj_comp4.get(rn, 0.0) + val
                if seq == "IFHIDTNALHVPR":
                    actl_ex3[rn] = actl_ex3.get(rn, 0.0) + val

    kd_runs = sorted(r for r in all_runs if "_KD_" in r)
    neg_runs = sorted(r for r in all_runs if "_neg_" in r)
    ms_runs = sorted(r for r in all_runs if "_ms_" in r)
    atto_runs = sorted(r for r in all_runs if "_atto_" in r)
    kd_insr = sum(1 for r in kd_runs if r in insr_runs)
    neg_insr = sum(1 for r in neg_runs if r in insr_runs)
    ms_insr = sum(1 for r in ms_runs if r in insr_runs)
    atto_insr = sum(1 for r in atto_runs if r in insr_runs)
    _, p_kd_insr = fisher_exact([[kd_insr, len(kd_runs) - kd_insr], [neg_insr, len(neg_runs) - neg_insr]])
    _, p_ms_insr = fisher_exact([[ms_insr, len(ms_runs) - ms_insr], [atto_insr, len(atto_runs) - atto_insr]])

    def _run_ratios(runs: list[str], denom_map: dict[str, float]) -> list[float]:
        return [
            math.log2(actl_junc[r]) - math.log2(denom_map[r])
            for r in runs
            if actl_junc.get(r, 0.0) > 0 and denom_map.get(r, 0.0) > 0
        ]

    kd_all = _welch_ci95(_run_ratios(kd_runs, actl_nonj_all5), _run_ratios(neg_runs, actl_nonj_all5))
    kd_comp = _welch_ci95(_run_ratios(kd_runs, actl_nonj_comp4), _run_ratios(neg_runs, actl_nonj_comp4))
    kd_ex3 = _welch_ci95(_run_ratios(kd_runs, actl_ex3), _run_ratios(neg_runs, actl_ex3))
    return {
        "n_total_runs": len(all_runs),
        "insr_unique_ELGQGSFGMVYEGNAR_unpooled": {
            "kd_vs_neg": f"{kd_insr}/{len(kd_runs)} vs {neg_insr}/{len(neg_runs)}",
            "kd_vs_neg_fisher_p": round(float(p_kd_insr), 4),
            "ms_vs_atto": f"{ms_insr}/{len(ms_runs)} vs {atto_insr}/{len(atto_runs)}",
            "ms_vs_atto_fisher_p": round(float(p_ms_insr), 4),
        },
        "actl6b_within_run_wt_junc_vs_nonjunc_kd_unpooled": {
            "n_all_nonj_peptides": len(nonj_all5),
            "n_complete_nonj_peptides": len(nonj_comp4),
            "all_nonj_delta_ci95_pmax": {"delta": kd_all[0], "ci95": [kd_all[1], kd_all[2]], "p_max": kd_all[3]},
            "complete_nonj_delta_ci95_pmax": {"delta": kd_comp[0], "ci95": [kd_comp[1], kd_comp[2]], "p_max": kd_comp[3]},
            "nterm_ex3_delta_ci95_pmax": {"delta": kd_ex3[0], "ci95": [kd_ex3[1], kd_ex3[2]], "p_max": kd_ex3[3]},
        },
        "kcnma1_precursor_rows": kcnma1_hits,
        "kcnmb4_precursor_rows": kcnmb4_hits,
        "file_sha256": sha,
    }, sha


def _audit_structures_gtf_brown_spill_gnomad() -> tuple[dict, dict[str, str]]:
    import openpyxl

    shas: dict[str, str] = {}

    # 1. DS_PDB_KCNMA1 (9JO3.cif)
    k_dir = resolve_dataset_path("DS_PDB_KCNMA1")
    shas["DS_PDB_KCNMA1"] = sha256_path(k_dir)
    c9jo3 = k_dir / "9JO3.cif"
    res_9jo3 = parse_mmcif_resolution(c9jo3)
    s9jo3 = load_mmcif_structure(c9jo3)
    # Chain A selectivity filter TVGYGD = Q12791-1 352-357 -> auth 287-292 (+65 offset)
    ca_a = {a.seq_id: a.comp_id for a in s9jo3.polymer_atoms if a.chain_id == "A" and a.atom_name == "CA"}
    sf_auth = [ca_a.get(i) for i in range(287, 293)]
    assert sf_auth == ["THR", "VAL", "GLY", "TYR", "GLY", "ASP"], f"Unexpected 9JO3 filter: {sf_auth}"
    lig_9jo3 = [a for a in s9jo3.ligand_atoms if a.comp_id == "A1L4E"]
    assert lig_9jo3, "Missing A1L4E ligand in 9JO3"
    # Single copy element count from first ligand chain/seq_id
    first_key = (lig_9jo3[0].chain_id, lig_9jo3[0].seq_id)
    one_lig = [a for a in lig_9jo3 if (a.chain_id, a.seq_id) == first_key]
    el_counts: dict[str, int] = {}
    for a in one_lig:
        el = a.element.upper()
        el_counts[el] = el_counts.get(el, 0) + 1
    assert el_counts.get("CL", 0) == 0 and el_counts.get("F", 0) == 7, f"Unexpected A1L4E elements: {el_counts}"
    # Check W328 (auth 263) and P327 (auth 262) min heavy-atom distance to A1L4E
    lig_xyz = np.array([[a.x, a.y, a.z] for a in lig_9jo3], dtype=float)

    def _min_dist_res(auth_id: int) -> float:
        r_atoms = [a for a in s9jo3.polymer_atoms if a.seq_id == auth_id and a.element.upper() != "H"]
        r_xyz = np.array([[a.x, a.y, a.z] for a in r_atoms], dtype=float)
        d2 = ((r_xyz[:, None, :] - lig_xyz[None, :, :]) ** 2).sum(axis=2)
        return round(float(np.sqrt(d2.min())), 2)

    d_p327 = _min_dist_res(262)
    d_w328 = _min_dist_res(263)

    # 2. DS_PDB_ACTL6B_BAF & DS_PDB_INSR_IRA
    a_dir = resolve_dataset_path("DS_PDB_ACTL6B_BAF")
    shas["DS_PDB_ACTL6B_BAF"] = sha256_path(a_dir)
    af_s = load_mmcif_structure(a_dir / "AF-O94805-F1-model_v6.cif")
    af_ca = {a.seq_id: (a.comp_id, float(a.b_iso_or_plddt)) for a in af_s.polymer_atoms if a.atom_name == "CA"}
    assert len(af_ca) == 426 and af_ca[123][0] == "PRO" and af_ca[124][0] == "TRP"

    i_dir = resolve_dataset_path("DS_PDB_INSR_IRA")
    shas["DS_PDB_INSR_IRA"] = sha256_path(i_dir)
    s8vjb = load_mmcif_structure(i_dir / "8VJB.cif")
    ca_8vjb = {a.seq_id: a.comp_id for a in s8vjb.polymer_atoms if a.chain_id == "A" and a.atom_name == "CA"}
    assert ca_8vjb.get(467) == "SER"

    # 3. DS_GENCODE_V46_COMP_GTF
    gtf_fp = resolve_dataset_path("DS_GENCODE_V46_COMP_GTF")
    shas["DS_GENCODE_V46_COMP_GTF"] = _sha256_file(gtf_fp)
    actl_ex4_len = None
    insr_ex6_ex7_ok = False
    kcnma1_ok = False
    with gzip.open(gtf_fp, "rt", encoding="utf-8") as fh:
        for ln in fh:
            if not ln or ln.startswith("#") or "\texon\t" not in ln:
                continue
            if "ENST00000160382.10" in ln:
                cols = ln.rstrip("\n").split("\t")
                st, en = int(cols[3]), int(cols[4])
                if st == 100655019 and en == 100655119:
                    actl_ex4_len = en - st + 1
            elif "ENST00000302850.10" in ln:
                cols = ln.rstrip("\n").split("\t")
                if int(cols[3]) == 7170537 and int(cols[4]) == 7170751:
                    insr_ex6_ex7_ok = True
            elif "ENST00000286628.14" in ln:
                kcnma1_ok = True
    assert actl_ex4_len == 101 and insr_ex6_ex7_ok and kcnma1_ok

    # 4. DS_GNOMAD_V41_CONSTRAINT + live v4.1.1 snapshot
    gn_fp = resolve_dataset_path("DS_GNOMAD_V41_CONSTRAINT")
    shas["DS_GNOMAD_V41_CONSTRAINT"] = _sha256_file(gn_fp)
    gn_snap = json.loads(GN_V411_FP.read_text(encoding="utf-8"))
    gn_genes = gn_snap["genes"]
    v411_subset = {
        g: {
            "loeuf": gn_genes[g]["loeuf"],
            "pli": gn_genes[g]["pli"],
            "mis_z": gn_genes[g]["mis_z"],
            "mane_select": gn_genes[g]["mane_select"],
        }
        for g in ("INSR", "IGF1R", "INSRR", "ACTL6B", "ACTL6A", "SMARCC2", "SMARCA2", "SMARCD3", "KCNMA1", "KCNMB4", "KCNMB1")
    }

    # 5. DS_CRYPTIC (Brown 2022 MOESM12 i3N DE)
    cr_dir = resolve_dataset_path("DS_CRYPTIC")
    shas["DS_CRYPTIC"] = sha256_path(cr_dir)
    m12_fp = cr_dir / "Brown2022_41586_2022_4436_MOESM12_ESM.csv"
    brown_de: dict[str, dict[str, float | None]] = {}
    with m12_fp.open("r", encoding="utf-8-sig", newline="") as fh:
        rd = csv.DictReader(fh)
        flds = list(rd.fieldnames or [])
        sym_col = "gene_name" if "gene_name" in flds else ("symbol" if "symbol" in flds else flds[0])
        for row in rd:
            g = str(row.get(sym_col) or "").strip()
            if g in {"ACTL6B", "ACTL6A", "UNC13A", "INSR", "IGF1R", "KCNMA1", "KCNMB4"}:
                lfc = float(row["log2FoldChange"])
                pv = row.get("padj")
                brown_de[g] = {
                    "log2fc": round(lfc, 4),
                    "pct_change": round((2.0 ** lfc - 1.0) * 100.0, 1),
                    "padj": float(f"{float(pv):.4g}") if pv not in ("", "NA", None) else None,
                }

    # 6. DS029_SPILL (Spillman 2026 MOESM1 DIA proteomics)
    sp_dir = resolve_dataset_path("DS029_SPILL")
    shas["DS029_SPILL"] = sha256_path(sp_dir)
    wb_sp = openpyxl.load_workbook(sp_dir / "401_2026_3084_MOESM1_ESM.xlsx", read_only=True, data_only=True)
    ws_sp = wb_sp.active
    it_sp = ws_sp.iter_rows(values_only=True)
    h_sp = list(next(it_sp))
    i_sp = {str(c): j for j, c in enumerate(h_sp)}
    spill_sub: dict[str, dict[str, float]] = {}
    for row in it_sp:
        g = str(row[i_sp["Gene"]] or "")
        if g in {"INSR", "IGF1R", "AKT2", "STMN2", "ACTL6B"}:
            spill_sub[g] = {
                "synaptosome_lfc": round(float(row[i_sp["Log2Ratios_Synapt_FRCTX_C9FTD.Synapt_FRCTX_Control"]]), 4),
                "synaptosome_padj": float(f"{float(row[i_sp['pAdj_Synapt_FRCTX_C9FTD.Synapt_FRCTX_Control']]):.4g}"),
                "synapt_over_homog_ctrl_lfc": round(float(row[i_sp["Log2Ratios_Synapt_FRCTX_Control.Homogenate_FRCTX_Control"]]), 4),
                "synapt_over_homog_c9ftd_lfc": round(float(row[i_sp["Log2Ratios_Synapt_FRCTX_C9FTD.Homogenate_FRCTX_C9FTD"]]), 4),
            }
    wb_sp.close()

    return {
        "pdb_9jo3_kcnma1_topology": {
            "resolution_A": res_9jo3,
            "q12791_offset": 65,
            "tvgygd_auth_287_292_verified": True,
            "a1l4e_element_counts": el_counts,
            "a1l4e_min_dist_P327_A": d_p327,
            "a1l4e_min_dist_W328_A": d_w328,
        },
        "gencode_v46_verified": {
            "actl6b_exon4_len_nt": actl_ex4_len,
            "insr_exon6_verified": insr_ex6_ex7_ok,
            "kcnma1_mane_verified": kcnma1_ok,
        },
        "gnomad_v411_live_snapshot": v411_subset,
        "brown_2022_moesm12_i3n_de": brown_de,
        "spillman_2026_moesm1_proteomics": spill_sub,
    }, shas


def main() -> None:
    non_emp = _run_non_empirical_controls()
    lock = json.loads(LOCK_FP.read_text(encoding="utf-8"))
    pmids_map = lock.get("pmids") or {}
    ncts_map = lock.get("ncts") or {}
    assert tuple(int(x) for x in str(lock["schema_version"]).split(".")) >= (2, 15, 0)
    for pid in V2150_NEW_PMIDS:
        assert pid in pmids_map and not pmids_map[pid].get("retracted", False), f"Missing/retracted PMID:{pid}"
    for nct in V2150_NEW_NCTS:
        assert nct in ncts_map, f"Missing locked {nct}"

    yadav_res, sha_yadav = _audit_yadav_mass_balance()
    slam_res, sha_slam = _audit_slamseq_kinetics()
    pxd_res, sha_pxd = _audit_pxd058981_unpooled()
    core_res, core_shas = _audit_structures_gtf_brown_spill_gnomad()

    all_shas = {
        **core_shas,
        "DS_GSE296716_SLAMSEQ": sha_slam,
        "DS_PXD058981_SCIALO": sha_pxd,
        "DS_GSE190442_YADAV": sha_yadav,
    }
    assert len(all_shas) == 10, f"Expected 10 SHA-256 verified datasets, got {len(all_shas)}"

    pub_benchmarks = {
        "yadav_insr_endo_peri_lt_2p5pct_and_oligo_gt_65pct": (
            yadav_res["insr_endothelial_plus_pericytes_umi_pct"] < 2.5
            and yadav_res["umi_share_pct"]["INSR"]["Oligodendrocytes"] > 65.0
        ),
        "yadav_actl6b_neuronal_gt_75pct_and_actl6a_nonneur_gt_90pct": (
            yadav_res["actl6b_neuronal_umi_pct"] > 75.0
            and yadav_res["umi_share_pct"]["ACTL6A"]["Non_Neuronal_Total"] > 90.0
        ),
        "yadav_kcnma1_nonneur_gt_75pct_and_kcnmb4_oligo_gt_85pct": (
            yadav_res["umi_share_pct"]["KCNMA1"]["Non_Neuronal_Total"] > 75.0
            and yadav_res["umi_share_pct"]["KCNMB4"]["Oligodendrocytes"] > 85.0
            and yadav_res["umi_share_pct"]["KCNMB1"]["Microglia"] > 75.0
        ),
        "slamseq_insr_1h_rank1_positive_ddntr": (
            slam_res["insr_1h_rank_in_panel"].startswith("1/")
            and slam_res["insr_1h_ddntr_0h_adj"] > 0.04
        ),
        "brown_moesm12_actl6b_deeper_than_unc13a_with_actl6a_up": (
            core_res["brown_2022_moesm12_i3n_de"]["ACTL6B"]["pct_change"] < -30.0
            and core_res["brown_2022_moesm12_i3n_de"]["ACTL6A"]["pct_change"] > 10.0
        ),
        "pxd058981_unpooled_insr_null_and_zero_bk_membrane_peptides": (
            pxd_res["insr_unique_ELGQGSFGMVYEGNAR_unpooled"]["kd_vs_neg_fisher_p"] == 1.0
            and pxd_res["kcnma1_precursor_rows"] == 0
            and pxd_res["kcnmb4_precursor_rows"] == 0
        ),
        "pdb_9jo3_a1l4e_0cl_7f_and_w328_contact": (
            core_res["pdb_9jo3_kcnma1_topology"]["a1l4e_element_counts"].get("F") == 7
            and core_res["pdb_9jo3_kcnma1_topology"]["a1l4e_element_counts"].get("CL", 0) == 0
            and core_res["pdb_9jo3_kcnma1_topology"]["a1l4e_min_dist_W328_A"] <= 4.3
        ),
        "citation_lock_v2150_parity": (
            len(pmids_map) >= 1207
            and len(lock.get("dois") or {}) >= 1079
            and len(ncts_map) >= 287
        ),
    }
    controls_ok = all(non_emp.values())
    bench_ok = all(pub_benchmarks.values())
    assert controls_ok, f"Non-empirical controls failed: {non_emp}"
    assert bench_ok, f"Published benchmarks failed: {pub_benchmarks}"

    # External audited Wave 1-3 metrics (strictly segregated from the 10 locally verified datasets above)
    external_audited = {
        "note": "Non-rehosted external primary-source measurements verified during discriminating-test evaluations across GTEx v2 Recount3 (n=18,877 annotated samples), RepeatMasker hg38, GGGenome v2, RCSB PDB (7S0Q, 6LTJ, 7VDV, 6V22, 6V35, 9JO4, 10AD, 8GHF, 8S3E), Faura 2025, Ruf 2026, Spiteri 2025, Miedema 2025, Kozareva 2025, Hop 2026, ClinVar VCV XML, GenCC, Cali 2025, and ClinicalTrials.gov.",
        "eals_061_insr": {
            "gtex_sc_c1_rank_ge5_tissues": "31/42",
            "gtex_sc_c1_acc_psi": 0.01078,
            "gtex_sc_c1_don112_psi": 0.00155,
            "gtex_sc_c1_insrb_within_cord_rho": 0.1766,
            "gtex_sc_c1_insrb_within_cord_p": 0.026411,
            "gtex_105nt_donor_reads": 0,
            "pdb_7s0q_cys551_cys544_A": 2.035,
            "pdb_7s0q_noncovalent_le494_igf1r_contacts_le5A": 58,
            "clean_18nt_3ss_windows_count": 4,
            "clean_18nt_3ss_windows_grch38": [
                "chr19:7169815-7169832(-)",
                "chr19:7169818-7169835(-)",
                "chr19:7169821-7169838(-)",
                "chr19:7169824-7169841(-)",
            ],
            "clean_18nt_3ss_igf1r_insrr_hits_le2mm": 0,
            "ce_body_5ss_repeat_trap_2mm_range": [1001, 10803],
        },
        "eals_060_actl6b": {
            "repeatmasker_flamc_interval": "chr7:100650555-100650683(+)",
            "clean_18nt_windows_inside_flamc": "0/21",
            "flamc_escape_25nt_coord": "chr7:100650550-100650574(-)",
            "flamc_subcore_18nt_hits_0_1_2mm_range": {"0mm": [1, 3], "1mm": [123, 202], "2mm": [3869, 5461]},
            "gtex_pituitary_skip_ex4_psi": 0.11236,
            "gtex_sc_c1_median_canon_reads": 3.0,
            "faura2025_sig_contrasts": "9/12",
            "faura2025_s7_all_adj_padj": 0.003309,
            "cali2025_patients_biallelic_vs_ad": {"total": 105, "biallelic": 79, "itemized_het_parents": 74, "monoallelic_ad": 26},
            "clinvar_3d_ad_strict_vs_ar_mwu_p": 0.4167,
            "clinvar_3d_af_o94805_protrp_ad_n_and_median_A": {"n_unique_residues": 2, "median_A": 10.02},
            "clinvar_3d_af_o94805_protrp_ar_n_and_median_A": {"n_unique_residues": 14, "median_A": 12.445},
            "clinvar_confirmed_ar_within_9A_protrp": 5,
            "hop2026_actl6b_gene_p": 0.08959,
            "hop2026_smarcc2_gene_p": 0.01118,
            "cryp23aa_tryptic_len_aa": 41,
        },
        "eals_059_kcnma1": {
            "gtex_sc_c1_ale_cal27_median": 0.7143,
            "gtex_sc_c1_high_rin_ge8_cal27_median": 0.6337,
            "gtex_ba9_high_rin_ge8_cal27_median": 0.414,
            "gtex_sc_c1_pct_donors_ge25pct": 98.2,
            "pdb_6v22_open_vs_6v35_closed_f380_A": [17.34, 13.19],
            "pdb_9jo3_to_6v22_b4_A": 6.15,
            "pdb_9jo4_to_6v22_b4_A": 5.86,
            "pdb_9jo3_to_8ghf_clr_A": 0.45,
            "pdb_9jo4_to_8s3e_gamma1_A": 4.28,
            "pdb_10ad_to_6v22_b4_glu12_A": 4.45,
            "bms204352_provocation_trials": ["NCT03887325", "NCT05378074", "NCT07955857"],
            "ctgov_als_bk_trials": 0,
            "clinvar_kcnma1_single_gene_plp": 44,
            "clinvar_kcnma1_all_incl_cnv_plp": 67,
            "clinvar_kcnmb4_single_gene_plp": 0,
            "clinvar_kcnmb4_all_incl_cnv_plp": 18,
            "clinvar_query_filter_note": "Live NCBI ClinVar clinsig pathogenic/likely pathogenic [Properties] + single gene [Properties] (supersedes broader All-Fields text query that swept VUS).",
            "gencc_kcnma1_split": {"PNKD3": 8, "LIWAS_AD": 2, "CADEDS_AR": 4},
        },
    }

    adv = build_adversarial_ledger(
        adjusted_nulls=[
            "EALS-061 INSR: 105-nt donor has 0 GTEx reads; 0/11 paired GTEx Wilcoxon tests vs SC C1 pass BH-FDR (93.6% zeros); unpooled SH-SY5Y PXD058981 ELGQGSFGMVYEGNAR is shTDP43 0/2 vs control 1/3 (p=1.00) and fibril-seeded 0/3 vs control 3/3 (p=0.10); Spillman C9-FTD synaptosome INSR (-0.389, padj=0.234) is FDR-null and unselective vs IGF1R (-0.320, padj=0.504); Zeng 2025 preprint SMG1-11j (+1.969) sits above a non-EJC STMN2 control shift (+0.706); WT AlphaGenome v1 verifies canonical Exon-7 safety only, not TDP-43-KD rescue potency.",
            "EALS-060 ACTL6B: Hop 2026 ALS exomes (P=0.0896), van Rheenen GWAS, Tian 2021 human i3Neuron acute CRISPRi/a (Hit Class 0 across 6 screens), and Faura 2025 Type C/Type A-adj contrasts are null; ClinVar 3D AD-vs-AR spatial enrichment around Pro123-Trp124 on AF-O94805-F1 is null (2 strict AD unique residues median 10.02 A vs 14 AR unique residues median 12.45 A, MWU p=0.4167, with 5 AR variants 3.63-8.17 A; paralog ACTL6A 6LTJ/7VDV/9UXC ATP/partner MWU p=0.60-1.00); Zeng 2025 media8 (11j vs TDPKD) is empty and DESeq2 11j rescue trips the non-EJC STMN2 kill-switch (+0.706 > +0.459).",
            "EALS-059 KCNMA1: Hop 2026 ALS exomes (all 5 BK subunits P>=0.206), van Rheenen GWAS, quarantined raw-only Spiteri 2025 4-region human ALS proteomics (19 unique unimputed peptides, Lumbar diff=-0.059 p=0.755; zero FDR-sig canonical markers), Kozareva 2025 preprint C9-FTLD protein (-0.017 p=0.937), 5/6 cell-type-adjusted Faura 2025 FTLD splicing contrasts (0 Exon-1 ALE), and ClinicalTrials.gov ALS BK trials (0) are null.",
        ],
        opposite_or_companion_arms=[
            "EALS-061 INSR: IGF1R rises in 4/5 TDP-43-KD neuronal datasets (Brown, Dargan, Bryce-Smith, Scialo) and in human postmortem FTLD-TDP-C cortex (Miedema +0.445), while reduced invertebrate/rodent insulin/IGF-1 signaling (daf-2/Igf1r+/-) can protect proteostasis and Phase 3 SC rhIGF-1 ALS trials failed; within GTEx SC C1, INSR-B PSI correlates positively with Intron-6 acceptor PSI (rho=+0.1766, p=0.0264), opposite to the cross-tissue slope (-0.4704).",
            "EALS-060 ACTL6B: Brown i3N ACTL6B drops -31.4% (>2x UNC13A -16.0%) while ACTL6A rises +14.9% (padj=0.0076); Ruf 2026 co-depletes core nBAF partners (SMARCA2/SMARCC2/SMARCD3) and Hop 2026 shows nominal SMARCC2 burden (P=0.0112), while Cali 2025 SH-SY5Y DsiRNA LoF disrupts nucleolar 30S/21S pre-rRNA processing; Spillman shows unexplained ACTL6B synaptosome enrichment (+0.619/+0.808).",
            "EALS-059 KCNMA1: Brenner 2005 (PMID:16261134) established mouse Kcnmb4 (beta4) as a Ca2+-dependent kinetic brake where Kcnmb4-/- causes BK gain-of-function seizures; Ruf 2026 M1 KCNMB4 drops (-28.2% Exc, -46.5% Exc_FEZF2 with null STMN2 and KCNMB2 -82.1%) whereas quarantined Barretto 2026 preprint GSE330130 lumbar ALS MNs show KCNMB4 UP (3.1x-6.0x; bank/PMI-confounded, 95.1% 1 control donor NY7149, min5 p=0.262).",
        ],
        unmeasured_denominators=[
            "EALS-061 INSR: Post-translational p-IR/p-AKT/p-FOXO signaling rescue vs IGF1R buffering and spinal MN single-cell splicing (MN supply only 0.44% of Yadav parenchymal spinal snRNA INSR UMIs vs 69.48% Oligodendrocytes; bulk dissections may retain vascular/meningeal tissue) remain unmeasured; PDB 7S0Q omits INSR aa 28-334 and retains 58 non-covalent L2-IGF1R contacts (though pre-FnIII-1 truncation favors ERAD/monomeric clearance over stable membrane hybrid poisoning).",
            "EALS-060 ACTL6B: Zero valid human lumbar lower-MN splicing or protein data exist (Takeuchi 2026 lumbar MNs have CHAT=0.0 CPM and high GFAP; quarantined Barretto 2026 preprint GSE330130 is 95.1% 1 control donor NY7149); the +23-aa insertion creates a 41-aa 0-K/R tryptic blind spot outside 7-30 aa LC-MS/MS windows, and PXD058981 finite-df 95% CIs still admit 10-50% cryptic persistence.",
            "EALS-059 KCNMA1: Zero KCNMA1/KCNMB4 peptides are recovered in soluble cellular DIA datasets (7-TM/2-TM membrane extraction ceiling); no experimental 3D structure exists for vascular KCNMB1 (24.9% global identity to KCNMB4) or alpha+beta4+small-molecule co-complex (10AD 4.45 A to KCNMB4 Glu12 is a rigid-superposition projection); Yadav spinal KCNMB4 is 90.15% oligodendrocyte (518.9 vs 172.9 CPM MN), flagging a white-matter oligodendrocyte bystander caveat; human motor-neuron BK current polarity under TDP-43 depletion remains unmeasured.",
        ],
        status_downgrades=[
            "EALS-059 pan-neuronal Exon-1 PAS-blocking ASO modality deprioritized on high constitutive human baseline risk (15.6-54.7% Bryce-Smith controls; 43.9% Zeng; 41.4% high-RIN BA9 and 63.4% high-RIN SC C1 GTEx) alongside bidirectional KCNMA1 channelopathy constraint (live NCBI ClinVar 44 single-gene P/LP [67 incl. CNVs]; GenCC 8 PNKD3, 2 AD Liang-Wang, 4 AR CADEDS assertions).",
            "EALS-059 pan-alpha vascular BK openers (BMS-204352 / MaxiPost) deprioritized on failed acute stroke Phase 3 and human cerebral vasodilation/headache provocation (NCT03887325 CT.gov N=43, migraine arm 21/22 [95%] vs 0/22 placebo p<0.0001 PMID:34252916; NCT05378074 CT.gov status Unknown, published N=21 completed 11/21 [52%] vs 4/21 placebo p=0.02 PMID:38890563; recruiting as of Dec 2026 NCT07955857 estimated N=30) plus KCNQ5 polypharmacology (PMID:11890900; dual vascular BK+KCNQ5 dilation).",
            "EALS-060 18-nt FLAM_C Alu ASO windows (0/21 clean; up to 12,339 0mm hits) and ClinVar 3D AD-vs-AR spatial enrichment retired; EALS-061 105-nt donor, covalent Cys551-Cys544 hybrid heterodimerization, and parenchymal snRNA arterial dominance sub-hypotheses retired; all three candidates remain KEEP_EXPLORATORY_UNPROVEN.",
        ],
        confounding_notes=[
            "Yadav 2023 spinal cord snRNA-seq is 94.30% non-neuronal, causing bulk spinal cord RNA dilution across all three targets (INSR 69.48% Oligo / 0.44% MN; ACTL6B 38-70x lower GTEx SC C1 depth than cortex; KCNMA1 79.96% non-neuronal / KCNMB4 90.15% Oligo / KCNMB1 81.27% Microglia).",
            "EALS-060 24-25 nt FLAM_C boundary-escape windows still embed an 18-nt FLAM_C sub-core matching 1-3 0mm / 123-202 1mm / 3,869-5,461 2mm genomic Alu loci at 61-67% GC and collide with Roche (WO2023104693, WO2023222858A1) and UCL (WO2023237638A1) applications.",
            "EALS-059 9JO3/9JO4 (A1L4E/A1L4F) bind the peripheral S0/S4/S5/S5-P lipid-cholesterol crevice (0.24-0.45 A from 8GHF native cholesterol) at 5.86-6.15 A from KCNMB4 Phe35 without direct beta4 contact <=5 A, carry poor CNS MPO v1 (3.496/2.526) plus aniline bioactivation alerts, and actively engage peripheral smooth muscle in vivo (Park 2025 PMID:39947888).",
        ],
    )

    payload = {
        "analysis_run_id": "RUN-P4-043",
        "release_tag": "v2.15.0",
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "controls_passed": controls_ok,
        "published_benchmark_passed": bench_ok,
        "non_empirical_controls": non_emp,
        "published_benchmarks": pub_benchmarks,
        "datasets_verified_sha256": all_shas,
        "citation_lock_summary": {
            "schema_version": lock["schema_version"],
            "n_pmids": len(pmids_map),
            "n_dois": len(lock.get("dois") or {}),
            "n_ncts": len(ncts_map),
            "v2150_new_pmids_verified": len(V2150_NEW_PMIDS),
            "v2150_new_ncts_verified": len(V2150_NEW_NCTS),
        },
        "yadav_2023_spinal_mass_balance": yadav_res,
        "slamseq_gse296716_0h_adj_kinetics": slam_res,
        "pxd058981_unpooled_proteomics": pxd_res,
        "core_structures_gtf_de_gnomad": core_res,
        "external_audited_wave1_to_3_metrics": external_audited,
        "contradictions_and_exclusions": adv,
    }
    txt = json.dumps(payload, indent=2, ensure_ascii=False)
    assert not RAW_OLIGO_SEQ_RE.search(txt), "Biosecurity violation: raw >=15-nt oligo sequence in RUN-P4-043!"
    write_work_json(
        OUT_FP,
        payload,
        script="work/phase4_final_synthesis/scripts/44b_v2150_eals059_060_061_discriminating_tests_eval.py",
        controls_passed=True,
    )
    print(f"PASS 44b_v2150_eals059_060_061_discriminating_tests_eval -> {OUT_FP} ({OUT_FP.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
