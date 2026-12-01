"""Shared verified dataset loaders and anti-pseudoreplication guardrails."""

from .cohorts import (
    load_brown2022_splicing,
    load_bye2025_screen,
    load_spillman2026_fractions,
)
from .guards import (
    ALLOWED_MODALITIES,
    assert_1based_exon_coords,
    assert_binary_covariate_encoded,
    assert_contrast_pair,
    assert_disjoint_group_match,
    assert_modality,
    assert_unique_donors,
    assert_unique_id_column,
    audit_external_table_integrity,
    download_https_structure,
    flag_relative_depth_outliers,
    iter_openpyxl_header_dicts,
    load_portfolio_gene_symbols,
    read_xlsx_sparse_safe,
    resolve_col,
    resolve_dataset_path,
)
from .spatial_snrna import (
    PINEDA_COMPOSITE_CELLTYPES,
    load_edinburgh_pseudobulk,
    load_oneill2025_subtypes,
    load_pineda2024_pseudobulk,
    load_zhang2026_spatial,
)

__all__ = [
    "ALLOWED_MODALITIES",
    "PINEDA_COMPOSITE_CELLTYPES",
    "assert_1based_exon_coords",
    "assert_binary_covariate_encoded",
    "assert_contrast_pair",
    "assert_disjoint_group_match",
    "assert_modality",
    "assert_unique_donors",
    "assert_unique_id_column",
    "audit_external_table_integrity",
    "download_https_structure",
    "flag_relative_depth_outliers",
    "iter_openpyxl_header_dicts",
    "load_brown2022_splicing",
    "load_bye2025_screen",
    "load_edinburgh_pseudobulk",
    "load_oneill2025_subtypes",
    "load_pineda2024_pseudobulk",
    "load_portfolio_gene_symbols",
    "load_spillman2026_fractions",
    "load_zhang2026_spatial",
    "read_xlsx_sparse_safe",
    "resolve_col",
    "resolve_dataset_path",
]
