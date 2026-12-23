# jpstack harness map

jpstack is a harness-neutral fork of poteto's [pstack](https://github.com/cursor/plugins/tree/main/pstack) (MIT). Skills use neutral names. Read this file once per session when a skill names a tool, a subagent field, a model, or a storage path, then map it with the tables below. `<jpstack>` is the folder that holds `skills/`, `agents/` and `docs/` (inside the jp-skills checkout). If a field has no row, drop it and say so. Never pass a field or value the tool schema rejects.

## Storage

jpstack keeps user state in the jp-skills canonical home, never in a harness folder. `<home>` is `$JP_SKILLS_HOME`, else `$XDG_CONFIG_HOME/jp-skills`, else `~/.config/jp-skills`.

| What | Where |
| --- | --- |
| Per-role model choices from **setup-jpstack** | `<home>/jpstack/models.md`. Skills read it when they pick a model. Missing file or missing role line → the skill's default. |
| jpstack scratch (renders, temporary clones, ketchup videos) | `<home>/tmp/jpstack/` |
| Upstream reference clone (read-only, never linked) | `<home>/cache/jpstack-upstream/` |
| Edits to a jpstack skill (**reflect**, **automate-me**) | The vendored copy, `<jpstack>/skills/<skill>/`. It is our fork, so edit it in place; the upgrade's three-way merge keeps the edit when upstream changes. |
| Project-local skills (`verify-<app>`, formal verification, `<handle>-mode`) | `.claude/skills/<name>/` in Claude Code, `.agents/skills/<name>/` elsewhere. Use the folder the repo already has; prefer `.agents/skills/` when both are absent and the repo is shared across harnesses. |
| Personal skills | `~/.claude/skills/` (Claude Code), `~/.agents/skills/` or `~/.codex/skills/` (Codex), `~/.omp/agent/skills/` (OMP), `~/.pi/agent/skills/` (Pi) |

## Transcripts

Read only the active workspace's transcripts. Never glob across workspaces; that reads unrelated private chats.

| Harness | Location |
| --- | --- |
| Claude Code | `~/.claude/projects/<slug>/<session>.jsonl`. The slug is the workspace path with each `/` and `.` turned into `-` (`/Users/you/proj` → `-Users-you-proj`). The newest `.jsonl` there is the current session; `<session>/subagents/` holds subagent transcripts. |
| Codex | `~/.codex/sessions/<yyyy>/<mm>/<dd>/rollout-*.jsonl`. Filter by the `cwd` recorded in each file's first lines. |
| OMP / Pi | `~/.omp/agent/sessions/` or `~/.pi/agent/sessions/`. Filter by working directory. |
| Unknown | Ask the harness for the session path once; if none exists, say the audit was skipped. |

## Tools

| Neutral name in a skill | Claude Code | Elsewhere |
| --- | --- | --- |
| Subagent tool (spawn a subagent) | `Agent` | The harness's subagent/task tool. With none, do the work inline and say so. |
| Ask the user (structured question) | `AskUserQuestion`; in `-p` mode ask in plain text | Plain text |
| Todo list | `TodoWrite` / task tools if offered, else a list in the reply updated each phase | Same |
| Run another jpstack skill (`/name` or "the **name** skill") | The `Skill` tool when it lists the skill, else `Read <jpstack>/skills/<name>/SKILL.md` | Read the SKILL.md |
| Wake later / loop | `/loop`, `ScheduleWakeup`, or `Monitor` for an event | The harness's scheduler; with none, poll with a bounded background watcher |
| Search | `Grep`/`Glob`, else `rg` | `rg` |

## Subagent fields

| Neutral | Claude Code |
| --- | --- |
| General-purpose subagent | `subagent_type: "general-purpose"` |
| `poteto-agent`, `comment-sicko` | `subagent_type: "poteto-agent"` / `"comment-sicko"` (relink installs `<jpstack>/agents/*.md` into `~/.claude/agents/`). Elsewhere spawn a general subagent whose brief starts `Read <jpstack>/agents/<name>.md and follow it.` |
| Read-only subagent | `subagent_type: "Explore"`. It keeps `Bash`, so the brief says "do not edit files" and you check `git status` after. |
| Isolated worker (its own checkout) | `isolation: "worktree"`. Name the branch or commit it starts from. Elsewhere create a `git worktree` under `<home>/worktrees/<repo>/<branch>` and give the path. |
| Worker starting from a pushed branch | Tell the worker to check out that branch first. |
| Background | Subagents run in the background and notify on completion; omit the field. |
| Resume a subagent | `SendMessage` to its id when the harness keeps it; else spawn fresh and paste the prior report. |
| Attach files | List the paths in the brief. |

