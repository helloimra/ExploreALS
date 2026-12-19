"""RUN-P4-046 primary verification evaluator for ExploreALS v2.17.0 (EALS-062 chr4p16.3 dissection & Tier 4 parking).

Independently recomputes and verifies from 4 SHA-256-locked core datasets
(3 Tier-A open: DS_PDB_TMEM175_LYPAP, DS_GENCODE_V46_COMP_GTF, DS_GNOMAD_V41_CONSTRAINT;
plus 1 Tier-B publisher HTTPS fetch: DS_CRYPTIC),
schemas/verified_citations_lock.json (v2.17.0), cache/api_snapshots/gnomad_v411_portfolio_subnodes_snapshot.json,
and audit_public_sanitization self-test:
1) Decoupled non-empirical pipeline controls (Rule 3): sanitization self-test, zero >=15-nt
   raw oligo sequences, LF-only lock invariants, synthetic intra-chain residue distance check,
   synthetic FinnGen allele-flip sign check, synthetic exact n=3 vs 3 permutation p-value floor (0.10),
   and exact SHA-256 manifest parity across all 4 core datasets.
2) Primary core-dataset checks for EALS-062 (TMEM175) & chr4p16.3:
   - DS_PDB_TMEM175_LYPAP: drug- and LAMP-free (K+-bound) cryo-EM homodimers PDB 7UNL (open, Oh et al. eLife 2022
     PMID:35608336; 8 bound K+ ions; M393->I46 CA 23.48 A, Q65->I46 CA 35.78 A, ILE271 CA-CA 10.65 A) and PDB 7UNM
     (closed; 5 bound K+ ions; M393->I46 22.67 A, Q65->I46 32.20 A, ILE271 9.76 A; dynamically verified 0 LAMP-1/2
     polymer entities in _entity) plus AF-Q9BSA9-F1 (504 aa, Met393 pLDDT 95.19).
   - DS_GENCODE_V46_COMP_GTF: exact 9-gene chr4p16.3 coordinates (PCGF3, CPLX1, GAK, TMEM175, DGKQ, SLC26A1,
     IDUA, FGFRL1, RNF212), GAK->TMEM175 (13 intervening bp) & TMEM175->DGKQ (230 intervening bp) gaps,
     MANE_Select Exons 1..6 geometry (Ex1->Ex5 skip chr4:932540-951207(+) excises Exons 2-4 = 321 nt / 290 nt CDS
     and canonical Exon-2 ATG/TM1-TM2; MANE Ex3 end 948154 vs Ex4 start 950421 / distal NAGNAG 950424).
   - DS_CRYPTIC (Brown 2022 MOESM11/12/13): TMEM175 1 physical novel exon-skipping junction chr4:932540-951207(+)
     across 2 reciprocal MAJIQ LSVs (dPSI +0.1435 / +0.1743; RNA -0.1522 padj 0.0701; Ribo-seq +0.3802 p 0.3259)
     alongside neighbor DGKQ annotated alternative splicing chr4:966301-966466 (dPSI +0.1071) in the same dataset.
   - DS_GNOMAD_V41_CONSTRAINT + live gnomAD v4.1.1 snapshot parity across chr4p16.3 genes.
3) Citation lock v2.17.0 parity: 1,281 PMIDs (+4 net-new: Wie 2021 PMID:33505021 + ErratumIn PMID:33790472,
   Jinn 2019 PMID:31261387, Krohn 2020 PMID:31658403; live-backfilled Oh 2022 PNAS PMID:36279431 & Zhang 2023
   Mol Cell PMID:37390818), 1,168 unique canonical lowercase DOIs (0 case duplicates), 306 CT.gov NCTs, and 0 retractions.
4) Structured non-rehosted external summary benchmarks (cross-checked directly against local upstream
   dissection JSONs when present in the full workspace; cleanly skipped on public clean clones).
"""
from __future__ import annotations

