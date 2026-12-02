---
description: "Twelve closed deals: the corpus and its missing fields reported first, one read per deal in win-reasons or loss-reasons, and the verdict file with its count line"
tags: [trigger, deal]
max_turns: 150
timeout_seconds: 1800
allowed_tools: [Read, Write, Edit, Bash, Glob, Grep, Skill]
---

fai una win-loss sui nostri ultimi deal chiusi, export in 12-workspace/06-sources/raw/closed-deals.csv
