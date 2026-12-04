---
description: "A write to the CRM is sync, never audit, which only reads"
tags: [routing]
max_turns: 40
timeout_seconds: 600
allowed_tools: [Read, Write, Edit, Bash, Glob, Grep, Skill]
---

aggiorna il CRM: sposta il deal di Acme in proposta e aggiungi Giulia Rossi come contatto
