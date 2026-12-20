"""Deterministic helpers for Phase 4 unified 62-candidate portfolio & 35-interval cis-regulatory synthesis."""
from __future__ import annotations

import hashlib
from pathlib import Path

from carbon_als.accessions import legacy_to_accession

PROMOTED_LEADS: dict[str, tuple[int, str]] = {
    "C001": (2, "chr19:17642537-17642554(-)"),
    "C002": (2, "chr8:79616829-79616846(+)"),
    "C006": (5, "chr20:63442048-63442065(-)"),
    "C022": (1, "chr2:219285574-219285591(+)"),
    "DN-01": (2, "chr2:241668970-241668987(+)"),
    "DN-02": (1, "chr3:124701092-124701109(+)"),
    "DN-03": (1, "chr20:42099262-42099281(-)"),
    "DN-04": (1, "chr19:3278299-3278318(+)"),
    "DN-06": (1, "chr10:3099792-3099811(+)"),
    "DN-07": (3, "chr2:3457781-3457800(+)"),
    "DN-08": (3, "chrX:47631600-47631618(-)"),
    "DN-09": (1, "chr18:4147659-4147676(-)"),
}

TIER_ORDER = {
    "TIER_1_ACTIONABLE_NOW": 1,
    "TIER_2_FOCUSED_GATE_FIRST": 2,
    "TIER_3_EXPLORATORY_DISCOVERY": 3,
    "TIER_4_PARKED_INSUFFICIENT_EVIDENCE": 4,
    "COMPANION_PROTOCOL_ONLY": 5,
    "BIOMARKER_BENCHMARK_ONLY": 6,
    "DROPPED_FALSIFIED_EXCLUDED": 7,
}

EVIDENCE_BASIS_ORDER = {
    "MEASURED_HUMAN_GENETICS_AND_PATHOLOGY": 1,
    "MEASURED_HUMAN_RCT_OR_CLINICAL_TRIAL": 2,
    "MEASURED_HUMAN_TDP43_PATHOLOGY_AND_RESCUE": 3,
    "MEASURED_HUMAN_RCT_SUBGROUP": 4,
    "MEASURED_C9FTD_FRACTION_PROTEOMICS": 5,
    "MEASURED_HUMAN_SPATIAL_OR_SNRNA": 5,
    "MEASURED_HUMAN_CSF_PROTEOMICS": 6,
    "MEASURED_HUMAN_POSTMORTEM_SPLICING_AND_IN_VITRO_PROTEIN": 7,
    "MEASURED_HUMAN_PK_AND_SAFETY": 8,
    "MEASURED_HUMAN_PK_AND_IPSC_SCREEN": 8,
    "MEASURED_HUMAN_BULK_RNA_AND_PRECLINICAL_RESCUE": 9,
    "MEASURED_HUMAN_BULK_RNA_AND_IN_VITRO_SPLICING": 9,
    "PROTOCOL_STAGE_GATING_ONLY": 10,
}

DROP_MODEL_PRIOR_MAP: dict[str, str] = {
    "C013": "COARSE_PRIOR_ONLY:Pgp_BCRP_effluxed_Kpuu_le_1_unbound_human_CNS_peak_15_to_30nM_from_NDA020599_Cu_plasma_22.2_to_29.6nM",
    "C009": "COARSE_PRIOR_ONLY:Modeled_Kpuu_0.65_on_FDA_fup_0.05_to_0.11",
    "C011": "COARSE_PRIOR_ONLY:OAT3_MRP4_efflux_Kpuu_lt_0.05_on_NDA016273_fup",
    "C021": "COARSE_PRIOR_ONLY:Modeled_fup_and_Kpuu_beyond_measured_35.2_to_61.0nM_total_plasma_Cmax",
    "S03": "COARSE_PRIOR_ONLY:Anionic_MPA_efflux_Kpuu_on_NDA050722_fup_0.03",
    "S04": "COARSE_PRIOR_ONLY:Passive_Kpuu_le_1_and_CAD_lysosomal_partitioning_on_NDA021807_fup",
    "S05": "COARSE_PRIOR_ONLY:Pgp_attenuated_Kpuu_on_NDA213969_fup_le_0.01",
}

DROP_EPISTEMIC_ORDER: dict[str, int] = {
    "FALSIFIED_CLINICAL": 1,
    "FALSIFIED_PK_SAFETY": 2,
    "DEPRIORITIZED_TESTED_REGIMEN": 3,
    "ARTIFACT_CONFOUNDED": 4,
}

