"""v2.12.10 Living Research Log entries (UPD-2026-12-16-03..07) and RUN-P4-039 metadata."""
from __future__ import annotations

RUN_P4_039_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-039",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/40a_refresh_citations_lock_v21210.py;"
        "work/phase4_final_synthesis/scripts/40b_v21210_paralog_trial_peptidomics_splicing_eval.py;"
        "work/phase4_final_synthesis/scripts/40_register_living_intake_v21210.py"
    ),
    "output_artifacts": (
        "schemas/verified_citations_lock.json;"
        "registries/clinical_trials_ledger.csv;"
        "work/phase4_final_synthesis/outputs/run_p4_039_v21210_paralog_trial_peptidomics_splicing_eval.json;"
        "registries/living_evidence_updates.csv"
    ),
    "datasets_used": "DS_CRYPTIC;DS_GENCODE_V46_GTF;DS_GNOMAD_V41_CONSTRAINT;DS_GSE190442_YADAV;DS_PDB_7CR2",
    "tools_and_skills_used": "pubmed-database;clinical-trials-database;source-provenance-verification;living-evidence-intake",
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-16T05:15:00Z",
    "summary": (
        "Executed v2.12.10 Living Research Log synthesis and SHA-256-verified primary dataset validation "
        "(UPD-2026-12-16-03..07; 145 log entries; 1,136 PMIDs, 1,006 DOIs, 277 ClinicalTrials.gov records / "
        "302 total studies; 0 candidate additions; 0 tier/rank shifts; historical archive tables unchanged "
        "across all 58 hypotheses): locked paralog/species selectivity boundaries (KCNQ2 PDB 7CR2 retigabine "
        "11 contacts including chain B Ile300 giving 90.9% KCNQ4 identity vs XEN1101 heteromer 22BF and 7CR1 "
        "VSD escape pocket; SYK/ZAP70 Kd+Ki 4.55% vs IC50 21.88% 4.81x pooling inflation; rodent CAPN1 "
        "S209C/M260L/R347K vs macaque; SCD5; CB-5083 D2 vs PDE6) and decoupled 62-node NPC/chaperone "
        "essentiality (20/62 = 32.3% hard-closed vs 26/62 germline-discordant including XPO1; DepMap/IMPC "
        "quarantining SEC13/RANGAP1; NUP214 PDB 5DIS aa 1917-2026; human KPNA2 7N9H; TDP-43 RRM 4BS2 vs "
        "Clip34; KPT-276 20 nM K181E organoids; NCT03945279); verified KIF5A Exon-27 (28 nt; SPG10 motor LoF "
        "vs tail GoF), SPAST 6PEN/6P07/organoid HDAC6 bounds, and raw pre-TIC PXD062419 C3f (97.87%) and "
        "MAP1B:747 deduplicated bond (n=16) firewalls plus METABALS, lipidome PRS, and circulating "
        "plasma/serum metabolome MR bounds; calibrated HEALEY Regimens A-G (N=1,373 unique, 3.142x naive "
        "shared-placebo trap, 24-wk MDE HR 0.135-0.274, Reg F 120 vs 240 mg ln-ratio Z=0.439 p=0.6604, "
        "Regimen D erratum PMID:42799586) and post-ALSpire RBP essentiality; scoped ANXA11 fibril subtypes "
        "(Type C 9FOF vs FTLD-PLS 95% / FTLD-ALS 20% / pure ALS 1-3%; Natera-de Benito 2023 D40I OPMD), "
        "TDP-43 WT 4Y0F vs D169G 4Y00, 0/2 apo pocket-grid non-exclusion, and ORARIALS-01/CARDINALS/IFB-088 "
        "comparators; and quantified the AL001 INFRONT-3 Sortilin compartment trap (PMID:42934864; plasma "
        "PGRN 2.645x vs CDR-FTLD-SB +1.509; Yadav spinal non-MN interneuron mRNA proxy SORT1/(IGF2R+LRP1) "
        "= 0.5774x excluding biosynthetic M6PR; 82.90% oligo SORT1; PBFT02 ICM AAV1-GRN strategic halt) plus "
        "the first-generation oral U1 snRNP nGA/GU splice-glue ceiling (0/8 flagship ALS loci, 0/78 novel "
        "exon-skipping MANE exons, Evrysdi plasma Cavg,u=23.63 nM vs 1.2-3.6 uM cellular exposure, VIBRANT-HD "
        "p53/BBC3 neuropathy, PDB 8CF2 tool SMN-CY structural alerts, and Lenkeit 2026 U1 snRNA reprogramming)."
    ),
}

