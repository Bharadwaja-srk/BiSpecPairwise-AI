"""Fetch the public evidence corpus declared in docs/rag_corpus_manifest.json.

Only public metadata/full text exposed by the source APIs is stored. The
script never fabricates a source: a failed fetch is recorded as `failed` in
`data/rag_corpus/fetch_report.json` and excluded from ingestion.

Usage:
    python scripts/fetch_corpus.py [--out data/rag_corpus] [--manifest ...]

Sources:
  * PubMed E-utilities (efetch XML) for PMIDs / DOIs
  * ClinicalTrials.gov API v2 for NCT IDs
  * direct HTTP for public web pages (HTML -> text)
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import httpx

ROOT = Path(__file__).resolve().parents[1]
if __package__ in (None, ""):
    sys.path.insert(0, str(ROOT))
DEFAULT_MANIFEST = ROOT / "docs" / "rag_corpus_manifest.json"
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
CTGOV = "https://clinicaltrials.gov/api/v2/studies"
USER_AGENT = "BSPAI-RAG-corpus/1.0 (public research corpus; contact: repo owner)"


def _slug(source_id: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", source_id)[:120]


def _strip_html(raw: str) -> str:
    text = re.sub(r"(?is)<(script|style|noscript|svg).*?</\1>", " ", raw)
    text = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</li>|</h[1-6]>", "\n", text)
    text = re.sub(r"(?s)<[^>]+>", " ", text)
    text = html.unescape(text)
    text = re.sub(r"[ \t\xa0]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n\n", text)
    return text.strip()


def _clean(value: str | None) -> str:
    return re.sub(r"\s+", " ", value or "").strip()


def fetch_pubmed(
    client: httpx.Client, source_id: str, doi: str | None = None
) -> dict[str, Any]:
    if source_id.upper().startswith("PMID:"):
        term = f"{source_id.split(':', 1)[1]}[pmid]"
    else:
        if not doi:
            raise RuntimeError("no PMID or DOI available")
        term = f"{doi}[doi]"
    search = client.get(
        f"{EUTILS}/esearch.fcgi",
        params={"db": "pubmed", "term": term, "retmode": "json", "tool": "BSPAI"},
    )
    search.raise_for_status()
    ids = search.json().get("esearchresult", {}).get("idlist", [])
    if not ids:
        raise RuntimeError(f"PubMed search returned no records for {term}")
    pmid = ids[0]
    fetched = client.get(
        f"{EUTILS}/efetch.fcgi",
        params={"db": "pubmed", "id": pmid, "retmode": "xml", "tool": "BSPAI"},
    )
    fetched.raise_for_status()
    root = ET.fromstring(fetched.text)
    title = _clean(" ".join(n.text or "" for n in root.findall(".//ArticleTitle")))
    abstract_parts = []
    for node in root.findall(".//Abstract/AbstractText"):
        label = node.attrib.get("Label")
        text = _clean("".join(node.itertext()))
        abstract_parts.append(f"{label}: {text}" if label else text)
    journal = _clean(" ".join(n.text or "" for n in root.findall(".//Journal/Title")))
    year = _clean(
        " ".join(n.text or "" for n in root.findall(".//JournalIssue/PubDate/Year"))
    )
    if not title or not abstract_parts:
        raise RuntimeError("PubMed record missing title or abstract")
    text = "\n\n".join(
        part
        for part in [
            f"Title: {title}",
            f"Journal: {journal}" if journal else "",
            f"PMID: {pmid}",
            f"Publication year: {year}" if year else "",
            "Abstract:\n" + "\n".join(abstract_parts),
        ]
        if part
    )
    return {
        "text": text,
        "title": title,
        "publication_date": year or None,
        "metadata": {"pmid": pmid, "journal": journal, "retrieval_method": "pubmed-eutils"},
    }


def fetch_crossref(client: httpx.Client, doi: str) -> dict[str, Any]:
    response = client.get(f"https://api.crossref.org/works/{doi}")
    response.raise_for_status()
    message = response.json().get("message", {})
    title = _clean(" ".join(message.get("title") or []))
    abstract = _strip_html(" ".join(message.get("abstract") or []))
    if not title or not abstract:
        raise RuntimeError("Crossref record missing title or abstract")
    return {
        "text": f"Title: {title}\n\nDOI: {doi}\n\nAbstract:\n{abstract}",
        "title": title,
        "publication_date": (message.get("issued", {}).get("date-parts") or [[None]])[0][0],
        "metadata": {"doi": doi, "retrieval_method": "crossref"},
    }


def fetch_trial(client: httpx.Client, nct: str) -> dict[str, Any]:
    response = client.get(f"{CTGOV}/{nct}", params={"format": "json"})
    response.raise_for_status()
    study = response.json()
    protocol = study.get("protocolSection", {})
    ident = protocol.get("identificationModule", {})
    status = protocol.get("statusModule", {})
    desc = protocol.get("descriptionModule", {})
    conditions = protocol.get("conditionsModule", {}).get("conditions", [])
    from rag.retrieval.intervention_identity import (
        resolve_registry_interventions,
    )

    registry_interventions = protocol.get(
        "armsInterventionsModule", {}
    ).get("interventions", [])

    interventions = [
        item.get("name", "")
        for item in registry_interventions
    ]

    intervention_identities = resolve_registry_interventions(
        registry_interventions
    )
    title = _clean(ident.get("officialTitle") or ident.get("briefTitle"))
    summary = _clean(desc.get("briefSummary"))
    detailed = _clean(desc.get("detailedDescription"))
    if not title or not (summary or detailed):
        raise RuntimeError("ClinicalTrials record missing title or summary")
    text = "\n\n".join(
        part
        for part in [
            f"Title: {title}",
            f"NCT ID: {nct}",
            f"Status: {_clean(status.get('overallStatus'))}",
            f"Conditions: {', '.join(conditions)}" if conditions else "",
            f"Interventions: {', '.join(i for i in interventions if i)}" if interventions else "",
            f"Start date: {_clean(status.get('startDateStruct', {}).get('date'))}"
            if status.get("startDateStruct")
            else "",
            f"Brief summary:\n{summary}" if summary else "",
            f"Detailed description:\n{detailed}" if detailed else "",
        ]
        if part
    )
    return {
        "text": text,
        "title": title,
        "publication_date": status.get("startDateStruct", {}).get("date"),
        "metadata": {
            "nct_id": nct,
            "status": status.get("overallStatus"),
            "status_verified_date": status.get("statusVerifiedDate"),
            "registry_interventions": registry_interventions,
            "intervention_identities": intervention_identities,
            "retrieval_method": "clinicaltrials-v2",
        },
    }


def fetch_web(client: httpx.Client, url: str) -> dict[str, Any]:
    response = client.get(url)
    response.raise_for_status()
    text = _strip_html(response.text)
    if len(text) < 400:
        raise RuntimeError(f"page yielded only {len(text)} chars of text")
    title_match = re.search(r"(?is)<title[^>]*>(.*?)</title>", response.text)
    title = _clean(html.unescape(title_match.group(1))) if title_match else url
    return {
        "text": text[:120_000],
        "title": title,
        "publication_date": None,
        "metadata": {"retrieval_method": "http-html"},
    }


def fetch_manifest_page(client: httpx.Client, source: dict[str, Any]) -> dict[str, Any]:
    """Use a manifest-pinned historical copy if the public original has moved."""
    url = source["url"]
    try:
        return fetch_web(client, url)
    except httpx.HTTPStatusError as exc:
        archive_url = source.get("archive_url")
        if exc.response.status_code not in (404, 410) or not archive_url:
            raise
        payload = fetch_web(client, archive_url)
        payload["metadata"].update({
            "retrieval_method": "http-html-archive",
            "original_url": url,
            "archive_url": archive_url,
            "archive_date": source.get("archive_date"),
        })
        return payload


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--out", type=Path, default=ROOT / "data" / "rag_corpus")
    args = parser.parse_args()

    manifest = json.loads(args.manifest.read_text(encoding="utf-8-sig"))
    args.out.mkdir(parents=True, exist_ok=True)
    report: list[dict[str, Any]] = []
    fetched_count = 0

    with httpx.Client(
        timeout=45.0,
        follow_redirects=True,
        headers={"User-Agent": USER_AGENT},
    ) as client:
        for source in manifest.get("sources", []):
            source_id = source["source_id"]
            url = source.get("url") or ""
            row: dict[str, Any] = {
                "source_id": source_id,
                "title": source.get("title"),
                "source_type": source.get("source_type", "unknown"),
                "url": url,
                "status": "failed",
                "fetched_at": datetime.now(timezone.utc).isoformat(),
            }
            try:
                if source_id.upper().startswith("PMID:") or source_id.lower().startswith("doi:"):
                    try:
                        payload = fetch_pubmed(
                            client,
                            source_id,
                            doi=source_id.split(":", 1)[1]
                            if source_id.lower().startswith("doi:")
                            else None,
                        )
                    except Exception:
                        if source_id.lower().startswith("doi:"):
                            payload = fetch_crossref(client, source_id.split(":", 1)[1])
                        else:
                            raise
                elif source_id.upper().startswith("NCT"):
                    payload = fetch_trial(client, source_id.upper())
                elif url:
                    payload = fetch_manifest_page(client, source)
                else:
                    raise RuntimeError("no fetch strategy for this source")

                document = {
                    "source_id": source_id,
                    "title": payload["title"],
                    "source": source.get("source_type", "unknown"),
                    "url": payload.get("metadata", {}).get("archive_url") or url or None,
                    "publication_date": payload.get("publication_date"),
                    "text": payload["text"],
                    "metadata": {
                        "source_type": source.get("source_type", "unknown"),
                        "manifest_title": source.get("title"),
                        **payload.get("metadata", {}),
                    },
                }
                path = args.out / f"{_slug(source_id)}.json"
                path.write_text(
                    json.dumps(document, ensure_ascii=False, indent=2), encoding="utf-8"
                )
                row.update(
                    {
                        "status": "fetched",
                        "path": str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
                        "chars": len(document["text"]),
                        "resolved_title": document["title"],
                        "resolved_url": document["url"],
                    }
                )
                fetched_count += 1
            except Exception as exc:
                row["error"] = f"{type(exc).__name__}: {exc}"
            report.append(row)
            print(f"[{row['status']:7}] {source_id}: {row.get('chars', '')} chars {row.get('error', '')}")

    (args.out / "fetch_report.json").write_text(
        json.dumps(
            {
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "manifest": str(args.manifest),
                "fetched": fetched_count,
                "total": len(report),
                "sources": report,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"\nFetched {fetched_count}/{len(report)} sources into {args.out}")
    return 0 if fetched_count else 1


if __name__ == "__main__":
    sys.exit(main())