CROWDING_CLASS_MAP: dict[str, str] = {
    "S06": "4 Clinical Molecules (5 Ph1/2 Trials incl. NB-9402 HV) + ASHA-624 Preclinical",
    "C006": "0 ASO Trials (WO2023102548A1 · WO2024206195A1 · 2 Kv7 Openers)",
    "S07": "ILTOO ILT-101 Licensed (WO2021176044A1) · COYA 302 Ph2/3",
    "C001": "2 Clinical ASOs (4 Protocols) + Dual AAV-U7",
    "C002": "2 Clinical STMN2 ASOs (QRL-201 CONQUR IND + BIIB147 HORIZON Ph1/2) + Dual AAV-U7",
    "C007": "0 ALS Trials (US20240376452A1 · WO2024246589A1)",
    "DN-01": "0 Active ALS Trials (Preclinical ASO 3J)",
    "DN-04": "0 Active ALS Trials (WO2023237638A1 SEQ 451/463)",
    "DN-02": "Stanford S25-325 / Trace Preclinical ASO (0 Trials)",
    "DN-05": "0 Active ALS Trials",
    "C022": "0 Active ALS Trials",
    "C015": "0 Clinical Ligands",
    "C023": "0 Clinical Ligands",
    "C014": "IND-Enabling CHMP7 ASO (Ionis/JHU WO2022072787A1)",
    "S09": "HEALEY Ph2/3 Selected (Ph2a C9 NCT04993755)",
    "C018": "IV C1q Ph2a NCT04569435 · Ph3 Ocular Fab ANX007",
    "C019": "Oral Baricitinib Excluded (PK/VTE) · Brain-Penetrant JAK1/TYK2 (BHV-8000 PD-Only, 0 ALS Trials as of Dec 2026)",
    "C020": "Ph2a C9 PD+ / NfL+ · VRG50635 Halted (Pulsed Untested)",
    "C021": "Exploratory Bulbar Ph2 Completed (NCT05508074, PMID:43152665; CSF PK Unmeasured)",
    "S02": "Discontinued (Ph2/3 Unreported)",
    "DN-14": "N=8 ALS Single-Dose Ph1b Done (ACTRN12622000927729)",
    "DN-17": "1 Combo Ph2 (NAC+EH301 NCT07414212)",
    "DN-19": "0 Concurrent-Placebo sALS Trials",
    "C005": "N/A (Functional Calibrator)",
    "C013": "N/A (SOC / PD Benchmark)",
    "S08": "N/A (SOC / PD Benchmark)",
    "C003": "Withdrawn (QRL-101: 6 Phase 1 trials completed as of Dec 2026)",
    "C017": "N/A (Candidate CSF Staging / PD Panel)",
    "DN-10": "N/A (Candidate CSF Marker)",
    "DN-11": "N/A (Candidate CSF Marker)",
    "DN-12": "N/A (Candidate CSF Marker)",
    "L01": "0 CNS Trials (VENT-03 Lupus Ph2a · Preclinical TDI-6570)",
    "L02": "0 ALS Trials (0 Claims in WO2023237638A1 / WO2023222858A1)",
    "L03": "0 Chemical-SSO Trials (U7 Genus-Listed in WO2023237638A1)",
    "L04": "0 Active ALS Trials",
    "L05": "0 Active ALS Trials",
    "L06": "0 Direct ALS Trials (HIMALAYA RIPK1i Terminated)",
    "L07": "0 ALS Trials (KER-0193 FXS Ph1 Done)",
    "L08": "0 ALS Trials (Roche WO2023104693/WO2023222858A1 & UCL WO2023237638A1)",
    "L09": "0 ALS Trials (UCL WO2023237638A1 U7 Prior Art)",
    "L10": "0 ALS Trials (Preclinical PD Agonist Precedent; Tier 4 Parked)",
}

WHITESPACE_ORDER: dict[str, int] = {
    "OPEN_WHITESPACE": 1,
    "PRECLINICAL_IP_OR_NON_ALS_PRECEDENT": 2,
    "NEW_MODALITY_ON_CLINICAL_TARGET": 3,
    "ACTIVE_CLINICAL_OR_REPURPOSED": 4,
    "NON_THERAPEUTIC_OR_EXCLUDED": 5,
}

# Declarative clinical & patent whitespace band for active therapeutic hypotheses (Tier 1-4).
# Cross-checked deterministically against clinical_trials_ledger.csv & CROWDING_CLASS_MAP by phase4_gates.py.
WHITESPACE_TIER_BY_PID: dict[str, str] = {
    # Band 1: Open Whitespace (0 clinical precedent on target in any disease & 0 patent/preclinical drug preemption)
    "C015": "OPEN_WHITESPACE",
    "C016": "OPEN_WHITESPACE",
    "C022": "OPEN_WHITESPACE",
    "C023": "OPEN_WHITESPACE",
    "DN-03": "OPEN_WHITESPACE",
    "DN-05": "OPEN_WHITESPACE",
    "DN-06": "OPEN_WHITESPACE",
    "DN-07": "OPEN_WHITESPACE",
    "DN-08": "OPEN_WHITESPACE",
    "DN-09": "OPEN_WHITESPACE",
    "L02": "OPEN_WHITESPACE",
    "L04": "OPEN_WHITESPACE",
    "L05": "OPEN_WHITESPACE",
    "L06": "OPEN_WHITESPACE",
    # Band 2: Preclinical IP or Non-ALS Clinical Precedent (0 ALS clinical trials on target)
    "C007": "PRECLINICAL_IP_OR_NON_ALS_PRECEDENT",
    "C014": "PRECLINICAL_IP_OR_NON_ALS_PRECEDENT",
    "DN-01": "PRECLINICAL_IP_OR_NON_ALS_PRECEDENT",
    "DN-02": "PRECLINICAL_IP_OR_NON_ALS_PRECEDENT",
    "DN-04": "PRECLINICAL_IP_OR_NON_ALS_PRECEDENT",
    "L01": "PRECLINICAL_IP_OR_NON_ALS_PRECEDENT",
    "L03": "PRECLINICAL_IP_OR_NON_ALS_PRECEDENT",
    "L07": "PRECLINICAL_IP_OR_NON_ALS_PRECEDENT",
    "L08": "PRECLINICAL_IP_OR_NON_ALS_PRECEDENT",
    "L09": "PRECLINICAL_IP_OR_NON_ALS_PRECEDENT",
    "L10": "PRECLINICAL_IP_OR_NON_ALS_PRECEDENT",
    # Band 3: New Modality / Route on a Clinically Active Target (0 clinical trials in this modality)
    "C006": "NEW_MODALITY_ON_CLINICAL_TARGET",
    "C018": "NEW_MODALITY_ON_CLINICAL_TARGET",
    "C019": "NEW_MODALITY_ON_CLINICAL_TARGET",
    "S06": "NEW_MODALITY_ON_CLINICAL_TARGET",
    # Band 4: Clinical Active / Repurposed (same target + modality in ALS trials or clinical repurposing)
    "C001": "ACTIVE_CLINICAL_OR_REPURPOSED",
    "C002": "ACTIVE_CLINICAL_OR_REPURPOSED",
    "C020": "ACTIVE_CLINICAL_OR_REPURPOSED",
    "C021": "ACTIVE_CLINICAL_OR_REPURPOSED",
    "DN-14": "ACTIVE_CLINICAL_OR_REPURPOSED",
    "DN-17": "ACTIVE_CLINICAL_OR_REPURPOSED",
    "DN-19": "ACTIVE_CLINICAL_OR_REPURPOSED",
    "S02": "ACTIVE_CLINICAL_OR_REPURPOSED",
    "S07": "ACTIVE_CLINICAL_OR_REPURPOSED",
    "S09": "ACTIVE_CLINICAL_OR_REPURPOSED",
}

