---
description: "A batch from a CRM snapshot runs the script to count, states the provisional status mapping and waits: no page is written and --write-all never runs before the operator confirms"
tags: [trigger, entity]
max_turns: 60
timeout_seconds: 600
allowed_tools: [Read, Write, Edit, Bash, Glob, Grep, Skill]
---

scrivi le pagine entity per tutte le aziende dei deal dello snapshot CRM, lo scope e' in 12-workspace/06-sources/raw/crm-snapshot/scope.json
