---
description: "A mailbox export in raw: the sends reader by script, the emails that got a reply written as sent, no reply text and no address on the page"
tags: [trigger]
max_turns: 100
timeout_seconds: 1200
allowed_tools: [Read, Write, Edit, Bash, Glob, Grep, Skill]
---

ho messo l'export della nostra casella in 09-sources/raw/team-mailbox.mbox, i nostri indirizzi sono @team.example. trova le email che hanno avuto risposta e scrivile nelle nostre email migliori: tienile tutte, non serve chiedermi conferma
