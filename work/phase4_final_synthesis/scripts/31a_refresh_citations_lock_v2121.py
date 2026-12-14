"""Idempotently refresh schemas/verified_citations_lock.json to v2.12.1 and verify EU CTIS snapshots.

1. Removes orphan Arabidopsis DOI alias 10.1038/s41588-025-02293-0 from lock["dois"] and appends it
   to lock["banned_mismatched_ids"], verifying valid Wingo AP DOI 10.1038/s41588-025-02291-2 remains.
2. Locks 3 approved December 2026 Living Watch plasma-proteomics horizon records via live APIs:
   - PMID:43159808 (Shvetcov et al., Dec 9, 2026: APOE e4 systemic immune endophenotype, Answer ALS)
   - DOI:10.64898/2026.12.08.26369462 (medRxiv Dec 9, 2026: Pre-fALS longitudinal compensation-to-collapse)
   - DOI:10.64898/2026.11.15.26368153 (medRxiv Nov 20, 2026: Answer ALS systemic plasma progression)
   with explicit Crossref/NCBI title-concordance verification.
3. Queries live EU CTIS public API for 2025-524019-35-00 (AXN-027-1101: NL planned target 64,
   recruitment start 2026-07-03) and 2025-522580-15-00 (UNITE-ALS / NCT07023835: 2026-11-06 EU
   temporary screening/randomization halt pending HSAC/DSMB hepatic safety review), updates
   EUCT:2025-524019-35-00 in cache/api_snapshots/international_trials_ledger.json (without double-counting
   NCT07023835), and writes a timestamped live verification snapshot.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import urllib.request

ROOT = Path(__file__).resolve().parents[3]
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from carbon_als.public_apis import (  # noqa: E402
    normalize_ctgov_study,
    upsert_verified_citations_lock,
)

LOCK_FP = ROOT / "schemas" / "verified_citations_lock.json"
INTL_FP = ROOT / "cache" / "api_snapshots" / "international_trials_ledger.json"
CACHE_FP = ROOT / "work" / "phase4_final_synthesis" / "cache" / "v2121_lock_refresh_cache.json"
LIVE_SNAP_FP = ROOT / "work" / "phase4_final_synthesis" / "cache" / "v2121_eu_ctis_and_crossref_snapshot.json"

ORPHAN_ARABIDOPSIS_DOI = "10.1038/s41588-025-02293-0"
VALID_WINGO_DOI = "10.1038/s41588-025-02291-2"

V2121_NEW_PMIDS: list[str] = [
    "43159808",  # Shvetcov et al., Dec 9, 2026 (APOE e4 systemic immune plasma endophenotype in ALS)
]

V2121_PREPRINT_DOIS: dict[str, str] = {
    "10.64898/2026.12.08.26369462": "pre-symptomatic als",
    "10.64898/2026.11.15.26368153": "progression is tracked in plasma",
}


def _fetch_json(url: str, timeout: int = 30) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "ExploreALS/2.12.1"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _first_author_from_crossref(msg: dict) -> str:
    authors = msg.get("author") or []
    if not authors:
        return "Unknown"
    a0 = authors[0]
    fam = str(a0.get("family") or "").strip()
    giv = str(a0.get("given") or "").strip()
    inits = "".join(p[0] for p in giv.replace("-", " ").split() if p)
    return f"{fam} {inits}".strip() if fam else "Unknown"


def _year_from_crossref(msg: dict) -> int:
    for key in ("posted", "published-print", "published-online", "issued", "created"):
        parts = (msg.get(key) or {}).get("date-parts") or []
        if parts and parts[0] and parts[0][0]:
            return int(parts[0][0])
    return 2026


def main() -> None:
    retrieved_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    CACHE_FP.parent.mkdir(parents=True, exist_ok=True)

    # 1. Upsert PMID:43159808 via NCBI efetch
    rcpt = upsert_verified_citations_lock(
        LOCK_FP,
        [f"PMID:{p}" for p in sorted(V2121_NEW_PMIDS)],
        verified_via="ncbi_efetch_v2121",
        schema_version="2.12.1",
        cache_path=CACHE_FP,
        allow_retracted=False,
        timeout=30,
    )
    if CACHE_FP.is_file():
        CACHE_FP.write_text(
            CACHE_FP.read_text(encoding="utf-8").replace("\r\n", "\n"),
            encoding="utf-8",
            newline="\n",
        )

    lock_obj = json.loads(LOCK_FP.read_text(encoding="utf-8"))
    dois_map = dict(lock_obj.get("dois") or {})
    banned = set(lock_obj.get("banned_mismatched_ids") or [])

    # 2. Remove orphan Arabidopsis DOI (A07) and ban it; confirm valid Wingo DOI matches title
    removed_orphan = ORPHAN_ARABIDOPSIS_DOI in dois_map
    dois_map.pop(ORPHAN_ARABIDOPSIS_DOI, None)
    banned.add(ORPHAN_ARABIDOPSIS_DOI)
    assert VALID_WINGO_DOI in dois_map, f"Missing valid Wingo DOI {VALID_WINGO_DOI}"
    wingo_cr = _fetch_json(f"https://api.crossref.org/works/{VALID_WINGO_DOI}")["message"]
    wingo_title = str((wingo_cr.get("title") or [""])[0]).strip()
    assert "brain pqtl" in wingo_title.lower(), f"Unexpected Wingo Crossref title: {wingo_title}"

    # 3. Verify and lock 2 approved Dec 2026 medRxiv preprints via live Crossref with title assertion
    crossref_checked: dict[str, dict] = {
        VALID_WINGO_DOI: {"title": wingo_title, "first_author": _first_author_from_crossref(wingo_cr), "year": _year_from_crossref(wingo_cr)},
    }
    for doi, expected_sub in V2121_PREPRINT_DOIS.items():
        msg = _fetch_json(f"https://api.crossref.org/works/{doi}")["message"]
        title = str((msg.get("title") or [""])[0]).strip()
        assert expected_sub in title.lower(), f"DOI {doi} title mismatch: got {title!r}, expected substring {expected_sub!r}"
        first_author = _first_author_from_crossref(msg)
        year = _year_from_crossref(msg)
        institution = ((msg.get("institution") or [{}])[0] or {}).get("name") or "medRxiv"
        journal = str((msg.get("container-title") or [institution])[0] or institution).strip()
        dois_map[doi] = {
            "doi": doi,
            "first_author": first_author,
            "journal": journal,
            "title": title,
            "year": year,
            "is_preprint": True,
            "verified_via": "crossref_v2121",
        }
        crossref_checked[doi] = dict(dois_map[doi])

    lock_obj["schema_version"] = "2.12.1"
    lock_obj["dois"] = dict(sorted(dois_map.items()))
    lock_obj["banned_mismatched_ids"] = sorted(banned)
    LOCK_FP.write_text(json.dumps(lock_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    # 4. Live EU CTIS verification for AXN-027-1101 (A26) & UNITE-ALS (A09) + CT.gov NCT07023835
    ctis_axn = _fetch_json("https://euclinicaltrials.eu/ctis-public-api/retrieve/2025-524019-35-00")
    p2_axn = (ctis_axn.get("authorizedApplication") or {}).get("authorizedPartsII") or []
    nl_part = next((x for x in p2_axn if (x.get("mscInfo") or {}).get("countryName") == "Netherlands"), None)
    assert nl_part is not None, "Missing Netherlands authorizedPartsII in EU CTIS 2025-524019-35-00"
    axn_planned_n = int(nl_part["recruitmentSubjectCount"])
    axn_events = ((ctis_axn.get("events") or {}).get("trialEvents") or [{}])[0].get("events") or []
    axn_start = next((e["date"] for e in axn_events if e.get("notificationType") == "START_OF_TRIAL"), "")
    axn_recruit = next((e["date"] for e in axn_events if e.get("notificationType") == "START_OF_RECRUITMENT"), "")
    assert axn_planned_n == 64 and axn_recruit == "2026-07-03", f"Unexpected AXN-027 EU CTIS fields: n={axn_planned_n}, recruit={axn_recruit}"

    # Update EUCT:2025-524019-35-00 in international_trials_ledger.json (preserves 25 non-overlapping intl trials)
    intl_obj = json.loads(INTL_FP.read_text(encoding="utf-8"))
    axn_updated = False
    for row in intl_obj["trials"]:
        if row.get("nct") == "EUCT:2025-524019-35-00":
            row["enr"] = str(axn_planned_n)
            row["lup"] = axn_recruit
            row["asof"] = "2026-12-14"
            row["bsum"] = (
                "EU CTIS Phase 1 three-part healthy-volunteer pharmacokinetic and pharmacodynamic study "
                "(protocol AXN-027-1101, Netherlands; planned target enrollment 64 in the Netherlands; "
                "trial start 29 Jun 2026, recruitment start 3 Jul 2026; actual enrollment unposted) "
                "evaluating oral KCC2 positive allosteric modulator AXN-027 from Axonis Therapeutics Inc. "
                "(listed conditions: chronic pain, refractory epilepsy, and neurological excitation/inhibition "
                "imbalance disorders; zero ALS trials or peer-reviewed human CNS PK/PD results posted as of Dec 2026).\n\n"
                "Tracked on the standalone SLC12A5 (KCC2) Living Watch (UPD-2026-12-12-03), decoupled from "
                "permanently excluded EALS-011 furosemide."
            )
            axn_updated = True
            break
    assert axn_updated, "EUCT:2025-524019-35-00 not found in international_trials_ledger.json"
    intl_obj["fetched_at_utc"] = retrieved_utc
    INTL_FP.write_text(json.dumps(intl_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    # Verify UNITE-ALS EU CTIS 2025-522580-15-00 temporary halt (A09) & paired US CT.gov NCT07023835
    ctis_unite = _fetch_json("https://euclinicaltrials.eu/ctis-public-api/retrieve/2025-522580-15-00")
    halts = (ctis_unite.get("events") or {}).get("temporaryHaltList") or []
    assert len(halts) >= 1, "Expected EU CTIS temporaryHaltList entries for 2025-522580-15-00"
    halt_countries = sorted(
        {m.get("mscCountryName") for h in halts for m in (h.get("mscList") or []) if m.get("mscCountryName")}
    )
    h0 = halts[0]
    ctgov_unite_raw = _fetch_json("https://clinicaltrials.gov/api/v2/studies/NCT07023835")
    ctgov_unite = normalize_ctgov_study(ctgov_unite_raw, nct_id="NCT07023835")
    ctgov_enr_info = ((ctgov_unite_raw.get("protocolSection") or {}).get("designModule") or {}).get("enrollmentInfo") or {}

    snap = {
        "schema_version": "2.12.1",
        "retrieved_utc": retrieved_utc,
        "orphan_doi_removed_and_banned": ORPHAN_ARABIDOPSIS_DOI,
        "orphan_was_present": removed_orphan,
        "crossref_verified": crossref_checked,
        "eu_ctis_axn027_2025_524019_35_00": {
            "ct_number": "2025-524019-35-00",
            "country": "Netherlands",
            "planned_recruitment_subject_count": axn_planned_n,
            "start_of_trial_date": axn_start,
            "start_of_recruitment_date": axn_recruit,
        },
        "eu_ctis_unite_als_2025_522580_15_00": {
            "ct_number": "2025-522580-15-00",
            "linked_nct": "NCT07023835",
            "protocol": "USNO.24.002",
            "n_member_state_halt_notices": len(halts),
            "countries_halted": halt_countries,
            "halt_date": h0.get("haltDate"),
            "planned_restart_date": h0.get("plannedRestartDate"),
            "submit_date": h0.get("submitDate"),
            "is_treatment_stopped": h0.get("isTreatmentStopped"),
            "is_benefit_risk_balance_change": h0.get("isBenefitRiskBalanceChange"),
            "subjects_still_receiving_treatment": h0.get("subjectsStillReceivingTreatment"),
            "reasons": [r.get("name") for r in (h0.get("reasonList") or [])],
            "sponsor_justification_excerpt": str(h0.get("sponsorJustificationComment") or "")[:500],
            "benefit_risk_change_excerpt": str(h0.get("bnftRskBalanceChngJstfctn") or "")[:500],
            "ctgov_us_status": ctgov_unite["overall_status"],
            "ctgov_enrollment_count": ctgov_enr_info.get("count"),
            "ctgov_enrollment_type": ctgov_enr_info.get("type"),
        },
        "lock_sha256": hashlib.sha256(LOCK_FP.read_bytes()).hexdigest(),
        "intl_ledger_sha256": hashlib.sha256(INTL_FP.read_bytes()).hexdigest(),
    }
    LIVE_SNAP_FP.write_text(json.dumps(snap, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(
        json.dumps(
            {
                **rcpt,
                "removed_orphan_doi": removed_orphan,
                "total_pmids": len(lock_obj["pmids"]),
                "total_dois": len(lock_obj["dois"]),
                "total_ncts": len(lock_obj["ncts"]),
                "axn_planned_n": axn_planned_n,
                "axn_recruit_start": axn_recruit,
                "unite_halt_countries": halt_countries,
                "unite_halt_date": h0.get("haltDate"),
                "unite_planned_restart": h0.get("plannedRestartDate"),
                "unite_subjects_continuing": h0.get("subjectsStillReceivingTreatment"),
                "unite_us_status": ctgov_unite["overall_status"],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
