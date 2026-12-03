# AgentCloak Independent Benchmark

Small, reproducible Kaggle-first benchmark for evaluating AgentCloak Pre-Router with Google Gemini inference.

## Initial scope

- 60 synthetic customer-support prompts (20 general, 20 personal PII, 20 corporate/location).
- Architecture A: direct Google Gemini API.
- Architecture B: AgentCloak Pre-Router forwarding to Google Gemini.
- Same Gemini model and generation settings in both paths.
- CSV results, latency measurements, token usage, reliability, and a Markdown summary.

> This experiment measures PII protection behavior and proxy overhead. It does **not** establish the advertised 80% saving; cost reduction requires a separate provider/model and data-retention comparison.

## Kaggle setup

1. Deploy AgentCloak and configure its upstream `OPENAI_BASE_URL` as `https://generativelanguage.googleapis.com/v1beta/openai`. The default client route is `/to/v1/openai`.
2. Expose AgentCloak behind HTTPS.
3. Create a Kaggle Python notebook and enable Internet.
4. Add Kaggle Secrets:
   - `GOOGLE_API_KEY`: your Google AI Studio key.
   - `AGENTCLOAK_BASE_URL`: AgentCloak public HTTPS origin only, e.g. `https://prerouter.example.com` (do not append `/to/v1/openai`).
5. Import or copy `notebooks/agentcloak_benchmark.ipynb` into Kaggle.
6. Run the setup and both one-request smoke tests. Verify the proxy response restores the synthetic original values.
7. Inspect a controlled upstream request capture to prove the provider received placeholders rather than original synthetic PII. A restored answer alone is not proof of sanitization.
8. Set `RUN_FULL_BENCHMARK = True` and run the 120-call suite after smoke tests and usage review.

The notebook uses Google's OpenAI-compatible Gemini endpoint via the OpenAI Python SDK. The SDK is only a protocol client; inference is performed by Google Gemini. AgentCloak forwards the Google provider key unchanged.

## Files

- `notebooks/agentcloak_benchmark.ipynb`: self-contained Kaggle notebook.
- `dataset/pii_test_cases.json`: deterministic synthetic test cases and expected entities.
- `src/benchmark.py`: reusable runner and metric helpers.
- `AGENTCLOAK_DEPLOYMENT.md`: endpoint and upstream deployment instructions.
- `requirements.txt`: Python dependencies.
- `.env.example`: variable names only; never place real keys here.

## Safety and reproducibility

- All test data is synthetic. Do not use real customer, employee, medical, or financial records.
- Do not commit API keys, tokens, real PII, or unredacted HTTP traces.
- Kaggle Secrets should provide credentials at runtime.
- Run sequentially at first to avoid rate limits and simplify latency attribution.
- Capture failures and report them; do not silently discard failed cases.
- Check current Gemini model availability and pricing before the run.

## Local deployment status

On 3 Dec 2026, the configured Windows workstation had no Docker CLI, no AgentCloak deployment files were found in the benchmark workspace, and no AgentCloak or Google API environment variables were present. The benchmark endpoint and credentials therefore remain to be supplied through the deployed HTTPS service and Kaggle Secrets.
