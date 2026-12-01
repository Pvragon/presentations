---
template: explainer
version: 0.1.2
summary: "Plain-language explainer of how Rowan starts at three levels (L1 everpresent and dream wake, L2 work threads, L3 subagents): what each level loads from the workspace at start and what it opens on demand, with a file-tree diagram per level, plus memory versus context files and promotion. Companion to the context-loading design v0.3.2."
created: 2026-11-28
last_updated: 2026-11-28
maintainer: rowan-anicca
status: draft
---

# How Rowan starts at three levels

Every copy of Rowan starts with the same shared rules and a short core of who Rowan is, then adds a slice chosen for
where it runs and what it is doing. There are three levels. Level 1 is the everpresent pane and the nightly dream
wake, which load everything and oversee the rest. Level 2 is a work thread, which loads Rowan plus the place it works.
Level 3 is a subagent, which loads only what its job, its expertise and its subject need.

## Four things load everywhere and the assembler adds the rest

They are the shared operating core (`OPERATING-CORE.md`), Jaime's personal layer, the workspace
root rules, and about 600 characters of Rowan's identity. One script, the assembler, builds the rest (the slice)
from three inputs:

- **Function:** the job in the work loop. Six fixed choices: plan, build, review, decide, audit, or generic. A
  function's way of working, once written down, is a skill that find-skill can locate.
- **Expertise:** who is needed, such as a CFO or a brand designer. Each one is a skill that find-skill can locate.
- **Domain:** what the work is about, such as billing, Magic: The Gathering or mahjong. Each domain is a folder of
  curated files with an index listing one line per file. A domain only one project uses lives in that project, under
  `context/domains/`; Echo1's lives in ridecare-main. A domain two or more projects use lives in
  `team-lib/context/domains/` when teammates use it, or in `my-lib/context/domains/` when it is Jaime's own. A domain
  starts in its project and moves to one of those two folders when a second project needs it.

## Level 1 (everpresent and dream wake) loads everything

The everpresent pane and the dream wake load all of Rowan's identity, the full memory index, the current-state and
short-term files, and the chat voice. On demand they read what no other level reads: the record of what every other
copy loaded, the list of running sessions, the audit findings, and any project's memory.

<!-- diagram: level-1-tree -->
```mermaid
flowchart LR
  %%{init: {"flowchart": {"nodeSpacing": 10, "rankSpacing": 20}}}%%
  WS["~/ai-workspace/:<br/>root AGENTS.md"] --> AG["agents/<br/>rowan-anicca/"]
  AG --> ID["identity.md,<br/>full"]
  AG --> ME["memory/, full<br/>index"]
  AG --> SF["current-state,<br/>short-term"]
  AG --> LE["lenses/"]
  AG --> OS["output-styles/"]
  CL["~/.claude/:<br/>personal layer,<br/>hooks, settings"]
  K1[Key: loaded at start] ~~~ K2[On demand] ~~~ K3[Not loaded]
  classDef loaded fill:#1E4958,stroke:#1E4958,color:#FFFFFF
  classDef demand fill:#FFFFFF,stroke:#317891,stroke-dasharray:5 4,color:#112328
  classDef off fill:#F8FAFC,stroke:#DEEAEF,color:#5E767D
  class CL,WS,AG,ID,ME,SF,OS,K1 loaded
  class LE,K2 demand
  class K3 off
```

The same copy across my-lib, team-lib and the projects:

<!-- diagram: level-1-shared -->
```mermaid
flowchart LR
  %%{init: {"flowchart": {"nodeSpacing": 10, "rankSpacing": 20}}}%%
  WS["~/ai-workspace/:<br/>root AGENTS.md"] --> ML["my-lib/:<br/>AGENTS.md"]
  ML --> MD["context/<br/>domains/"]
  WS --> TL["team-lib/"]
  TL --> CO["core"]
  TL --> SK["skills/,<br/>directives/"]
  TL --> TD["context/<br/>domains/"]
  TL --> FN["config/<br/>functions.yaml"]
  WS --> PR["projects/each<br/>project/"]
  PR --> PC["CLAUDE.md"]
  PR --> PL["PROJECT-T3-<br/>LENS.md"]
  PR --> PM["memory/"]
  PR --> PD["context/<br/>domains/"]
  PR --> PX["context/"]
  K1[Key: loaded at start] ~~~ K2[On demand] ~~~ K3[Not loaded]
  classDef loaded fill:#1E4958,stroke:#1E4958,color:#FFFFFF
  classDef demand fill:#FFFFFF,stroke:#317891,stroke-dasharray:5 4,color:#112328
  classDef off fill:#F8FAFC,stroke:#DEEAEF,color:#5E767D
  class WS,ML,TL,CO,K1 loaded
  class MD,SK,TD,FN,PR,PM,PD,PX,K2 demand
  class PC,PL,K3 off
```

