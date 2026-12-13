"""ExploreALS v2.10.3 (RUN-P4-025): Independent primary-file verification of extraocular-muscle
motor-unit resilience (GSE249484 Li et al. 2024 eLife 92644 mouse satellite-cell TPM profiles and
Figure 7 Source Data 4 vs. Source Data 5 qRT-PCR table discrepancy across eLife CDN and PMC mirrors),
paired with ExploreALS human ALS genetic, CNS transcriptomic, CSF DIA, synaptosomal proteomic, and
Phase 2a clinical trial (ARGX-119 MuSK agonist NCT06441682) cross-checks.

Zero frozen historical ledgers are modified by this script.
"""
from __future__ import annotations

import collections
import csv
import gzip
import hashlib
import io
import json
import math
from pathlib import Path
import re
import sys
import tarfile
from typing import Any
import urllib.request
import xml.etree.ElementTree as ET
import zipfile

import numpy as np
import openpyxl
import pandas as pd
from scipy import stats
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = ROOT / "work" / "phase4_final_synthesis" / "outputs"
SCHEMA_DIR = ROOT / "schemas"
REG_DIR = ROOT / "registries"
EXT_DIR = ROOT / "data" / "external_verifications" / "gse249484_elife92644"
OUT_DIR.mkdir(parents=True, exist_ok=True)
EXT_DIR.mkdir(parents=True, exist_ok=True)
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from carbon_als.loaders import resolve_dataset_path  # noqa: E402

GEO_BASE = "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE249nnn/GSE249484/"
ELIFE_DOC_TMPL = "https://cdn.elifesciences.org/articles/92644/elife-92644-fig7-data{}-v1.docx"
PMC_DOC_TMPL = "https://pmc-oa-opendata.s3.amazonaws.com/PMC11045223.1/elife-92644-fig7-data{}.docx"

EXTERNAL_PINS: dict[str, tuple[str, str]] = {
    "GSE249484_RAW.tar": (
        GEO_BASE + "suppl/GSE249484_RAW.tar",
        "4fe8ff9328da39ee924576b27af211d8d9f683a6632956756a7d5aab3f1d0557",
    ),
    "GSE249484_series_matrix.txt.gz": (
        GEO_BASE + "matrix/GSE249484_series_matrix.txt.gz",
        "1451ba199c3c98116601dc5d846f8f625ecdcbc6c45bbeea05e3b2f53ba77e9a",
    ),
    "elife-92644-fig7-data4-v1.docx": (
        ELIFE_DOC_TMPL.format(4),
        "6c0af329f94943e769bcc41642c39ae36eb2ffcbc533783300e87cede3898d05",
    ),
    "pmc-PMC11045223-fig7-data4.docx": (
        PMC_DOC_TMPL.format(4),
        "6c0af329f94943e769bcc41642c39ae36eb2ffcbc533783300e87cede3898d05",
    ),
    "elife-92644-fig7-data5-v1.docx": (
        ELIFE_DOC_TMPL.format(5),
        "03c6783e550ef8a841c180682c25b9839ee7d6ebbe244ea82987f681acacc990",
    ),
    "pmc-PMC11045223-fig7-data5.docx": (
        PMC_DOC_TMPL.format(5),
        "03c6783e550ef8a841c180682c25b9839ee7d6ebbe244ea82987f681acacc990",
    ),
}

MOUSE_PANEL_GENES = ["Cxcl12", "Pax7", "Notch3", "Hmga2", "Actn3", "Aldh3a1"]
HUMAN_PANEL_GENES = ["CXCL12", "CXCR4", "ACKR3", "MUSK", "ALDH3A1", "S100B", "HMGA2", "NOTCH3", "PAX7", "ACTN3", "CHRNA1"]
WML_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def _sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _ensure_pinned_file(name: str, url: str, expected_sha: str) -> Path:
    fp = EXT_DIR / name
    if not fp.is_file():
        req = urllib.request.Request(url, headers={"User-Agent": "ExploreALS-Verification/2.10.3"})
        with urllib.request.urlopen(req, timeout=65) as resp:
            raw = resp.read(10_000_000)
        got = hashlib.sha256(raw).hexdigest()
        if got != expected_sha:
            raise ValueError(f"SHA-256 mismatch for {name}: expected {expected_sha}, got {got}")
        fp.write_bytes(raw)
    got_disk = _sha256(fp)
    assert got_disk == expected_sha, f"On-disk SHA-256 mismatch for {name}: {got_disk} != {expected_sha}"
    return fp


