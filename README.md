# dragnet

[![skills.sh](https://skills.sh/b/dnncha/dragnet)](https://skills.sh/dnncha/dragnet/dragnet)

An agent skill that builds a project's feedback net, so coding agents catch their own mistakes fast.

An agent improves only as fast as its signals tell it it's wrong. Strict types, lint rules, assertions, tests, fuzzers, sanitizers and production alerts are all feedback. dragnet picks the right ones for a project, puts each at the earliest tier that can see the bug, and makes every failure precise enough to fix in one step.

**North star: the fastest honest feedback on every change.**

## What it does

Dragnet starts with recent changes, recurring defects and the journeys people rely on. It fixes confirmed bugs and their siblings, then compares guards by reach, fidelity, speed and reliability. A guard earns credit by detecting the original fault and a different example, passing the fix and a valid control, and running in the regular gate.

[Proof instructions](skills/dragnet/references/escapes.md) explain the executable checks. [NET.md](skills/dragnet/references/net-template.md) tracks observable outcomes, repeat investigations and proof receipts. Older logs stay readable. Prose and historical rung numbers cannot establish verification. The JSON report now exposes receipt counts, unverified rows, repeat candidates and format errors instead of rung scores.

Run `bash scripts/gate.sh` for the regression suite. Run `python3 tools/benchmark.py` on demand for the [historical challenge](skills/dragnet/references/benchmark.md).

## Install

Any agent that reads skills (Claude Code, Codex, Cursor, Gemini CLI, OpenCode and others), listed on [skills.sh](https://skills.sh/dnncha/dragnet/dragnet):

```sh
npx skills add dnncha/dragnet
```

Claude Code plugin:

```text
/plugin marketplace add dnncha/dragnet
/plugin install dragnet@dragnet
```

By hand:

```sh
git clone https://github.com/dnncha/dragnet ~/dragnet
ln -s ~/dragnet/skills/dragnet ~/.claude/skills/dragnet
```

## Use

`/dragnet` with nothing after it runs deep mode: it investigates the highest-risk areas first, fixes confirmed defects, verifies the guards and ships a focused wave. With a bug, a slow suite or a question after it, it does just that job. Agents also invoke it on their own mid-task when a bug surfaces later than it should have.

```text
/dragnet
/dragnet a user hit a crash when importing an empty CSV
/dragnet our test suite takes 12 minutes, make the loop tight
/dragnet what do our tests actually cover?
```

Read the [field guide](skills/dragnet/SKILL.md) for the procedure and links to the reference material.

## Layout

```text
skills/dragnet/SKILL.md                 the procedure
skills/dragnet/scripts/recon.sh         incremental repo scan
skills/dragnet/scripts/prove.py         record five proof runs
skills/dragnet/scripts/netcheck.py      validate logs and receipts
skills/dragnet/scripts/bombadil-campaign.mjs  Bombadil fuzz, shrink and coverage runner
skills/dragnet/references/catalog.md    50 techniques (generated)
skills/dragnet/references/catch-map.md  bug class → signals (generated)
skills/dragnet/references/escapes.md    escape analysis
skills/dragnet/references/loop.md       faster, honest, precise signals
skills/dragnet/references/net-template.md
skills/dragnet/references/ui-properties.md  UI property exploration with Bombadil
data/catalog.json                       source data
tools/build.py                          regenerates the generated references
```

Edit `data/catalog.json`, then run `python3 tools/build.py`.

Made by [Notchbird](https://notchbird.com), a Mac notch app for Claude Code and Codex. MIT licensed.
