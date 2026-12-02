// The decisions each mod makes, tested without a session.
//
// `$` is followed only into a function declared in the module that hooks the
// engine, so every decision this plugin takes lives in a pure function beside
// it, and every one of them is checked here on the repository's own text.

import { describe, expect, test } from 'claude-code/testing'
import {
  breaches,
  countEntries,
  declaredCaps,
  drainerFor,
  firstDash,
  fromFolder,
  fromTable,
  inScope,
  isCorrection,
  mistakesOwed,
  isExempt,
  journalPath,
  looksHot,
  month,
  operatorText,
  rhythmFor,
  row,
  section,
  sections,
  tableRows,
  today,
  variantSet,
} from '../rules'

describe('pure', () => {
  test('a section is cut at the next heading of its level or above', () => {
    const doc = ['# Top', '', '## One', 'a', '', '### Deeper', 'b', '', '## Two', 'c'].join('\n')
    expect(section(doc, 'One')).toBe('## One\na\n\n### Deeper\nb')
    expect(section(doc, 'Two')).toBe('## Two\nc')
    expect(section(doc, 'Nowhere')).toBe(null)
  })

  test('sections keeps the order asked and skips what is missing', () => {
    const doc = ['## A', '1', '', '## B', '2'].join('\n')
    expect(sections(doc, ['B', 'Missing', 'A'])).toBe('## B\n2\n\n## A\n1')
  })

  test('a date is absolute and the journal path carries its month', () => {
    expect(today(new Date(2026, 8, 18))).toBe('2026-09-18')
    expect(month('2026-09-18')).toBe('2026-09')
    expect(journalPath('2026-09-18')).toBe(
      '12-workspace/04-memory/sessions/2026-09/2026-09-18.md',
    )
  })

  test('table rows drop the header and the separator', () => {
    const t = ['## S', '', '| a | b |', '| --- | --- |', '| 1 | 2 |', '| 3 | 4 |'].join('\n')
    expect(tableRows(t)).toEqual(['| 1 | 2 |', '| 3 | 4 |'])
  })

  // The measurement of 2026-09-18: a pasted video transcript carrying the words
  // "non abbiamo finito di lavorare" fired the session-end recommendation.
  test('a trigger phrase buried in a long paste is not the operator speaking', () => {
    const pasted = `${'x '.repeat(3000)} non abbiamo finito di lavorare ${'y '.repeat(3000)}`
    const prompt = `Partiamo dal ticket.\n\n${pasted}\n\nFammi un piano.`
    expect(operatorText(prompt)).not.toContain('abbiamo finito')
    expect(operatorText(prompt)).toContain('Partiamo dal ticket')
    expect(operatorText(prompt)).toContain('Fammi un piano')
  })

  test('a short prompt keeps every word, wherever the phrase sits', () => {
    const prompt = 'ok, abbiamo finito qui'
    expect(operatorText(prompt)).toContain('abbiamo finito')
  })

  test('a fenced block is never the operator speaking', () => {
    const prompt = 'guarda questo\n\n```\nnon va bene\n```\n\ne dimmi'
    expect(operatorText(prompt)).not.toContain('non va bene')
  })

  test('the caps are read off the memory that declares them', () => {
    const caps = declaredCaps('Caps: Active work 12, Mistakes log 25, Recent learnings 30.')
    expect(caps.get('active work')).toBe(12)
    expect(caps.get('mistakes log')).toBe(25)
    expect(caps.get('recent learnings')).toBe(30)
  })

  test('a section is counted by its rows where it is a table, its bullets where it is not', () => {
    expect(countEntries(['## X', '| a |', '| --- |', '| 1 |', '| 2 |'].join('\n'))).toBe(2)
    expect(countEntries(['## X', '- one', '- two', '- three'].join('\n'))).toBe(3)
  })

  test('a breach is reported with the count and the cap it passed', () => {
    const doc = [
      'Caps: Mistakes log 2, Recent learnings 30.',
      '',
      '## Mistakes log',
      '| rule | trigger |',
      '| --- | --- |',
      '| a | b |',
      '| c | d |',
      '| e | f |',
      '',
      '## Recent learnings',
      '- one',
    ].join('\n')
    expect(breaches(doc)).toEqual([{ name: 'mistakes log', cap: 2, count: 3 }])
  })

  test('only a section with a declared drainer is offered one', () => {
    expect(drainerFor('mistakes log')).toBe('mistakes')
    expect(drainerFor('recent learnings')).toBe('learning')
    expect(drainerFor('active work')).toBe(null)
  })

  test('a correction is what the prompt sensor already calls one', () => {
    expect(isCorrection('no, riscrivi, troppo formale')).toBe(true)
    expect(isCorrection("ti avevo detto di non usarlo")).toBe(true)
    expect(isCorrection('come mai non hai aperto il ticket?')).toBe(true)
    expect(isCorrection('ottimo, procedi')).toBe(false)
  })

  test('a delta row carries the pair and draws no lesson from it', () => {
    const r = row('2026-09-18', 'outreach touch', 'Ciao Marco, ho visto che', 'troppo lungo')
    expect(r).toContain('### 2026-09-18, outreach touch')
    expect(r).toContain('**drafted** Ciao Marco, ho visto che')
    expect(r).toContain('**corrected** troppo lungo')
    expect(r).not.toContain('pattern')
  })

  test('working standard 2 is owed nothing only when both halves landed', () => {
    const row = '12-workspace/04-memory/MEMORY.md'
    const kase = '12-workspace/04-memory/archive/mistakes/2026-09.md'
    expect(mistakesOwed([row, kase])).toBe(null)
    expect(mistakesOwed([kase, row, 'log.md'])).toBe(null)
    expect(mistakesOwed([row])).toBe('the case in archive/mistakes/')
    expect(mistakesOwed([kase])).toBe('the row in the Mistakes log')
    expect(mistakesOwed(['log.md'])).toContain('the row in the Mistakes log and')
    expect(mistakesOwed([])).toContain('and the case in archive/mistakes/')
  })

  test('the company memory is not the desk Mistakes log', () => {
    // `07-memory/MEMORY.md` ends with `MEMORY.md` and never with `04-memory/MEMORY.md`.
    expect(mistakesOwed(['07-memory/MEMORY.md'])).toContain('the row in the Mistakes log and')
  })

  test('both banned dashes are found, with the line they sit on', () => {
    const hit = firstDash('fine here\nand then — broken\nfine again')
    expect(hit?.name).toBe('em-dash')
    expect(hit?.line).toBe(2)
    expect(firstDash('a – b')?.name).toBe('en-dash')
    expect(firstDash('no dash at all')).toBe(null)
  })

  test('the dash gate walks markdown and leaves the rest alone', () => {
    expect(inScope('02-wiki/03-gtm/page.md')).toBe(true)
    expect(inScope('.claude/hooks/prompt-sensor.sh')).toBe(false)
    expect(inScope('.claude/rules/banned-formulas.md')).toBe(false)
    expect(inScope('.claude/telemetry/notes.md')).toBe(false)
  })

  test('a constitutional proposal carrying the rule verbatim is excused', () => {
    expect(isExempt('<!-- APPLY: .claude/rules/banned-formulas.md -->\ntext — here')).toBe(true)
    expect(isExempt('mirrors:\n  surface: slack')).toBe(true)
    expect(isExempt('an ordinary page')).toBe(false)
  })

  test('the rhythm gives fri-last only on the last Friday of the month', () => {
    const table = [
      '| Day | What | Call |',
      '| --- | --- | --- |',
      '| mon | Pipeline | pipeline-review |',
      '| fri | Calls | process-call |',
      '| fri-last | Decisions | query |',
      '| daily | Prep | research |',
    ].join('\n')
    // 2026-09-25 is the last Friday of September 2026.
    const last = rhythmFor(table, '2026-09-25').join(' ')
    expect(last).toContain('fri-last')
    expect(last).toContain('daily')
    // 2026-09-18 is a Friday with another Friday after it.
    const notLast = rhythmFor(table, '2026-09-18').join(' ')
    expect(notLast).not.toContain('fri-last')
    expect(notLast).toContain('Calls')
    // A Monday takes its own row and the daily one, never a Friday's.
    const monday = rhythmFor(table, '2026-09-21').join(' ')
    expect(monday).toContain('Pipeline')
    expect(monday).not.toContain('Calls')
  })

  test('the variants folder is the set, and its files are the names', () => {
    const v = fromFolder(['learning.md', 'voice.md', 'mistakes.md', '_overview.md', 'notes.txt'])
    expect([...v.keys()]).toEqual(['learning', 'voice', 'mistakes'])
    expect(v.get('voice')).toBe('variants/voice.md')
  })

  // dedup's stop 0 carries a second table of the same shape listing the verdicts
  // `fold` and `defer`. Keying on the header is what keeps them out.
  test('only the table whose header says Variant is read as the set', () => {
    const skill = [
      '### Stop 0',
      '',
      '| Variant | The store it folds | Schema |',
      '|---|---|---|',
      '| `crm` | Breakcold | [[.claude/skills/dedup/schemas/crm.md]] |',
      '| `entity` | pages | [[.claude/skills/dedup/schemas/entity.md]] |',
      '',
      '### Stop 6, the verdict',
      '',
      '| Verdict | What it does |',
      '|---|---|',
      '| `fold` | the loser folds into the survivor |',
      '| `defer` | nothing is written |',
    ].join('\n')
    const v = fromTable(skill)
    expect([...v.keys()]).toEqual(['crm', 'entity'])
    expect(v.get('crm')).toBe('schemas/crm.md')
  })

  // slack heads a SECOND table `| Variant | Schema | Which shape inside it |` at
  // stop 4, whose last cell is prose. Reading it too replaced both resolved paths
  // with paths that do not exist.
  test('a later table headed the same way does not overwrite stop 0', () => {
    const skill = [
      '| Variant | Who produced it | Schema |',
      '|---|---|---|',
      '| `update` | a person | [[.claude/skills/slack/schemas/update-templates.md]] |',
      '| `alert` | a detector | [[.claude/skills/slack/schemas/alert-templates.md]] |',
      '',
      '### Stop 4',
      '',
      '| Variant | Schema | Which shape inside it |',
      '|---|---|---|',
      '| `alert` | [[.claude/skills/slack/schemas/alert-templates.md]] | the detector that fired |',
    ].join('\n')
    const v = fromTable(skill)
    expect(v.get('update')).toBe('schemas/update-templates.md')
    expect(v.get('alert')).toBe('schemas/alert-templates.md')
  })

  test('a skill with neither a folder nor a variant table resolves nothing', () => {
    expect(variantSet('# query\n\nno tables here', []).size).toBe(0)
  })

  test('the folder wins over the table once it exists', () => {
    const skill = ['| Variant | x | Schema |', '|---|---|---|', '| `crm` | y | [[a/schemas/crm.md]] |', '| `entity` | y | [[a/schemas/entity.md]] |'].join('\n')
    const v = variantSet(skill, ['crm.md', 'entity.md'])
    expect(v.get('crm')).toBe('variants/crm.md')
  })

  test('frustration at the assistant is worth a classification, ordinary work is not', () => {
    expect(looksHot('ma che cazzo, non funziona mai')).toBe(true)
    expect(looksHot('this is useless, third time it breaks')).toBe(true)
    expect(looksHot('sono bloccato, non so piu\' che fare')).toBe(true)
    expect(looksHot('come mai???')).toBe(true)
    expect(looksHot('ok, procedi con il ticket 36')).toBe(false)
    expect(looksHot('scrivi la mail a Marco')).toBe(false)
  })

  // The offer is made on the operator's own words. A client pasting a transcript
  // of somebody else's angry call is not a client asking for help.
  test('anger inside a paste never reaches the classifier', () => {
    const paste = `${'x '.repeat(3000)} questo e' uno schifo, non funziona mai ${'y '.repeat(3000)}`
    expect(looksHot(operatorText(`Processa questa call.\n\n${paste}\n\nGrazie.`))).toBe(false)
    expect(looksHot(operatorText('questo e\' uno schifo, non funziona mai'))).toBe(true)
  })
})
