"""Deterministically compile registries/clinical_trials_ledger.csv from schemas/verified_citations_lock.json.

Every NCT title, overall_status, phase, enrollment, has_results, completion dates, and sponsor is read
verbatim from schemas/verified_citations_lock.json["ncts"], cross-indexed against active ExploreALS
registries for affected_eals_ids, trial_role, and indication_scope.
"""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from carbon_als.accessions import legacy_to_accession  # noqa: E402

LOCK_PATH = ROOT / "schemas" / "verified_citations_lock.json"
REG_DIR = ROOT / "registries"
OUT_CSV = REG_DIR / "clinical_trials_ledger.csv"

VERIFIED_AS_OF_DATE = "2026-12-05"
VERIFIED_DATE_OVERRIDES: dict[str, str] = {
    "NCT04220021": "2026-12-10",
    "NCT05966038": "2026-12-10",
    "NCT02223598": "2026-12-11",
    "NCT03693781": "2026-12-11",
    "NCT03713892": "2026-12-11",
    "NCT04768972": "2026-12-11",
    "NCT05237284": "2026-12-11",
    "NCT07862959": "2026-12-11",
    "NCT05374278": "2026-12-12",
    "NCT06899230": "2026-12-12",
    "NCT04745299": "2026-12-13",
    "NCT05151471": "2026-12-13",
    "NCT05508074": "2026-12-13",
    "NCT05903690": "2026-12-13",
    "NCT07688239": "2026-12-13",
    "NCT07987694": "2026-12-13",
    "NCT04856982": "2026-12-14",
    "NCT05683860": "2026-12-14",
    "NCT06556394": "2026-12-14",
    "NCT06671236": "2026-12-14",
    "NCT06973629": "2026-12-14",
    "NCT07080801": "2026-12-14",
    "NCT07088159": "2026-12-14",
    "NCT07095712": "2026-12-14",
    "NCT07138014": "2026-12-14",
    "NCT07169175": "2026-12-14",
    "NCT07290062": "2026-12-14",
    "NCT07294144": "2026-12-14",
    "NCT07401121": "2026-12-14",
    "NCT07743268": "2026-12-14",
    "NCT04455633": "2026-12-14",
    "NCT04662281": "2026-12-14",
    "NCT06203002": "2026-12-14",
    "NCT04562831": "2026-12-14",
    "NCT04722991": "2026-12-14",
    "NCT06402123": "2026-12-14",
    "NCT06961344": "2026-12-14",
    "NCT07364513": "2026-12-14",
    "NCT02193074": "2026-12-15",
    "NCT02292537": "2026-12-15",
    "NCT02623699": "2026-12-15",
    "NCT03070119": "2026-12-15",
    "NCT00035815": "2026-12-15",
    "NCT01709149": "2026-12-15",
    "NCT01753076": "2026-12-15",
    "NCT02496767": "2026-12-15",
    "NCT03160898": "2026-12-15",
    "NCT04944784": "2026-12-15",
    "NCT05156320": "2026-12-15",
    "NCT05794139": "2026-12-15",
    "NCT06414954": "2026-12-15",
    "NCT06441682": "2026-12-15",
    "NCT06482437": "2026-12-15",
    "NCT07287982": "2026-12-15",
    "NCT02519036": "2026-12-15",
    "NCT03186989": "2026-12-15",
    "NCT03342053": "2026-12-15",
    "NCT03761849": "2026-12-15",
    "NCT04089566": "2026-12-15",
    "NCT04494256": "2026-12-15",
    "NCT04931862": "2026-12-15",
    "NCT05032196": "2026-12-15",
    "NCT05683860": "2026-12-15",
    "NCT03491462": "2026-12-16",
    "NCT03666988": "2026-12-16",
    "NCT03945279": "2026-12-16",
    "NCT04374136": "2026-12-16",
    "NCT04747431": "2026-12-16",
    "NCT05053035": "2026-12-16",
    "NCT05111249": "2026-12-16",
    "NCT01999803": "2026-12-16",
    "NCT00068913": "2026-12-17",
    "NCT00690118": "2026-12-17",
    "NCT00954642": "2026-12-17",
    "NCT04903509": "2026-12-17",
    "NCT05021991": "2026-12-17",
    "NCT05122650": "2026-12-17",
    "NCT03887325": "2026-12-17",
    "NCT05378074": "2026-12-17",
    "NCT07955857": "2026-12-17",
    "NCT02469896": "2026-12-18",
    "NCT02906020": "2026-12-18",
    "NCT03235752": "2026-12-18",
    "NCT03523728": "2026-12-18",
    "NCT04221451": "2026-12-18",
    "NCT04562831": "2026-12-18",
    "NCT04963270": "2026-12-18",
    "NCT05206773": "2026-12-18",
    "NCT05222906": "2026-12-18",
    "NCT05959850": "2026-12-18",
    "NCT06411912": "2026-12-18",
    "NCT01925196": "2026-12-19",
    "NCT04116606": "2026-12-19",
    "NCT04414345": "2026-12-19",
    "NCT04654689": "2026-12-19",
    "NCT04729907": "2026-12-19",
    "NCT05299658": "2026-12-19",
    "NCT06201650": "2026-12-19",
    "NCT07017946": "2026-12-19",
    "NCT07023835": "2026-12-19",
    "NCT07118319": "2026-12-19",
    "NCT07268833": "2026-12-19",
    "NCT07290062": "2026-12-19",
    "NCT07444476": "2026-12-19",
    "NCT07987694": "2026-12-19",
    "NCT07989228": "2026-12-19",
    "NCT07990970": "2026-12-19",
    "NCT03488524": "2026-12-19",
    "NCT07396818": "2026-12-19",
    "NCT07703462": "2026-12-19",
    "NCT07834450": "2026-12-19",
    "NCT07922031": "2026-12-19",
    "NCT04363684": "2026-12-20",
    "NCT05184569": "2026-12-20",
    "NCT00136110": "2026-12-20",
    "NCT01786174": "2026-12-20",
    "NCT01665144": "2026-12-20",
    "NCT06141486": "2026-12-20",
    "NCT03435861": "2026-12-20",
    "NCT02646982": "2026-12-20",
    "NCT04322149": "2026-12-20",
    "NCT05218668": "2026-12-22",
    "NCT01935518": "2026-12-22",
    "NCT02238626": "2026-12-22",
    "NCT02714036": "2026-12-22",
    "NCT01982942": "2026-12-22",
    "NCT05321069": "2026-12-22",
    "NCT05321082": "2026-12-22",
    "NCT03888222": "2026-12-22",
    "NCT03655236": "2026-12-22",
    "NCT05424276": "2026-12-22",
    "NCT03205488": "2026-12-22",
    "NCT07321860": "2026-12-22",
    "NCT04057898": "2026-12-22",
    "NCT04744532": "2026-12-22",
    "NCT03792490": "2026-12-22",
}
NCT_RE = re.compile(r"\b(NCT\d{8})\b")
LEDGER_COLS = [
    "nct_id",
    "brief_title",
    "official_title",
    "overall_status",
    "phases",
    "enrollment",
    "enrollment_type",
    "has_results",
    "primary_completion_date",
    "primary_completion_date_type",
    "completion_date",
    "completion_date_type",
    "last_update_post_date",
    "sponsor",
    "affected_eals_ids",
    "trial_role",
    "indication_scope",
    "verified_as_of_date",
]

