"""v2.12.8 Living Research Log entries (UPD-2026-12-15-06..07) and RUN-P4-037 metadata."""
from __future__ import annotations

RUN_P4_037_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-037",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/38a_refresh_citations_lock_v2128.py;"
        "work/phase4_final_synthesis/scripts/38b_v2128_it_aso_factorial_and_splicing_qc_eval.py;"
        "work/phase4_final_synthesis/scripts/38_register_living_intake_v2128.py"
    ),
    "output_artifacts": (
        "schemas/verified_citations_lock.json;"
        "registries/clinical_trials_ledger.csv;"
        "work/phase4_final_synthesis/outputs/run_p4_037_v2128_it_aso_factorial_and_splicing_qc_eval.json;"
        "registries/living_evidence_updates.csv"
    ),
    "datasets_used": "DS_CRYPTIC;DS_GENCODE_V46_GTF",
    "tools_and_skills_used": "pubmed-database;clinical-trials-database;source-provenance-verification;living-evidence-intake",
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-15T10:10:00Z",
    "summary": (
        "Executed v2.12.8 Living Research Log synthesis, live trial refresh, and primary splicing-QC verification "
        "(UPD-2026-12-15-06..07; 1,098 PMIDs, 968 DOIs, 273 ClinicalTrials.gov records / 298 total studies; 0 "
        "candidate additions and 0 frozen-CSV diffs across all 58 hypotheses): calibrated intrathecal ASO "
        "exposure, spacing, and composite CSF safety across 13 interventional clinical trials and 8 drugs in "
        "4 diseases (GENERATION HD1 NCT03761849 bolus- and LP-controlled 120 mg Q8W vs Q16W split confounded "
        "with 2x annual load and wtHTT lowering; DEVOTE NCT04089566 50/28 mg steric 2'-MOE strict-RCT 0/263 "
        "[UB 1.39%], pre-tolerant open-label adults 0/24 [UB 14.25%], non-infantile CSF/ICP pressure OAEs "
        "3/56 [5.36%], and Finkel 2026 erratum PMID:42026265 verified Part B NfL-only; BIIB080 NCT03186989 "
        "harmonized 498.3 mg/yr, n=14 UB 23.16%, 2/10 CSF protein OAEs, rejecting universal lumbar CSF trough "
        "caps on first principles; BIIB078 PMID:40865525 plus randomized VALOR Guise 2026 PMID:41850233 "
        "IGHM/GPNMB composite CSF sentinel; ALSpire NCT04494256; WVE-003 NCT05032196; FOCUS-C9 NCT04931862; "
        "and Steffke 2025 EAP NPTX2 polarity bounded as unproven); recomputed from SHA-256-locked DS_CRYPTIC "
        "and DS_GENCODE_V46_GTF the 6,423/6,423 (100%) Brown 2022 off-by-1 exon_length firewall, FBN3 "
        "split-codon PTC quarantine, PXDN 87 nt unproven boundary, IKBKG/IKBKGP1 100% 30-mer pseudogene "
        "firewall, KCNQ2 7CR2/dispersed-UG calibration, and GSE315972 bulk Iso-Seq canonical positive-control "
        "ceiling; and locked native LF-only output inside carbon_als.io_guards.write_work_json."
    ),
}

