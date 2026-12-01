# Skills

Claude Code skills I build and use. Each folder is one skill: drop it into `~/.claude/skills/`
and run it with `/<skill-name>` in Claude Code.

| Skill | What it does |
|---|---|
| [itr-filer](itr-filer/) | **Atlas AI**: prepares and fills your Indian income tax return (ITR-1 / ITR-2) end to end. It reads Form 16, AIS and 26AS on your laptop, catches mismatches, compares old vs new regime, fills the e-Filing portal in Chrome and stops at preview so you submit. Comes with a live dashboard. |

More skills coming.

## Install a skill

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
