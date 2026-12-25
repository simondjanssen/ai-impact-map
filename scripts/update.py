#!/usr/bin/env python3
"""Rebuild the data folder from the public API and CSV files on simondjanssen.nl.

Usage: python3 scripts/update.py
Needs only the Python standard library. Nothing is written unless every check passes.
"""
import csv
import io
import json
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SITE = "https://simondjanssen.nl"
DATA = Path(__file__).resolve().parent.parent / "data"
COUNTRY_FILES = {
    "nl": "/data/ai-blootstellingskaart-data.csv",
    "us": "/en/ai-map/us/data",
    "uk": "/data/uk-ai-exposure-map.csv",
    "de": "/data/ki-expositionskarte-deutschland.csv",
    "fr": "/data/fr-ai-exposure-map.csv",
}
COLUMNS = [
    "country", "name", "name_en", "sector", "ai_score", "jobs", "jobs_estimated", "jobs_basis",
    "salary", "salary_currency", "salary_basis", "salary_estimated", "salary_medians_averaged", "salary_lower_bound", "in_totals",
    "forecast_2030_pct", "range_low", "range_high", "trend", "notes", "url",
]


def get(url):
    request = urllib.request.Request(url, headers={"User-Agent": "ai-impact-map-update"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8-sig")


def api(**params):
    return json.loads(get(f"{SITE}/api/occupation?{urllib.parse.urlencode(params)}"))


def row(country, name, in_totals):
    d = api(country=country, name=name)
    if d["name"] != name:
        raise SystemExit(f"{country}: asked for {name}, got {d['name']}")
    salary, forecast = d["salary"] or {}, d["forecast_2030"]
    return {
        "country": country, "name": name, "name_en": d["name_en"], "sector": d["sector"],
        "ai_score": d["ai_score"], "jobs": d["jobs"], "jobs_estimated": str(d["jobs_estimated"]).lower(),
        "jobs_basis": d["jobs_basis"],
        "salary": salary.get("amount", ""), "salary_currency": salary.get("currency", ""),
        "salary_basis": salary.get("basis", ""),
        "salary_estimated": str(bool(salary.get("estimated"))).lower() if salary else "",
        "salary_medians_averaged": salary.get("averaged_medians", ""),
        "in_totals": str(in_totals).lower(),
        "salary_lower_bound": str(salary["lower_bound"]).lower() if salary else "",
        "forecast_2030_pct": forecast["change_pct"], "range_low": forecast["range_low"],
        "range_high": forecast["range_high"], "trend": forecast["trend"],
        "notes": " ".join(d["notes"]), "url": d["url"],
    }


def main():
    index = api()
    jobs = [(c, o["name"], o["in_totals"]) for c in COUNTRY_FILES for o in api(country=c)["occupations"]]
    if len(jobs) != index["total"]:
        raise SystemExit(f"Expected {index['total']} occupations, found {len(jobs)}")
    with ThreadPoolExecutor(8) as pool:
        rows = list(pool.map(lambda j: row(*j), jobs))
        files = dict(zip(COUNTRY_FILES, pool.map(lambda p: get(SITE + p), COUNTRY_FILES.values())))

    for r in rows:
        if not (0 <= r["ai_score"] <= 10 and r["jobs"] > 0 and r["range_low"] <= r["forecast_2030_pct"] <= r["range_high"]):
            raise SystemExit(f"Implausible values: {r}")
    for country, text in files.items():
        expected = sum(1 for c, *_ in jobs if c == country)
        found = len(list(csv.DictReader(io.StringIO(text))))
        if found != expected:
            raise SystemExit(f"{country}: CSV has {found} rows, API has {expected}")

    (DATA / "countries").mkdir(parents=True, exist_ok=True)
    with open(DATA / "ai-impact-map.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    for country, text in files.items():
        (DATA / "countries" / f"{country}.csv").write_text(text, encoding="utf-8")
    print(f"{len(rows)} occupations in {len(files)} countries written to {DATA}")


if __name__ == "__main__":
    main()
