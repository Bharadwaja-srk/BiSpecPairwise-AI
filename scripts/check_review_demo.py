"""Smoke-check the local review demo and save one explicitly marked fixture."""

import argparse
import json
from urllib.error import URLError
from urllib.parse import quote
from urllib.request import Request, urlopen


def get_json(url: str, payload: dict | None = None) -> dict:
    request = Request(
        url,
        data=json.dumps(payload).encode() if payload is not None else None,
        headers={"Accept": "application/json", "Content-Type": "application/json"},
    )
    with urlopen(request, timeout=15) as response:
        return json.load(response)


def check_demo(frontend_port: int, rag_port: int) -> str:
    frontend = f"http://127.0.0.1:{frontend_port}"
    api = f"{frontend}/api"
    with urlopen(frontend, timeout=15) as response:
        if response.headers.get_content_type() != "text/html":
            raise ValueError("Expected the frontend to serve HTML.")

    rag = get_json(f"http://127.0.0.1:{rag_port}/health")
    if rag.get("status") != "ok" or rag.get("llm", {}).get("provider") != "mock":
        raise ValueError("Start RAG in healthy mock mode before saving a review fixture.")

    health = get_json(f"{api}/health")
    if health.get("database") != "connected":
        raise ValueError("The backend is reachable but PostgreSQL is disconnected.")

    stores = get_json(f"{api}/features/stores")["stores"]
    indications = {"HCC", "HNSCC", "NSCLC", "PDAC"}
    if not indications.issubset(stores):
        raise ValueError("The readiness endpoint did not return all four indications.")
    print("Readiness:", ", ".join(f"{key}={stores[key]['status']}" for key in sorted(indications)))

    report = get_json(f"{api}/research", {
        "query": "Project review smoke check",
        "is_test_fixture": True,
    })
    if report.get("persistence") != "persisted" or report.get("is_test_fixture") is not True:
        raise ValueError("The mock report was not saved with its fixture flag.")
    report_id = report["report_id"]
    history = get_json(f"{api}/research-reports?limit=25")
    if not any(item["report_id"] == report_id and item["is_test_fixture"] for item in history["items"]):
        raise ValueError("The new fixture is missing from report history.")
    saved = get_json(f"{api}/research-reports/{quote(report_id, safe='')}")
    if saved["report"]["report_id"] != report_id or saved.get("is_test_fixture") is not True:
        raise ValueError("The saved detail does not match the fixture returned by creation.")
    return report_id


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frontend-port", type=int, default=3000)
    parser.add_argument("--rag-port", type=int, default=8002)
    args = parser.parse_args()
    try:
        report_id = check_demo(args.frontend_port, args.rag_port)
    except (URLError, KeyError, ValueError) as error:
        parser.exit(1, f"Demo check failed: {error}\n")
    print(f"Frontend, API, and saved mock report verified. Report ID: {report_id}")


if __name__ == "__main__":
    main()