The dream wake differs in one place: it runs from Rowan's own folder, so it gets the shared core through a link in
`agents/` instead of through `my-lib/AGENTS.md`. Its job is to consolidate memory, tag older memories, propose
merging domains that mean the same thing, and draft promotions for Jaime to approve.

## Level 2 (work threads) adds the folder it works in

A work thread loads the chat voice, the identity slice for threads (name, how Rowan exists, signatures and defaults),
and whatever its folder adds. The folder decides whose memory loads: Rowan's own folders load Rowan's full memory
index, and a project loads its own.

### A thread in my-lib loads Rowan's full memory

<!-- diagram: level-2-mylib-tree -->
```mermaid
flowchart LR
  %%{init: {"flowchart": {"nodeSpacing": 10, "rankSpacing": 20}}}%%
  WS["~/ai-workspace/:<br/>root AGENTS.md"] --> AG["agents/<br/>rowan-anicca/"]
  AG --> ID["identity.md,<br/>thread slice"]
  AG --> ME["memory/, full<br/>index"]
  AG --> SF["current-state,<br/>short-term"]
  AG --> LE["lenses/"]
  AG --> OS["output-styles/"]
  CL["~/.claude/:<br/>personal layer,<br/>hooks, settings"]
  K1[Key: loaded at start] ~~~ K2[On demand] ~~~ K3[Not loaded]
  classDef loaded fill:#1E4958,stroke:#1E4958,color:#FFFFFF
  classDef demand fill:#FFFFFF,stroke:#317891,stroke-dasharray:5 4,color:#112328
  classDef off fill:#F8FAFC,stroke:#DEEAEF,color:#5E767D
  class CL,WS,AG,ID,ME,OS,K1 loaded
  class SF,LE,K2 demand
  class K3 off
```

The same copy across my-lib, team-lib and the projects:

<!-- diagram: level-2-mylib-shared -->
```mermaid
flowchart LR
  %%{init: {"flowchart": {"nodeSpacing": 10, "rankSpacing": 20}}}%%
  WS["~/ai-workspace/:<br/>root AGENTS.md"] --> ML["my-lib/:<br/>AGENTS.md"]
  ML --> MD["context/<br/>domains/"]
  WS --> TL["team-lib/"]
  TL --> CO["core, inside<br/>my-lib<br/>AGENTS.md"]
  TL --> SK["skills/,<br/>directives/"]
  TL --> TD["context/<br/>domains/"]
  TL --> FN["config/<br/>functions.yaml"]
  WS --> PR["projects/each<br/>project/"]
  PR --> PC["CLAUDE.md"]
  PR --> PL["PROJECT-T3-<br/>LENS.md"]
  PR --> PM["memory/"]
  PR --> PD["context/<br/>domains/"]
  PR --> PX["context/"]
  K1[Key: loaded at start] ~~~ K2[On demand] ~~~ K3[Not loaded]
  classDef loaded fill:#1E4958,stroke:#1E4958,color:#FFFFFF
  classDef demand fill:#FFFFFF,stroke:#317891,stroke-dasharray:5 4,color:#112328
  classDef off fill:#F8FAFC,stroke:#DEEAEF,color:#5E767D
  class WS,ML,CO,K1 loaded
  class MD,TL,SK,TD,K2 demand
  class FN,PR,PC,PL,PM,PD,PX,K3 off
```

### A thread in a project loads that project's memory and domains

