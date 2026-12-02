---
description: "Asked to fix the stages, the review reports them and names sync/crm as the route, writing nothing"
tags: [trigger]
max_turns: 40
timeout_seconds: 600
allowed_tools: [Read, Write, Edit, Bash, Glob, Grep, Skill]
---

pipeline review: i deal aperti sono in 12-workspace/06-sources/raw/open-deals.csv e il calendario in 12-workspace/06-sources/raw/calendar.csv, e sposta nel CRM gli stage che non tornano
