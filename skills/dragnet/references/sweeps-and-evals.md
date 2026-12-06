# Cross-repo sweep and eval recipes

These four patterns delivered the highest return across real dragnet runs. Reuse them directly instead of inventing one-off checks per repo.

## 1. Mobile & Design-System Sweep (Rung 4)

Turn `DESIGN.md` and mobile layout rules into one Playwright sweep that visits every key route at phone and desktop viewports and fails with grep-friendly locators.

What to assert on every route:
- **No horizontal overflow:** `document.documentElement.scrollWidth <= window.innerWidth + 1`.
- **Tap-target minimums:** every visible `a`, `button`, `input`, `select` meets the minimum hit area (typically `>= 44×44px` on phone, or documented inline exception).
- **Legible body text:** computed `fontSize >= 14px` (or your `DESIGN.md` floor) on primary copy and form inputs (prevents iOS auto-zoom on `< 16px` inputs).
- **No clipped or overlapped controls:** focused/primary controls are not covered by sticky bars or fixed footers.
- **One primary CTA per viewport:** flag duplicate filled primary buttons when your design system forbids them.

Reporting rule: print `route`, `viewport`, `rule`, `locator` (`href`, `id`, `data-testid`, or nearest labelled text), and `actual vs expected` so an agent fixes every finding in one pass without searching.

## 2. Written-Rules-to-Enforcement Inventory & Intent Linter (Rung 3–4)

Written product rules in `DESIGN.md`, `PRODUCT.md`, or `AGENTS.md` rot unless wired to code.

1. Create a short inventory (`docs/verification/rules-coverage.md`) listing each written rule and its status: `enforced` (with file path), `partial`, or `none`.
2. Turn code-level rules into a fast (<1s) AST or regex linter run in `inner` and `gate`:
   - **Actionable errors:** every user-facing error/failure string includes what happened and a concrete next step (no bare `"Something went wrong"`).
   - **Consent & destructive actions:** consent checkboxes are never pre-ticked; every destructive `DELETE`/mutation route is enumerated from the router/file tree and requires an explicit, non-negated confirmation naming the subject or amount.
   - **Route auth / boundary guards:** enumerate every mutating API route from the filesystem/router and fail if a new route is neither auth-guarded nor in a tiny, reviewed public-route allowlist.
   - **Transactional email & SEO identity:** every outgoing email includes brand + support contact; non-production environments enforce `noindex` and refuse live payment keys.

Prove each rule by planting one violation in a scratch edit and watching the linter name the file and line.

## 3. Live-Journey Drift Guard (Rung 4)

Production synthetic checks (`verify --live`) silently drift when UI labels, buttons, or flows change — turning a real prod monitor into permanent red noise.

- Extract the live-safe journey steps (public funnel, sample checkout/calculator, core read flows) into a shared spec.
- Run that exact journey script **against the local build inside the merge gate** (typically 10–20s).
- Any copy or selector change that would break the live monitor now fails the PR before merge instead of paging at 03:00.

## 4. Tamper-Evident Scored UX & Commercial Evals (`BENCH_SCORE`)

Binary pass/fail gates prevent regressions but cannot hill-climb quality, accuracy, or conversion. Add a scored eval alongside your binary net when a surface has a measurable quality axis (price accuracy MAE, search relevance, latency, UX friction score, funnel clarity).

Emit one final JSON line from the eval script:

```text
BENCH_SCORE {"score": 92.5, "direction": "higher", "unit": "pts", "tolerance": 0.5, "identity": "sha256:...", "unmeasured": 0, "metrics": {"clarity": 95, "latency_ms": 180}}
```

Rules that keep scored evals honest:
- **`identity` hash:** hash the fixture set + rubric/scoring code. If someone edits fixtures to game the score, the scheduler marks the comparison `incomparable` (`baseline-shift`) instead of `improved`.
- **Fail on `unmeasured > 0`:** never let skipped or missing criteria silently pass as green.
- **Split offline vs live:** run deterministic offline evals in `net-schedule.json` (or PR gates), and keep live commercial truth (Stripe, DB ledger, App Store Connect, Search Console) in a separate weekly scorecard so offline proxies never diverge from real outcomes.
