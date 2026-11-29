"""Coordinate-only human spliced-transcriptome and nascent pre-mRNA off-target scanner (zero oligomer sequence output)."""

from __future__ import annotations

from collections import defaultdict
import csv
import gzip
from pathlib import Path
from typing import Any

from carbon_als.gtf_splice_index import (
    load_gencode_comprehensive_index,
    load_gencode_gtf_index,
    min_dist_to_sorted_points,
)

__all__ = [
    "classify_oligo_offtarget_status",
    "classify_spliced_hit_region",
    "count_mismatch_and_wobble",
    "deduplicate_sub18_0mm_hits",
    "detect_internal_1nt_bulge",
    "load_gencode_comprehensive_index",
    "load_gencode_gtf_index",
    "load_kozareva_clip_index",
    "min_dist_to_sorted_points",
    "parse_gencode_fasta_header",
    "scan_gencode_spliced_transcriptome",
    "score_kozareva_clip",
    "split_pigeonhole_3seeds",
]


def split_pigeonhole_3seeds(seq_dna: str) -> list[tuple[int, str]]:
    """Split an 18..24 bp sense slice into 3 disjoint seeds guaranteeing 100% recall at <=2 mismatches."""
    n = len(seq_dna)
    if n < 15:
        raise ValueError(f"Interval length {n} too short for 3-block <=2mm pigeonhole indexing.")
    b1, b2 = n // 3, (2 * n) // 3
    return [(0, seq_dna[:b1]), (b1, seq_dna[b1:b2]), (b2, seq_dna[b2:])]


def count_mismatch_and_wobble(query_sense_dna: str, sbjct_sense_dna: str) -> tuple[int, int, int]:
    """Return (total_mismatches, gu_wobble_pairs, destabilizing_mismatches) for antisense SSO pairing to sbjct RNA."""
    n_mis = n_gu = 0
    for qb, sb in zip(query_sense_dna, sbjct_sense_dna, strict=True):
        if qb != sb:
            n_mis += 1
            if (qb == "C" and sb == "T") or (qb == "A" and sb == "G"):
                n_gu += 1
    return n_mis, n_gu, n_mis - n_gu


def detect_internal_1nt_bulge(query_dna: str, seq: str, s0: int) -> tuple[str, int] | None:
    """Test whether seq starting at s0 matches query_dna with 0 substitutions and 1 internal 1-nt RNA or SSO bulge."""
    q_len, s_len = len(query_dna), len(seq)
    if 0 <= s0 and s0 + q_len + 1 <= s_len:
        sub_r = seq[s0 : s0 + q_len + 1]
        lcp = next((i for i in range(q_len) if query_dna[i] != sub_r[i]), q_len)
        lcs = next((i for i in range(q_len) if query_dna[q_len - 1 - i] != sub_r[q_len - i]), q_len)
        if lcp >= 1 and lcs >= 1 and lcp + lcs >= q_len:
            return ("RNA_BULGE_1NT", q_len + 1)
    if 0 <= s0 and s0 + q_len - 1 <= s_len:
        sub_s = seq[s0 : s0 + q_len - 1]
        lcp = next((i for i in range(q_len - 1) if query_dna[i] != sub_s[i]), q_len - 1)
        lcs = next((i for i in range(q_len - 1) if query_dna[q_len - 1 - i] != sub_s[q_len - 2 - i]), q_len - 1)
        if lcp >= 1 and lcs >= 1 and lcp + lcs >= q_len - 1:
            return ("SSO_BULGE_1NT", q_len - 1)
    return None


def classify_spliced_hit_region(start_0b: int, end_0b: int, tx_info: dict[str, Any] | None) -> tuple[int, str, bool]:
    """Return (dist_to_eej_nt, tx_region, steric_active_region) using comprehensive GTF mRNA offsets."""
    if not tx_info:
        return 0, "UNKNOWN_TX_MAP", True
    d_eej = min_dist_to_sorted_points(start_0b, end_0b, tx_info.get("eej_offsets") or [])
    cds_s, cds_e = tx_info.get("cds_start"), tx_info.get("cds_end")
    if d_eej <= 50:
        return d_eej, "EEJ_LE50NT", True
    if cds_s is not None and start_0b <= int(cds_s) + 25:
        return d_eej, "UTR5_OR_AUG_LE25NT", True
    if cds_s is not None and cds_e is not None and start_0b < int(cds_e) and end_0b > int(cds_s):
        return d_eej, "INTERNAL_CDS_GT50EEJ", False
    if cds_e is not None and start_0b >= int(cds_e):
        return d_eej, "UTR3_GT50EEJ", False
    return d_eej, "NONCODING_ISOFORM_GT50EEJ", False


