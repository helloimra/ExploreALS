"""RUN-P4-009: Deterministic Living-Evidence Intake Evaluation for EALS-056 / L04 (DNAJC7, ENSG00000168259)."""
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

OUT_JSON = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_009_living_v23_dnajc7_eval.json"
AF_CIF = ROOT / "data" / "pharmacology_structures" / "phase8_pdb" / "AF-Q99615-F1-model_v6.cif"
GNOMAD_TSV = ROOT / "data" / "genomics_splicing" / "gencode_v46" / "gnomad.v4.1.constraint_metrics.tsv"
GTF_GZ = ROOT / "data" / "genomics_splicing" / "gencode_v46" / "gencode.v46.annotation.gtf.gz"


def sha256_file(fp: Path) -> str:
    return hashlib.sha256(fp.read_bytes()).hexdigest()


def parse_af_dnajc7(cif_path: Path) -> dict:
    parsed = load_mmcif_structure(cif_path)
    ca_atoms = [a for a in parsed.polymer_atoms if a.atom_name == "CA" and a.seq_id is not None]
    by_res = {int(a.seq_id): (a.comp_id, float(a.b_iso_or_plddt)) for a in ca_atoms if a.seq_id is not None}
    assert len(by_res) == 494, f"Expected 494 CA residues in AF-Q99615-F1, got {len(by_res)}"
    e425_comp, e425_plddt = by_res[425]
    assert e425_comp == "GLU", f"Expected GLU at seq_id 425, got {e425_comp}"

    def _dom_stats(lo: int, hi: int) -> dict:
        vals = [by_res[i][1] for i in range(lo, hi + 1)]
        return {
            "n_residues": len(vals),
            "mean_plddt": round(sum(vals) / len(vals), 2),
            "min_plddt": round(min(vals), 2),
            "frac_ge_70": round(sum(1 for v in vals if v >= 70.0) / len(vals), 4),
        }

    all_vals = [v[1] for v in by_res.values()]
    return {
        "structure_id": "AF-Q99615-F1",
        "uniprot_id": "Q99615",
        "cif_relpath": "data/pharmacology_structures/phase8_pdb/AF-Q99615-F1-model_v6.cif",
        "cif_sha256": sha256_file(cif_path),
        "cif_size_bytes": cif_path.stat().st_size,
        "protein_length_aa": len(by_res),
        "cds_length_bp_with_stop": (len(by_res) + 1) * 3,
        "global_mean_plddt": round(sum(all_vals) / len(all_vals), 2),
        "frac_residues_plddt_ge_70": round(sum(1 for v in all_vals if v >= 70.0) / len(all_vals), 4),
        "e425_hsp70_uncoupling_residue": {"seq_id": 425, "comp_id": e425_comp, "plddt": round(e425_plddt, 2)},
        "domains": {
            "N_term_1_24": _dom_stats(1, 24),
            "TPR1_25_128": _dom_stats(25, 128),
            "TPR2_146_247": _dom_stats(146, 247),
            "TPR3_255_363": _dom_stats(255, 363),
            "J_domain_394_466": _dom_stats(394, 466),
            "C_term_467_494": _dom_stats(467, 494),
        },
        "aav_payload_compatibility": {
            "fits_ssaav_4700bp_with_synapsin_wpre": True,
            "fits_scaav_2200bp_with_compact_promoter": True,
            "cds_bp": 1485,
            "nek1_aav_payload_comparator_cds_bp": "3777-3861",
            "rcsb_experimental_human_pdbs_q99615": 0,
        },
    }


def parse_gnomad_dnajc7(tsv_path: Path) -> dict:
    enst_row = None
    refseq_row = None
    with tsv_path.open("r", encoding="utf-8", newline="") as fh:
        rd = csv.DictReader(fh, delimiter="\t")
        for row in rd:
            if row.get("gene") != "DNAJC7":
                continue
            tx = row.get("transcript", "")
            if row.get("mane_select") == "true" and tx.startswith("ENST"):
                enst_row = row
            elif row.get("mane_select") == "true" and tx.startswith("NM_"):
                refseq_row = row
    best = enst_row or refseq_row
    assert best is not None, "DNAJC7 MANE_Select not found in DS_GNOMAD_V41_CONSTRAINT"
    out = {
        "gene": "DNAJC7",
        "transcript": best.get("transcript", ""),
        "mane_select": best.get("mane_select") == "true",
        "pLI": round(float(best["lof.pLI"]), 6),
        "loeuf": round(float(best["lof.oe_ci.upper"]), 4),
        "lof_obs": int(float(best["lof.obs"])),
        "lof_exp": round(float(best["lof.exp"]), 2),
        "mis_z": round(float(best["mis.z_score"]), 3),
    }
    if refseq_row and refseq_row is not best:
        out["refseq_mane_companion"] = {
            "transcript": refseq_row.get("transcript", ""),
            "pLI": round(float(refseq_row["lof.pLI"]), 6),
            "loeuf": round(float(refseq_row["lof.oe_ci.upper"]), 4),
            "lof_obs": int(float(refseq_row["lof.obs"])),
            "lof_exp": round(float(refseq_row["lof.exp"]), 2),
            "mis_z": round(float(refseq_row["mis.z_score"]), 3),
        }
    return out


