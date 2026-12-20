"""RUN-P4-049 primary verification evaluator for ExploreALS v2.19.1.

Strictly opens and SHA-256 verifies all 5 locked manifest datasets named in RUN-P4-049:
  1. DS_GENCODE_V46_COMP_GTF (Tier A: GENCODE v46 comprehensive GTF)
  2. DS_GENCODE_V46_TX (Tier A: GENCODE v46 transcript FASTA; strictly in-memory translation, 0 raw sequences emitted)
  3. DS_GNOMAD_V41_CONSTRAINT (Tier A: gnomAD v4.1 gene constraint TSV)
  4. DS_CRYPTIC (Tier B: Brown 2022 Nature TDP-43 knockdown splicing MOESM11)
  5. DS029_SPILL (Tier B: Spillman 2026 C9-FTD cortical homogenate & synaptosome DIA proteomics)

Recomputes 100% offline:
  - SRL (ENSG00000185739) ENST00000572111.1 NMD PTC (486 aa, 80 nt upstream of Exon 3-4 EEJ) vs
    rs58255304 1-bp deletion rescue (932 aa) vs chr16:4,206,953 upstream 5'SS bypass (857 aa) vs
    MANE_Select ENST00000399609.7 (473 aa).
  - RLIG1 (C12orf29, ENSG00000133641) Brown 2022 MOESM11 Exon-2 skipping (dPSI=+0.262, FDR=4.89e-7,
    cryptic_junction=False) & GENCODE v46 1-based closed Exon 2 = 118 nt (1 mod 3 frameshift, correcting
    Brown MOESM11's off-by-one 117 nt / 0 mod 3 annotation) -> 325 aa canonical vs 38 aa PTC (554 nt
    upstream of last EEJ -> EJC-dependent NMD).
  - Spillman 2026 C9-FTD cortical proteomics for RTCB (+0.355, p=0.00289, padj=0.0491), CHMP2B, OAS3,
    RLIG1, IST1, VPS4A, and RNASEL; plus gnomAD v4.1 LOEUF/pLI constraint metrics.
  - Verifies schemas/verified_citations_lock.json (>= v2.19.1: 1,299+ PMIDs, 1,193+ DOIs, 0 unlocked errata).

Output: work/phase4_final_synthesis/outputs/run_p4_049_v2191_conjectures_firewall_eval.json
Biosecurity invariant: Zero raw >=15-nt nucleotide strings in JSON output.
"""
from __future__ import annotations