def parse_gencode_fasta_header(header: str) -> tuple[str, str, str, str, bool]:
    parts = header.lstrip(">").strip().split("|")
    enst = parts[0].split(".")[0] if len(parts) > 0 else ""
    ensg = parts[1].split(".")[0] if len(parts) > 1 else ""
    sym = parts[5] if len(parts) > 5 else ensg
    tx_biotype = parts[7] if len(parts) > 7 else "unknown"
    return enst, ensg, sym, tx_biotype, ("MANE_Select" in header)


def scan_gencode_spliced_transcriptome(
    fasta_gz_path: Path,
    queries: list[dict[str, Any]],
    tx_mrna_map: dict[str, dict[str, Any]] | None = None,
    gene_biotype_by_id: dict[str, str] | None = None,
    return_extended: bool = False,
) -> Any:
    """Scan GENCODE v46 spliced transcripts for <=2mm, 1-nt bulges, and 18-bp sub-cores (for length > 18)."""
    seed3_map: dict[str, list[tuple[str, str, int, str, int]]] = defaultdict(list)
    bulge2_map: dict[str, list[tuple[str, str, bool, int, str, int]]] = defaultdict(list)
    sub18_map: dict[str, list[tuple[str, str, int, str]]] = defaultdict(list)

    for q in queries:
        iv_id, t_gene, s_dna = str(q["interval_id"]), str(q["gene_symbol"]), str(q["sense_dna"]).upper()
        q_len, half = len(s_dna), len(s_dna) // 2
        for off, seed in split_pigeonhole_3seeds(s_dna):
            seed3_map[seed].append((iv_id, t_gene, off, s_dna, q_len))
        bulge2_map[s_dna[:half]].append((iv_id, t_gene, True, half, s_dna, q_len))
        bulge2_map[s_dna[half:]].append((iv_id, t_gene, False, half, s_dna, q_len))
        if q_len > 18:
            for w_off in range(q_len - 18 + 1):
                sub18 = s_dna[w_off : w_off + 18]
                for off, seed in split_pigeonhole_3seeds(sub18):
                    sub18_map[seed].append((iv_id, t_gene, off, sub18))

    best_by_iv: dict[str, dict[str, dict[str, Any]]] = {str(q["interval_id"]): {} for q in queries}
    bulge_by_iv: dict[str, dict[str, dict[str, Any]]] = {str(q["interval_id"]): {} for q in queries}
    sub18_by_iv: dict[str, dict[str, dict[str, Any]]] = {str(q["interval_id"]): {} for q in queries}
    n_tx = 0

    def process_record(hdr: str, chunks: list[str]) -> None:
        nonlocal n_tx
        if not hdr:
            return
        n_tx += 1
        enst, ensg, sym, tx_bt, is_mane = parse_gencode_fasta_header(hdr)
        gene_bt = (gene_biotype_by_id or {}).get(ensg, "protein_coding" if tx_bt == "protein_coding" else tx_bt)
        tx_info = (tx_mrna_map or {}).get(enst) if tx_mrna_map is not None else None
        seq = "".join(chunks).upper()
        s_len = len(seq)

        chk3: set[tuple[str, int]] = set()
        for seed, entries in seed3_map.items():
            idx = seq.find(seed)
            while idx != -1:
                for iv_id, t_gene, off, q_dna, q_len in entries:
                    st = idx - off
                    if sym != t_gene and 0 <= st and st + q_len <= s_len and (iv_id, st) not in chk3:
                        chk3.add((iv_id, st))
                        nm, ngu, nd = count_mismatch_and_wobble(q_dna, seq[st : st + q_len])
                        if nm <= 2:
                            d_eej, reg, active = classify_spliced_hit_region(st, st + q_len, tx_info)
                            rk = (nm, nd, 0 if active else 1, d_eej, 0 if gene_bt == "protein_coding" else 1, 0 if is_mane else 1)
                            cur = best_by_iv[iv_id].get(sym)
                            if cur is None or rk < cur["_rk"]:
                                best_by_iv[iv_id][sym] = {
                                    "gene_symbol": sym, "ensembl_gene_id": ensg, "biotype": gene_bt, "tx_biotype": tx_bt,
                                    "in_mane_select": is_mane, "total_mismatches": nm, "gu_wobble_pairs": ngu,
                                    "destabilizing_mismatches": nd, "dist_to_eej_nt": d_eej, "tx_region": reg,
                                    "steric_active_region": active, "_rk": rk,
                                }
                idx = seq.find(seed, idx + 1)

        if not return_extended:
            return
        chkb: set[tuple[str, int]] = set()
        for bseed, bentries in bulge2_map.items():
            idx = seq.find(bseed)
            while idx != -1:
                for iv_id, t_gene, is_pref, half, q_dna, q_len in bentries:
                    if sym == t_gene:
                        continue
                    for s0 in ([idx] if is_pref else [idx - half - 1, idx - half + 1]):
                        if (iv_id, s0) not in chkb:
                            chkb.add((iv_id, s0))
                            bres = detect_internal_1nt_bulge(q_dna, seq, s0)
                            if bres is not None:
                                btype, mlen = bres
                                d_eej, reg, active = classify_spliced_hit_region(s0, s0 + mlen, tx_info)
                                rk = (0 if active else 1, d_eej, 0 if gene_bt == "protein_coding" else 1)
                                cur = bulge_by_iv[iv_id].get(sym)
                                if cur is None or rk < cur["_rk"]:
                                    bulge_by_iv[iv_id][sym] = {
                                        "gene_symbol": sym, "ensembl_gene_id": ensg, "biotype": gene_bt, "bulge_type": btype,
                                        "dist_to_eej_nt": d_eej, "tx_region": reg, "steric_active_region": active, "_rk": rk,
                                    }
                idx = seq.find(bseed, idx + 1)

        chks: set[tuple[str, int, str]] = set()
        for sseed, sentries in sub18_map.items():
            idx = seq.find(sseed)
            while idx != -1:
                for iv_id, t_gene, off, sub18 in sentries:
                    st = idx - off
                    if sym != t_gene and 0 <= st and st + 18 <= s_len and (iv_id, st, sub18) not in chks:
                        chks.add((iv_id, st, sub18))
                        nm, ngu, nd = count_mismatch_and_wobble(sub18, seq[st : st + 18])
                        if nd == 0:
                            d_eej, reg, active = classify_spliced_hit_region(st, st + 18, tx_info)
                            rk = (nm, 0 if active else 1, d_eej)
                            cur = sub18_by_iv[iv_id].get(sym)
                            if cur is None or rk < cur["_rk"]:
                                sub18_by_iv[iv_id][sym] = {
                                    "gene_symbol": sym, "ensembl_gene_id": ensg, "biotype": gene_bt,
                                    "sub18_mismatches": nm, "sub18_wobbles": ngu, "dist_to_eej_nt": d_eej,
                                    "tx_region": reg, "steric_active_region": active, "_rk": rk,
                                }
                idx = seq.find(sseed, idx + 1)

    with gzip.open(fasta_gz_path, "rt", encoding="utf-8") as fh:
        cur_hdr, chunks = "", []
        for line in fh:
            if line.startswith(">"):
                process_record(cur_hdr, chunks)
                cur_hdr, chunks = line, []
            else:
                chunks.append(line.strip())
        process_record(cur_hdr, chunks)

    for store in (best_by_iv, bulge_by_iv, sub18_by_iv):
        for iv_hits in store.values():
            for rec in iv_hits.values():
                rec.pop("_rk", None)
    return (best_by_iv, bulge_by_iv, sub18_by_iv, n_tx) if return_extended else best_by_iv


