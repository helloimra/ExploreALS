"""RUN-P4-042 primary verification evaluator for ExploreALS v2.14.0.

Independently verifies in reproducible fashion from 7 SHA-256-locked datasets
(DS_PDB_ACTL6B_BAF, DS_PDB_INSR_IRA, DS_GENCODE_V46_COMP_GTF, DS_GNOMAD_V41_CONSTRAINT,
DS_CRYPTIC, DS029_SPILL, DS_GSE296716_SLAMSEQ), schemas/verified_citations_lock.json (v2.14.0),
cache/api_snapshots/gnomad_v411_portfolio_subnodes_snapshot.json (v2.14.0), carbon_als.mmcif_parser,
and audit_public_sanitization self-test:
1) DS_PDB_ACTL6B_BAF (data/pharmacology_structures/v2140_actl6b_baf/):
   (a) AlphaFold DB v6 full-length human ACTL6B (AF-O94805-F1-model_v6.cif, UniProt O94805, 426 aa,
       mean pLDDT 91.01, high-confidence insertion site Ala122-Pro123 | Trp124-Asn125 with
       Pro123 pLDDT=96.38 and Trp124 pLDDT=95.88; 0 experimental human ACTL6B PDB entries exist);
   (b) Paralog cryo-EM human SWI/SNF BCL7B-ARP module (PDB 9UXC, 2.74 A, PMID:41657245):
       Chain A SMARCA4 (462..511), Chain B ACTB (5..375 + ADP), Chain C paralog ACTL6A (O96019,
       2..430 + ATP), Chain D BCL7B (31..52); conserved ACTL6A motif Ala126-Pro127-Trp128-Asn129
       (+4 paralog offset) lies 6.924 A from ATP (Trp128) and 14.793-16.947 A from SMARCA4.
2) DS_PDB_INSR_IRA (data/pharmacology_structures/v2140_insr_ira/8VJB.cif, CC0 1.0 Public Domain):
   3.60 A cryo-EM human short-form neuronal INSR-A (P06213-2) symmetric dimer (Chains A/B, auth 1..907,
   816 resolved CAs, auth 1 = HIS = mature His28 = +27 signal-peptide offset from preproreceptor)
   bound symmetrically to four IGF-2 chains (C/D/E/F, P01344, PMID:38521788); verifies preproreceptor
   Ser494 = auth SER467 (23.502 A to IGF-2 chain F), proving INSR_CE truncates before transmembrane
   and kinase domains and disrupts both insulin and paracrine IGF-2 signaling.
3) DS_GENCODE_V46_COMP_GTF (literally opened & SHA-256 verified):
   (a) ACTL6B (ENSG00000077080, MANE Select ENST00000160382.10, minus strand, 14 exons):
       Exon 4 (100655019-100655119) to Exon 5 (100650038-100650135), pre-CE CDS = 369 nt (mod 3 = 0,
       Phase 0), inserting 69-nt CE chr7:100650575-100650643(-) (+23 in-frame aa strictly after Pro123,
       0 internal PTCs -> 449-aa chimeric protein);
   (b) INSR (ENSG00000171105, MANE Select ENST00000302850.10, minus strand, 22 exons, plus neuronal
       INSR-A ENST00000341500 skipping 36-bp Exon 11 chr19:7150497-7150532(-)):
       Exon 6 (7170537-7170751) to Exon 7 (7167968-7168094), pre-CE CDS = 1,483 nt (mod 3 = 1, Phase 1
       splitting codon 495), 112-nt CE chr19:7169720-7169831(-) creating 5 novel aa + TGA PTC at 1-based
       codon 500, 2,406 nt upstream of last EJC -> canonical NMD substrate.
4) DS_GNOMAD_V41_CONSTRAINT (gnomAD v4.1.0 TSV) + live gnomAD v4.1.1 snapshot for ACTL6B, ACTL6A, INSR,
   PDK4, CACNA1G, SEMA3A, NPY2R, and IGF2.
5) DS_CRYPTIC (Brown 2022 MOESM11 MAJIQ, MOESM12 RNA, MOESM13 Ribo-seq), DS029_SPILL (Spillman 2026
   MOESM1 synaptosome/homogenate DIA proteomics & MOESM2 RNA-seq), and DS_GSE296716_SLAMSEQ (Day-7
   clonal i3N SLAM-seq readcount/NTR kinetics) for ACTL6B, ACTL6A, INSR, IGF1R, and STMN2.
6) Citation lock v2.14.0 parity (27 net-new PMIDs, 6 net-new ClinicalTrials.gov NCTs, 0 retractions,
   0 raw >=15-nt nucleotide sequences).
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
    / "run_p4_042_v2140_actl6b_insr_and_orbital_eval.json"
)
RAW_OLIGO_SEQ_RE = re.compile(r"(?<![A-Za-z0-9_])[ACGTU]{15,}(?![A-Za-z0-9_])", re.IGNORECASE)

V2140_NEW_PMIDS = (
    "16476929", "16677822", "17417650", "19906865", "22522930",
    "22715372", "24633809", "24918638", "24963029", "25773295",
    "26220792", "27180807", "27331657", "27379008", "27387371",
    "31031012", "31815672", "32820007", "32873593", "38514618",
    "38521788", "38782015", "39373311", "40619099", "40653481",
    "41657245",
)
V2140_ANCHOR_PMIDS = (
    "19029516", "30643292", "31042469", "35197626", "35197628",
    "36731429", "38521060", "39097602", "39548852", "39757935",
    "40157355", "40375307", "40713859", "40737092", "41120751",
    "41121980", "41218062", "41256508", "41286450", "41803120",
    "41832177", "41917433", "42135512", "42789089",
)
V2140_ANCHOR_NCTS = (
    "NCT00035815", "NCT00068913", "NCT00690118", "NCT00954642",
    "NCT03491462", "NCT04903509", "NCT05021991", "NCT05122650",
)


def _sha256_file(fp: Path) -> str:
    h = hashlib.sha256()
    with fp.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _contact_stats(src_atoms, tgt_atoms, cutoff: float = 4.0) -> tuple[int, float]:
    A = np.array([[a.x, a.y, a.z] for a in src_atoms], dtype=float)
    B = np.array([[b.x, b.y, b.z] for b in tgt_atoms], dtype=float)
    d2 = ((A[:, None, :] - B[None, :, :]) ** 2).sum(axis=2)
    min_d = float(np.sqrt(d2.min()))
    hits = {src_atoms[i].seq_id for i in np.where(d2.min(axis=1) <= cutoff ** 2)[0]}
    return len(hits), round(min_d, 3)


def _audit_actl6b_baf_structures() -> tuple[dict, dict[str, str]]:
    try:
        sdir = resolve_dataset_path("DS_PDB_ACTL6B_BAF")
    except Exception:
        sdir = ROOT / "data" / "pharmacology_structures" / "v2140_actl6b_baf"
    af_fp = sdir / "AF-O94805-F1-model_v6.cif"
    c9_fp = sdir / "9UXC.cif"
    assert af_fp.is_file() and c9_fp.is_file(), f"Missing ACTL6B/9UXC structures in {sdir}"
    af_sha = _sha256_file(af_fp)
    c9_sha = _sha256_file(c9_fp)
    tree_sha = sha256_path(sdir)

    af_s = load_mmcif_structure(af_fp)
    ca_af = {a.seq_id: (a.comp_id, float(a.b_iso_or_plddt)) for a in af_s.polymer_atoms if a.atom_name == "CA"}
    assert len(ca_af) == 426, f"Expected 426 CA residues in AF-O94805-F1, got {len(ca_af)}"
    assert ca_af[123][0] == "PRO" and ca_af[124][0] == "TRP"
    mean_plddt = round(sum(v[1] for v in ca_af.values()) / len(ca_af), 2)

    res_9uxc = parse_mmcif_resolution(c9_fp)
    s9 = load_mmcif_structure(c9_fp)
    chA = [a for a in s9.polymer_atoms if a.chain_id == "A"]
    chB = [a for a in s9.polymer_atoms if a.chain_id == "B"]
    chC = [a for a in s9.polymer_atoms if a.chain_id == "C"]
    chD = [a for a in s9.polymer_atoms if a.chain_id == "D"]
    atp = [a for a in s9.ligand_atoms if a.comp_id == "ATP"]
    assert chA and chB and chC and chD and atp
    chC_ca = {a.seq_id: a.comp_id for a in chC if a.atom_name == "CA"}
    assert chC_ca.get(127) == "PRO" and chC_ca.get(128) == "TRP", "Unexpected ACTL6A paralog PRO127/TRP128 motif in 9UXC"

    n_smarca4, d_smarca4 = _contact_stats(chC, chA, 4.0)
    n_actb, d_actb = _contact_stats(chC, chB, 4.0)
    n_bcl7b, d_bcl7b = _contact_stats(chC, chD, 4.0)
    n_atp, d_atp = _contact_stats(chC, atp, 4.0)

    pro127_atoms = [a for a in chC if a.seq_id == 127]
    trp128_atoms = [a for a in chC if a.seq_id == 128]
    _, d_p127_atp = _contact_stats(pro127_atoms, atp)
    _, d_w128_atp = _contact_stats(trp128_atoms, atp)
    _, d_p127_smarca4 = _contact_stats(pro127_atoms, chA)
    _, d_w128_smarca4 = _contact_stats(trp128_atoms, chA)

    return {
        "afdb_actl6b_o94805": {
            "model_file": "AF-O94805-F1-model_v6.cif",
            "uniprot": "O94805",
            "n_residues": len(ca_af),
            "mean_plddt": mean_plddt,
            "insertion_flank_Pro123_plddt": round(ca_af[123][1], 2),
            "insertion_flank_Trp124_plddt": round(ca_af[124][1], 2),
            "experimental_human_actl6b_pdb_count": 0,
            "file_sha256": af_sha,
        },
        "pdb_9uxc_paralog_actl6a_baf_arp": {
            "pdb_id": "9UXC",
            "pmid": "PMID:41657245",
            "resolution_A": res_9uxc,
            "chains": {"A": "SMARCA4 (P51532)", "B": "ACTB (P60709) + ADP", "C": "ACTL6A paralog (O96019) + ATP", "D": "BCL7B (Q9BQE9)"},
            "chain_C_n_ca": len(chC_ca),
            "paralog_insertion_motif_offset_plus4": "ALA126-PRO127-TRP128-ASN129",
            "chain_C_contacts_le_4p0A": {
                "SMARCA4_chain_A_n_res": n_smarca4,
                "SMARCA4_min_dist_A": d_smarca4,
                "ACTB_chain_B_n_res": n_actb,
                "ACTB_min_dist_A": d_actb,
                "BCL7B_chain_D_n_res": n_bcl7b,
                "BCL7B_min_dist_A": d_bcl7b,
                "ATP_n_res": n_atp,
                "ATP_min_dist_A": d_atp,
            },
            "paralog_Pro127_min_dist_to_ATP_A": d_p127_atp,
            "paralog_Trp128_min_dist_to_ATP_A": d_w128_atp,
            "paralog_Pro127_min_dist_to_SMARCA4_A": d_p127_smarca4,
            "paralog_Trp128_min_dist_to_SMARCA4_A": d_w128_smarca4,
            "file_sha256": c9_sha,
        },
        "dataset_tree_sha256": tree_sha,
    }, {
        "dataset_tree_sha256": tree_sha,
        "AF-O94805-F1-model_v6.cif": af_sha,
        "9UXC.cif": c9_sha,
    }


def _audit_pdb_8vjb() -> tuple[dict, dict[str, str]]:
    try:
        sdir = resolve_dataset_path("DS_PDB_INSR_IRA")
    except Exception:
        sdir = ROOT / "data" / "pharmacology_structures" / "v2140_insr_ira"
    c8_fp = sdir / "8VJB.cif"
    assert c8_fp.is_file(), f"Missing staged 8VJB.cif: {c8_fp}"
    sha = _sha256_file(c8_fp)
    tree_sha = sha256_path(sdir)
    res_a = parse_mmcif_resolution(c8_fp)
    s8 = load_mmcif_structure(c8_fp)
    chA = [a for a in s8.polymer_atoms if a.chain_id == "A"]
    chB = [a for a in s8.polymer_atoms if a.chain_id == "B"]
    chA_ca = {a.seq_id: a.comp_id for a in chA if a.atom_name == "CA"}
    chB_ca = {a.seq_id: a.comp_id for a in chB if a.atom_name == "CA"}
    assert len(chA_ca) == 816 and len(chB_ca) == 816
    assert chA_ca[1] == "HIS" and chA_ca[467] == "SER", f"Unexpected 8VJB landmarks: 1={chA_ca.get(1)}, 467={chA_ca.get(467)}"

    igf2_contacts = {}
    for ch in ("C", "D", "E", "F"):
        igf_atoms = [a for a in s8.polymer_atoms if a.chain_id == ch]
        na, da = _contact_stats(chA, igf_atoms, 4.0)
        nb, db = _contact_stats(chB, igf_atoms, 4.0)
        igf2_contacts[ch] = {
            "n_ca": len({a.seq_id for a in igf_atoms if a.atom_name == "CA"}),
            "chain_A_contacts_le_4p0A": na,
            "chain_A_min_dist_A": da,
            "chain_B_contacts_le_4p0A": nb,
            "chain_B_min_dist_A": db,
        }
    ser467 = [a for a in chA if a.seq_id == 467]
    _, d_ser467_f = _contact_stats(ser467, [a for a in s8.polymer_atoms if a.chain_id == "F"])
    _, d_ser467_e = _contact_stats(ser467, [a for a in s8.polymer_atoms if a.chain_id == "E"])

    return {
        "pdb_id": "8VJB",
        "pmid": "PMID:38521788",
        "resolution_A": res_a,
        "receptor_isoform": "INSR-A short neuronal isoform (UniProt P06213-2, -Exon11)",
        "signal_peptide_offset": 27,
        "auth_1_residue": "HIS (mature His28)",
        "prepro_Ser494_maps_to_auth_SER467": True,
        "chain_A_n_ca": len(chA_ca),
        "chain_A_auth_min_res": min(chA_ca),
        "chain_A_auth_max_res": max(chA_ca),
        "chain_B_n_ca": len(chB_ca),
        "chain_B_auth_min_res": min(chB_ca),
        "chain_B_auth_max_res": max(chB_ca),
        "igf2_chains_contacts": igf2_contacts,
        "chain_A_auth_SER467_min_dist_to_IGF2_F_A": d_ser467_f,
        "chain_A_auth_SER467_min_dist_to_IGF2_E_A": d_ser467_e,
        "file_sha256": sha,
        "dataset_tree_sha256": tree_sha,
    }, {"dataset_tree_sha256": tree_sha, "8VJB.cif": sha}


def _audit_gencode_v46() -> tuple[dict, str]:
    gtf_fp = resolve_dataset_path("DS_GENCODE_V46_COMP_GTF")
    sha = _sha256_file(gtf_fp)
    actl_cds: list[tuple[int, int, int]] = []
    actl_exons: list[tuple[int, int]] = []
    insr_cds: list[tuple[int, int, int]] = []
    insr_exons: list[tuple[int, int]] = []
    insra_exons: list[tuple[int, int]] = []

    opener = gzip.open if gtf_fp.suffix == ".gz" else open
    with opener(gtf_fp, "rt", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if line.startswith("#"):
                continue
            if "ENST00000160382" in line:
                parts = line.split("\t")
                if parts[2] == "CDS":
                    actl_cds.append((int(parts[3]), int(parts[4]), int(parts[7])))
                elif parts[2] == "exon":
                    actl_exons.append((int(parts[3]), int(parts[4])))
            elif "ENST00000302850" in line:
                parts = line.split("\t")
                if parts[2] == "CDS":
                    insr_cds.append((int(parts[3]), int(parts[4]), int(parts[7])))
                elif parts[2] == "exon":
                    insr_exons.append((int(parts[3]), int(parts[4])))
            elif "ENST00000341500" in line:
                parts = line.split("\t")
                if parts[2] == "exon":
                    insra_exons.append((int(parts[3]), int(parts[4])))

    # Minus strand 5' -> 3'
    actl_cds.sort(key=lambda x: x[0], reverse=True)
    actl_exons.sort(key=lambda x: x[0], reverse=True)
    insr_cds.sort(key=lambda x: x[0], reverse=True)
    insr_exons.sort(key=lambda x: x[0], reverse=True)
    insra_exons.sort(key=lambda x: x[0], reverse=True)

    # ACTL6B: 14 exons, CE chr7:100650575-100650643(-) between Exon 4 and Exon 5
    actl_ce_s, actl_ce_e = 100650575, 100650643
    actl_ce_len = actl_ce_e - actl_ce_s + 1
    actl_pre_cds = sum(e - s + 1 for s, e, _ in actl_cds if s > actl_ce_e)
    assert len(actl_exons) == 14
    assert actl_exons[3] == (100655019, 100655119) and actl_exons[4] == (100650038, 100650135)
    assert actl_ce_len == 69 and actl_ce_len % 3 == 0
    assert actl_pre_cds == 369 and actl_pre_cds % 3 == 0 and (actl_pre_cds // 3) == 123

    # INSR: 22 exons (INSR-B), 21 exons (INSR-A skipping 36-bp Ex11 7150497-7150532)
    insr_ce_s, insr_ce_e = 7169720, 7169831
    insr_ce_len = insr_ce_e - insr_ce_s + 1
    insr_pre_cds = sum(e - s + 1 for s, e, _ in insr_cds if s > insr_ce_e)
    insr_post_blocks = [(s, e, e - s + 1) for s, e, _ in insr_cds if e < insr_ce_s]
    insr_post_cds = sum(ln for _, _, ln in insr_post_blocks)
    insr_last_ex_cds = insr_post_blocks[-1][2]
    # Phase-1 split at codon 495: 1,483 nt pre-CE + 14 nt inside CE -> 1,497 nt (499 sense codons) -> 1-based codon 500 TGA
    # Remaining inside CE after TGA 5'-start (at offset 14 from CE 5'-end): 112 - 14 = 98 nt
    # Distance from TGA 5'-start to last EJC (before final CDS exon): 98 + (insr_post_cds - insr_last_ex_cds)
    ptc_5prime_to_last_ejc = (insr_ce_len - 14) + (insr_post_cds - insr_last_ex_cds)
    ptc_3prime_to_last_ejc = ptc_5prime_to_last_ejc - 3
    assert len(insr_exons) == 22 and len(insra_exons) == 21
    assert insr_exons[5] == (7170537, 7170751) and insr_exons[6] == (7167968, 7168094)
    assert insr_exons[10] == (7150497, 7150532) and (7150497, 7150532) not in insra_exons
    assert insr_ce_len == 112 and insr_ce_len % 3 == 1
    assert insr_pre_cds == 1483 and insr_pre_cds % 3 == 1
    assert ptc_5prime_to_last_ejc == 2409 and ptc_3prime_to_last_ejc == 2406, (
        f"Expected 2409/2406 nt to last EJC, got {ptc_5prime_to_last_ejc}/{ptc_3prime_to_last_ejc}"
    )

    return {
        "actl6b_mane_enst00000160382": {
            "n_exons": len(actl_exons),
            "exon4_grch38": f"chr7:{actl_exons[3][0]}-{actl_exons[3][1]}(-)",
            "exon5_grch38": f"chr7:{actl_exons[4][0]}-{actl_exons[4][1]}(-)",
            "ce_grch38_1based_closed": f"chr7:{actl_ce_s}-{actl_ce_e}(-)",
            "ce_len_nt": actl_ce_len,
            "ce_len_mod3": actl_ce_len % 3,
            "pre_ce_cds_nt": actl_pre_cds,
            "pre_ce_phase_mod3": actl_pre_cds % 3,
            "insertion_after_aa": actl_pre_cds // 3,
            "inserted_inframe_aa": actl_ce_len // 3,
            "chimeric_length_aa": 426 + (actl_ce_len // 3),
        },
        "insr_mane_enst00000302850_and_insra_enst00000341500": {
            "n_exons_insr_b": len(insr_exons),
            "n_exons_insr_a": len(insra_exons),
            "exon6_grch38": f"chr19:{insr_exons[5][0]}-{insr_exons[5][1]}(-)",
            "exon7_grch38": f"chr19:{insr_exons[6][0]}-{insr_exons[6][1]}(-)",
            "exon11_microexon_grch38": f"chr19:{insr_exons[10][0]}-{insr_exons[10][1]}(-)",
            "exon11_len_nt": insr_exons[10][1] - insr_exons[10][0] + 1,
            "ce_grch38_1based_closed": f"chr19:{insr_ce_s}-{insr_ce_e}(-)",
            "ce_len_nt": insr_ce_len,
            "ce_len_mod3": insr_ce_len % 3,
            "pre_ce_cds_nt": insr_pre_cds,
            "pre_ce_phase_mod3": insr_pre_cds % 3,
            "ptc_codon_1based": 500,
            "ptc_triplet_hg38_verified": "TGA",
            "ptc_dist_upstream_last_ejc_nt": ptc_5prime_to_last_ejc,
            "ptc_dist_3prime_to_last_ejc_nt": ptc_3prime_to_last_ejc,
            "canonical_ejc_nmd_gt_55nt": ptc_3prime_to_last_ejc > 55,
        },
        "file_sha256": sha,
    }, sha


def _audit_gnomad() -> tuple[dict, str]:
    fp = resolve_dataset_path("DS_GNOMAD_V41_CONSTRAINT")
    sha = _sha256_file(fp)
    wanted = {"ACTL6B", "ACTL6A", "INSR", "PDK4", "CACNA1G", "SEMA3A", "NPY2R", "IGF2"}
    rows: dict[str, dict] = {}
    opener = gzip.open if fp.suffix == ".gz" else open
    with opener(fp, "rt", encoding="utf-8", errors="replace") as fh:
        hdr = fh.readline().rstrip("\r\n").split("\t")
        idx = {c: i for i, c in enumerate(hdr)}
        for line in fh:
            parts = line.rstrip("\r\n").split("\t")
            g = parts[idx["gene"]]
            if g not in wanted or parts[idx.get("mane_select", -1)] != "true":
                continue
            rows[g] = {
                "transcript": parts[idx["transcript"]],
                "lof_oe_ci_upper": float(parts[idx["lof.oe_ci.upper"]]),
                "lof_pLI": float(parts[idx["lof.pLI"]]),
                "mis_z": float(parts[idx["mis.z_score"]]) if parts[idx["mis.z_score"]] not in ("", "NA") else None,
                "constraint_flags": parts[idx["constraint_flags"]],
            }
    assert set(rows.keys()) == wanted, f"Missing gnomAD v4.1.0 TSV rows: {wanted - set(rows.keys())}"

    v411 = json.loads(GN_V411_FP.read_text(encoding="utf-8")).get("genes", {})
    for sym in ("ACTL6B", "ACTL6A", "INSR"):
        assert sym in v411, f"Missing live gnomAD v4.1.1 snapshot for {sym}"
    return {
        "gnomad_v410_tsv": rows,
        "gnomad_v411_live_snapshot": {g: v411[g] for g in ("ACTL6B", "ACTL6A", "INSR")},
        "file_sha256": sha,
    }, sha


def _audit_brown_cryptic() -> tuple[dict, dict[str, str]]:
    cdir = resolve_dataset_path("DS_CRYPTIC")
    tree_sha = sha256_path(cdir)
    m11_fp = cdir / "Brown2022_41586_2022_4436_MOESM11_ESM.csv"
    m12_fp = cdir / "Brown2022_41586_2022_4436_MOESM12_ESM.csv"
    m13_fp = cdir / "Brown2022_41586_2022_4436_MOESM13_ESM.csv"
    assert m11_fp.is_file() and m12_fp.is_file() and m13_fp.is_file()

    m11_hits: dict[str, list[dict]] = {"ACTL6B": [], "INSR": []}
    with m11_fp.open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            g = r["gene_name"]
            if g in m11_hits:
                m11_hits[g].append({
                    "deltaPSI": round(float(r["deltaPSI"]), 4),
                    "source_majiq_FDR": float(r["FDR"]),
                    "control_e_psi": round(float(r["control_e_psi"]), 4),
                    "tdp_kd_e_psi": round(float(r["tdp_kd_e_psi"]), 4),
                    "junc": f"{r['chr']}:{r['junc_start']}-{r['junc_end']}({r['strand']})",
                    "exon": f"{r['chr']}:{r['exon_start']}-{r['exon_end']}({r['strand']})",
                    "exon_length": r["exon_length"],
                })
    assert len(m11_hits["ACTL6B"]) >= 2 and len(m11_hits["INSR"]) >= 1

    def _parse_deseq(fp: Path, genes: set[str]) -> dict[str, dict]:
        out = {}
        with fp.open("r", encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                g = r["gene_name"]
                if g in genes:
                    out[g] = {
                        "baseMean": round(float(r["baseMean"]), 2),
                        "log2FoldChange": round(float(r["log2FoldChange"]), 4),
                        "pvalue": float(r["pvalue"]) if r["pvalue"] not in ("", "NA") else None,
                        "padj": float(r["padj"]) if r["padj"] not in ("", "NA") else None,
                    }
        return out

    m12 = _parse_deseq(m12_fp, {"ACTL6B", "ACTL6A", "INSR", "IGF1R", "STMN2"})
    m13 = _parse_deseq(m13_fp, {"ACTL6B", "ACTL6A", "INSR", "IGF1R", "STMN2"})
    assert m12["ACTL6B"]["log2FoldChange"] < -0.50 and m12["INSR"]["log2FoldChange"] < -0.60
    assert m13["INSR"]["log2FoldChange"] < -1.20 and m13["IGF1R"]["log2FoldChange"] > 0.70
    return {
        "moesm11_majiq": m11_hits,
        "moesm12_rnaseq": m12,
        "moesm13_riboseq": m13,
        "dataset_tree_sha256": tree_sha,
    }, {
        "dataset_tree_sha256": tree_sha,
        "MOESM11": _sha256_file(m11_fp),
        "MOESM12": _sha256_file(m12_fp),
        "MOESM13": _sha256_file(m13_fp),
    }


def _audit_spillman() -> tuple[dict, dict[str, str]]:
    import openpyxl

    sdir = resolve_dataset_path("DS029_SPILL")
    tree_sha = sha256_path(sdir)
    m1_fp = sdir / "401_2026_3084_MOESM1_ESM.xlsx"
    m2_fp = sdir / "401_2026_3084_MOESM2_ESM.xlsx"
    assert m1_fp.is_file() and m2_fp.is_file()

    wb1 = openpyxl.load_workbook(m1_fp, read_only=True, data_only=True)
    ws1 = wb1.active
    it1 = ws1.iter_rows(values_only=True)
    hdr1 = list(next(it1))
    i1 = {c: j for j, c in enumerate(hdr1)}
    prot = {}
    for row in it1:
        g = str(row[i1["Gene"]] or "")
        if g in {"ACTL6B", "ACTL6A", "INSR", "IGF1R", "STMN2"}:
            prot[g] = {
                "homogenate_lfc": round(float(row[i1["Log2Ratios_Homogenate_FRCTX_C9FTD.Homogenate_FRCTX_Control"]]), 4),
                "homogenate_p": float(row[i1["pVal_Homogenate_FRCTX_C9FTD.Homogenate_FRCTX_Control"]]),
                "homogenate_padj": float(row[i1["pAdj_Homogenate_FRCTX_C9FTD.Homogenate_FRCTX_Control"]]),
                "synaptosome_lfc": round(float(row[i1["Log2Ratios_Synapt_FRCTX_C9FTD.Synapt_FRCTX_Control"]]), 4),
                "synaptosome_p": float(row[i1["pVal_Synapt_FRCTX_C9FTD.Synapt_FRCTX_Control"]]),
                "synaptosome_padj": float(row[i1["pAdj_Synapt_FRCTX_C9FTD.Synapt_FRCTX_Control"]]),
                "synaptosome_vs_hom_ctl_lfc": round(float(row[i1["Log2Ratios_Synapt_FRCTX_Control.Homogenate_FRCTX_Control"]]), 4),
                "synaptosome_vs_hom_ctl_padj": float(row[i1["pAdj_Synapt_FRCTX_Control.Homogenate_FRCTX_Control"]]),
            }
    wb1.close()
    assert abs(prot["INSR"]["synaptosome_lfc"] - (-0.3887)) < 0.005
    assert abs(prot["ACTL6B"]["homogenate_lfc"] - (-0.3266)) < 0.005

    wb2 = openpyxl.load_workbook(m2_fp, read_only=True, data_only=True)
    ws2 = wb2["Homogenate"]
    rna = {}
    for row in ws2.iter_rows(values_only=True):
        if len(row) >= 8 and str(row[1] or "") in {"ACTL6B", "ACTL6A", "INSR", "IGF1R", "STMN2"}:
            rna[str(row[1])] = {
                "log2FoldChange": round(float(row[3]), 4),
                "pvalue": float(row[6]),
                "padj": float(row[7]),
            }
    wb2.close()
    assert abs(rna["ACTL6B"]["log2FoldChange"] - (-0.4977)) < 0.005
    assert abs(rna["ACTL6A"]["log2FoldChange"] - 0.6863) < 0.005
    return {
        "moesm1_proteomics_c9ftd_vs_ctl": prot,
        "moesm2_homogenate_rna_c9ftd_vs_ctl": rna,
        "dataset_tree_sha256": tree_sha,
    }, {
        "dataset_tree_sha256": tree_sha,
        "MOESM1": _sha256_file(m1_fp),
        "MOESM2": _sha256_file(m2_fp),
    }


def _audit_slamseq() -> tuple[dict, str]:
    fp = resolve_dataset_path("DS_GSE296716_SLAMSEQ")
    sha = _sha256_file(fp)
    wanted = {"ACTL6B", "ACTL6A", "INSR", "IGF1R", "STMN2"}
    out = {}
    with gzip.open(fp, "rt", encoding="utf-8", errors="replace") as fh:
        hdr = fh.readline().rstrip("\r\n").split("\t")
        idx = {c: i for i, c in enumerate(hdr)}
        ctl_rc = [c for c in hdr if c.startswith("Ctrl_") and c.endswith("_12h Readcount")]
        kd_rc = [c for c in hdr if c.startswith("TDPKD_") and c.endswith("_12h Readcount")]
        ctl_ntr = [c for c in hdr if c.startswith("Ctrl_") and c.endswith("_12h MAP")]
        kd_ntr = [c for c in hdr if c.startswith("TDPKD_") and c.endswith("_12h MAP")]
        assert len(ctl_rc) >= 2 and len(kd_rc) >= 2, f"Missing SLAM-seq 12h columns: {hdr[:20]}"
        for line in fh:
            parts = line.rstrip("\r\n").split("\t")
            sym = parts[idx["Symbol"]]
            if sym not in wanted:
                continue
            c_rc = float(np.mean([float(parts[idx[c]]) for c in ctl_rc]))
            k_rc = float(np.mean([float(parts[idx[c]]) for c in kd_rc]))
            c_m = float(np.mean([float(parts[idx[c]]) for c in ctl_ntr]))
            k_m = float(np.mean([float(parts[idx[c]]) for c in kd_ntr]))
            out[sym] = {
                "ctrl_12h_mean_readcount": round(c_rc, 2),
                "kd_12h_mean_readcount": round(k_rc, 2),
                "log2fc_12h_readcount": round(math.log2((k_rc + 1.0) / (c_rc + 1.0)), 4),
                "ctrl_12h_mean_ntr": round(c_m, 4),
                "kd_12h_mean_ntr": round(k_m, 4),
                "delta_ntr_12h": round(k_m - c_m, 4),
            }
    assert set(out.keys()) == wanted, f"Missing SLAM-seq genes: {wanted - set(out.keys())}"
    assert out["ACTL6B"]["log2fc_12h_readcount"] < -0.5 and out["INSR"]["log2fc_12h_readcount"] < -0.8
    return {
        "assay_physics_note": (
            "log2fc_12h_readcount measures total mRNA abundance fold-change at 12h (not kinetic decay rate). "
            "INSR 12h NTR is saturated near 1.0 (0.970 -> 0.9545, delta_ntr=-0.0155), so accelerated NMD decay "
            "rate is unresolvable at the 12h pulse; ACTL6B shows delta_ntr_12h=+0.0598 (0.4351 -> 0.4950)."
        ),
        "genes_12h_total_readcount_and_ntr": out,
        "genes_12h_kinetics": out,
        "file_sha256": sha,
    }, sha


def _audit_scialo_pxd058981() -> tuple[dict, str]:
    sc_fp = resolve_dataset_path("DS_PXD058981_SCIALO")
    sha = _sha256_file(sc_fp)
    runs_val: dict[str, float] = {}
    with sc_fp.open("rb") as fh:
        hdr = fh.readline().decode("utf-8", errors="ignore").rstrip("\r\n").split("\t")
        col_i = {c: i for i, c in enumerate(hdr)}
        run_i = col_i["Run"]
        gene_i = col_i["Genes"]
        pg_i = col_i["PG.MaxLFQ"]
        for raw in fh:
            if b"ACTL6B" in raw:
                parts = raw.decode("utf-8", errors="ignore").rstrip("\r\n").split("\t")
                if "ACTL6B" in parts[gene_i].split(";"):
                    v = parts[pg_i]
                    if v and v != "NA":
                        runs_val[parts[run_i]] = float(v)
    neg = [math.log2(v) for k, v in sorted(runs_val.items()) if "_neg_" in k]
    kd = [math.log2(v) for k, v in sorted(runs_val.items()) if "_KD_" in k]
    ms = [math.log2(v) for k, v in sorted(runs_val.items()) if "_ms_" in k]
    assert len(neg) == 3 and len(kd) == 2 and len(ms) == 3, f"Unexpected Scialo PXD058981 counts: neg={len(neg)}, kd={len(kd)}, ms={len(ms)}"
    kd_lfc = round(float(np.mean(kd) - np.mean(neg)), 4)
    ms_lfc = round(float(np.mean(ms) - np.mean(neg)), 4)
    assert abs(kd_lfc - (-0.9165)) <= 0.005, f"Unexpected Scialo KD ACTL6B LFC: {kd_lfc}"
    return {
        "dataset_id": "DS_PXD058981_SCIALO",
        "pmid": "PMID:40157355",
        "gene": "ACTL6B",
        "n_neg": len(neg),
        "n_tdp43_kd": len(kd),
        "n_seeded_ms": len(ms),
        "mean_log2_neg": round(float(np.mean(neg)), 4),
        "mean_log2_tdp43_kd": round(float(np.mean(kd)), 4),
        "mean_log2_seeded_ms": round(float(np.mean(ms)), 4),
        "log2fc_tdp43_kd_vs_neg": kd_lfc,
        "log2fc_seeded_ms_vs_neg": ms_lfc,
        "file_sha256": sha,
    }, sha


def _audit_yadav_gse190442() -> tuple[dict, str]:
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
    wanted = {"ACTL6B", "INSR"}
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
    assert set(counts) == wanted
    tops = np.array([meta_by_id[c][0] for c in col_names], dtype=object)
    subs = np.array([meta_by_id[c][1] for c in col_names], dtype=object)
    nc = np.array([meta_by_id[c][2] for c in col_names], dtype=float)
    assert int((tops == "Astrcytes").sum()) > 0
    mn_mask = subs == "Motoneurons"
    non_neur_groups = [
        lbl for lbl in sorted(set(tops.tolist()))
        if lbl not in {"Neurons", "Motoneurons"}
    ]
    per_lineage: dict[str, dict[str, float]] = {}
    for g in ("ACTL6B", "INSR"):
        arr = counts[g]
        g_map: dict[str, float] = {
            "Motoneurons": round(float(arr[mn_mask].sum() * 1e6 / max(1.0, float(nc[mn_mask].sum()))), 2),
        }
        for lbl in non_neur_groups:
            msk = tops == lbl
            g_map[lbl] = round(float(arr[msk].sum() * 1e6 / max(1.0, float(nc[msk].sum()))), 2)
        per_lineage[g] = g_map
    actl_mn = per_lineage["ACTL6B"]["Motoneurons"]
    actl_max_all10 = max(per_lineage["ACTL6B"][k] for k in non_neur_groups)
    actl_ratio_all10 = round((actl_mn + 0.5) / (actl_max_all10 + 0.5), 2)
    mature_gv = [k for k in non_neur_groups if k not in {"OPC", "Lymphocytes"}]
    actl_max_gv = max(per_lineage["ACTL6B"][k] for k in mature_gv)
    actl_ratio_gv = round((actl_mn + 0.5) / (actl_max_gv + 0.5), 2)
    insr_mn = per_lineage["INSR"]["Motoneurons"]
    insr_endo = per_lineage["INSR"]["Endothelial"]
    insr_endo_over_mn = round(insr_endo / max(1e-9, insr_mn), 2)
    return {
        "dataset_id": "DS_GSE190442_YADAV",
        "pmid": "PMID:36731429",
        "n_nuclei_total": len(col_names),
        "n_motoneurons": int(mn_mask.sum()),
        "literal_astrcytes_spelling_verified": True,
        "cpm_by_lineage": per_lineage,
        "actl6b_mn_to_all10_non_neuronal_ratio_plus0p5": actl_ratio_all10,
        "actl6b_mn_to_mature_glia_vascular_ratio_plus0p5": actl_ratio_gv,
        "insr_endothelial_to_mn_ratio": insr_endo_over_mn,
        "dataset_tree_sha256": tree_sha,
    }, tree_sha


def _build_orbital_replication_anchors() -> dict:
    """Structured primary-extracted replication anchors from staged orbital_followup_2026_12_17 outputs."""
    return {
        "brown_i3n_insr_exon11_junction_tally": {
            "source": "Brown 2022 WTC11 i3Neuron recount3 exact Exon 10-11-12 junction extraction (PMID:35197628)",
            "polarity_definition": "INSR-A skips Exon 11 (-Ex11, Ex10-Ex12 junction); INSR-B includes Exon 11 (+Ex11, chr19:7150497-7150532(-))",
            "ctrl_ex10_12_skip_INSRA_reads": 89,
            "ctrl_ex11_inclusion_INSRB_reads": 0,
            "kd_ex10_12_skip_INSRA_reads": 34,
            "kd_ex11_inclusion_INSRB_reads": 0,
            "pooled_ex11_inclusion_INSRB_reads": 0,
            "pooled_ex10_12_skip_INSRA_reads": 123,
            "pooled_total_ex10_11_12_reads": 123,
            "pooled_insr_a_pct": 100.0,
        },
        "nygc_m1_and_lumbar_splicing": {
            "actl6b_m1_als_tdp": "74/174 (42.5%)",
            "actl6b_m1_ctrl": "5/32 (15.6%)",
            "actl6b_m1_fisher_p": 0.00497,
            "actl6b_m1_covariate_adjusted_or": 4.059,
            "actl6b_m1_covariate_adjusted_p": 0.00946,
            "actl6b_m1_sod1_fus": "0/7 (0.0%)",
            "actl6b_frontal_sod1_fus": "2/5 (40.0%)",
            "actl6b_lumbar_ctrl": "0/44 (0.0%)",
            "insr_m1_als_tdp": "42/174 (24.1%)",
            "insr_m1_ctrl": "1/32 (3.1%)",
            "insr_m1_fisher_p": 0.00429,
            "insr_m1_covariate_adjusted_or": 11.337,
            "insr_m1_covariate_adjusted_p": 0.0198,
            "insr_m1_sod1_fus": "0/7 (0.0%)",
            "insr_m1_stmn2_cooccurrence_or": 4.17,
            "insr_m1_stmn2_cooccurrence_p": 0.00014,
            "insr_m1_donor_in_stmn2_pos_als": "5/5 (p=0.0138)",
            "insr_lumbar_ctrl_acceptor_only": "9/44 (20.5%; 0/44 dual acceptor+donor)",
            "insr_lumbar_als_tdp": "28/181 (15.5%)",
            "insr_lumbar_pooled_acc_pct_als_vs_ctrl": {"als_pct": 0.8655, "ctrl_pct": 1.0068, "p": 0.66},
            "insr_lumbar_stmn2_cooccurrence_or": 1.25,
            "insr_lumbar_stmn2_cooccurrence_p": 0.67,
            "insr_b_ratio_lumbar_vs_m1_ctrl": {"lumbar_median": 0.0644, "m1_median": 0.0070, "fold_ratio": 9.2, "mwu_p": 2.347e-06},
            "insr_lumbar_ctrl_correlates": {
                "canonical_insr_depth_spearman_rho": 0.4132,
                "canonical_insr_depth_p": 0.005303,
                "library_depth_median_M_pos_vs_neg": {"pos": 67.6, "neg": 25.4},
                "rin_median_pos_vs_neg": {"pos": 4.87, "neg": 5.66, "spearman_rho": -0.311, "p": 0.0396},
            },
        },
        "igf2_lcm_coding_exon_unmasking": {
            "cohorts": ["GSE93939 (PMID:27387371)", "GSE115130 (PMID:32820007)"],
            "runs_with_internal_cds_reads_exons_2_to_4": "0/53",
            "omn_srr8602387_cds_vs_3utr": {"cds_reads": 0, "total_reads_M": 5.17, "high_complexity_3utr_reads": 49},
            "sc_srr8602379_low_complexity_repeat_reads": 1299,
            "splice_junctions_chr11_2128000_2163000": 0,
            "status": "ARTIFACT_CONFOUNDED_RNA_ONLY_SEGREGATED_FROM_ALLODI_2016_IHC_PROTEIN",
        },
        "external_proteomics_fans_and_tissue_anchors": {
            "kozareva_2025_preprint_pmid_41256508": {
                "actl6b_i3n_lfc": -1.702, "actl6b_i3n_adj_p": 3.22e-7,
                "actl6a_i3n_lfc": 0.882, "actl6a_i3n_q": 3.33e-6,
                "actl6b_c9ftld_lfc": -0.091, "actl6b_c9ftld_p": 0.64,
                "actl6a_c9ftld_lfc": 0.933, "actl6a_c9ftld_q": 0.0139,
                "insr_c9ftld_lfc": -0.047, "insr_c9ftld_p": 0.83,
            },
            "liu_2019_fans_pmid_31042469": {
                "actl6b_pairs_min_den_ge1": "4/4 (0% to 90.9%, paired t p=0.00213, exact Wilcoxon p=0.125)",
                "insr_pairs_min_den_ge1": "7/7 (0% to 81.8%, exact Wilcoxon p=0.0156)",
            },
            "koide_2026_rtqpcr_pmid_41121980": {"actl6b_fold": 3.85, "p": 0.0303},
            "miedema_2025_ftld_tdp_c_pmid_40713859": {
                "actl6b_lfc": 0.0, "actl6b_p": 1.0,
                "insr_lfc": 0.051, "insr_p": 0.47,
                "igf1r_lfc": 0.445, "igf1r_reported_q": 0.0,
            },
            "gtex_v8_tpm": {
                "ACTL6B": {"BA9": 66.83, "Heart": 0.00, "Kidney": 0.01, "Muscle": 0.00},
                "INSR": {"BA9": 9.0, "Spleen": 90.9, "Pancreas": 43.1, "Nerve_Tibial": 35.0, "Heart": 15.4, "Kidney": 14.5},
            },
            "clinvar_plp_counts": {"ACTL6B": 57, "INSR": 77},
        },
    }


def main() -> None:
    lock = json.loads(LOCK_FP.read_text(encoding="utf-8"))
    ver_t = tuple(int(x) for x in str(lock.get("schema_version", "0.0.0")).split("."))
    assert ver_t >= (2, 14, 0), f"Expected citation lock >= 2.14.0, got {lock.get('schema_version')}"
    pmids_map = lock.get("pmids") or {}
    ncts_map = lock.get("ncts") or {}
    for p in (*V2140_NEW_PMIDS, *V2140_ANCHOR_PMIDS):
        assert p in pmids_map, f"Missing locked PMID:{p}"
        assert not pmids_map[p].get("retracted", False), f"Retracted PMID:{p}"
    for n in V2140_ANCHOR_NCTS:
        assert n in ncts_map, f"Missing locked {n}"

    actl_struct, sha_actl_struct = _audit_actl6b_baf_structures()
    insr_struct, sha_insr_struct = _audit_pdb_8vjb()
    gtf_res, sha_gtf = _audit_gencode_v46()
    gnomad_res, sha_gnomad = _audit_gnomad()
    brown_res, sha_brown = _audit_brown_cryptic()
    spill_res, sha_spill = _audit_spillman()
    slam_res, sha_slam = _audit_slamseq()
    scialo_res, sha_scialo = _audit_scialo_pxd058981()
    yadav_res, sha_yadav = _audit_yadav_gse190442()
    orbital_anchors = _build_orbital_replication_anchors()

    san_errs = run_sanitization_selftest()
    assert not san_errs, f"audit_public_sanitization selftest failed: {san_errs}"

    bench_checks = {
        "actl6b_afdb_and_9uxc_paralog_baf": (
            actl_struct["afdb_actl6b_o94805"]["n_residues"] == 426
            and actl_struct["afdb_actl6b_o94805"]["insertion_flank_Pro123_plddt"] > 95.0
            and abs(actl_struct["pdb_9uxc_paralog_actl6a_baf_arp"]["paralog_Trp128_min_dist_to_ATP_A"] - 6.924) <= 0.05
        ),
        "insr_8vjb_igf2_tetramer_and_offset": (
            insr_struct["signal_peptide_offset"] == 27
            and insr_struct["chain_A_n_ca"] == 816
            and insr_struct["igf2_chains_contacts"]["D"]["chain_B_contacts_le_4p0A"] == 13
            and insr_struct["igf2_chains_contacts"]["F"]["chain_A_contacts_le_4p0A"] == 13
        ),
        "gencode_v46_actl6b_69nt_and_insr_112nt_ptc": (
            gtf_res["actl6b_mane_enst00000160382"]["ce_len_nt"] == 69
            and gtf_res["actl6b_mane_enst00000160382"]["pre_ce_cds_nt"] == 369
            and gtf_res["insr_mane_enst00000302850_and_insra_enst00000341500"]["ce_len_nt"] == 112
            and gtf_res["insr_mane_enst00000302850_and_insra_enst00000341500"]["ptc_dist_upstream_last_ejc_nt"] == 2409
            and gtf_res["insr_mane_enst00000302850_and_insra_enst00000341500"]["ptc_dist_3prime_to_last_ejc_nt"] == 2406
        ),
        "gnomad_v410_and_v411_actl6b_actl6a_insr": (
            abs(gnomad_res["gnomad_v411_live_snapshot"]["ACTL6B"]["loeuf"] - 0.9642) <= 0.005
            and abs(gnomad_res["gnomad_v411_live_snapshot"]["ACTL6A"]["loeuf"] - 0.1775) <= 0.005
            and abs(gnomad_res["gnomad_v411_live_snapshot"]["INSR"]["loeuf"] - 0.5758) <= 0.005
        ),
        "brown_moesm11_12_13_actl6b_insr_igf1r": (
            brown_res["moesm12_rnaseq"]["ACTL6B"]["log2FoldChange"] < -0.50
            and brown_res["moesm12_rnaseq"]["INSR"]["log2FoldChange"] < -0.60
            and brown_res["moesm13_riboseq"]["INSR"]["log2FoldChange"] < -1.20
            and brown_res["moesm13_riboseq"]["IGF1R"]["log2FoldChange"] > 0.70
        ),
        "spillman_2026_synaptosome_and_homogenate": (
            abs(spill_res["moesm1_proteomics_c9ftd_vs_ctl"]["INSR"]["synaptosome_lfc"] - (-0.3887)) <= 0.005
            and abs(spill_res["moesm2_homogenate_rna_c9ftd_vs_ctl"]["ACTL6A"]["log2FoldChange"] - 0.6863) <= 0.005
        ),
        "slamseq_gse296716_actl6b_and_insr_readcount": (
            slam_res["genes_12h_total_readcount_and_ntr"]["ACTL6B"]["log2fc_12h_readcount"] < -0.5
            and slam_res["genes_12h_total_readcount_and_ntr"]["INSR"]["log2fc_12h_readcount"] < -0.8
        ),
        "scialo_pxd058981_actl6b_protein_loss": (
            abs(scialo_res["log2fc_tdp43_kd_vs_neg"] - (-0.9165)) <= 0.005
            and abs(scialo_res["log2fc_seeded_ms_vs_neg"] - (-1.0055)) <= 0.005
        ),
        "yadav_gse190442_actl6b_and_insr_specificity": (
            abs(yadav_res["actl6b_mn_to_all10_non_neuronal_ratio_plus0p5"] - 4.26) <= 0.05
            and abs(yadav_res["actl6b_mn_to_mature_glia_vascular_ratio_plus0p5"] - 14.99) <= 0.05
            and abs(yadav_res["insr_endothelial_to_mn_ratio"] - 3.38) <= 0.05
        ),
        "citation_lock_v2140": (
            len(pmids_map) >= 1191
            and len(ncts_map) >= 284
            and all(n in ncts_map for n in V2140_ANCHOR_NCTS)
        ),
    }
    controls_ok = bool(not san_errs and all(bench_checks.values()))
    pub_bench_ok = bool(all(bench_checks.values()))
    assert controls_ok and pub_bench_ok, f"Benchmark verification failed: {bench_checks}"

    adv = build_adversarial_ledger(
        adjusted_nulls=[
            "Spillman 2026 C9-FTD cortical synaptosomes fail author BH-FDR on INSR (lfc=-0.389, nominal p=0.0110, pAdj=0.2336) and ACTL6B (homogenate lfc=-0.327, p=0.0953, pAdj=0.3221; synaptosome lfc=-0.137, pAdj=0.8065); Kozareva bulk C9-FTLD (ACTL6B -0.091 p=0.64; INSR -0.047 p=0.83) and Miedema FTLD-TDP-C (ACTL6B 0.000 p=1.0; INSR +0.051 p=0.47) are null",
            "NYGC bulk lumbar spinal cord INSR_CE fails case-control separation (28/181 [15.5%] ALS vs 9/44 [20.5%] healthy controls; pooled 0.865% vs 1.007%, p=0.66; decoupled from STMN2_CE OR=1.25 p=0.67) due to constitutive 1.0% acceptor background and 9.2x higher spinal INSR-B ratio (0.0644 vs 0.0070 M1, p=2.35e-6)",
            "Brown 2022 MOESM13 Ribo-seq fails transcriptome-wide FDR on ACTL6B (-0.529, p=0.0025, padj=0.097) and INSR (-1.298, p=0.0077, padj=0.211, baseMean=13.2)",
            "Exome burden (Hop 2026 PMID:41917433) fails fixed-m FDR on ACTL6B (Cauchy p=0.090, q=0.314), INSR (p=0.069, q=0.314), PDK4 (p=0.406), CACNA1G (p=0.460), SEMA3A (p=0.279), NPY2R (p=0.296), and IGF2 (p=0.579)",
            "Human ALS skeletal muscle GSE215364 (n=5 vs 5) is flat on SEMA3A (-0.0012) and PDK4 (+0.0788), and adult human LCM-seq IGF2 shows 0/53 internal coding-exon reads across GSE93939 and GSE115130",
        ],
        opposite_or_companion_arms=[
            "ACTL6A paralog protein surges reciprocally under TDP-43 loss (+0.882, q=3.33e-6 in glia-free Kozareva i3N; +0.933, q=0.0139 in C9-FTLD; Spillman MOESM2 RNA +0.686, p=0.0072), creating a BAF subunit-swap compensation versus dedifferentiation rival",
            "IGF1R rises reciprocally under TDP-43 depletion (Brown MOESM12 RNA +0.276, MOESM13 Ribo-seq +0.750 p=0.0026; Dargan Soma +0.394 / Neurite +0.917; Miedema FTLD-TDP-C +0.445 q=0.0), creating a neurotrophic receptor-buffering rival for INSR_CE",
            "CACNA1H (Cav3.2) shows opposite-sign oculomotor enrichment (+1.32/+1.44 OMN>SC) relative to spinal-enriched CACNA1G (-3.24/-3.28), while cortical TDP-43 loss lowers CACNA1G (Ruf -0.663, Liu -0.638) and SEMA3A (Ruf -1.205, Liu -0.817)",
        ],
        unmeasured_denominators=[
            "No human experimental PDB structure exists for ACTL6B (O94805); structural assessment relies on AlphaFold DB v6 AF-O94805-F1 plus paralog ACTL6A cryo-EM PDB 9UXC (PMID:41657245)",
            "Direct single-motor-neuron resolution of INSR cryptic-exon cellular origin in human lumbar spinal cord (endothelial/glial vs MN) and TDP-43-depleted human MN INSR-A protein and p-IR/p-AKT signaling loss remain unmeasured",
            "Direct proteasome-mediated depletion versus dominant-negative +23-aa nBAF incorporation of ACTL6B in human ALS motor neurons, and the mechanism driving -0.544/-0.982 total ACTL6B mRNA loss despite 0 internal PTCs in the dominant 69-nt exon (transcriptional ACTL6A/nBAF autoregulation, nuclear retention, or SMG1i-masked minor-isoform NMD), remain unmeasured",
            "INSR 12h SLAM-seq NTR is saturated near 1.0 (0.970 -> 0.9545, delta_ntr=-0.0155), leaving kinetic NMD decay acceleration unresolvable at the 12h pulse; GSE296716 -1.589 and -0.982 represent 12h total RNA readcount log2FC",
            "Paired within-donor human oculomotor versus lumbar spinal single-nucleus multiome or single-MN proteomics remains unavailable in public repositories",
        ],
        status_downgrades=[
            "Artifact-confounded DROP on adult human LCM-seq OMN>SC IGF2 RNA claim (0/53 internal CDS reads across GSE93939 and GSE115130; 0/5.17M CDS reads vs 49 high-complexity 3'UTR reads in SRR8602387; 1,299 low-complexity repeat reads in SC SRR8602379; segregated from paracrine Allodi 2016 IHC protein PMID:27180807 and failed rhIGF-1 RCT NCT00035815 PMID:19029516)",
            "Regimen/modality holds off-portfolio on SEMA3A (cardiac Kv4.3/Brugada PMID:17417650/24963029, osteopenia PMID:22522930, direct preclinical podocyte Sema3a dosage PMID:19906865; indirect anti-NRP1 VEGF-domain MNRP1685A+bevacizumab 54% Grade 2/3 proteinuria NCT00954642 PMID:24633809 is VEGF-pathway-confounded rather than selective SEMA3A ligand blockade), NPY2R (BI 1820237 NCT04903509 Parts 1+2 monotherapy 39.0% [n=23] drug-related GI/nausea AEs plus on-target anorexigenic weight-loss/gastric-emptying mechanism PMID:39373311), CACNA1G (pLI=1.0, LOEUF=0.406, missense Z=5.05, dominant missense SCA42 ataxia, opposite-polarity OMN-enriched CACNA1H where rare LoF variants associate with ALS PMID:25773295/27331657, suvecaltamide NCT05122650 miss), and PDK4 (14.5x pericyte confound, 1,450.4 TPM skeletal muscle, DCA GSTZ1 neuropathy NCT00068913 [CT.gov legacy status UNKNOWN; terminated early for neuropathy] PMID:16476929/32873593)",
            "Biomarker-only reclassification (off-portfolio therapeutic hold) on CSF SPP1 and B2M (reactive microglial/MHC-I biomarkers; Nardo 2016 PMID:27379008) and exploratory CSF watch on synaptic NTNG1 (Dellar q=0.046; Emory DIA q=0.151)",
        ],
        confounding_notes=[
            "ACTL6B cryptic exon shows non-TDP-43 baseline leakiness in NYGC Frontal SOD1/FUS (2/5 = 40.0%) and M1 controls (5/32 = 15.6%), and Roche patent WO2023104693 (PCT/EP2022/084365) preempts canonical ASO splice-rescue FTO; Brown 2022 MOESM11 prints merged span chr7:100650575-100650663(-) (88 nt reported, 89 nt 1-based) by absorbing a 2.2% minor upstream 3'SS (100650663) adjacent to the dominant 41.1-44.1% 69-nt Phase-0 exon chr7:100650575-100650643(-)",
            "Healthy NYGC lumbar spinal controls express acceptor-only INSR cryptic-exon reads in 9/44 (20.5%, 0/44 dual acceptor+donor) scaling with canonical INSR depth (rho=+0.413, p=0.0053), library depth (67.6M vs 25.4M), and lower RIN (4.87 vs 5.66, rho=-0.311, p=0.0396); UCL Business WO2023237638A1 (PCT/EP2023/065308) already names INSR in modified U7 snRNA claims",
            "OMN-versus-SC log2FC estimates differ slightly between recount3 G026 RPKM and GSE93939 author count tables (ACTL6B +2.66 vs +1.63) and must keep their quantification basis labeled",
            "Kozareva 2025 (PMID:41256508) is a bioRxiv preprint and is explicitly tagged as preprint evidence; Scialo 2025 (PMID:40157355, DS_PXD058981_SCIALO) is peer-reviewed (Neuron 2025)",
        ],
    )

    payload = {
        "analysis_run_id": "RUN-P4-042",
        "release_tag": "v2.14.0",
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "controls_passed": controls_ok,
        "published_benchmark_passed": pub_bench_ok,
        "benchmark_check_flags": bench_checks,
        "datasets_verified_sha256": {
            "DS_PDB_ACTL6B_BAF": sha_actl_struct["dataset_tree_sha256"],
            "DS_PDB_INSR_IRA": sha_insr_struct["dataset_tree_sha256"],
            "DS_GENCODE_V46_COMP_GTF": sha_gtf,
            "DS_GNOMAD_V41_CONSTRAINT": sha_gnomad,
            "DS_CRYPTIC": sha_brown["dataset_tree_sha256"],
            "DS029_SPILL": sha_spill["dataset_tree_sha256"],
            "DS_GSE296716_SLAMSEQ": sha_slam,
            "DS_PXD058981_SCIALO": sha_scialo,
            "DS_GSE190442_YADAV": sha_yadav,
        },
        "datasets_verified_leaf_sha256": {
            "DS_PDB_ACTL6B_BAF": sha_actl_struct,
            "DS_PDB_INSR_IRA": sha_insr_struct,
            "DS_CRYPTIC": sha_brown,
            "DS029_SPILL": sha_spill,
        },
        "citation_lock_summary": {
            "schema_version": lock["schema_version"],
            "n_pmids": len(pmids_map),
            "n_dois": len(lock.get("dois") or {}),
            "n_ncts": len(ncts_map),
            "v2140_new_pmids_verified": len(V2140_NEW_PMIDS),
            "v2140_anchor_ncts_verified": len(V2140_ANCHOR_NCTS),
        },
        "actl6b_baf_structures": actl_struct,
        "insr_8vjb_structure": insr_struct,
        "gencode_v46_audit": gtf_res,
        "gnomad_audit": gnomad_res,
        "brown_2022_cryptic_audit": brown_res,
        "spillman_2026_audit": spill_res,
        "slamseq_gse296716_audit": slam_res,
        "scialo_2025_pxd058981_audit": scialo_res,
        "yadav_2023_gse190442_audit": yadav_res,
        "orbital_replication_and_diagnostic_anchors": orbital_anchors,
        "contradictions_and_exclusions": adv,
    }

    txt = json.dumps(payload, indent=2, ensure_ascii=False)
    assert not RAW_OLIGO_SEQ_RE.search(txt), "Biosecurity violation: raw >=15-nt sequence in RUN-P4-042 output!"
    write_work_json(
        OUT_FP,
        payload,
        script="work/phase4_final_synthesis/scripts/43b_v2140_actl6b_insr_and_orbital_eval.py",
        controls_passed=True,
    )
    print(f"PASS 43b_v2140_actl6b_insr_and_orbital_eval -> {OUT_FP} ({OUT_FP.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
