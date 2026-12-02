---
status: validated
scope: company
description: "What a CRM's numbers show that its fields do not say"
last-reviewed: 2026-12-02
tags: [skills]
related: []
---

# audit, the CRM patterns

Patterns any CRM can show, read at stop 0 of [[.claude/skills/audit/variants/crm.md]] and applied at its stops 1, 4, 5 and 7. Each one moves a number in a known direction.

- **Calendar sync logs every event as a meeting.** A CRM synced to the calendar records each event with a known contact, delivery sessions and internal calls included: meetings on deals are a minimum, meetings with client companies a maximum, and the gap between the two is the reliability.
- **Batch clean-ups move losses into the clean-up year.** Many deals closed lost on one day are dated by the clean-up, never by the moment each deal died: the cycle leaves them out and the win rate of that close year is not reliable.
- **Deals entered at signature shorten the won cycle.** A won deal created days before its close was typed in when it signed: the median won cycle is a minimum and the win rate a maximum.
- **Renamed default stages keep their ids.** A default stage relabelled by the team keeps its original id, so the history of a stage straddles two meanings: the report uses today's labels, and stop 1 asks what each renamed stage meant.
- **The source field copies the first contact's entry.** A deal's source is inherited from how its first contact entered the CRM, so an imported contact base reads as offline sources: the split says how records arrived, never how deals were won.
- **Titles carry seniority and function where the role fields are empty.** The seniority, role and buying-role fields are rarely filled and the job title usually is, so both are read from the title and what the rules miss is listed for a script fix.
- **The set probability of a stage against its measured rate.** A stage's probability is a setting typed once, and the share of deals entering the stage that were won is a measure: the gap goes to the report as a finding and the setting stays the team's to change.
- **Medians round half up.** Python's `round()` rounds a half to the even neighbour, so a whole-number median goes through `baseline.half_up`, and a hand recomputation lands on the same value.