EXPLORE_BENCHMARK_SPECS: dict[str, tuple[str, str, str, str, int, str]] = {
    "C013": ("BENCHMARK_DRUG", "Oral_Riluzole_50mg_BID_NaV1_6_Persistent_INaP_Positive_Benchmark", "CLINICAL_PROTOCOL_STANDARDIZATION", "MEASURED_HUMAN_RCT_OR_CLINICAL_TRIAL", 0, "NONE"),
    "S08": ("BENCHMARK_DRUG", "Intramuscular_50mg_Methylcobalamin_Rozebalamin_Japan_MHLW_SOC_Benchmark", "CLINICAL_PROTOCOL_STANDARDIZATION", "MEASURED_HUMAN_RCT_OR_CLINICAL_TRIAL", 0, "NONE"),
    "C003": ("BENCHMARK_DRUG", "Withdrawn_Ezogabine_Kv7_2_7_3_Cortical_TMS_SICI_and_SDTC_PD_Calibrator", "CLINICAL_PROTOCOL_STANDARDIZATION", "MEASURED_HUMAN_RCT_OR_CLINICAL_TRIAL", 0, "NONE"),
    "C017": ("BIOMARKER_CSF", "Living_CSF_rs3831317_Adjusted_CHIT1_GPNMB_CHI3L1_CHI3L2_Candidate_Staging_and_Glia_Panel", "TRANSLATIONAL_BIOMARKER_OR_PH1B_PKPD_GATE", "MEASURED_HUMAN_CSF_PROTEOMICS", 1, "PROSPECTIVE_LONGITUDINAL_PD_SLOPE_CALIBRATION_UNDER_RS3831317_GENOTYPING"),
}