V2128_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-15-06",
        "date_iso": "2026-12-15",
        "release_tag": "v2.12.8",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-001;EALS-002;EALS-006;EALS-017",
        "decision_impact": (
            "Extends the 2-Axis IT PS-ASO CSF Sentinel across 13 interventional trials and 8 drugs "
            "without altering tiers or ranks: rejects universal lumbar CSF trough caps, bounds "
            "DEVOTE steric adult safety precision (0/24; 5.36% non-infantile pressure OAEs), and "
            "requires composite CSF NfL, CCL26, IgM/GPNMB, and MRI surveillance."
        ),
        "headline": "Interventional 13-Trial IT-ASO Exposure, Spacing & Composite CSF Sentinel Calibration",
        "prior_state_or_assumption": (
            "Cross-disease intrathecal ASO safety calibration previously contrasted 12 mg adult SMA "
            "nusinersen with 100 mg VALOR tofersen under 8.3x dose, chemistry, and disease "
            "confounding without integrating GENERATION HD1, DEVOTE 50/28 mg, BIIB080, ALSpire, "
            "BIIB078, or stereopure PN-backbone trials."
        ),
        "new_evidence_or_revision": (
            "(1) Bolus-Controlled Spacing, Trough-Cap Retraction & DEVOTE Bounds: Across 13 trials "
            "and 8 drugs (incl. ENDEAR PMID:29091570, CHERISH PMID:29443664, tofersen Ph1/2 "
            "PMID:32640130, tominersen Ph1/2a NCT02519036/OLE NCT03342053), GENERATION HD1 "
            "(NCT03761849; PMID:38055260, PMID:41287980) controls 120 mg bolus and Q8W IT placebo LPs, "
            "showing Q8W (780 mg/yr) vs Q16W (390 mg/yr) raises CSF protein OAEs 13/263 vs 1/264 "
            "(RR=13.05, p=0.000838), all SAEs 50/263 vs 28/264 (p=0.00699), Wk-21 CSF NfL "
            "(+31.89% vs +5.41%), and OLE 15-mo ventricular BSI (46.09% vs 18.77%, p=0.00149), "
            "confounded with 2x annual load and wtHTT lowering. Universal lumbar CSF trough caps "
            "fail on first principles (BIIB080 NCT03186989 PMID:37095250 115 mg Q12W = 498.3 "
            "mg/yr reaches 7.82 ng/mL; n=14 UB=23.16%, 2/10 CSF protein OAEs). DEVOTE 50/28 mg "
            "steric 2'-MOE (NCT04089566 PMID:41634391; erratum PMID:42026265 NfL-only) gives "
            "0/263 strict-RCT neuro-SAEs (UB=1.39%; 0/309 incl. 46 open-label), 0/24 pre-tolerant "
            "adults (UB=14.25%), and 3/56 (5.36%) non-infantile CSF/ICP pressure OAEs (Part B "
            "1/16, Part C 2/40; 0% vs 5% threshold). "
            "(2) Composite ALS Sentinel: BIIB078 (PMID:39059407, PMID:40865525) raised CSF NfL "
            "(+32%/+31%, p=0.01), CCL26, and CNS RNASET2 without group routine WBC/protein changes "
            "(C9orf72 caveat). ALSpire BIIB105 (NCT04494256) showed CSF protein 11/48 "
            "(p=0.00542), WBC 6/48 NS, HR=4.29 (95% CI 0.433-42.587, p=0.1003); WVE-003 "
            "(NCT05032196) hit 2/8 WBC/protein (WVE-004 OLE NCT05683860 n=8; FOCUS-C9 "
            "NCT04931862 N=35 unposted); Steffke 2025 (PMID:40781905) EAP NPTX2 stays unproven "
            "vs randomized VALOR Guise 2026 (PMID:41850233) IGHM/GPNMB."
        ),
        "portfolio_and_gate_consequence": (
            "Updates shared intrathecal 2'-MOE platform priors and EALS-001, EALS-002, EALS-006, "
            "and EALS-017 anchors with 6 net-new comparator NCTs (273 CT.gov / 298 total trials) "
            "and 6 net-new PMIDs (0 tier, rank, or frozen-CSV changes)."
        ),
        "primary_sources": (
            "PMID:38055260;PMID:41287980;PMID:41634391;PMID:42026265;PMID:37095250;"
            "PMID:39059407;PMID:40865525;PMID:40781905;PMID:41850233;PMID:29091570;"
            "PMID:29443664;PMID:32640130;NCT03761849;NCT04089566;NCT03186989;"
            "NCT02519036;NCT03342053;NCT04494256;NCT05032196;NCT05683860;NCT04931862"
        ),
        "verification_anchor": "RUN-P4-037",
    },
    {
        "update_id": "UPD-2026-12-15-07",
        "date_iso": "2026-12-15",
        "release_tag": "v2.12.8",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-001;EALS-002;EALS-006",
        "decision_impact": (
            "Locks deterministic TDP-43 cryptic-exon coordinate, split-codon, pseudogene, and "
            "bulk Iso-Seq positive-control firewalls across EALS-001, EALS-002, and EALS-006 "
            "while framing direct orthosteric small-molecule exclusion strictly to truncated or "
            "skipped isoforms (0 tier, rank, or frozen-CSV changes)."
        ),
        "headline": "TDP-43 Cryptic-Exon Coordinate, Split-Codon, Pseudogene & Iso-Seq QC Firewalls",
        "prior_state_or_assumption": (
            "Genome-wide TDP-43 cryptic-exon translation and domain-truncation triage had not "
            "systematically audited Brown 2022 1-based inclusive exon lengths, minus-strand "
            "split codons, IKBKG/IKBKGP1 pseudogene homology, or bulk NYGC Iso-Seq positive "
            "control sensitivity ceilings."
        ),
        "new_evidence_or_revision": (
            "(1) Off-by-1 Coordinate, Split-Codon & Pseudogene Firewalls: Direct recomputation "
            "on SHA-256-locked Brown 2022 MOESM11 (DS_CRYPTIC, PMID:35197628) paired with "
            "GENCODE v46 (DS_GENCODE_V46_GTF) proves 6,423/6,423 (100.0%) rows with exon "
            "coordinates report exon_length as end minus start, omitting +1 on 1-based inclusive "
            "exons. Recomputing inclusive lengths with strand-aware split-codon frames quarantines "
            "FBN3 (177 nt; 1+177+2=180 nt = 60 codons with 3 PTCs starting at codon 13) as a "
            "stop-free internal insertion while holding stop-free PXDN (87 nt = 30 codons, 0 "
            "stops; AF-Q92626 linker pLDDT=45.82) unproven with 0 human CNS RNA or proteomic "
            "confirmation. Short-read IKBKG Exon-5 skip calls (PMID:35289316 context) are "
            "quarantined because IKBKG Exons 4-6 share 100.0% 30-mer identity with pseudogene "
            "IKBKGP1 (i3N no-5-Aza Iso-Seq 0.000 to 0.000; ENST00000689906 constitutive in 5/6 "
            "ALS and 2/2 CTL, p=1.0). "
            "(2) Structural Truncation, Iso-Seq Ceiling & Modality Precision: KCNQ2 Exon-5 "
            "skipping (126 nt, PMID:41174170) deletes the PDB 7CR2 retigabine pocket (2.97 A "
            "ligand / 2.96 A interchain) and uses a dispersed GRCh38 Intron-4 UG patch (0 "
            "uninterrupted (UG)3+ runs; 17-19 TG per 50 nt). PDE9A Intron-11 retention deletes "
            "PDB 4GH6/2HD1 catalytic pocket residues (+60 SIFTS offset) in vitro, yet canonical "
            "ENST00000335512.8 stays flat (11.98 to 12.01 CPM; whole-gene Ribo-seq +1.55) and "
            "patient-CNS presence remains unproven because NYGC bulk Iso-Seq (GSE315972, 6 ALS "
            "vs 2 CTL) detects 0 novel Bambu transcripts on STMN2, UNC13A, KCNQ2, HDGFL2, and "
            "PKN1. Domain truncation excludes direct orthosteric ligands on truncated/skipped "
            "isoforms (PKN1-N207 PMID:41720774; KCNQ2-dE5) without precluding oral splice "
            "modulators or STMN2 JNK stabilization (PMID:30643292)."
        ),
        "portfolio_and_gate_consequence": (
            "Syncs EALS-001 (UNC13A), EALS-002 (STMN2), and EALS-006 (KCNQ2) splicing QC "
            "guardrails, locks PMID:35289316 (1,098 PMIDs, 968 DOIs), and enforces native LF-only "
            "work JSON output (0 tier, rank, or frozen-CSV changes)."
        ),
        "primary_sources": (
            "PMID:35197628;PMID:35289316;PMID:41174170;PMID:41720774;PMID:30643292"
        ),
        "verification_anchor": "RUN-P4-037",
    },
]
