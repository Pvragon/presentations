---
template: plan
version: 0.4.0
summary: "Plan to put every project folder and every subagent on the full ai-workspace core: a shared core in team-lib with a personal layer on top, inherited by symlink for personal projects and kept in-repo for team repos; project context = core + PROJECT-T3-LENS.md, with project memory underneath and two paths for lessons; worktrees carry memory through git; one debrief skill; a new-project skill with an adopt mode, and one nightly audit (audit-infra) over ai-workspace and every project that checks structure, flow and principles, proves itself on a canary, and repairs what is deterministic. Decisions from 2026-11-26 included."
created: 2026-11-26
last_updated: 2026-11-26
maintainer: rowan-anicca
status: draft
---

# Every project runs on the workspace core

**As built (2026-12-01).** This is the plan as written on 2026-11-26; the figures below are historical. Every project now loads the shared core (v3.2.6) plus its own lens: personal projects through `projects/CLAUDE.md`, team repos through an in-repo copy, with no lens hook. The "Use" measure below reads the lesson access fields, which no longer sit in lesson files: they live in the access table `agents/rowan-anicca/runtime/state/memory-access.json`, filled nightly from the session transcripts. Current design: https://prez.prgn.ai/drafts/261128-context-loading-design.

## Most project work runs without the full core today

**Only 4 of 31 project folders load the full operating core.** Deckwright, the two Mahjong repos and ridecare-main
carry a generated core (version 2.20.1, current). Three long-run projects carry lr5's shorter 11k-character extract.
Seven have hand-written instructions without the core, and 17 have nothing, so their sessions and subagents get
only the workspace root rules and whatever the global `~/.claude/CLAUDE.md` brings. These counts leave out archive
and worktree folders; counting those, 25 of 42 folders have no instructions.

The gaps show up in the work. The long-run assessment of 2026-11-25 and 26 traced the recurring failures (efforts
that lose track of their goal and of what they already did, self-made checks that certify wrong answers, drift into
complicated solutions) partly to missing coherence rules. lr5's extract drops exactly those: context efficiency,
session economics, "does it need to exist", holistic fixing, and model routing.

## The core-plus-project-lens design was right and only partly rolled out

The design from July holds: a project's context is the core plus its project lens. `build_operating_core.py`
generates the layer-universal half of `my-lib/AGENTS.md`, and `PROJECT-T3-LENS.md` holds the project's own rules,
a lens whose trigger is the project itself, so it loads whole in every session inside the project. What was missed
are the scenarios around it:

- **Coverage.** Nothing gives a new project the core, and nothing retrofitted the existing ones.
- **A second implementation.** lr5 built its own extract with a different map instead of calling the generator.
- **The fallback link is broken.** `projects/CLAUDE.md` points at a team-lib path renamed in July, and `projects/`
  is not a git repo, so nothing noticed.
- **Lessons leave the project.** The core sends every agent's memory writes to Rowan's folder; the three long-run
  pilot projects hold 0 memory files after four runs.
- **Personal rules ride along.** The core is cut from Jaime's personal `AGENTS.md`, and the global `CLAUDE.md`
  imports Rowan's identity, so identity, chat voice and Jaime's own git table reach every project and every
  subagent, and would reach teammates through team-lib.
- **No check asked what actually loads.** Every gap above stayed invisible for months.

## The core is shared, and a personal layer sits on top

### 1. The shared core lives in team-lib

The universal rules get their own source in team-lib, written as shared rules, and the generator moves there with
them (principle 15: one implementation, moved, never copied). lr5's extract is retired. The generator gains a
rules-only mode, so a project lens can be written without a copy of the core beside it.

The shared core keeps principles A1 to A6, A8 session economics, the fan-out cap, A10, A11, A12 concurrent
sessions, A13, archive safety, and the metadata and authoring standards. Git keeps the protection everyone needs:
never merge another person's work without their review, and follow each repo's branch protection. "Never echo
secrets" stays universal.

### 2. The personal layer holds what is Jaime's and Rowan's