def deduplicate_sub18_0mm_hits(
    raw_hits: list[dict[str, Any]],
    *,
    merge_bp: int = 25,
) -> list[dict[str, Any]]:
    """Deduplicate sliding 18-mer 0-mm off-target hits by unique gene + non-overlapping genomic locus (<=merge_bp).

    Prevents +/-1 nt sliding sub-windows on >18-nt oligos from double-counting the same intronic/exonic hit.
    """
    by_locus: dict[tuple[str, str], dict[str, Any]] = {}
    for rec in raw_hits:
        if int(rec.get("total_mismatches", 0)) != 0:
            continue
        gsym = str(rec["gene_symbol"])
        hc = str(rec.get("hit_coord", ""))
        h_chr, h_rest = hc.split(":", 1) if ":" in hc else ("", "0-0(+)")
        h_lo = int(h_rest.split("-", 1)[0]) if "-" in h_rest else 0
        cand_d = int(rec.get("dist_to_splice_boundary_bp", rec.get("dist_bp", 0)))
        sub_iv = str(rec.get("sub18_interval", ""))
        loc_key = None
        for (eg, ek), prev in by_locus.items():
            if eg == gsym and prev["hit_chrom"] == h_chr and abs(prev["hit_start"] - h_lo) <= merge_bp:
                loc_key = (eg, ek)
                break
        if loc_key is None:
            by_locus[(gsym, f"{h_chr}:{h_lo}")] = {
                "sub18_interval": sub_iv,
                "n_overlapping_sub18_windows": 1,
                "gene_symbol": gsym,
                "biotype": str(rec.get("biotype", "unknown")),
                "hit_chrom": h_chr,
                "hit_start": h_lo,
                "hit_coord": hc,
                "dist_bp": cand_d,
                "steric_active_region": bool(rec.get("steric_active_region", False)),
            }
        else:
            prev = by_locus[loc_key]
            prev["n_overlapping_sub18_windows"] += 1
            if cand_d < prev["dist_bp"]:
                prev["dist_bp"] = cand_d
                prev["sub18_interval"] = sub_iv
                prev["hit_coord"] = hc
                prev["steric_active_region"] = prev["steric_active_region"] or bool(rec.get("steric_active_region", False))
    return sorted(by_locus.values(), key=lambda x: (0 if x["biotype"] == "protein_coding" else 1, x["dist_bp"], x["gene_symbol"]))


