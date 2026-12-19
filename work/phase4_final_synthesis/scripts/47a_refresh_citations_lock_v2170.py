"""Idempotently refresh schemas/verified_citations_lock.json to v2.17.0.

Executes Owner Governance Decision Option B on EALS-062 (TMEM175 vs. DGKQ at chr4p16.3):
  - Locks 4 net-new live-NCBI-efetch-verified peer-reviewed PMIDs (3 primary + 1 erratum):
      * PMID:33505021 (Wie et al. Nature 2021 — TMEM175-AKT lysoKGF & p.Q65P)
      * PMID:33790472 (Wie et al. Nature 2021 Author Correction / ErratumIn for PMID:33505021)
      * PMID:31261387 (Jinn et al. Hum Mol Genet 2019 — p.M393T functionalization)
      * PMID:31658403 (Krohn et al. Ann Neurol 2020 — TMEM175 p.M393T/p.Q65P synucleinopathy genetics)
  - Backfills verified live year + canonical lowercase DOIs on 2 already-locked TMEM175
    mechanism anchors (PMID:36279431 Oh et al. PNAS 2022 4-AP; PMID:37390818 Zhang et al.
    Mol Cell 2023 LAMP-1/2 inhibition).
  - Enforces 0 retractions, 0 case-duplicate DOI keys, and LF-only JSON formatting.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import urllib.request

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from carbon_als.public_apis import find_unlocked_erratum_pmids, parse_pubmed_efetch_xml  # noqa: E402

LOCK_FP = ROOT / "schemas" / "verified_citations_lock.json"
CACHE_FP = ROOT / "work" / "phase4_final_synthesis" / "cache" / "v2170_lock_refresh_cache.json"

V2170_NEW_PMIDS: tuple[str, ...] = (
    "31261387",  # Jinn et al. 2019 Hum Mol Genet (p.M393T functionalization)
    "31658403",  # Krohn et al. 2020 Ann Neurol (TMEM175 p.M393T/p.Q65P synucleinopathy genetics)
    "33505021",  # Wie et al. 2021 Nature (TMEM175-AKT lysoKGF K+ channel & p.Q65P)
    "33790472",  # Wie et al. 2021 Nature (Author Correction / ErratumIn for PMID:33505021)
)

V2170_BACKFILL_PMIDS: tuple[str, ...] = (
    "36279431",  # Oh et al. 2022 PNAS (4-AP inhibition of TMEM175)
    "37390818",  # Zhang et al. 2023 Mol Cell (LAMP-1/2 direct inhibition of TMEM175)
)


def _fetch_ncbi_efetch_batch(pmids: tuple[str, ...]) -> tuple[dict[str, dict], str]:
    """Single batched live NCBI efetch XML fetch for <=100 PMIDs via shared carbon_als.public_apis parser."""
    ids_csv = ",".join(sorted(pmids))
    url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id={ids_csv}&retmode=xml"
    req = urllib.request.Request(url, headers={"User-Agent": "ExploreALS/2.17.0 (mailto:ricardo.agoga@proton.me)"})
    with urllib.request.urlopen(req, timeout=45) as resp:
        raw_xml = resp.read()
    xml_sha = hashlib.sha256(raw_xml).hexdigest()
    out = parse_pubmed_efetch_xml(
        raw_xml,
        verified_via="ncbi_efetch_v2170",
        backfill_pmids=V2170_BACKFILL_PMIDS,
    )
    missing = sorted(set(pmids) - set(out.keys()))
    assert not missing, f"Batched NCBI efetch missing PMIDs: {missing}"
    return out, xml_sha


def main() -> None:
    CACHE_FP.parent.mkdir(parents=True, exist_ok=True)
    batch_pmids = (*V2170_NEW_PMIDS, *V2170_BACKFILL_PMIDS)
    live_pmids, efetch_sha = _fetch_ncbi_efetch_batch(batch_pmids)

    CACHE_FP.write_text(
        json.dumps(
            {
                "schema_version": "2.17.0",
                "fetched_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "efetch_xml_sha256": efetch_sha,
                "n_pmids": len(live_pmids),
                "pmids": dict(sorted(live_pmids.items())),
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
        newline="\n",
    )

    lock_obj = json.loads(LOCK_FP.read_text(encoding="utf-8"))
    pmids_map = dict(lock_obj.get("pmids") or {})
    dois_map = dict(lock_obj.get("dois") or {})

    added_pmids: list[str] = []
    refreshed_pmids: list[str] = []
    added_dois: list[str] = []

    for pm, rec in sorted(live_pmids.items()):
        assert not rec["retracted"], f"PMID:{pm} flagged retracted in live NCBI efetch!"
        assert rec.get("year") and rec.get("doi"), f"PMID:{pm} missing year or DOI: {rec}"
        if pm not in pmids_map:
            added_pmids.append(pm)
        else:
            refreshed_pmids.append(pm)
        pmids_map[pm] = rec
        dl = str(rec["doi"]).lower().strip()
        if dl not in dois_map:
            added_dois.append(dl)
            dois_map[dl] = {
                "doi": dl,
                "pmid": pm,
                "title": str(rec["title"]),
                "first_author": str(rec["first_author"]),
                "journal": str(rec["journal"]),
                "year": rec["year"],
                "type": "journal-article",
            }
        else:
            ent = dict(dois_map[dl])
            ent["doi"] = dl
            ent.setdefault("pmid", pm)
            ent.setdefault("year", rec["year"])
            ent.setdefault("first_author", rec["first_author"])
            dois_map[dl] = ent

    unlocked_errata = find_unlocked_erratum_pmids(live_pmids, pmids_map)
    assert not unlocked_errata, f"Unlocked ErratumIn PMIDs detected: {unlocked_errata}"
    assert len(dois_map) == len({k.lower() for k in dois_map}), "Case-duplicate DOIs detected!"

    lock_obj.pop("last_verified_utc", None)
    lock_obj["schema_version"] = "2.17.0"
    lock_obj["pmids"] = dict(sorted(pmids_map.items()))
    lock_obj["dois"] = dict(sorted(dois_map.items()))
    LOCK_FP.write_text(
        json.dumps(lock_obj, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    print(
        json.dumps(
            {
                "schema_version": lock_obj["schema_version"],
                "efetch_xml_sha256": efetch_sha,
                "added_pmids": added_pmids,
                "refreshed_pmids": refreshed_pmids,
                "added_dois": added_dois,
                "total_pmids": len(lock_obj["pmids"]),
                "total_dois": len(lock_obj["dois"]),
                "total_ncts": len(lock_obj.get("ncts", {})),
            },
            indent=2,
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
