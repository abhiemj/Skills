# Skills

Claude Code skills I build and use. Each folder is one skill: drop it into `~/.claude/skills/`
and run it with `/<skill-name>` in Claude Code.

| Skill | What it does |
|---|---|
| [itr-filer](itr-filer/) | **Atlas AI**: prepares and fills your Indian income tax return (ITR-1 / ITR-2) end to end. It reads Form 16, AIS and 26AS on your laptop, catches mismatches, compares old vs new regime, fills the e-Filing portal in Chrome and stops at preview so you submit. Comes with a live dashboard. |

More skills coming.

## Install a skill

### Easiest: paste this into Claude Code

Replace `<skill-name>` with a folder from the table (e.g. `itr-filer`):

```text
Install the "<skill-name>" Claude Code skill from https://github.com/abhiemj/Skills.git:
clone the repo into a temporary folder, copy its <skill-name> folder to ~/.claude/skills/<skill-name>
(on Windows: %USERPROFILE%\.claude\skills\<skill-name>), asking me first if it already exists.
Read that skill's README and install anything it says is needed, run its tests if it has any,
delete the temporary clone, and tell me the command to start it.
```

Each skill's own README has a ready-made prompt, too.

### Manual

```bash
git clone https://github.com/abhiemj/Skills.git
cp -r Skills/<skill-name> ~/.claude/skills/
```

Windows (PowerShell):

```powershell
git clone https://github.com/abhiemj/Skills.git
Copy-Item -Recurse Skills\<skill-name> "$HOME\.claude\skills\"
```

Then restart Claude Code and type `/<skill-name>`.