def classify_oligo_offtarget_status(
    *,
    spliced_hits: dict[str, dict[str, Any]],
    premRNA_hits: dict[str, dict[str, Any]],
    bulge_hits: dict[str, dict[str, Any]] | None = None,
    sub18_steric_hits: dict[str, dict[str, Any]] | None = None,
    unrestricted_sub18_0mm: list[dict[str, Any]] | None = None,
    cns_expr_map: dict[str, dict[str, Any]] | None = None,
    constraint_map: dict[str, dict[str, Any]] | None = None,
    is_gapmer: bool = False,
    collapse_sub18_to_4enum: bool = False,
) -> dict[str, Any]:
    """Unified steric-SSO and RNase H1 gapmer off-target classifier (v0.6.0).

    - Hard-fails any exact 0-mm spliced or full-length pre-mRNA hit (FAIL_EXACT_0MM_OFFTARGET),
      and any unrestricted protein-coding 18-mer 0-mm core (FAIL_SUB18_0MM_PC_CORE, or
      FAIL_EXACT_0MM_OFFTARGET when collapse_sub18_to_4enum=True).
    - For RNase H1 gapmers (is_gapmer=True), evaluates constrained CNS genes at ANY intronic/exonic
      distance (including <=2-mm within 1,000 nt), rather than restricting to <=50 bp splice proximity.
    """
    sp_vals = list(spliced_hits.values())
    pm_vals = list(premRNA_hits.values())
    sp_pc = [x for x in sp_vals if x.get("biotype") == "protein_coding"]
    sp_0 = [x for x in sp_vals if int(x.get("total_mismatches", 99)) == 0]
    sp_1 = [x for x in sp_vals if int(x.get("total_mismatches", 99)) == 1]
    sp_2_pc = [x for x in sp_pc if int(x.get("total_mismatches", 99)) == 2]
    sp_wob0 = [x for x in sp_pc if int(x.get("gu_wobble_pairs", 0)) > 0 and int(x.get("destabilizing_mismatches", 99)) == 0]
    pm_0 = [x for x in pm_vals if int(x.get("total_mismatches", 99)) == 0]
    pm_1 = [x for x in pm_vals if int(x.get("total_mismatches", 99)) == 1]
    pm_1_ss = [x for x in pm_1 if int(x.get("dist_to_splice_boundary_bp", 999999)) <= 50]
    pm_wob0 = [
        x for x in pm_vals
        if x.get("biotype") == "protein_coding"
        and int(x.get("gu_wobble_pairs", 0)) > 0
        and int(x.get("destabilizing_mismatches", 99)) == 0
        and int(x.get("dist_to_splice_boundary_bp", 999999)) <= 50
    ]
    pm_2_ss = [
        x for x in pm_vals
        if x.get("biotype") == "protein_coding"
        and int(x.get("total_mismatches", 99)) == 2
        and int(x.get("dist_to_splice_boundary_bp", 999999)) <= 25
    ]
    bg_pc = {
        k: v for k, v in (bulge_hits or {}).items()
        if v.get("biotype") == "protein_coding" and (is_gapmer or bool(v.get("steric_active_region", False)))
    }
    s18_pc = {
        k: v for k, v in (sub18_steric_hits or {}).items()
        if v.get("biotype") == "protein_coding" and (is_gapmer or bool(v.get("steric_active_region", False)))
    }
    unres_s18 = list(unrestricted_sub18_0mm or [])
    unres_s18_pc = [h for h in unres_s18 if h.get("biotype") == "protein_coding"]

    pm_2_eval = [x for x in pm_vals if x.get("biotype") == "protein_coding" and int(x.get("total_mismatches", 99)) == 2] if is_gapmer else pm_2_ss
    cns_expr = cns_expr_map or {}
    c_map = constraint_map or {}
    flagged: list[str] = []
    for layer, items in (
        ("spliced", sp_0 + sp_1 + sp_wob0 + (sp_2_pc if is_gapmer else [])),
        ("premRNA", pm_0 + pm_1 + pm_wob0 + pm_2_eval),
        ("bulge_1nt", list(bg_pc.values())),
        ("sub18_core", list(s18_pc.values())),
    ):
        for x in items:
            gsym = str(x["gene_symbol"])
            d_v = int(x.get("dist_to_eej_nt", x.get("dist_to_splice_boundary_bp", 0)))
            act = True if is_gapmer else bool(x.get("steric_active_region", d_v <= 50))
            est, cst = cns_expr.get(gsym, {}), c_map.get(gsym, {})
            pli, loeuf = cst.get("pLI"), cst.get("loeuf")
            is_c = (pli is not None and float(pli) >= 0.9) or (loeuf is not None and float(loeuf) <= 0.35)
            mm_v = int(x.get("total_mismatches", 1))
            mm_qual = (
                mm_v <= 1
                or int(x.get("destabilizing_mismatches", 0)) == 0
                or layer in ("bulge_1nt", "sub18_core")
                or (is_gapmer and mm_v == 2 and d_v <= 1000)
            )
            if act and x.get("biotype") == "protein_coding" and float(est.get("max_cns_ctrl_log2cpm", 0.0) or 0.0) >= 1.0 and is_c and mm_qual:
                pli_s = f"{float(pli):.2f}" if pli is not None else "none"
                loe_s = f"{float(loeuf):.3f}" if loeuf is not None else "none"
                flagged.append(f"{gsym}({layer}:{mm_v}mm,d={d_v}nt,pLI={pli_s},LOEUF={loe_s})")
    flagged = sorted(set(flagged))

    if sp_0 or pm_0:
        status = "FAIL_EXACT_0MM_OFFTARGET"
    elif unres_s18_pc:
        status = "FAIL_EXACT_0MM_OFFTARGET" if collapse_sub18_to_4enum else "FAIL_SUB18_0MM_PC_CORE"
    elif flagged:
        status = "WARN_1MM_OR_WOBBLE_CONSTRAINED_NEURONAL"
    elif sp_1 or pm_1_ss or sp_wob0 or pm_wob0 or pm_2_ss or bg_pc or s18_pc or unres_s18:
        status = "CAUTION_1MM_OR_WOBBLE_NONCONSTRAINED"
    else:
        status = "PASS_CLEAN_GE2MM"

    return {
        "offtarget_safety_status": status,
        "flagged_constrained_neuronal_hits": flagged,
        "spliced_0mm": len(sp_0),
        "spliced_1mm": len(sp_1),
        "spliced_2mm_pc": len(sp_2_pc),
        "spliced_wobble_only_pc": len(sp_wob0),
        "premRNA_0mm": len(pm_0),
        "premRNA_1mm": len(pm_1),
        "premRNA_1mm_50bp": len(pm_1_ss),
        "premRNA_wobble_50bp_pc": len(pm_wob0),
        "premRNA_2mm_25bp_pc": len(pm_2_ss),
        "bulge_1nt_pc": len(bg_pc),
        "sub18_steric_pc": len(s18_pc),
        "unrestricted_sub18_0mm_count": len(unres_s18),
        "unrestricted_sub18_0mm_pc_count": len(unres_s18_pc),
    }


