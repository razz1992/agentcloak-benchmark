# Agent instructions

- Never request, print, commit, or hardcode API keys.
- Use Kaggle Secrets named GOOGLE_API_KEY and AGENTCLOAK_BASE_URL.
- Use synthetic test values only.
- Keep the direct and AgentCloak inference model, prompt, temperature, and output limit identical.
- Record errors rather than silently dropping tests.
- Do not claim PII protection based only on a restored response; validate the upstream request payload independently.
- Verify the exact AgentCloak endpoint and forwarding requirements against the installed release documentation before executing.
- Do not execute paid API tests without the user approving the expected spend.
