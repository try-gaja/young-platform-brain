// The hooks themselves, through the engine, with the world beneath them mocked.
//
// A test's `on` registers beneath the plugin, where the rest of the world would
// be, so each one answers only the calls the mod actually makes and a call it
// does not answer throws, naming its event.
//
// Two shapes of answer, and the engine decides which: an event whose result is an
// object is answered with that object (`tool.call` takes `{ result }` or
// `{ deny }`, `skill.prompt` takes `{ text }`), a noun whose result is a bare
// value is answered with `{ value }`.
//
// `$.ui.ask` is NOT an event: it is a `tool.call` of `AskUserQuestion` drawn
// through `ui.render`. The branch that asks is covered by the `breaches` test in
// pure.test.ts, and the tests here keep the desk memory inside its caps so the
// open never reaches the dialog.

import { describe, expect, mock, test, tier } from 'claude-code/testing'

tier('user')

const UNDER_CAP = [
  'Caps: Mistakes log 25, Recent learnings 30.',
  '',
  '## Mistakes log',
  '| rule | trigger |',
  '| --- | --- |',
  '| a | b |',
].join('\n')

const NO_DRAINER = [
  'Caps: Active work 1.',
  '',
  '## Active work',
  '- one',
  '- two',
].join('\n')

describe('register', () => {
  test('a markdown write carrying an em-dash is refused, and the reason names the file', async ($, on) => {
    mock.store(on, {})
    on('fs.read', () => ({ value: 'an ordinary page' }))
    on('tool.call', () => ({ result: { ok: true } }))

    const denied = await $.tool.call({
      tool: 'Write',
      file_path: '02-wiki/03-gtm/page.md',
      content: 'the rule — and its reason',
    })
    expect(denied.deny).toContain('em-dash')
    expect(denied.deny).toContain('02-wiki/03-gtm/page.md')

    const allowed = await $.tool.call({
      tool: 'Write',
      file_path: '02-wiki/03-gtm/page.md',
      content: 'the rule, and its reason',
    })
    expect(allowed.deny).toBe(undefined)
  })

  test('a write outside markdown passes, dash and all', async ($, on) => {
    mock.store(on, {})
    on('tool.call', () => ({ result: { ok: true } }))

    const r = await $.tool.call({
      tool: 'Write',
      file_path: '.claude/hooks/sensor.sh',
      content: '# a — dash in a script',
    })
    expect(r.deny).toBe(undefined)
  })

  test('the open reads stop 4 and the first prompt carries it, the second does not', async ($, on) => {
    mock.store(on, {})
    on('fs.exists', ($$, e) => ({ value: !e.path.includes('hooks') }))
    on('fs.read', ($$, e) => {
      if (e.path.endsWith('USER.md')) return { value: '## How to talk to the operator\nplain sentences' }
      if (e.path.endsWith('04-memory/MEMORY.md')) return { value: UNDER_CAP }
      if (e.path.endsWith('07-memory/MEMORY.md')) return { value: '## Current state\nphase F4c' }
      if (e.path.endsWith('objectives.md')) return { value: '## North star\nthe brain ships' }
      if (e.path.endsWith('RHYTHM.md')) {
        return { value: '| Day | What |\n| --- | --- |\n| daily | Prep |' }
      }
      return { value: '## Session 1, 09:00, work\n**Status:** open' }
    })
    on('session.start', ($$, e) => ({ cwd: e.cwd }))
    const seen: string[][] = []
    on('prompt.submit', ($$, e) => {
      seen.push([...(e.context ?? [])])
      return { text: e.text }
    })

    await $.session.start({ surface: 'terminal', isInteractive: true, cwd: '/repo' })

    await $.prompt.submit({ text: 'apriamo il ticket 36', wait: false, origin: { kind: 'composer' } })
    expect(seen[0]?.length).toBe(1)
    expect(seen[0]?.[0]).toContain('How to talk to the operator')
    expect(seen[0]?.[0]).toContain('phase F4c')
    expect(seen[0]?.[0]).toContain('the brain ships')
    expect(seen[0]?.[0]).toContain('Session 1, 09:00, work')

    await $.prompt.submit({ text: 'continua', wait: false, origin: { kind: 'composer' } })
    expect(seen[1]?.length).toBe(0)
  })

  test('a section over its cap with no declared drainer is reported and never drained', async ($, on) => {
    mock.store(on, {})
    on('fs.exists', ($$, e) => ({ value: !e.path.includes('hooks') }))
    on('fs.read', ($$, e) =>
      e.path.endsWith('04-memory/MEMORY.md') ? { value: NO_DRAINER } : { value: '' },
    )
    on('session.start', ($$, e) => ({ cwd: e.cwd }))
    const said: string[] = []
    on('ui.toast', ($$, e) => {
      said.push(e.text)
      return { value: undefined }
    })

    await $.session.start({ surface: 'terminal', isInteractive: true, cwd: '/repo' })

    expect(said.join(' ')).toContain('active work 2/1')
    expect(said.join(' ')).toContain('No drainer declared')
  })

  test('a skill run is asked for its memory line, and a variant is resolved before the text', async ($, on) => {
    mock.store(on, {})
    on('fs.exists', () => ({ value: true }))
    on('fs.list', () => ({
      value: [
        { name: 'learning.md', kind: 'file', size: 10 },
        { name: 'mistakes.md', kind: 'file', size: 10 },
      ],
    }))
    on('fs.read', ($$, e) => {
      if (e.path.endsWith('mistakes.md')) return { value: '# the mistakes variant' }
      return { value: '# distil' }
    })
    on('session.messages', () => ({
      value: [{ role: 'user', text: 'drena il mistakes log', toolUses: [] }],
    }))
    on('model.classify', () => ({ value: 'mistakes' }))
    on('skill.prompt', ($$, e) => ({ text: `the body of ${e.skill}` }))

    const out = await $.skill.prompt({ skill: 'distil', text: '' })
    expect(out.text).toContain('VARIANT RESOLVED by brain-mods: `mistakes`')
    expect(out.text).toContain('# the mistakes variant')
    expect(out.text).toContain('leave one line in `.claude/skills/distil/memory.md`')
    expect(out.text).toContain('the body of distil')
  })

  test('a skill declaring no variants is left whole, and still owes its line', async ($, on) => {
    mock.store(on, {})
    on('fs.exists', () => ({ value: false }))
    on('fs.read', () => ({ value: '# query\n\nno variant table here' }))
    on('session.messages', () => ({ value: [] }))
    on('skill.prompt', ($$, e) => ({ text: `the body of ${e.skill}` }))

    const out = await $.skill.prompt({ skill: 'query', text: '' })
    expect(out.text).not.toContain('VARIANT RESOLVED')
    expect(out.text).toContain('leave one line in `.claude/skills/query/memory.md`')
  })

  test('a correction to a standing draft writes the pair, and nothing else does', async ($, on) => {
    mock.store(on, {})
    on('fs.exists', () => ({ value: false }))
    on('fs.read', () => {
      throw new Error('no file yet')
    })
    const written: { path: string; text: string }[] = []
    on('fs.write', ($$, e) => {
      written.push({ path: e.path, text: e.text })
      return { value: undefined }
    })
    on('ui.toast', () => ({ value: undefined }))
    on('session.messages', () => ({ value: [] }))
    on('skill.prompt', ($$, e) => ({ text: e.text }))
    on('prompt.submit', ($$, e) => ({ text: e.text }))
    on('turn.complete', ($$, e) => ({ text: e.answer }))

    await $.skill.prompt({ skill: 'outreach', text: 'draft it' })
    await $.turn.complete({
      answer: 'Ciao Marco, ho visto il vostro annuncio',
      durationMs: 10,
      isAborted: false,
      turnId: 't1',
      reason: 'answer',
    })

    // A prompt that is not a correction leaves the draft standing and writes nothing.
    await $.prompt.submit({ text: 'ottimo, mandala', wait: false, origin: { kind: 'composer' } })
    expect(written.length).toBe(0)

    await $.prompt.submit({ text: 'no, troppo lungo, riscrivi', wait: false, origin: { kind: 'composer' } })
    expect(written.length).toBe(1)
    expect(written[0]?.path).toContain('12-workspace/03-learning/outreach-deltas/')
    expect(written[0]?.path).toContain('-deltas.md')
    expect(written[0]?.text).toContain('**drafted** Ciao Marco, ho visto il vostro annuncio')
    expect(written[0]?.text).toContain('**corrected** no, troppo lungo, riscrivi')
  })
  test('a correction that leaves no row is said out loud, and one that leaves both is not', async ($, on) => {
    mock.store(on, {})
    const toasts: string[] = []
    on('ui.toast', ($$, e) => {
      toasts.push(typeof e === 'string' ? e : String((e as { text?: string }).text ?? ''))
      return { value: undefined }
    })
    on('fs.exists', () => ({ value: false }))
    on('fs.read', () => {
      throw new Error('no file yet')
    })
    on('fs.write', () => ({ value: undefined }))
    on('prompt.submit', ($$, e) => ({ text: e.text }))
    on('turn.complete', ($$, e) => ({ text: e.answer }))

    // One handler, because the hooks beneath the plugins register before the
    // test first calls `$`. What the turn wrote is the variable, not the hook.
    let wrote: unknown[] = []
    on('session.messages', () => ({ value: wrote }))

    // The turn wrote nothing at all.
    await $.prompt.submit({ text: 'no, sbagliato, rifai', wait: false, origin: { kind: 'composer' } })
    await $.turn.complete({
      answer: 'ok',
      durationMs: 10,
      isAborted: false,
      turnId: 't1',
      reason: 'answer',
    })
    expect(toasts.some((t) => t.includes('the row in the Mistakes log and'))).toBe(true)

    // A prompt that corrects nothing is never asked for a row.
    toasts.length = 0
    await $.prompt.submit({ text: 'ottimo, procedi', wait: false, origin: { kind: 'composer' } })
    await $.turn.complete({
      answer: 'ok',
      durationMs: 10,
      isAborted: false,
      turnId: 't2',
      reason: 'answer',
    })
    expect(toasts.length).toBe(0)

    // Both halves written, in two different messages of the same turn.
    // The turn APPENDS what it wrote: at the prompt the list is still what it was,
    // which is what the mark counts from.
    toasts.length = 0
    await $.prompt.submit({ text: 'no, sbagliato, rifai', wait: false, origin: { kind: 'composer' } })
    wrote = [
      {
        role: 'assistant',
        text: 'the row',
        toolUses: [{ tool: 'Edit', input: { file_path: '12-workspace/04-memory/MEMORY.md' } }],
      },
      {
        role: 'assistant',
        text: 'the case',
        toolUses: [
          {
            tool: 'Write',
            input: { file_path: '12-workspace/04-memory/archive/mistakes/2026-09.md' },
          },
        ],
      },
    ]
    await $.turn.complete({
      answer: 'ok',
      durationMs: 10,
      isAborted: false,
      turnId: 't3',
      reason: 'answer',
    })
    expect(toasts.length).toBe(0)
  })
})
