---
status: emergent
scope: company
description: "The command center panels, their sources and their caps"
last-reviewed: 2026-09-11
tags: [skills, contract]
related: []
---

# The command center

The specification of the panels `daily-brief` shows, their sources and their caps.

**The reader of this document is a skill, not a person.** So the panel table below is parsable and the prose that explains why a panel exists sits outside it. Every panel names one source the skill can actually read at the moment it runs, a filter, a cap and the condition that makes it silent.

**The test of the whole screen: the operator reads it once and knows what to do next.** A screen that has to be scrolled twice before the first action appears has failed, whatever it contains.

## 1. The panels

| # | Panel | Source | Filter | Cap | Silent when |
|---|---|---|---|---|---|
| 1 | Yesterday | the previous journal in `04-memory/sessions/{YYYY-MM}/` | its `## Session` blocks, `Done` and `Carries` | 3 lines plus one pointer | no journal before today |
| 2 | OKR | [[10-data/objectives.md]] | `Owner` equals the operator AND objective type `commitment` | 5 rows | no key result carries the operator |
| 3 | Inbox | `08-inbox/**` outside `archive/` | `[PROPOSED]` first, then `[APPROVED]`, each with its age in days | 5 rows | the queue holds only door files |
| 4 | Calls | the calendar connector, TODAY and YESTERDAY | the event has an organizer or an attendee outside the operator's own domain. Yesterday's are filtered again against `09-sources/call-summaries/{YYYY-MM}/` and only the UNPROCESSED ones print | 5 events today, 5 unprocessed | no event passes the filter on either day |
| 5 | Focus | computed from panels 1 to 4 plus claimed tickets | ordered by what unblocks what, never by time | 3 lines | every panel above is silent |
| 6 | Progress | the ticket folders of each project | moved in the last 7 days AND carrying a countable denominator | 3 rows | no project matches both |
| 7 | Commands | the desk rhythm file on today's `Day` value, plus the desk projects, plus what panel 5 named | `daily` always, the weekday token, and `fri-last` only on the last Friday of the month | 5 rows | `RHYTHM.md` is absent |

## 2. The rules that hold across every panel

1. **A panel with no source does not print, and one closing line names the ones that stayed silent.** A screen where most panels say nothing is unreadable, so the rule is stated here rather than assumed.
2. **Every number is produced by a command at print time.** Never carried from a session block, never restated from a `Carries` line. A count carried from a stale block can disagree with a live count of the same table declared in [[07-memory/CLAUDE.md]], and "at the cap" and "over the cap" are two different sentences to the reader.
3. **A bar needs a denominator somebody wrote down.** Panel 6 draws one because a ticket folder has a countable `Status:` field. Panel 2 does not, because `10-data/kpis/` holds telemetry weeklies and no key-result current value, so its state column says what the record knows instead of a percentage nobody recorded.
4. **Panel 4 carries two days and the second one is the point.** Today's booked calls answer what is coming. Yesterday's calls with no summary in `09-sources/call-summaries/` answer what was lost, and that half prints only when something is actually missing. A call that happened and was never processed is invisible to every other panel on this screen: the entity does not move, the CRM does not move, and nothing says so.
5. **Panel 1 reads session blocks and never a day close.** The heavy day close is deleted, so a day close is not something to wait for.
6. **The screen is in the operator's language.** It is chat output and not a file, so [[CLAUDE.md]] Formatting applies the other way round from the journal, which stays English.

## 3. The ratified example

An illustrative render. What this block fixes is the SHAPE; the counts inside it are not maintained here.

