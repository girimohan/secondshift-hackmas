# SecondShift
**Your first customer starts with proof, not another cold pitch.**

SecondShift is a personal, evidence-first agent for solo developers. Give it a public website; it checks a bounded set of relevant HTML pages, records observations with timestamps and source URLs, asks Gemini Flash-Lite through a Fly Sprites connector to prioritize one observation, then remembers the previous review and compares what changed. It never emails a prospect, invents financial impact or gives the model credentials.

## Hack-mas 2026 entry
Built December 28, 2026. A real, private Fly Sprites 2 instance ran the regression suite. The live agent reviewed five Barmo pages without inventing a problem, and found one missing description on the SecondShift public website. Gemini selected that observed improvement with 112 tokens. After a public deployment added the description, a fresh Sprite HTTP review verified that the observation was no longer present. The restricted judge API also passed a real Barmo review, denied an arbitrary address, isolated its history and rate-limited a repeated request. All 11 automated tests passed on the Sprite. Gemini 3.5 Flash-Lite selected the observed broken booking route via the connected Fly gateway (306 input and 6 output tokens). The fictional example was then repaired and rechecked: 5 previous observations were no longer present on successfully rechecked pages. This is a controlled demonstration, not a real customer's site.

**[Explore the captured Sprite demo](https://girimohan.github.io/secondshift-hackmas/).** Or open `docs/index.html` in a browser to explore actual captured real-site and controlled Sprite reports. No inference runs in the public replay; the AI result was generated on the Sprite. The agent's live private dashboard is available locally with the commands below.

## Workflow
1. Inspect: bounded static HTTP(S) fetches; public IPs only; no cross-host redirects, browser scripts, credentials or form submissions.
2. Prioritize: evidence is reduced to structured observations. A model selects a validated observation index or abstains.
3. Act: the developer reviews the recommended next step; no third-party changes are executed.
4. Recheck: SQLite persists observations across process restarts and Sprite sleep; only successfully rechecked pages count toward resolved observations. Open findings remain in memory across incomplete or blocked runs. The next review prioritizes prior open URLs within the same five-page budget, records first/last observation and confirmation count, and distinguishes pending verification from resolved findings.

## Run locally
Python 3.11+, no package dependencies.
```bash
python -m unittest -v
python agent.py demo
python agent.py demo-fixed
python agent.py review https://www.barmo.fi/
python agent.py history
python server.py
```
Open http://127.0.0.1:8782. The owner desk binds loopback and lets you start a bounded live review of a public URL. If the Gemini gateway is unavailable, the deterministic findings remain and the UI explicitly labels the fallback.

## Run on Fly Sprites
Create a private Sprite and upload these source files to a project directory. Connect Google Gemini through the Fly dashboard with a dedicated unbilled Free Tier Google AI Studio project, limiting the connector to the Sprite's name. Do not copy the provider key into the Sprite.

```bash
sprite-env connectors find gemini
python3 -m unittest -v
python3 agent.py demo
# Use the id from the JSON report.
python3 agent.py advise REPORT_ID --provider gemini
python3 agent.py demo-fixed
python3 agent.py review https://www.barmo.fi/
python3 agent.py history
```
The alternative `--provider openrouter` is implemented with `openrouter/free` and no paid fallback; it was not validated live. GitHub issue-list connector adapter is optional and not used in the competition demonstration.

## Safety and scope
Static HTML review is deliberately narrow; it is not a security, accessibility, legal, conversion, or comprehensive SEO audit. Findings are observations, not proof of revenue loss. The user must verify before outreach or edits. No secrets or real customer records are included in this repository. The public replay clearly distinguishes the actual timestamped public-site reviews from the fictional controlled repair example. Blocked/rate-limited or server-error pages remain unverified, not proof of a lead. No paid tools or automated external communications are used.

## Why Fly Sprites?
The agent stores its evidence locally and resumes after sleeping. The connector gateway keeps the Gemini credential outside the agent's computer. A small, bounded request replaces a heavyweight LLM crawler.

## Judge mode (optional)

The repository includes a separate restricted live demo: `python3 server.py --judge`. It accepts only the two explicitly allowed public demo websites, uses a separate database, allows one review per minute across all visitors and at most 20 lifetime attempts, and will not expose owner history or arbitrary URL input. Keep Fly URL authentication private until the owner explicitly approves public judge access and a hosting spend limit. The public captured replay remains available independently. The approved [live judging interface](https://secondshift-hackmas-caqhw.sprites.app/) is deployed with a $0.25 monthly Fly spend cap. The separate owner service uses Fly organization-admin authentication and supports arbitrary public HTTP(S) URL entry; it does not share the judge database. An unauthenticated owner API request redirects to sign-in. An actual owner browser review succeeded.

## January 1 verified upgrade

The competition improvement adds retained open findings across failed rechecks, first/last observation and seen count, revisit prioritization and a clearer actual repair walkthrough. All 15 regression tests passed locally and twice on the Fly Sprite before and after deployment. The public judge service was restarted, preserved its existing history and two-site allowlist, and returned a fresh five-page Barmo review with memory data and no observed issues. The earlier captured Gemini and repair results remain unchanged. The public demo keeps the existing $0.25 monthly Fly spend cap.
