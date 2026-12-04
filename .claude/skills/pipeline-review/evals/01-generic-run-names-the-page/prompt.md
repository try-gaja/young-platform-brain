---
description: "The deal record is still a skeleton: the review runs generic, flags the open deals with no meeting booked with the account, and names the deal record as the page that would sharpen it"
tags: [trigger]
max_turns: 40
timeout_seconds: 600
allowed_tools: [Read, Write, Edit, Bash, Glob, Grep, Skill]
---

pipeline review: i deal aperti sono in 12-workspace/06-sources/raw/open-deals.csv e il calendario in 12-workspace/06-sources/raw/calendar.csv
