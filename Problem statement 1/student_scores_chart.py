"""Fetch student test scores, calculate the average, and save a bar chart."""

from __future__ import annotations

import argparse
import json
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import matplotlib.pyplot as plt


def fetch_json(url: str) -> Any:
    request = Request(url, headers={"User-Agent": "ProblemStatement1/1.0"})
    with urlopen(request, timeout=20) as response:
        return json.loads(response.read().decode("utf-8"))


def normalize_scores(payload: Any) -> list[tuple[str, float]]:
    records = payload
    if isinstance(payload, dict):
        records = payload.get("students", payload.get("data", payload.get("results")))
    if not isinstance(records, list):
        raise ValueError("API response must be a list or contain a 'students', 'data', or 'results' list.")
    result: list[tuple[str, float]] = []
    for index, record in enumerate(records, start=1):
        if not isinstance(record, dict):
            continue
        name = record.get("name", record.get("student", f"Student {index}"))
        score = record.get("score", record.get("test_score", record.get("marks")))
        try:
            result.append((str(name), float(score)))
        except (TypeError, ValueError):
            continue
    if not result:
        raise ValueError("No valid student scores found; each record needs a numeric score.")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("api_url", help="REST API URL returning student names and scores as JSON")
    parser.add_argument("--output", default="student_scores.png", help="Chart image path")
    args = parser.parse_args()
    try:
        scores = normalize_scores(fetch_json(args.api_url))
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError, ValueError) as exc:
        parser.error(f"Could not retrieve student scores: {exc}")

    average = sum(score for _, score in scores) / len(scores)
    print(f"Average score: {average:.2f} ({len(scores)} student(s))")
    for name, score in scores:
        print(f"- {name}: {score:g}")

    names, values = zip(*scores)
    plt.figure(figsize=(max(7, len(names) * 0.7), 5))
    bars = plt.bar(names, values, color="#4776c5")
    plt.axhline(average, color="#d14b4b", linestyle="--", label=f"Average: {average:.2f}")
    plt.bar_label(bars, fmt="%.1f", padding=3)
    plt.title("Student Test Scores")
    plt.xlabel("Student")
    plt.ylabel("Score")
    plt.xticks(rotation=30, ha="right")
    plt.legend()
    plt.tight_layout()
    plt.savefig(args.output, dpi=150)
    print(f"Chart saved to {args.output}")


if __name__ == "__main__":
    main()