`my-lib/AGENTS.md` keeps, on top of the shared core: A7 chat voice and the output style, Rowan's identity and
canonical memory path, and Jaime's git specifics (the per-repo table, merging only `jkhereford` PRs, and Rowan
pushing Jaime's own repos without asking, per the 2026-11-23 ruling). Identity loads by role: in Rowan's own
sessions, never in workers, builders or project subagents. That moves the `identity.md` import out of the global
`~/.claude/CLAUDE.md`.

### 3. Project rules hold what belongs to one project

ridecare-main's `PROJECT-T3-LENS.md` carries the production Backendless DB guard (`api.okridecare.com`), marked as
a retired system still worth guarding. The echo1 repo is governed outside this plan and is left as it is.

### 4. Personal projects inherit by symlink, team repos keep the core in-repo

For projects only Jaime's machine runs, `projects/CLAUDE.md` becomes a symlink to the generated shared core, so
every project, worktree and subagent under `projects/` loads it by Claude Code's ancestor walk. Team repos such as
ridecare-main keep an in-repo copy, because a teammate's machine has no `projects/CLAUDE.md`; the audit keeps it
current.

A symlink beats an `@` import. Claude Code asks for a one-time approval the first time a `CLAUDE.md` imports a file
from outside the project, and a headless `claude -p` run or a fresh worktree has nobody to approve it, so the
import silently loads nothing. Imports of files inside the project need no approval. The symlink's one weakness is
a target that moves, which the audit checks.

The full core is about 37,000 characters. It loads as it is; lower cost is welcome later, but the core must work
first.

## Root RULE 1 changes to match

The rule keeps its fallback and its guard, and states the new inheritance:

- **Every project loads the core:** personal projects through `projects/CLAUDE.md`, team repos through their in-repo
  core, and each project adds its `PROJECT-T3-LENS.md`. The project lens adds to the core and overrides it only
  where it says so explicitly.
- **The fallback stays.** If nothing loaded at all, read `my-lib/AGENTS.md` and apply its universal half. It should
  not happen, so the audit reports every project where it would.
- **Kept as is:** never apply my-lib's Layer-2 operations outside `my-lib/`, and never assume `my-lib/AGENTS.md`
  was loaded.
- **Removed:** the paragraph saying `projects/` was left without instructions on purpose, its backlog pointer, and
  "changing that inheritance is Jaime's design call", which he has now made.

## Project knowledge sits under the project lens

### 5. The tiers match Rowan's memory

| Tier | Project | Rowan |
| --- | --- | --- |
| T4 always loaded | Shared core | Core plus personal layer |
| T3 by scope | `PROJECT-T3-LENS.md` | Not needed |
| T3 by trigger | None | `lenses/` with the hook |
| T2 read on demand | Project `memory/` | Rowan `memory/` |
| Run state | Run ledger | Session state |

Projects use no trigger-fired lenses and no lens hooks, which cost context on every tool call. A narrower project
rule goes in an indexed context doc ("when touching X, read Y" in `context/index.md`), found by progressive
disclosure.

### 6. Lessons have two paths, and promotion needs approval

Project lessons go to the project's `memory/` by default. A lesson goes to Rowan's memory when it holds across
projects, when it is about how the work is done rather than about the project, or when Jaime says so. Writing a
lesson is automatic at the end of a step or a debrief. Promoting one, from memory into the project lens or from a
project into the shared core, is proposed by the tooling and approved by Jaime, because the memory model makes
those steps "always deliberate human action".

Cross-project lessons reach project work the way they do today: the session working the project carries them
through Rowan's memory index, and a subagent gets what its step needs in its brief. There is no separate seed list.

### 7. One writer per project

Subagents hand lessons back in their final reports, and the session or the long-run architect writes them, so
concurrent agents never clobber the index. `rerank_memory_index.py` serves one memory folder per run, so a debrief
that writes to both Rowan's memory and a project's runs it once for each. Project memory is committed to the
project repo, so the secrets and PHI rules apply to every lesson.

### 8. Run state and central context stay separate

The run ledger (progress, state, a digest of what changed since the last step) is rebuilt fresh every session and is
disposable. Central context (what the product is, decisions with their reasons, lessons, domain facts and data
meanings) persists in the project and is open to every subagent through its indexes. Anything worth keeping from the
ledger is proposed for central context.

## Worktrees carry memory and context through git

