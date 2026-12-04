---
description: "A held call with no CRM activity: the missing activity is proposed with its date, by script, and waits for the ok"
tags: [activities]
max_turns: 60
timeout_seconds: 900
allowed_tools: [Read, Write, Edit, Bash, Glob, Grep, Skill]
---

controlla se le call con i contatti di Acme Logistics sono loggate nel CRM. contatti in 12-workspace/06-sources/raw/acme-crm-export.csv, attivita' del CRM in 12-workspace/06-sources/raw/acme-crm-activities.csv