PHASE3A_NEXT_TEST_OVERRIDES: dict[str, str] = {
    "C006": (
        "(1) Execute a fresh dense (>=50-oligo 1-nt-stepped 18-22 nt) Stage 1 Intron-4/Exon-5/Intron-5 2'-O-MOE mixed-PO/PS exon-inclusion microwalk across graded (30%/60%/90%) TDP-43-CRISPRi human iPSC-MNs and TDP-43-intact WT neurons (PV+ cortical interneurons [DEE7 guard], oculomotor MNs, primary human DRGs) benchmarked directly against Joseph et al. 2025's functional rescue oligo smKCNQ2 (ASO2, PMID:41174170; Northwestern/UMass WO2024206195A1), because the v2.1 GENCODE v46 + AlphaGenome audit retired all 3 initial exploratory KCNQ2 windows from promoted-lead status (0 active promoted leads): #3 chr20:63442302-63442319(-) downgraded to Fail due to 1 exact 0-mm pre-mRNA hit in PPA2 (dSS=3,142 bp) plus 3/3 WT AlphaGenome 131-kb SPLICE_JUNCTIONS Intron-5 ISE hazard ([MODEL_PRIOR] all 3 substitutions at 63442302 increase predicted WT Exon 4-6 skip junction score +16.2% to +89.2% relative over ~3.0% WT baseline [ref 0.163 -> alt 0.269-0.308], canonical inclusion -3.5% to -4.0%, flanking 63442299 3 bp outside #3 reaching +56.9% to +188.2% rel / +2.78 pp dPSI; inside SEQ IDs 758/759 of WO2023102548A1); #1 Intron-4 UG8 chr20:63442595-63442616(-) downgraded to Fail due to 14 unique protein-coding genes carrying 0-mm hits to its 18-nt UG8 sub-cores (including KIF1A, DLGAP1, ZFAT, SORCS2, RRM2, CACNG2, plus non-constrained GPR156, and 1 Kozareva core TDP-43 CLIP footprint; inside SEQ ID 465 / 17/22 overlap with SEQ ID 460 in WO2023102548A1); and #2 chr20:63442565-63442582(-) remains Warn due to a PTCH1 1-nt bulge + 2 core CLIP footprints; "
        "(2) Pair Ca2+/Mg2+-formulated Ca2+-oscillation/TLR9/DRG acute neurotox counter-screens against Kv7 openers (PDB 7CR2 Trp236 surface-density ceiling) with NHP cervical (C3-C5 phrenic) and motor-cortex (BA4 Betz) biodistribution/EC80 bridging (explicitly testing whether <=3 mg lumbar IT reaches BA4 Layer V against caudorostral dilution) and ICH M3(R2) single-entity GLP IT tox; "
        "(3) Gate Stage 2 21 CFR 300.50 genotype-stratified 2-plex vs 3-plex testing on EALS-005 cortical TMS SICI (<=5.5% RMT, PMID:42592079) + axonal SDTC + CSF NPTX2 target engagement and a hypothetical multiplex polyanion/DRG mass ceiling of EC80<=3 mg/strand (6 mg 2-plex to 9.0 mg 3-plex Q8W-Q12W, informed by unposted ANQUR sponsor interim 3 mg vs 10 mg pNfH dissociation while noting single-agent nusinersen 12-50 mg PMID:41634391 & tofersen 100 mg PMID:36129998 tolerate higher single-ASO IT masses and reclassifying unvalidated 24-48 mg 3-plex loads as a radiculotoxicity hazard)."
    ),
    "C001": (
        "(1) Advance promoted lead UNC13A #2 chr19:17642537-17642554(-) (Caution status triggered by 4 two-mismatch pre-mRNA gene hits within 25 bp of a splice site under the harmonized zero-hit <=25-bp 2-mismatch rule: 0 exact 0-mm, 0 spliced 1-mm/wobble, 0 <=50-bp splice-site 1-mm/wobble, 2 unrestricted sense pre-mRNA 1-mm genes, and 0 bulge/18-nt sub-core hits; disclosed inside Stanford WO2022216759A1 / CA3213590A1 Table 7B ASO-121 & US20240301415A1 Compound 1616106 SEQ ID 86; superseding #1 chr19:17642546-17642563(-) [sp1=1, 50bp-SS 1mm=1], verifying zero cryptic shunting to the 50-bp upstream 178-bp 3'SS chr19:17642591 PMID:35197626) through sponsor-owned ICH M3(R2) single-entity GLP IT tox and NHP cervical (C3-C5 phrenic) + BA4 Betz splice-rescue EC80 bridging (anchoring to measured human cortical/spinal synaptic rescue in Keuss et al. 2026 Nature PMID:43015463, 10.1038/s41586-026-11256-2, which tested discrete ~30% and >50% cortical ASO rescue while citing the <30% deficit threshold from prior primary mouse-culture work [Zarebidaki 2020; Asadollahi 2025]; accounting for persistent TDP-43 Intron-31 retention dPSI=+0.3543 [source MAJIQ 'FDR'=1.82e-15], whose local-LSV ratio calculation [0.461/0.791=58.3%, (1-0.444)/(1-0.097)=61.6% under LSV independence; 46.1-55.6% raw KD PSI] models an Intron-20-only mRNA ceiling; testing <=3 mg lumbar-to-BA4 rostral delivery; zero 21 CFR 312.23(b) right of reference to LY4256984/TRCN-1023); "
        "(2) Validate 3-layer Phase 1b PK/TE/PD: strand-specific CSF PK, L1CAM+/ATP1A3+ neuron-derived EV pre-amplified dPCR/Nanopore (adhering to ISEV CSF EV reproducibility controls PMID:38158550, since unfractionated CSF EVs sit in a low-copy Poisson-limited late-Cq regime) + CSF synaptic secretome (NPTX2/VGF/SNAP25) TE, and >=16-24 wk post-loading CSF pNfH/NfL PD (accounting for ANQUR NCT05633459 completed DRF 3 mg -46% vs baseline & 10 mg ~5% CSF pNfH dissociation plus ongoing OLE Day-421 10 mg-to-3 mg -36% plasma NfL vs baseline [n=5 completers; carryover/lag unisolated] ahead of pivotal CONQUR); "
        "(3) Execute Stage 2 21 CFR 300.50 genotype-stratified 2-plex vs 3-plex testing across rs12973192/rs12608932 genotypes (noting Chi et al. 2024 Les Turner Poster 24 3-gene SNA proposal; targeting a multiplex polyanion/DRG margin of EC80<=3 mg/strand = 6-9.0 mg total Q8W-Q12W vs unvalidated 24-48 mg polyanion hazard, while noting single-agent nusinersen 12-50 mg PMID:41634391 & tofersen 100 mg PMID:36129998 precedents and <1-2% endosomal-escape competition)."
    ),
    "C002": (
        "(1) Advance promoted lead STMN2 #2 chr8:79616829-79616846(+) (Caution status triggered by 2 two-mismatch pre-mRNA gene hits within 25 bp of a splice site under the harmonized zero-hit <=25-bp 2-mismatch rule: 0 exact 0-mm, 0 spliced 1-mm/wobble, 0 <=50-bp splice-site 1-mm/wobble, 0 unrestricted sense pre-mRNA 1-mm genes, and 0 bulge/18-nt sub-core hits; +8..+25 bp epistatically suppressing cryptic 3'SS & premature polyadenylation per Baughn et al. 2023 PMID:36927019, modeled Tm_phys~64C; QurAlis WO2020247419A2 / Harvard-UMass WO2021195446A2 / WO2023102242A2; superseding #1 chr8:79616819-79616836(+) [50bp-SS 1mm=1, wob_50=1]) through sponsor-owned ICH M3(R2) single-entity GLP IT tox and NHP cervical (C3-C5) + BA4 Betz full-length vs polyadenylated tSTMN2 EC80 bridging (evaluating <=3 mg lumbar-to-BA4 rostral delivery; zero 21 CFR 312.23(b) right of reference to QRL-201/BIIB147); "
        "(2) Validate 3-layer Phase 1b PK/TE/PD: strand-specific CSF PK, L1CAM+/ATP1A3+ NDEV pre-amplified tSTMN2 dPCR/Nanopore + ultrasensitive soluble SCG10 TE, and >=16-24 wk post-loading CSF pNfH/NfL PD (accounting for QRL-201 ANQUR NCT05633459 completed N=52 DRF 3 mg Day-197 -46% vs baseline & 10 mg ~5% CSF pNfH dissociation, March 2026 Day-169 post-hoc top-NfL-tertile interim [n=12 vs 4] vs. Nov 2026 Day-253 sporadic DRF mITT N=36 placebo attrition [13/14 active vs 6/10 placebo observed; 40-50% placebo discontinuation; 3 mg 36% to 29%], plus ongoing N=41 3 mg OLE plasma NfL (former 3 mg Day-337 -18% vs baseline [p<0.01] and -31% vs placebo [p=0.069], n=6; former 10 mg Day-421 -36% vs baseline [p=0.01], n=5; 52 MAD and 41 OLE participants with unisolated washout/carryover and uncalculable overall dropout without consort flow) ahead of pivotal CONQUR IND); "
        "(3) Gate Stage 2 21 CFR 300.50 genotype-stratified 2-plex vs 3-plex uptake/Ca2+/DRG safety (multiplex polyanion/DRG margin target EC80<=3 mg/strand = 6-9.0 mg total vs unvalidated 24-48 mg hazard, noting single-agent Spinraza 12-50 mg PMID:41634391 & Tofersen 100 mg PMID:36129998 precedents) and parallel oral SARM1 T-lock combination (bracketing 1.0x parallel Bliss survival additivity per Krus 2022 PMID:35767949 & Matson & Holzbaur 2026 10.64898/2026.11.07.764673 [PREPRINT] to ~2-7x [med ~3x] NMNAT2-transport-coupled MWC bounds per Beccari 2025 PMID:40392845 [MODEL_PRIOR])."
    ),
    "S07": (
        "(1) Complete pre-Phase-3 CLSI EP09c (N>=40 paired ALS CSFs spanning the measuring interval) Passing-Bablok analytical bridging from MIROCALS BioVendor ELISA CSF pNfH (~79th percentile, <=3,700 pg/mL: unadjusted ITT HR=0.81 p=0.33, reference-conditional interaction-model adj HR=0.32 p=0.0070 [int p=0.0011]; cutoffs described via the published supplementary appendix baseline distribution split and 2024 patent WO2024121173A1 iterative survival exploration: n=173/220 randomized [78.6% LP; 173/304 = 56.9% of all 304 screened, i.e., screened participants randomized with baseline CSF pNfH <=3,700 pg/mL; n=19 <750 LLOQ with 0 deaths + n=154 750-3,700 HR=0.52 p=0.016], pooled HR=0.57 p=0.037 vs >3,700 n=47 [33/90 deaths] HR=1.37 p=0.38; ALSFRS-R slope interaction F=3.95 p=0.048, PMID:40354799) to automated CLIA immunoassays (Ella/Euroimmun/Simoa/MSD; resolving ~1.8x-4.5x inter-platform calibrator offsets, PMID:31251725, PMID:29054919; cf. MSD ECLIA cited in Al Khleifat et al. 2026 J Neurol PMID:42836993 where TRICALS shares r^2=12.7% with CSF pNfH and nested pNfH x trt dChi2=14.24 vs TRICALS x trt dChi2=4.76), plus paired immunoassay validation before substituting blood NfL or pNfH for CSF pNfH (noting Trautwig 2025 PMC12082929 tryptic CSF MS NEFL-NEFH r=0.278 across n=77 DIA / n=51 overlapping Emory TMT vs clinical immunoassay serum NfL-CSF pNfH rho=0.64-0.71 PMID:38683209 and serum NfL outperforming serum pNfH on ALSFRS-R slope PMID:32385188; post-hoc NX210c SEALS NCT06365216 NfL<=95 pg/mL p=0.062); "
        "(2) Treat Phase 2/3 ALSTARS (NCT07161999, N=137 sponsor-reported enrolled [ClinicalTrials.gov lists N=120 estimated as of Dec 2026], prospectively stratified across 3 baseline serum NfL tiers on 24-wk ALSFRS-R) as mechanistically distinct because COYA 302 pairs 1 MIU rhIL-2 with 125 mg CTLA4-Ig (q14d synchronous Regimen 2 PMID:38915796 vs q28d staggered Regimen 1; <0.5% BBB entry, CD28 blockade PMID:30683697/PMID:36920087 vs IL-2 STAT5 rescue PMID:42086904; note MIROCALS sustained Day-112 trough Tregs p<0.0001 and plasma CCL2 p<0.05 [p<0.0001 at Days 8 & 120] across a 23-d IL-2-free cycle) without baseline CSF pNfH exclusion or a single-agent IL-2 comparator arm; "
        "(3) Execute an event-driven biomarker-enriched Phase 3 ALS survival RCT powered for 247 deaths at assumed true HR=0.70 (80% two-sided alpha=0.05 superiority power, critical boundary HR_crit=0.779 [50% probability of observed HR<=0.70 at true HR=0.70]; 138 deaths at HR=0.62 [MODEL_PRIOR]; N~650-750 over 36-42 mo variable follow-up or N~850-1,050 at 24 mo, <5% vital-status censoring, accounting for 0 deaths in <750 pg/mL n=19/220 MIROCALS LLOQ floor and pre-specifying complementary TRICALS + log[CSF pNfH] covariates; whereas hypothetical unbridged 1.8x-4.5x lower-reading CSF cutoffs admit 74-99% of >3,700 pg/mL patients and reduce 247-death two-sided alpha=0.05 [one-sided alpha=0.025] directional superiority power to ~43-50% if HR_high=1.00 or ~14-23% if HR_high=1.37 [MODEL_PRIOR]) with longitudinal Treg TSDR (PMID:17694575), CD56bright NK, and serum sCD25 (PMID:32651161; PMID:22343569) monitoring."
    ),
    "C022": (
        "(1) Quantify cytosolic DNAJB2a vs Intron-9-retaining ER-prenylated DNAJB2b precursor ratios by targeted PRM/RT-ddPCR in sporadic ALS vs control human spinal cord (beyond n=10 C9-FTD frontal cortex; 0/6 TDP-43 cryptic/APA events and 25/25 shared-exon ClinVar P/LP vs 0/25 in Zone A; gating zero-sum ERAD DNAJB2b depletion risk); "
        "(2) Benchmark intrathecal pan-CNS/oligodendrocyte-tropic AAV-DNAJB2a cDNA replacement (ENST00000392086.8, 277 aa, in vivo hHSJ1a SOD1G93A MN/force rescue without lifespan extension PMID:24023695 & cellular TDP-43 clearance PMID:26936937; rodent Ly6a CAP-B10 caveat) directly against an internal Intron-9 2'-O-MOE ISS/IPA-competition microwalk restricted to chr2:219284988-219285939(+) (sparing 5'SS, Zone A CDS, and BP/PPT/3'SS chr2:219285940-219285986(+) whose blockade would force DNAJB2b) with mature DNAJB2b 3'-UTR stability and BiP/HSPA5 + CHOP/DDIT3 ER-stress counter-screens in sALS iPSC-MN/oligo co-cultures."
    ),
    "C015": (
        "(1) Exclude Alu-derived G2E3 Intron-1 windows from 3-plex SSO (#1 chr14:30563747-30563764(+) & #2 chr14:30563930-30563947(+) FAIL_EXACT_0MM_OFFTARGET; #3 chr14:30563939-30563956(+) WARN_1MM_OR_WOBBLE_CONSTRAINED_NEURONAL ELOC); "
        "(2) Run bidirectional CRISPRi/CRISPRa and allele-specific prime-editing dissection of chr14q12 SCFD1 vs G2E3 across paired isogenic human iPSC-MNs and untreated/IFN-gamma/LPS-stimulated human iMGLs measuring ER-Golgi secretory and lysosomal-enzyme trafficking (given SuSiE purityMeanR2=0.988 & EUR-vs-xAnc GWAS COLOC H4=0.958 alongside 1000G Phase 3 EUR 96.7% [351/363] vs AFR 72.7% [853/1,173; 320 mixed] 1111 A-haplotype purity across rs229243-A, x-anc lead rs229195-A [PIP=0.240], rs229194-A, and MN motif-suggested ISL1-footprint rs229143-A, paired with opposite SCFD1 expression associations for the same rs229143-A allele across Answer ALS MNs [+0.0476, Table S8 adj p=1.93e-32] and n=189 untreated, n=188 IFN-gamma & n=188 LPS iMGL donors [-0.2955, -0.2164, -0.3107; PP.H4=0.876-0.890, targeted 251-gene NeuroKO FDR=0.9284 null in Perez-Alcantara 2026 Nat Genet PMID:43045849; causal within-donor opposition, TF identity & beneficial sALS treatment direction remain open], with SCFD1 Chronos=-1.26 barring pan-CNS knockdown)."
    ),
    "C023": (
        "(1) Execute allele-split 19F-NMR/DSF ternary pocket-stabilizer screening in YKT6 p.Tyr64Cys (rs138273846, chr7:44206388:A>G, AVI=24.53; gnomAD v4.1 AF=0.061%, NFE AF=0.071%; Hop 2026 PMID:41917433 discovery case allele frequency 48/26,276=0.183%) knock-in human iPSC-MNs (rat DPC-bound PDB 3KYQ +85.1 A^3 cavity expansion + 3.46A Cys64-Cys66 disulfide trap PMID:20159557 vs human open PDB 6J74 PMID:32128853), verifying ternary [YKT6-Cys195-farnesyl + fragment] co-occupancy without ejecting endogenous Cys195-farnesyl or blocking PTAR1; "
        "(2) In non-carrier WT YKT6 sALS, test exterior Longin exosite stabilizers or PTAR1 170-bp Exon-2 skipping rescue (chr9:69750781-69750950(-)) while counter-screening cis-Golgi SNARE assembly (STX5/GOSR1/SEC22B/NSF)."
    ),
    "C018": (
        "(1) Engineer ECM-anchored half-life-extended intrathecal anti-gC1q Fab/nanobody (PDB 1PK6 1.85A globular head PMID:12960167) vs intrathecal microglial C1QA/B ASO/di-siRNA (depleting both gC1q opsonin head and AFDB mature cationic CLR stalk [C1QA 23-109, C1QB 28-114, C1QC 29-112: 27 mature Arg/Lys residues; 30 up to aa 114]; rejecting IV ANX005 & IV BBB-shuttled IgG given 3 treatment-related AE withdrawals and 2 related SAEs [abstract lupus + AIHA vs Results/Table 2 SLE + pneumonitis] in HD NCT04514367 PMID:41787606 where peripheral 180 nM C1q sink is proposed as driver, and unmodified q4w IT Fab due to modeled <0.001 nM Day-28 CSF trough [MODEL_PRIOR]); "
        "(2) Gate head-to-head on classical C3d/iC3b synaptic opsonization, preserved cholinergic C-bouton (SLC18A3/SLC5A7; Lobsiger 2013 PMID:24170856), and CLR-dependent neuronal RNP/polysome translation profiling (Scott-Hewitt 2024 PMID:38942014)."
    ),
    "C019": (
        "(1) Resolve the JAK1-vs-neuronal-JAK2 catch-22 across measured NADALS (NCT05189106 posted results) CSF concentrations (1.748 nM at 2 mg Wk8 & 3.804 nM at 4 mg Wk16; 1 PE SAE, 1 Hypersensitivity SAE, & 1 DVT other AE in n=9 ALS with 4/9 [44%] non-completion under FDA boxed VTE warning; flat CSF NfL 5,523->5,504 & CCL2 466->443; ~9% modeled whole-cell JAK1 pSTAT occupancy against ~35-50 nM cellular IC50 [MODEL_PRIOR] vs 2,500 nM screen, with -38.1% CSF CXCL10 plausibly reflecting blood-CSF/endothelial-interface exposure) up to a proposed 50 nM test ceiling by testing Kp,uu-verified JAK2-sparing selective JAK1 JH1 / brain-penetrant TYK2/JAK1 inhibitors vs Baricitinib comparator and CRISPRi JAK1/JAK2/AAK1 knockdowns across BOTH glia-free sALS iPSC-MNs & reactive ALS-Glia co-cultures (co-measuring monomeric TDP-43 turnover and PSMB8 immunoproteasome activity under cytoplasmic TDP-43 stress per Sakai et al. 2026 PMID:42834122, since nuclear-TDP-43-intact Bye 2025 cultures P=0.990 did not test IFNAR/TYK2/JAK1 blockade against TDP-43 clearance, and prospectively excluding germline TBK1 LoF carriers PMID:25700176 / PMID:25803835); "
        "(2) Complete bridged pg/mL immunoassay calibration of the CHIT1-abundance-adjusted high-chitinase CSF glial stratum (Trautwig Emory leak-free sALS-vs-Ctrl OOF AUC=0.8188; target-site MGH-recalibrated AUC=0.885 [LOO=0.8801; bank-only non-MGH indicator=0.9444]; noting living-CSF-to-postmortem cortical ALS-Glia subtype concordance is unproven and distinct from healthy-control AUC<=0.92 in Thompson 2019 PMID:31123140 vs neurological-mimic AUC=0.688 in Steinacker 2018 PMID:29142138) before any VTE-prophylaxed Phase 2 interaction RCT."
    ),
    "C020": (
        "(1) Execute a strict 14-day postmitotic human C9orf72 and sALS iPSC-MN ClC-7 vacuole, ATG16L1-catalyzed LC3B CASM, and LRRK2 pRab10-Thr73 washout half-life falsification gate under intermittent q48h-q72h nanomolar Apilimod (CHEMBL4297643; resolving the [MODEL_PRIOR] ODE sensitivity where 6.5-8.0 nM unbound Cmax passes ~79% [64/81] in decoupled dead-zone Model 1 vs ~30% [24/81] at matched 10-20h repair and 0% [0/81] at 24-48h postmitotic repair in zero-dead-zone coupled +PI(3)P->LRRK2/CASM Model 2; PMID:42900584; Kuwahara 2026 Life Sci Alliance PMID:42994990, 10.26508/lsa.202603939); "
        "(2) Pair intracellular vs conditioned-media secreted poly(GP)/pTDP-43 mass-balance (PMID:27732842; Drosophila C9orf72 model 10.64898/2026.11.09.765393 [PREPRINT]), nanomolar-to-2.5 uM potency bridging, and microfluidic fast axonal transport kymography with <5% ClC-7 vacuolation, baseline CASM + pRab10-Thr73 washout (tau <24 h), and zero NfL/GFAP surge before any pulsed Phase 1b."
    ),
}