```markdown
# Giovedi 10 settembre 2026 - sessione 1

**IERI** - 7 sessioni, nessun day close

Hai chiuso 7 ticket in un giorno. Il repo e' andato su GitHub con
CODEOWNERS e branch protection, e i bundle hanno cominciato a committarsi da soli.

Tre cose ti sono rimaste dietro: 3 file distrutti dall'hard reset e mai
recuperati, index.md che aspetta reindex.py (due sessioni diverse l'hanno
chiesto), il Mistakes log a 25 righe su un cap di 25 con 2 righe gia' dovute
che non entrano.
-> 12-workspace/04-memory/sessions/2026-09/2026-09-09.md

**OKR** - i tuoi, 20 giorni alla revisione del 30/09

| Key result                       | Bersaglio     | Stato nel record |
|----------------------------------|---------------|------------------|
| Waitlist signups sul sito live   | 100+          | non tracciato    |
| Live build, partecipanti         | 50 su 4 build | non tracciato    |
| Inbound leads                    | 10            | non tracciato    |
| Agenti attivi in produzione      | 10            | non tracciato    |

Filtro: Owner = l'operatore e tipo commitment. Le altre 20 key result sono di
altri owner, oppure aspirational.

**INBOX** - 3, di cui 1 aspetta te

- [PROPOSED] due righe da un huddle interno, ferma dal 1 settembre. 9 giorni.
- [APPLIED] backtick-to-link e wiki-department-set, applicate ieri e non ancora
  archiviate

**OGGI IN CALENDARIO** - 1 evento su 14

16:00-17:00 Community Office Hours, "Think in
Data Objects: turning job posts into a dynamic TAM machine", Zoom.
Non hai ancora risposto all'invito.

Il brain aggiunge questo: hai 8 persone in 03-entities/people/network/ che
vengono da quella community, e una di loro ha commentato un tuo post
elogiando il percorso.

Gli altri 13 eventi sono i tuoi blocchi personali e non stampano.

**FOCUS OGGI**

1. Il ticket gia' claimato in questa sessione, il piu' urgente della
   giornata.
2. Il Mistakes log e' esattamente al cap. Finche' non lo dreni, ogni correzione
   di oggi non ha dove atterrare.
3. Un ticket blocca la chiusura del progetto e serve una persona diversa da
   te. Va chiesto, non fatto.

**AVANZAMENTO**

| Progetto                    |                    |                       |
|-----------------------------|--------------------|-----------------------|
| Website relaunch            | [#####...........] | 11/32 ticket, +7 ieri |
| Pricing review              | [##############..] | 19/21, 2 deferred     |

Ultimi 7 giorni, 89 righe di log.md: gtm 29, content 24, brain 24, product 4.

**COSA POSSO FARE ADESSO**

- /distil mistakes, drain the log, it is the one that unblocks the other two
- /research/meeting-prep, l'unica riga di RHYTHM.md che matcha giovedi
- Un progetto della scrivania: crm-cleanup (15 item fermi in attesa dei
  segmenti), hiring, partner-program
- /pipeline-review e' di lunedi, non oggi

Non stampano: nessuna call con un account, nessun [action] scaduto.
```

## 4. What the example is showing that a panel list cannot

- **Panel 1 synthesises, it does not copy.** Seven session blocks became three sentences plus three open threads. The blocks were written for the file; this is read at nine in the morning.
- **Panel 4 is where the brain earns the word.** The calendar gives an event. The repository gives the eight people in `03-entities/people/contacts/` who come from that community and the one who commented on a post. Neither source alone is worth printing.
- **Panel 5 names what BLOCKS, not what is urgent.** The Mistakes log sits at its cap, so every correction taken today has nowhere to land, which is why it outranks a ticket with more work in it.
- **Panel 7 offers commands and states what it is NOT offering, with the reason.** The `pipeline-review` line is there to say Monday, so the operator does not wonder whether it was forgotten.

## 5. The per-operator override

The order and the selection of panels come from `12-workspace/04-memory/command-center.md` when that file exists. This document is the default that file overrides, and it is what prints when it does not.

## References

- The skill that prints it: [[.claude/skills/daily-brief/SKILL.md]]
- The weekday table behind panel 7: the desk rhythm file
- The objectives behind panel 2: [[10-data/objectives.md]]
- The queue behind panel 3: [[08-inbox/CLAUDE.md]]
- The caps quoted in rule 2: [[07-memory/CLAUDE.md]]
- Skill contract: [[.claude/rules/skill-format.md]]