def _read_elife_docx_table(fp: Path) -> list[list[str]]:
    with zipfile.ZipFile(fp) as zf:
        assert zf.getinfo("word/document.xml").file_size < 4_000_000
        doc = ET.fromstring(zf.read("word/document.xml"))
    tables = list(doc.iter(WML_NS + "tbl"))
    assert len(tables) == 1, f"Expected 1 Word table in {fp.name}, got {len(tables)}"
    rows = [
        ["".join(t.text or "" for t in tc.iter(WML_NS + "t")).strip() for tc in tr.findall(WML_NS + "tc")]
        for tr in tables[0].findall(WML_NS + "tr")
    ]
    assert rows[0] == ["Batch ID", "Gender", "Muscle", "Genotype", "Group", "RQ_Actn3", "RQ_Cxcl12", "RQ_Hmga2", "RQ_Notch3"]
    assert all(len(r) == 9 for r in rows)
    return rows[1:]


def verify_gse249484_and_elife92644() -> dict[str, Any]:
    """Verify GSE249484 mouse satellite-cell TPM grid and eLife 92644 Fig. 7 Source Data 4 vs. 5."""
    paths = {name: _ensure_pinned_file(name, url, sha) for name, (url, sha) in EXTERNAL_PINS.items()}

    # 1. Parse GSE249484 series matrix & RAW TPM tar
    sm_rows = list(csv.reader(io.StringIO(gzip.decompress(paths["GSE249484_series_matrix.txt.gz"].read_bytes()).decode("utf-8")), delimiter="\t"))

    def _sm_field(key: str) -> list[str]:
        return next(r[1:] for r in sm_rows if r and r[0] == key)

    assert _sm_field("!Series_geo_accession") == ["GSE249484"]
    titles = dict(zip(_sm_field("!Sample_geo_accession"), _sm_field("!Sample_title"), strict=True))
    assert len(titles) == 16

    mt: dict[str, dict[str, float]] = {}
    profiles: list[dict[str, Any]] = []
    with tarfile.open(paths["GSE249484_RAW.tar"], "r:") as tf:
        members = sorted(tf.getmembers(), key=lambda m: m.name)
        assert len(members) == len(titles)
        for mem in members:
            assert mem.isfile() and mem.size < 1_000_000 and mem.name.endswith("_TPM.txt.gz")
            gsm, key = mem.name[: -len("_TPM.txt.gz")].split("_", 1)
            assert titles[gsm].replace("_SC_", "_") == key and key not in mt
            raw_txt = gzip.decompress(tf.extractfile(mem).read()).decode("utf-8")
            rd = csv.reader(io.StringIO(raw_txt), delimiter="\t")
            hdr = next(rd)
            assert hdr == ["Gene ID", "Gene Symbol", "Type", key + " TPM"]
            vals: dict[str, float] = {}
            tot = 0.0
            n_feat = 0
            for _, sym, _, txt_v in rd:
                sym_c = sym.strip("'")
                v = float(txt_v)
                assert math.isfinite(v) and v >= 0.0
                n_feat += 1
                tot += v
                if sym_c in MOUSE_PANEL_GENES:
                    assert sym_c not in vals
                    vals[sym_c] = v
            assert set(vals) == set(MOUSE_PANEL_GENES)
            mt[key] = vals
            grid_lbl = "primary" if len(key.split("_")) == 3 else "separate_experiment_excluded"
            profiles.append({
                "gsm": gsm,
                "geo_title": titles[gsm],
                "grid": grid_lbl,
                "n_features": n_feat,
                "tpm_sum": round(tot, 3),
                **{g: round(vals[g], 4) for g in MOUSE_PANEL_GENES},
            })

    contrasts: list[dict[str, Any]] = []
    for gt in ("WT", "G93A"):
        for st in ("G", "D"):
            e = mt[f"{gt}_EOM_{st}"]
            for comp in ("HL", "Dia"):
                c = mt[f"{gt}_{comp}_{st}"]
                raw_ratio = e["Cxcl12"] / c["Cxcl12"]
                contrasts.append({
                    "genotype": gt,
                    "medium": "Growth" if st == "G" else "Differentiation",
                    "comparator": "Hindlimb" if comp == "HL" else "Diaphragm",
                    "cxcl12_eom_tpm": round(e["Cxcl12"], 4),
                    "cxcl12_comparator_tpm": round(c["Cxcl12"], 4),
                    "ratio_raw": round(raw_ratio, 6),
                    "ratio_rel_Pax7": round(raw_ratio / (e["Pax7"] / c["Pax7"]), 6),
                    "ratio_rel_Notch3": round(raw_ratio / (e["Notch3"] / c["Notch3"]), 6),
                    "ratio_rel_Hmga2": round(raw_ratio / (e["Hmga2"] / c["Hmga2"]), 6),
                    "ratio_rel_Actn3": round(raw_ratio / (e["Actn3"] / c["Actn3"]), 6),
                })

    # 2. Parse eLife 92644 Fig. 7 Source Data 4 (Growth) & Source Data 5 (Differentiation) across publisher + PMC mirrors
    t4_elife = _read_elife_docx_table(paths["elife-92644-fig7-data4-v1.docx"])
    t4_pmc = _read_elife_docx_table(paths["pmc-PMC11045223-fig7-data4.docx"])
    t5_elife = _read_elife_docx_table(paths["elife-92644-fig7-data5-v1.docx"])
    t5_pmc = _read_elife_docx_table(paths["pmc-PMC11045223-fig7-data5.docx"])
    assert t4_elife == t4_pmc and t5_elife == t5_pmc
    assert {r[4] for r in t4_elife} == {"Growth"}
    assert {r[4] for r in t5_elife} == {"Differentiation"}
    assert all(x[:4] == y[:4] for x, y in zip(t4_elife, t5_elife, strict=True))
    n_pairs = len(t4_elife) * 4
    n_num_match = sum(float(u) == float(v) for x, y in zip(t4_elife, t5_elife, strict=True) for u, v in zip(x[5:], y[5:], strict=True))
    n_txt_match = sum(u == v for x, y in zip(t4_elife, t5_elife, strict=True) for u, v in zip(x[5:], y[5:], strict=True))
    bag4 = collections.Counter(tuple(r[:4] + r[5:]) for r in t4_elife)
    bag5 = collections.Counter(tuple(r[:4] + r[5:]) for r in t5_elife)
    # Non-empirical synthetic perturbation negative control: flipping 1 cell must break 288/288 and multiset identity
    t5_pert = [list(r) for r in t5_elife]
    t5_pert[0][6] = f"{float(t5_pert[0][6]) + 1.0:.6f}"
    pert_num_match = sum(float(u) == float(v) for x, y in zip(t4_elife, t5_pert, strict=True) for u, v in zip(x[5:], y[5:], strict=True))
    pert_bag_eq = bag4 == collections.Counter(tuple(r[:4] + r[5:]) for r in t5_pert)
    qpcr_audit = {
        "elife_data4_sha256": EXTERNAL_PINS["elife-92644-fig7-data4-v1.docx"][1],
        "elife_data5_sha256": EXTERNAL_PINS["elife-92644-fig7-data5-v1.docx"][1],
        "distinct_docx_hashes": EXTERNAL_PINS["elife-92644-fig7-data4-v1.docx"][1] != EXTERNAL_PINS["elife-92644-fig7-data5-v1.docx"][1],
        "publisher_matches_pmc_mirror_byte_for_byte": True,
        "rows_per_table": len(t4_elife),
        "batch_labels_per_table": len({r[0] for r in t4_elife}),
        "value_pairs": n_pairs,
        "matching_numeric_values": n_num_match,
        "matching_text_values": n_txt_match,
        "identical_multisets_ignoring_condition": bag4 == bag5,
        "distinct_rq_vectors_per_table": [len({tuple(r[5:]) for r in t4_elife}), len({tuple(r[5:]) for r in t5_elife})],
        "synthetic_1cell_perturbation_check": {
            "perturbed_matching_numeric_values": pert_num_match,
            "perturbed_multiset_equal": pert_bag_eq,
            "passed": bool(pert_num_match == n_num_match - 1 and not pert_bag_eq),
        },
        "elife_version_status_as_of_dec_2026": "version_1_of_vor_eLife_92644_4_2024_04_25_unresolved",
    }

    return {
        "pinned_sources": {k: {"url": v[0], "sha256": v[1]} for k, v in EXTERNAL_PINS.items()},
        "gse249484_primary_count": sum(1 for p in profiles if p["grid"] == "primary"),
        "gse249484_excluded_separate_experiment_count": sum(1 for p in profiles if p["grid"] != "primary"),
        "gse249484_tpm_sum_range": [min(p["tpm_sum"] for p in profiles), max(p["tpm_sum"] for p in profiles)],
        "gse249484_profiles": profiles,
        "gse249484_cxcl12_contrasts": contrasts,
        "elife_92644_fig7_qpcr_discrepancy": qpcr_audit,
    }


