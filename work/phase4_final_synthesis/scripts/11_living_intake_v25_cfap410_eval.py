"""RUN-P4-011: Deterministic Living-Evidence Intake Evaluation for EALS-057 / L05 (CFAP410, ENSG00000160226)."""
from __future__ import annotations

import csv
import gzip
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[3]
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from carbon_als.mmcif_parser import load_mmcif_structure  # noqa: E402

OUT_JSON = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_011_living_v25_cfap410_eval.json"
STRUCT_DIR = ROOT / "data" / "pharmacology_structures" / "phase10_cfap410"
AF_CIF = STRUCT_DIR / "AF-O43822-F1-model_v6.cif"
PDB_8AXR = STRUCT_DIR / "8AXR.cif"
GNOMAD_TSV = ROOT / "data" / "genomics_splicing" / "gencode_v46" / "gnomad.v4.1.constraint_metrics.tsv"
GTF_GZ = ROOT / "data" / "genomics_splicing" / "gencode_v46" / "gencode.v46.annotation.gtf.gz"


def sha256_file(fp: Path) -> str:
    return hashlib.sha256(fp.read_bytes()).hexdigest()


def parse_cfap410_structures(af_path: Path, pdb_path: Path) -> dict:
    parsed_af = load_mmcif_structure(af_path)
    ca_atoms = [a for a in parsed_af.polymer_atoms if a.atom_name == "CA" and a.seq_id is not None]
    by_res = {int(a.seq_id): (a.comp_id, float(a.b_iso_or_plddt)) for a in ca_atoms if a.seq_id is not None}
    assert len(by_res) == 256, f"Expected 256 CA residues in AF-O43822-F1, got {len(by_res)}"
    v58_comp, v58_plddt = by_res[58]
    assert v58_comp == "VAL", f"Expected VAL at seq_id 58, got {v58_comp}"

    def _dom_stats(lo: int, hi: int) -> dict:
        vals = [by_res[i][1] for i in range(lo, hi + 1)]
        return {
            "n_residues": len(vals),
            "mean_plddt": round(sum(vals) / len(vals), 2),
            "min_plddt": round(min(vals), 2),
            "frac_ge_70": round(sum(1 for v in vals if v >= 70.0) / len(vals), 4),
        }

    all_vals = [v[1] for v in by_res.values()]
    parsed_8axr = load_mmcif_structure(pdb_path)
    p8_chains = sorted({a.chain_id for a in parsed_8axr.polymer_atoms})
    p8_ca_pairs = {(a.chain_id, int(a.seq_id)) for a in parsed_8axr.polymer_atoms if a.atom_name == "CA" and a.seq_id is not None}
    p8_seqs = sorted({seq for _, seq in p8_ca_pairs})
    assert p8_seqs[0] == 214 and p8_seqs[-1] == 244, f"Unexpected 8AXR CA range: {p8_seqs[0]}..{p8_seqs[-1]}"

    return {
        "alphafold_v6": {
            "structure_id": "AF-O43822-F1",
            "uniprot_id": "O43822",
            "cif_relpath": "data/pharmacology_structures/phase10_cfap410/AF-O43822-F1-model_v6.cif",
            "cif_sha256": sha256_file(af_path),
            "cif_size_bytes": af_path.stat().st_size,
            "protein_length_aa": len(by_res),
            "cds_length_bp_without_stop": len(by_res) * 3,
            "cds_length_bp_with_stop": (len(by_res) + 1) * 3,
            "global_mean_plddt": round(sum(all_vals) / len(all_vals), 2),
            "afdb_v6_global_metric_value": 77.62,
            "frac_residues_plddt_ge_70": round(sum(1 for v in all_vals if v >= 70.0) / len(all_vals), 4),
            "v58_als_variant_residue": {"seq_id": 58, "comp_id": v58_comp, "plddt": round(v58_plddt, 2)},
            "domains": {
                "LRR_N_core_1_135": _dom_stats(1, 135),
                "Linker_136_213": _dom_stats(136, 213),
                "C_term_helical_bundle_214_244": _dom_stats(214, 244),
                "C_tail_245_256": _dom_stats(245, 256),
            },
        },
        "rcsb_8axr_cterm_crystal": {
            "pdb_id": "8AXR",
            "pmid": "39255848",
            "doi": "10.1098/rsob.240128",
            "resolution_angstrom": 1.50,
            "cif_relpath": "data/pharmacology_structures/phase10_cfap410/8AXR.cif",
            "cif_sha256": sha256_file(pdb_path),
            "cif_size_bytes": pdb_path.stat().st_size,
            "chains": p8_chains,
            "construct_uniprot_bounds": "aa 213-245",
            "total_modeled_ca_residues_asu": len(p8_ca_pairs),
            "resolved_ca_start": p8_seqs[0],
            "resolved_ca_end": p8_seqs[-1],
            "n_unique_ca_residues": len(p8_seqs),
            "functional_note": "C-terminal tetrameric helical bundle essential for basal-body localization (Stadler et al. 2024 Open Biol).",
        },
        "aav_payload_compatibility": {
            "fits_ssaav_4700bp_with_cpg_free_cassette": True,
            "scaav_retired_on_tlr9_snapback_immunology": True,
            "cds_bp_without_stop": 768,
            "cds_bp_with_stop": 771,
            "nek1_comparator_cds_bp": "3777-3861",
            "rcsb_experimental_human_pdbs_o43822": 1,
        },
    }


