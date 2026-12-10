# How this repository was made

1. The World Law Sources register (https://claude.ai/artifact/DdS9F6yqpPZtV2i7FGQhYZ, private to Lexifina) was compiled on 28 October 2026 by an AI model, with the same model. Links were checked with curl.
2. The register rows were exported to `scripts/world-law/register.json` (sha256 `d9227a6c3bb0ede0311f050e70af718ec0dfbec2248ea97e85efa8bb995caab1`).
3. `python scripts/world-law/build_countries.py <out> --push` (script blob `05900382ae230db5d92569e1581ac13a5e7d8ce6`) wrote README.md, SOURCES.md, jurisdiction.json and this file for every country, committed them as one commit dated 2026-10-28T12:00:00+00:00 by Lexifina <world-law@lexifina.com>, and pushed each to a private repository under the lexifina organisation.

Rebuilding from the same register gives the same commit hashes.

The code that builds this repository was written with AI tools. No model output is used as legal text.

When the first law history is built for this country, that build replaces this placeholder history entirely (a fresh history, force-pushed) and records its own steps here. It never appends to the placeholder commit.