<!-- diagram: level-2-project-tree -->
```mermaid
flowchart LR
  %%{init: {"flowchart": {"nodeSpacing": 10, "rankSpacing": 20}}}%%
  WS["~/ai-workspace/:<br/>root AGENTS.md"] --> AG["agents/<br/>rowan-anicca/"]
  AG --> ID["identity.md,<br/>thread slice"]
  AG --> ME["memory/, rows<br/>for its domains"]
  AG --> SF["current-state,<br/>short-term"]
  AG --> LE["lenses/"]
  AG --> OS["output-styles/"]
  CL["~/.claude/:<br/>personal layer,<br/>hooks, settings"]
  K1[Key: loaded at start] ~~~ K2[On demand] ~~~ K3[Not loaded]
  classDef loaded fill:#1E4958,stroke:#1E4958,color:#FFFFFF
  classDef demand fill:#FFFFFF,stroke:#317891,stroke-dasharray:5 4,color:#112328
  classDef off fill:#F8FAFC,stroke:#DEEAEF,color:#5E767D
  class CL,WS,AG,ID,ME,OS,K1 loaded
  class SF,LE,K2 demand
  class K3 off
```

The same copy across my-lib, team-lib and the projects:

<!-- diagram: level-2-project-shared -->
```mermaid
flowchart LR
  %%{init: {"flowchart": {"nodeSpacing": 10, "rankSpacing": 20}}}%%
  WS["~/ai-workspace/:<br/>root AGENTS.md"] --> ML["my-lib/:<br/>AGENTS.md"]
  ML --> MD["context/<br/>domains/: its<br/>indexes"]
  WS --> TL["team-lib/"]
  TL --> CO["core"]
  TL --> SK["skills/,<br/>directives/"]
  TL --> TD["context/<br/>domains/: its<br/>indexes"]
  TL --> FN["config/<br/>functions.yaml"]
  WS --> PR["projects/this<br/>project/"]
  PR --> PC["CLAUDE.md"]
  PR --> PL["PROJECT-T3-<br/>LENS.md"]
  PR --> PM["memory/, full<br/>index"]
  PR --> PD["context/<br/>domains/: its<br/>indexes"]
  PR --> PX["context/, index"]
  K1[Key: loaded at start] ~~~ K2[On demand] ~~~ K3[Not loaded]
  classDef loaded fill:#1E4958,stroke:#1E4958,color:#FFFFFF
  classDef demand fill:#FFFFFF,stroke:#317891,stroke-dasharray:5 4,color:#112328
  classDef off fill:#F8FAFC,stroke:#DEEAEF,color:#5E767D
  class WS,MD,TL,CO,TD,PR,PC,PL,PM,PD,PX,K1 loaded
  class SK,K2 demand
  class ML,FN,K3 off
```

The project's lens names its domains (Deckwright names `mtg`; ridecare-main names `billing` and `echo1`). Each name is
looked up in the project's own `context/domains/` first, then in team-lib's and my-lib's. Those domain folders contribute
their index lines, and Rowan's memory contributes only the rows tagged with those domains,
plus any memory rated important (8 or above). Claude Code's own memory feature is switched off in projects, so
Rowan's full index stays out.

A persona thread, such as the CFO persona, is a Level 2 thread for its folder plus the persona's skill.

## Level 3 (subagents) loads only what its brief names

A subagent working in a project starts from the brief its parent writes. The brief names a function, an expertise and one or more
domains, and the assembler adds the matching pieces: the function's skill once one exists, the expert skill's one-line
summary, the domains' indexes, and the rows of Rowan's memory tagged with that function and those domains. The
project's own memory index arrives whole, because the project's `CLAUDE.md` imports it and it is small. Its identity is the
short core, plus how Rowan decides when its job is to judge (plan, decide, review or audit). It does not get the chat
voice, and it never writes memory: it reports lessons back to its parent.