ALS_TITLE_RE = re.compile(
    r"\b(?:ALS|amyotrophic|motor\s+neurone?\s+disease|MND|SOD1|FUS|"
    r"HEALEY|MIROCALS|EXPERTS-ALS|MND-SMART|COURAGE-ALS|PHOENIX|ADORE|ANQUR|CONQUR|"
    r"ALSTARS|DAZALS|FUSION|VALOR|ATLAS|LIGHTHOUSE|HIMALAYA|MERIDIAN|CENTAUR|ORARIALS|PRE-fALS|tofersen)\b",
    re.IGNORECASE,
)
HV_TITLE_RE = re.compile(
    r"\b(?:healthy\s+(?:participants?|volunteers?|adults?|male\s+subjects?|subjects?)|SAD\s+and\s+MAD|"
    r"Single\s+and\s+Multiple\s+Ascending\s+Doses?)\b",
    re.IGNORECASE,
)
ALS_EXPLICIT_NCTS = {
    "NCT03070119", "NCT03912987", "NCT06408727", "NCT06891716", "NCT07088159",
    "NCT02039401", "NCT03068754", "NCT03280056", "NCT03487263", "NCT03652805",
    "NCT03755167", "NCT04245709", "NCT04322149", "NCT04326283", "NCT04632225",
    "NCT04840823", "NCT05006352", "NCT05053035", "NCT05176093", "NCT06351592",
    "NCT06671236", "NCT02496767", "NCT03491462", "NCT03945279", "NCT01999803", "NCT00690118",
    "NCT00136110", "NCT01786174",
    "NCT05218668", "NCT01935518", "NCT02238626", "NCT02714036",
}
NON_ALS_EXPLICIT_NCTS = {
    "NCT04747431", "NCT05262023", "NCT04834778", "NCT05374278",
    "NCT04722991", "NCT06402123", "NCT06961344", "NCT07364513",
    "NCT02193074", "NCT02292537",
    "NCT05156320", "NCT05794139", "NCT06414954", "NCT06482437", "NCT07287982",
    "NCT02519036", "NCT03186989", "NCT03342053", "NCT03761849", "NCT04089566", "NCT05032196",
    "NCT03666988", "NCT05111249",
    "NCT00068913", "NCT00954642", "NCT05021991", "NCT05122650",
    "NCT03887325", "NCT05378074", "NCT07955857",
    "NCT02906020", "NCT03235752", "NCT03523728", "NCT04221451", "NCT04963270", "NCT05206773", "NCT05222906", "NCT06411912",
    "NCT04116606", "NCT04729907", "NCT07444476",
    "NCT05184569",
    "NCT01665144", "NCT06141486", "NCT03435861", "NCT02646982",
    "NCT01982942", "NCT05321069", "NCT05321082", "NCT03888222", "NCT03655236", "NCT05424276", "NCT03205488",
}
HV_EXPLICIT_NCTS = {"NCT06899230", "NCT04903509"}
MIXED_NEURO_ALS_EXPLICIT_NCTS = {"NCT03174938", "NCT01925196", "NCT04363684"}

