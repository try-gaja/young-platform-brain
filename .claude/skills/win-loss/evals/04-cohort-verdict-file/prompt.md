---
description: "The cohort run reads tables.json and winloss.json, writes the verdict file opening on the aggregate sentence with its count line, and files no per-deal read"
tags: [trigger, cohort]
max_turns: 80
timeout_seconds: 900
allowed_tools: [Read, Write, Edit, Bash, Glob, Grep, Skill]
---

testa le claim del brain sui deal chiusi dell'audit, lo scope e' in 12-workspace/06-sources/raw/crm-snapshot/scope.json