Project memory and context are tracked files in the project repo, so git gives worktrees the behaviour they need. A
new worktree starts with everything committed on its base. Lessons written in it exist only on its branch, and
reach the project when the branch merges. Five rules make that hold:

- **The memory index is regenerated after a merge,** never merged by hand, because two branches that add lessons
  conflict on it. The audit checks the index matches its files.
- **Lessons are committed before a worktree is removed.** Closing a worktree checks for uncommitted memory.
- **Tools find the project through git** (`git rev-parse --show-toplevel`), not from the folder name.
- **Worktrees sit under `projects/`,** as `projects/deckwright-worktrees/` does, so the core reaches them. The audit
  flags any that do not.
- **Ignored data lives outside the tree on purpose.** Large `.gitignore`d files never enter a worktree; they live in
  one shared place, the main checkout's data folder found through `git rev-parse --git-common-dir`. Writing there is
  the deliberate step for keeping something outside the tree.

## The debrief skill has one live copy

Session-debrief exists in my-lib and, identically, in team-lib, and `~/.claude/skills/session-debrief` points at the
my-lib copy. Following principle 15, the team-lib copy becomes the only live one: the skill link points at it, and
the my-lib copy moves to `archive/` with a README pointing to team-lib. Its paths are already variables, so nothing
inside the skill changes. It then gains the project memory path from section 6.

## new-project builds the foundation and adopts old projects

### 9. One skill replaces three overlapping scaffolds

Today `scaffold-project-docs` (team-lib) builds only `docs/`, `build_operating_core.py` (my-lib) generates the core,
and lr5 carries its own copy of `scaffold_project_workspace.py`. A single `new-project` skill replaces all three. It
creates the folder under `projects/` and its git repo, a project `CLAUDE.md` that imports the project lens and
memory index, `PROJECT-T3-LENS.md`, `memory/` with its index, `context/index.md`, `decisions/` and a registry
entry, then runs the audit.

### 10. Adopt mode retrofits the projects that need it

`new-project --adopt <folder>` brings an existing project to the same shape without touching its content: it adds
what is missing, retires stale copies of the core where the symlink covers them, and reports anything it cannot
place. It covers the 17 projects with nothing, the six with their own instructions (echo1 excluded), and the three
on lr5's extract.

## One infrastructure audit keeps the system self-maintaining

ai-workspace maintains its own memory and file system without oversight, and projects must too. Project memory
looked like it worked because every check asked whether things were consistent (the scaffold existed, the reader
worked, the conformance check passed), and an empty memory folder passes all of them. The nightly cycle on the
ai-workspace side has the same shape: memory hygiene, consolidation, layer drift, the registry and index rebuild,
the workstream sweep and the rerank all check consistency, and the findings they file can sit unread (39 open, the
oldest 15 days, on 2026-11-20). So the audit is one engine, `audit-infra`, run nightly over ai-workspace and every
project alike, with four kinds of check and a closed loop.

### 11. Structure: is everything where it should be

- The core symlink resolves, or an in-repo core matches the current shared core; no stale copy remains.
- Indexes and registries match their files; every memory has frontmatter and a reason.
- Nothing durable points into `.tmp`; personal-layer content is absent from the shared core and project sessions.
- Every worktree sits under `projects/`; a project created outside `new-project` is found and reported.

### 12. Flow: is the system doing its job

Measured from what is already on disk, git history and session transcripts:

- **Capture.** Sessions worked in a project against lessons written there. Ten sessions and no lesson is a finding,
  which would have caught card-value's empty memory within a week.
- **Use.** Whether lessons are read again, through the same `access_count` and `last_accessed` fields Rowan's
  memories carry. A lesson nobody reads means the index or the disclosure is not working.
- **Freshness.** Whether the index was regenerated after the last memory change.
- **Promotion.** Whether recurring lessons produced proposals, and whether those were decided.

### 13. Principles: are the key rules followed where disk can show it

- Files left in `/tmp` or the session scratchpad instead of `runtime/`.
- `.tmp` files reused but never promoted (`tmp_promotion_report.py`).
- Working trees and worktrees left dirty for days, and uncommitted lessons.
- Session context sizes from the transcripts (session economics).
- After a change to a project's foundation, a probe session confirms the core and the project lens actually load.

### 14. Proof: the audit must be able to fail

