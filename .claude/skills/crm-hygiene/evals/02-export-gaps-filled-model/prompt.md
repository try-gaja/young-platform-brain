---
description: "An export checked against filled record pages: report written by script, the invalid email and the empty industry named, nothing written to the CRM before the ok"
tags: [form]
max_turns: 60
timeout_seconds: 900
allowed_tools: [Read, Write, Edit, Bash, Glob, Grep, Skill]
---

controlla che le aziende e i contatti aggiunti questa settimana abbiano tutti i campi mappati e corretti, l'export e' in 12-workspace/06-sources/raw/acme-crm-export.csv
