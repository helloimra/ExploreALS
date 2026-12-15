# ExploreALS v2.12: Unified ALS Therapeutic & Genetic Target Portfolio Explorer + Computational Replication Package

**Live Interactive Explorer (7 Views):** [https://helloimra.github.io/ExploreALS/](https://helloimra.github.io/ExploreALS/)
**Author:** Ricardo Agoga · [ricardo.agoga@proton.me](mailto:ricardo.agoga@proton.me) · [github.com/helloimra/ExploreALS](https://github.com/helloimra/ExploreALS)

## Overview
`ExploreALS v2.12` is an independent computational triage resource for amyotrophic lateral sclerosis (ALS) that links human genetics, postmortem pathology, biofluid proteomics, and clinical-trial evidence into machine-readable registries. It spans four core layers:
- **58 ALS therapeutic and biomarker hypotheses** (`EALS-001`–`EALS-058`) across Mendelian/GWAS genetics, TDP-43 cryptic splicing and polyadenylation, human CNS spatial/single-nucleus/subcellular omics, antemortem CSF proteomics and physiology, clinical trial subgroups, and patient iPSC motor-neuron phenotypic screening.
- **18 subunit and selectivity dissections** (`EALS-014.1`–`EALS-023.6`) decomposing 5 multi-gene loci and protein complexes (`EALS-014`, `EALS-015`, `EALS-017`, `EALS-018`, `EALS-023`).
- **35 1-based GRCh38 cis-regulatory target windows** screened against `254,070` GENCODE v46 transcripts under harmonized 18-mer sub-core, RNase H1 gapmer, AlphaGenome, and neuronal TDP-43 CLIP off-target criteria (12 promoted Clean/Caution leads).
- **267 verified ClinicalTrials.gov records** ([`clinical_trials_ledger.csv`](registries/clinical_trials_ledger.csv)) synchronized to ClinicalTrials.gov v2 as of Dec 2026 (plus 25 international trials tracked outside the 267-NCT ClinicalTrials.gov ledger, 292 verified studies total).

**Evidence base:** `65` SHA-256-locked core replication datasets and reference maps (`63` external accessions plus `2` bundled reference maps: `44` open/redistributable Tier A, `19` direct publisher/GEO/PRIDE Tier B, and `2` registered-access Synapse Tier C), spanning `37` human tissue/CSF/iPSC/in-vitro cohort and assay files, `21` 3D structure entries, and `7` genome/feature/constraint references from published tables and counts with zero new wet-lab data. These are supplemented by external 2025–2026 validation cohorts cross-checked in the `134`-entry Living Research Log ([`living_evidence_updates.csv`](registries/living_evidence_updates.csv)), resolving into **`19` participant-overlap and donor-accounting groups** ([`cohort_overlap_map.csv`](registries/cohort_overlap_map.csv)):
- **Postmortem tissue:** NYGC ALS Consortium (`GSE153960`, incl. Tam 2019, O'Neill 2025, Ma 2022, Bryce-Smith 2025, 9-Region QTL Zenodo 2026, `GSE315972` BA46 Iso-Seq, `GSE116622` Conlon cerebellum, Zhou 2026 `PMID:41986690`, `GSE313918` spatial, and `GSE308462` CSF/CNS RNA reconciliation) · Pineda 2024 BA4/BA9 snRNA-seq (+ Liao 2026 cortical reanalysis) · Edinburgh `GSE290359` snRNA-seq & `GSE313918` BA44/BA46 Visium spatial (incl. Zenodo 18370646 multi-center M1 multiome link) · NIH cervical spinal cord snRNA (`GSE287257` Zelic 2025 + Liao 2026 spinal reanalysis) · Barretto lumbar spinal cord and motor cortex multiome plus spatial Visium (`GSE330130` & `GSE330224`, 22 shared donors) · Yadav 2023 healthy adult spinal cord snRNA atlas (`GSE190442`) & Black 2023 lumbar cord TMT proteomics (`PXD031964`) · Prudencio 2015 paired regions + Zhang 2026 spinal-cord spatial · Spillman 2026 C9-FTD subcellular-fraction data-independent acquisition (DIA) proteomics · ROSMAP/Banner DLPFC QTLs · Guise 2024 single-motor-neuron nanoPOTS proteomics
- **Antemortem biofluids & clinical trials:** Trautwig 2025 multi-center CSF proteomics (+ Oh 2023 independent external CSF cohort, 40/61 discovery-protein overlap) · NEALS CSF biorepository overlap (`PXD035026` longitudinal immunodepleted DIA + Oh 2023 parallel reaction monitoring [PRM]) · UK AMBRoSIA/Oxford CSF network (Sheffield `PXD053927` + Oxford `PXD044274` / `PXD051859`) · CReATe/Pre-fALS, Ulm/DZNE & Nagoya/Bologna/BioFINDER (`NCT03174938`) biomarker pools · MIROCALS `N=220` single-cohort publications · HEALEY platform shared-placebo pool (Regimens A/D/E/F/G; Regimens F/G 126/139 = 90.65% overlap)
- **Patient-derived and in-vitro models:** Australian ID-MND (`Bye 2025`) sALS iPSC-MN drug screen & Day-49 splicing + US Answer ALS (`N=594` + `GSE255606` organ-chip SuperSeries) · TDP-43 knockdown/eCLIP/SLAM-seq neuron series (Brown 2022, Zeng 2025, Bryce-Smith 2025 `GSE296716`, Sinha 2025, Rhine 2025, `GSE310723`) + Konig 2026 CRISPRko (`PXD043641`), Scialo 2025 seeded DIA (`PXD058981`), Boyden-chamber neurite proteomics (`PXD054548`), cytoplasmic TDP-43 (delta-NLS) fractionation (`PXD063188`), and Zenodo 3D Hi-C/DRIP-seq sets

Agreement *within* a group is treated as cross-platform or multi-assay validation, not independent donor replication.

## 3-Level Independent Computational Replication Quickstart

```bash
# Level 1 (<10s, 0 MB extra data): Verify all 21 CSV schemas, foreign keys, citations, decision rules & 214 recorded 64-char SHA-256s (52 unique source files; 75/214 bundled in clean checkout)
uv sync --frozen
uv run python scripts/verify_explore_als.py --mode cached

# Level 2 (~5s cached / full with staged data/): Run all 8 single-command Flagship Monograph Reproducers (executable assertions)
uv run python scripts/reproduce_all.py --flagship-only

# Stage open datasets (Tier A release bundle + automated Tier B HTTPS recipes + SHA-256 verification; prints direct URLs for manual Tier B publisher supplements & Zenodo QTL slices)
uv run python scripts/fetch_open_datasets.py --list
uv run python scripts/fetch_open_datasets.py --source release

# Level 3 (~2s): Rebuild self-contained 7-view Explorer & 8 Monographs into docs/
uv run python scripts/build_explorer.py --public-docs-only
```

### Standalone Translational Monographs (5 Tier 2 Leads + 3 Tier 3 Deep-Dive Monographs)
- **Portfolio Partition (`58` Hypotheses):** `0` Tier 1 · `5` Tier 2 Validation Leads (`3` Core + `2` Exploratory) · `21` Tier 3 Exploratory Discovery · `9` Tier 4 Parked Watchlist (`Keep · Exploratory`, `0` Drops) · `1` Companion Protocol · `7` Benchmarks & Candidate Biomarkers (`3` Established Benchmarks + `4` Pre-Validation Candidate Biomarkers) · `15` Excluded / Deprioritized Regimens (`6` Clinical + `5` PK/Safety + `4` Deprioritized Tested Regimens)
- **Tier 1 (`Translational Lead`):** `0` programs qualify as of Dec 2026 (all active leads require prospective validation or assay bridging prior to clinical commitment)
- **Tier 2 (`Preclinical / PD Validation`, `5` Leads):** [#1 UNC13A · EALS-001](https://helloimra.github.io/ExploreALS/monographs/EALS-001.html) · [#2 STMN2 · EALS-002](https://helloimra.github.io/ExploreALS/monographs/EALS-002.html) · [#3 KCNQ2 · EALS-006](https://helloimra.github.io/ExploreALS/monographs/EALS-006.html) · [#4 SARM1 · EALS-030](https://helloimra.github.io/ExploreALS/monographs/EALS-030.html) · [#5 Aldesleukin · EALS-031](https://helloimra.github.io/ExploreALS/monographs/EALS-031.html)
- **Tier 3 Deep-Dive Monographs (`3`):** [Tier 3 · IL1RL1 / sST2 · EALS-007](https://helloimra.github.io/ExploreALS/monographs/EALS-007.html) · [Tier 3 · ATG4B · EALS-034](https://helloimra.github.io/ExploreALS/monographs/EALS-034.html) · [Tier 3 · CELF5 · EALS-037](https://helloimra.github.io/ExploreALS/monographs/EALS-037.html)

## Licensing, Disclaimers & Open-Data Provenance
- **Dual Software & Data License:** Python source code (`src/`, `scripts/`, `pipelines/`, `work/**/*.py`) is licensed under the **MIT License** ([LICENSE](./LICENSE)); original curated registries (`registries/*.csv`), schemas, and monographs are licensed under **CC BY 4.0** ([LICENSE-DATA.md](./LICENSE-DATA.md), subject to third-party non-commercial notices in Sections 3–4). Non-`CC-BY` publisher supplements (`Tier B`) are never re-hosted and are fetched directly from canonical publisher HTTPS endpoints.
- **Preclinical Research Only (Not Medical Advice):** `ExploreALS` is an independent preclinical and translational research resource intended solely for scientific hypothesis generation. Nothing in this repository or explorer constitutes medical advice, clinical trial recruitment, or a treatment recommendation; individuals with ALS and caregivers should always consult their neurologist or ALS care team before starting, stopping, or modifying any therapy.
- **AI-Assisted Workflow Disclosure:** Curated via human-directed AI synthesis workflows paired with deterministic Python statistical pipelines across 65 SHA-256-locked human ALS and preclinical resources (44 open/redistributable, 19 direct publisher/GEO/PRIDE downloads, 2 registered-access Synapse; published tables, raw counts, and structures; zero new wet-lab data) and primary-source verification (`PubMed`, `Europe PMC`, `ClinicalTrials.gov`). Quantitative contrasts (`214/214` 64-char SHA-256 anchored) are programmatically verified and separated from modeled biophysical and PK-PD estimates, though synthesis prose may contain residual errors; always verify against linked primary sources before experimental use.
- **Data & Tool Attributions:** Google DeepMind AlphaGenome (`v1` API & Atlas `AVI`; non-commercial research use only; `LICENSE-DATA.md` Section 3), EMBL-EBI / Google DeepMind AlphaFold Kinome (`CC BY-NC 4.0`; non-commercial research use only, raw payloads never re-hosted; `LICENSE-DATA.md` Section 4), NIH GTEx (`v8 / v10`), Open Targets (`v4`), gnomAD (`v4.1 / v4.1.1`), Ensembl/GENCODE (`v46`), ChEMBL (`v34`), UniProt, RCSB PDB, and ClinicalTrials.gov.