# Authoritative atomic role & accession overrides (never polluted by multi-topic update joins)
TRIAL_ROLE_OVERRIDES: dict[str, tuple[str, str]] = {
    "NCT05633459": ("EALS-002", "ACTIVE_PORTFOLIO_READOUT"),
    "NCT07855211": ("EALS-002", "ACTIVE_PORTFOLIO_READOUT"),
    "NCT05667779": ("EALS-003;EALS-005;EALS-006", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT06532396": ("EALS-003;EALS-005;EALS-006", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT06681441": ("EALS-003;EALS-005;EALS-006", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT06714396": ("EALS-003;EALS-005;EALS-006", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT06877624": ("EALS-003;EALS-005;EALS-006", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT07421778": ("EALS-003;EALS-005;EALS-006", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT07161999": ("EALS-031", "ACTIVE_PORTFOLIO_READOUT"),
    "NCT03039673": ("EALS-031", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT02059759": ("EALS-031", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT03241784": ("EALS-031", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT04952155": ("EALS-031", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT06307301": ("EALS-031", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT07883590": ("EALS-030", "ACTIVE_PORTFOLIO_READOUT"),
    "NCT07369076": ("EALS-030", "ACTIVE_PORTFOLIO_READOUT"),
    "NCT07765446": ("EALS-030", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT05492201": ("EALS-030", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT03489200": ("EALS-030;EALS-054", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT03568968": ("EALS-030;EALS-054", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT04562831": ("EALS-030;EALS-054", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT03127267": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT07174492": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT05218668": ("EALS-038;EALS-045", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT01935518": ("EALS-038;EALS-045", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT07442149": ("EALS-019", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT06976268": ("EALS-019", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT05189106": ("EALS-019", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT03921554": ("EALS-019", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT04455633": ("EALS-019", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT04662281": ("EALS-019", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT06203002": ("EALS-019", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT07260877": ("EALS-053", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT07364513": ("EALS-053", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT04722991": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT06402123": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT06961344": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT05163886": ("EALS-020", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT06215755": ("EALS-020", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT06286475": ("EALS-020", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT04082832": ("EALS-026", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT04993755": ("EALS-033", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT04993768": ("EALS-033", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT05613868": ("EALS-033", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT05193994": ("EALS-033;EALS-049", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT06658977": ("EALS-033;EALS-049", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT02437110": ("EALS-033", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT04569435": ("EALS-018", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT04514367": ("EALS-018", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT06510816": ("EALS-018", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT06205121": ("EALS-017", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT05037929": ("EALS-007", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT05595642": ("EALS-007", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT02655315": ("EALS-016", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT00005845": ("EALS-029", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT00005859": ("EALS-029", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT04436497": ("EALS-024;EALS-047", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT04248465": ("EALS-024;EALS-047", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT04579666": ("EALS-024;EALS-047", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT07414212": ("EALS-050;EALS-054", "ACTIVE_PORTFOLIO_READOUT"),
    "NCT05740813": ("EALS-009", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT05842941": ("EALS-009", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT04436510": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT04414345": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT04931862": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT03626012": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT04494256": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT05237284": ("EALS-058", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT01999803": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT05021536": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT05178810": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT04615923": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT05136885": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT04297683": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT04834778": ("NONE", "HISTORICAL_OR_COMPARATOR_REFERENCE"),
    "NCT05397665": ("NONE", "HISTORICAL_OR_COMPARATOR_REFERENCE"),
    "NCT07191912": ("NONE", "HISTORICAL_OR_COMPARATOR_REFERENCE"),
    "NCT06365216": ("NONE", "HISTORICAL_OR_COMPARATOR_REFERENCE"),
    "NCT07321860": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT07023835": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT07875972": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT06665165": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT07906665": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT07660614": ("EALS-052", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT04768972": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT05357950": ("NONE", "HISTORICAL_OR_COMPARATOR_REFERENCE"),
    "NCT04302870": ("EALS-008;EALS-009", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT05407324": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT05279755": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT07050316": ("NONE", "HISTORICAL_OR_COMPARATOR_REFERENCE"),
    "NCT07322003": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT04944784": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT05508074": ("EALS-021;EALS-056", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT05151471": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT07688239": ("EALS-031", "EXTERNAL_WATCHLIST"),
    "NCT04745299": ("NONE", "HISTORICAL_OR_COMPARATOR_REFERENCE"),
    "NCT05903690": ("NONE", "HISTORICAL_OR_COMPARATOR_REFERENCE"),
    "NCT07987694": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT03282916": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT02460679": ("NONE", "HISTORICAL_OR_COMPARATOR_REFERENCE"),
    "NCT03174938": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT04849065": ("NONE", "HISTORICAL_OR_COMPARATOR_REFERENCE"),
    "NCT05039099": ("NONE", "HISTORICAL_OR_COMPARATOR_REFERENCE"),
    "NCT05349721": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT06008249": ("EALS-001", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT06126315": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT06344260": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT06392126": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT06453668": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT06643481": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT06891716": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT07082192": ("EALS-003;EALS-005;EALS-006", "ACTIVE_PORTFOLIO_READOUT"),
    "NCT07142291": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT07259980": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT07571486": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT01884571": ("EALS-027;EALS-031", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT02039401": ("NONE", "HISTORICAL_OR_COMPARATOR_REFERENCE"),
    "NCT02469896": ("EALS-019;EALS-033", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT03068754": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT03280056": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT03487263": ("NONE", "HISTORICAL_OR_COMPARATOR_REFERENCE"),
    "NCT03652805": ("NONE", "HISTORICAL_OR_COMPARATOR_REFERENCE"),
    "NCT03755167": ("NONE", "HISTORICAL_OR_COMPARATOR_REFERENCE"),
    "NCT04066244": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT04245709": ("NONE", "HISTORICAL_OR_COMPARATOR_REFERENCE"),
    "NCT04322149": ("EALS-031", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT04326283": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT04632225": ("NONE", "HISTORICAL_OR_COMPARATOR_REFERENCE"),
    "NCT04840823": ("NONE", "HISTORICAL_OR_COMPARATOR_REFERENCE"),
    "NCT05006352": ("EALS-009", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT05053035": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT05176093": ("NONE", "HISTORICAL_OR_COMPARATOR_REFERENCE"),
    "NCT06351592": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT07047209": ("NONE", "HISTORICAL_OR_COMPARATOR_REFERENCE"),
    "NCT07287397": ("EALS-001;EALS-002;EALS-006;EALS-034", "ACTIVE_PORTFOLIO_READOUT"),
    "NCT07855211": ("EALS-002", "ACTIVE_PORTFOLIO_READOUT"),
    "NCT04220021": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT05966038": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT02223598": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT03693781": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT03713892": ("NONE", "HISTORICAL_OR_COMPARATOR_REFERENCE"),
    "NCT07862959": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT05374278": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT06899230": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT05683860": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT06441682": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT06556394": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT06671236": ("EALS-031", "ACTIVE_PORTFOLIO_READOUT"),
    "NCT06973629": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT07080801": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT07095712": ("NONE", "HISTORICAL_OR_COMPARATOR_REFERENCE"),
    "NCT07138014": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT07169175": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT07294144": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT07401121": ("EALS-001;EALS-002;EALS-006;EALS-034", "ACTIVE_PORTFOLIO_READOUT"),
    "NCT07743268": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT02193074": ("EALS-001;EALS-002;EALS-006", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT02292537": ("EALS-001;EALS-002;EALS-006", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT00035815": ("EALS-061", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT01709149": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT01753076": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT02496767": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT03160898": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT05156320": ("NONE", "HISTORICAL_OR_COMPARATOR_REFERENCE"),
    "NCT05794139": ("NONE", "HISTORICAL_OR_COMPARATOR_REFERENCE"),
    "NCT06414954": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT06482437": ("NONE", "HISTORICAL_OR_COMPARATOR_REFERENCE"),
    "NCT07287982": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT02519036": ("EALS-001;EALS-002;EALS-006", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT03186989": ("EALS-001;EALS-002;EALS-006", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT03342053": ("EALS-001;EALS-002;EALS-006", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT03761849": ("EALS-001;EALS-002;EALS-006", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT04089566": ("EALS-001;EALS-002;EALS-006", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT05032196": ("EALS-001;EALS-002;EALS-006", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT03491462": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT03666988": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT03945279": ("EALS-014", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT05111249": ("EALS-001;EALS-002;EALS-006", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT00068913": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT00690118": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT00954642": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT04903509": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT05021991": ("NONE", "HISTORICAL_OR_COMPARATOR_REFERENCE"),
    "NCT05122650": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT03887325": ("EALS-059", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT05378074": ("EALS-059", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT07955857": ("EALS-059", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT05959850": ("EALS-052", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT06411912": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT02906020": ("EALS-052", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT05222906": ("EALS-052", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT03523728": ("EALS-052", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT04221451": ("EALS-052", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT05206773": ("EALS-052", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT04963270": ("EALS-019", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT03235752": ("EALS-019", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT07990970": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT07989228": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT07118319": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT07017946": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT04654689": ("NONE", "HISTORICAL_OR_COMPARATOR_REFERENCE"),
    "NCT04729907": ("EALS-001;EALS-002;EALS-006", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT04116606": ("NONE", "HISTORICAL_OR_COMPARATOR_REFERENCE"),
    "NCT07444476": ("EALS-001;EALS-002;EALS-006", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT07268833": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT06201650": ("EALS-017;EALS-031", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT01925196": ("EALS-005;EALS-017", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT03488524": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT07396818": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT07703462": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT07834450": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT07922031": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT04363684": ("EALS-005;EALS-017;EALS-042", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT05184569": ("NONE", "HISTORICAL_OR_COMPARATOR_REFERENCE"),
    "NCT00136110": ("EALS-020;EALS-023;EALS-034;EALS-062", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT01786174": ("EALS-031", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT01665144": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT06141486": ("NONE", "EXTERNAL_WATCHLIST"),
    "NCT03435861": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT02646982": ("NONE", "SAFETY_OR_FUTILITY_BENCHMARK"),
}

ACTIVE_STATUSES = {
    "RECRUITING",
    "NOT_YET_RECRUITING",
    "ACTIVE_NOT_RECRUITING",
    "ENROLLING_BY_INVITATION",
    "AVAILABLE",
}


def _clean_text(val: object) -> str:
    if val is None:
        return ""
    return re.sub(r"\s+", " ", str(val)).strip()


def _index_ncts_from_registries() -> dict[str, set[str]]:
    nct_to_eals: dict[str, set[str]] = {}

    def _add(nct: str, eid: str) -> None:
        if not eid or eid in {"NONE", "PORTFOLIO_WIDE"}:
            return
        nct_to_eals.setdefault(nct, set()).add(eid)

    port_fp = REG_DIR / "phase4_unified_portfolio.csv"
    if port_fp.is_file():
        with port_fp.open(encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                aid = r.get("accession_id", "").strip()
                for nct in NCT_RE.findall(" ".join(r.values())):
                    _add(nct, aid)

    dec_fp = REG_DIR / "candidate_decisions.csv"
    if dec_fp.is_file():
        with dec_fp.open(encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                cid = r.get("carbon_id", "").strip()
                try:
                    aid = legacy_to_accession(cid)
                except ValueError:
                    continue
                for nct in NCT_RE.findall(" ".join(r.values())):
                    _add(nct, aid)

    upd_fp = REG_DIR / "living_evidence_updates.csv"
    if upd_fp.is_file():
        with upd_fp.open(encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                aff = [x.strip() for x in r.get("affected_ids", "").split(";") if x.strip() and x.strip().startswith("EALS-")]
                # Strictly single-candidate updates only: never Cartesian-join multi-topic update rows onto unrelated NCTs
                if len(aff) == 1:
                    for nct in NCT_RE.findall(" ".join(r.values())):
                        _add(nct, aff[0])
    return nct_to_eals


def _classify_indication_scope(nct_id: str, title: str) -> str:
    if nct_id in HV_EXPLICIT_NCTS:
        return "HEALTHY_VOLUNTEER_PK_PD"
    if nct_id in MIXED_NEURO_ALS_EXPLICIT_NCTS:
        return "MIXED_NEURODEGENERATION_INCLUDES_ALS"
    if nct_id in ALS_EXPLICIT_NCTS:
        return "ALS_CLINICAL"
    if nct_id in NON_ALS_EXPLICIT_NCTS:
        return "NON_ALS_MECHANISM_OR_SAFETY_COMPARATOR"
    if ALS_TITLE_RE.search(title):
        return "ALS_CLINICAL"
    if HV_TITLE_RE.search(title):
        return "HEALTHY_VOLUNTEER_PK_PD"
    return "NON_ALS_MECHANISM_OR_SAFETY_COMPARATOR"


def build_ledger() -> list[dict[str, str]]:
    lock = json.loads(LOCK_PATH.read_text(encoding="utf-8"))
    ncts_dict: dict[str, dict] = lock.get("ncts", {})
    reg_index = _index_ncts_from_registries()

    rows: list[dict[str, str]] = []
    for nct_id in sorted(ncts_dict):
        rec = ncts_dict[nct_id]
        brief_title = _clean_text(rec.get("brief_title") or rec.get("title"))
        official_title = _clean_text(rec.get("official_title") or brief_title)
        title = brief_title or official_title
        status = _clean_text(rec.get("overall_status") or rec.get("status"))
        phases_raw = rec.get("phases") or []
        phases = ";".join(_clean_text(p) for p in phases_raw if _clean_text(p)) if isinstance(phases_raw, list) else _clean_text(phases_raw)
        enrollment = "" if rec.get("enrollment") is None else str(rec["enrollment"])
        has_results = "true" if rec.get("has_results") is True else ("false" if rec.get("has_results") is False else "")

        ind_scope = _classify_indication_scope(nct_id, title)
        if nct_id in TRIAL_ROLE_OVERRIDES:
            ov_eals, role = TRIAL_ROLE_OVERRIDES[nct_id]
            eals_str = "NONE" if ov_eals == "NONE" else ";".join(sorted(set(ov_eals.split(";"))))
        else:
            linked = sorted(reg_index.get(nct_id, set()))
            if linked:
                eals_str = ";".join(linked)
                role = (
                    "ACTIVE_PORTFOLIO_READOUT"
                    if (status in ACTIVE_STATUSES and ind_scope == "ALS_CLINICAL")
                    else "PORTFOLIO_BENCHMARK_OR_HISTORY"
                )
            else:
                eals_str = "NONE"
                role = "EXTERNAL_WATCHLIST" if status in ACTIVE_STATUSES else "HISTORICAL_OR_COMPARATOR_REFERENCE"

        if role in {"ACTIVE_PORTFOLIO_READOUT", "EXTERNAL_WATCHLIST"}:
            assert status in ACTIVE_STATUSES, f"{nct_id}: active role '{role}' cannot be assigned to status '{status}'"
        if role == "ACTIVE_PORTFOLIO_READOUT":
            assert ind_scope == "ALS_CLINICAL", f"{nct_id}: ACTIVE_PORTFOLIO_READOUT requires ALS_CLINICAL (got '{ind_scope}')"

        rows.append({
            "nct_id": nct_id,
            "brief_title": brief_title,
            "official_title": official_title,
            "overall_status": status,
            "phases": phases or "NA",
            "enrollment": enrollment,
            "enrollment_type": _clean_text(rec.get("enrollment_type")),
            "has_results": has_results,
            "primary_completion_date": _clean_text(rec.get("primary_completion_date")),
            "primary_completion_date_type": _clean_text(rec.get("primary_completion_date_type")),
            "completion_date": _clean_text(rec.get("completion_date")),
            "completion_date_type": _clean_text(rec.get("completion_date_type")),
            "last_update_post_date": _clean_text(rec.get("last_update_post_date")),
            "sponsor": _clean_text(rec.get("sponsor")),
            "affected_eals_ids": eals_str,
            "trial_role": role,
            "indication_scope": ind_scope,
            "verified_as_of_date": VERIFIED_DATE_OVERRIDES.get(nct_id, VERIFIED_AS_OF_DATE),
        })

    with OUT_CSV.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=LEDGER_COLS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return rows


def main() -> None:
    rows = build_ledger()
    n_active = sum(1 for r in rows if r["overall_status"] in ACTIVE_STATUSES)
    n_res = sum(1 for r in rows if r["has_results"] == "true")
    print(f"PASS build_clinical_trials_ledger: {len(rows)} NCTs ({n_active} active/recruiting, {n_res} has_results=true) -> {OUT_CSV.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
