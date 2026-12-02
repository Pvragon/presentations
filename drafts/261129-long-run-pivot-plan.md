---
template: plan
version: 0.1.0
summary: "Plan only, rebuild PAUSED until the workspace changes (context-loading build, knowledge-layer v0.5) are implemented. The long-run pivot Jaime decided on 2026-11-29: keep lr5's verification spine, drop the node tree, run long goals as one Opus architect stretched over time through chained single-builder runs, and keep the 11/24 harness-fault route (report, fast fix with fastcheck and replays, hot-patch, resume). Module-by-module keep, drop and rebuild; build order after the gate; how it is proven; three open decisions."
created: 2026-11-29
last_updated: 2026-12-01
maintainer: rowan-anicca
status: draft
---

# The long-run pivot: one architect, the same checks

**As built (2026-12-01).** The context assembler this plan mentions was built on 2026-11-30 and retired on 2026-12-01, with the start hooks it relied on. No hook now loads context. Identity, rules, domain catalogs and each domain's key lessons load through `CLAUDE.md` files and imports, and subagents are briefed by the `brief-subagent` skill. Where the plan has `briefs` call the assembler, how long-run workers get their context is open until the rebuild; the briefing skill is the route that exists today. Current design: https://prez.prgn.ai/drafts/261128-context-loading-design.

**This is a plan only. The rebuild is paused until the workspace changes are implemented** (Jaime, 2026-11-29 about
1:30 AM PT: "The long run rebuild is paused till we implement the workspace changes."). Those changes are the
context-loading build and the knowledge-layer plan v0.5; their exact scope is to confirm with Jaime. No build step
below starts before that gate.

## We pivot to one architect and keep lr5's checks

On 2026-11-29 Jaime decided to pivot: "We are going to pivot, but generally speaking, my guidance from before about
how the runs needed to handle harness faults was correct." The pivot keeps the verification checks of lr5, the long-run harness in use today (frozen tests,
held-out cells, the independent checker and release walk, the guard and sandbox, launch, the meter, the usage hold
and STOP) and removes the node tree. A long goal becomes one architect stretched
over time: a chain of single-builder runs, with subagents as the architect's tools. When the
harness itself breaks, the run reports the fault to the build session, the fix comes back fast, and the live run is
hot-patched and resumes, which overrules Ponytail's advice never to hot-patch a live run.

All 24 rows of lr5's fault ledger are scheduling faults (charges, re-asks, hold ends, view lag). Card-value ran
four times for about 69M weighted tokens with no release. Opus carried about 95% of pilot tokens, including 282
decider sessions on escalations.

## lr5 keeps its checks, drops the node tree, rebuilds the loop

lr5 is 29,467 lines of Python. The modules the pivot drops hold 7,259 of them; `daemon.py` alone is 9,506, and most of
it routes the tree. The rebuild has no line or token budget (Jaime, 2026-11-24 and 26).

### Kept modules

| Module | Why it stays |
|---|---|
| `checker`, `heldout`, `freeze` | Frozen tests and held-out cells, run by a session that never saw the build |
| `workspace/artifact_check` | Checks what the data in a result means |
| `guard`, `guard_entry` | Builders write only inside their worktree; fails closed |
| `launch`, `slots`, `scratch`, `prodcmd`, `clocks` | Starting sessions safely, one clock, one way to run a product command |
| `meter` | Measured tokens per session, the basis of every cost claim |
| `codemap` | Builders get a map of the code with line ranges |
| `hooks`, `session_hooks`, `worker_watchdog` | Tracing, and the context signal the architect weighs |
| `control/*` | The flat-arm comparison rig the proof below needs |
| `globs` | Checks that parallel subagents' work really is independent |
| `archtests` | Proves no caller reaches a deleted module |

### Dropped modules