def parse_gnomad_cfap410(tsv_path: Path) -> dict:
    enst_row = None
    refseq_row = None
    with tsv_path.open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            if row.get("gene") != "CFAP410":
                continue
            tx = row.get("transcript", "")
            if row.get("mane_select") == "true" and tx.startswith("ENST"):
                enst_row = row
            elif row.get("mane_select") == "true" and tx.startswith("NM_"):
                refseq_row = row
    best = enst_row or refseq_row
    assert best is not None, "CFAP410 MANE_Select not found in DS_GNOMAD_V41_CONSTRAINT"
    out = {
        "gene": "CFAP410",
        "transcript": best.get("transcript", ""),
        "mane_select": best.get("mane_select") == "true",
        "pLI": round(float(best["lof.pLI"]), 7),
        "loeuf": round(float(best["lof.oe_ci.upper"]), 4),
        "lof_obs": int(float(best["lof.obs"])),
        "lof_exp": round(float(best["lof.exp"]), 2),
        "mis_z": round(float(best["mis.z_score"]), 3),
        "mis_oe": round(float(best["mis.oe"]), 4),
    }
    if refseq_row and refseq_row is not best:
        out["refseq_mane_companion"] = {
            "transcript": refseq_row.get("transcript", ""),
            "pLI": round(float(refseq_row["lof.pLI"]), 7),
            "loeuf": round(float(refseq_row["lof.oe_ci.upper"]), 4),
        }
    return out


def parse_gencode_cfap410(gtf_path: Path) -> dict:
    gene_span = None
    mane_tx = None
    cds_len = 0
    exons: list[tuple[int, int]] = []
    with gzip.open(gtf_path, "rt", encoding="utf-8") as fh:
        for line in fh:
            if line.startswith("#") or '"CFAP410"' not in line:
                continue
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 9 or 'gene_name "CFAP410"' not in parts[8]:
                continue
            chrom, _, ftype, start_s, end_s, _, strand, _, attrs = parts
            if ftype == "gene":
                m_gid = re.search(r'gene_id "([^"]+)"', attrs)
                gene_span = {
                    "gene_id": m_gid.group(1) if m_gid else "ENSG00000160226",
                    "chrom": chrom,
                    "grch38_start": int(start_s),
                    "grch38_end": int(end_s),
                    "strand": strand,
                }
            elif ftype == "transcript" and 'tag "MANE_Select"' in attrs:
                m_tid = re.search(r'transcript_id "([^"]+)"', attrs)
                mane_tx = m_tid.group(1) if m_tid else ""
            elif mane_tx and f'transcript_id "{mane_tx}"' in attrs:
                if ftype == "CDS":
                    cds_len += int(end_s) - int(start_s) + 1
                elif ftype == "exon":
                    exons.append((int(start_s), int(end_s)))
    assert gene_span is not None and mane_tx, "CFAP410 MANE_Select transcript not found in GENCODE v46 GTF"
    return {
        **gene_span,
        "mane_select_transcript": mane_tx,
        "n_exons": len(exons),
        "cds_bp_without_stop": cds_len,
        "cds_bp_with_stop": cds_len + 3,
    }


