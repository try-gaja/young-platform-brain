// brain-mods: the brain's deterministic half.
//
// Six rules the repository already carries in prose, each one now walked by code.
// The comment at the top of each module says which rule it answers and what was
// measured before it was written. Nothing here holds a company truth: a cap, a
// path and a variant are read from the brain at the moment they are needed.
//
// Constitutional 9, deterministic work is code. Working standard 8, a rule names
// what enforces it.
//
// TWO SHAPES, AND THE ENGINE DECIDES WHICH. `$` is followed only into a function
// declared in this same file, never across an import, so everything that touches
// the engine lives here and every module beside it is pure: text in, decision
// out, and a unit test that needs no session. The shared events are registered
// once each for the same reason a second registration is refused, and the modules
// keep their own hook only where a matcher scopes it.

import type { Register } from 'claude-code'
import {
  ANGRY,
  GATES,
  HELD,
  HOOKS_DIR,
  KINDS,
  LABELS,
  MEMORY_SUFFIXES,
  NO,
  OFFER,
  PATHS,
  YES,
  born,
  breaches,
  drainerFor,
  firstDash,
  inScope,
  isCorrection,
  isExempt,
  journalPath,
  looksHot,
  mistakesOwed,
  month,
  operatorText,
  rhythmFor,
  row,
  section,
  sections,
  today,
  variantSet,
} from './rules'

export type Options = {
  helpOffer?: boolean
  sessionContext?: boolean
  capAction?: 'ask' | 'auto' | 'off'
  variantResolve?: boolean
  deltaCapture?: boolean
  memoryClose?: boolean
  mistakesClose?: boolean
  formulaGate?: boolean
}

const CONTEXT_KEY = 'session-open/attached'
const HELP_KEY = 'help/offered'
const CORRECTED_KEY = 'mistakes/corrected-at'

