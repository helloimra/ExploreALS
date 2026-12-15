"""v2.12.7 prospective portfolio overrides (zero diff on all frozen historical CSVs).

Completes whole-surface Barretto GSE330224 spatial Visium provenance cleanup (RUN-P4-036,
UPD-2026-12-15-05) on active portfolio row L02 (EALS-054 NADSYN1), complementing the v2.12.6
EALS-055 fix and prospective _public_taxonomy.py / _dossier_provenance_resolver.py sanitizers.
"""
from __future__ import annotations

V2127_PORTFOLIO_CELL_OVERRIDES: dict[str, dict[str, object]] = {
    "L02": {
        "key_quantitative_anchor_replacements": [
            (
                "NYGC Visium lumbar ventral horn (-0.088, p=0.437)",
                "Barretto Visium lumbar ventral horn (GSE330224, -0.088, p=0.437)",
            ),
        ],
    },
}
