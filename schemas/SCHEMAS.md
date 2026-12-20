# ExploreALS v2.19.3 Registry & Provenance Lock Schemas

`ExploreALS v2.19.3` stores its relational data across **`21` normalized, schema-verified CSV ledgers** under `registries/` and **`2` deterministic JSON lock manifests** (`dataset_files_lock.json` and `verified_citations_lock.json`) shipped under `schemas/`, validated end-to-end by `scripts/verify_explore_als.py`.

## 1. `registries/candidate_intake_ledger.csv`
Tracks all `33` published clinical, Mendelian/GWAS, and neuropathological ALS programs across two intake cohorts:
- `CANONICAL_24` (`C001`–`C024`: published clinical, genetic, splicing, and neuroinflammatory programs)
- `SCREEN_AND_BLIND_SURVIVORS_9` (`S01`–`S09`: unadopted `Bye 2025` FDR-significant hits, stopped FTIs, and recurrent blind-discovery mechanisms)

**Columns:**
`carbon_id,explore_id,cohort_group,track,candidate_type,name,genes_or_drug_ids,explore_tier,explore_status,explore_scores_epn,is_composite_axis,carbon_taste_critique,planned_reanalysis_assays,staged_dataset_ids,assigned_batch`

## 2. `registries/subnode_dissection.csv`
De-bundles multi-subunit complexes, GWAS loci, and biofluid panels (`C014`, `C015`, `C023`, `C017`, `C018`; `18` rows) into single-gene molecular hypotheses evaluated independently.

**Columns:**
`subnode_id,parent_carbon_id,gene_symbol,molecular_role,explore_bundled_claim,key_risk_or_taste_question,gnomad_essentiality_check,druggability_check,reanalysis_status,subnode_verdict`

## 3. `registries/candidate_decisions.csv`
Canonical curated-stage adjudication table (`33` rows: `4 KEEP_CORE`, `13 KEEP_EXPLORATORY_UNPROVEN`, `4 RECLASSIFY_BENCHMARK_OR_BIOMARKER`, `12 DROP`) enforcing the **unproven-is-not-falsified triage rule**.

**Columns:**
`carbon_id,name,track,phase1_batch,reanalysis_state,scientific_taste_rating,technical_accuracy_of_explore_claim,causal_vs_reactive_assessment,prior_art_crowding_level,evidence_proves_hypothesis,evidence_disproves_hypothesis,epistemic_state,decision,factual_justification,discriminating_next_test,supporting_evidence_ids,updated_at`

**Allowed Enums (enforced by `verify_explore_als.py`):**
- `reanalysis_state`: `PENDING_PHASE1_REANALYSIS`, `IN_PROGRESS`, `ADJUDICATED_VERIFIED`
- `epistemic_state`: `PENDING`, `SUPPORTED`, `UNPROVEN_UNTESTED`, `FALSIFIED_CLINICAL`, `FALSIFIED_PK_SAFETY`, `DEPRIORITIZED_TESTED_REGIMEN`, `ARTIFACT_CONFOUNDED`, `ESTABLISHED_BENCHMARK`, `CANDIDATE_BIOMARKER`
- `decision`: `PENDING`, `KEEP_CORE`, `KEEP_EXPLORATORY_UNPROVEN`, `RECLASSIFY_BENCHMARK_OR_BIOMARKER`, `DROP`
- **Hard Invariant & Regimen Scoping:** If `decision == "DROP"`, `epistemic_state` MUST be one of `{FALSIFIED_CLINICAL, FALSIFIED_PK_SAFETY, DEPRIORITIZED_TESTED_REGIMEN, ARTIFACT_CONFOUNDED}` and `factual_justification` + `supporting_evidence_ids` MUST be non-empty. `epistemic_state == "UNPROVEN_UNTESTED"` is strictly forbidden from mapping to `DROP` (insufficiently tested hypotheses are held in `TIER_4_PARKED_INSUFFICIENT_EVIDENCE` under `KEEP_EXPLORATORY_UNPROVEN`). If `decision == "RECLASSIFY_BENCHMARK_OR_BIOMARKER"`, `epistemic_state` MUST be either `ESTABLISHED_BENCHMARK` (approved clinical standard-of-care or clinical PD reference: `EALS-013`, `EALS-032`, `EALS-003`) or `CANDIDATE_BIOMARKER` (pre-validation CSF candidate markers/panels: `EALS-017`, `EALS-043`–`EALS-045`). Every `DROP` disposition is strictly scoped to the tested population, regimen, exposure, and clinical/assay endpoint rather than universal falsification of an underlying biological target or pathway; `DEPRIORITIZED_TESTED_REGIMEN` (`EALS-010` ropinirole, `EALS-048` lamotrigine, `EALS-049` dolutegravir, `EALS-051` CoQ10) explicitly separates tested-regimen deprioritization on biomarker, combination, or sensitivity outcomes and exposure margins from definitive single-agent clinical-endpoint falsification.