def sha12(fp: Path) -> str:
    return hashlib.sha256(fp.read_bytes()).hexdigest()[:12]


def classify_explore_type(cid: str, intake_row: dict[str, str], dec: str) -> str:
    if cid in EXPLORE_BENCHMARK_SPECS:
        return EXPLORE_BENCHMARK_SPECS[cid][0]
    if cid == "C005":
        return "COMPANION_PROTOCOL"
    if cid in {"C001", "C002", "C006", "C022"}:
        return "GENE_CIS_SPLICE"
    if cid == "C007":
        return "GENE_CIS_APA"
    if intake_row["track"] == "A":
        return "DRUG_REPURPOSING"
    return "GENE_DRUG_AXIS"


def classify_explore_drop_basis(cid: str, intake_row: dict[str, str], epi: str) -> tuple[str, str]:
    if epi == "ARTIFACT_CONFOUNDED":
        return (f"Dropped_Confounded_Postmortem_Transcriptomic_Target_{intake_row['name']}", "MEASURED_HUMAN_SPATIAL_OR_SNRNA")
    if epi == "DEPRIORITIZED_TESTED_REGIMEN":
        return (f"Dropped_Deprioritized_Tested_Regimen_{intake_row['name'].split()[0]}", "MEASURED_HUMAN_RCT_OR_CLINICAL_TRIAL")
    if cid in {"C004", "C008", "C009", "C012", "C024"}:
        return (f"Dropped_Failed_Human_ALS_Clinical_Regimen_{intake_row['name'].split()[0]}", "MEASURED_HUMAN_RCT_OR_CLINICAL_TRIAL")
    if cid in {"C011", "S05"}:
        return (f"Dropped_PK_or_Safety_Infeasible_Regimen_{intake_row['name'].split()[0]}", "MEASURED_HUMAN_PK_AND_SAFETY")
    return (f"Dropped_PK_or_Safety_Infeasible_Regimen_{intake_row['name'].split()[0]}", "MEASURED_HUMAN_PK_AND_IPSC_SCREEN")