V21210_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-16-03",
        "date_iso": "2026-12-16",
        "release_tag": "v2.12.10",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-006;EALS-014;EALS-020;EALS-030;EALS-058",
        "decision_impact": (
            "Scopes paralog selectivity to orthosteric pockets with equilibrium Kd/Ki stratification "
            "and orthogonal VSD/exo-site escapes, replaces bundled nuclear-pore closure with a 4-axis "
            "decoupled 62-node essentiality matrix, and aligns human KPNA2 7N9H, NUP214 5DIS (aa "
            "1917-2026), TDP-43 4BS2, and KPT-276 organoid provenance (0 tier or frozen-CSV changes)."
        ),
        "headline": "Paralog Selectivity, Rodent Target Divergences & 62-Node Nuclear-Pore Essentiality Matrix",
        "prior_state_or_assumption": (
            "Orthosteric pocket identity, pooled ChEMBL IC50/Kd/Ki ratios, rodent target conservation, "
            "and bundled nuclear-pore essentiality flags had not been systematically decoupled across "
            "heteromer contacts, orthogonal escape pockets, and post-mitotic vs germline safety axes."
        ),
        "new_evidence_or_revision": (
            "(1) Structural Paralog & Species Firewalls: Direct PDB 7CR2 parsing (3.2 A, retigabine "
            "homotetramer) verifies 11 KCNQ2 contacts including cross-subunit chain B Ile300 (90.9% "
            "KCNQ4 identity) vs XEN1101 3:1 heteromer 22BF (2.5 A; 9 KCNQ2 plus 4 KCNQ3 contacts) "
            "and the orthogonal 7CR1 VSD escape pocket, barring blanket KCNQ2/KCNQ4 exclusions. In "
            "ChEMBL, SYK/ZAP70 equilibrium Kd+Ki selectivity is 2/44 (4.55%) vs ATP-dependent IC50 "
            "35/160 (21.88%, 4.81x pooling inflation). Rodent Capn1 diverges at S209C/M260L/R347K "
            "(conserved in macaque; human CAPN2-selective NA-184 PMID:38429943), CypD S2 exo-site "
            "macrocycles bypass active-site homology (PMID:36163383), SCD5 is absent in rodents "
            "(Scd2 loss drives IRF3/IRF9 interferon PMID:36059459), VCP CB-5083 D2 selectivity "
            "(PMID:30591537) separates from PDE6 ocular toxicity (PMID:33931547), and RIPK1 remains "
            "closed post-HIMALAYA (PMID:42716044). "
            "(2) 62-Node Decoupled NPC/Chaperone Matrix: Separates 12/62 (19.4%) acute i3N FDR-lethal, "
            "7/62 (11.3%) AR Mendelian ablation liability, and 1/62 (1.6%) unexpressed KPNA7 "
            "(20/62 = 32.3% hard-closed) from 26/62 (41.9%) germline-discordant non-i3N-lethal nodes "
            "(including selinexor target XPO1, gnomAD v4.1.0 LOEUF 0.083), 7/62 moderate caution, and "
            "9/62 residual (DepMap/IMPC quarantining SEC13 and RANGAP1). Verifies human KPNA2 7N9H "
            "(P52292), full NUP214 PDB 5DIS contact span aa 1917-2026 (45 residues), TDP-43 RRM 4BS2 "
            "12-nt UG-RNA NMR (PMID:24240615) distinct from Clip34 (PMID:42096556), JRMS/KPNB1 "
            "(PMID:41549027), SFPQ (PMID:43155131), and KPT-276 dual doses (PMID:42709471: 15 uM acute "
            "HeLa vs 20 nM 35-day homozygous K181E/K181E organoids, 2 batches, no survival readout) "
            "alongside BIIB100 (NCT03945279, N=49, completed Jun 2021; program ended Jun 2022)."
        ),
        "portfolio_and_gate_consequence": (
            "Syncs EALS-006, EALS-014, EALS-020, EALS-030, and EALS-058 selectivity and essentiality "
            "guardrails, locking 5 net-new PMIDs and NCT03945279 (0 tier or historical archive table changes)."
        ),
        "primary_sources": (
            "NCT03945279;PMID:24240615;PMID:30591537;PMID:33931547;PMID:36059459;"
            "PMID:36163383;PMID:38429943;PMID:41549027;PMID:42096556;PMID:42709471;"
            "PMID:42716044;PMID:43155131"
        ),
        "verification_anchor": "RUN-P4-039",
    },
    {
        "update_id": "UPD-2026-12-16-04",
        "date_iso": "2026-12-16",
        "release_tag": "v2.12.10",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-001;EALS-002;EALS-024;EALS-030;EALS-053;EALS-057",
        "decision_impact": (
            "Locks KIF5A Exon-27 and SPAST domain-physics guardrails (reinforcing HDAC6 quarantine), "
            "refutes PXD062419 native CSF C3 (CO3) vs NEFL as a 97.87% ex-vivo C3f TIC-closure "
            "artifact, deduplicates axonal cleavage bonds (n=16), and bounds CSF and circulating "
            "metabolomics against NfL dominance (0 tier or frozen-CSV changes)."
        ),
        "headline": "KIF5A/SPAST Domain Physics & Living CSF Peptidomics / Circulating Metabolome Firewalls",
        "prior_state_or_assumption": (
            "Axonal transport motor-vs-tail mutations (KIF5A/SPAST), proteome-wide native CSF "
            "peptidomics (PXD062419) beyond STMN2, and recent ALS metabolomics/lipidomics MR "
            "cohorts had not been audited against raw pre-TIC LFQ intensities and physical bond deduplication."
        ),
        "new_evidence_or_revision": (
            "(1) KIF5A & SPAST Domain Physics: GENCODE v46 locks KIF5A Exon 27 at "
            "chr12:57,582,602-57,582,629(+) (28 nt; upstream c.2670del/c.2695del refute universal "
            "tail-motif retention; SPG10/CMT2 motor LoF pathology plus LOEUF 0.315 vs ALS tail GoF "
            "bars orthosteric pan-KIF5A ATPase inhibition; PMID:41836882, authorship erratum "
            "PMID:42495582). Human SPAST 6PEN (PMID:31767681) and Drosophila 6P07 (PMID:31285604, "
            "Table S1 erratum PMID:32203494) plus C448Y/S245X organoids (PMID:41739645, 100 uM "
            "Tubastatin A ~6,600x above cell-free HDAC6 IC50) reinforce the HDAC6 quarantine on EALS-053. "
            "(2) Native CSF Peptidomics & Circulating Metabolome Firewalls: Direct raw pre-TIC LFQ "
            "reanalysis of Muqaku 2025 PXD062419 (PMID:40681694, n=24 ALS vs 24 Con) shows within-ALS "
            "C3 (CO3) vs NEFL collapses completely (raw rho=-0.1617, p=0.4502) because 97.87% of C3 "
            "intensity is ex-vivo Factor I C3f (aa 1304-1320) tracking donor total-ion current "
            "(+0.6478), FIBA2 (+0.5791), and ALBU (+0.4617), barring native C3f as an orthogonal "
            "biomarker or complement-trial readout (EALS-024). Table EV2 contains 9/45 (20.0%) "
            "DCD/K1C9 hits (excluded from Muqaku's 8-peptide panel); deduplicating physical bond "
            "MAP1B:747 (n=16 unique axonal bonds; 0/16 Clopper-Pearson upper CI=20.59%; 0/6 passing "
            "BH-FDR < 0.05 vs same-protein non-significant sites, P1=K/R FDR=0.062) leaves axonal "
            "cleavage unproven alongside lysosomal CTSB/L/S TDP-43 clearance toxicity warnings. "
            "METABALS confirms NfL dominance (AUC=0.86, PMID:42207242); plasma lipidome PRS shows "
            "13 nominal acylcarnitines (0 FDR, PMID:42904859); and circulating plasma/serum "
            "metabolome MR separates Discovery (7 SNPs) from Validation (57 SNPs, PMID:41787388)."
        ),
        "portfolio_and_gate_consequence": (
            "Syncs EALS-001, EALS-002, EALS-024, EALS-030, EALS-053, and EALS-057 axonal-transport "
            "and native-CSF guardrails, locking 7 net-new PMIDs (0 tier or historical archive table changes)."
        ),
        "primary_sources": (
            "PMID:31285604;PMID:31767681;PMID:32203494;PMID:40681694;PMID:41739645;"
            "PMID:41787388;PMID:41836882;PMID:42207242;PMID:42495582;PMID:42904859"
        ),
        "verification_anchor": "RUN-P4-039",
    },
    {
        "update_id": "UPD-2026-12-16-05",
        "date_iso": "2026-12-16",
        "release_tag": "v2.12.10",
        "update_category": "CLINICAL_TRIAL",
        "affected_ids": "EALS-009;EALS-014;EALS-024;EALS-047;EALS-058",
        "decision_impact": (
            "Calibrates HEALEY Regimens A-G (N=1,373 unique; naive 3.142x shared-placebo trap, "
            "24-wk survival blindness, and Reg F/G serum-only NfL plateau) and decouples post-ALSpire "
            "upstream RBP essentiality across acute neuronal, proliferative, and adult-viable tiers "
            "(0 tier or frozen-CSV changes)."
        ),
        "headline": "HEALEY Regimens A-G Calibration, Shared-Placebo Bounds & Post-ALSpire RBP Essentiality",
        "prior_state_or_assumption": (
            "Cross-regimen HEALEY A-G shared-placebo mechanics, Regimen F/G blood-vs-CSF NfL "
            "reporting, ALSpire Part 1 vs delayed-start endpoints, and 4-axis essentiality across "
            "post-ALSpire TDP-43 RBP modifiers had not been unified."
        ),
        "new_evidence_or_revision": (
            "(1) HEALEY Regimens A-G Platform Calibration: Across 7 completed HEALEY regimens "
            "(NCT04297683, N=1,373 unique; N=2,309 including MERIDIAN NCT04579666, CHAMPION-ALS "
            "NCT04248465, HIMALAYA PMID:42716044, plus ADORE NCT05178810; Regimen D pridopidine "
            "subgroup erratum PMID:42799586), naive CT.gov summation inflates shared placebos 3.142x "
            "(1,081/344), though Cohort 2 (Regimen F NCT05740813 N=310 and Regimen G NCT05842941 "
            "N=249, PMID:42771346) borrowed only concurrent Cohort 2 placebos (90.65% F/G overlap). "
            "24-week survival is underpowered (MDE HR <= 0.135-0.274 vs MERIDIAN 0.486) with active "
            "excess dropout (CMH OR=1.685, p=0.0129) and SAEs (OR=1.576). Regimen F 120 vs 240 mg "
            "serum NfL (ln-ratio +0.086 vs +0.067, Z=0.439, p=0.6604) forms a consistent +7-9% "
            "exploratory plateau (Regimen G Methods notes optional Week-24 CSF NfL Simoa, with zero "
            "numeric CSF NfL posted in main Results or CT.gov). "
            "(2) Post-ALSpire RBP Essentiality: Segregates ALSpire (NCT04494256) Part 1 double-blind "
            "Day 169/175 plasma NfL (GMR 1.06 n=39 vs 1.10 n=24) from Integrated Part 1+2 Day-281 "
            "delayed-start outcomes (ALSFRS-R -0.2 p=0.9203, SVC -0.1 p=0.9924, NfL GMR 1.06 vs 1.06). "
            "Decouples upstream modifiers into acute neuronal+pan-essential (SYF2 6ID1 PMID:30728453, "
            "PABPC1, SRSF7 constrained gnomAD v4.1.0/v4.1.1 LOEUF 0.545/0.548 < 0.60), systemic "
            "oncology liabilities (PRMT1 GSK3368715 NCT03666988 thromboembolism/intracranial "
            "hemorrhage, PRMT5, HNRNPK), and adult-viable/developmental-only (ATXN2 [germline "
            "LOEUF 0.319/0.351 < 0.60], G3BP1, G3BP2 MRT-5702 9OS2 PMID:41559416 vs IMPC tm1a "
            "lethality and G3BP1/2 stress-granule pincer PMID:34115105)."
        ),
        "portfolio_and_gate_consequence": (
            "Syncs EALS-009, EALS-014, EALS-024, EALS-047, and EALS-058 trial-design and RBP "
            "essentiality guardrails, locking 3 net-new PMIDs and NCT03666988 (0 tier or historical "
            "archive table changes)."
        ),
        "primary_sources": (
            "NCT03666988;NCT04248465;NCT04297683;NCT04494256;NCT04579666;NCT05178810;"
            "NCT05740813;NCT05842941;PMID:30728453;PMID:34115105;PMID:41559416;"
            "PMID:42716044;PMID:42771346;PMID:42799586"
        ),
        "verification_anchor": "RUN-P4-039",
    },
    {
        "update_id": "UPD-2026-12-16-06",
        "date_iso": "2026-12-16",
        "release_tag": "v2.12.10",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-001;EALS-014;EALS-021;EALS-056",
        "decision_impact": (
            "Scopes ANXA11 fibril pathology across FTLD Type C, FTLD-PLS, FTLD-ALS, and pure ALS, "
            "keeps partial ANXA11 lowering and unvalidated RBP/chaperone stabilization pockets "
            "unproven rather than excluded, separates TDP-43 WT 4Y0F vs D169G 4Y00, and cross-links "
            "ORARIALS-01, CARDINALS, and IFB-088 (0 tier or frozen-CSV changes)."
        ),
        "headline": "ANXA11 Subtype Boundaries, TDP-43/RBP Stabilization Bounds & Failed-Trial Comparators",
        "prior_state_or_assumption": (
            "Ex vivo FTLD-TDP Type C ANXA11 heteromeric amyloid structures, non-inhibitory RBP/TDP-43 "
            "stabilization interfaces, and proteostasis trial comparators (ORARIALS-01, CARDINALS, "
            "IFB-088) had not been integrated with subtype-specific neuropathology and pocket-grid bounds."
        ),
        "new_evidence_or_revision": (
            "(1) ANXA11 Subtypes & TDP-43/RBP Stabilization Bounds: Cryo-EM FTLD-TDP Type C "
            "TDP-43-ANXA11 filaments (9FOF/9FOR, PMID:39260416) differ from mature sporadic ALS "
            "Type B (7PY2, 1-3% pure-ALS ANXA11+), yet Ghayal 2025 (PMID:41225259: 38/40 [95%] "
            "FTLD-PLS with 84% Type B/unclassifiable; 8/41 [20%] FTLD-ALS) and Tarutani 2026 "
            "(PMID:41486180, Type A PLS-TDP) show ANXA11 co-aggregates outside Type C. Natera-de "
            "Benito 2023 (PMID:36651622) anchors ANXA11 p.Asp40Ile childhood-onset OPMD myopathy, "
            "while ANXA11 heterozygous LoF tolerance (gnomAD v4.1.0 LOEUF 1.086, v4.1.1 1.098, "
            "pLI ~0; ANXA7 1.055/1.061) leaves partial (~50%) pan-ANXA11 lowering unproven rather "
            "than excluded. Chiang 2016 (PMID:26883171) separates TDP-43 RRM1 WT 4Y0F from D169G "
            "mutant 4Y00; quarantining an unvalidated 0/2 apo pocket grid leaves non-inhibitory "
            "stabilization space (SFPQ-NONO, UPF1, MATR3, DNAJC7, TDP-43 NTD allosteric modulator "
            "nTRD22 PMID:33044808) strictly unproven, while Clip34 (PMID:42096556) requires an "
            "endogenous UNC13A splicing competition guardrail. "
            "(2) Proteostasis Clinical Trial Comparators: Cross-links failed Phase 3 ORARIALS-01 "
            "arimoclomol (NCT03491462, N=245, null primary efficacy, EALS-056), failed Phase 2 "
            "CARDINALS utreloxastat (NCT05349721, N=336), and exploratory safety study IFB-088 "
            "(NCT05508074, N=51/41, PMID:43152665, EALS-021 and EALS-056, noting baseline imbalance "
            "and 2 unexplained sudden deaths)."
        ),
        "portfolio_and_gate_consequence": (
            "Syncs EALS-001, EALS-014, EALS-021, and EALS-056 structural and proteostasis-trial "
            "guardrails, locking 5 net-new PMIDs and NCT03491462 (0 tier or historical archive table changes)."
        ),
        "primary_sources": (
            "NCT03491462;NCT05349721;NCT05508074;PMID:26883171;PMID:33044808;PMID:36651622;"
            "PMID:39260416;PMID:41225259;PMID:41486180;PMID:42096556;PMID:43152665"
        ),
        "verification_anchor": "RUN-P4-039",
    },
    {
        "update_id": "UPD-2026-12-16-07",
        "date_iso": "2026-12-16",
        "release_tag": "v2.12.10",
        "update_category": "CLINICAL_TRIAL",
        "affected_ids": "EALS-001;EALS-002;EALS-006;EALS-017;EALS-020",
        "decision_impact": (
            "Logs the AL001 INFRONT-3 Sortilin-blockade compartment trap (plasma PGRN 2.645x vs "
            "CDR-FTLD-SB +1.509 worse; spinal non-MN mRNA proxy 0.5774x, cortical unproven) and "
            "closes first-generation oral U1 snRNP nGA/GU splice glues on flagship ALS loci (0/8) "
            "under Evrysdi/VIBRANT-HD bounds (0 tier or frozen-CSV changes)."
        ),
        "headline": "Sortilin-Blockade Compartment Trap & Oral U1 snRNP 5'SS Splice-Glue Ceiling",
        "prior_state_or_assumption": (
            "AL001 INFRONT-3 Phase 3 FTD-GRN clinical futility despite robust plasma and CSF "
            "progranulin elevation, spinal vs cortical Sortilin bypass stoichiometry, and "
            "first-generation oral U1 snRNP 5'SS splice-glue activity across TDP-43 cryptic exons had not been quantified."
        ),
        "new_evidence_or_revision": (
            "(1) Sortilin-Blockade Compartment Trap: In FTD-GRN (Type A != sporadic ALS Type B), "
            "INFRONT-3 AL001 latozinemab (NCT04374136, N=119, PMID:42934864) sustained plasma "
            "(2.645x, 2.351-2.976, p<0.0001) and CSF PGRN elevation yet failed Week-96 CDR-FTLD-SB "
            "(AL001 minus placebo +1.509 [higher = worse], p=0.2278; attrition 29/63 [46.0%] vs "
            "11/39 [28.2%]; CGI-S +1.593 n=36 vs +1.450 n=28) without brain/CSF granulin or BMP "
            "readouts. Separately, AL001 C9orf72-ALS (NCT05053035, N=5, protocol redesign) and "
            "distinct intracellular gene-therapy PBFT02 ICM AAV1-GRN (NCT04747431, N=30, strategic "
            "resourcing unrelated to safety/efficacy) were terminated. Yadav 2023 spinal non-MN "
            "interneurons (mRNA proxy != surface flux) yield SORT1/(IGF2R+LRP1)=0.5774x excluding "
            "biosynthetic M6PR (PMID:26370502), 82.90% oligo SORT1 share, and 4.06x microglial GRN "
            "(spinal alpha-MN and cortical pyramidal stoichiometry remain unproven). "
            "(2) Oral U1 snRNP 5'SS Splice-Glue Ceiling: Across NMR/mechanistic structures "
            "(8R62/8R63/8CF2 PMID:38554107; 6HMO PMID:31636429; PMID:39389991; PMID:42463664), "
            "first-generation oral nGA/GU glues (risdiplam, branaplam, votoplam) hit 0/8 flagship "
            "ALS loci (STMN2, UNC13A, KCNQ2) and 0/78 Brown 2022 novel exon-skipping MANE exons "
            "(3/320 annotated skips; PAN2 81.76% baseline reaches 99.06% = 94.85% max rescue at "
            "100 nM branaplam). Exact cryptic novel-donor overlap is limited to SETD5 (95.1x HTT "
            "branaplam EC30=15.28 nM) and ADGRL1 (14.7x HTT), far above Evrysdi 5 mg QD human "
            "plasma Cavg,u=23.63 nM (50.8-152.3x below 1.2-3.6 uM nominal cellular exposure). "
            "VIBRANT-HD (NCT05111249, PMID:41491108) halted for p53/BBC3 neuropathy (PMID:40343270), "
            "NMR tool compound SMN-CY (PDB 8CF2) triggers azine alpha-CH and heteroaryl-anilide "
            "alerts, and Lenkeit 2026 (PMID:42401536) maps small-molecule risdiplam/branaplam "
            "specificity while showing reprogramming required manipulating U1 snRNA."
        ),
        "portfolio_and_gate_consequence": (
            "Syncs EALS-001, EALS-002, EALS-006, EALS-017, and EALS-020 delivery and lysosomal "
            "trafficking guardrails, locking 5 net-new PMIDs, NCT05111249, and 3 refreshed NCTs "
            "(0 tier or historical archive table changes)."
        ),
        "primary_sources": (
            "NCT04374136;NCT04747431;NCT05053035;NCT05111249;PMID:26370502;PMID:31636429;"
            "PMID:38554107;PMID:39389991;PMID:40343270;PMID:41491108;PMID:42401536;"
            "PMID:42463664;PMID:42934864"
        ),
        "verification_anchor": "RUN-P4-039",
    },
]