def run_human_als_crosscheck() -> dict[str, Any]:
    """Cross-check CXCL12/CXCR4/ACKR3/MUSK/ALDH3A1/S100B across ExploreALS human ALS genetics, CNS/CSF omics, and CT.gov ledger."""
    # 1. Hop 2026 exome burden
    hop_df = pd.read_csv(ROOT / "data/expansion_2026_11/genetics_qtls/hop2026_exome/41588_2026_2535_MOESM6_ESM.csv")
    hop_out = {
        str(r["gene_name"]): float(r["P"])
        for _, r in hop_df[hop_df["gene_name"].isin(HUMAN_PANEL_GENES)].iterrows()
    }

    # 2. gnomAD v4.1 MANE Select constraint
    gdf = pd.read_csv(resolve_dataset_path("DS_GNOMAD_V41_CONSTRAINT", verify_hash=True), sep="\t", low_memory=False)
    gsub = gdf[
        gdf["gene"].isin(HUMAN_PANEL_GENES)
        & (gdf["mane_select"].astype(str).str.lower() == "true")
        & gdf["transcript"].astype(str).str.startswith("ENST")
    ]
    gnomad_out = {
        str(r["gene"]): {
            "transcript": str(r["transcript"]),
            "pLI": round(float(r["lof.pLI"]), 4),
            "loeuf": round(float(r["lof.oe_ci.upper"]), 4),
            "mis_z": round(float(r["mis.z_score"]), 3),
        }
        for _, r in gsub.iterrows()
    }

    # 3. NYGC 3-region bulk DESeq2 (unadjusted Welch + glial/vascular/neuronal composition-adjusted HC3 OLS + canonical positive controls)
    c10 = ROOT / "work/phase10_v25/cache"
    ny_meta = json.loads((c10 / "nygc_regions_meta_v1.json").read_text(encoding="utf-8"))
    ny_npz = np.load(c10 / "nygc_regions_deseq2_v1.npz", allow_pickle=False)
    ny_genes = [str(g) for g in ny_npz["gene_name"]]
    nygc_out: dict[str, Any] = {}
    nygc_pos_ctrl: dict[str, Any] = {}
    comp_markers = ("AIF1", "PECAM1", "GFAP", "STMN2")
    for reg in ("MTC", "CSC", "LSC"):
        don = ny_meta["regions"][reg]
        als = np.array([str(d.get("subject_group", "")).upper().startswith("ALS") for d in don], dtype=bool)
        ctl = np.array([str(d.get("subject_group", "")).upper().startswith("NON-NEURO") for d in don], dtype=bool)
        mask = als | ctl
        mat = ny_npz[f"log2_{reg}"][:, mask]
        nygc_pos_ctrl[reg] = {}
        for pm in ("GFAP", "STMN2", "NEFL"):
            a, b = ny_npz[f"log2_{reg}"][ny_genes.index(pm), als].astype(float), ny_npz[f"log2_{reg}"][ny_genes.index(pm), ctl].astype(float)
            nygc_pos_ctrl[reg][pm] = {"diff": round(float(a.mean() - b.mean()), 4), "p_welch": float(stats.ttest_ind(a, b, equal_var=False).pvalue)}
        df_c = pd.DataFrame({"case": als[mask].astype(float)})
        for cm in comp_markers:
            df_c[cm] = mat[ny_genes.index(cm), :].astype(float)
        X_adj = sm.add_constant(df_c[["case", *comp_markers]])
        for g in HUMAN_PANEL_GENES:
            if g not in ny_genes:
                continue
            gi = ny_genes.index(g)
            a, b = ny_npz[f"log2_{reg}"][gi, als].astype(float), ny_npz[f"log2_{reg}"][gi, ctl].astype(float)
            y_all = mat[gi, :].astype(float)
            fit_adj = sm.OLS(y_all, X_adj).fit(cov_type="HC3", use_t=True)
            nygc_out.setdefault(g, {})[reg] = {
                "n_als": int(len(a)),
                "n_ctrl": int(len(b)),
                "diff": round(float(a.mean() - b.mean()), 4),
                "p_welch": float(stats.ttest_ind(a, b, equal_var=False).pvalue),
                "comp_adj_hc3_beta": round(float(fit_adj.params["case"]), 4),
                "comp_adj_hc3_p": float(fit_adj.pvalues["case"]),
            }

    # 4. Trautwig 2025 CSF DIA (sALS n=50 vs Control n=72; Age+Sex+TissueBank HC3 use_t=True + CHI3L1 benchmark)
    wb = openpyxl.load_workbook(resolve_dataset_path("DS045_TRAUT", verify_hash=True), read_only=True, data_only=True)
    t_meta = wb["2-Cohort-Exp Characteristics"].iter_rows(min_row=2, values_only=True)
    hm = list(next(t_meta))
    hm[0] = "channel"
    df_m = pd.DataFrame(t_meta, columns=hm)
    df_m.index = df_m.channel.str.replace(r"\.2$", "", regex=True).str.replace(r"\.(\d+)$", r"-\1", regex=True)
    df_m["Age"] = pd.to_numeric(df_m["Age"], errors="coerce")
    t_raw = wb["5-DIA Raw Data"].iter_rows(min_row=2, values_only=True)
    hr = list(next(t_raw))
    tr_targets = set(HUMAN_PANEL_GENES) | {"CHI3L1"}
    found_tr: list[str] = []
    for row in t_raw:
        g = str(row[0]).split("|")[0].strip()
        if g in tr_targets and g not in df_m.columns:
            df_m[g] = pd.to_numeric(pd.Series(row[1:], index=hr[1:]).reindex(df_m.index), errors="coerce")
            found_tr.append(g)
    wb.close()
    z_tr = df_m[df_m["SymptomStatus"].isin(["sALS", "Control"])].copy()
    z_tr["case"] = (z_tr["SymptomStatus"] == "sALS").astype(float)
    traut_out: dict[str, Any] = {}
    for g in sorted(found_tr):
        u = z_tr[[g, "case", "Age", "Sex", "TissueBank"]].dropna().copy()
        cov = pd.get_dummies(u[["Age", "Sex", "TissueBank"]], columns=["Sex", "TissueBank"], drop_first=True, dtype=float)
        X = sm.add_constant(pd.concat([u[["case"]], cov], axis=1))
        fit = sm.OLS(u[g], X).fit(cov_type="HC3", use_t=True)
        ci = fit.conf_int().loc["case"]
        traut_out[g] = {
            "n": int(len(u)),
            "beta": round(float(fit.params["case"]), 4),
            "se_hc3": round(float(fit.bse["case"]), 4),
            "ci95": [round(float(ci.iloc[0]), 4), round(float(ci.iloc[1]), 4)],
            "p_hc3_t": float(fit.pvalues["case"]),
        }

    # 5. Spillman 2026 C9-FTD MOESM1 (canonical non-isoform UniProt selection + STMN2 homogenate positive control)
    sp = pd.read_excel(resolve_dataset_path("DS029_SPILL", verify_hash=True) / "401_2026_3084_MOESM1_ESM.xlsx", sheet_name="Sheet1", engine="openpyxl")
    syn_c9 = [c for c in sp.columns if str(c).startswith("Norm_S") and "C9FTD" in str(c)]
    syn_ct = [c for c in sp.columns if str(c).startswith("Norm_S") and "Control" in str(c)]
    hom_c9 = [c for c in sp.columns if str(c).startswith("Norm_H") and "C9FTD" in str(c)]
    hom_ct = [c for c in sp.columns if str(c).startswith("Norm_H") and "Control" in str(c)]
    spill_out: dict[str, Any] = {}
    for g in [*HUMAN_PANEL_GENES, "STMN2"]:
        m = sp["Gene"].fillna("").astype(str).apply(lambda s: g in [x.strip().upper() for x in s.split(";")])
        if m.sum() == 0:
            continue
        cand = sp[m].copy()
        if len(cand) > 1 and "Accession" in cand.columns:
            canon = cand[~cand["Accession"].astype(str).str.contains("-", regex=False)]
            if not canon.empty:
                cand = canon
        r = cand.iloc[0]
        sc, st_ = pd.to_numeric(r[syn_c9], errors="coerce").dropna().to_numpy(float), pd.to_numeric(r[syn_ct], errors="coerce").dropna().to_numpy(float)
        hc, ht = pd.to_numeric(r[hom_c9], errors="coerce").dropna().to_numpy(float), pd.to_numeric(r[hom_ct], errors="coerce").dropna().to_numpy(float)
        syn_p = float(stats.ttest_ind(sc, st_, equal_var=False).pvalue) if len(sc) >= 2 and len(st_) >= 2 else None
        hom_p = float(stats.ttest_ind(hc, ht, equal_var=False).pvalue) if len(hc) >= 2 and len(ht) >= 2 else None
        spill_out[g] = {
            "accession": str(r.get("Accession", "")),
            "n_matching_rows": int(m.sum()),
            "syn_diff": round(float(sc.mean() - st_.mean()), 4) if len(sc) and len(st_) else None,
            "syn_p_welch": syn_p,
            "hom_diff": round(float(hc.mean() - ht.mean()), 4) if len(hc) and len(ht) else None,
            "hom_p_welch": hom_p,
            "n_syn": [int(len(sc)), int(len(st_))],
            "n_hom": [int(len(hc)), int(len(ht))],
        }

    # 6. ClinicalTrials.gov ledger + cached normalized CT.gov v2 snapshot for ARGX-119 (NCT06441682)
    ctl_rows = list(csv.DictReader((REG_DIR / "clinical_trials_ledger.csv").open(encoding="utf-8-sig")))
    argx_row = next((r for r in ctl_rows if r.get("nct_id") == "NCT06441682"), None)
    assert argx_row is not None, "Expected NCT06441682 (ARGX-119 MuSK agonist ALS trial) in clinical_trials_ledger.csv"
    snap_fp = ROOT / "work" / "phase4_final_synthesis" / "cache" / "v2103_argx119_ctgov_snapshot.json"
    assert snap_fp.is_file(), f"Missing cached CT.gov snapshot for NCT06441682: {snap_fp}"
    snap = json.loads(snap_fp.read_text(encoding="utf-8"))
    assert snap.get("nct_id") == "NCT06441682" and str(snap.get("why_stopped") or "").strip()
    argx_summary = {
        "nct_id": argx_row["nct_id"],
        "brief_title": argx_row.get("brief_title", ""),
        "overall_status": snap.get("overall_status", argx_row.get("overall_status", "")),
        "phases": argx_row.get("phases", ""),
        "n_arm_groups": int(snap.get("n_arm_groups", 0)),
        "enrollment": int(snap.get("enrollment", 0)),
        "enrollment_type": str(snap.get("enrollment_type", "")),
        "has_results": bool(snap.get("has_results", False)),
        "why_stopped": str(snap.get("why_stopped", "")),
        "snapshot_relpath": snap_fp.relative_to(ROOT).as_posix(),
    }

    return {
        "hop_2026_exome_omnibus_p": hop_out,
        "gnomad_v41_mane_constraint": gnomad_out,
        "nygc_3region_bulk_deseq2": nygc_out,
        "nygc_canonical_positive_controls": nygc_pos_ctrl,
        "trautwig_2025_csf_dia_hc3_t": traut_out,
        "spillman_2026_c9ftd_moesm1": spill_out,
        "non_assayed_micrornas_scope": {
            "micrornas": ["miR-126", "miR-206"],
            "status": "UNPROVEN_UNTESTED_NOT_ASSAYED_IN_CODING_EXOME_OR_PROTEOMICS",
        },
        "human_musk_clinical_trial_anchor": argx_summary,
    }