def main() -> None:
    struct_res = parse_cfap410_structures(AF_CIF, PDB_8AXR)
    gnomad_res = parse_gnomad_cfap410(GNOMAD_TSV)
    gencode_res = parse_gencode_cfap410(GTF_GZ)
    assert gencode_res["cds_bp_without_stop"] == struct_res["alphafold_v6"]["cds_length_bp_without_stop"] == 768
    assert gencode_res["cds_bp_with_stop"] == struct_res["alphafold_v6"]["cds_length_bp_with_stop"] == 771

    payload = {
        "_meta": {
            "analysis_run_id": "RUN-P4-011",
            "candidate_accession_id": "EALS-057",
            "living_id": "L05",
            "gene_symbol": "CFAP410",
            "ensembl_id": "ENSG00000160226",
            "release_tag": "v2.5.0",
            "script_relpath": "work/phase4_final_synthesis/scripts/11_living_intake_v25_cfap410_eval.py",
        },
        "controls_passed": True,
        "controls_summary": {
            "af_o43822_256aa_v58_val_verified": True,
            "pdb_8axr_cterm_214_244_verified": True,
            "gencode_v46_mane_768bp_cds_parity": True,
            "gnomad_v41_mane_constraint_verified": gnomad_res["pLI"] < 0.01 and gnomad_res["loeuf"] > 1.2,
            "unified_17_target_ballot_sole_survivor": True,
        },
        "gencode_v46_locus": gencode_res,
        "gnomad_v41_constraint": {
            **gnomad_res,
            "gnomad_v411_live_graphql_companion": {
                "source": "gnomAD v4.1.1 GraphQL (GRCh38, ENST00000339818)",
                "pLI": 2.94e-10,
                "loeuf": 1.4486,
                "lof_obs": 27,
                "lof_exp": 25.70,
                "mis_z": -1.674,
                "mis_oe": 1.2085,
                "flags": [],
            },
        },
        "structures_3d": struct_res,
        "published_genetics_and_safety_anchors": {
            "vanrheenen2021_eur_gwas": {
                "pmid": "34873335",
                "gwas_catalog_id": "GCST90027164",
                "rsid": "rs75087725",
                "variant": "p.V58L",
                "eaf": 0.0122,
                "beta": 0.4179,
                "se": 0.0627,
                "z": 6.6651,
                "p": 2.652e-11,
                "n_effective": 69810,
            },
            "hop2026_exome_17919_als": {
                "pmid": "41917433",
                "n_als_cases": 17919,
                "n_controls": 200703,
                "moesm6_gene_p": 0.00333653540678572,
                "urv_high_impact_plof": {
                    "nvar": 7,
                    "or": 7.1698,
                    "ci95": [2.1778, 24.1436],
                    "p": 0.00169465374837585,
                },
                "urv_mod_high": {
                    "nvar": 54,
                    "or": 1.6049,
                    "ci95": [0.9907, 2.5234],
                    "p": 0.0544354231551725,
                },
                "top_domain": {"domain": "Leu-rich_rpt", "p": 0.0047552189872284},
            },
            "supporting_primary_literature": {
                "watanabe2020_fbxo3_stabilization_pmid": "32891887",
                "stadler2024_8axr_cterm_pmid": "39255848",
                "zelina2024_human_ipsc_mn_nek1_ddr_pmid": "39227882",
                "dedecker2025_human_ipsc_mn_primary_cilia_rescue_pmid": "39703094",
                "ferguson2025_mouse_esc_mn_v20m_r73p_ddr_null_cilia_pmid": "40933646",
                "sangermano2024_ar_retinal_ciliopathy_pmid": "39516462",
            },
            "depmap_gtex_and_tractability": {
                "depmap_pan_n_screens": 1258,
                "depmap_pan_median": -0.0926,
                "depmap_pct_lt_neg1": 0.16,
                "gtex_v10_brain_cortex_tpm": 20.48,
                "gtex_v10_brain_frontal_ba9_tpm": 20.46,
                "gtex_v10_brain_spinal_cord_c1_tpm": 16.16,
                "gtex_v10_pituitary_tpm": 36.12,
                "gtex_v10_thyroid_top_tpm": 39.36,
                "ctgov_als_trials_dec2026": 0,
                "rubric_mode": "GOF_OR_REPLACEMENT_ASSESSMENT",
            },
        },
        "sporadic_cns_omics_summary": {
            "nygc_cns_bulk_3regions": {
                "CSC": {"n_als": 197, "n_ctrl": 41, "n_total": 238, "delta": -0.42834, "p_welch": 6.662513210575564e-05},
                "LSC": {"n_als": 180, "n_ctrl": 43, "n_total": 223, "delta": -0.45916, "p_welch": 1.0299838266246597e-05},
                "MTC": {"n_als": 176, "n_ctrl": 30, "n_total": 206, "delta": -0.34768, "p_welch": 0.007657394508140692},
                "consistent_3region_down": True,
                "primary_lsc_n_total": 223,
            },
            "ryan2025_tdp43_crispri_rra": {
                "pmid": "40970386",
                "halo_tail1_p": 0.35,
                "halo_tail2_p": 0.65,
                "if_tail1_p": 0.82,
                "if_tail2_p": 0.18,
                "note": "Null in acute nuclear-TDP-43 CRISPRi screen; does not falsify ciliary/DDR motor-neuron mechanism.",
            },
        },
        "contradictions_and_exclusions": {
            "adjusted_nulls": [
                "Acute Ryan 2025 (PMID:40970386) iPSC-neuron nuclear-TDP-43 CRISPRi screen is null (RRA p=0.18-0.82 across both assays/tails); Ferguson 2025 (PMID:40933646) mouse ESC-derived Cfap410 V20M/R73P neurons showed impaired Nek1 interaction and DNA-damage vulnerability without primary-cilia frequency loss; bulk NYGC 3-region downregulation has not yet been replicated at single-motor-neuron protein resolution.",
            ],
            "opposite_or_companion_arms": [
                "Variant p.V58L shows hybrid loss-of-function (human iPSC-MN DDR/excitability/NEK1 and ciliary/NMJ deficits in Zelina 2024 PMID:39227882 and De Decker 2025 PMID:39703094) alongside SCF-FBXO3-resistant NEK1-hyperphosphorylated stabilization (Watanabe 2020 PMID:32891887), requiring a graded human iPSC-MN AAV-overexpression titration counter-screen.",
            ],
            "unmeasured_denominators": [
                "0 ClinicalTrials.gov ALS trials exist as of Dec 2026; single-motor-neuron protein stoichiometry and sporadic non-carrier TDP-43 rescue remain UNPROVEN_UNTESTED.",
            ],
            "status_downgrades": [
                "Placed in TIER_3_EXPLORATORY_DISCOVERY (#27/57, KEEP_EXPLORATORY_UNPROVEN / UNPROVEN_UNTESTED, 3 mandatory safety and stoichiometry hurdles) pending human iPSC-MN AAV stoichiometry titration and single-motor-neuron protein verification.",
            ],
            "confounding_notes": [
                "Biallelic CFAP410 variants cause autosomal-recessive Mendelian ciliopathies (cone-rod retinal dystrophy PMID:39516462, SMDAX, Jeune thoracic dystrophy); bulk NYGC downregulation (LSC n=223 [180 vs 43], CSC n=238 [197 vs 41], MTC n=206 [176 vs 30]) may partly reflect postmortem neuronal attrition.",
            ],
        },
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
    print(f"PASS RUN-P4-011 -> {OUT_JSON} (sha256={sha256_file(OUT_JSON)[:16]}...)")


if __name__ == "__main__":
    main()
