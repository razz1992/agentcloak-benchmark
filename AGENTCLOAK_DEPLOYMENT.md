# AgentCloak deployment configuration for Gemini

## Required upstream configuration

AgentCloak Pre-Router's default OpenAI-compatible route is `POST /to/v1/openai/chat/completions`. For Gemini, configure the AgentCloak server's upstream environment variable as:

```text
OPENAI_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai
```

Keep the AgentCloak route path `/to/v1/openai`. The server forwards the caller's provider API key unchanged, so the client supplies the Google AI Studio API key as its bearer key. Do not put that key in this file, the repository, or notebook source.

## Client configuration

In Kaggle Secrets, set:

- `GOOGLE_API_KEY`: Google AI Studio API key.
- `AGENTCLOAK_BASE_URL`: public HTTPS origin only, for example `https://prerouter.example.com` (no trailing slash and no route suffix).

The notebook constructs the proxy API base URL as:

```text
{AGENTCLOAK_BASE_URL}/to/v1/openai
```

## Deployment checks

1. Deploy AgentCloak Pre-Router using the official image and a persistent `AGENTCLOAK_CONVERSATION_SECRET`.
2. Set `OPENAI_BASE_URL` to the Gemini OpenAI-compatible endpoint above.
3. Expose the service through HTTPS; do not send Google credentials over plain HTTP.
4. Confirm `GET {AGENTCLOAK_BASE_URL}/` reports healthy.
5. Confirm `GET {AGENTCLOAK_BASE_URL}/to/v1/openai/models` is forwarded and returns a provider response.
6. Run the notebook's direct and proxied one-request smoke tests. Confirm the returned answer restores the synthetic original values.
7. For proof that the provider receives only placeholders, inspect a controlled upstream request capture or use a controlled mock upstream. A restored answer alone does not prove sanitization.
8. Only then set `RUN_FULL_BENCHMARK = True` and execute the 120-call suite.

## Local environment finding (3 Dec 2026)

The Windows workstation checked for this benchmark did not have Docker available, no AgentCloak deployment files or relevant environment variables were found in the benchmark workspace, and no AgentCloak endpoint was configured. Therefore this repository does not currently contain enough deployment information to run the proxy path locally. Supply the deployed HTTPS origin in Kaggle Secrets after deploying the service.

## Official documentation

https://docs.incountry.com/agentcloak/agentcloak-pre-router/
