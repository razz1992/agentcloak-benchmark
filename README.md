# AgentCloak Independent Benchmark

Small, reproducible Kaggle-first benchmark for evaluating AgentCloak Pre-Router with Google Gemini inference.

## Initial scope

- 60 synthetic customer-support prompts (20 general, 20 personal PII, 20 corporate/location).
- Architecture A: direct Google Gemini API.
- Architecture B: AgentCloak Pre-Router forwarding to Google Gemini.
- Same Gemini model and generation settings in both paths.
- CSV results, privacy checks, latency measurements, and a Markdown summary.

> This initial experiment measures PII protection, restoration behavior, latency overhead, token use, and inference cost. It does **not** establish the advertised 80% saving. Cost reduction requires a separate provider/model and data-retention comparison.

## Files

- `notebooks/agentcloak_benchmark.ipynb`: self-contained Kaggle notebook (copy/import into Kaggle).
- `dataset/pii_test_cases.json`: deterministic synthetic test cases and expected entities.
- `src/benchmark.py`: reusable runner and metric helpers.
- `requirements.txt`: Python dependencies.
- `.env.example`: names of Kaggle Secrets; never put real keys here.

## Kaggle setup

1. Create a Kaggle Python notebook and enable Internet.
2. Add Kaggle Secrets:
   - `GOOGLE_API_KEY`: your Google AI Studio key.
   - `AGENTCLOAK_BASE_URL`: HTTPS base URL for your AgentCloak OpenAI-compatible proxy endpoint.
3. Import or copy `notebooks/agentcloak_benchmark.ipynb` into Kaggle.
4. Run the notebook cells from top to bottom.

The notebook uses Google's OpenAI-compatible Gemini endpoint via the OpenAI Python SDK. The SDK is only a protocol client; inference is performed by Google Gemini.

## Important integration check

Before running the full dataset, confirm the exact AgentCloak endpoint path and upstream configuration against the version-specific InCountry documentation. The proxy path and upstream authentication forwarding may depend on the installed release. Do not assume that a generic `/v1/openai` path is correct.

For the AgentCloak path, use the same Google model identifier as the direct path. Verify with a controlled test that the upstream receives only synthetic placeholders, never the original test PII. A restored response by itself does not prove that the outbound request was sanitized.

## Safety and reproducibility

- All test data is synthetic. Do not use real customer, employee, medical, or financial records.
- Do not commit API keys, tokens, real PII, or unredacted HTTP traces.
- Kaggle Secrets should provide credentials at runtime.
- Run sequentially at first to avoid rate limits and simplify latency attribution.
- Capture failures and report them; do not silently discard failed cases.
- Check current Gemini model availability and pricing before the run.