def load_kozareva_clip_index(clip_path: str | Path) -> dict[tuple[str, str], dict[str, Any]]:
    """Load 1-based closed HOMER-annotated neuronal TDP-43 CLIP sites strictly by header name (Chr, Start, End, Strand),
    deduplicating exact coordinates and merging overlapping entries into distinct footprints per (chrom, strand).
    """
    fp = Path(clip_path)
    seen_by_cs: dict[tuple[str, str], set[tuple[int, int]]] = defaultdict(set)
    with fp.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        if not reader.fieldnames or not {"Chr", "Start", "End", "Strand"}.issubset(set(reader.fieldnames)):
            raise ValueError(f"CLIP file {fp.name} missing required HOMER headers Chr/Start/End/Strand: {reader.fieldnames}")
        for row in reader:
            ch, st = str(row["Chr"]).strip(), str(row["Strand"]).strip()
            if not ch or not st:
                continue
            seen_by_cs[(ch, st)].add((int(row["Start"]), int(row["End"])))

    idx: dict[tuple[str, str], dict[str, Any]] = {}
    for cs_key, pts_set in seen_by_cs.items():
        raw_pts = sorted(pts_set)
        merged: list[tuple[int, int, int]] = []
        for ps, pe in raw_pts:
            if not merged or ps > merged[-1][1] + 1:
                merged.append((ps, pe, 1))
            else:
                merged[-1] = (merged[-1][0], max(merged[-1][1], pe), merged[-1][2] + 1)
        idx[cs_key] = {"unique_entries": raw_pts, "merged_footprints": merged}
    return idx


