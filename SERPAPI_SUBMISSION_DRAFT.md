# Opportunity Sentinel — SerpApi Submission Draft

## Project name

Opportunity Sentinel

## One-line pitch

An evidence-first AI agent that discovers live grants, bounties, and
hackathons, removes duplicates, and turns trustworthy source links into a
ranked action queue.

## Inspiration

Funding opportunities are fragmented across sponsor pages, repositories,
news, job boards, and event platforms. Static lists decay quickly, while a
generic chatbot can confidently repeat an expired deadline or unofficial
reward claim. Opportunity Sentinel gives an agent structured live search data
and preserves exactly what source supported each candidate.

## What it does

- Searches Google Search, Google News, or Google Jobs through SerpApi.
- Normalizes URLs and removes tracking parameters and duplicate candidates.
- Retains title, canonical source URL, snippet, rank, query, engine, and
  retrieval timestamp for every candidate.
- Makes no automatic eligibility or reward claim; source evidence remains
  explicitly unverified until a human checks official terms.
- Converts verified opportunities into a durable action queue ranked by
  urgency, reward, confidence, and deadline.
- Stores progress, blockers, submissions, and review outcomes as an immutable
  timeline.
- Supports approval-gated deterministic evidence checks before results are
  written back to memory.

## Where SerpApi does the real work

SerpApi supplies the structured, real-time web evidence that makes discovery
current and auditable. Without a successful SerpApi response, Opportunity
Sentinel returns no live candidates and fails closed rather than substituting
stale fixtures or invented results.

## How it was built

The app uses FastAPI, Pydantic, HTTPX, and a CockroachDB-compatible repository.
The SerpApi adapter supports three search surfaces, strips common tracking
parameters, deduplicates canonical URLs deterministically, and sanitizes
provider failures. The web dashboard exposes live discovery, source links,
retrieval provenance, and the boundary between search evidence and verified
opportunity facts.

The API key is server-side only. A dedicated real-call evidence script records
candidate counts, normalized source domains, query/engine metadata, and a
timestamp without persisting the key or raw provider response.

## Challenges

- Distinguishing discovery evidence from verified eligibility and reward facts.
- Producing stable deduplication across tracking URLs and multiple result
  sections.
- Preserving useful provenance without retaining unnecessary raw responses.
- Failing closed when the provider is unavailable or not configured.

## Accomplishments

- Google Search, News, and Jobs support with one typed contract.
- Deterministic canonicalization and cross-section deduplication.
- A live dashboard that renders linked, timestamped source candidates.
- Privacy-safe real-call receipt tooling.
- 26 passing tests covering normalization, provider errors, API behavior,
  configuration failure, dashboard boundaries, and the durable action loop.

## What we learned

Real-time access makes an agent more useful only when the product also shows
where each fact came from and refuses to turn a search snippet into a payment
or eligibility claim. Search quality and evidence boundaries must ship
together.

## What's next

- Add official-domain and terms-page verification workflows.
- Detect deadline and reward conflicts across multiple sources.
- Add source-change monitoring and human-reviewed opportunity updates.
- Measure time saved and opportunity recall with external users.

## Submission links

- Repository: `https://github.com/ILoveBuns/opportunity-memory-agent`
- Live demo, dedicated branch, video, and real-call receipt: insert only after
  phone verification, key issuance, live evidence generation, and publication.
