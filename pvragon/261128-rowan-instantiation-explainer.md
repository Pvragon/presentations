---
template: explainer
version: 0.3.0
summary: "Plain-language explainer of how Rowan starts in each kind of session (work threads, subagents, script workers, the always-on pane and the nightly memory session): what each loads at start through rules files and imports, what it opens on demand, plus memory versus context files, promotion and how lessons are written, read and committed. Companion to the context-loading design, rewritten 2026-12-01 for the build in which no hook adds context."
created: 2026-11-28
last_updated: 2026-12-02
maintainer: rowan-anicca
status: built
---

# How Rowan starts in each kind of session

Every copy of Rowan starts with the shared operating rules, a short file saying who Rowan is, and a map of where
knowledge lives. Claude Code reads that text from files at session start: rules files
(`CLAUDE.md`, `AGENTS.md`) and the `@` imports inside them. Where a session starts decides which files it reads.
The full reference is the context-loading design at https://prez.prgn.ai/pvragon/261128-context-loading-design.

## What every session loads

Four things arrive in every session that starts under the workspace.

- **The shared operating core,** `OPERATING-CORE.md`, through the project's or folder's rules file.
- **The personal layer,** Jaime's own rules, imported by `~/.claude/CLAUDE.md`.
- **Rowan's identity,** about 2,500 characters (name, how Rowan exists, signatures and default accounts), through one
  import in `~/.claude/CLAUDE.md`. Every session under the home folder gets it once, subagents and script workers included.
- **Two domain catalogs,** one for team-lib and one for Jaime's library. Each lists every domain by name, path and
  one line, so a session knows where every kind of knowledge lives.

The chat voice, including the longer "Who I am" section, arrives through the output style. Threads load it.
Script workers started with `--setting-sources project,local` skip it, and a briefed subagent receives identity from
its brief only when its job is to judge.

## Which rules a session reads

The launch folder decides. In a project, `projects/CLAUDE.md` links to the shared core and the project adds its own
lens, `docs/PROJECT-T3-LENS.md`. In my-lib, the session reads `my-lib/AGENTS.md`, a generated copy of the same rules
plus my-lib's own. In team-lib, `personal/` and Rowan's own folder, a `CLAUDE.md` links to the core. A team repo keeps
its own copy of the core. Outside the workspace no workspace rules load.

<!-- diagram: which-rules-a-session-reads -->
```mermaid
flowchart TD
  %%{init: {"flowchart": {"nodeSpacing": 22, "rankSpacing": 32}}}%%
  S[Session<br/>starts] --> W{Launch<br/>folder}
  W -->|project| C[Shared core<br/>+ project lens]
  W -->|my-lib| A[my-lib/AGENTS.md]
  W -->|team-lib, personal,<br/>agents| K[Shared core]
  W ---->|team repo| T[In-repo copy<br/>of the core<br/>+ lens]
  W ---->|outside the<br/>workspace| N[No workspace<br/>rules]
```

## Domains and their key lessons

A project lists its domains in its lens (`domains: [mtg]`). Deckwright names `mtg`, and ridecare-main names `billing`
and `echo1`. Each name is looked up in the project's own `context/domains/` first, then in team-lib's and my-lib's.

Each domain also has one generated file of key lessons: up to 30 one-line summaries of Rowan's most important
lessons tagged with that domain, rebuilt nightly. A project imports that file through its uncommitted
`CLAUDE.local.md`, so the lessons are in context at the start. A session that does not declare the domain finds them
by searching memory. A domain used by one project lives in that project, and moves to team-lib or my-lib when a
second project needs it.

## Work threads

A thread in my-lib, team-lib, a project or the personal folder loads the rules for that folder, the identity, the
domain catalogs, the output style, and the key lessons of any domain the project declares. Claude Code's auto-memory
also loads Rowan's memory index (`MEMORY.md`) at the start of any session in `~/ai-workspace`, my-lib, agents,
personal, team-lib or beneath them, subagents included. That index lists topic lessons ranked by recent use. Projects such as Deckwright and ridecare-main load their
own memory index instead. A lesson's full text is found by search.

A persona thread, such as the CFO persona, is an ordinary thread plus the persona's skill.

## Subagents