## 4. `registries/datasets_manifest.csv`
Tracks all `72` SHA-256-locked biomedical datasets, 3D structures, and genome reference maps (`70` external accessions + `2` bundled reference maps) with 64-character SHA-256 digests, partitioned across **`49` `TIER_A_OPEN_REDISTRIBUTABLE` (open/redistributable), `21` `TIER_B_PUBLISHER_HTTPS_FETCH` (direct publisher/Zenodo/Europe PMC/GEO/PRIDE HTTPS downloads, including non-commercial `DS_ZENODO_18931240_ZFHX3` and `DS_SHIBATA2026_SETD5_ESM`), and `2` `TIER_C_DUA_OR_BASELINE`** (registered-access Synapse entries `DS003_PB` `syn51105515` and `DS026_FUJITA` `syn52335732`), storing canonical fetch URLs and access instructions in `canonical_fetch_url_or_instructions` (paired with per-file relative paths, redistribution tiers, byte sizes, and SHA-256 hashes in `schemas/dataset_files_lock.json`).

**Columns:**
`dataset_id,domain,local_relpath,upstream_explore_relpath,accession_or_doi,license_or_access,size_bytes,sha256,relevant_candidates,description,redistribution_tier,canonical_fetch_url_or_instructions`

## 5. `registries/evidence_ledger.csv`
Stores `170` atomic, header-resolved quantitative, structural, and bibliographic findings (`EV-B1-*` through `EV-P4-009`, including portfolio-wide governance row `EV-P3A-004` [`carbon_id=PORTFOLIO_WIDE`], which is retained in `statistical_models_and_contrasts.csv` [`222/222`] while per-candidate explorer views display the `221` candidate-specific rows).

**Columns:**
`evidence_id,carbon_id,subnode_id,analysis_run_id,source_type,source_id_or_locator,cohort_and_stratum,assay_and_contrast,effect_direction,effect_estimate,p_value,fdr_or_adjusted_p,sample_size_n,epistemic_weight,notes`