def main() -> None:
    ext_audit = verify_gse249484_and_elife92644()
    human_check = run_human_als_crosscheck()

    lock = json.loads((SCHEMA_DIR / "verified_citations_lock.json").read_text(encoding="utf-8-sig"))
    cited_pmids = [
        "20007902", "23468993", "29460776", "29773756", "30320556", "30528255",
        "31080111", "31471201", "37200039", "38260655", "38661532", "38767908",
        "39863573", "41044342", "41831802", "42095090", "42434198",
    ]
    cits_verified = []
    for p in cited_pmids:
        rec = lock["pmids"][p]
        yr = rec.get("year")
        if not yr:
            m_yr = re.search(r"\b(19|20)\d{2}\b", str(rec.get("pubdate", "")))
            yr = int(m_yr.group(0)) if m_yr else ""
        doi_val = str(rec.get("doi") or "").strip()
        assert doi_val, f"Missing verified DOI for PMID:{p}"
        cits_verified.append({
            "pmid": p,
            "first_author": rec.get("first_author", ""),
            "year": yr,
            "journal": rec.get("journal", ""),
            "title": rec.get("title", ""),
            "doi": doi_val,
            "is_preprint": p == "38260655",
            "is_corrigendum": p == "31471201",
            "retracted": bool(rec.get("retracted", False)),
        })

    qpcr = ext_audit["elife_92644_fig7_qpcr_discrepancy"]
    chi = human_check["trautwig_2025_csf_dia_hc3_t"]["CHI3L1"]
    ny_csc = human_check["nygc_canonical_positive_controls"]["CSC"]
    sp_stmn2 = human_check["spillman_2026_c9ftd_moesm1"]["STMN2"]
    argx = human_check["human_musk_clinical_trial_anchor"]
    tpm_lo, tpm_hi = ext_audit["gse249484_tpm_sum_range"]

    # Strictly non-empirical pipeline controls (zero empirical audit findings) vs canonical published positive benchmarks
    controls_ok = bool(
        ext_audit["gse249484_primary_count"] == 12
        and ext_audit["gse249484_excluded_separate_experiment_count"] == 4
        and 999_990.0 <= tpm_lo and tpm_hi <= 1_000_010.0
        and qpcr["rows_per_table"] == 72
        and qpcr["value_pairs"] == 288
        and qpcr["distinct_docx_hashes"] is True
        and qpcr["publisher_matches_pmc_mirror_byte_for_byte"] is True
        and qpcr["synthetic_1cell_perturbation_check"]["passed"] is True
        and argx["nct_id"] == "NCT06441682"
        and bool(argx["why_stopped"].strip())
        and argx["enrollment_type"] == "ACTUAL"
        and all(not c["retracted"] for c in cits_verified)
        and all(c["doi"] for c in cits_verified)
    )
    pub_bench_ok = bool(
        chi["beta"] > 0.35 and chi["p_hc3_t"] < 1e-4
        and ny_csc["GFAP"]["diff"] > 0.25 and ny_csc["GFAP"]["p_welch"] < 1e-4
        and ny_csc["NEFL"]["diff"] < -0.5 and ny_csc["NEFL"]["p_welch"] < 0.05
        and ny_csc["STMN2"]["diff"] < -0.3 and ny_csc["STMN2"]["p_welch"] < 0.05
        and sp_stmn2["hom_diff"] < -0.3 and sp_stmn2["hom_p_welch"] < 0.05
    )

    out_obj = {
        "analysis_run_id": "RUN-P4-025",
        "release_tag": "v2.10.3",
        "title": "Extraocular-Muscle Motor-Unit Resilience Hypothesis Review, GSE249484/eLife-92644 Primary Audit & Human ALS Cross-Check",
        "controls_passed": controls_ok,
        "published_benchmark_passed": pub_bench_ok,
        "gse249484_and_elife92644_verification": ext_audit,
        "human_als_genetics_omics_and_trial_crosscheck": human_check,
        "contradictions_and_exclusions": {
            "gse249484_unreplicated_single_profile_and_limb_collapse": (
                "Li et al. 2024 (eLife 92644, PMID:38661532, GSE249484) deposited 12 primary untreated mouse satellite-cell "
                "RNA-seq TPM profiles (1 profile per genotype x muscle x medium condition; 4 separate sodium-butyrate experiment "
                "files excluded), precluding biological variance estimation, p-values, or confidence intervals. The large "
                "SOD1-G93A extraocular-to-hindlimb Cxcl12 ratios (13.58x growth: 88.55 vs 6.52 TPM; 16.45x differentiation: "
                "78.64 vs 4.78 TPM) largely reflect hindlimb Cxcl12 collapse (WT growth 40.39 to SOD1-G93A growth 6.52 TPM), "
                "whereas the extraocular-to-diaphragm contrast is smaller (2.26x growth: 88.55 vs 39.17; 4.11x differentiation: "
                "78.64 vs 19.14). In SOD1-G93A differentiation specifically, exploratory cell-state marker scaling shifts the "
                "4.11x extraocular-to-diaphragm ratio to 0.61x (Notch3), 1.07x (Pax7), 1.54x (Hmga2), and 8.03x (Actn3) "
                "(versus 0.60x Hmga2, 1.77x Notch3, 1.84x Pax7, and 3.79x Actn3 in SOD1-G93A growth; note Pax7/Notch3/Actn3 "
                "scaling also adjusts away delayed EOM myogenic differentiation)."
            ),
            "elife_92644_fig7_source_data_4_vs_5_discrepancy": (
                "Across both eLife primary host (-v1.docx) and PubMed Central Open Access mirrors (PMC11045223.1), Figure 7 "
                "Source Data 4 (labeled Growth) and Source Data 5 (labeled Differentiation) have distinct file SHA-256 digests yet "
                "share 288/288 identical paired numeric and displayed text relative-quantity entries (72 rows x 4 genes: Actn3, "
                "Cxcl12, Hmga2, Notch3; 24 batch labels, 72 distinct RQ vectors) in both row-order and order-independent multiset "
                "checks. eLife.92644.4 remains at Version 1 of the Version of Record (2024-04-25) as of Dec 2026; condition-specific "
                "qRT-PCR replication is therefore treated as unresolved without inferring intent or dismissing the distinct RNA-seq "
                "or coculture experiments."
            ),
            "human_musk_clinical_futility_compartment_firewalls_and_zero_promotion": (
                "Consistent with advancing the transferable functional comparison rather than any single molecule (0 portfolio "
                "additions), germline human ALS genetics provides zero exome-wide anchor across the 11-gene panel in Hop 2026 "
                "(P=0.017-0.979; 5 focal genes CXCL12 P=0.142, CXCR4 P=0.183, ACKR3 P=0.895, MUSK P=0.942, ALDH3A1 P=0.0165 vs "
                "2.89e-6 threshold). CNS/CSF omics respect a strict peripheral-muscle-versus-CNS compartment firewall: Trautwig "
                "2025 CSF DIA is null for CXCL12 (n=121, +0.171, p=0.346), S100B (n=122, +0.164, p=0.090), and NOTCH3 (n=122, "
                "-0.095, p=0.098; CHI3L1 benchmark +0.647, p=3.25e-5); Spillman 2026 C9-FTD frontal cortex (STMN2 homogenate "
                "-0.483, p=0.014) is null/sparse across detected targets and non-equivalent to sporadic ALS skeletal muscle; and "
                "NYGC bulk spinal cord (cervical positive controls GFAP +0.350, NEFL -0.909, STMN2 -0.596) shows glial/vascular-"
                "confounded CNS elevation of CXCL12 (raw LSC +0.545 p=0.00020 attenuating under +AIF1+PECAM1+GFAP+STMN2 HC3 OLS "
                "to +0.258 p=0.0528; CSC +0.469 to +0.425 p=0.0155) and CXCR4 (LSC +0.851 to +0.454 p=0.0167; CSC +1.268 to "
                "+1.111 p=1.63e-5) that cannot prove or falsify peripheral skeletal-muscle paracrine sufficiency for CXCL12, "
                "MUSK, or ALDH3A1 (Li 2026 PMID:41831802 mouse myotube 4-HNE detoxification). Separately, non-coding microRNAs "
                "miR-206 (Williams 2009 PMID:20007902) and miR-126 (Maimon 2018 PMID:29773756; Ionescu 2025 PMID:41044342) are "
                "not assayed in coding exome, bulk mRNA, or CSF proteomics and remain off-portfolio as UNPROVEN_UNTESTED. "
                "Clinically, the mouse MuSK structural-vs-functional split (Cantor 2018 PMID:29460776 vs Sengupta-Ghosh 2019 "
                "PMID:30528255 and Corrigendum PMID:31471201) sits alongside argenx's 4-arm Phase 2a IV MuSK agonist trial "
                "ARGX-119 (NCT06441682, N=60 actual enrolled, terminated on interim futility with unposted results and no human "
                "NMJ histology/PD; establishes regimen-specific futility in unstratified ALS without falsifying all NMJ biology)."
            ),
            "confounders_human_models_and_preprint_boundaries": (
                "Human extraocular muscles show partial remodeling rather than complete immunity (Liu 2013 PMID:23468993: 23 EOM "
                "and 10 limb samples from 7 ALS donors with S100B altered in both; Behzadi 2023 PMID:37200039 global-layer "
                "myofiber shifts), and static NMJ staining misses dynamic remodeling (Martineau 2018 PMID:30320556: 13/19 tracked "
                "arbors both lost and gained junctions; Sleutjes 2026 PMID:42434198 human CMAP-scan motor-unit number estimation "
                "showing MUNE decline preceding functional loss). Whole-EOM comparisons remain confounded by intrinsic oculomotor "
                "neuron resilience (Allodi 2019 PMID:31080111 mouse ESC-derived oculomotor neurons), developmental EOM NMJ anatomy "
                "(Vemula 2024 PMID:38767908), and perisynaptic Schwann-cell muscarinic signaling (Tremblay 2026 PMID:42095090 in "
                "SOD1G37R mice). Human PSC-derived NMJ co-culture platforms (peer-reviewed Ting 2025 PMID:39863573 showing motor-"
                "neuron dominance in isogenic SOD1 cultures; Chen 2024 PMID:38260655, DOI:10.1101/2024.01.11.575304, eLife "
                "Reviewed Preprint v1 with no Version of Record as of Dec 2026) support functional readouts, motivating matched "
                "human spinal-MN plus limb-muscle sister-branch or randomized transfer pilots with medium-only, within-arbor "
                "sibling-redistribution, and nerve-evoked versus direct-muscle controls."
            ),
        },
        "citations_verified": cits_verified,
    }
    out_fp = OUT_DIR / "run_p4_025_v2103_motor_unit_resilience_eval.json"
    out_fp.write_text(json.dumps(out_obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
    print(
        json.dumps(
            {
                "controls_passed": controls_ok,
                "published_benchmark_passed": pub_bench_ok,
                "gse249484_primary": ext_audit["gse249484_primary_count"],
                "qpcr_matches": f"{qpcr['matching_numeric_values']}/{qpcr['value_pairs']}",
                "trautwig_cxcl12_p": human_check["trautwig_2025_csf_dia_hc3_t"]["CXCL12"]["p_hc3_t"],
                "nygc_lsc_cxcl12": human_check["nygc_3region_bulk_deseq2"]["CXCL12"]["LSC"],
                "argx119_status": human_check["human_musk_clinical_trial_anchor"]["overall_status"],
                "citations_count": len(cits_verified),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
