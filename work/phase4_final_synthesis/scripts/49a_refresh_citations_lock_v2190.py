"""Idempotently refresh schemas/verified_citations_lock.json and
cache/api_snapshots/ctgov_brief_summaries.json to ExploreALS v2.19.0.

Executes live external API verification for all net-new v2.19.0 identifiers:
  - Live NCBI efetch XML for 1 net-new PMID (22895718: Puskarjov et al. 2012 J Neurosci,
    calpain-mediated cleavage of the KCC2 C-terminal domain), checking RetractionIn / ErratumIn.
  - Live DataCite API verification for 2 net-new dataset DOIs:
      * 10.5281/zenodo.18931240 (Zussa 2026 Zenodo ZFHX3 GGC repeat genotypes, CC BY-NC 4.0)
      * 10.17632/stcztggnnp.3 (Segerstrom 2026 Mendeley SALSPPD archive, CC BY-NC 3.0)
  - Live Crossref API verification for Shibata et al. 2026 Commun Biol
    (10.1038/s42003-026-11466-4) confirming CC BY-NC-ND 4.0 license and PubMed non-indexing.
  - Live ClinicalTrials.gov v2 sync for 2 net-new FTLD/TDP biomarker benchmark trials
    (NCT04363684 ALLFTD; NCT05184569 Veri-T Verdiperstat in svPPA/FTLD-TDP), preserving
    registry-native enrollment_type and completion-date type columns.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[3]
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from carbon_als.public_apis import normalize_ctgov_study  # noqa: E402

LOCK_FP = ROOT / "schemas" / "verified_citations_lock.json"
BSUM_FP = ROOT / "cache" / "api_snapshots" / "ctgov_brief_summaries.json"
CACHE_FP = ROOT / "work" / "phase4_final_synthesis" / "cache" / "v2190_lock_refresh_cache.json"

UA = "ExploreALS/2.19.0 (mailto:ricardo.agoga@proton.me)"

V2190_NEW_PMIDS: tuple[str, ...] = (
    "22895718",  # Puskarjov et al. 2012 J Neurosci: calpain-mediated cleavage of KCC2 CTD
)

V2190_NEW_DATACITE_DOIS: tuple[str, ...] = (
    "10.5281/zenodo.18931240",  # Zussa 2026 Zenodo ZFHX3 GGC genotypes (CC BY-NC 4.0)
    "10.17632/stcztggnnp.3",    # Segerstrom 2026 Mendeley SALSPPD (CC BY-NC 3.0)
)

V2190_CROSSREF_REFRESH_DOI = "10.1038/s42003-026-11466-4"

V2190_NEW_NCTS: tuple[str, ...] = (
    "NCT04363684",  # ALLFTD longitudinal FTLD cohort (overlaps Saloner 2026 CSF / OVL_UCSF_ALLFTD_CSF)
    "NCT05184569",  # Veri-T Phase 1 Verdiperstat in svPPA/FTLD-TDP
)


def _http_get(url: str, timeout: int = 35) -> bytes:
    req = urllib.request.Request(
        url, headers={"User-Agent": UA, "Accept": "application/json,application/xml,*/*"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def _fetch_ncbi_efetch_batch(pmids: tuple[str, ...]) -> tuple[dict[str, dict], str]:
    url = (
        "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?"
        f"db=pubmed&id={','.join(sorted(pmids))}&retmode=xml"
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
        title = " ".join("".join(ti_el.itertext()).split()) if ti_el is not None else ""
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
        erratum_in = [
            str(cc.findtext("PMID") or "").strip()
            for cc in art.findall(".//MedlineCitation/CommentsCorrectionsList/CommentsCorrections")
            if str(cc.attrib.get("RefType") or "") == "ErratumIn" and str(cc.findtext("PMID") or "").strip()
        ]
        rec: dict[str, object] = {
            "pmid": pmid,
            "title": title,
            "first_author": first_author or "Unknown",
            "journal": journal or "Unknown",
            "year": yr_int,
            "pubdate": pubdate,
            "doi": doi or None,
            "pub_types": pub_types or ["Journal Article"],
            "retracted": retracted,
            "verified_via": "ncbi_efetch_v2190",
        }
        if pmcid:
            rec["pmcid"] = pmcid
        if erratum_in:
            rec["erratum_in_pmids"] = erratum_in
        out[pmid] = rec
    missing = sorted(set(pmids) - set(out.keys()))
    assert not missing, f"Batched NCBI efetch missing PMIDs: {missing}"
    return out, xml_sha


def _fetch_datacite_doi(doi: str) -> dict[str, object]:
    url = f"https://api.datacite.org/dois/{urllib.parse.quote(doi, safe='/')}"
    attr = json.loads(_http_get(url, timeout=30).decode("utf-8"))["data"]["attributes"]
    titles = attr.get("titles") or []
    title = " ".join(str((titles[0].get("title") if titles else "") or "").split())
    creators = attr.get("creators") or []
    fa = ""
    if creators:
        c0 = creators[0]
        fam = str(c0.get("familyName") or "").strip()
        giv = str(c0.get("givenName") or "").strip()
        if fam:
            init = "".join(p[0] for p in giv.split() if p)
            fa = f"{fam} {init}".strip()
        else:
            fa = str(c0.get("name") or "").strip()
    rights = attr.get("rightsList") or []
    lic_ids = [str(r.get("rightsIdentifier") or r.get("rights") or "").strip() for r in rights if r]
    lic_str = "; ".join(x for x in lic_ids if x) or "Unknown"
    return {
        "doi": doi.lower(),
        "title": title,
        "first_author": fa or "Unknown",
        "journal": str(attr.get("publisher") or "DataCite Repository"),
        "year": int(attr.get("publicationYear") or 2026),
        "type": "dataset",
        "license": lic_str,
        "verified_via": "datacite_v2190",
    }


def _fetch_crossref_and_pubmed_check(doi: str) -> dict[str, object]:
    url = f"https://api.crossref.org/works/{urllib.parse.quote(doi, safe='/')}"
    msg = json.loads(_http_get(url, timeout=30).decode("utf-8"))["message"]
    title = " ".join(str((msg.get("title") or [""])[0]).split())
    authors = msg.get("author") or []
    fa = ""
    if authors:
        a0 = authors[0]
        fam = str(a0.get("family") or "").strip()
        giv = str(a0.get("given") or "").strip()
        init = "".join(p[0] for p in giv.split() if p)
        fa = f"{fam} {init}".strip() if fam else ""
    dp = (msg.get("published-online") or msg.get("published") or msg.get("created") or {}).get("date-parts") or [[2026]]
    yr = int(dp[0][0]) if dp and dp[0] else 2026
    jrn = str((msg.get("container-title") or ["Commun Biol"])[0])
    lics = [str(x.get("URL") or "") for x in (msg.get("license") or []) if isinstance(x, dict)]
    lic_label = "CC BY-NC-ND 4.0" if any("by-nc-nd/4.0" in u.lower() for u in lics) else "; ".join(lics)
    # Check PubMed esearch for indexing status
    es_url = (
        "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?"
        + urllib.parse.urlencode({"db": "pubmed", "term": f"{doi}[DOI]", "retmode": "json"})
    )
    es = json.loads(_http_get(es_url, timeout=30).decode("utf-8"))
    pmids_found = list((es.get("esearchresult") or {}).get("idlist") or [])
    rec: dict[str, object] = {
        "doi": doi.lower(),
        "title": title,
        "first_author": fa or "Unknown",
        "journal": jrn,
        "year": yr,
        "type": str(msg.get("type") or "journal-article"),
        "license": lic_label,
        "license_urls": lics,
        "not_indexed_in_pubmed": len(pmids_found) == 0,
        "verified_via": "crossref_v2190",
    }
    if pmids_found:
        rec["pmid"] = pmids_found[0]
    return rec


def _fetch_ctgov_batch(nct_ids: list[str]) -> dict[str, dict]:
    out: dict[str, dict] = {}
    url = (
        "https://clinicaltrials.gov/api/v2/studies?"
        + urllib.parse.urlencode({"filter.ids": ",".join(nct_ids), "pageSize": 100})
    )
    data = json.loads(_http_get(url, timeout=45).decode("utf-8"))
    for st in data.get("studies") or []:
        nid = str((st.get("protocolSection") or {}).get("identificationModule", {}).get("nctId") or "").upper()
        if nid:
            out[nid] = st
    missing = sorted(set(nct_ids) - set(out.keys()))
    assert not missing, f"CT.gov batch missing NCTs: {missing}"
    return out


def main() -> None:
    CACHE_FP.parent.mkdir(parents=True, exist_ok=True)
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    lock_obj = json.loads(LOCK_FP.read_text(encoding="utf-8"))
    pmids_map = dict(lock_obj.get("pmids") or {})
    dois_map = dict(lock_obj.get("dois") or {})
    ncts_map = dict(lock_obj.get("ncts") or {})

    # 1. Live NCBI efetch XML for net-new PMIDs
    live_pmids, efetch_sha = _fetch_ncbi_efetch_batch(V2190_NEW_PMIDS)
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

    # 2. Live DataCite verification for Zenodo 18931240 & Mendeley SALSPPD
    datacite_recs: dict[str, dict] = {}
    for doi in V2190_NEW_DATACITE_DOIS:
        rec = _fetch_datacite_doi(doi)
        dois_map[doi.lower()] = rec
        datacite_recs[doi.lower()] = rec
        time.sleep(0.2)

    # 3. Live Crossref + PubMed check for Shibata 2026 Commun Biol
    shibata_rec = _fetch_crossref_and_pubmed_check(V2190_CROSSREF_REFRESH_DOI)
    dois_map[V2190_CROSSREF_REFRESH_DOI.lower()] = shibata_rec

    # 4. Live ClinicalTrials.gov v2 fetch for 2 net-new NCTs (NCT04363684, NCT05184569)
    bsum_obj = json.loads(BSUM_FP.read_text(encoding="utf-8"))
    summaries_map = dict(bsum_obj.get("summaries") or {})
    raw_studies = _fetch_ctgov_batch(list(V2190_NEW_NCTS))
    nct_audit: dict[str, dict] = {}
    for nid in V2190_NEW_NCTS:
        raw = raw_studies[nid]
        norm = normalize_ctgov_study(raw, nct_id=nid)
        ps = raw.get("protocolSection") or {}
        desc = ps.get("descriptionModule") or {}
        enr_t = str(norm.get("enrollment_type") or "").upper()
        pcd_t = str(norm.get("primary_completion_date_type") or "").upper()
        cd_t = str(norm.get("completion_date_type") or "").upper()
        entry = {
            "brief_title": norm["title"],
            "completion_date": norm["completion_date"] or "",
            "completion_date_type": cd_t,
            "enrollment": norm["enrollment"],
            "enrollment_type": enr_t,
            "has_results": norm["has_results"],
            "last_update_post_date": norm["last_update_post_date"] or "",
            "official_title": norm["official_title"] or norm["title"],
            "overall_status": norm["overall_status"],
            "phases": norm["phases"],
            "primary_completion_date": norm["primary_completion_date"] or "",
            "primary_completion_date_type": pcd_t,
            "sponsor": norm["sponsor"],
            "status": norm["overall_status"],
            "title": norm["title"],
        }
        if norm.get("why_stopped"):
            entry["why_stopped"] = norm["why_stopped"]
        ncts_map[nid] = entry
        nct_audit[nid] = {
            "title": norm["title"],
            "overall_status": norm["overall_status"],
            "phases": norm["phases"],
            "enrollment": norm["enrollment"],
            "enrollment_type": enr_t,
            "sponsor": norm["sponsor"],
        }
        bsum_txt = " ".join(str(desc.get("briefSummary") or "").split())
        if bsum_txt:
            summaries_map[nid] = bsum_txt

    lock_obj["schema_version"] = "2.19.0"
    lock_obj["pmids"] = dict(sorted(pmids_map.items()))
    lock_obj["dois"] = dict(sorted(dois_map.items()))
    lock_obj["ncts"] = dict(sorted(ncts_map.items()))
    LOCK_FP.write_text(json.dumps(lock_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    bsum_obj["summaries"] = dict(sorted(summaries_map.items()))
    bsum_obj["n_trials"] = len(bsum_obj["summaries"])
    bsum_obj["fetched_at_utc"] = now_iso
    BSUM_FP.write_text(json.dumps(bsum_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    receipt = {
        "schema_version": "2.19.0",
        "fetched_at_utc": now_iso,
        "efetch_xml_sha256": efetch_sha,
        "added_pmids": sorted(live_pmids.keys()),
        "added_datacite_dois": sorted(datacite_recs.keys()),
        "refreshed_crossref_doi": shibata_rec,
        "added_ncts": nct_audit,
        "n_pmids_total": len(lock_obj["pmids"]),
        "n_dois_total": len(lock_obj["dois"]),
        "n_ncts_total": len(lock_obj["ncts"]),
    }
    CACHE_FP.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