## 6. `registries/analysis_runs.csv`
Logs all `97` core computational, genomic, structural, and statistical analysis runs (`CAR-RUN-000` [displayed as `RUN-INIT-000` in Explorer] through `RUN-P4-051`, paired with the `8` single-command Flagship Monograph reproducers in the Explorer's `105`-pipeline Replication Workbench).

**Columns:**
`analysis_run_id,phase_batch,script_relpath,output_artifacts,datasets_used,tools_and_skills_used,reproduced_verified,run_timestamp_utc,summary`

## 7. `registries/phase2_multiplex_intervals.csv`
Coordinate-only (`GRCh38` 1-based closed, zero synthetic oligomer sequences) cis-regulatory splice-rescue intervals (`12` rows) ranked across `KCNQ2`, `UNC13A`, `STMN2`, and `G2E3`.

**Columns:**
`candidate_id,gene_symbol,multiplex_tier,rank_within_gene,interval_id,chrom,grch38_start,grch38_end,strand,length_bp,mode,gc_pct,tm_moe_c,tm_phys_pops_c,dg37_kcal,cpg_dinucs,max_self_stem_bp,iss_motifs,ese_motifs,tdp43_ug_dinucs,wt_bystander_sponge_flag,mean_avi_phred,max_avi_phred,boundary_dist_bp,composite_score,analysis_run_id`

## 8. `registries/phase3_sso_offtarget_audit.csv`
Exhaustive human spliced-transcriptome (`GENCODE v46` transcripts, exon-exon junctions, and coding coordinates) and genome-wide nascent pre-mRNA (`GGGenome hg38` ungapped `0–2 mm`, `1-nt` bulge, and `18-bp` sub-core scans crossed against internal splice boundaries, 7-lineage CNS expression, and `gnomAD v4.1` gene constraint) off-target hybridization screen across all `12` core splice intervals.

**Columns:**
`candidate_id,gene_symbol,rank_within_gene,interval_id,length_bp,tm_phys_pops_c,gggenome_max_mm_queried,spliced_0mm_genes,spliced_1mm_genes,spliced_2mm_pc_genes,spliced_wobble_only_pc_genes,premRNA_0mm_sense_genes,premRNA_1mm_sense_genes,premRNA_1mm_splice50bp_genes,premRNA_wobble_only_splice50bp_pc_genes,premRNA_2mm_splice25bp_pc_genes,bulge_1nt_steric_pc_genes,sub18_core_steric_pc_genes,flagged_constrained_neuronal_hits,offtarget_safety_status,analysis_run_id`

## 9. `registries/phase3_execution_readiness.csv`
Scientific actionability & experimental-gate staging (separating causal human genetics/pathology anchor strength from clinical `TRL` readiness), atomic 1-domain-per-token hurdle decomposition, sequential single-to-multiplex IND staging, empirical (`MEASURED_*`) vs. modeled-estimate (`COARSE_PRIOR_ONLY:*`) separation, and backup-modality symmetry across the `17` non-dropped curated survivors (`4 KEEP_CORE` + `13 KEEP_EXPLORATORY_UNPROVEN`).

> **Archival Stage-Ledger Errata Policy (Frozen Historical Stage Ledgers vs. Active Canonical Views):** The `10` pre-living foundational intake, screening, and stage-snapshot ledgers (`candidate_intake_ledger.csv`, `subnode_dissection.csv`, `candidate_decisions.csv`, `evidence_ledger.csv`, `phase2_multiplex_intervals.csv`, `phase3_sso_offtarget_audit.csv`, `phase3_execution_readiness.csv`, `phase3b_denovo_candidates.csv`, `phase3b_denovo_sso_intervals.csv`, and `phase3b_denovo_evidence.csv`) are preserved verbatim as immutable historical stage provenance snapshots (superseded curated-stage verdicts, tiers, `gnomAD v4.1.0` flat-TSV numbers, or archival text such as `Ma 2022` denominator phrasing or `ATG4B` KD PSI `0.243` vs `dPSI +0.215` remain intact as audit history). Prospective governance, immutable accession/alias mapping, live `gnomAD v4.1.1` constraint, verified precision errata, exact statistical contrast provenance, cohort-overlap donor accounting, dataset-manifest metadata, clinical-trial syncs, and living-evidence updates are maintained deterministically across the `11` active/append-only canonical ledgers: `candidate_accessions.csv`, `phase4_unified_portfolio.csv`, `phase4_unified_cis_intervals.csv`, `statistical_models_and_contrasts.csv`, `cohort_overlap_map.csv`, `datasets_manifest.csv`, `clinical_trials_ledger.csv`, `analysis_runs.csv`, `living_evidence_candidates.csv`, `living_evidence_candidate_evidence.csv`, and `living_evidence_updates.csv` (and projected cleanly into all rendered monographs and Explorer views).

**Columns:**
`priority_rank_overall,candidate_id,gene_or_drug,primary_modality_specific,phase2_decision_tier,epistemic_state,clinical_readiness_trl,next_gate_experimental_class,primary_evidence_basis,model_prior_dependency,unsolved_hurdle_count,unsolved_hurdles_structured,regulatory_ind_staging,phase3a_safety_or_generalization_gate,backup_modality,backup_class_warning,backup_delivery_pk_hurdle,backup_lost_target,scientific_actionability_tier,analysis_run_id`

## 10. `registries/phase3b_denovo_candidates.csv`
Systematic multi-omic discovery candidates (`DN-01`–`DN-19`, strictly `1` atomic HGNC gene or screened drug per row with `0` overlap against `candidate_intake_ledger.csv` + `subnode_dissection.csv`), combining the Untested != Falsified triage rule (`UNPROVEN_UNTESTED != FALSIFIED`) with `TRL` vs scientific actionability separation, atomic `;`-delimited hurdles, and empirical (`MEASURED_*`) vs. modeled-estimate (`COARSE_PRIOR_ONLY:*`) basis tags.

**Columns:**
`denovo_id,discovery_funnel,gene_or_drug,candidate_type,primary_modality_specific,mechanism_summary,causal_vs_reactive_assessment,epistemic_state,decision,clinical_readiness_trl,next_gate_experimental_class,primary_evidence_basis,model_prior_dependency,unsolved_hurdle_count,unsolved_hurdles_structured,scientific_actionability_tier,factual_justification,discriminating_next_test,supporting_denovo_evidence_ids,analysis_run_id`

## 11. `registries/phase3b_denovo_sso_intervals.csv`
Coordinate-only (`GRCh38` 1-based closed, zero raw oligomer nucleotide sequences) de novo steric-SSO / `3'Ext` search windows (`16` rows) paired upfront with the `254,070`-transcript `GENCODE v46` and `GGGenome hg38` nascent pre-mRNA off-target safety screen and AlphaGenome Atlas locus links.

**Columns:**
`denovo_id,gene_symbol,rank_within_gene,interval_id,chrom,grch38_start,grch38_end,strand,length_bp,cis_mechanism_class,gc_pct,tm_phys_pops_c,dg37_kcal,cpg_dinucs,max_self_stem_bp,ese_motifs,mean_avi_phred,max_avi_phred,boundary_dist_bp,composite_score,gggenome_max_mm_queried,spliced_0mm_genes,spliced_1mm_genes,spliced_2mm_pc_genes,spliced_wobble_only_pc_genes,premRNA_0mm_sense_genes,premRNA_1mm_sense_genes,premRNA_1mm_splice50bp_genes,premRNA_wobble_only_splice50bp_pc_genes,premRNA_2mm_splice25bp_pc_genes,bulge_1nt_steric_pc_genes,sub18_core_steric_pc_genes,flagged_constrained_neuronal_hits,offtarget_safety_status,alphagenome_atlas_url,analysis_run_id`

## 12. `registries/phase3b_denovo_evidence.csv`
Atomic, single-contrast primary quantitative and clinical/structural evidence rows (`32` `EV-P3B-*` rows) backing `phase3b_denovo_candidates.csv`, validated under the identical `provenance_gates.py` rules (`p_value <= fdr_or_adjusted_p`, no `"NA"`/`"0.99"` placeholders, donor-level `sample_size_n`) as `evidence_ledger.csv`.

**Columns:**
`evidence_id,carbon_id,subnode_id,analysis_run_id,source_type,source_id_or_locator,cohort_and_stratum,assay_and_contrast,effect_direction,effect_estimate,p_value,fdr_or_adjusted_p,sample_size_n,epistemic_weight,notes`

## 13. `registries/phase4_unified_portfolio.csv`
Canonical unified master portfolio (`62` rows = disjoint union of `33` curated clinical/genetic programs + `19` multi-omic screen nominations + `10` living-evidence intake programs: `3 KEEP_CORE`, `37 KEEP_EXPLORATORY_UNPROVEN`, `7 RECLASSIFY_BENCHMARK_OR_BIOMARKER` [`3 ESTABLISHED_BENCHMARK` + `4 CANDIDATE_BIOMARKER`], `15 DROP` [`6 FALSIFIED_CLINICAL` + `5 FALSIFIED_PK_SAFETY` + `4 DEPRIORITIZED_TESTED_REGIMEN`]), paired 1-to-1 with immutable `EALS-001`–`EALS-062` accessions and indexed `1..62` across `TIER_1_ACTIONABLE_NOW` (`0`), `TIER_2_FOCUSED_GATE_FIRST` (`5`: `EALS-001`, `EALS-002`, `EALS-006`, `EALS-030`, `EALS-031`), `TIER_3_EXPLORATORY_DISCOVERY` (`23`), `TIER_4_PARKED_INSUFFICIENT_EVIDENCE` (`11`, preserving `KEEP_EXPLORATORY_UNPROVEN` / `UNPROVEN_UNTESTED`), `COMPANION_PROTOCOL_ONLY` (`1`), `BIOMARKER_BENCHMARK_ONLY` (`7`), and `DROPPED_FALSIFIED_EXCLUDED` (`15`) under scientific actionability, `13` unified `primary_evidence_basis` enums ordered under a strictly monotonic 10-step `EVIDENCE_BASIS_ORDER` (spanning `MEASURED_HUMAN_GENETICS_AND_PATHOLOGY`, `MEASURED_HUMAN_RCT_OR_CLINICAL_TRIAL`, `MEASURED_HUMAN_TDP43_PATHOLOGY_AND_RESCUE`, `MEASURED_HUMAN_RCT_SUBGROUP`, `MEASURED_C9FTD_FRACTION_PROTEOMICS`, `MEASURED_HUMAN_SPATIAL_OR_SNRNA`, `MEASURED_HUMAN_CSF_PROTEOMICS`, `MEASURED_HUMAN_POSTMORTEM_SPLICING_AND_IN_VITRO_PROTEIN`, `MEASURED_HUMAN_PK_AND_SAFETY`, `MEASURED_HUMAN_PK_AND_IPSC_SCREEN`, `MEASURED_HUMAN_BULK_RNA_AND_PRECLINICAL_RESCUE`, `MEASURED_HUMAN_BULK_RNA_AND_IN_VITRO_SPLICING`, and `PROTOCOL_STAGE_GATING_ONLY`), the unproven-is-not-falsified triage rule, atomic `;`-delimited hurdles, and promoted `GRCh38` cis-interval off-target statuses (`scripts/phase4_gates.py`). Row ordering (`unified_rank` in `work/phase4_final_synthesis/scripts/_phase4_helpers.py`, `portfolio_sort_key`) uses purely deterministic structural fields with zero hardcoded editorial ID overrides: active tiers (`TIER_1`–`TIER_4` and `COMPANION_PROTOCOL_ONLY`) sort evidence-first by `(tier, decision_is_not_core, primary_evidence_basis_order, unsolved_hurdle_count, accession_id)`; `BIOMARKER_BENCHMARK_ONLY` sorts by `(ESTABLISHED_BENCHMARK before CANDIDATE_BIOMARKER, primary_evidence_basis_order, unsolved_hurdle_count, accession_id)`; and `DROPPED_FALSIFIED_EXCLUDED` sorts by `(FALSIFIED_CLINICAL -> FALSIFIED_PK_SAFETY -> DEPRIORITIZED_TESTED_REGIMEN -> ARTIFACT_CONFOUNDED, accession_id)`. Similarly, `biological_evidence_sort_key` (`Evidence #Rk`) sorts deterministically by `(portfolio_band, primary_evidence_basis_order, decision_is_not_core, tier, unsolved_hurdle_count, accession_id)`. Within Tier 3, Tier 4, Benchmark/Biomarker, and Drop bands, row numbers reflect this deterministic structural listing rather than calibrated probability of clinical success.

**Columns:**
`unified_rank,accession_id,portfolio_id,origin_phase,origin_subcohort,track,gene_or_drug,candidate_type,primary_modality_specific,epistemic_state,decision,scientific_actionability_tier,clinical_readiness_trl,next_gate_experimental_class,primary_evidence_basis,model_prior_dependency,unsolved_hurdle_count,unsolved_hurdles_structured,lead_cis_interval_id,lead_offtarget_safety_status,key_quantitative_anchor,discriminating_next_test,source_registry_ref,analysis_run_id`

## 14. `registries/phase4_unified_cis_intervals.csv`
Unified coordinate-only (`GRCh38` 1-based closed, zero raw oligomer nucleotide sequences) cis-regulatory search-window registry (`35` rows across `13` ALS target loci: `12` core splice-rescue intervals + `16` systematic discovery intervals + `7` extended-microwalk windows across `TRAPPC12`, `KCNQ2`, `UNC13A`, `STMN2`, `ELK1`, and `DNAJB2`) paired 1-to-1 with `EALS-NNN` / `EALS-NNN.k` accessions, human spliced-transcriptome (`254,070` `GENCODE v46` transcripts), and `GGGenome hg38` nascent pre-mRNA off-target safety classifications.

**Columns:**
`unified_interval_order,origin_phase,accession_id,subnode_accession_id,portfolio_id,subnode_or_cand_id,gene_symbol,program_role,rank_within_gene,is_promoted_lead,interval_id,chrom,grch38_start,grch38_end,strand,length_bp,cis_mechanism_or_mode,gc_pct,tm_phys_pops_c,dg37_kcal,cpg_dinucs,max_self_stem_bp,ese_motifs,mean_avi_phred,max_avi_phred,boundary_dist_bp,composite_score,spliced_0mm_genes,spliced_1mm_genes,spliced_2mm_pc_genes,spliced_wobble_only_pc_genes,premRNA_0mm_sense_genes,premRNA_1mm_sense_genes,premRNA_1mm_splice50bp_genes,premRNA_wobble_only_splice50bp_pc_genes,premRNA_2mm_splice25bp_pc_genes,bulge_1nt_steric_pc_genes,sub18_core_steric_pc_genes,flagged_constrained_neuronal_hits,offtarget_safety_status,source_offtarget_run_id,analysis_run_id`

## 15. `registries/statistical_models_and_contrasts.csv`
Exact 1-to-1 statistical model, sample-unit, covariate-vs-multiplicity $p$-value, cohort-overlap, and 64-character SHA-256 provenance ledger across all `222` primary evidence rows (`170` `evidence_ledger.csv` + `32` `phase3b_denovo_evidence.csv` + `20` `living_evidence_candidate_evidence.csv`).

**Columns:**
`evidence_id,analysis_run_id,inference_class,statistical_unit,n_statistical_units,n_unique_donors_or_participants,exact_contrast,model_formula_or_test,effect_metric,effect_estimate,se_or_ci95,unadjusted_or_primary_nominal_p,covariate_adjusted_nominal_p,multiplicity_adjusted_p,multiple_testing_family,missingness_or_exclusion_rule,overlap_group_id,anchor_type,anchor_relpath,sha64`

## 16. `registries/cohort_overlap_map.csv`
Explicit participant-sharing and nested-sampling matrix across all `23` empirical shared-donor / shared-lineage / shared-placebo cohort clusters (`OVL_NYGC_POSTMORTEM`, `OVL_MIT_PINEDA_CORTEX`, `OVL_EDINBURGH_SNRNA`, `OVL_TRAUTWIG_CSF`, `OVL_SPILLMAN_FRACTIONS`, `OVL_IN_VITRO_TDP43_KD`, `OVL_ANSWERALS_IPSC`, `OVL_PAIRED_AND_NESTED_TISSUE`, `OVL_ROSMAP_BANNER_DLPFC`, `OVL_CREATE_BENATAR_PREFALS`, `OVL_ULM_DZNE_BIOMARKERS`, `OVL_GUISE_2024_NANOPOTS`, `OVL_MIROCALS_N220`, `OVL_HEALEY_SHARED_PLACEBO`, `OVL_NEALS_CSF`, `OVL_NAGOYA_BOLOGNA_BIOFINDER`, `OVL_OXFORD_AMBROSIA_UK_CSF`, `OVL_BARRETTO_LSC_MTC`, `OVL_NIH_CERVICAL_SNRNA`, `OVL_PROJECT_MINE_WGS_EXOME`, `OVL_UKB_OLINK_PLASMA`, `OVL_UCSF_ALLFTD_CSF`, `OVL_UNC_DUKE_CYTOF_PBMC`).

**Columns:**
`overlap_group_id,cluster_name,datasets_involved,overlap_mechanism,donor_accounting_and_anti_pseudoreplication_rule,canonical_model_formula`

## 17. `registries/living_evidence_updates.csv`
Chronological living-evidence, clinical-trial readout, and structural/genomic model-revision ledger (`184` rows: `UPD-*`), tracking explicit before/after revisions (`prior_state_or_assumption` vs `new_evidence_or_revision`), portfolio & gate consequences, verified primary identifiers, and reproducible verification anchors. Releases `>= v2.5.0` enforce atomic single-topic bounds (`headline <= 14 words`, `decision_impact <= 50 words`, `new_evidence_or_revision <= 260 words`, `<= 2` sub-points).

**Columns:**
`update_id,date_iso,release_tag,update_category,affected_ids,decision_impact,headline,prior_state_or_assumption,new_evidence_or_revision,portfolio_and_gate_consequence,primary_sources,verification_anchor`

## 18. `registries/candidate_accessions.csv`
Canonical immutable ExploreALS accession & fuzzy-alias master ledger (`80` rows = `62` `CANDIDATE` rows `EALS-001`–`EALS-062` in deterministic ledger-ingestion order + `18` `SUBUNIT` rows `EALS-014.1`–`EALS-023.6`), bridging `EALS-NNN` accessions to curated-stage `legacy_id` foreign keys (`C001`–`C024`, `S01`–`S09`, `DN-01`–`DN-19`, `L01`–`L10`, `C014-N1`–`C023-N6`) and HGNC/INN search aliases.

**Columns:**
`accession_id,legacy_id,entity_kind,parent_accession_id,origin_phase,primary_symbol_or_inn,search_aliases`

## 19. `registries/living_evidence_candidates.csv`
Dedicated post-baseline living-evidence candidate intake ledger (`L01`–`L10`, strictly `1` atomic HGNC gene or drug per row with `0` overlap against `candidate_intake_ledger.csv`, `subnode_dissection.csv`, and `phase3b_denovo_candidates.csv`), enforcing the unproven-is-not-falsified triage rule (`UNPROVEN_UNTESTED != FALSIFIED`), `TRL` vs scientific actionability separation, and atomic `;`-delimited validation steps while preserving immutable archival source tables.

**Columns:**
`living_id,origin_subcohort,gene_or_drug,candidate_type,primary_modality_specific,mechanism_summary,causal_vs_reactive_assessment,epistemic_state,decision,clinical_readiness_trl,next_gate_experimental_class,primary_evidence_basis,model_prior_dependency,unsolved_hurdle_count,unsolved_hurdles_structured,scientific_actionability_tier,factual_justification,discriminating_next_test,supporting_living_evidence_ids,analysis_run_id`

## 20. `registries/living_evidence_candidate_evidence.csv`
Atomic, single-contrast primary quantitative and structural/safety evidence rows (`20` `EV-LIV-*` rows) backing `living_evidence_candidates.csv`, validated under the identical `provenance_gates.py` rules (`p_value <= fdr_or_adjusted_p`, no `"NA"`/`"0.99"` placeholders, donor-level `sample_size_n`) and 1-to-1 SHA-256 `statistical_models_and_contrasts.csv` mapping as `evidence_ledger.csv` and `phase3b_denovo_evidence.csv`.

**Columns:**
`evidence_id,carbon_id,subnode_id,analysis_run_id,source_type,source_id_or_locator,cohort_and_stratum,assay_and_contrast,effect_direction,effect_estimate,p_value,fdr_or_adjusted_p,sample_size_n,epistemic_weight,notes`

## 21. `registries/clinical_trials_ledger.csv`
Deterministic 1-to-1 ClinicalTrials.gov v2 registry ledger (`319` rows; `347` total trials / registry records when paired with `28` tracked international registry studies, corresponding to `344` unique clinical protocols after deduplicating 3 dual-registered EUCT/NCT pairs: UNITE-ALS `NCT07023835` / `EUCT:2025-522580-15-00`, AB23005 `NCT07174492` / `EUCT:2024-511244-12-01`, and AB19001 `NCT03127267` / `EUCT:2024-516671-33-00`) compiled directly from `schemas/verified_citations_lock.json["ncts"]` via `scripts/build_clinical_trials_ledger.py`, separating `brief_title` and `official_title` verbatim from ClinicalTrials.gov v2, preserving registry-native `enrollment_type`, `primary_completion_date_type`, and `completion_date_type` (`ESTIMATED` vs `ACTUAL`), cross-linked to shipped `EALS-NNN` candidate accessions (`NONE` when not tied to a portfolio target), tagged by `trial_role` (`ACTIVE_PORTFOLIO_READOUT`, `PORTFOLIO_BENCHMARK_OR_HISTORY`, `SAFETY_OR_FUTILITY_BENCHMARK`, `EXTERNAL_WATCHLIST`, `HISTORICAL_OR_COMPARATOR_REFERENCE`), classified by `indication_scope` (`ALS_CLINICAL`, `HEALTHY_VOLUNTEER_PK_PD`, `MIXED_NEURODEGENERATION_INCLUDES_ALS`, `NON_ALS_MECHANISM_OR_SAFETY_COMPARATOR`), and anchored by `verified_as_of_date`.

**Columns:**
`nct_id,brief_title,official_title,overall_status,phases,enrollment,enrollment_type,has_results,primary_completion_date,primary_completion_date_type,completion_date,completion_date_type,last_update_post_date,sponsor,affected_eals_ids,trial_role,indication_scope,verified_as_of_date`

## 22. JSON Lock Manifests (`schemas/*.json`)
- **`schemas/dataset_files_lock.json`**: Per-file byte sizes and 64-character SHA-256 checksums across all `72` `datasets_manifest.csv` entries (supporting cross-platform `LF`/`CRLF` text normalization on directory-level reference bundles).
- **`schemas/verified_citations_lock.json`**: Live-verified metadata lock across `PMID`, `NCT`, and `DOI` identifiers (international trial registry IDs such as `EUCT` [EU CTIS], `CTR`, `ACTRN`, `ISRCTN`, `ChiCTR`, and `jRCT` are verified inline against primary registries), preventing unverified bibliographic or clinical-registry citations across registries and rendered HTML/Markdown reports.