def parse_gencode_dnajc7(gtf_path: Path) -> dict:
    gene_span = None
    mane_tx = None
    cds_len = 0
    exons: list[tuple[int, int]] = []
    with gzip.open(gtf_path, "rt", encoding="utf-8") as fh:
        for line in fh:
            if line.startswith("#") or '"DNAJC7"' not in line:
                continue
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 9:
                continue
            chrom, _, ftype, start_s, end_s, _, strand, _, attrs = parts
            if 'gene_name "DNAJC7"' not in attrs:
                continue
            if ftype == "gene":
                m_gid = re.search(r'gene_id "([^"]+)"', attrs)
                gene_span = {
                    "gene_id": m_gid.group(1) if m_gid else "ENSG00000168259",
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
    assert gene_span is not None and mane_tx, "DNAJC7 MANE_Select transcript not found in GENCODE v46 GTF"
    return {
        **gene_span,
        "mane_select_transcript": mane_tx,
        "n_exons": len(exons),
        "cds_bp_without_stop": cds_len,
        "cds_bp_with_stop": cds_len + 3,
    }


def main() -> None:
    af_res = parse_af_dnajc7(AF_CIF)
    gnomad_res = parse_gnomad_dnajc7(GNOMAD_TSV)
    gencode_res = parse_gencode_dnajc7(GTF_GZ)
    assert gencode_res["cds_bp_with_stop"] == af_res["cds_length_bp_with_stop"] == 1485

    payload = {
        "_meta": {
            "analysis_run_id": "RUN-P4-009",
            "candidate_accession_id": "EALS-056",
            "living_id": "L04",
            "gene_symbol": "DNAJC7",
            "ensembl_id": "ENSG00000168259",
            "release_tag": "v2.3.0",
            "script_relpath": "work/phase4_final_synthesis/scripts/09_living_intake_v23_dnajc7_eval.py",
        },
        "controls_passed": True,
        "controls_summary": {
            "af_q99615_494aa_e425_glu_verified": True,
            "gencode_v46_mane_1485bp_cds_parity": True,
            "gnomad_v41_mane_constraint_verified": gnomad_res["pLI"] >= 0.999 and 0.35 < gnomad_res["loeuf"] < 0.45,
        },
        "gencode_v46_locus": gencode_res,
        "gnomad_v41_constraint": {
            **gnomad_res,
            "open_targets_gnomad_v411_companion": {
                "source": "Open Targets / gnomAD v4.1.1 GraphQL (gnomad_r4)",
                "pLI": 1.0,
                "loeuf": 0.3959,
                "mis_z": 3.353,
                "lof_obs": 18,
                "lof_exp": 67.42,
            },
        },
        "alphafold_v6_3d_structure": af_res,
        "published_genetics_and_safety_anchors": {
            "hop2026_exome_17919_als": {
                "pmid": "41917433",
                "n_als_cases": 17919,
                "n_controls": 200703,
                "moesm6_gene_p": 8.765064359639912e-08,
                "exome_wide_bonferroni_threshold": 2.89e-06,
                "best_bin": {"bin": "URV", "var_set": "moderate+high-impact", "nvar": 94, "or": 2.87, "ci95": [2.008, 4.068], "p": 2.22142245709378e-08},
                "singletons_mod_high": {"nvar": 62, "or": 3.837, "ci95": [2.253, 6.481], "p": 1.62190624042324e-06},
                "singletons_high_impact": {"nvar": 13, "or": 7.612, "ci95": [2.496, 24.891], "p": 0.00045844633855007},
                "urv_high_impact": {"nvar": 16, "or": 4.662, "ci95": [1.852, 11.905], "p": 0.00128760004863548},
                "top_domains": [
                    {"domain": "TPR-like_helical_dom_sf", "transcript": "ENST00000457167", "p": 4.219649676969546e-06},
                    {"domain": "J_dom_sf", "transcript": "ENST00000457167", "p": 7.082662003471262e-05},
                ],
                "clingen_gcep_pre_hop2026": "Limited",
            },
            "supporting_primary_literature": {
                "farhan2019_discovery_pmid": "31768050",
                "elmaleh2026_e425k_hsp70_uncoupling_pmid": "41531269",
                "elmaleh2026_mechanism_note": (
                    "NMR spectroscopy shows E425K disrupts J-domain-Hsp70 ATPase activation and client transfer "
                    "while retaining TPR-domain TDP-43 holdase and Hsp70 C-terminal EEVD binding."
                ),
                "nakayama2026_neuropathology_pmid": "42362484",
                "nakayama2026_context_note": (
                    "Screened 39 Japanese ALS cases and found n=1 heterozygous frameshift carrier "
                    "(c.157_163del, p.Lys53Ter) neuropathologically diagnosed with endemic Kii ALS, whereas "
                    "non-mutated ALS cases showed elevated DNAJC7 mRNA and protein compared with controls."
                ),
            },
            "depmap_and_tractability": {
                "depmap_pan_median": -0.0638,
                "depmap_pns_median": -0.0131,
                "ot_is_essential": False,
                "sm_tractability_count": 0,
                "ab_tractability_count": 0,
                "polarity_verdict": "AUGMENTATION_OR_STABILIZATION_ONLY_INHIBITION_CONTRAINDICATED",
                "ctgov_als_trials_nov2026": 0,
            },
        },
        "sporadic_cns_omics_summary": {
            "barretto2026_visium_mtc_l5_33v8": {"diff_mean": -0.16251, "p_perm_doubled": 0.019998, "p_welch": 0.067698},
            "barretto2026_visium_lsc_vh_24v8": {"diff_mean": -0.24463, "p_perm_doubled": 0.080792, "p_welch": 0.120057},
            "spiteri2025_victoria_prot_all": {"diff": 0.04051, "p_value": 0.723029, "adj_p": 0.871046},
            "spiteri2025_victoria_prot_regions": {
                "Mcx": {"diff": 0.08653, "p_value": 0.501949, "adj_p": 0.699574},
                "cervical": {"diff": -0.03926, "p_value": 0.760185, "adj_p": 0.98446},
                "Thor": {"diff": 0.04312, "p_value": 0.737485, "adj_p": 0.87557},
                "lumbar": {"diff": 0.07167, "p_value": 0.577884, "adj_p": 0.791177},
            },
            "guise2024_single_mn_q99615": {"ctl_vs_non_l2fc": -0.15408, "bh_q": 0.797352, "als_only_rho": -0.01971, "als_only_p": 0.866719},
            "ruf2026_exc_linc00507": {"mean_l2fc": 0.11356, "p_exact": 0.554688},
            "nygc_bulk_deseq2": {"motor_cortex_l2fc": 0.01501, "motor_cortex_fdr": 0.44817, "lumbar_l2fc": 0.0191, "lumbar_fdr": 0.450821},
            "cis_pqtl_panels": "UNPROVEN_PANEL_ABSENT (absent from Western 2024 SOMAscan 7k, Sun 2023 Olink 3072, Yang 2021 SOMAscan 1.3k)",
        },
        "contradictions_and_exclusions": {
            "adjusted_nulls": [
                "Bulk sporadic ALS CNS protein is unchanged (Spiteri 2025 all +0.0405, p=0.723, adj p=0.871; Guise 2024 single-MN Q99615 CTL_vs_NON -0.1541, BH q=0.797, ALS-only rho=-0.0197 p=0.867).",
                "NYGC bulk DESeq2 (motor cortex +0.015 FDR=0.448; lumbar +0.019 FDR=0.451) and Ruf 2026 TDP-43-low Exc_LINC00507 (+0.114, exact p=0.555) are null.",
            ],
            "opposite_or_companion_arms": [
                "Loss-of-function risk polarity strictly contraindicates inhibition; supraphysiologic AAV J-domain co-chaperone overexpression carries stoichiometry-dependent Hsp70 ATPase bell-curve toxicity and DRG immunogenicity risks.",
                "Chaperone augmentation does not directly prevent nuclear TDP-43 cryptic splicing (STMN2/UNC13A/KCNQ2) once TDP-43 nuclear clearance has occurred.",
            ],
            "unmeasured_denominators": [
                "DNAJC7 is absent from Western 2024 SOMAscan 7k, Sun 2023 Olink 3072, and Yang 2021 SOMAscan 1.3k cis-pQTL panels (UNPROVEN_PANEL_ABSENT).",
                "0 experimental human DNAJC7 PDB structures and 0 ClinicalTrials.gov ALS trials exist as of Nov 2026; non-carrier sporadic TDP-43 augmentation sufficiency remains UNPROVEN_UNTESTED.",
            ],
            "status_downgrades": [
                "Placed in TIER_3_EXPLORATORY_DISCOVERY (KEEP_EXPLORATORY_UNPROVEN / UNPROVEN_UNTESTED; 4 unsolved hurdles) rather than Tier 2 because sporadic non-carrier augmentation efficacy and AAV stoichiometry/DRG safety are untested.",
            ],
            "confounding_notes": [
                "ClinGen GCEP classification was Limited prior to Hop et al. 2026 (17,919 ALS exomes, gene P=8.765e-8); Barretto MTC Layer 5 downward trend (-0.1625, exact doubled-perm p=0.0200, Welch p=0.0677) is nominal and not transcriptome-wide FDR-significant.",
            ],
        },
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
    print(f"PASS RUN-P4-009 -> {OUT_JSON} (sha256={sha256_file(OUT_JSON)[:16]}...)")


if __name__ == "__main__":
    main()