A subagent starts from a brief its parent builds with the `brief-subagent` skill. The brief opens with a marker line
that records the job, the domains and a fingerprint. It then holds workspace facts, the 15 lessons that best match the
task, the declared domains with their index paths, the task, and the report rules. The parent passes the brief to the
Agent tool unchanged, which keeps it working in auto mode.

A general-purpose subagent loads the rules files, the identity and the catalogs by itself. Built-in types such as
Explore and Plan load no rules files, so they are used only for read-only lookups. A subagent never writes memory: it
reports lessons back to its parent.

<!-- diagram: how-a-subagent-gets-its-context -->
```mermaid
flowchart TD
  %%{init: {"flowchart": {"nodeSpacing": 22, "rankSpacing": 32}}}%%
  P[Parent agent<br/>has a task] --> B[brief-subagent<br/>skill]
  B --> M[search_memory.py<br/>best 15 lessons]
  B --> D[Declared<br/>domains]
  M --> R[One brief,<br/>marker first]
  D --> R
  R --> A[Agent tool,<br/>unchanged]
  A --> S[Subagent<br/>+ rules files<br/>+ identity]
```

## Script workers, the always-on pane and the nightly session

A script worker started with `claude -p` loads the same files as a thread under its folder. With
`--setting-sources project,local` it skips the user's settings, so it has no output style and no user skills, but it
still loads the home folder's `CLAUDE.md`, so it keeps identity, rules and the personal layer. A blind judge must see
none of those, so its launch uses `--setting-sources local`, or `project,local` from an empty folder outside the home
folder.

The always-on pane and the nightly memory session each start through a skill that carries that session's own steps.
They load the same files as any other session in their folder.

## Lessons start as memory and move into context files

Memory holds experience: a dated lesson with the reason behind it, written as work happens, ranked by how often it is
used, and replaced when something better comes along. Context files hold curated knowledge: what is true about a
subject, organized into folders and corrected in place.

When a memory keeps proving true, the nightly memory session proposes promoting it and Jaime approves. A lesson about
one tool, skill or activity becomes that thing's own behaviour automatically. Anything wider is only proposed.

| Lesson type | Becomes |
|---|---|
| How to work | A skill, or a directive when it runs several skills in order |
| What is true in a domain | A context file in that domain's folder |
| One tool's or skill's rule | A guard, a default or a step in that tool |
| One project's rule | A line in that project's `PROJECT-T3-LENS.md` |
| A rule for every project | Part of the shared core |

Every new lesson must carry the jobs and domains it serves and an `aka:` line of everyday words. A lesson that has
been replaced by a newer one needs no `aka:` line, because search never reads it.

## How lessons stay correct

- **Programs write lessons only through the `ws` command.** It takes a lock, checks the result and logs the write, so
  two writers on one lesson both keep their changes. A nightly check fails if any program writes a lesson another way.
- **Rowan may still edit a lesson directly,** and a guard checks each edit. It refuses a Write over an existing
  lesson, because Write replaces the whole file and drops anything written since Rowan read it. It refuses a shell
  command that writes a lesson, because such a command skips every check. Reading a lesson with the shell passes.
- **Every tool reads a lesson the same way.** One shared reader serves the memory index, search, the status summary
  and every other tool, so they agree on what a lesson says.
- **The same rules check every write:** tags, real dates, work status only on project lessons, a `**Why:**` line that
  no edit may remove, and no new link to a lesson that does not exist.
- **Reads are counted each night** from the session transcripts, shell reads included. The nightly memory session and
  any session that touched more than 18 lessons are left out, so upkeep does not look like use.
- **The session debrief commits only its own session's files,** in its own commit. Leftover memory changes go in a
  separate commit labelled "safety net", and files another live session is still writing are left alone. Two debriefs
  take turns, and a failed step always prints a line saying so.
- **Every commit names the session that made it,** through a `Claude-Session:` line a git hook adds in every
  workspace repo.

## Each session loads maps at start and opens files later

| At start | On demand |
|---|---|
| Shared core, personal layer, project lens | Any skill or directive, found through find-skill |
| Identity | Any context file a domain index lists |
| Both domain catalogs | The full text of any memory, found by search |
| Key lessons of the project's declared domains | Any other domain's key lessons |
| Rowan's memory index, or the project's own index | Any project memory file |

Before planning, a rule at the top of the core sends the agent to the `recall-memory` skill, which searches memory and
opens every lesson that overlaps the task. A domain with 40 files costs 40 short lines at start, and its files open
when the task needs them.
