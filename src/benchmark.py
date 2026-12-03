"""AgentCloak benchmark helpers using Google Gemini OpenAI-compatible API."""
from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any

import pandas as pd
from openai import OpenAI

GOOGLE_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai"
DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")


def load_cases(path: str | Path) -> list[dict[str, Any]]:
    with open(path, "r", encoding="utf-8") as handle:
        payload = json.load(handle)
    cases = payload.get("cases")
    if not isinstance(cases, list) or not cases:
        raise ValueError("Dataset must contain a non-empty 'cases' list")
    return cases


def make_clients(
    google_api_key: str,
    agentcloak_base_url: str,
) -> tuple[OpenAI, OpenAI]:
    if not google_api_key:
        raise ValueError("GOOGLE_API_KEY is required")
    if not agentcloak_base_url:
        raise ValueError("AGENTCLOAK_BASE_URL is required")
    direct = OpenAI(api_key=google_api_key, base_url=GOOGLE_BASE_URL)
    # The exact proxy URL path must match the deployed AgentCloak release.
    proxy = OpenAI(api_key=google_api_key, base_url=agentcloak_base_url.rstrip("/") + "/")
    return direct, proxy


def request_once(
    client: OpenAI,
    *,
    model: str,
    prompt: str,
    temperature: float = 0.0,
    max_tokens: int = 150,
) -> dict[str, Any]:
    started = time.perf_counter()
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=temperature,
        max_tokens=max_tokens,
    )
    latency_ms = (time.perf_counter() - started) * 1000
    usage = response.usage
    return {
        "answer": response.choices[0].message.content or "",
        "input_tokens": getattr(usage, "prompt_tokens", None),
        "output_tokens": getattr(usage, "completion_tokens", None),
        "total_tokens": getattr(usage, "total_tokens", None),
        "latency_ms": round(latency_ms, 2),
        "finish_reason": response.choices[0].finish_reason,
        "provider_response_id": response.id,
    }


def run_benchmark(
    cases: list[dict[str, Any]],
    direct_client: OpenAI,
    proxy_client: OpenAI,
    *,
    model: str = DEFAULT_MODEL,
    delay_seconds: float = 0.5,
) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    for case in cases:
        for architecture, client in (
            ("direct_gemini", direct_client),
            ("agentcloak_gemini", proxy_client),
        ):
            base = {
                "test_id": case["test_id"],
                "category": case["category"],
                "architecture": architecture,
                "prompt": case["prompt"],
                "expected_entities": json.dumps(case.get("expected_entities", []), ensure_ascii=False),
            }
            try:
                result = request_once(client, model=model, prompt=case["prompt"])
                rows.append({**base, **result, "status": "success", "error": ""})
            except Exception as exc:  # retain failures for accurate reliability reporting
                rows.append({
                    **base,
                    "answer": "",
                    "input_tokens": None,
                    "output_tokens": None,
                    "total_tokens": None,
                    "latency_ms": None,
                    "finish_reason": None,
                    "provider_response_id": None,
                    "status": "error",
                    "error": f"{type(exc).__name__}: {exc}",
                })
            time.sleep(delay_seconds)
    return pd.DataFrame(rows)


def summarize_results(results: pd.DataFrame) -> pd.DataFrame:
    summary = (
        results.groupby(["architecture", "category"], dropna=False)
        .agg(
            requests=("test_id", "count"),
            successes=("status", lambda values: int((values == "success").sum())),
            errors=("status", lambda values: int((values != "success").sum())),
            mean_latency_ms=("latency_ms", "mean"),
            p50_latency_ms=("latency_ms", "median"),
            p95_latency_ms=("latency_ms", lambda values: values.dropna().quantile(0.95) if values.notna().any() else None),
            mean_input_tokens=("input_tokens", "mean"),
            mean_output_tokens=("output_tokens", "mean"),
        )
        .reset_index()
    )
    return summary


def save_results(results: pd.DataFrame, output_dir: str | Path = "results") -> tuple[Path, Path]:
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    csv_path = output / "benchmark_results.csv"
    summary_path = output / "benchmark_summary.csv"
    results.to_csv(csv_path, index=False)
    summarize_results(results).to_csv(summary_path, index=False)
    return csv_path, summary_path
