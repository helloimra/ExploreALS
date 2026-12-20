"""Idempotently refresh schemas/verified_citations_lock.json to ExploreALS v2.19.3.

Executes live external API verification for all net-new v2.19.3 identifiers across the
three lean Option-1 thematic guardrails (UPD-2026-12-20-10..12, RUN-P4-051):
  - Live NCBI efetch XML for 26 net-new primary PMIDs plus 3 linked Published Erratum PMIDs
    (30496099, 32268078, 37861274; checking RetractionIn == False and unlocked_errata == 0):
      * S1PR1/5 & CD40LG/CD40: 28662296 (Berry 2017 ALS Ph2a fingolimod), 29576505 (Kappos 2018 EXPAND),
        34526663 (Yuan 2021 7EVY/7EW1), 31382872 (Argiriadi 2019 6PE8/6PE9), 38354138 (Vermersch 2024 frexalimab)
      * p38a/MK2 & CSF1R/RTK: 41287056 (Gouilly 2025 VIP), 28920954 (Menon 2017 MK2->RIPK1),
        43095974 (Wang 2026 9Z3L), 38843860 (Gelderblom 2024 MOTION), 31229240 (Tap 2019 ENLIVEN),
        19789626 (Dubreuil 2009 masitinib), 27400786 (Trias 2016 masitinib), 22483114 (Ma 2012 4DKD),
        26235028 (Felix 2015 4WRL), 31280619 (Mora 2020 AB10015)
      * ATP1A3/2/1 & AGTR1/PPARG: 25344630 (Gallardo 2014), 38015828 (Iyer 2023), 26619836 (Ruegsegger 2016),
        42377349 (Colmano 2026 9WAJ), 42669691 (Christensen 2026 9ROG/9ROH), 40541176 (Sonustun 2025),
        36440097 (Hajjar 2022 CEDAR), 34687634 (Kehoe 2021 RADAR), 22890047 (Noda 2012 NHP PET),
        22357520 (Amano 2012 3VN2), 26420482 (Zhang 2015 4ZUD)
  - Live ClinicalTrials.gov v2 API for 5 net-new NCTs (314 -> 319):
      * NCT01786174 (ALS Ph2a fingolimod), NCT01665144 (EXPAND SPMS siponimod),
        NCT06141486 (FREVIVA nrSPMS frexalimab), NCT03435861 (VIP AD neflamapimod),
        NCT02646982 (CEDAR AD candesartan)
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[3]
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from carbon_als.public_apis import find_unlocked_erratum_pmids  # noqa: E402

LOCK_FP = ROOT / "schemas" / "verified_citations_lock.json"
CACHE_FP = ROOT / "work" / "phase4_final_synthesis" / "cache" / "v2193_lock_refresh_cache.json"
UA = "ExploreALS/2.19.3 (mailto:ricardo.agoga@proton.me)"

V2193_NEW_PMIDS: tuple[str, ...] = (
    # S1PR1/5 & CD40LG/CD40
    "28662296",
    "29576505",
    "34526663",
    "31382872",
    "38354138",
    # p38a/MK2 & CSF1R/RTK
    "41287056",
    "28920954",
    "43095974",
    "38843860",
    "31229240",
    "19789626",
    "27400786",
    "22483114",
    "26235028",
    "31280619",
    # ATP1A3/2/1 & AGTR1/PPARG
    "25344630",
    "38015828",
    "26619836",
    "42377349",
    "42669691",
    "40541176",
    "36440097",
    "34687634",
    "22890047",
    "22357520",
    "26420482",
    # Linked Published Erratum notices (explicitly included for idempotent backfill)
    "30496099",
    "32268078",
    "37861274",
)

V2193_NEW_NCTS: tuple[str, ...] = (
    "NCT01786174",
    "NCT01665144",
    "NCT06141486",
    "NCT03435861",
    "NCT02646982",
)


def _http_get(url: str, timeout: int = 35) -> bytes:
    req = urllib.request.Request(
        url, headers={"User-Agent": UA, "Accept": "application/json,application/xml,*/*"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def _strip_html(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", text)).strip()


def _fetch_ncbi_efetch_batch(pmids: tuple[str, ...] | list[str]) -> tuple[dict[str, dict], str]:
    uniq = sorted({str(p).strip() for p in pmids if str(p).strip()})
    url = (
        "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?"
        f"db=pubmed&id={','.join(uniq)}&retmode=xml"
    )
    raw_xml = _http_get(url, timeout=45)
    xml_sha = hashlib.sha256(raw_xml).hexdigest()
    root = ET.fromstring(raw_xml)
    out: dict[str, dict] = {}
    for art in root.findall(".//PubmedArticle"):
        pmid = str(art.findtext(".//MedlineCitation/PMID") or "").strip()
        if not pmid:
            continue
        ti_el = art.find(".//Article/ArticleTitle")
        title = _strip_html("".join(ti_el.itertext())) if ti_el is not None else ""
        journal = str(
            art.findtext(".//Article/Journal/ISOAbbreviation")
            or art.findtext(".//Article/Journal/Title")
            or ""
        ).strip()
        yr_str = str(
            art.findtext(".//Article/Journal/JournalIssue/PubDate/Year")
            or art.findtext(".//Article/Journal/JournalIssue/PubDate/MedlineDate")
            or art.findtext(".//Article/ArticleDate/Year")
            or ""
        ).strip()
        yr_digits = "".join(ch for ch in yr_str[:4] if ch.isdigit())
        yr_int = int(yr_digits) if len(yr_digits) == 4 else None
        mo_str = str(art.findtext(".//Article/Journal/JournalIssue/PubDate/Month") or "").strip()
        pubdate = f"{yr_int} {mo_str}".strip() if yr_int else (yr_str or "Unknown")
        au_el = art.find(".//Article/AuthorList/Author[1]")
        first_author = ""
        if au_el is not None:
            ln = str(au_el.findtext("LastName") or au_el.findtext("CollectiveName") or "").strip()
            init = str(au_el.findtext("Initials") or "").strip()
            first_author = f"{ln} {init}".strip() if ln else ""
        if not first_author:
            first_author = f"{journal} Editorial" if journal else "Published Erratum"
        doi = ""
        pmcid = ""
        for aid in art.findall(".//PubmedData/ArticleIdList/ArticleId"):
            id_type = str(aid.attrib.get("IdType") or "").lower()
            val = str(aid.text or "").strip()
            if id_type == "doi" and val:
                doi = val.lower()
            elif id_type == "pmc" and val:
                pmcid = val
        pub_types = [
            str(pt.text or "").strip()
            for pt in art.findall(".//Article/PublicationTypeList/PublicationType")
            if str(pt.text or "").strip()
        ]
        retracted = any(
            str(cc.attrib.get("RefType") or "") == "RetractionIn"
            for cc in art.findall(".//MedlineCitation/CommentsCorrectionsList/CommentsCorrections")
        )
        corrections_noted = [
            {
                "pmid": str(cc.findtext("PMID") or "").strip(),
                "ref_type": str(cc.attrib.get("RefType") or "").strip(),
                "source": str(cc.findtext("RefSource") or "").strip(),
            }
            for cc in art.findall(".//MedlineCitation/CommentsCorrectionsList/CommentsCorrections")
            if str(cc.attrib.get("RefType") or "") in ("ErratumIn", "UpdateIn", "CorrectedandRepublishedIn")
        ]
        rec: dict[str, object] = {
            "pmid": pmid,
            "title": title,
            "first_author": first_author,
            "journal": journal,
            "year": yr_int,
            "pubdate": pubdate,
            "doi": doi,
            "pub_types": pub_types,
            "retracted": retracted,
            "verified_via": "ncbi_efetch_v2193",
        }
        if pmcid:
            rec["pmcid"] = pmcid
        if corrections_noted:
            rec["corrections_noted"] = corrections_noted
        out[pmid] = rec
    missing = sorted(set(uniq) - set(out.keys()))
    assert not missing, f"NCBI efetch missing PMIDs: {missing}"
    return out, xml_sha


def _fetch_ctgov_nct(nct_id: str) -> dict[str, object]:
    url = f"https://clinicaltrials.gov/api/v2/studies/{nct_id}"
    data = json.loads(_http_get(url, timeout=30).decode("utf-8"))
    ps = data["protocolSection"]
    idm = ps.get("identificationModule") or {}
    sm = ps.get("statusModule") or {}
    dm = ps.get("designModule") or {}
    spm = ps.get("sponsorCollaboratorsModule") or {}
    enr = dm.get("enrollmentInfo") or {}
    brief = str(idm.get("briefTitle") or "").strip()
    official = str(idm.get("officialTitle") or brief).strip()
    overall = str(sm.get("overallStatus") or "").strip()
    return {
        "brief_title": brief,
        "completion_date": str((sm.get("completionDateStruct") or {}).get("date") or "").strip(),
        "completion_date_type": str((sm.get("completionDateStruct") or {}).get("type") or "").strip(),
        "enrollment": enr.get("count"),
        "enrollment_type": str(enr.get("type") or "").strip(),
        "has_results": bool(data.get("hasResults", False)),
        "last_update_post_date": str((sm.get("lastUpdatePostDateStruct") or {}).get("date") or "").strip(),
        "official_title": official,
        "overall_status": overall,
        "phases": list(dm.get("phases") or []),
        "primary_completion_date": str((sm.get("primaryCompletionDateStruct") or {}).get("date") or "").strip(),
        "primary_completion_date_type": str((sm.get("primaryCompletionDateStruct") or {}).get("type") or "").strip(),
        "sponsor": str((spm.get("leadSponsor") or {}).get("name") or "").strip(),
        "status": overall,
        "title": brief,
    }


def main() -> None:
    CACHE_FP.parent.mkdir(parents=True, exist_ok=True)
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    lock_obj = json.loads(LOCK_FP.read_text(encoding="utf-8"))
    pmids_map = dict(lock_obj.get("pmids") or {})
    dois_map = dict(lock_obj.get("dois") or {})
    ncts_map = dict(lock_obj.get("ncts") or {})

    # 1. Fetch 29 net-new PMIDs (26 primary + 3 linked Published Erratum) + any extra ErratumIn
    live_pmids, efetch_sha = _fetch_ncbi_efetch_batch(V2193_NEW_PMIDS)
    assert "fingolimod" in str(live_pmids["28662296"]["title"]).lower()
    assert "siponimod" in str(live_pmids["29576505"]["title"]).lower()
    assert "frexalimab" in str(live_pmids["38354138"]["title"]).lower()
    assert "p38" in str(live_pmids["41287056"]["title"]).lower()
    assert "telmisartan" in str(live_pmids["40541176"]["title"]).lower()

    extra_errata = find_unlocked_erratum_pmids(live_pmids, set(pmids_map.keys()) | set(live_pmids.keys()))
    errata_sha = ""
    if extra_errata:
        err_recs, errata_sha = _fetch_ncbi_efetch_batch(extra_errata)
        live_pmids.update(err_recs)

    for pm, rec in sorted(live_pmids.items()):
        assert not rec["retracted"], f"PMID:{pm} flagged retracted!"
        assert str(rec.get("first_author") or "").strip(), f"PMID:{pm} missing first_author"
        pmids_map[pm] = rec
        if rec.get("doi"):
            dl = str(rec["doi"]).lower().strip()
            dois_map[dl] = {
                "doi": dl,
                "pmid": pm,
                "title": rec["title"],
                "first_author": rec["first_author"],
                "journal": rec["journal"],
                "year": rec["year"],
                **({"pmcid": rec["pmcid"]} if rec.get("pmcid") else {}),
            }

    # 2. Fetch 5 net-new CT.gov NCTs
    nct_recs: dict[str, dict] = {}
    for nct in V2193_NEW_NCTS:
        rec = _fetch_ctgov_nct(nct)
        ncts_map[nct] = rec
        nct_recs[nct] = rec

    def _nct_blob(nct_id: str) -> str:
        r = nct_recs[nct_id]
        return f"{r['brief_title']} {r['official_title']}".lower()

    assert any(k in _nct_blob("NCT01786174") for k in ("fingolimod", "fty720", "gilenya")), _nct_blob("NCT01786174")
    assert any(k in _nct_blob("NCT01665144") for k in ("siponimod", "baf312")), _nct_blob("NCT01665144")
    assert any(k in _nct_blob("NCT06141486") for k in ("frexalimab", "sar441344")), _nct_blob("NCT06141486")
    assert any(k in _nct_blob("NCT03435861") for k in ("vx-745", "neflamapimod", "p38")), _nct_blob("NCT03435861")
    assert "candesartan" in _nct_blob("NCT02646982"), _nct_blob("NCT02646982")

    rem_err = find_unlocked_erratum_pmids(live_pmids, set(pmids_map.keys()))
    assert not rem_err, f"Unlocked errata remain: {rem_err}"

    lock_obj["schema_version"] = "2.19.3"
    lock_obj["pmids"] = dict(sorted(pmids_map.items()))
    lock_obj["dois"] = dict(sorted(dois_map.items()))
    lock_obj["ncts"] = dict(sorted(ncts_map.items()))
    LOCK_FP.write_text(json.dumps(lock_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    receipt = {
        "schema_version": "2.19.3",
        "fetched_at_utc": now_iso,
        "efetch_xml_sha256": efetch_sha,
        "errata_efetch_xml_sha256": errata_sha,
        "auto_fetched_errata_pmids": extra_errata,
        "added_pmids_count": len(live_pmids),
        "added_pmids": {
            pm: {
                "first_author": r["first_author"],
                "year": r["year"],
                "journal": r["journal"],
                "title": r["title"],
                "doi": r["doi"],
            }
            for pm, r in sorted(live_pmids.items())
        },
        "added_ncts": nct_recs,
        "n_pmids_total": len(lock_obj["pmids"]),
        "n_dois_total": len(lock_obj["dois"]),
        "n_ncts_total": len(lock_obj["ncts"]),
    }
    CACHE_FP.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(
        f"PASS 52a_refresh_citations_lock_v2193: added_pmids={len(live_pmids)} "
        f"(extra_errata={extra_errata}), added_ncts={len(nct_recs)}, "
        f"totals: pmids={len(lock_obj['pmids'])}, dois={len(lock_obj['dois'])}, ncts={len(lock_obj['ncts'])}"
    )


if __name__ == "__main__":
    main()
