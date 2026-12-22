"""Idempotently refresh schemas/verified_citations_lock.json, cache/api_snapshots/ctgov_brief_summaries.json,
and cache/api_snapshots/international_trials_ledger.json to ExploreALS v2.19.4.

Executes live external API verification for all net-new v2.19.4 Option-A identifiers across the
four lean Option-1 thematic guardrails (UPD-2026-12-22-01..04, RUN-P4-052):
  - Live NCBI efetch XML for 26 net-new PMIDs (24 primary + 2 linked Published Erratum notices
    37324497 and 33616612; checking RetractionIn == False and unlocked_errata == 0):
      * Conlon 2018 / LeafCutter: 29229983 (Li 2018 Nat Genet LeafCutter)
      * ROCK1/ROCK2: 42372734 (Pena 2026 REAL), 38416402 (SAFE-ROCK 2024), 17903999 (Hanada 2005 CSF),
        16249185 (Jacobs 2006 2ESM), 28166443 (AOX1 species diff 2018), 40614122 (belumosudil PK 2025),
        40145677 (belumosudil P-gp/BCRP 2025), 10998351 (Davies 2000 kinase selectivity)
      * PDE4B/PDE4D/MIF: 35517783 + 37324497 (BI 1015550/nerandomilast + corrigendum), 40387033 (FIBRONEER-IPF),
        40388329 (FIBRONEER-ILD), 34016561 (Babu 2021 ALS ibudilast), 30157388 (Fox 2018 SPRINT-MS),
        30131563 (Zhang 2018 6BOJ UCR2 Phe599), 22464250 (Lee 2012 PDE4D acrodysostosis-2),
        20534506 (Cho 2010 MIF-ibudilast 3IJG), 19032723 (Rolan 2008 ibudilast PK), 38703766 (Alfahel 2024 MIF)
      * ABL1/ABL2: 41634026 (PROSEEK 2026), 41721133 (201 Trial 2026), 33315105 + 33616612 (NILO-PD + erratum),
        28329763 (Wylie 2017 asciminib 5MO4), 22493660 (Levinson 2012 bosutinib 3UE4),
        28288113 (Wang 2017 ABL1 CHDSKM GoF), 27335408 (Koleske 2016 Arg-/- synaptic maturation)
  - Live CrossRef + OpenAlex metadata lock for 1 DOI not yet PubMed-indexed:
      * 10.1186/s12916-026-05410-w (Imamura et al., BMC Medicine 2026-11-14, iDReAM Phase 2 bosutinib)
  - Live ClinicalTrials.gov v2 API for 11 net-new NCTs (319 -> 330):
      * 4 ALS trials: NCT05218668 (REAL), NCT01935518 (IV fasudil pilot), NCT02238626 (ibudilast Ph2),
        NCT02714036 (ibudilast PET/NfL)
      * 7 mechanism/PKPD/safety comparators: NCT01982942 (SPRINT-MS), NCT05321069 (FIBRONEER-IPF),
        NCT05321082 (FIBRONEER-ILD), NCT03888222 (DLB bosutinib CSF), NCT03655236 (PROSEEK),
        NCT05424276 (201 Trial), NCT03205488 (NILO-PD)
  - Upserts 2 dual-registered Japanese iDReAM jRCT entries (jRCT2051190001 Ph1 & jRCT2051220002 Ph2,
    both cross="NCT04744532") into cache/api_snapshots/international_trials_ledger.json (28 -> 30).
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[3]
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from carbon_als.citation_lock import (  # noqa: E402
    upsert_doi,
    upsert_nct,
    upsert_pmid,
    validate_citation_lock_integrity,
)
from carbon_als.public_apis import find_unlocked_erratum_pmids  # noqa: E402

LOCK_FP = ROOT / "schemas" / "verified_citations_lock.json"
SUM_FP = ROOT / "cache" / "api_snapshots" / "ctgov_brief_summaries.json"
INTL_FP = ROOT / "cache" / "api_snapshots" / "international_trials_ledger.json"
CACHE_FP = ROOT / "work" / "phase4_final_synthesis" / "cache" / "v2194_lock_refresh_cache.json"
UA = "ExploreALS/2.19.4 (mailto:ricardo.agoga@proton.me)"

V2194_NEW_PMIDS: tuple[str, ...] = (
    # Conlon 2018 / LeafCutter
    "29229983",
    # ROCK1 / ROCK2
    "42372734",
    "38416402",
    "17903999",
    "16249185",
    "28166443",
    "40614122",
    "40145677",
    "10998351",
    # PDE4B / PDE4D / MIF
    "35517783",
    "37324497",
    "40387033",
    "40388329",
    "34016561",
    "30157388",
    "30131563",
    "22464250",
    "20534506",
    "19032723",
    "38703766",
    # ABL1 / ABL2
    "41634026",
    "41721133",
    "33315105",
    "33616612",
    "28329763",
    "22493660",
    "28288113",
    "27335408",
)

V2194_NEW_DOIS: tuple[str, ...] = (
    "10.1186/s12916-026-05410-w",
)

V2194_NEW_NCTS: tuple[str, ...] = (
    # 4 missing ALS trials
    "NCT05218668",
    "NCT01935518",
    "NCT02238626",
    "NCT02714036",
    # 7 mechanism / CSF PK / safety comparator trials cited in UPD-2026-12-22-03..04
    "NCT01982942",
    "NCT05321069",
    "NCT05321082",
    "NCT03888222",
    "NCT03655236",
    "NCT05424276",
    "NCT03205488",
)

V2194_INTL_JRCT_RECORDS: tuple[dict[str, object], ...] = (
    {
        "nct": "jRCT2051190001",
        "reg": "jRCT",
        "cross": "NCT04744532",
        "url": "https://jrct.mhlw.go.jp/en-latest-detail/jRCT2051190001",
        "btl": "iDReAM Phase 1 Open-Label Dose-Escalation Study of Bosutinib in ALS",
        "ttl": "An open-label, multi-center, phase 1 dose-escalation study of bosutinib in patients with amyotrophic lateral sclerosis (iDReAM Study Phase 1)",
        "bsum": (
            "Japanese multicenter open-label Phase 1 dose-escalation study of oral Src/c-Abl inhibitor bosutinib "
            "(100, 200, 300, or 400 mg/day for 12 weeks; dual-registered under umbrella NCT04744532) in patients with ALS "
            "(Imamura et al., EClinicalMedicine 2022, PMID:36467452, PMC9716331). Among 13 treated participants "
            "(12 completed), gastrointestinal adverse events occurred in 92.3%, liver-function AEs in 53.8%, and "
            "400 mg/day hit dose-limiting hepatic/rash toxicity, establishing 100-300 mg/day for Phase 2 without "
            "direct human ALS CSF PK measurement."
        ),
        "bsum_src": "Published Primary Trial & Registry Record (PMID:36467452 / jRCT2051190001)",
        "st": "COMPLETED",
        "ph": "PHASE1",
        "enr": "13",
        "res": "true",
        "pcd": "2021-03-31",
        "cd": "2021-03-31",
        "lup": "2026-12-22",
        "sp": "Kyoto University",
        "eals": "NONE",
        "role": "HISTORICAL_OR_COMPARATOR_REFERENCE",
        "ind": "ALS_CLINICAL",
        "cits": ["PMID:36467452"],
        "asof": "2026-12-22",
    },
    {
        "nct": "jRCT2051220002",
        "reg": "jRCT",
        "cross": "NCT04744532",
        "url": "https://jrct.mhlw.go.jp/en-latest-detail/jRCT2051220002",
        "btl": "iDReAM Phase 2 Open-Label Study of Bosutinib in ALS Using External Controls",
        "ttl": "Safety and exploratory efficacy of bosutinib in amyotrophic lateral sclerosis: a multicenter, open-label phase 2 trial using external controls (iDReAM Study Phase 2)",
        "bsum": (
            "Japanese multicenter open-label Phase 2 study of oral Src/c-Abl inhibitor bosutinib (200 or 300 mg/day "
            "for 24 weeks; dual-registered under umbrella NCT04744532) in ALS patients using external historical controls "
            "(MCI186-19 placebo and JaCALS registry; Imamura et al., BMC Medicine, 2026-11-14, DOI:10.1186/s12916-026-05410-w). "
            "Lacks an internal randomized placebo arm and direct human ALS CSF PK measurement; manageable diarrhea, "
            "hepatic transaminase elevations, and rash mirrored CML labeling, leaving randomized placebo-controlled ALS "
            "efficacy strictly unproven."
        ),
        "bsum_src": "Published Primary Trial & Registry Record (DOI:10.1186/s12916-026-05410-w / jRCT2051220002)",
        "st": "COMPLETED",
        "ph": "PHASE2",
        "enr": "26",
        "res": "true",
        "pcd": "2024-01-16",
        "cd": "2024-07-31",
        "lup": "2026-12-22",
        "sp": "Kyoto University",
        "eals": "NONE",
        "role": "HISTORICAL_OR_COMPARATOR_REFERENCE",
        "ind": "ALS_CLINICAL",
        "cits": ["DOI:10.1186/s12916-026-05410-w"],
        "asof": "2026-12-22",
    },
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
            "verified_via": "ncbi_efetch_v2194",
        }
        if pmcid:
            rec["pmcid"] = pmcid
        if corrections_noted:
            rec["corrections_noted"] = corrections_noted
        out[pmid] = rec
    missing = sorted(set(uniq) - set(out.keys()))
    assert not missing, f"NCBI efetch missing PMIDs: {missing}"
    return out, xml_sha


def _fetch_crossref_doi(doi: str) -> dict[str, object]:
    dl = doi.lower().strip()
    cr = json.loads(_http_get(f"https://api.crossref.org/works/{urllib.parse.quote(dl, safe='')}", timeout=30).decode("utf-8"))
    msg = cr["message"]
    title = _strip_html(str((msg.get("title") or [""])[0]))
    journal = str((msg.get("container-title") or [""])[0]).strip()
    dp = (msg.get("published") or msg.get("issued") or {}).get("date-parts", [[None]])[0]
    yr_int = int(dp[0]) if dp and dp[0] else None
    au0 = (msg.get("author") or [{}])[0]
    fam = str(au0.get("family") or "").strip()
    giv = str(au0.get("given") or "").strip()
    init = "".join(w[0] for w in giv.split() if w) if giv else ""
    first_author = f"{fam} {init}".strip() if fam else "Unknown"
    return {
        "doi": dl,
        "title": title,
        "first_author": first_author,
        "journal": journal,
        "year": yr_int,
        "verified_via": "crossref_v2194",
    }


def _fetch_ctgov_nct(nct_id: str) -> tuple[dict[str, object], str]:
    url = f"https://clinicaltrials.gov/api/v2/studies/{nct_id}"
    data = json.loads(_http_get(url, timeout=30).decode("utf-8"))
    ps = data["protocolSection"]
    idm = ps.get("identificationModule") or {}
    sm = ps.get("statusModule") or {}
    dm = ps.get("designModule") or {}
    spm = ps.get("sponsorCollaboratorsModule") or {}
    dsm = ps.get("descriptionModule") or {}
    enr = dm.get("enrollmentInfo") or {}
    brief = str(idm.get("briefTitle") or "").strip()
    official = str(idm.get("officialTitle") or brief).strip()
    overall = str(sm.get("overallStatus") or "").strip()
    bsum = str(dsm.get("briefSummary") or "").strip()
    rec = {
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
    return rec, bsum


def main() -> None:
    CACHE_FP.parent.mkdir(parents=True, exist_ok=True)
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    lock_obj = json.loads(LOCK_FP.read_text(encoding="utf-8"))
    lock_obj.setdefault("pmids", {})
    lock_obj.setdefault("dois", {})
    lock_obj.setdefault("ncts", {})

    # 1. Fetch net-new PMIDs + auto-lock any ErratumIn
    live_pmids, efetch_sha = _fetch_ncbi_efetch_batch(V2194_NEW_PMIDS)
    assert "leafcutter" in str(live_pmids["29229983"]["title"]).lower()
    assert "fasudil" in str(live_pmids["42372734"]["title"]).lower()
    assert "nerandomilast" in str(live_pmids["40387033"]["title"]).lower()
    assert "vodobatinib" in str(live_pmids["41634026"]["title"]).lower()

    extra_errata = find_unlocked_erratum_pmids(live_pmids, set(lock_obj["pmids"].keys()) | set(live_pmids.keys()))
    errata_sha = ""
    if extra_errata:
        err_recs, errata_sha = _fetch_ncbi_efetch_batch(extra_errata)
        live_pmids.update(err_recs)

    for pm, rec in sorted(live_pmids.items()):
        assert not rec["retracted"], f"PMID:{pm} flagged retracted!"
        assert str(rec.get("first_author") or "").strip(), f"PMID:{pm} missing first_author"
        upsert_pmid(lock_obj, pm, rec)
        if rec.get("doi"):
            dl = str(rec["doi"]).lower().strip()
            upsert_doi(
                lock_obj,
                dl,
                {
                    "doi": dl,
                    "pmid": pm,
                    "title": rec["title"],
                    "first_author": rec["first_author"],
                    "journal": rec["journal"],
                    "year": rec["year"],
                    **({"pmcid": rec["pmcid"]} if rec.get("pmcid") else {}),
                },
            )

    # 2. Fetch CrossRef metadata for DOI not yet PubMed-indexed (10.1186/s12916-026-05410-w)
    doi_recs: dict[str, dict] = {}
    for doi in V2194_NEW_DOIS:
        drec = _fetch_crossref_doi(doi)
        assert "bosutinib" in str(drec["title"]).lower(), drec
        upsert_doi(lock_obj, str(drec["doi"]), drec)
        doi_recs[str(drec["doi"])] = drec

    # 3. Fetch 11 net-new CT.gov NCTs + backfill ctgov_brief_summaries.json
    sum_obj = json.loads(SUM_FP.read_text(encoding="utf-8")) if SUM_FP.is_file() else {"summaries": {}}
    summaries_map = dict(sum_obj.get("summaries") or {})
    nct_recs: dict[str, dict] = {}
    for nct in V2194_NEW_NCTS:
        rec, bsum = _fetch_ctgov_nct(nct)
        upsert_nct(lock_obj, nct, rec)
        nct_recs[nct] = rec
        if bsum:
            summaries_map[nct] = bsum

    # 4. Also refresh NCT07321860, NCT04057898, NCT04744532, NCT03792490 live metadata/summaries if present
    for nct in ("NCT07321860", "NCT04057898", "NCT04744532", "NCT03792490"):
        rec, bsum = _fetch_ctgov_nct(nct)
        upsert_nct(lock_obj, nct, rec)
        if bsum:
            summaries_map[nct] = bsum

    rem_err = find_unlocked_erratum_pmids(live_pmids, set(lock_obj["pmids"].keys()))
    assert not rem_err, f"Unlocked errata remain: {rem_err}"

    lock_obj["schema_version"] = "2.19.4"
    lock_obj["pmids"] = dict(sorted(lock_obj["pmids"].items()))
    lock_obj["dois"] = dict(sorted(lock_obj["dois"].items()))
    lock_obj["ncts"] = dict(sorted(lock_obj["ncts"].items()))
    integ_errs = validate_citation_lock_integrity(lock_obj)
    assert not integ_errs, f"Citation lock integrity errors: {integ_errs[:5]}"
    LOCK_FP.write_text(json.dumps(lock_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    sum_obj["fetched_at_utc"] = now_iso
    sum_obj["summaries"] = dict(sorted(summaries_map.items()))
    SUM_FP.write_text(json.dumps(sum_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    # 5. Upsert 2 dual-registered Japanese iDReAM jRCT entries into international_trials_ledger.json
    intl_obj = json.loads(INTL_FP.read_text(encoding="utf-8-sig"))
    existing_trials = [t for t in intl_obj.get("trials", []) if t.get("nct") not in {"jRCT2051190001", "jRCT2051220002"}]
    existing_trials.extend(V2194_INTL_JRCT_RECORDS)
    existing_trials.sort(key=lambda t: str(t.get("nct", "")))
    intl_obj["fetched_at_utc"] = now_iso
    intl_obj["n_trials"] = len(existing_trials)
    intl_obj["trials"] = existing_trials
    INTL_FP.write_text(json.dumps(intl_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    receipt = {
        "schema_version": "2.19.4",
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
        "added_dois_crossref": doi_recs,
        "added_ncts": nct_recs,
        "added_intl_jrct": [r["nct"] for r in V2194_INTL_JRCT_RECORDS],
        "n_pmids_total": len(lock_obj["pmids"]),
        "n_dois_total": len(lock_obj["dois"]),
        "n_ncts_total": len(lock_obj["ncts"]),
        "n_intl_trials_total": len(existing_trials),
    }
    CACHE_FP.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(
        f"PASS 53a_refresh_citations_lock_v2194: added_pmids={len(live_pmids)} "
        f"(extra_errata={extra_errata}), added_crossref_dois={len(doi_recs)}, "
        f"added_ncts={len(nct_recs)}, intl_total={len(existing_trials)} | "
        f"totals: pmids={len(lock_obj['pmids'])}, dois={len(lock_obj['dois'])}, ncts={len(lock_obj['ncts'])}"
    )


if __name__ == "__main__":
    main()