def biological_evidence_sort_key(row: dict[str, str]) -> tuple:
    """Pure deterministic evidence-basis ordering (zero hardcoded ID lists)."""
    t_ord = TIER_ORDER[row["scientific_actionability_tier"]]
    ev_ord = EVIDENCE_BASIS_ORDER.get(row["primary_evidence_basis"], 99)
    is_non_core = 0 if row["decision"] == "KEEP_CORE" else 1
    h_cnt = int(row["unsolved_hurdle_count"])
    acc = row.get("accession_id") or legacy_to_accession(row["portfolio_id"])
    if t_ord <= 4:
        return (0, ev_ord, is_non_core, t_ord, h_cnt, acc)
    if t_ord == 5:
        return (1, 0, 0, t_ord, h_cnt, acc)
    if t_ord == 6:
        bm_ord = 0 if row["epistemic_state"] == "ESTABLISHED_BENCHMARK" else 1
        return (2, bm_ord, h_cnt, ev_ord, 0, acc)
    return (3, DROP_EPISTEMIC_ORDER.get(row["epistemic_state"], 9), 0, t_ord, 0, acc)


def portfolio_sort_key(
    row: dict[str, str],
    p3a_rank_map: dict[str, int] | None = None,
    dn_idx_map: dict[str, int] | None = None,
) -> tuple:
    """Pure deterministic structural ordering across tiers (zero editorial within-tier ID overrides)."""
    del p3a_rank_map, dn_idx_map
    t_ord = TIER_ORDER[row["scientific_actionability_tier"]]
    is_non_core = 0 if row["decision"] == "KEEP_CORE" else 1
    h_cnt = int(row["unsolved_hurdle_count"])
    ev_ord = EVIDENCE_BASIS_ORDER.get(row["primary_evidence_basis"], 99)
    acc = row.get("accession_id") or legacy_to_accession(row["portfolio_id"])
    if t_ord <= 5:
        return (t_ord, is_non_core, ev_ord, h_cnt, acc)
    if t_ord == 6:
        bm_ord = 0 if row["epistemic_state"] == "ESTABLISHED_BENCHMARK" else 1
        return (t_ord, bm_ord, h_cnt, ev_ord, acc)
    return (t_ord, DROP_EPISTEMIC_ORDER.get(row["epistemic_state"], 9), 0, 0, acc)


