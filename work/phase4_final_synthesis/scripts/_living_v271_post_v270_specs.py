"""Specifications for ExploreALS v2.7.1 Synthesis (RUN-P4-014) & Targeted Portfolio Precision Refinements."""
from __future__ import annotations

RUN_P4_014_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-014",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase3a_execution_safety/scripts/03a_build_execution_readiness_registry.py;"
        "work/phase3a_execution_safety/scripts/03b_register_and_render_phase3a_report.py;"
        "work/phase3b_denovo_discovery/scripts/03_adjudicate_and_render_phase3b_discovery.py;"
        "work/phase4_final_synthesis/scripts/15_register_living_intake_v271.py;"
        "work/phase4_final_synthesis/scripts/01_build_phase4_unified_portfolio.py;"
        "work/phase4_final_synthesis/scripts/02_render_phase4_synthesis.py"
    ),
    "output_artifacts": (
        "registries/phase3_execution_readiness.csv;registries/phase3b_denovo_candidates.csv;"
        "registries/living_evidence_candidates.csv;registries/living_evidence_candidate_evidence.csv;"
        "registries/subnode_dissection.csv;registries/living_evidence_updates.csv;"
        "registries/analysis_runs.csv;registries/phase4_unified_portfolio.csv"
    ),
    "datasets_used": (
        "DS001_COUNTS;DS001_META;DS001_ONEILL;DS029_SPILL;DS031_ZHANG;DS045_TRAUT;"
        "DS_GENCODE_V46_COMP_GTF;DS_GNOMAD_V41_CONSTRAINT;DS_PDB_CGAS_STING;"
        "DS_PDB_NADSYN1_CYFIP2;DS_PDB_KCNQ2_22SA_22SB;DS_PXD035026_NEALS_CSF;DS_ZENODO_22701437"
    ),
    "tools_and_skills_used": (
        "pubmed-database;clinical-trials-database;literature-search-europepmc;literature-search-biorxiv;"
        "literature-search-openalex;pdb-database;alphagenome-single-variant-analysis;carbon_als.release_guards;uv-python"
    ),
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-07T06:57:20Z",
    "summary": (
        "Compiled eight focused Living Research Log entries (UPD-2026-12-07-01 through UPD-2026-12-07-08; 74 total "
        "entries) and expanded the verified citation lock to 830 PMIDs, 685 DOIs, and 226 NCTs while preserving all "
        "57 hypotheses (0 new Drops, 0 new candidates; Top-6 Tier 2 ranks #1-#6 unchanged). Quarantines raw-only "
        "Spiteri 2025 PXD062542 across the portfolio, retires its single-target CNS proteomics+splicing basis class, adds "
        "4 reusable primary evidence basis classes under a strictly monotonic 10-step ordering (18 basis reassignments "
        "across 13 unified basis classes), parks NADSYN1 (EALS-054) and FBXL5/IRP2 (EALS-016) in Tier 4 Watchlist (19 Tier 3, "
        "8 Tier 4), reclassifies Lamotrigine (EALS-048) to Deprioritized Tested Regimen (6 Clinical, 4 Deprioritized), "
        "places ATG4B (EALS-034) under explicit Tier 2 Retention-Gate Watch, adds PRUNE2 Intron-12 U1-shunt and "
        "downstream-flank mapping, orders CSF AQUA PRM-MS bridging (#1 CFL1 > #2 DPP6 > #3 DPP10), integrates KCNQ2 "
        "concatemer biophysics, SARM1 BEXi/Wingo polarity, CGAS iptocigistat peripheral restriction, MIROCALS "
        "mechanistic deconvolution, TMEM175 off-portfolio watch, BIIB147 HORIZON acronym, and 14 Dec-2026 human-first "
        "literature watches."
    ),
}