## Models

Skills name models by slug, such as `claude-opus-5-5-xhigh-fast`. The last token before an optional `-fast` is the effort.

| Slug or value | Claude Code `Agent` call |
| --- | --- |
| `claude-<family>-<version>-<effort>[-fast]` | `model: "<family>"` (`opus`, `sonnet`, `haiku`, `fable`) and `effort: "<effort>"`. Drop `-fast`. |
| A non-Claude slug (`gemini-*`, `gpt-*`, `grok-*`) | Omit `model` so the seat runs on the session model, and say so. A panel then loses vendor diversity; vary the seat's prompt instead. |
| `auto` or `inherit-parent` | Omit `model`. |
| Versionless `<family> <effort>` (`opus high`) | `model: "opus"`, `effort: "high"` |

In Codex, OMP and Pi, pass the slug the harness accepts for that family, or omit the model and say so.

### Versionless values

`<family> <effort>` names a Claude family without a version, so it follows the harness to the family's newest model. `models.md` is shared by every harness, so each one must read it:

- **It is a real Claude slug.** Wherever a skill checks a slug's family or vendor, read `fable high` as `claude-fable-*` and `opus high` as `claude-opus-*`. Its effort is the last token.
- **Claude Code** passes the two fields in the table above.
- **Codex, OMP and Pi** use the newest available slug of that family at that effort, with `-fast` when the skill's default for the family has it. With none at that effort, use the highest effort below it, else omit the model and say so.

**setup-jpstack** in Claude Code writes every Claude entry this way, because the `Agent` tool cannot select a version: `claude-opus-5-5-xhigh-fast` is written `opus xhigh`, and `claude-fable-5-2-high` is written `fable high`. Drop `-fast`. Apply its old-default replacements and budget first, then convert. Convert saved exact Claude slugs too, and list them when you confirm the roles. If the user wants an exact version for another harness, keep that slug and say Claude Code ignores its version. Non-Claude slugs and aliases do not change.

In other harnesses, setup writes the exact slugs it detected and keeps any versionless value that resolves to one.

### When a new model ships

1. **New version of a family we use.** In Claude Code, do nothing: `opus` follows the harness. Elsewhere, versionless values follow once the harness offers the model; exact slugs need a new value in `models.md`.
2. **Want a different family or effort now.** Rerun `/setup-jpstack` or edit the role's line in `<home>/jpstack/models.md`. Do not edit skill defaults for a personal choice.
3. **Shared defaults.** Take the bump from upstream with `jp-upgrading-jp-skills`. Upstream edits the slugs in each skill, so a local bump or a central table conflicts with its next one.
4. **Cannot wait for upstream.** Find every copy with `git grep -nE '(claude-(opus|fable|sonnet|haiku)|gemini)-[0-9]' -- jpstack` and the prose names with `git grep -nE '(Opus|Fable|Gemini) [0-9]' -- jpstack`. Recheck rules tied to one model, such as which families have a `-fast` slug and when Fable runs outside a panel. If saved files could hold the old default, raise the `# defaults` number everywhere it appears and add the replacement rule to `setup-jpstack` step 2.
5. **New family.** Also add it to the Models table above and, if it needs its own panel seat, to the families in **arena** Phase A.

## Features with no neutral equivalent

Some upstream steps assumed a product feature: hosted automations and webhooks, hosted review bots that start on request, hosted cloud agents, or a built-in PR tool. When a step needs one, put one line in your reply, `Skipped: <step>. <reason>.`, then continue. Do not stop, ask, or retry. A built-in PR tool maps to the forge CLI the step names, such as `gh pr create`; that is not a skip.

Review-bot comments on a PR are ordinary review threads. Triage them by the Babysit playbook whatever bot wrote them.

## Companion skills

| Upstream companion | jpstack / jp-skills equivalent |
| --- | --- |
| `deslop` (slop strip before commit) | **unslop** for prose, `jp-code-simplifier` for code |
| `control-ui`, `control-cli` (drive the real app) | The project's `verify-<app>` skill (**create-verification-skill**), else `jp-smoke-test` for a deployed URL |
| `create-skill` (authoring SKILL.md) | `superpowers:writing-skills` when installed, else the **Authoring a skill** playbook |
| A plan-mode / planning skill | `superpowers:writing-plans` when installed; poteto-mode's **Plan execution** playbook runs the result |
| Built-in babysit | poteto-mode's **Babysit** playbook |