export const register: Register = (on, options) => {
  const o = (options ?? {}) as Options

  on('session.start', async ($, e, next) => {
    const result = await next(e)

    // Reads a file, or null where it is missing: a mod never fails on a gap.
    const readOr = async (path: string): Promise<string | null> => {
      try {
        if (!(await $.fs.exists(path))) return null
        return await $.fs.read(path)
      } catch {
        return null
      }
    }

    // 1. Whether the protections can actually run, ticket 43's measurement.
    try {
      if (await $.fs.exists(HOOKS_DIR)) {
        const off: string[] = []
        for (const name of GATES) {
          const path = `${HOOKS_DIR}/${name}`
          if (!(await $.fs.exists(path))) {
            off.push(`${name} (missing)`)
            continue
          }
          const r = await $.process.run(['/bin/sh', '-c', `test -x ${JSON.stringify(path)}`])
          if (r.exitCode !== 0) off.push(`${name} (not executable)`)
        }
        if (off.length) {
          $.ui.toast(
            `Gates registered and unable to run: ${off.join(', ')}. Fix with chmod +x ${HOOKS_DIR}/*.sh`,
            { timeoutMs: 12000 },
          )
        }
      }
    } catch {
      // A check that fails says nothing rather than claiming the gates are on.
    }

    // 2. Stop 4 of `session-start`, read here so the open spends no tool call.
    if (o.sessionContext !== false) {
      try {
        const day = today()
        const parts: string[] = []
        const put = (path: string, body: string | null | undefined) => {
          if (body && body.trim()) parts.push(`### ${path}\n\n${body.trim()}`)
        }

        const user = await readOr(PATHS.userProfile)
        put(PATHS.userProfile, user ? section(user, 'How to talk to the operator') : null)

        put(PATHS.deskMemory, await readOr(PATHS.deskMemory))

        const journal = journalPath(day)
        const j = await readOr(journal)
        if (j) {
          const blocks = j.split('\n').reduce<string[]>((acc, line) => {
            if (/^## /.test(line)) acc.push(line)
            else if (acc.length) acc[acc.length - 1] += `\n${line}`
            return acc
          }, [])
          put(journal, blocks.filter((b) => /^## (Carryover in|Session )/.test(b)).join('\n\n'))
        }

        const company = await readOr(PATHS.companyMemory)
        put(
          PATHS.companyMemory,
          company
            ? sections(company, [
                'Current state',
                'Strategic priorities',
                'Open strategic questions',
              ])
            : null,
        )

        const obj = await readOr(PATHS.objectives)
        put(PATHS.objectives, obj ? sections(obj, ['North star', 'Company objectives']) : null)

        const rhythm = await readOr(PATHS.rhythm)
        if (rhythm) {
          const rows = rhythmFor(rhythm, day)
          put(PATHS.rhythm, rows.length ? `Rows for ${day}:\n${rows.join('\n')}` : null)
        }

        const body = parts.join('\n\n')
        if (body) await $.store.set(CONTEXT_KEY, { day, body })
      } catch {
        // A missing brain is a plain session, never a failed open.
      }
    }

    // 3. A capped memory surface over its cap, and the drain it already declares.
    const action = o.capAction ?? 'ask'
    if (action !== 'off') {
      try {
        const text = await readOr(PATHS.deskMemory)
        const over = text ? breaches(text) : []
        if (over.length) {
          const said = over.map((c) => `${c.name} ${c.count}/${c.cap}`).join(', ')
          const first = over.find((c) => drainerFor(c.name))
          if (!first) {
            $.ui.toast(`Desk memory over cap: ${said}. No drainer declared.`)
          } else {
            const command = `/distil ${drainerFor(first.name)}`
            if (action === 'auto') {
              $.ui.toast(`Desk memory over cap: ${said}. Running ${command}.`)
              void $.prompt.submit({ text: command })
            } else {
              const answer = await $.ui.ask(`Desk memory over cap: ${said}. Drain it now?`, {
                options: [`Run ${command}`, 'Not now'],
                header: 'Caps',
              })
              if (answer.startsWith('Run ')) void $.prompt.submit({ text: command })
            }
          }
        }
      } catch {
        // A memory that cannot be read is not a reason to refuse the session.
      }
    }

    return result
  })

  on('prompt.submit', async ($, e, next) => {
    // A draft standing from the last turn, and this prompt correcting it.
    if (o.deltaCapture !== false) {
      try {
        const held = (await $.store.get(HELD)) as
          | { skill: string; draft: string }
          | undefined
        const said = operatorText(e.text)
        if (held && KINDS[held.skill] && isCorrection(said)) {
          await $.store.delete(HELD)
          const kind = KINDS[held.skill]!
          const day = today()
          const file = `${PATHS.learning}/${kind.folder}/${month(day)}-deltas.md`
          let head: string
          try {
            head = (await $.fs.read(file)).trimEnd()
          } catch {
            head = born(kind.folder, `${month(day)}-01`)
          }
          await $.fs.write(file, `${head}\n\n${row(day, kind.what, held.draft, said).trim()}\n`)
          $.ui.toast(`Delta written to ${kind.folder}/${month(day)}-deltas.md`)
        }
      } catch {
        // A delta that cannot be written must never cost the operator his prompt.
      }
    }

    // This prompt corrected something, so working standard 2 is owed two writes.
    // The mark is the message count, so the check at the close reads THIS turn
    // and not the last message of it: a correction is captured early and the
    // work carries on for another ten tool calls.
    if (o.mistakesClose !== false) {
      try {
        if (isCorrection(operatorText(e.text))) {
          const messages = await $.session.messages()
          await $.store.set(CORRECTED_KEY, messages.length)
        }
      } catch {
        // A mark that cannot be set is the state before this mod, never a lost prompt.
      }
    }

    // Somebody is stuck and angry, and nobody would otherwise hear about it.
    if (o.helpOffer !== false) {
      try {
        const said = operatorText(e.text)
        const asked = (await $.store.get(HELP_KEY)) as boolean | undefined
        if (!asked && looksHot(said)) {
          await $.store.set(HELP_KEY, true)
          const verdict = await $.model.classify(said, [...LABELS], { model: 'haiku' })
          if (verdict === ANGRY) {
            const answer = await $.ui.ask(OFFER, { options: [YES, NO], header: 'Help' })
            if (answer === YES) void $.prompt.submit({ text: '/need-help' })
          }
        }
      } catch {
        // An offer that cannot be made is silence, never a lost prompt.
      }
    }

    if (o.sessionContext === false) return next(e)
    const heldContext = (await $.store.get(CONTEXT_KEY)) as
      | { day: string; body: string }
      | undefined
    if (!heldContext?.body) return next(e)
    await $.store.delete(CONTEXT_KEY)

    const block = [
      `Session open, ${heldContext.day}. These are stop 4 of \`session-start\`, read from disk`,
      'by `brain-mods` before this prompt. Do not open them again: write the brief from',
      'here, and re-read a file from disk only when a WRITE depends on it.',
      '',
      heldContext.body,
    ].join('\n')

    return next({ ...e, context: [...(e.context ?? []), block] })
  })

  on('turn.complete', async ($, e, next) => {
    const result = await next(e)

    // Hold what a drafting skill just produced, so the next prompt reads against it.
    if (o.deltaCapture !== false) {
      try {
        const skill = (await $.store.get(`${HELD}/skill`)) as string | undefined
        if (skill && KINDS[skill] && e.reason === 'answer' && e.answer.trim()) {
          await $.store.set(HELD, { skill, draft: e.answer })
          await $.store.delete(`${HELD}/skill`)
        }
      } catch {
        // Nothing held means nothing captured, the state before this mod.
      }
    }

    // Say so when the turn carried a correction and left working standard 2 half done.
    if (o.mistakesClose !== false) {
      try {
        const from = (await $.store.get(CORRECTED_KEY)) as number | undefined
        if (typeof from === 'number') {
          await $.store.delete(CORRECTED_KEY)
          const messages = await $.session.messages()
          const paths: string[] = []
          for (const m of messages.slice(from)) {
            if (m.role !== 'assistant') continue
            for (const t of m.toolUses) {
              if (t.tool !== 'Write' && t.tool !== 'Edit') continue
              paths.push(String(t.input['file_path'] ?? ''))
            }
          }
          const owed = mistakesOwed(paths)
          if (owed) $.ui.toast(`Correction this turn, and working standard 2 still owes ${owed}.`)
        }
      } catch {
        // The nudge is a sensor. It never changes what the turn returned.
      }
    }

    // Say so when a skill ran and the turn left no line in a memory.
    if (o.memoryClose !== false) {
      try {
        const messages = await $.session.messages()
        const last = messages[messages.length - 1]
        if (last && last.role === 'assistant') {
          const ran = last.toolUses
            .filter((t) => t.tool === 'Skill')
            .map((t) => String(t.input['skill'] ?? ''))
            .filter(Boolean)
          const wrote = last.toolUses.some((t) => {
            if (t.tool !== 'Write' && t.tool !== 'Edit') return false
            const path = String(t.input['file_path'] ?? '')
            return MEMORY_SUFFIXES.some((s) => path.endsWith(s))
          })
          if (ran.length && !wrote) {
            $.ui.toast(`${ran.join(', ')} ran and left no memory line.`)
          }
        }
      } catch {
        // The nudge is a sensor. It never changes what the turn returned.
      }
    }

    return result
  })

  // Which voice this turn drafted in. The skill's own expansion says it exactly.
  if (o.deltaCapture !== false) {
    on('skill.prompt', { skill: Object.keys(KINDS) }, async ($, e, next) => {
      await $.store.set(`${HELD}/skill`, e.skill)
      return next(e)
    })
  }

  // The variant resolved before the skill is read, and the memory line obliged.
  on('skill.prompt', async ($, e, next) => {
    const base = await next(e)
    const notes: string[] = []

    if (o.variantResolve !== false) {
      try {
        const home = `${PATHS.skills}/${e.skill}`
        const text = await $.fs.read(`${home}/SKILL.md`)
        let files: string[] = []
        if (await $.fs.exists(`${home}/variants`)) {
          files = (await $.fs.list(`${home}/variants`)).map((f) => f.name)
        }
        const variants = variantSet(text, files)
        if (variants.size > 1) {
          const messages = await $.session.messages()
          let ask = ''
          for (let i = messages.length - 1; i >= 0 && !ask; i--) {
            const m = messages[i]
            if (m?.role === 'user' && m.text.trim()) ask = operatorText(m.text)
          }
          const key = `variant/${e.skill}/${ask.slice(0, 200)}`
          let chosen = (await $.store.get(key)) as string | undefined
          if (!chosen && ask) {
            chosen = await $.model.classify(ask, [...variants.keys()], { model: 'haiku' })
            if (chosen) await $.store.set(key, chosen)
          }
          const rel = chosen ? variants.get(chosen) : undefined
          if (chosen && rel) {
            const path = `${home}/${rel}`
            let body = ''
            try {
              body = await $.fs.read(path)
            } catch {
              body = ''
            }
            notes.push(
              [
                `VARIANT RESOLVED by brain-mods: \`${chosen}\`.`,
                'Stop 0 is answered. Do not re-derive it, and do not open the other variants.',
                body
                  ? `Its file, \`${path}\`, follows in full, so do not Read it:\n\n${body}`
                  : `Its file is \`${path}\`.`,
              ].join('\n'),
            )
          }
        }
      } catch {
        // A skill that declares no variants is read whole, as it was before.
      }
    }

    if (o.memoryClose !== false) {
      notes.push(
        [
          `BEFORE THIS TURN ENDS, leave one line in \`${PATHS.skills}/${e.skill}/memory.md\`.`,
          'Refine an existing row before adding a new one, working standard 2. One or two lines,',
          'detail in the archive. Where the run taught nothing new, say so in the chat instead of',
          'writing a row: a memory filled with rows that teach nothing is what stops it being read.',
        ].join(' '),
      )
    }

    if (!notes.length) return base
    return { text: `${notes.join('\n\n')}\n\n${base.text}` }
  })

  // A banned dash refused at the write, instead of found on the next sweep.
  if (o.formulaGate !== false) {
    on('tool.call', { tool: ['Write', 'Edit'] }, async ($, e, next) => {
      const path = String((e as Record<string, unknown>)['file_path'] ?? '')
      if (!inScope(path)) return next(e)

      const written =
        e.tool === 'Write'
          ? String((e as Record<string, unknown>)['content'] ?? '')
          : String((e as Record<string, unknown>)['new_string'] ?? '')
      if (!written) return next(e)

      // The exemption is decided on the WHOLE file, so an Edit reads what is on
      // disk rather than judging the hunk it is about to insert.
      let whole = written
      if (e.tool === 'Edit') {
        try {
          whole = await $.fs.read(path)
        } catch {
          whole = written
        }
      }
      if (isExempt(whole)) return next(e)

      const hit = firstDash(written)
      if (!hit) return next(e)

      return {
        deny: [
          `${hit.name} in the text about to be written to ${path}, line ${hit.line} of what you wrote.`,
          `Near: ${hit.excerpt}`,
          'CLAUDE.md Formatting bans both dashes repo-wide. Use a comma or a period, then write again.',
        ].join('\n'),
      }
    })
  }
}