def score_kozareva_clip(
    clip_idx: dict[tuple[str, str], dict[str, Any]],
    chrom: str,
    lo: int,
    hi: int,
    strand: str,
    *,
    flank_bp: int = 15,
    window_bp: int = 100,
) -> dict[str, Any]:
    """Classify strict core (d=0), +/-flank_bp, and +/-window_bp neuronal TDP-43 CLIP overlap."""
    blk = clip_idx.get((chrom, strand))
    if not blk:
        return {
            "clip_core_merged_footprints": 0,
            "clip_core_unique_entries": 0,
            "clip_flank_1_15bp_footprints": 0,
            "clip_within_100bp_footprints": 0,
            "nearest_clip_dist_bp": None,
            "wt_tdp43_clip_flag": "CLIP_FREE_100BP",
            "core_footprint_coords": [],
            "flank15_footprint_coords": [],
        }

    core_fp: list[str] = []
    flk_fp: list[str] = []
    within_win = 0
    min_d: int | None = None
    for ps, pe, n_ent in blk["merged_footprints"]:
        if pe < lo - window_bp or ps > hi + window_bp:
            continue
        within_win += 1
        if pe >= lo and ps <= hi:
            d = 0
            core_fp.append(f"{chrom}:{ps}-{pe}({strand})[{n_ent}_entries]")
        else:
            d = min(abs(pe - lo), abs(ps - hi))
            if d <= flank_bp:
                flk_fp.append(f"{chrom}:{ps}-{pe}({strand})[d={d}bp,{n_ent}_entries]")
        min_d = d if min_d is None else min(min_d, d)

    core_entries = sum(1 for ps, pe in blk["unique_entries"] if pe >= lo and ps <= hi)
    if core_fp:
        flag = "CORE_TDP43_CLIP_OVERLAP_EVICTION_RISK"
    elif flk_fp:
        flag = "FLANK_15BP_TDP43_CLIP_PROXIMITY_CAUTION"
    elif within_win > 0:
        flag = "DISTAL_16_100BP_CLIP_CLEAN_CORE"
    else:
        flag = "CLIP_FREE_100BP"
    return {
        "clip_core_merged_footprints": len(core_fp),
        "clip_core_unique_entries": core_entries,
        "clip_flank_1_15bp_footprints": len(flk_fp),
        "clip_within_100bp_footprints": within_win,
        "nearest_clip_dist_bp": min_d,
        "wt_tdp43_clip_flag": flag,
        "core_footprint_coords": core_fp[:6],
        "flank15_footprint_coords": flk_fp[:4],
    }