These move to `archive/` with a README, so no second runnable copy exists (Op #15):

- **Routing judgment:** `governor`, `waitfor`, `reopen`, `recut_plan`, `requests`, `needs`.
- **Node lifecycle:** `nodes`, `split`, `trsc`, `contract`, `shape`.
- **Parallel landing:** `train` and `verify`, replaced by serial landing, one builder at a time.
- **Intake bureaucracy:** `ontology`, `packaudit`, `packs`, `import_cells`, `gaps`. The architect runs find-skill
  itself where `gaps` did it in code.
- **Gates:** `gates` shrinks to the two hard stops, the plan-usage hold and owner STOP. Its 25 or so hold kinds go.

### Rebuilt modules

| Module | Becomes |
|---|---|
| `daemon` | A small resumable queue: launch, collect, the two hard stops, the progress signal, fault reports |
| `ceo` | `architect`: the seat that reads Jaime's typed turns and runs the loop below |
| `briefs` | Calls the context-loading assembler for memory, domains and identity; keeps the code-map and run-state slots |
| `intake`, `audit` | `milestone`: freezes one milestone's tests and held-out cells, written by a separate session |
| `cli` | `start`, `status`, `stop`, `hotpatch <commit>`; the 20M default cap is removed |
| `board` | The same progress page, fed by milestones instead of nodes |
| `workspace/scaffold`, `check`, `build_universal_rules` | Retired in favour of `new-project` and the generated core, as the foundation plan says |

The total-spend cap is replaced by a progress signal: spend with no change of state (the same question on the same
facts, a loop, a re-ask) is shown to the architect and stops the loop that causes it. The usage hold and STOP stay
the only hard limits.

## One Opus architect decides every step; a checker certifies

The architect is Rowan working in the plan and decide functions of the context-loading design, with identity sliced
to those functions. It runs on Opus. Code owns state, launches, the two hard stops, the frozen checks and where
lessons are written.

<!-- diagram: architect-loop -->
```mermaid
flowchart TD
  %%{init: {"flowchart": {"nodeSpacing": 22, "rankSpacing": 30}}}%%
  S[State, digest<br/>and project<br/>memory] --> P[Architect picks<br/>the next step]
  P --> B[Briefs a builder<br/>or does it]
  B --> R[Reads the<br/>real result]
  R --> C[Checker runs<br/>frozen tests]
  C --> L[Lessons to<br/>project memory]
  L --> M{Milestone<br/>done?}
  M -->|no| P
  M -->|yes| W[Release walk<br/>then freeze next]
  W --> S
```

- **Each step.** The architect chooses the smallest step that moves the goal or buys information. It briefs a builder
  (Sonnet for mechanical work, Opus for judgment-heavy builds) or does the step itself. It reads the real result itself and checks it against outside evidence: a known answer or a real example.
- **The checker certifies.** It runs the milestone's frozen tests and held-out cells in a clean
  context.
- **Rolling freeze.** At each milestone a separate session writes and freezes that milestone's tests and held-out
  cells. The release walk judges the milestone. Done moves forward one milestone at a time.
- **Every step writes lessons.** It writes current-state, decisions and lessons to the project's memory,
  through `ws`, the knowledge layer's write command. The next architect session starts from
  them.
- **Chained runs.** Each run is one architect session with one builder at a time. When the session's stale context
  costs more per turn than a fresh start, it writes state at a natural boundary and the next session continues the
  chain from the digest of what changed. The meter shows whether that point sits near 200k or 400k.
- **Subagents do the heavy reads** and return conclusions. Fan-out happens only for independent
  work, checked by `globs`.
- **Jev for closed questions.** Exit classification, "harness fault or product failure?" and similar questions with a
  fixed answer set go to a decision model calibrated on held-out labels, falling back to the architect when unsure.
 
- **Escalation on verifier flags only.** The architect re-plans when the checker, the release walk or the progress
  signal flags a problem. It never blocks on Jaime: a question only he can answer goes to the
  everpresent pane's queue while the run continues where it can.

## A harness fault goes to the build session and the run resumes

The architect reports harness faults to the build session, the route Jaime set on 11/24 and
reaffirmed on 11/29 ("ceo's shouldn't fix lr5. we've fallen into that trap before").

<!-- diagram: fault-route -->
```mermaid
flowchart TD
  %%{init: {"flowchart": {"nodeSpacing": 22, "rankSpacing": 30}}}%%
  F[Run hits a<br/>harness fault] --> RP[Architect sends<br/>evidence and<br/>acceptance test]
  RP --> Q[Build session<br/>batches all<br/>queued faults]
  Q --> X[Fix the class,<br/>not the instance]
  X --> T[Fastcheck plus<br/>replays of every<br/>recorded run]
  T --> SHA[Push, send<br/>the commit]
  SHA --> HP[Architect<br/>hot-patches]
  HP --> RES[Run resumes]
  RES -.->|same class<br/>again| D[Design-level<br/>pass]
```

1. **Report.** The architect sends the build session the evidence, the wanted behaviour and an acceptance test, on its
   own and at once. It keeps working on anything the fault does not block.
2. **Batch and fix fast.** The build session takes every queued fault together, groups them by root cause and fixes
   each class in one pass, in parallel where the classes are independent.
3. **Prove.** `fastcheck --changed` plus replays of every recorded live run. The rebuilt harness adds the decision
   replay set to the replays.
4. **Hot-patch and resume.** `lr hotpatch <commit>` does lr5's seven manual steps as one command: stop, back up the frozen
   harness, re-freeze all of it from the tested commit, check for drift, restart, record the patch beside the frozen
   tree.
5. **A fault class seen twice is a failed fix** and triggers a design-level pass on the harness.

Each fix is measured in minutes and tokens from report to tested fix, and each fix agent works within the token defaults: a
stated context budget, a code map instead of whole files, Sonnet for merges and test runs.

## The gate: the workspace changes

**The rebuild waits for the workspace changes. The project foundation's two-week acceptance window is no part of the gate.** The
window, which runs to about 12/11, watches whether nightly audits show captures in every active project. The pivot depends on pieces the foundation already built: the shared core in every
project, project memory, `new-project` and the audit.

The gate is the workspace changes Jaime named on 11/29:

- **The context-loading build** (design v0.3.2 when written; built as v1.0.2 without the assembler): the probes, the assembler, the function vocabulary and domain
  folders, the memory writers and the wiring into every caller, including long-run's `briefs.py`. The architect,
  builders and checker are instances whose context comes from the assembler, so long-run cannot be built on lr5's own
  context slots.
- **The knowledge-layer plan v0.5:** memory in Postgres behind `ws`, definitions as files in git, the assembler
  reading the database.
- **Exact scope: to confirm with Jaime.** Proposed: all seven context-loading steps and knowledge-layer
  phases 1 to 5 (through the cutover to `ws`), leaving phases 6 and 7 (term capture, the install template) outside the
  gate. Phase 5's own gate includes two weeks with no lost write, so this choice decides when the rebuild can start.

<!-- diagram: build-order -->
```mermaid
flowchart TD
  %%{init: {"flowchart": {"nodeSpacing": 22, "rankSpacing": 30}}}%%
  CL[Context-loading<br/>build] --> G{Gate: workspace<br/>changes in}
  KL[Knowledge layer<br/>v0.5 phases] --> G
  G --> E[1. Decision<br/>replay set]
  E --> FS[2. Function skills:<br/>plan, decide,<br/>build, review]
  FS --> CUT[3. Cut lr5<br/>to its checks]
  CUT --> RB[4. Rebuild<br/>loop and<br/>fault route]
  RB --> SM[5. Small goal<br/>at flat speed]
  SM --> BIG[6. One real<br/>multi-day goal]
```

| Step | Builds | Gate |
|---|---|---|
| 1 | Decision replay set from Jaime's recorded calls, written by a session that will not build the architect | Each point has its state snapshot and Jaime's call, held out from the builders |
| 2 | Function skills for plan, decide, build and review, long-run being their first consumer | Replay round one on a plain Opus session with the skills and the assembled context, before any harness code |
| 3 | Archive the dropped modules; trim `gates`; serial landing | `fastcheck --all` green on kept tests; `archtests` shows no caller into deleted code |
| 4 | Queue, architect seat, `milestone`, progress signal, fault report, `hotpatch`; `briefs` on the assembler | Fault classes held out of the design and injected with fake workers at zero model tokens; a hot-patch round trip resumes with no lost state |
| 5 | One small goal through the `control/` rig against a flat session | Ties flat on time and tokens, with the same held-out correctness |
| 6 | One real multi-day goal | Every milestone passes its release walk; the six dimensions score at least four 5s and nothing below 4 |

After the gate, the architect writes lessons through `ws` and gets memory only from the assembler, so long-run never
reads or writes memory files directly.

## Replay against Jaime's calls

1. **Decision replay.** Stop at each point where Jaime made a call by hand (the Waystar netting, the Mahjong redirect,
   the card-reading pivot, card-value's recorded rulings, the feedback rulings), give the architect the same state,
   and score its call against his.
2. **A small goal at flat-session speed.** Small goals need no delegation, so the architect does them directly and
   must tie a plain session.
3. **One real multi-day goal**, scored per milestone on held-out correctness, agreement with Jaime's calls, reversal
   rate, cost to the first correct result, fault turnaround and whether any fault class repeats.

| Dimension | Why the pivot should help | Proven by |
|---|---|---|
| Efficacy | The checks that refused bad work stay; the architect reads real results | Held-out correctness, release walks |
| Generalism | No intake shape is frozen; milestones discover the goal | Replays across billing, games, card data and harness work |
| Endurance | Chained sessions restart from project memory and a digest | The multi-day goal |
| Context management | The assembler slices context; subagents return conclusions | Assembly records, context per session |
| Token efficiency | The 282 decider sessions and fault loops disappear | The meter, against card-value's 69M |
| Speed | Small goals skip delegation; faults turn around in one batch | Step 5, report-to-fix times |

## Open decisions for Jaime

1. **How closely must replay match your calls?** Proposed: the architect agrees with you at 80% or more of the
   decision points, and every disagreement is one you would accept as reasonable. A miss you would reverse sends the
   function skills back before any harness code is built.
2. **Which goal is the first real one?** Proposed: restart the card-value close-out. It has four runs of evidence,
   recorded rulings and a release walk that already knows the bar.
3. **Does the rebuild replace lr5 in place or ship beside it?** Proposed: build it as long-run v0.6 in the same skill,
   keep lr5's one-builder profile runnable until step 6 passes, then archive lr5.

## The memory designs conflict on the index and tag checks

Long-run writes lessons only through `ws` and reads memory only through the assembler, so neither conflict blocks
the pivot. The context-loading design and the foundation plan need updating to match the knowledge-layer plan.

- **Where the project memory index comes from.** The context-loading design has each project's `CLAUDE.md` import
  `memory/MEMORY.md`, with a worktree reading its own branch's copy. The knowledge-layer plan replaces that import with
  the assembler from its phase 2, and refuses any merge that changes a project's `memory/` folder. The foundation
  plan's acceptance test ("a lesson carried through a worktree merge") contradicts the same rule.
- **Where memory tags are checked.** The context-loading design checks `functions:` and `domains:` in the
  `allow_memory_writes` hook when a memory file is written. The knowledge-layer plan makes `ws` the only writer and
  refuses direct writes to record files from its cutover. Both hold until the cutover, so the hook check has a short
  life; the knowledge plan's phase 2 already probes which hook wins.

## Terms and sources

### Terms

- **lr5:** long-run v0.5, the harness in use today.
- **Node tree:** lr5's way of splitting a goal into nodes that wait on each other, with a daemon that routes them.
- **Architect:** the one Opus session that owns a long goal and makes every call in it.
- **Builder:** a session the architect briefs to do one step.
- **Checker:** a separate session that runs the frozen tests on a builder's result. It never sees the builder's
  reasoning.
- **Held-out cells:** tests kept from the builder, run only by the checker.
- **Release walk:** an independent walk through the finished milestone as a user would use it.
- **Milestone:** a stretch of the goal with its own frozen tests; the goal is a chain of them.
- **Build session:** the session that maintains the harness itself.
- **Hot-patch:** replacing the harness under a live run with a tested fix, then resuming it.
- **Jev:** a small decision model for closed questions (fixed answer set, asked many times).
- **Fastcheck:** lr5's parallel test runner (`tests/fastcheck.py`), with replays of recorded runs.

### Sources

- The round-three assessments: `my-lib/runtime/.tmp/261126-lr5-assessment-rowan-r3.md` and
  `261126-ponytail-lr5-round3.md`.
- The orchestration rules: `skills/long-run/references/research/261126-orchestration-design-rules.md`.
- The context-loading design (v0.3.2 when written, now v1.0.2), the knowledge-layer plan v0.5 and the project foundation plan v0.4, all in
  `my-lib/runtime/deliverables/`.
- The lr5 module index, `skills/long-run/scripts/lr5/index.md`; line counts are as of 2026-11-29.
