"""Idempotently refresh schemas/verified_citations_lock.json to ExploreALS v2.19.1.

Executes live external API verification for all net-new v2.19.1 identifiers:
  - Live NCBI efetch XML for 10 net-new PMIDs (checking RetractionIn & auto-fetching any ErratumIn):
      * 41310232 (Suhre K et al. 2025 Nat Genet: nanoparticle MS plasma pQTL GWAS, I3L4D6/SRL)
      * 36050321 (Young WJ et al. 2022 Nat Commun: QRS GWAS GCST90179162)
      * 43132787 (Young WJ et al. 2026 Nat Commun: Author Correction to 36050321, author middle-name typo only)
      * 39966646 (Tadros R et al. 2025 Nat Genet: Hypertrophic cardiomyopathy MTAG GCST90435257)
      * 42097137 (Koprulu M et al. 2026: Circulating ITGB6 pQTL GCST90860250)
      * 40112111 (Zoladek J et al. 2025 PNAS: MITD1 brain/microglial IFN-inducible ESCRT-III factor)
      * 28334140 (Gao Y, Zhang J, Zhao F 2018 Brief Bioinform: CIRI2 canonical GT-AG back-splicing circRNA caller)
      * 38823018 (Karasik A et al. 2024 Cell Rep: RNase L endonucleolytic cleavage in innate immunity)
      * 41748288 (Karasik A et al. 2026 RNA: Stalled translation on RNase L-cleaved transcripts)
      * 39845873 (Schlor LA et al. 2025 Chem Sci: Potent inhibitors of human RNA ligase RLIG1/C12orf29)
  - Live bioRxiv/Crossref API check for 1 net-new preprint DOI:
      * 10.64898/2026.12.17.774882 (genome-gazing computational conjectures companion preprint)
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import urllib.request
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[3]
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from carbon_als.public_apis import find_unlocked_erratum_pmids  # noqa: E402

LOCK_FP = ROOT / "schemas" / "verified_citations_lock.json"
CACHE_FP = ROOT / "work" / "phase4_final_synthesis" / "cache" / "v2191_lock_refresh_cache.json"
UA = "ExploreALS/2.19.1 (mailto:ricardo.agoga@proton.me)"

V2191_NEW_PMIDS: tuple[str, ...] = (
    "28334140",
    "36050321",
    "38823018",
    "39845873",
    "39966646",
    "40112111",
    "41310232",
    "41748288",
    "42097137",
    "43132787",
)

V2191_NEW_PREPRINT_DOIS: tuple[str, ...] = (
    "10.64898/2026.12.17.774882",
)


def _http_get(url: str, timeout: int = 35) -> bytes:
    req = urllib.request.Request(
        url, headers={"User-Agent": UA, "Accept": "application/json,application/xml,*/*"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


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
            "verified_via": "ncbi_efetch_v2191",
        }
        if pmcid:
            rec["pmcid"] = pmcid
        if corrections_noted:
            rec["corrections_noted"] = corrections_noted
        out[pmid] = rec
    missing = sorted(set(pmids) - set(out.keys()))
    assert not missing, f"NCBI efetch missing PMIDs: {missing}"
    return out, xml_sha


def _fetch_preprint_doi(doi: str) -> dict[str, object]:
    # Try Crossref first, then bioRxiv content API
    cr_url = f"https://api.crossref.org/works/{doi}"
    try:
        msg = json.loads(_http_get(cr_url, timeout=30).decode("utf-8"))["message"]
        title = " ".join(str((msg.get("title") or [""])[0]).split())
        authors = msg.get("author") or []
        fa = ""
        if authors:
            a0 = authors[0]
            fam = str(a0.get("family") or a0.get("name") or "").strip()
            giv = str(a0.get("given") or "").strip()
            init = "".join(p[0] for p in giv.split() if p)
            fa = f"{fam} {init}".strip() if fam else ""
        dp = (msg.get("posted") or msg.get("published") or msg.get("created") or {}).get("date-parts") or [[2026]]
        yr = int(dp[0][0]) if dp and dp[0] else 2026
        jrn = str((msg.get("institution") or [{}])[0].get("name") or (msg.get("container-title") or ["bioRxiv"])[0])
        return {
            "doi": doi.lower(),
            "title": title,
            "first_author": fa or "Unknown",
            "journal": jrn,
            "year": yr,
            "type": str(msg.get("type") or "posted-content"),
            "verified_via": "crossref_v2191",
        }
    except Exception:
        bx_url = f"https://api.biorxiv.org/details/biorxiv/{doi}"
        bdata = json.loads(_http_get(bx_url, timeout=30).decode("utf-8"))
        coll = bdata.get("collection") or []
        assert coll, f"bioRxiv API returned no record for {doi}"
        rec = coll[-1]
        authors_raw = str(rec.get("authors") or "")
        fa = authors_raw.split(";")[0].strip() if authors_raw else "Unknown"
        yr = int(str(rec.get("date") or "2026")[:4])
        return {
            "doi": doi.lower(),
            "title": " ".join(str(rec.get("title") or "").split()),
            "first_author": fa,
            "journal": "bioRxiv",
            "year": yr,
            "type": "posted-content",
            "verified_via": "biorxiv_api_v2191",
        }


def main() -> None:
    CACHE_FP.parent.mkdir(parents=True, exist_ok=True)
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    lock_obj = json.loads(LOCK_FP.read_text(encoding="utf-8"))
    pmids_map = dict(lock_obj.get("pmids") or {})
    dois_map = dict(lock_obj.get("dois") or {})

    # 1. Fetch 10 net-new PMIDs
    live_pmids, efetch_sha = _fetch_ncbi_efetch_batch(V2191_NEW_PMIDS)
    # Check for any additional unlocked ErratumIn PMIDs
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

    # 2. Fetch preprint DOI
    preprint_recs: dict[str, dict] = {}
    for doi in V2191_NEW_PREPRINT_DOIS:
        rec = _fetch_preprint_doi(doi)
        dois_map[doi.lower()] = rec
        preprint_recs[doi.lower()] = rec

    # Verify zero unlocked errata among newly added PMIDs
    rem_err = find_unlocked_erratum_pmids(live_pmids, set(pmids_map.keys()))
    assert not rem_err, f"Unlocked errata remain: {rem_err}"

    lock_obj["schema_version"] = "2.19.1"
    lock_obj["pmids"] = dict(sorted(pmids_map.items()))
    lock_obj["dois"] = dict(sorted(dois_map.items()))
    LOCK_FP.write_text(json.dumps(lock_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    receipt = {
        "schema_version": "2.19.1",
        "fetched_at_utc": now_iso,
        "efetch_xml_sha256": efetch_sha,
        "added_pmids": {pm: {"first_author": r["first_author"], "year": r["year"], "journal": r["journal"], "title": r["title"], "doi": r["doi"]} for pm, r in sorted(live_pmids.items())},
        "added_preprint_dois": preprint_recs,
        "n_pmids_total": len(lock_obj["pmids"]),
        "n_dois_total": len(lock_obj["dois"]),
        "n_ncts_total": len(lock_obj.get("ncts") or {}),
    }
    CACHE_FP.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