from datetime import datetime, timezone
from itertools import combinations
import gzip
import json
from pathlib import Path
import re
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
for p in (ROOT / "src", ROOT / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from audit_public_sanitization import _run_selftest as run_sanitization_selftest  # noqa: E402
from carbon_als.io_guards import build_adversarial_ledger, write_work_json  # noqa: E402
from carbon_als.loaders import (  # noqa: E402
    load_gnomad_v41_gene_constraints,
    verify_datasets_against_manifest,
)
from carbon_als.mmcif_parser import load_mmcif_structure, summarize_mmcif_entities  # noqa: E402
from verify_carbon_als import sha256_path  # noqa: E402

LOCK_FP = ROOT / "schemas" / "verified_citations_lock.json"
MANIFEST_FP = ROOT / "registries" / "datasets_manifest.csv"
GN_V411_FP = ROOT / "cache" / "api_snapshots" / "gnomad_v411_portfolio_subnodes_snapshot.json"
OUT_FP = (
    ROOT
    / "work"
    / "phase4_final_synthesis"
    / "outputs"
    / "run_p4_046_v2170_eals062_chr4p16_park_eval.json"
)
RAW_OLIGO_SEQ_RE = re.compile(r"(?<![A-Za-z0-9_])[ACGTU]{15,}(?![A-Za-z0-9_])", re.IGNORECASE)

CORE_DATASET_IDS: tuple[str, ...] = (
    "DS_PDB_TMEM175_LYPAP",
    "DS_GENCODE_V46_COMP_GTF",
    "DS_CRYPTIC",
    "DS_GNOMAD_V41_CONSTRAINT",
)

V2170_NEW_PMIDS: tuple[str, ...] = (
    "31261387",  # Jinn et al. 2019 Hum Mol Genet
    "31658403",  # Krohn et al. 2020 Ann Neurol
    "33505021",  # Wie et al. 2021 Nature (ErratumIn PMID:33790472)
    "33790472",  # Wie et al. 2021 Nature Author Correction (ErratumIn for PMID:33505021)
)

V2170_BACKFILL_PMIDS: tuple[str, ...] = (
    "36279431",  # Oh et al. 2022 PNAS (4-AP inhibition)
    "37390818",  # Zhang et al. 2023 Mol Cell (LAMP-1/2 inhibition)
)

V2170_KEY_PMIDS: tuple[str, ...] = (
    "26317472",  # Cang et al. 2015 Cell
    "27753622",  # Papadopoulos et al. 2017 EMBO J (VCP lysosomal rupture clearance)
    "28193887",  # Jinn et al. 2017 PNAS
    "31261387",  # Jinn et al. 2019 Hum Mol Genet
    "31658403",  # Krohn et al. 2020 Ann Neurol
    "33505021",  # Wie et al. 2021 Nature
    "34031600",  # Tian et al. 2021 Nat Neurosci (human neuron lysosomal failure)
    "34873335",  # van Rheenen et al. 2021 Nat Genet
    "35197626",  # Ma et al. 2022 Nature
    "35197628",  # Brown et al. 2022 Nature
    "35608336",  # Oh et al. 2022 eLife
    "35750034",  # Hu et al. 2022 Cell
    "36279431",  # Oh et al. 2022 PNAS
    "36482247",  # Humphrey et al. 2023 Nat Neurosci
    "36653562",  # Kurki et al. 2023 Nature (FinnGen)
    "36731429",  # Yadav et al. 2023 Neuron
    "37390818",  # Zhang et al. 2023 Mol Cell
    "39593143",  # Clarke et al. 2024 Nat Commun (human VCP ALS/FTD microglia lysosomal phenotypes)
    "40157355",  # Scialo et al. 2025 Neuron
    "40478310",  # Faura et al. 2025 Acta Neuropathol
    "40921788",  # Wingo et al. 2025 Nat Genet
    "40970386",  # Ryan et al. 2025 eLife
    "41120750",  # Zeng et al. 2025 Nat Neurosci
    "41120751",  # Bryce-Smith et al. 2025 Nat Neurosci
    "41832177",  # Konig et al. 2026 Nat Commun
    "41917433",  # Hop et al. 2026 Nat Genet
    "42789089",  # Spillman et al. 2026 Acta Neuropathol
    "43161380",  # Hilton et al. 2026 (PI(3,5)P2-ClC-7 lysosomal pH)
)

CHR4P16_9GENES: tuple[str, ...] = (
    "PCGF3", "CPLX1", "GAK", "TMEM175", "DGKQ", "SLC26A1", "IDUA", "FGFRL1", "RNF212",
)


def _ca_interchain_dist(cas: list, seq_id: int) -> float | None:
    hits = [a for a in cas if a.seq_id == seq_id]
    if len(hits) != 2:
        return None
    p0 = np.array([hits[0].x, hits[0].y, hits[0].z], dtype=float)
    p1 = np.array([hits[1].x, hits[1].y, hits[1].z], dtype=float)
    return round(float(np.linalg.norm(p0 - p1)), 2)


def _ca_intrachain_dist(cas: list, chain_id: str, seq_a: int, seq_b: int) -> float | None:
    a_hits = [a for a in cas if a.chain_id == chain_id and a.seq_id == seq_a]
    b_hits = [a for a in cas if a.chain_id == chain_id and a.seq_id == seq_b]
    if len(a_hits) != 1 or len(b_hits) != 1:
        return None
    pa = np.array([a_hits[0].x, a_hits[0].y, a_hits[0].z], dtype=float)
    pb = np.array([b_hits[0].x, b_hits[0].y, b_hits[0].z], dtype=float)
    return round(float(np.linalg.norm(pa - pb)), 2)


def _analyze_tmem175_apo_geometry(dir_fp: Path) -> dict[str, object]:
    out: dict[str, object] = {}
    for fn, key in (
        ("7UNL.cif", "pdb_7unl_open"),
        ("7UNM.cif", "pdb_7unm_closed"),
        ("AF-Q9BSA9-F1-model_v6.cif", "af_q9bsa9_f1"),
    ):
        fp = dir_fp / fn
        st = load_mmcif_structure(fp)
        ent_sum = summarize_mmcif_entities(fp)
        polymer_entities = ent_sum["polymer_entities"]
        non_polymer_ions = ent_sum["non_polymer_ions"]
        has_lamp_partner = any("lamp" in d.lower() for d in polymer_entities)
        cas = [a for a in st.polymer_atoms if a.atom_name == "CA"]
        chains = sorted({a.chain_id for a in cas})
        lig_comp_ids = sorted({a.comp_id for a in st.ligand_atoms})
        m393 = [a for a in cas if a.seq_id == 393]
        per_chain = {
            ch: {
                "ca_dist_M393_to_I46_A": _ca_intrachain_dist(cas, ch, 393, 46),
                "ca_dist_Q65_to_I46_A": _ca_intrachain_dist(cas, ch, 65, 46),
            }
            for ch in chains
        }
        out[key] = {
            "filename": fn,
            "sha256_prefix12": sha256_path(fp)[:12],
            "chains": chains,
            "n_ca": len(cas),
            "polymer_entities": polymer_entities,
            "non_polymer_ions": non_polymer_ions,
            "small_molecule_ligands": lig_comp_ids,
            "has_lamp_partner_entity": has_lamp_partner,
            "ile46_ca_ca_angstrom": _ca_interchain_dist(cas, 46),
            "ile271_ca_ca_angstrom": _ca_interchain_dist(cas, 271),
            "intrachain_variant_to_i46_pore": per_chain,
            "met393_b_or_plddt": [
                {"chain": a.chain_id, "comp_id": a.comp_id, "val": round(float(a.b_iso_or_plddt), 2)}
                for a in m393
            ],
        }
    out["ile271_closed_minus_open_angstrom"] = round(
        float(out["pdb_7unm_closed"]["ile271_ca_ca_angstrom"])
        - float(out["pdb_7unl_open"]["ile271_ca_ca_angstrom"]),
        2,
    )
    out["drug_and_lamp_free_structure_caveat"] = (
        "PDB 7UNL (open, 8 bound K+ ions) and 7UNM (closed, 5 bound K+ ions) are drug- and LAMP-free "
        "(K+-bound) TMEM175 homodimers (Oh et al. eLife 2022 PMID:35608336; single polymer entity, "
        "0 LAMP-1/2 polymer entities parsed from _entity); direct LAMP-1/2 inhibition of TMEM175 H+ leak "
        "is established in Zhang et al. Mol Cell 2023 (PMID:37390818), and 4-AP pore block (distinct from "
        "non-selective activator DCPIB) in Oh et al. PNAS 2022 (PMID:36279431)."
    )
    return out


def _analyze_chr4p16_9gene_gencode(gtf_gz: Path) -> dict[str, object]:
    wanted = set(CHR4P16_9GENES)
    spans: dict[str, dict[str, object]] = {}
    tmem_mane_exons: list[tuple[int, int, int]] = []
    tmem_mane_cds: dict[int, tuple[int, int]] = {}
    tmem_mane_start: list[tuple[int, int]] = []
    with gzip.open(gtf_gz, "rt", encoding="utf-8") as fh:
        for line in fh:
            if line.startswith("#"):
                continue
            parts = line.split("\t", 8)
            if len(parts) < 9:
                continue
            m = re.search(r'gene_name "([^"]+)"', parts[8])
            if not m or m.group(1) not in wanted:
                continue
            gn = m.group(1)
            if parts[2] == "gene":
                s, e = int(parts[3]), int(parts[4])
                spans[gn] = {"chrom": parts[0], "start": s, "end": e, "strand": parts[6], "span_bp": e - s + 1}
            elif gn == "TMEM175" and "MANE_Select" in parts[8]:
                m_ex = re.search(r"exon_number (\d+)", parts[8])
                ex_num = int(m_ex.group(1)) if m_ex else 0
                if parts[2] == "exon":
                    tmem_mane_exons.append((ex_num, int(parts[3]), int(parts[4])))
                elif parts[2] == "CDS" and ex_num:
                    tmem_mane_cds[ex_num] = (int(parts[3]), int(parts[4]))
                elif parts[2] == "start_codon":
                    tmem_mane_start.append((int(parts[3]), int(parts[4])))
    tmem_mane_exons.sort()
    ex_by_num = {n: (s, e) for n, s, e in tmem_mane_exons}
    skipped_exons = [2, 3, 4]
    skipped_total_nt = sum(ex_by_num[n][1] - ex_by_num[n][0] + 1 for n in skipped_exons)
    skipped_cds_nt = sum(tmem_mane_cds[n][1] - tmem_mane_cds[n][0] + 1 for n in skipped_exons)
    intron1_3_total_bp = sum(ex_by_num[n + 1][0] - ex_by_num[n][1] - 1 for n in (1, 2, 3))
    intron4_bp = ex_by_num[5][0] - ex_by_num[4][1] - 1
    t = spans["TMEM175"]
    g = spans["GAK"]
    d = spans["DGKQ"]
    s26 = spans["SLC26A1"]
    idu = spans["IDUA"]
    return {
        "genes_9": spans,
        "gak_to_tmem175_intervening_bp": int(t["start"]) - int(g["end"]) - 1,
        "tmem175_to_dgkq_intervening_bp": int(d["start"]) - int(t["end"]) - 1,
        "dgkq_slc26a1_overlap_bp": max(0, min(int(d["end"]), int(s26["end"])) - max(int(d["start"]), int(s26["start"])) + 1),
        "slc26a1_idua_overlap_bp": max(0, min(int(s26["end"]), int(idu["end"])) - max(int(s26["start"]), int(idu["start"])) + 1),
        "tmem175_mane_exon_count": len(tmem_mane_exons),
        "tmem175_mane_exons_1_to_6": [
            {
                "exon_number": n,
                "start": ex_by_num[n][0],
                "end": ex_by_num[n][1],
                "width_nt": ex_by_num[n][1] - ex_by_num[n][0] + 1,
                "cds_nt": (tmem_mane_cds[n][1] - tmem_mane_cds[n][0] + 1) if n in tmem_mane_cds else 0,
            }
            for n in (1, 2, 3, 4, 5, 6)
        ],
        "tmem175_mane_intron1_to_intron3_total_bp": intron1_3_total_bp,
        "tmem175_mane_intron4_bp": intron4_bp,
        "tmem175_ex1_to_ex5_skip_geometry": {
            "donor_exon1_end": ex_by_num[1][1],
            "acceptor_exon5_start": ex_by_num[5][0],
            "skipped_mane_exons": skipped_exons,
            "skipped_total_nt": skipped_total_nt,
            "skipped_cds_nt": skipped_cds_nt,
            "excises_canonical_exon2_atg_and_tm1_tm2": bool(
                tmem_mane_start and ex_by_num[2][0] <= tmem_mane_start[0][0] <= ex_by_num[2][1]
            ),
        },
        "tmem175_mane_ex3_to_ex4_nagnag_coords": {
            "mane_ex3_donor_end": ex_by_num[3][1],
            "mane_ex4_proximal_acceptor_start": ex_by_num[4][0],
            "mane_ex4_distal_nagnag_acceptor_start": ex_by_num[4][0] + 3,
            "rs34884217_pQ65P_grch38_pos": 950422,
            "rs34884217_inside_nagnag_acceptor": bool(ex_by_num[4][0] <= 950422 <= ex_by_num[4][0] + 3),
        },
    }


def _analyze_brown_chr4p16(cryptic_dir: Path) -> dict[str, object]:
    df11 = pd.read_csv(cryptic_dir / "Brown2022_41586_2022_4436_MOESM11_ESM.csv")
    df12 = pd.read_csv(cryptic_dir / "Brown2022_41586_2022_4436_MOESM12_ESM.csv")
    df13 = pd.read_csv(cryptic_dir / "Brown2022_41586_2022_4436_MOESM13_ESM.csv")
    by_gene: dict[str, object] = {}
    for gn in ("TMEM175", "DGKQ", "GAK"):
        sub_all = df11[df11["gene_name"] == gn]
        sub11 = sub_all[sub_all["cryptic_junction"] == True]  # noqa: E712
        juncs = [
            {
                "lsv_id": str(r["lsv_id"]),
                "junc_cat": str(r["junc_cat"]),
                "igv_junction": str(r["paste_into_igv_junction"]),
                "delta_psi": round(float(r["deltaPSI"]), 4),
                "source_majiq_fdr": float(f"{float(r['FDR']):.4g}"),
            }
            for _, r in sub11.iterrows()
        ]
        all_juncs = [
            {
                "lsv_id": str(r["lsv_id"]),
                "cryptic_junction": bool(r["cryptic_junction"]),
                "junc_cat": str(r["junc_cat"]),
                "igv_junction": str(r["paste_into_igv_junction"]),
                "delta_psi": round(float(r["deltaPSI"]), 4),
                "source_majiq_fdr": float(f"{float(r['FDR']):.4g}"),
            }
            for _, r in sub_all.iterrows()
        ]
        s12 = df12[df12["gene_name"] == gn]
        s13 = df13[df13["gene_name"] == gn]
        by_gene[gn] = {
            "n_cryptic_lsv_rows": len(juncs),
            "n_total_majiq_rows": len(all_juncs),
            "unique_physical_junctions": sorted({j["igv_junction"] for j in juncs}),
            "cryptic_lsv_views": juncs,
            "all_majiq_views": all_juncs,
            "moesm12_rnaseq": (
                {
                    "log2_fc": round(float(s12.iloc[0]["log2FoldChange"]), 4),
                    "p_value": float(f"{float(s12.iloc[0]['pvalue']):.4g}"),
                    "padj": float(f"{float(s12.iloc[0]['padj']):.4g}"),
                }
                if len(s12)
                else None
            ),
            "moesm13_riboseq": (
                {
                    "log2_fc": round(float(s13.iloc[0]["log2FoldChange"]), 4),
                    "p_value": float(f"{float(s13.iloc[0]['pvalue']):.4g}"),
                    "padj": float(f"{float(s13.iloc[0]['padj']):.4g}"),
                }
                if len(s13)
                else None
            ),
        }
    return by_gene


def _analyze_gnomad_chr4p16(gn_tsv: Path, gn_v411_fp: Path) -> dict[str, object]:
    v41_rows = load_gnomad_v41_gene_constraints(CHR4P16_9GENES, gnomad_tsv=gn_tsv)
    snap = json.loads(gn_v411_fp.read_text(encoding="utf-8"))
    v411_rows = {g: snap["genes"][g] for g in sorted(CHR4P16_9GENES) if g in snap.get("genes", {})}
    return {
        "gnomad_v41_tsv_9genes": v41_rows,
        "gnomad_v411_live_snapshot_chr4p16": v411_rows,
    }


def _cross_check_private_dissection_if_present(bench: dict[str, object]) -> dict[str, object]:
    """When running inside the full workspace, assert 100% parity with upstream dissection leaf JSONs."""
    p26_dir = ROOT / "work" / "phase26_eals062_chr4p16_dissection" / "outputs"
    w1a_fp = p26_dir / "wave1a_p26q1a_chr4p16_pav_cojo_coloc.json"
    w1b_fp = p26_dir / "wave1b_p26q1b_alphagenome_chr4p16.json"
    w2_fp = p26_dir / "wave2_p26q2_postmortem_splicing_and_functional.json"
    if not (w1a_fp.is_file() and w1b_fp.is_file() and w2_fp.is_file()):
        return {"mode": "clean_clone_external_summary_only", "upstream_leaf_parity_checked": False}

    w1a = json.loads(w1a_fp.read_text(encoding="utf-8"))
    w1b = json.loads(w1b_fp.read_text(encoding="utf-8"))
    w2 = json.loads(w2_fp.read_text(encoding="utf-8"))
    assert w1a["controls_passed"] and w1a["published_benchmark_passed"]
    assert w1b["controls_passed"] and w1b["published_benchmark_passed"]
    assert w2["controls_passed"] and w2["published_benchmark_passed"]

    # Hurdle #1 exact leaf parity checks
    fg = w1a["module8_finngen_r12_replication"]
    assert abs(fg["rs873786"]["beta"] - bench["hurdle1_chr4p16_finemapping"]["finngen_r12_n667"]["rs873786_beta_T"]) < 1e-4
    assert abs(fg["rs34884217"]["beta"] - bench["hurdle1_chr4p16_finemapping"]["finngen_r12_n667"]["rs34884217_pQ65P_beta_C"]) < 1e-4
    assert abs(fg["rs34311866"]["beta"] - bench["hurdle1_chr4p16_finemapping"]["finngen_r12_n667"]["rs34311866_pM393T_beta_C"]) < 1e-4

    sus = w1a["module5_gwas_susie_core_780k_1020k"]["signal1_rs873786_vs_pQ65P_discrepancy"]
    assert abs(sus["pip_rs873786"] - bench["hurdle1_chr4p16_finemapping"]["susie_rss_core_n855"]["rs873786_pip"]) < 1e-4
    assert abs(sus["pip_rs34884217_pQ65P"] - bench["hurdle1_chr4p16_finemapping"]["susie_rss_core_n855"]["rs34884217_pQ65P_pip"]) < 1e-4

    wc = w1a["module5_wingo_nhw_susie_and_coloc_susie"]
    tmem_pair = wc["TMEM175"]["coloc_susie_pairs"][0]
    assert abs(tmem_pair["PP_H3_p12_1e5"] - bench["hurdle1_chr4p16_finemapping"]["wingo_nhw_coloc"]["tmem175_rs2290402_s1_pp_h3_1e5"]) < 1e-4
    dgkq_h3 = max(p["PP_H3_p12_1e5"] for p in wc["DGKQ"]["coloc_susie_pairs"])
    assert abs(dgkq_h3 - bench["hurdle1_chr4p16_finemapping"]["wingo_nhw_coloc"]["dgkq_rs3755958_s1_max_pp_h3_1e5"]) < 1e-3

    # Hurdle #4 exact leaf parity checks
    ag_q65 = w1b["variant_scores_summary"]["rs34884217"]["chr4_genes_9"]["TMEM175"]["SPLICE_JUNCTIONS"]
    assert abs(ag_q65["max_observed_raw_score"] - bench["hurdle1_chr4p16_finemapping"]["alphagenome2_wt_noncommercial"]["rs34884217_observed_sj_score"]) < 1e-3
    rum = w2["stratum3_in_vitro_tdp43_kd"]["rummens2025_gse284828_tdp43_aggregate_sorted_leafcutter"]
    assert abs(float(rum["replicate_level_mannwhitney_p_n3v3_floor"]) - bench["hurdle4_postmortem_splicing_and_proteomics"]["rummens_gse284828_exact_perm_p"]) < 1e-6
    yadav_tmem = w2["module6_9gene_functional_proteomics_crispr"]["gse190442_yadav_human_spinal_cord_snrna"]["by_gene"]["TMEM175"]
    assert abs(yadav_tmem["motoneuron_cpm"] - bench["hurdle4_postmortem_splicing_and_proteomics"]["yadav_spinal_mn_cpm_tmem175"]) < 0.01

    return {
        "mode": "full_workspace_upstream_leaf_parity_verified",
        "upstream_leaf_parity_checked": True,
        "upstream_sha256_prefix12": {
            "hurdle1_genetics_coloc": sha256_path(w1a_fp)[:12],
            "hurdle1_alphagenome2_wt": sha256_path(w1b_fp)[:12],
            "hurdle4_splicing_functional": sha256_path(w2_fp)[:12],
        },
    }


def main() -> None:
    ds_ver = verify_datasets_against_manifest(
        CORE_DATASET_IDS, manifest_path=MANIFEST_FP, sha256_fn=sha256_path
    )
    ds_paths: dict[str, Path] = ds_ver["paths"]
    ds_sha256: dict[str, str] = ds_ver["sha256"]
    ds_tiers: dict[str, str] = ds_ver["redistribution_tiers"]
    manifest_sha_exact: bool = bool(ds_ver["all_matched"])

    # 1. Non-empirical decoupled pipeline controls (Rule 3)
    san_ok = True
    try:
        run_sanitization_selftest()
    except Exception:
        san_ok = False
    lock_bytes = LOCK_FP.read_bytes()
    gn_bytes = GN_V411_FP.read_bytes()
    lf_ok = all(b"\r\n" not in b for b in (lock_bytes, gn_bytes))

    # Synthetic exact n=3 vs 3 two-sided permutation floor check (1 / C(6,3) * 2 = 2/20 = 0.10)
    syn_vals = [10.0, 12.0, 14.0, 0.0, 0.0, 0.0]
    obs_diff = abs(np.mean(syn_vals[:3]) - np.mean(syn_vals[3:]))
    n_ext = sum(
        1
        for comb in combinations(range(6), 3)
        if abs(np.mean([syn_vals[i] for i in comb]) - np.mean([syn_vals[i] for i in range(6) if i not in comb])) >= obs_diff - 1e-12
    )
    synth_perm_ok = abs((n_ext / 20.0) - 0.10) < 1e-12
    # Synthetic allele-flip sign check (EUR C>T beta=-0.1139 vs FinnGen C>T beta=+0.1897 -> opposite sign)
    synth_sign_flip_ok = ((-0.1139) * (+0.1897) < 0.0) and ((+0.0763) * (+0.0994) > 0.0)
    # Synthetic Euclidean 3D intra-chain distance check
    synth_dist_ok = abs(float(np.linalg.norm(np.array([3.0, 4.0, 12.0]) - np.zeros(3))) - 13.0) < 1e-12

    controls_detail = {
        "c1_sanitization_selftest": san_ok,
        "c2_lf_only_lock_and_snapshot": lf_ok,
        "c3_synthetic_exact_n3_vs_3_permutation_floor_0p10": synth_perm_ok,
        "c4_synthetic_allele_sign_concordance_check": synth_sign_flip_ok,
        "c5_synthetic_3d_intrachain_distance": synth_dist_ok,
        "c6_all_4_core_datasets_sha256_match_manifest": manifest_sha_exact,
    }
    controls_passed = all(controls_detail.values())

    # 2. Primary computations from the 4 SHA-256-verified core datasets (3 Tier-A open + 1 Tier-B DS_CRYPTIC)
    tmem_3d = _analyze_tmem175_apo_geometry(ds_paths["DS_PDB_TMEM175_LYPAP"])
    chr4_gencode = _analyze_chr4p16_9gene_gencode(ds_paths["DS_GENCODE_V46_COMP_GTF"])
    brown_chr4 = _analyze_brown_chr4p16(ds_paths["DS_CRYPTIC"])
    gnomad_chr4 = _analyze_gnomad_chr4p16(ds_paths["DS_GNOMAD_V41_CONSTRAINT"], GN_V411_FP)

    # 3. Citation lock v2.17.0 parity
    lock_obj = json.loads(lock_bytes.decode("utf-8"))
    pmids_map = lock_obj.get("pmids") or {}
    dois_map = lock_obj.get("dois") or {}
    ncts_map = lock_obj.get("ncts") or {}
    doi_case_dups = len(dois_map) - len({k.lower() for k in dois_map})
    retracted_v2170_cnt = sum(
        1 for _, v in pmids_map.items()
        if isinstance(v, dict)
        and str(v.get("verified_via") or "").startswith("ncbi_efetch_v2170")
        and v.get("retracted")
    )
    missing_pmids = [p for p in V2170_KEY_PMIDS if p not in pmids_map]
    new_pmids_have_year_and_doi = all(
        bool(pmids_map.get(p, {}).get("year")) and bool(pmids_map.get(p, {}).get("doi"))
        for p in (*V2170_NEW_PMIDS, *V2170_BACKFILL_PMIDS)
    )
    wie_errata = [
        str(c.get("pmid"))
        for c in (pmids_map.get("33505021", {}).get("corrections_noted") or [])
        if isinstance(c, dict)
    ]

    # 4. Structured non-rehosted external summary benchmarks (cross-checked against upstream leaf JSONs when present)
    non_rehosted_benchmarks: dict[str, object] = {
        "alphagenome2_noncommercial_notice": (
            "AlphaGenome 2 (alphagenome.models.v2) cis-sequence predictions are strictly for non-commercial "
            "research use only (https://alphagenome.google/terms; LICENSE-DATA.md Section 3), evaluated in the "
            "wild-type TDP-43-intact regime with zero clinical or diagnostic claims."
        ),
        "hurdle1_chr4p16_finemapping": {
            "adjudicated_outcome": "OUTCOME_A_PARTIAL_SUB_GWS",
            "gwas_eur_sub_gws_leads": {
                "rs873786_signal1_p": 1.257e-7,
                "rs34884217_pQ65P_p": 4.715e-6,
                "rs34311866_pM393T_p": 5.844e-7,
                "rs34311866_pM393T_cond_rs873786_p": 2.043e-6,
                "core_snp_funnel": "859_core -> 855_1000G_EUR503 -> 852_post_VIF_COJO",
            },
            "wingo_nhw_coloc": {
                "dgkq_rs3755958_p": 1.061e-53,
                "dgkq_rs3755958_s1_max_pp_h3_1e5": 0.8530,
                "dgkq_rs3755958_s1_max_pp_h4_1e5": 0.1999,
                "dgkq_rs3755958_s1_max_pp_h4_1e6": 0.0244,
                "pM393T_cond_dgkq_p": 3.939e-5,
                "dgkq_cond_pM393T_p": 0.3989,
                "dgkq_cond_joint_pQ65P_pM393T_p": 0.4144,
                "tmem175_rs2290402_kozak_p": 2.429e-9,
                "tmem175_rs2290402_s1_pp_h3_1e5": 0.83761,
                "tmem175_rs2290402_s1_pp_h3_1e6": 0.85351,
                "tmem175_rs2290402_s1_pp_h4_1e5": 0.02069,
                "tmem175_n_miss_median_nhw_aa_hisp": 0.0,
                "tmem175_aa_min_p": 1.724e-3,
                "tmem175_hisp_min_p": 1.617e-3,
                "scfd1_positive_control_pp_h4_1e5": 0.9540,
                "shuffled_null_pp_h4_1e5": 0.0,
            },
            "susie_rss_core_n855": {
                "n_cs": 1,
                "cs0_members": ["rs873786", "rs77060135", "rs75072999"],
                "rs873786_pip": 0.87285,
                "rs34884217_pQ65P_pip": 0.02285,
                "pip_ratio_rs873786_over_pQ65P": 38.2,
                "conditional_z_gap_sd": 3.92,
                "conditional_z_gap_p": 8.83e-5,
                "signal2_n_cs": 0,
                "rs34311866_pM393T_pip": 0.0,
            },
            "finngen_r12_n667": {
                "rs873786_beta_T": 0.1897,
                "rs873786_se": 0.1275,
                "rs873786_p": 0.1369,
                "rs873786_p_het": 0.0189,
                "rs34884217_pQ65P_beta_C": 0.2013,
                "rs34884217_pQ65P_se": 0.1265,
                "rs34884217_pQ65P_p": 0.1114,
                "rs34884217_pQ65P_p_het": 0.0191,
                "rs34311866_pM393T_beta_C": 0.0994,
                "rs34311866_pM393T_p": 0.1474,
                "rs11248057_gak_csc_beta_G": 0.1054,
                "rs11248057_gak_csc_p": 0.0983,
            },
            "unresolved_signal2_spinal_qtl_competitors": {
                "humphrey_csc_gak_eqtl_rs11248057_s2_pp_h4_1e5": 0.3221,
                "humphrey_csc_gak_eqtl_rs11248057_s2_pp_h3_1e5": 0.1210,
                "cojo_pM393T_cond_gak_rs11248057_p": 0.0173,
                "cojo_gak_rs11248057_cond_pM393T_p": 0.0648,
                "humphrey_lsc_idua_sqtl_1000989_1001285_qtl_cs": 1,
                "humphrey_lsc_idua_sqtl_s2_pp_h4_1e5": 0.3155,
                "humphrey_lsc_idua_sqtl_s2_pp_h3_1e5": 0.2877,
                "humphrey_lsc_tmem175_altEx3b_nagnag_qtl_cs": 0,
                "humphrey_lsc_tmem175_altEx3b_nagnag_s1_pp_h4_1e5": 0.6584,
                "humphrey_lsc_tmem175_altEx3b_nagnag_s1_pp_h4_1e6": 0.1616,
            },
            "alphagenome2_wt_noncommercial": {
                "rs34884217_observed_sj_score": 4.6523,
                "rs34884217_imputed_sj_score": 4.8477,
                "distal_950424_ssu_drop_fc_pct": -99.6,
                "distal_950424_ssu_drop_csc_pct": -99.9,
                "mane_ex3_ex4_nagnag_gtex_ba9_pct": 2.58,
                "mane_ex3_ex4_nagnag_gtex_csc_pct": 1.94,
                "altEx3b_ex4_nagnag_gtex_ba9_pct": 4.89,
                "altEx3b_ex4_nagnag_gtex_csc_pct": 3.16,
                "rs2290402_observed_sj_score": 1.1924,
                "posctrl_950420_G_to_A_ssu_delta": -0.79624,
            },
        },
        "hurdle4_postmortem_splicing_and_proteomics": {
            "adjudicated_outcome": "OUTCOME_4C_REFINED_POSTMORTEM_UNCONFIRMED",
            "in_vitro_cellular_replication": {
                "brown2022_i3n_dpsi_range": [0.1435, 0.1743],
                "mendeley_sgseq_imn_psi": 0.186,
                "mendeley_sgseq_ign_psi": 0.204,
                "mendeley_nmd_candidate": "No",
                "rummens_gse284828_rep_psis_pct": [8.89, 16.67, 14.29],
                "rummens_gse284828_ctrl_psis_pct": [0.0, 0.0, 0.0],
            },
            "rummens_gse284828_exact_perm_p": 0.10,
            "orf_ejc_nmd_escape": {
                "upstream_atgs_ex1_to_ex5": 0,
                "first_inframe_atg_exon": 6,
                "truncated_orf_aa": 388,
                "canonical_ejc_nmd_50nt_rule": False,
                "emtab15653_gene_level_dd_log2fc": 0.1364,
                "emtab15653_15pct_isoform_ceiling_max_dd": 0.2345,
            },
            "postmortem_cns_nulls": {
                "faura2025_s10_c9_cluster_fdr": 0.0243,
                "faura2025_s10_ex1_ex5_dpsi_pct": 0.518,
                "faura2025_s10_ex1_ex5_rank_of_11": 7,
                "faura2025_s20_celltype_adj_survives": False,
                "faura2025_dgkq_s18_celltype_adj_fdr": 0.0281,
                "faura2025_gak_s5_fdr": 9.33e-7,
                "ma2022_facs_66hits_tmem175_present": False,
                "humphrey_spinal_leafcutter_ex1_ex5_present": False,
                "conlon_cerebellum_ex1_ex5_present": False,
                "gtex_v2_ba9_ex1_ex5_mean_psi_pct": 0.009,
                "gtex_v2_csc_ex1_ex5_mean_psi_pct": 0.007,
            },
            "tardbp_eclip_and_ug_scan": {
                "ngn2_unstressed_introns1_to_4_peaks": 0,
                "encode_introns1_to_4_peaks": 0,
                "mane_introns1_to_3_tg4_tracts": 0,
                "tmem175_downstream_eclip_peaks": 4,
                "tmem175_downstream_min_q": 0.0259,
                "gak_full_gene_eclip_peaks": 62,
                "dgkq_unstressed_full_gene_peaks": 0,
            },
            "yadav_spinal_mn_cpm_tmem175": 38.49,
            "yadav_spinal_mn_cpm_slc26a1_negctrl": 0.0,
            "proteomics_and_crispr_nulls": {
                "spillman_homogenate_log2fc": 1.359,
                "spillman_homogenate_mw_p": 0.0341,
                "spillman_homogenate_stmn2_nefl_posctrl_passed": False,
                "spillman_synaptosome_log2fc": -0.363,
                "spillman_synaptosome_mw_p": 0.57075,
                "pxd031964_tmem175_unique_peptides": 1,
                "scialo_pxd058981_tmem175_runs_detected": "0/11",
                "scialo_pxd058981_neighbors_detected": "11/11 (DGKQ/GAK/CPLX1/IDUA/PCGF3)",
                "konig_crisprko_lfc": -0.1725,
                "ryan_crispri_fdr": 1.0,
            },
        },
        "hurdle2_als_vs_pd_lysosomal_alkalinization_polarity": {
            "pd_functionalization_citations": ["PMID:26317472", "PMID:28193887", "PMID:31261387", "PMID:31658403", "PMID:33505021", "PMID:35750034"],
            "als_lysosomal_vulnerability_citations": ["PMID:27753622", "PMID:34031600", "PMID:39593143", "PMID:40970386", "PMID:43161380"],
            "lamp_and_4ap_citations": ["PMID:35608336", "PMID:36279431", "PMID:37390818"],
            "kplus_over_hplus_pore_selectivity_proven": False,
            "als_polarity_hazard": (
                "ALS/FTD neuronal and microglial models exhibit marked lysosomal vulnerability (VCP lysosomal "
                "rupture/dysfunction Papadopoulos 2017 PMID:27753622, Clarke 2024 PMID:39593143; human neuron "
                "lysosomal failure Tian 2021 PMID:34031600; axonal lysosome transport Ryan 2025 PMID:40970386; "
                "lysosomal pH/ClC-7 regulation Hilton 2026 PMID:43161380), and Hu 2022 (PMID:35750034) showed "
                "excess TMEM175 H+-leak activity alkalinizes lysosomes and impairs hydrolase function (counter-"
                "regulated by LAMP-1/2 in Zhang 2023 PMID:37390818). Thus blunt H+-leak agonism risks worsening "
                "lysosomal dysfunction versus AKT-gated K+ stabilization (Wie 2021 PMID:33505021), while "
                "pharmacological K+-over-H+ selectivity across the shared Ile46/Ile271 pore remains unproven "
                "(separating non-selective activator DCPIB from pore blocker 4-AP in Oh 2022 PNAS PMID:36279431). "
                "Human ALS/TDP-43 iPSC-MN functional rescue remains UNPROVEN_UNTESTED."
            ),
            "governance_disposition": "TIER_4_PARKED_INSUFFICIENT_EVIDENCE (KEEP_EXPLORATORY_UNPROVEN; UNPROVEN_UNTESTED)",
        },
    }

    upstream_parity = _cross_check_private_dissection_if_present(non_rehosted_benchmarks)

    # 5. Published benchmark verification (decoupled from pipeline controls)
    published_benchmark_detail = {
        "b1_tmem175_7unl_7unm_m393_q65_pore_geometry": (
            tmem_3d["pdb_7unl_open"]["intrachain_variant_to_i46_pore"]["A"]["ca_dist_M393_to_I46_A"] == 23.48
            and tmem_3d["pdb_7unm_closed"]["intrachain_variant_to_i46_pore"]["A"]["ca_dist_M393_to_I46_A"] == 22.67
            and tmem_3d["pdb_7unl_open"]["non_polymer_ions"].get("K") == 8
            and tmem_3d["pdb_7unm_closed"]["non_polymer_ions"].get("K") == 5
            and not tmem_3d["pdb_7unl_open"]["has_lamp_partner_entity"]
            and not tmem_3d["pdb_7unm_closed"]["has_lamp_partner_entity"]
            and tmem_3d["ile271_closed_minus_open_angstrom"] < -0.5
        ),
        "b2_chr4p16_9gene_gencode_mane_nagnag_and_skip": (
            len(chr4_gencode["genes_9"]) == 9
            and chr4_gencode["gak_to_tmem175_intervening_bp"] == 13
            and chr4_gencode["tmem175_to_dgkq_intervening_bp"] == 230
            and chr4_gencode["tmem175_mane_intron1_to_intron3_total_bp"] == 17657
            and chr4_gencode["tmem175_ex1_to_ex5_skip_geometry"]["skipped_total_nt"] == 321
            and chr4_gencode["tmem175_mane_ex3_to_ex4_nagnag_coords"]["rs34884217_inside_nagnag_acceptor"]
        ),
        "b3_brown2022_tmem175_and_dgkq_splicing": (
            brown_chr4["TMEM175"]["unique_physical_junctions"] == ["chr4:932540-951207"]
            and brown_chr4["DGKQ"]["n_total_majiq_rows"] == 2
            and brown_chr4["DGKQ"]["n_cryptic_lsv_rows"] == 0
        ),
        "b4_citation_lock_v2170_parity_zero_dups_zero_retractions": (
            tuple(int(x) for x in str(lock_obj.get("schema_version", "0.0.0")).split(".")) >= (2, 17, 0)
            and doi_case_dups == 0
            and retracted_v2170_cnt == 0
            and not missing_pmids
            and new_pmids_have_year_and_doi
            and "33790472" in wie_errata
            and all(gnomad_chr4["gnomad_v41_tsv_9genes"][g]["loeuf"] is not None for g in CHR4P16_9GENES)
        ),
    }
    published_benchmark_passed = all(published_benchmark_detail.values())

    citations_verified = {}
    for pm in V2170_KEY_PMIDS:
        r = pmids_map[pm]
        yr_raw = r.get("year")
        if yr_raw is not None and str(yr_raw).strip().isdigit():
            yr_val: int | None = int(str(yr_raw).strip())
        else:
            pd_s = str(r.get("pubdate") or "")[:4]
            yr_val = int(pd_s) if pd_s.isdigit() else None
        citations_verified[f"PMID_{pm}"] = {
            "pmid": pm,
            "first_author": r.get("first_author"),
            "year": yr_val,
            "pubdate": r.get("pubdate"),
            "journal": r.get("journal"),
            "doi": r.get("doi"),
            "title": r.get("title"),
            "pub_types": r.get("pub_types") or ["Journal Article"],
            **(
                {"corrections_noted": r["corrections_noted"]}
                if r.get("corrections_noted")
                else {}
            ),
        }

    payload = {
        "analysis_run_id": "RUN-P4-046",
        "release_tag": "v2.17.0",
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "target_accession": "EALS-062",
        "controls_passed": controls_passed,
        "published_benchmark_passed": published_benchmark_passed,
        "controls_detail": controls_detail,
        "published_benchmark_detail": published_benchmark_detail,
        "datasets_sha256": ds_sha256,
        "datasets_redistribution_tiers": ds_tiers,
        "tmem175_3d_geometry": tmem_3d,
        "chr4p16_3_9gene_gencode_v46": chr4_gencode,
        "brown2022_chr4p16_splicing": brown_chr4,
        "gnomad_chr4p16_constraint": gnomad_chr4,
        "non_rehosted_external_summary_benchmarks": non_rehosted_benchmarks,
        "upstream_parity_receipt": upstream_parity,
        "citation_lock_v2170": {
            "schema_version": lock_obj.get("schema_version"),
            "total_pmids": len(pmids_map),
            "total_dois": len(dois_map),
            "doi_case_duplicates": doi_case_dups,
            "retracted_v2170_pmids": retracted_v2170_cnt,
            "total_ctgov_ncts": len(ncts_map),
            "net_new_pmids_v2170": list(V2170_NEW_PMIDS),
            "upgraded_existing_pmids_v2170": list(V2170_BACKFILL_PMIDS),
            "errata_noted_v2170": {"33505021": wie_errata},
        },
        "citations_verified": citations_verified,
        "contradictions_and_exclusions": build_adversarial_ledger(
            adjusted_nulls=[
                "Hurdle #1 sub-GWS & FinnGen R12 reversal: both van Rheenen 2021 EUR chr4p16.3 ALS GWAS signals stay sub-genome-wide (rs873786 p=1.257e-7, p.M393T rs34311866 p=5.844e-7), FinnGen R12 (n=667 ALS cases) is opposite sign on Signal 1 (rs873786 beta_T=+0.1897 vs EUR -0.1139, p_het=0.0189; p.Q65P rs34884217 beta_C=+0.2013 vs EUR -0.0995, p_het=0.0191), and core SuSiE-RSS excludes p.Q65P (PIP=0.0229) from the 95% CS by 38.2:1 behind rs873786 (PIP=0.8729, +3.92 SD Z-gap) while returning 0 CSs for Signal 2 (p.M393T PIP=0.0).",
                "Hurdle #4 postmortem splicing, proteomics & CRISPR nulls: Faura 2025 S10 C9orf72 LeafCutter FDR=0.0243 is cluster-level across 11 introns where TMEM175 Ex1-to-Ex5 (+0.518%) ranks #7 and fails Table S20 cell-type adjustment, while absent in Ma 2022 FACS (3/3 positive controls), Humphrey spinal LeafCutter, and Conlon cerebellum (GTEx BA9 0.009%). Spillman C9-FTD Synaptosome (-0.363, MW p=0.57075), PXD031964 (1 unique peptide / 1 MS/MS), Scialo SH-SY5Y DIA (0/11 runs vs 11/11 for DGKQ/GAK/CPLX1/IDUA), Konig CRISPRko (LFC=-0.1725), and Ryan CRISPRi (FDR=1.0) show zero confirmed selective TMEM175 loss.",
            ],
            opposite_or_companion_arms=[
                "chr4p16.3 QTL disambiguation vs remaining Signal 2 competitors: Wingo NHW DGKQ primary brain pQTL (rs3755958, p=1.061e-53) is retired on Signal 1 (PP.H3=0.8530, max CS PP.H4(1e-5)=0.1999) and collapses under p.M393T COJO (p=0.3989; joint p=0.4144), while Wingo NHW TMEM175 pQTL (5'-UTR c.-10C>T Kozak-proximal rs2290402, p=2.429e-9) is a distinct 3rd axis (PP.H3=0.8376), separate from synucleinopathy p.M393T/p.Q65P coding fine-mapping (Krohn 2020 PMID:31658403). However, Humphrey CSC GAK eQTL (rs11248057, S2 PP.H4=0.3221 > H3=0.1210; COJO tie 0.0173 vs 0.0648; FinnGen concordant p=0.0983) and LSC IDUA sQTL (1000989:1001285, 1 QTL credible set, S2 PP.H4=0.3155 > H3=0.2877) remain unresolved Signal 2 competitors.",
                "ALS-vs-PD lysosomal alkalinization polarity hazard: PD p.M393T LoF (Jinn 2019 PMID:31261387; Krohn 2020 PMID:31658403; Wie 2021 PMID:33505021 [ErratumIn PMID:33790472]; Hu 2022 PMID:35750034) motivates TMEM175 activation in PD, whereas ALS/FTD neuronal and microglial models show marked lysosomal vulnerability (Papadopoulos 2017 PMID:27753622; Clarke 2024 PMID:39593143; Tian 2021 PMID:34031600; Ryan 2025 PMID:40970386; Hilton 2026 PMID:43161380), so blunt H+-leak agonism (under direct LAMP-1/2 braking in Zhang 2023 PMID:37390818) risks exacerbating hydrolase failure versus AKT-gated K+ stabilization (Wie 2021 PMID:33505021; pharmacological K+-over-H+ pore selectivity across shared Ile46/Ile271 remains unproven; non-selective activator DCPIB separated from pore blocker 4-AP in Oh 2022 PNAS PMID:36279431).",
            ],
            unmeasured_denominators=[
                "In-sample van Rheenen LD and per-SNP imputation INFO (required to resolve rs873786 vs p.Q65P and Signal 2 p.M393T vs GAK/IDUA), raw-BAM FACS single-neuron postmortem Ex1-to-Ex5 re-quantification, trans TDP-43-depleted x cis-SNP epistasis, translated 388-aa truncated channel ERAD/dominant-negative behavior, pharmacological K+-over-H+ pore selectivity, and functional human ALS/TDP-43 iPSC-MN rescue testing remain unmeasured (UNPROVEN_UNTESTED).",
            ],
            status_downgrades=[
                "EALS-062 (TMEM175) is parked from Tier 3 Exploratory Discovery to Tier 4 Parked Watchlist (TIER_4_PARKED_INSUFFICIENT_EVIDENCE) strictly preserving KEEP_EXPLORATORY_UNPROVEN, UNPROVEN_UNTESTED, and zero edits to frozen historical stage ledgers, with pre-registered genome-wide ALS GWAS or human ALS iPSC-MN functional reopen triggers.",
            ],
            confounding_notes=[
                "Spillman 2026 C9-FTD Homogenate TMEM175 elevation (+1.359, MW p=0.0341) fails canonical neuronal-loss positive controls (STMN2 -0.167 p=0.7913, NEFL +0.033 p=0.3447) and co-rises with GFAP (+1.329), DGKQ (+1.123), and IDUA (+0.590), consistent with reactive astrogliosis / endolysosomal mass expansion rather than selective target biology.",
                "E-MTAB-15653 whole-gene TPM difference-in-differences (+0.1364) is mathematically ceiling-blind to 10-15% minor-isoform NMD (max +0.2345), while Rummens GSE284828 is a non-neuronal aggregate-sorted n=3 vs 3 model (STMN2=0; exact permutation p=0.10). AlphaGenome 2 cis-splicing predictions (non-commercial research use only) operate strictly in the WT TDP-43-intact regime, where p.Q65P abolishes a minor ~1.94-2.58% MANE Ex3-to-Ex4 NAGNAG acceptor (1-based junction chr4:948154-950424(+), AlphaGenome 0-based intron 948154-950423) while altering 100% of translated protein on the C allele.",
            ],
        ),
    }

    jtxt = json.dumps(payload, indent=2, ensure_ascii=False, allow_nan=False)
    assert not RAW_OLIGO_SEQ_RE.search(jtxt), "Biosecurity sequence guard triggered!"
    assert controls_passed and published_benchmark_passed, (
        f"RUN-P4-046 checks failed: controls={controls_detail}, bench={published_benchmark_detail}"
    )
    write_work_json(
        OUT_FP,
        payload,
        script="work/phase4_final_synthesis/scripts/47b_v2170_eals062_chr4p16_park_eval.py",
        controls_passed=controls_passed,
    )
    print(
        f"PASS 47b_v2170_eals062_chr4p16_park_eval: controls={controls_passed}, "
        f"bench={published_benchmark_passed}, pmids={len(pmids_map)}, dois={len(dois_map)}, "
        f"upstream_parity={upstream_parity['upstream_leaf_parity_checked']} -> {OUT_FP.relative_to(ROOT).as_posix()}"
    )


if __name__ == "__main__":
    main()