def resolve_whitespace_tier(row: dict[str, str]) -> str:
    """Resolve objective clinical & patent whitespace band for any portfolio row."""
    t_ord = TIER_ORDER[row["scientific_actionability_tier"]]
    if t_ord >= 5:
        return "NON_THERAPEUTIC_OR_EXCLUDED"
    pid = row["portfolio_id"]
    if pid not in WHITESPACE_TIER_BY_PID:
        raise KeyError(f"Active therapeutic hypothesis {pid!r} missing from WHITESPACE_TIER_BY_PID")
    return WHITESPACE_TIER_BY_PID[pid]


def whitespace_novelty_sort_key(row: dict[str, str]) -> tuple:
    """Pure deterministic Hybrid-1 whitespace sort (Active Tier 1-3 before Parked Tier 4; evidence-first ties; zero ID overrides)."""
    t_ord = TIER_ORDER[row["scientific_actionability_tier"]]
    ws_ord = WHITESPACE_ORDER[row["whitespace_tier"]]
    ev_ord = EVIDENCE_BASIS_ORDER.get(row["primary_evidence_basis"], 99)
    is_non_core = 0 if row["decision"] == "KEEP_CORE" else 1
    h_cnt = int(row["unsolved_hurdle_count"])
    acc = row.get("accession_id") or legacy_to_accession(row["portfolio_id"])
    if t_ord <= 3:
        return (0, ws_ord, ev_ord, is_non_core, t_ord, h_cnt, acc)
    if t_ord == 4:
        return (1, ws_ord, ev_ord, is_non_core, t_ord, h_cnt, acc)
    if t_ord == 5:
        return (2, 0, 0, 0, t_ord, h_cnt, acc)
    if t_ord == 6:
        bm_ord = 0 if row["epistemic_state"] == "ESTABLISHED_BENCHMARK" else 1
        return (3, bm_ord, h_cnt, ev_ord, 0, 0, acc)
    return (4, DROP_EPISTEMIC_ORDER.get(row["epistemic_state"], 9), 0, 0, t_ord, 0, acc)