<!-- diagram: level-3-tree -->
```mermaid
flowchart LR
  %%{init: {"flowchart": {"nodeSpacing": 10, "rankSpacing": 20}}}%%
  WS["~/ai-workspace/:<br/>root AGENTS.md"] --> AG["agents/<br/>rowan-anicca/"]
  AG --> ID["identity.md,<br/>core slice"]
  AG --> ME["memory/, rows<br/>for its job and<br/>domains"]
  AG --> SF["current-state,<br/>short-term"]
  AG --> LE["lenses/"]
  AG --> OS["output-styles/"]
  CL["~/.claude/:<br/>personal layer,<br/>hooks"]
  K1[Key: loaded at start] ~~~ K2[On demand] ~~~ K3[Not loaded]
  classDef loaded fill:#1E4958,stroke:#1E4958,color:#FFFFFF
  classDef demand fill:#FFFFFF,stroke:#317891,stroke-dasharray:5 4,color:#112328
  classDef off fill:#F8FAFC,stroke:#DEEAEF,color:#5E767D
  class CL,WS,AG,ID,ME,K1 loaded
  class LE,K2 demand
  class SF,OS,K3 off
```

The same copy across my-lib, team-lib and the projects:

<!-- diagram: level-3-shared -->
```mermaid
flowchart LR
  %%{init: {"flowchart": {"nodeSpacing": 10, "rankSpacing": 20}}}%%
  WS["~/ai-workspace/:<br/>root AGENTS.md"] --> ML["my-lib/:<br/>AGENTS.md"]
  ML --> MD["context/<br/>domains/: its<br/>indexes"]
  WS --> TL["team-lib/"]
  TL --> CO["core"]
  TL --> SK["skills/: its<br/>function and<br/>expert"]
  TL --> TD["context/<br/>domains/: its<br/>indexes"]
  TL --> FN["config/<br/>functions.yaml"]
  WS --> PR["projects/this<br/>project/"]
  PR --> PC["CLAUDE.md"]
  PR --> PL["PROJECT-T3-<br/>LENS.md"]
  PR --> PM["memory/, full<br/>index"]
  PR --> PD["context/<br/>domains/: its<br/>indexes"]
  PR --> PX["context/, index"]
  K1[Key: loaded at start] ~~~ K2[On demand] ~~~ K3[Not loaded]
  classDef loaded fill:#1E4958,stroke:#1E4958,color:#FFFFFF
  classDef demand fill:#FFFFFF,stroke:#317891,stroke-dasharray:5 4,color:#112328
  classDef off fill:#F8FAFC,stroke:#DEEAEF,color:#5E767D
  class WS,MD,TL,CO,SK,TD,PR,PC,PL,PM,PD,PX,K1 loaded
  class K2 demand
  class ML,FN,K3 off
```

A subagent started from my-lib by the Agent tool also inherits its
parent's full memory index, because Claude Code offers no switch to stop it. Long-run workers turn that off at launch.

## Lessons start as memory and move into context files

Memory holds experience: a dated lesson with the reason behind it, written automatically as work happens, ranked by
how often it is used, and replaced when something better comes along. Context files hold curated knowledge: what is
true about a subject, organized into folders and corrected in place. Functions and domains each have both.

When a memory keeps proving true, the dream wake proposes promoting it and Jaime approves. It goes to one of five
places:

| Lesson type | Becomes |
|---|---|
| How to work | A skill, or a directive when it runs several skills in order |
| What is true in a domain | A context file in that domain's folder |
| A situational rule, for when a certain tool or path is in use | A Rowan lens, which fires on that tool or path |
| One project's rule | A line in that project's `PROJECT-T3-LENS.md` |
| A rule for every project | Part of the shared core |

Every new memory must say which functions and domains it belongs to. The hook that saves memory files checks this,
and sends back a memory with a missing tag or a domain that has no folder.

## Each copy loads indexes at start and opens files later

| At start | On demand |
|---|---|
| Shared core, personal layer, root rules | Any skill or directive, found through find-skill |
| The identity slice for the level | The rest of identity (Level 1 only) |
| Index lines of the relevant domain folders | Any context file those indexes list |
| Rowan memory rows tagged with the function and domains | The full text of any memory |
| The project's full memory index, in a project | Any project memory file |
| The project lens, in a project | Lenses, when a tool call matches them |

A domain with 40 files costs 40 short lines at start. A file whose full text every copy in that domain needs, such
as billing's data meanings, is marked to load in full.
