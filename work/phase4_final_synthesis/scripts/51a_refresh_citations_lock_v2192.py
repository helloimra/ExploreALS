"""Idempotently refresh schemas/verified_citations_lock.json to ExploreALS v2.19.2.

Executes live external API verification for all net-new v2.19.2 identifiers and backfills
missing preprint author/year/journal metadata + strips raw HTML tags from 6 bioRxiv/medRxiv records:
  - Live NCBI efetch XML for 1 net-new PMID (checking RetractionIn & auto-fetching any ErratumIn):
      * 19743466 (Piepers S et al. 2009 Ann Neurol, DOI:10.1002/ana.21620, NCT00136110:
                  Randomized sequential trial of valproic acid in ALS; n=163, 1,500 mg/day, futility)
  - Live ClinicalTrials.gov v2 API for 1 net-new NCT:
      * NCT00136110 (Trial of Sodium Valproate in Amyotrophic Lateral Sclerosis, UMC Utrecht, Phase 3)
  - Live Figshare v2 API for 1 net-new companion repository DOI:
      * 10.6084/m9.figshare.29628653.v1 (Takeuchi E et al. 2025/2026 companion DESeq2 Wald tables; license=null)
  - Live bioRxiv/medRxiv API metadata normalization for 7 Bucket 1B preprints (stripping raw HTML <i>
    tags on Smeele 2026, backfilling null first_author/year/journal on 6 preprints, and updating
    Yang/Breen 10.1101/2025.11.25.690524 to its posted v2 title).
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
CACHE_FP = ROOT / "work" / "phase4_final_synthesis" / "cache" / "v2192_lock_refresh_cache.json"
UA = "ExploreALS/2.19.2 (mailto:ricardo.agoga@proton.me)"

V2192_NEW_PMIDS: tuple[str, ...] = ("19743466",)
V2192_NEW_NCTS: tuple[str, ...] = ("NCT00136110",)
V2192_BACKFILL_PREPRINTS: tuple[tuple[str, str], ...] = (
    ("biorxiv", "10.1101/2025.11.25.690524"),
    ("biorxiv", "10.64898/2026.02.24.707791"),
    ("biorxiv", "10.64898/2026.11.09.765393"),
    ("biorxiv", "10.64898/2026.11.16.767080"),
    ("biorxiv", "10.64898/2026.08.07.743523"),
    ("medrxiv", "10.64898/2026.11.18.26368465"),
    ("medrxiv", "10.64898/2026.11.19.26368520"),
    ("medrxiv", "10.64898/2026.11.20.26368383"),
    ("medrxiv", "10.64898/2026.11.30.26368931"),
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
    url = (
        "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?"
        f"db=pubmed&id={','.join(sorted(set(pmids)))}&retmode=xml"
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
            "verified_via": "ncbi_efetch_v2192",
        }
        if pmcid:
            rec["pmcid"] = pmcid
        if corrections_noted:
            rec["corrections_noted"] = corrections_noted
        out[pmid] = rec
    missing = sorted(set(pmids) - set(out.keys()))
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


def _fetch_figshare_29628653() -> dict[str, object]:
    url = "https://api.figshare.com/v2/articles/29628653"
    data = json.loads(_http_get(url, timeout=30).decode("utf-8"))
    doi = str(data.get("doi") or "10.6084/m9.figshare.29628653.v1").lower().strip()
    authors = data.get("authors") or []
    fa = str(authors[0].get("full_name") or "Takeuchi E") if authors else "Takeuchi E"
    parts = fa.split()
    fa_short = f"{parts[-1]} {parts[0][0]}" if len(parts) >= 2 else fa
    pub_yr = int(str(data.get("published_date") or "2025")[:4])
    return {
        "doi": doi,
        "title": _strip_html(str(data.get("title") or "")),
        "first_author": fa_short,
        "journal": "Figshare (companion dataset; license=null, non-redistributable)",
        "year": pub_yr,
        "type": "dataset",
        "verified_via": "figshare_v2_v2192",
    }


def _fetch_biorxiv_meta(server: str, doi: str) -> dict[str, object]:
    url = f"https://api.biorxiv.org/details/{server}/{doi}"
    data = json.loads(_http_get(url, timeout=30).decode("utf-8"))
    coll = data.get("collection") or []
    assert coll, f"bioRxiv/medRxiv API returned no record for {server}/{doi}"
    rec = coll[-1]
    authors_raw = str(rec.get("authors") or "")
    fa_raw = authors_raw.split(";")[0].strip() if authors_raw else "Unknown"
    if "," in fa_raw:
        sn, rest = [x.strip() for x in fa_raw.split(",", 1)]
        init = "".join(w[0] for w in re.split(r"[\s\.\-]+", rest) if w)
        fa = f"{sn} {init}".strip()
    else:
        fa = fa_raw
    yr = int(str(rec.get("date") or "2026")[:4])
    jrn = "medRxiv (preprint)" if server == "medrxiv" else "bioRxiv (preprint)"
    return {
        "doi": doi.lower(),
        "title": _strip_html(str(rec.get("title") or "")),
        "first_author": fa,
        "journal": jrn,
        "year": yr,
        "type": "posted-content",
        "license": str(rec.get("license") or ""),
        "version": str(rec.get("version") or "1"),
        "verified_via": f"{server}_api_v2192",
    }


def main() -> None:
    CACHE_FP.parent.mkdir(parents=True, exist_ok=True)
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    lock_obj = json.loads(LOCK_FP.read_text(encoding="utf-8"))
    pmids_map = dict(lock_obj.get("pmids") or {})
    dois_map = dict(lock_obj.get("dois") or {})
    ncts_map = dict(lock_obj.get("ncts") or {})

    # 1. Fetch net-new PMID:19743466 (Piepers 2009 Ann Neurol VPA ALS RCT)
    live_pmids, efetch_sha = _fetch_ncbi_efetch_batch(V2192_NEW_PMIDS)
    assert "piepers" in str(live_pmids["19743466"]["first_author"]).lower(), "PMID:19743466 author check failed"
    assert "valproic" in str(live_pmids["19743466"]["title"]).lower(), "PMID:19743466 title check failed"
    extra_errata = find_unlocked_erratum_pmids(live_pmids, set(pmids_map.keys()) | set(live_pmids.keys()))
    if extra_errata:
        err_pmids = sorted({e["erratum_pmid"] for e in extra_errata if e.get("erratum_pmid")})
        if err_pmids:
            err_recs, _ = _fetch_ncbi_efetch_batch(err_pmids)
            live_pmids.update(err_recs)

    for pm, rec in sorted(live_pmids.items()):
        assert not rec["retracted"], f"PMID:{pm} flagged retracted!"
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

    # 2. Fetch net-new NCT00136110
    nct_recs: dict[str, dict] = {}
    for nct in V2192_NEW_NCTS:
        rec = _fetch_ctgov_nct(nct)
        assert "valproate" in str(rec["brief_title"]).lower(), f"NCT mismatch: {rec}"
        ncts_map[nct] = rec
        nct_recs[nct] = rec

    # 3. Fetch Figshare 29628653 companion repository DOI
    fig_rec = _fetch_figshare_29628653()
    dois_map[str(fig_rec["doi"]).lower()] = fig_rec

    # 4. Backfill clean author/year/journal/HTML-stripped titles on Bucket 1B preprints (preserving any existing pmid/pmcid!)
    backfilled_preprints: dict[str, dict] = {}
    for server, doi in V2192_BACKFILL_PREPRINTS:
        dl = doi.lower()
        prev = dois_map.get(dl) or {}
        rec = _fetch_biorxiv_meta(server, doi)
        for keep_k in ("pmid", "pmcid"):
            if prev.get(keep_k):
                rec[keep_k] = prev[keep_k]
        # Also recover pmid from pmids_map if reverse-linked
        if "pmid" not in rec:
            for pm_k, pm_v in pmids_map.items():
                if str(pm_v.get("doi") or "").lower().strip() == dl:
                    rec["pmid"] = pm_k
                    if pm_v.get("pmcid"):
                        rec["pmcid"] = pm_v["pmcid"]
                    break
        dois_map[dl] = rec
        backfilled_preprints[dl] = rec

    rem_err = find_unlocked_erratum_pmids(live_pmids, set(pmids_map.keys()))
    assert not rem_err, f"Unlocked errata remain: {rem_err}"

    lock_obj["schema_version"] = "2.19.2"
    lock_obj["pmids"] = dict(sorted(pmids_map.items()))
    lock_obj["dois"] = dict(sorted(dois_map.items()))
    lock_obj["ncts"] = dict(sorted(ncts_map.items()))
    LOCK_FP.write_text(json.dumps(lock_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    receipt = {
        "schema_version": "2.19.2",
        "fetched_at_utc": now_iso,
        "efetch_xml_sha256": efetch_sha,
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
        "added_figshare_doi": fig_rec,
        "backfilled_preprints": backfilled_preprints,
        "n_pmids_total": len(lock_obj["pmids"]),
        "n_dois_total": len(lock_obj["dois"]),
        "n_ncts_total": len(lock_obj["ncts"]),
    }
    CACHE_FP.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