# Targeted v2.7.1 precision annotations for existing portfolio records (19/57 row state/tier/basis updates handled upstream)
V271_PORTFOLIO_CELL_OVERRIDES: dict[str, dict[str, object]] = {
    "C002": {
        "key_quantitative_anchor_replacements": [
            (
                "Biogen/Ionis BIIB147 NCT07855211",
                "Biogen/Ionis BIIB147 HORIZON NCT07855211",
            ),
        ],
    },
    "C006": {
        "key_quantitative_anchor_replacements": [
            (
                "and 12/120 modeled NDEV assay scenarios clearing LoD>=95%).",
                "and 12/120 modeled NDEV assay scenarios clearing LoD>=95%; concatemer biophysics [Yau 2018 PMID:30166314 WFFF 1-of-4 Trp shift -48.5 mV = 82.2% of WWWW -59.0 mV; Wang 2018 PMID:30166313 4/4 VSD for ICA-069673; Kim 2015 PMID:26333338 ~-40 mV KCNQ2/3 shift] paired with Boltzmann modeling shows resting Po(-60 mV) rescue [3.73x-9.23x] faces threshold/depolarized [-45/-20 mV] fixed-Gmax ceilings [1.54x/0.62x at 0.56 surface density] and 1.79x-2.67x WT resting conductance [attenuated on KCNQ5/3-rich motor-cortex parvalbumin interneurons and Bladder KCNQ4 14.694 TPM], shared-project fixed-effects NYGC OLS resolves cerebellar KCNQ2 drop as a site/GC artifact [-0.0269 p=0.797] while cervical remains negative in the full prep-adjusted cohort [n=200, beta=-0.864 p=7.4e-5] but underpowered in the smaller shared-project subset [n=119, beta=-0.343 p=0.157], and Ruf 2026 PMID:41803120 [n=8] shows paired TDP-43-Low M1 excitatory co-depletion of KCNQ2 [-0.2419 p=0.00746] and KCNQ3 [-0.3669 p=0.00149; ANK3 p=0.416]).",
            ),
        ],
    },
    "S06": {
        "key_quantitative_anchor_replacements": [
            (
                "distinct from illustrative 39.9-79.7 h 10x sub-IC50 band at t1/2=12-24 h].",
                "distinct from illustrative 39.9-79.7 h 10x sub-IC50 band at t1/2=12-24 h]; 10-SARM1 and 3-hCD38 structure analysis [within a 22-structure SARM1/hCD38/cGAS/hOAS1 audit] confirms BEXi parent bases [MPO 4.29-5.66] convert to 768.6-891.7 Da ADPR/ADPRP adducts [7NAK/8D0C/8D0G/9UGJ/9TZW/9TZY] while Lundback 2026 [PMID:42156967] proves sub-saturating BEXi activation accelerates neurite loss [driving pivot to allosteric SIR2501/NB-9402 and intramolecular-glue ASHA-624; PDB 7DJT covalent Cys311 S-N bond 2.123-2.125 A; hCD38 1YH3/2I65/3DZK Glu226], and Wingo 2025 [PMID:40921788] brain cis-pQTLs show inverse ALS SARM1 [PWAS Z=-5.5318, FDR=2.36e-5, HEIDI p=0.274; ALS lead rs739439 conditioned on Wingo pQTL lead rs2239910: p=7.31e-6; rs2239910 conditioned on rs739439: p=0.978, unresolved pending Synapse weights] alongside Bipolar Disorder [PWAS Z=+3.3867, FDR=0.0196, inhibition aligned with BD-protective sign under Wingo protein polarity; ALS-vs-BD PP.H4=0.464].",
            ),
        ],
    },
    "S07": {
        "key_quantitative_anchor_replacements": [
            (
                "and rituximab DRKS00030948/EUCT:2022-502743-35-00 [PMID:42902402] provide comparator context",
                "and rituximab DRKS00030948/EUCT:2022-502743-35-00 [PMID:42902402] provide comparator context; all five MIROCALS candidate mechanisms [H1 sCD25 sink, H2 sST2, H3 Treg/NK/Teff skew, H4 CNS myeloid load, H5 axonal-velocity ceiling] remain unproven pending stratum-stratified on-treatment Treg/CCL2/sCD25/NK tables [Emory TMT n=51 continuous NEFL-CHIT1 rho=0.4933 p=0.00286 FDR=0.0134 and Vu 2023 PXD035026 n=14 CHIT1 rho=0.8066 / NPTX2 rho=-0.7231 contrast with weak tryptic NEFH-NEFL rho=0.2759 p=0.150, null top-quartile binary CHIT1 p=0.140 / CHI3L1 p=0.127, null Pan ST9 CSF survival GPNMB FDR=0.201, and Itou 2024 PBMC n=40 elevated ALS Treg% p=0.0191 and CD25+FOXP3- Teff p=0.00611]",
            ),
        ],
    },
    "C015": {
        "key_quantitative_anchor_replacements": [
            (
                "flags Spiteri 2025 Subject 6 PMI=655h",
                "quarantines raw-only Spiteri 2025 PXD062542 (0 processed human TMT tables; Subject 6 PMI=655 h",
            ),
            (
                "rank-deficient Diagnosis+Onset (6/7),",
                "rank-deficient Diagnosis+Onset 6/7),",
            ),
            (
                "deferred pending targeted PRM-MS/IP-immunoblot plus paired CRISPRi/CRISPRa SCFD1-vs-G2E3 dissection.",
                "deferred pending targeted PRM-MS/IP-immunoblot plus paired CRISPRi/CRISPRa SCFD1-vs-G2E3 dissection; Wingo 2025 brain cis-pQTLs [PMID:40921788] add SCFD1 PWAS/SMR [Z=+7.7532, FDR=3.34e-11, SMR beta=+0.13145, HEIDI p=0.6269; rs7154847 vs rs229243 EUR r^2=0.8929; ALS-vs-SCZ core PP.H1=0.69893, PP.H4=0.17929] sustaining a 3-way chr14q12 impasse with G2E3 [Bryois Exc PP.H4=0.91086, Hop 2026 p=0.0127] and ARHGAP5 [Hop p=0.00105].",
            ),
        ],
    },
    "C016": {
        "key_quantitative_anchor_replacements": [
            (
                "pivot C016 to bidirectional sensor probing",
                "pivot C016 to bidirectional sensor probing; parked in Tier 4 Watchlist [0 human ALS genetics, 0 independent human CNS protein detections after PXD062542 quarantine, single-cohort microglial elevation vs flat neuronal FBXL5 p=0.175, failed chelation class; Lin 2026 PMID:43108579 QSM iron/myelin imaging does not resolve FBXL5/IRP2 causal polarity]",
            ),
        ],
    },
    "C018": {
        "key_quantitative_anchor_replacements": [
            (
                "and unmodified q4w IT Fab clears via CSF turnover (t1/2~12h)",
                "and unmodified q4w IT Fab clears via CSF turnover (t1/2~12h); donor-level Barretto lumbar ventral horn Visium confirms C1QA [+0.6705 p=0.0213 q=0.0425] and nominal C1QB [+0.6247 p=0.0297] that attenuate under neuronal-proportion adjustment [C1QA +0.4187 p=0.136; C1QB +0.3102 p=0.250; C1QC +0.1664 p=0.539]",
            ),
        ],
    },
    "C020": {
        "key_quantitative_anchor_replacements": [
            (
                "and a shared CLCN7 p.Y715C GoF disinhibition/vacuolation trade-off",
                "and a shared CLCN7 p.Y715C GoF disinhibition/vacuolation trade-off; non-verdict-changing errata logged on Hung 2023 Cell [PMID:41581503 on PMID:36754049: TUJ1 blot reuse Figs. 3B/3J/3F/S3F & Data S1 flip, conclusions unchanged] and HEALEY Pridopidine comparator [PMID:42799586 on PMID:41406304: Figs. 2-4 SE mislabeled as 95% CI]",
            ),
        ],
    },
    "C021": {
        "key_quantitative_anchor_replacements": [
            (
                "and 23.5% falls.",
                "and 23.5% falls [NCT05508074 exact Fisher: falls 8/34 vs 0/17 p=0.0405, cardiac/cardiorespiratory arrests 2/34 vs 0/17 p=0.5467, all-cause deaths 5/34 vs 2/17 p=1.00; retained on PK/safety exclusion with explicit unresolved oral bioavailability and human CNS Kp,uu nuance].",
            ),
        ],
    },
    "C023": {
        "key_quantitative_anchor_replacements": [
            (
                "modest Spiteri +0.217 p=0.00486 & Miedema +0.261 q=4.08e-4 bulk protein rises reflect",
                "Miedema +0.261 q=4.08e-4 bulk protein rise [Spiteri 2025 PXD062542 quarantined raw-only with 0 processed human TMT tables and leverage 0.99209, zero vote in tiering] reflects",
            ),
        ],
    },
    "DN-10": {
        "key_quantitative_anchor_replacements": [
            (
                "while missing MS-replicated NPTX2, UCHL1, and CHI3L1.",
                "while missing MS-replicated NPTX2, UCHL1, and CHI3L1; CSF deconvolution orders PRM-MS AQUA bridging #1 CFL1 > #2 DPP6 > #3 DPP10 [8 Tier-1 DPP6 peptides] and places DPP6 on conditional stop-rule watch because Emory DIA balanced-batch [-0.485 p=8.17e-11] fails canonical NEFL [p=0.618] and drops identically in balanced-batch non-TDP-43 SOD1 [adj. beta=-0.4615 p=0.00699] and asymptomatic C9orf72 carriers [adj. beta=-0.5457 p=0.014; sALS -0.4582], PXD035026 full n=54 collapses [perm p=0.094; NPTX2-adj p=0.051], and Emory TMT [p=0.575], Dellar ALS vs healthy controls [p=0.130; ALS higher than FTD +0.2702 p=0.017], and Dergai SomaScan CSF [discovery adj. p=0.88, replication adj. p=0.47] are null.",
            ),
        ],
    },
    "DN-11": {
        "key_quantitative_anchor_replacements": [
            (
                "with strong LoF intolerance (ENST00000410059 LOEUF=0.378, pLI=1.000).",
                "with strong LoF intolerance (ENST00000410059 LOEUF=0.378, pLI=1.000); CSF deconvolution ranks DPP10 #3 for PRM-MS AQUA bridging behind CFL1 and DPP6 [Emory DIA balanced-batch -0.23 p=0.0112 and MGH asymptomatic carriers -0.2008 p=0.00786 vs null Emory TMT p=0.649, underpowered Dellar Tobit MDE80=1.079, and null Dergai SomaScan CSF discovery adj. p=0.94, replication adj. p=0.99].",
            ),
        ],
    },
    "DN-12": {
        "key_quantitative_anchor_replacements": [
            (
                "or Bye 2025 (p=0.209).",
                "or Bye 2025 (p=0.209); CSF deconvolution ranks CFL1 #1 for heavy-isotope AQUA PRM-MS bridging [2 unique Tier-1 peptides: adjusted p<0.05 across Emory TMT +0.2663 p=0.0319 [9/14 unique peptides mean +0.2853], batch-adjusted Emory DIA +0.2166 p=0.00722, and Dellar ALS vs FTD +0.2272 p=0.00663; positive trend vs healthy controls +0.1157 p=0.0861; flat in PXD035026 p=0.322, null in Dergai SomaScan CSF discovery adj. p=0.77, replication adj. p=0.19 with plasma muscle CFL2 +0.42 adj. p=6.42e-7, and inverted in 1-peptide Bellvitge -3.3455].",
            ),
        ],
    },
    "L01": {
        "key_quantitative_anchor_replacements": [
            (
                "Sakai 2026 [PMID:42834122] demonstrates neuronal TBK1-STING-IRF3-IFN-beta-IFNAR/JAK-PSMB8 clears monomeric TDP-43 [requiring neuronal PSMB8 counter-screening], while PDB 22UK NF023 [PMID:42810574] is a CNS-impermeant polyanionic tool and VENT-03 NCT07260877 remains lupus-only without CSF endpoints as of Dec 2026.",
                "Sakai 2026 [PMID:42834122] confirms neuronal TBK1-STING-IRF3-IFN-beta-IFNAR/JAK-PSMB8 clears monomeric TDP-43 [requiring neuronal PSMB8 counter-screening].",
            ),
        ],
    },
}