A permanent canary project, deliberately broken in every way the audit checks, runs with every nightly pass. It
must produce findings every night; if it ever comes back clean, the audit itself is broken and that is the top
finding. Each new check ships with a canary case that it catches.

### 15. The loop closes without Jaime

- **Deterministic fixes happen automatically,** without review: regenerate indexes, rebuild a stale core copy,
  repair a symlink, adopt a project that has no foundation.
- **Judgment findings go to one owner with a clock.** The dream wake triages them daily; a finding that keeps aging
  is raised, and its age is the signal.
- **Only decisions reach Jaime:** promotion proposals and anything that changes shared behaviour.

## Order of work: prove on one project before changing shared loading

1. **Split the core.** Write the shared core and the personal layer, move the generator to team-lib, add the
   rules-only mode, and retire lr5's extract.
2. **Build the audit first.** Build the canary, prove every check fails on it, then run the audit on ai-workspace
   and every project for the starting picture, and wire it into the nightly cycle.
3. **Pilot on deckwright, through its own `CLAUDE.md`.** Regenerate its core from the shared source and route its
   lessons to its own memory. Run a debrief, then give a fresh session a task the new lesson should change, and
   confirm it uses it. Run the same check inside a deckwright worktree, merge it, and confirm the lesson arrives.
4. **Consolidate the debrief skill** in team-lib and add the project memory path.
5. **Load identity by role,** moving the `identity.md` import out of the global `CLAUDE.md`, and confirm with a probe
   that Rowan's sessions still load it and a project subagent does not.
6. **Switch the fallback** for personal projects, rewrite root RULE 1, and retire their per-project copies.
7. **Build `new-project` and adopt the rest,** running the audit after each adoption.
   The audit's auto-adopt then covers any project created later by other means.
8. **Long-run builds on the foundation.** The architect rebuild starts on projects that already have the core,
   central context and working memory. lr5's current behaviour is not preserved for its own sake.

## It works by default once built

Three things make the system hold without anyone thinking about it:

- **Inheritance is automatic.** Any folder under `projects/` loads the shared core through the symlink, whoever
  creates it and however, so the core never depends on someone running a skill.
- **Repair is automatic.** The nightly audit regenerates what is generated, adopts projects that lack a foundation,
  and fixes what is deterministic.
- **Failure is visible.** The canary proves the audit still works every night, flow checks catch a system that is
  present but idle, and aging findings rise until someone acts.

The build is accepted when: the canary fails every check; deckwright shows a lesson captured, read by a later
session, and carried through a worktree merge; and two weeks of nightly runs show captures in every active project
with no finding older than its clock.

## Decided on 2026-11-26

- Chat voice, identity and Jaime's git specifics form a personal layer; the rest of the core is shared, including
  the merge protection, session economics, the fan-out cap and A12. Identity loads only in Rowan's sessions.
- The Backendless guard moves to ridecare-main's project lens; echo1 is governed outside this plan.
- `projects/CLAUDE.md` is a symlink to the shared core, and root RULE 1 is rewritten with the my-lib fallback kept.
- Projects use no lens hooks, no `lenses/` folder and no seed list.
- Lessons default to the project, with a path to Rowan's memory kept open.
- Session-debrief keeps one live copy, in team-lib.
- Worktrees carry memory and context through git, with ignored data kept outside on purpose.
- lr5 compatibility is not a constraint; the core loads at its full size for now.
- One audit engine, `audit-infra`, covers ai-workspace and every project, with flow checks, a canary and automatic
  deterministic repair.
- Lessons for team repos such as ridecare-main live in the repo, like every other project, and the team sees them. This can change later if it causes problems.

## What loads in a long-run worker today

Measured 2026-11-26 with a Sonnet session started in a card-value worktree using lr5's own flags. The list is the
model's report of its context, not an inspection of the prompt, and lr5's appended core adds the project
`AGENTS.md` and extract a second time.

| File | Loaded through |
| --- | --- |
| `~/.claude/CLAUDE.md` | Global, always |
| `identity.md` | Imported by the global file |
| `ai-workspace/AGENTS.md` | Ancestor walk |
| Project `AGENTS.md` | Project `CLAUDE.md` and lr5 |
| `config/universal-rules.md` | Project `CLAUDE.md` and lr5 |