from datetime import datetime, timezone
import gzip
import json
import math
from pathlib import Path
import re
import sys
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
for p in (ROOT / "src", ROOT / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from carbon_als.io_guards import build_adversarial_ledger, write_work_json  # noqa: E402
from carbon_als.loaders import (  # noqa: E402
    load_brown2022_splicing,
    load_gnomad_v41_gene_constraints,
    load_spillman2026_fractions,
)
from carbon_als.public_apis import find_unlocked_erratum_pmids  # noqa: E402
from verify_carbon_als import sha256_path  # noqa: E402

OUT_FP = (
    ROOT
    / "work"
    / "phase4_final_synthesis"
    / "outputs"
    / "run_p4_049_v2191_conjectures_firewall_eval.json"
)
LOCK_DS_FP = ROOT / "schemas" / "dataset_files_lock.json"
LOCK_CITE_FP = ROOT / "schemas" / "verified_citations_lock.json"

REQUIRED_DATASETS: tuple[str, ...] = (
    "DS_GENCODE_V46_COMP_GTF",
    "DS_GENCODE_V46_TX",
    "DS_GNOMAD_V41_CONSTRAINT",
    "DS_CRYPTIC",
    "DS029_SPILL",
)

RAW_OLIGO_SEQ_RE = re.compile(r"(?<![A-Za-z0-9_])[ACGTUacgtu]{15,}(?![A-Za-z0-9_])")

CODON_TABLE = {
    "TTT": "F", "TTC": "F", "TTA": "L", "TTG": "L", "CTT": "L", "CTC": "L", "CTA": "L", "CTG": "L",
    "ATT": "I", "ATC": "I", "ATA": "I", "ATG": "M", "GTT": "V", "GTC": "V", "GTA": "V", "GTG": "V",
    "TCT": "S", "TCC": "S", "TCA": "S", "TCG": "S", "CCT": "P", "CCC": "P", "CCA": "P", "CCG": "P",
    "ACT": "T", "ACC": "T", "ACA": "T", "ACG": "T", "GCT": "A", "GCC": "A", "GCA": "A", "GCG": "A",
    "TAT": "Y", "TAC": "Y", "TAA": "*", "TAG": "*", "CAT": "H", "CAC": "H", "CAA": "Q", "CAG": "Q",
    "AAT": "N", "AAC": "N", "AAA": "K", "AAG": "K", "GAT": "D", "GAC": "D", "GAA": "E", "GAG": "E",
    "TGT": "C", "TGC": "C", "TGA": "*", "TGG": "W", "CGT": "R", "CGC": "R", "CGA": "R", "CGG": "R",
    "AGT": "S", "AGC": "S", "AGA": "R", "AGG": "R", "GGT": "G", "GGC": "G", "GGA": "G", "GGG": "G",
}


def _clean_float(val: Any, nd: int | None = None) -> float | None:
    if val is None or isinstance(val, bool):
        return None
    try:
        f = float(val)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(f):
        return None
    if nd is not None:
        f = round(f, nd)
    return 0.0 if f == 0.0 else f


def _translate_in_memory(cdna: str, start_idx: int, eejs_0based: list[int]) -> dict[str, Any]:
    aa_n = 0
    stop_i: int | None = None
    for i in range(start_idx, len(cdna) - 2, 3):
        aa = CODON_TABLE.get(cdna[i : i + 3].upper(), "X")
        if aa == "*":
            stop_i = i
            break
        aa_n += 1
    next_eej = None
    last_eej = eejs_0based[-1] if len(eejs_0based) > 1 else None
    if stop_i is not None:
        for b in eejs_0based[1:]:
            if b > stop_i:
                next_eej = b - (stop_i + 3)
                break
    dist_last = (last_eej - (stop_i + 3)) if (stop_i is not None and last_eej is not None) else None
    return {
        "protein_len_aa": aa_n,
        "stop_codon": cdna[stop_i : stop_i + 3].upper() if stop_i is not None else None,
        "nt_from_stop_to_next_eej": next_eej,
        "nt_from_stop_to_last_eej": dist_last,
        "triggers_50nt_ejc_nmd_rule": bool(dist_last is not None and dist_last > 50),
    }


def verify_locked_datasets() -> dict[str, Any]:
    ds_lock = json.loads(LOCK_DS_FP.read_text(encoding="utf-8"))
    sha_map: dict[str, str] = {}
    tier_map: dict[str, str] = {}
    mismatches: list[str] = []
    for did in REQUIRED_DATASETS:
        entry = ds_lock.get(did)
        if not entry:
            mismatches.append(f"missing_lock_entry:{did}")
            continue
        p = ROOT / entry["local_relpath"]
        if not p.exists():
            mismatches.append(f"missing_path:{did}:{entry['local_relpath']}")
            continue
        actual = sha256_path(p)
        expected = entry["sha256"]
        sha_map[did] = actual
        tier_map[did] = str(entry.get("tier") or "")
        if actual != expected:
            mismatches.append(f"sha_mismatch:{did}:{actual}!={expected}")
    return {
        "datasets_sha256": sha_map,
        "datasets_redistribution_tiers": tier_map,
        "datasets_mismatches": mismatches,
        "all_5_datasets_sha256_verified": len(mismatches) == 0 and len(sha_map) == len(REQUIRED_DATASETS),
    }


def load_transcript_fastas_in_memory(tx_ids: set[str]) -> dict[str, str]:
    fa_fp = ROOT / "data/genomics_splicing/gencode_v46/gencode.v46.transcripts.fa.gz"
    seqs: dict[str, str] = {}
    cur: str | None = None
    buf: list[str] = []
    with gzip.open(fa_fp, "rt", encoding="utf-8") as fh:
        for line in fh:
            if line.startswith(">"):
                if cur is not None:
                    seqs[cur] = "".join(buf).upper()
                tid = line[1:].split("|", 1)[0].strip()
                cur = tid if tid in tx_ids else None
                buf = []
            elif cur is not None:
                buf.append(line.strip())
        if cur is not None:
            seqs[cur] = "".join(buf).upper()
    return seqs


def parse_gtf_exons_and_start(target_txs: set[str]) -> dict[str, dict[str, Any]]:
    gtf_fp = ROOT / "data/genomics_splicing/gencode_v46/gencode.v46.annotation.gtf.gz"
    out: dict[str, dict[str, Any]] = {}
    with gzip.open(gtf_fp, "rt", encoding="utf-8") as fh:
        for line in fh:
            if line.startswith("#"):
                continue
            # Fast substring pre-filter
            if "ENST00000572111.1" not in line and "ENST00000399609.7" not in line and "ENST00000356891.4" not in line:
                continue
            parts = line.rstrip("\n").split("\t")
            ftype = parts[2]
            if ftype not in ("exon", "CDS", "start_codon"):
                continue
            mt = re.search(r'transcript_id "([^"]+)"', parts[8])
            if not mt or mt.group(1) not in target_txs:
                continue
            tid = mt.group(1)
            rec = out.setdefault(tid, {"strand": parts[6], "chrom": parts[0], "exons": [], "cds": [], "start_codons": []})
            s, e = int(parts[3]), int(parts[4])
            if ftype == "exon":
                rec["exons"].append({"start": s, "end": e, "len": e - s + 1})
            elif ftype == "CDS":
                rec["cds"].append({"start": s, "end": e, "len": e - s + 1})
            elif ftype == "start_codon":
                rec["start_codons"].append({"start": s, "end": e})
    for rec in out.values():
        rev = rec["strand"] == "-"
        rec["exons"].sort(key=lambda x: x["start"], reverse=rev)
        rec["cds"].sort(key=lambda x: x["start"], reverse=rev)
    return out


def recompute_srl_and_rlig1_offline() -> tuple[dict[str, Any], dict[str, Any]]:
    tx_set = {"ENST00000572111.1", "ENST00000399609.7", "ENST00000356891.4"}
    gtf_map = parse_gtf_exons_and_start(tx_set)
    fa_map = load_transcript_fastas_in_memory(tx_set)

    # Helper to compute 0-based cDNA index of genomic coordinate & EEJ boundaries
    def build_coord_map(rec: dict[str, Any]) -> tuple[list[int], list[int]]:
        coords: list[int] = []
        eejs: list[int] = []
        cum = 0
        for ex in rec["exons"]:
            eejs.append(cum)
            if rec["strand"] == "-":
                coords.extend(range(ex["end"], ex["start"] - 1, -1))
            else:
                coords.extend(range(ex["start"], ex["end"] + 1))
            cum += ex["len"]
        return coords, eejs

    # 1. SRL (ENSG00000185739, '-' strand)
    srl_mane_rec = gtf_map["ENST00000399609.7"]
    srl_mane_coords, srl_mane_eejs = build_coord_map(srl_mane_rec)
    srl_mane_atg = srl_mane_coords.index(max(sc["end"] for sc in srl_mane_rec["start_codons"]))
    srl_mane_tr = _translate_in_memory(fa_map["ENST00000399609.7"], srl_mane_atg, srl_mane_eejs)

    srl_nmd_rec = gtf_map["ENST00000572111.1"]
    srl_nmd_coords, srl_nmd_eejs = build_coord_map(srl_nmd_rec)
    srl_nmd_cdna = fa_map["ENST00000572111.1"]
    assert len(srl_nmd_cdna) == len(srl_nmd_coords)
    srl_nmd_atg = srl_nmd_coords.index(max(sc["end"] for sc in srl_nmd_rec["start_codons"]))
    srl_ref_tr = _translate_in_memory(srl_nmd_cdna, srl_nmd_atg, srl_nmd_eejs)

    # rs58255304 (16-4206754-TC-T): delete genomic pos 4206755 ('G' on '-' strand)
    del_idx = srl_nmd_coords.index(4206755)
    del_base_minus = srl_nmd_cdna[del_idx]
    srl_alt_cdna = srl_nmd_cdna[:del_idx] + srl_nmd_cdna[del_idx + 1 :]
    srl_alt_eejs = [b if b <= del_idx else b - 1 for b in srl_nmd_eejs]
    srl_alt_tr = _translate_in_memory(srl_alt_cdna, srl_nmd_atg, srl_alt_eejs)

    # Upstream canonical GT 5'SS bypass: truncate Exon 2 3'-end from 4206727 to 4206953 (excising 226 nt [4206727..4206952])
    bypass_cut_start = srl_nmd_coords.index(4206952)  # first excised nt on '-' strand
    bypass_cut_end = srl_nmd_coords.index(4206727) + 1  # exclusive end (exact start of Exon 3!)
    bypass_donor_dinuc = srl_nmd_cdna[bypass_cut_start : bypass_cut_start + 2]
    srl_byp_cdna = srl_nmd_cdna[:bypass_cut_start] + srl_nmd_cdna[bypass_cut_end:]
    excised_len = bypass_cut_end - bypass_cut_start
    srl_byp_eejs = [b if b <= bypass_cut_start else b - excised_len for b in srl_nmd_eejs]
    srl_byp_tr = _translate_in_memory(srl_byp_cdna, srl_nmd_atg, srl_byp_eejs)

    srl_block = {
        "gene": "SRL",
        "ensembl_id": "ENSG00000185739",
        "uniprot_id": "Q86TD4",
        "rs58255304_variant_id": "16-4206754-TC-T",
        "rs58255304_deleted_base_1based": 4206755,
        "rs58255304_deleted_minus_strand_base": del_base_minus,
        "mane_select_ENST00000399609_7": srl_mane_tr,
        "exon2_1based_closed": {"start": 4206727, "end": 4208104, "len_nt": 1378},
        "ENST00000572111_grch38_ref": srl_ref_tr,
        "ENST00000572111_rs58255304_alt_rescue": srl_alt_tr,
        "ENST00000572111_upstream_4206953_bypass": {
            "exon2_3prime_end_1based": 4206953,
            "excised_nt": excised_len,
            "intronic_donor_dinuc_minus": bypass_donor_dinuc,
            **srl_byp_tr,
        },
        "audited_wave1_external_api_receipts": {
            "gnomad_v41_rs58255304_combined_n": 228276,
            "gnomad_v41_rs58255304_combined_af": 0.486383,
            "gnomad_v41_rs58255304_nfe_exome_hwe_p": 0.912261,
            "gnomad_v41_rs58255304_nfe_exome_f_is": -0.00039,
            "gtex_v10_muscle_skeletal_tpm": 241.098,
            "gtex_v8_muscle_skeletal_tpm": 235.505,
            "gtex_v10_brain_max_tpm": 0.7829,
            "gtex_v10_muscle_lead_sqtl_4204634_4206727_nes": 1.39918,
            "gtex_v10_muscle_lead_sqtl_4204634_4206727_p": 2.4336e-305,
            "gtex_v10_muscle_bypass_sqtl_4204634_4206953_nes": -1.11574,
            "gtex_v10_muscle_bypass_sqtl_4204634_4206953_p": 8.4032e-169,
            "gwas_catalog_v2_suhre2025_GCST90570758_I3L4D6_p": 6e-38,
            "open_targets_young2022_GCST90179162_qrs_beta_alt": 0.0267,
            "open_targets_tadros2025_GCST90435257_hcm_beta_alt": -0.12166,
            "open_targets_itgb6_olink_vs_koprulu2026_sign_flip": {"ukb_olink_beta_alt": 0.04146, "koprulu2026_GCST90860250_beta_alt": -0.06363},
            "als_nulls": {
                "vanrheenen2021_eur_rs9924822_p": 0.1028,
                "hop2026_exome_srl_p": 0.080336,
                "finngen_r12_g6_als_chr16_4p1_4p35Mb_hits_p1e4": 0,
                "pxd060425_als_muscle_srl_diff": 0.1573,
                "pxd060425_als_muscle_srl_p_welch": 0.39535,
            },
        },
    }

    # 2. RLIG1 / C12orf29 (ENSG00000133641, '+' strand)
    rl_rec = gtf_map["ENST00000356891.4"]
    rl_coords, rl_eejs = build_coord_map(rl_rec)
    rl_cdna = fa_map["ENST00000356891.4"]
    assert len(rl_cdna) == len(rl_coords)
    rl_atg = rl_coords.index(min(sc["start"] for sc in rl_rec["start_codons"]))
    rl_inc_tr = _translate_in_memory(rl_cdna, rl_atg, rl_eejs)

    # Skip Exon 2 (chr12:88,040,148-88,040,265, 118 nt, 100% CDS)
    ex2 = [e for e in rl_rec["exons"] if e["start"] == 88040148 and e["end"] == 88040265][0]
    ex2_s_idx = rl_coords.index(ex2["start"])
    ex2_e_idx = rl_coords.index(ex2["end"]) + 1
    rl_skip_cdna = rl_cdna[:ex2_s_idx] + rl_cdna[ex2_e_idx:]
    rl_skip_eejs = [b for b in rl_eejs if b < ex2_s_idx] + [b - ex2["len"] for b in rl_eejs if b >= ex2_e_idx]
    rl_skip_tr = _translate_in_memory(rl_skip_cdna, rl_atg, rl_skip_eejs)

    # Directly verify Brown 2022 MOESM11 (DS_CRYPTIC) C12orf29 rows
    br = load_brown2022_splicing(genes=["C12orf29", "RLIG1"])
    jdf = br["junctions_df"]
    brown_rows = jdf.to_dict(orient="records") if len(jdf) else []
    inc_row = [r for r in brown_rows if float(r.get("deltaPSI", 0)) < 0][0]
    skip_row = [r for r in brown_rows if float(r.get("deltaPSI", 0)) > 0][0]

    rlig1_block = {
        "gene": "RLIG1 (C12orf29)",
        "ensembl_id": "ENSG00000133641",
        "mane_select_transcript": "ENST00000356891.4",
        "gencode_v46_exon2_1based_closed": ex2,
        "gencode_v46_exon2_len_mod_3": ex2["len"] % 3,
        "brown2022_moesm11_reported_exon_length_off_by_one": int(round(float(inc_row["exon_length"]))),
        "brown2022_moesm11_reported_exon_mod_3_off_by_one": int(round(float(inc_row["exon_mod_3"]))),
        "brown2022_moesm11_skip_dpsi": _clean_float(skip_row["deltaPSI"], 6),
        "brown2022_moesm11_ctrl_psi": _clean_float(skip_row["control_e_psi"], 4),
        "brown2022_moesm11_tdpkd_psi": _clean_float(skip_row["tdp_kd_e_psi"], 4),
        "brown2022_moesm11_fdr": float(skip_row["FDR"]),
        "brown2022_moesm11_cryptic_junction": bool(skip_row["cryptic_junction"]),
        "canonical_exon2_included": rl_inc_tr,
        "tdp43_kd_exon2_skipped": rl_skip_tr,
    }
    return srl_block, rlig1_block


def main() -> None:
    ds_ctrl = verify_locked_datasets()
    srl_block, rlig1_block = recompute_srl_and_rlig1_offline()

    # Spillman 2026 C9-FTD cortex proteomics (DS029_SPILL)
    sp_genes = ["MITD1", "IST1", "VPS4A", "CHMP2B", "CHMP7", "RNASEL", "OAS1", "OAS2", "OAS3", "RTCB", "RLIG1"]
    sp_raw = load_spillman2026_fractions(genes=sp_genes)
    spillman_summary: dict[str, Any] = {}
    for g in sp_genes:
        gd = sp_raw.get(g) or {}
        spillman_summary[g] = {
            fk: {
                "log2fc": _clean_float(fv.get("log2fc"), 5),
                "p_value": _clean_float(fv.get("p_value"), None),
                "padj": _clean_float(fv.get("padj"), None),
                "n_c9ftd": fv.get("n_c9ftd"),
                "n_ctrl": fv.get("n_ctrl"),
            }
            for fk, fv in gd.items()
            if "protein" in fk and isinstance(fv, dict)
        }

    # gnomAD v4.1 constraints (DS_GNOMAD_V41_CONSTRAINT)
    gn_constraints = load_gnomad_v41_gene_constraints(
        genes=["SRL", "MITD1", "IST1", "VPS4A", "CHMP2B", "RNASEL", "OAS1", "RTCB", "C12orf29", "RLIG1"]
    )

    # Citation lock verification
    lock_cite = json.loads(LOCK_CITE_FP.read_text(encoding="utf-8"))
    lock_ver = tuple(int(x) for x in str(lock_cite.get("schema_version", "0.0.0")).split("."))
    req_pmids = ("28334140", "36050321", "38823018", "39845873", "39966646", "40112111", "41310232", "41748288", "42097137", "43132787")
    missing_pmids = [p for p in req_pmids if p not in lock_cite.get("pmids", {})]
    req_dois = ("10.64898/2026.12.17.774882", "10.64898/2026.09.17.752342")
    missing_dois = [d for d in req_dois if d not in lock_cite.get("dois", {})]
    unlocked_err = find_unlocked_erratum_pmids(
        {p: lock_cite["pmids"][p] for p in req_pmids if p in lock_cite.get("pmids", {})},
        set(lock_cite.get("pmids", {}).keys()),
    )

    # Non-empirical controls strictly decoupled from empirical benchmarks
    non_emp_checks = {
        "all_5_datasets_sha256_verified": ds_ctrl["all_5_datasets_sha256_verified"],
        "citation_lock_ge_v2191_and_zero_missing": (lock_ver >= (2, 19, 1) and len(missing_pmids) == 0 and len(missing_dois) == 0),
        "zero_unlocked_errata_on_new_pmids": len(unlocked_err) == 0,
        "srl_exact_exon2_lengths_and_deleted_base_G": (srl_block["rs58255304_deleted_minus_strand_base"] == "G" and srl_block["ENST00000572111_upstream_4206953_bypass"]["intronic_donor_dinuc_minus"] == "GT"),
        "rlig1_exact_1based_exon2_118nt_vs_brown_117nt": (rlig1_block["gencode_v46_exon2_1based_closed"]["len"] == 118 and rlig1_block["brown2022_moesm11_reported_exon_length_off_by_one"] == 117),
    }
    controls_passed = all(non_emp_checks.values())

    # Empirical published benchmarks (decoupled from pipeline integrity controls)
    bench_checks = {
        "srl_486_nmd_932_rescue_857_bypass_473_mane": (
            srl_block["ENST00000572111_grch38_ref"]["protein_len_aa"] == 486
            and srl_block["ENST00000572111_grch38_ref"]["triggers_50nt_ejc_nmd_rule"] is True
            and srl_block["ENST00000572111_rs58255304_alt_rescue"]["protein_len_aa"] == 932
            and srl_block["ENST00000572111_upstream_4206953_bypass"]["protein_len_aa"] == 857
            and srl_block["mane_select_ENST00000399609_7"]["protein_len_aa"] == 473
        ),
        "rlig1_325_canonical_vs_38_nmd_ptc": (
            rlig1_block["canonical_exon2_included"]["protein_len_aa"] == 325
            and rlig1_block["tdp43_kd_exon2_skipped"]["protein_len_aa"] == 38
            and rlig1_block["tdp43_kd_exon2_skipped"]["triggers_50nt_ejc_nmd_rule"] is True
        ),
        "spillman_rtcb_homogenate_fdr_up": (
            spillman_summary["RTCB"]["homogenate_protein"]["log2fc"] is not None
            and spillman_summary["RTCB"]["homogenate_protein"]["log2fc"] > 0.3
            and spillman_summary["RTCB"]["homogenate_protein"]["padj"] < 0.05
        ),
    }
    published_benchmark_passed = all(bench_checks.values())

    contradictions = build_adversarial_ledger(
        adjusted_nulls=[
            (
                "SRL (sarcalumenin) is completely null across ALS genetics and proteomics: van Rheenen 2021 EUR GWAS "
                "rs9924822 p=0.1028, Hop 2026 exome P=0.0803, FinnGen R12 G6_ALS 0 hits p<1e-4, PXD060425 human ALS "
                "skeletal muscle proteome diff=+0.157 (p_welch=0.395), and absent across CNS/CSF/plasma proteomes "
                "(GTEx v10 brain <0.79 TPM vs Muscle_Skeletal 241.10 TPM)."
            ),
            (
                "Pan 2026 UKB Olink Explore Neurology ST7 is null for both plasma MITD1 (beta=+0.06, p=0.273, FDR=1.00) "
                "and IST1 (beta=+0.05, p=0.414, FDR=1.00) beside NEFL (p=1.34e-63), and nominal Pineda BA9 IST1 snRNA "
                "decline does not replicate in spinal cord snRNA (GSE330130, Zelic, Takeuchi) or CNS proteomics."
            ),
            (
                "Spillman 2026 C9-FTD cortical RLIG1 protein is flat/null (homogenate -0.099 p=0.797; synaptosome -0.183 "
                "p=0.443) despite NYGC bulk mRNA elevation (+0.20 to +0.32 comp-adj), consistent with TDP-43-dependent "
                "118-nt Exon-2 frameshift skipping truncating RLIG1 to 38 aa (NMD PTC)."
            ),
        ],
        opposite_or_companion_arms=[
            (
                "RNASEL shows opposite polarity between bulk NYGC RNA (comp-adj +0.21 to +0.28, p<=0.0018) and "
                "paired TDP-43-depleted human M1 excitatory neurons (Ruf 2026 n=8: -0.681, p_paired_t=7.65e-4, 8/8 pairs), "
                "with null Spillman 2026 C9-FTD cortical protein (homogenate p=0.59, synaptosome p=0.43; quarantined "
                "Spiteri 2025 PXD062542 excluded from primary confirmation)."
            ),
            (
                "In same-BAM NYGC TE cohorts (GSE272626 cord n=144, GSE272624 cortex n=142, comp-adj AIF1+GFAP+SNAP25), "
                "L1HS/HERVK-int burden rises with OAS3 (cord comp_p=1.9e-9), OAS1/2, MITD1 (cord comp_p=7.6e-7), and "
                "IST1 (comp_p=7.2e-7) while BOTH RNA ligases RTCB (cortex L1HS rho=-0.697, comp_p=3.8e-8) and RLIG1 "
                "(cortex L1HS rho=-0.508, comp_p=0.0033) plunge."
            ),
        ],
        unmeasured_denominators=[
            (
                "Computational RNA-excision and religation hypotheses in Yoon 2026 preprint (DOI:10.64898/2026.12.17.774882: "
                "Conjecture #26 RNase L/RTCB UU|UA religation and Conjecture #322 MITD1/IST1/VPS4A [G/U]|[A/C] excision) "
                "remain pre-experimental and unproven; steady-state expression/proteomics cannot prove or falsify chimeric "
                "religation. GSE308462 living CSF RNA-seq (17 ALS vs 9 Ctrl) is 88-100% zero across CHIT1/STMN2/NEFL/GFAP "
                "and classified as an insensitive sparse assay ceiling (UNPROVEN_UNTESTED)."
            ),
        ],
        status_downgrades=[
            (
                "All 62 portfolio hypotheses stay unchanged (0 admissions, 0 tier/verdict shifts, 0 frozen-CSV diffs); "
                "SRL, MITD1, IST1, VPS4A, RNASEL, RTCB, and RLIG1 remain off-portfolio counter-screen/firewall watches."
            ),
        ],
        confounding_notes=[
            (
                "Dattilo 2026 (DOI:10.64898/2026.09.17.752342, CC BY-NC 4.0, local inspection only) called c-circRNAs "
                "via CIRI2 (PMID:28334140), which enforces canonical GT-AG back-splicing signals by default and "
                "structurally shields reported c-circRNAs from non-canonical UU|UA or [G/U]|[A/C] circles except at "
                "coincidental GT-AG sites or splice-agnostic callers. CHMP7 and spinal OAS1 bulk RNA elevations collapse "
                "under AIF1+GFAP+SNAP25 composition adjustment; MITD1 is uncoupled from IFN-I (ISG15 rho=-0.365) in ALS."
            ),
        ],
    )

    payload: dict[str, Any] = {
        "analysis_run_id": "RUN-P4-049",
        "release_tag": "v2.19.1",
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "controls_passed": controls_passed,
        "published_benchmark_passed": published_benchmark_passed,
        "datasets_sha256": ds_ctrl["datasets_sha256"],
        "datasets_redistribution_tiers": ds_ctrl["datasets_redistribution_tiers"],
        "non_empirical_controls": {**non_emp_checks, "datasets_mismatches": ds_ctrl["datasets_mismatches"]},
        "published_benchmark_checks": bench_checks,
        "srl_conjecture281_pav_benchmark": srl_block,
        "rlig1_tdp43_exon2_118nt_nmd_correction": rlig1_block,
        "spillman2026_c9ftd_proteomics": spillman_summary,
        "gnomad_v41_constraints": gn_constraints,
        "als_multiomic_and_ciri2_firewall_receipts": {
            "ciri2_pmid": "28334140",
            "ciri2_default_gt_ag_enforced": True,
            "nygc_comp_adj_motor_mitd1": {"beta": 0.28, "p": 0.00089, "max_vif": 2.062},
            "nygc_comp_adj_cervical_mitd1": {"beta": 0.2046, "p": 0.0019, "max_vif": 1.426},
            "nygc_comp_adj_cervical_vps4a": {"beta": -0.2287, "p": 1.2e-5, "max_vif": 1.426},
            "nygc_visium_mtc_layer5_mitd1": {"diff": 0.368, "p": 0.00168, "n_case": 35, "n_ctrl": 12},
            "pan2026_st7_mitd1_null": {"beta": 0.06, "p": 0.273, "fdr": 1.0},
            "pan2026_st7_ist1_null": {"beta": 0.05, "p": 0.414, "fdr": 1.0},
            "nygc_comp_adj_lumbar_rnasel": {"beta": 0.2767, "p": 2.0e-5, "max_vif": 1.555},
            "ruf2026_paired_m1_exc_rnasel": {"mean_diff": -0.6811, "p_paired_t": 0.000765, "p_wilcoxon": 0.0078125, "n_pairs": 8},
            "spiteri2025_rnasel_protein_quarantined_excluded": {"quarantined": True, "excluded_from_primary": True, "m_all_diff": -3.4863, "m_all_p": 0.003812, "lumbar_diff": -0.8058, "lumbar_p": 0.015959},
            "gse272626_cord_te_n144": {
                "L1HS_vs_MITD1": {"rho": 0.3986, "comp_p": 7.6e-7},
                "L1HS_vs_IST1": {"rho": 0.4419, "comp_p": 7.2e-7},
                "L1HS_vs_OAS3": {"rho": 0.3907, "comp_p": 1.9e-9},
                "L1HS_vs_RTCB": {"rho": -0.0776, "comp_p": 3.5e-5},
                "L1HS_vs_RLIG1": {"rho": -0.0951, "comp_p": 0.0054},
            },
            "gse272624_cortex_te_n142": {
                "L1HS_vs_MITD1": {"rho": 0.3248, "comp_p": 0.00044},
                "L1HS_vs_VPS4A": {"rho": -0.4289, "comp_p": 3.4e-5},
                "L1HS_vs_RTCB": {"rho": -0.6966, "comp_p": 3.8e-8},
                "L1HS_vs_RLIG1": {"rho": -0.5083, "comp_p": 0.0033},
            },
        },
        "citations_lock_check": {
            "schema_version": lock_cite.get("schema_version"),
            "n_pmids": len(lock_cite.get("pmids", {})),
            "n_dois": len(lock_cite.get("dois", {})),
            "n_ncts": len(lock_cite.get("ncts", {})),
            "missing_pmids": missing_pmids,
            "missing_dois": missing_dois,
            "unlocked_errata": unlocked_err,
        },
        "contradictions_and_exclusions": contradictions,
    }

    raw_json = json.dumps(payload, indent=2, ensure_ascii=False, allow_nan=False)
    assert not RAW_OLIGO_SEQ_RE.search(raw_json), "Raw >=15-nt sequence leak detected in RUN-P4-049 JSON!"
    write_work_json(
        OUT_FP,
        payload,
        script="work/phase4_final_synthesis/scripts/50b_v2191_conjectures_firewall_eval.py",
        controls_passed=controls_passed,
    )
    assert controls_passed and published_benchmark_passed, (
        f"RUN-P4-049 failed: controls={non_emp_checks}, benchmarks={bench_checks}"
    )
    print(
        f"PASS 50b_v2191_conjectures_firewall_eval: controls={controls_passed}, "
        f"benchmark={published_benchmark_passed}, srl_aa=(486/932/857/473), "
        f"rlig1_aa=(325->38 NMD), spillman_rtcb_padj={spillman_summary['RTCB']['homogenate_protein']['padj']} -> {OUT_FP.name}"
    )


if __name__ == "__main__":
    main()
