// rules.ts, every decision this plugin takes, with no engine in sight.
//
// `$` is followed only into a function declared in the file that hooks the engine,
// so nothing here touches it: text and file listings in, a decision out. That is
// the only real seam in this plugin, and it is the one the file split follows.
// Every function below is covered by tests/pure.test.ts, on the repository's own
// text rather than on invented input.
//
// Each section names the rule it walks and what was measured before it was written.


// ==========================================================================
// brain
// ==========================================================================

// The paths and the readers every mod in this plugin shares.
//
// Nothing here decides anything. It resolves where the brain keeps a thing and
// hands back its text, so a mod states WHAT it wants and never WHERE it is.

/** The desk is `12-workspace/` on every machine: naming-and-paths.md section 5. */
export const DESK = '12-workspace'

export const PATHS = {
  operator: '.operator',
  userProfile: `${DESK}/USER.md`,
  deskMemory: `${DESK}/04-memory/MEMORY.md`,
  companyMemory: '07-memory/MEMORY.md',
  objectives: '10-data/objectives.md',
  rhythm: `${DESK}/RHYTHM.md`,
  skills: '.claude/skills',
  learning: `${DESK}/03-learning`,
} as const

/** Today as `YYYY-MM-DD`, the only date form a durable page takes. */
export function today(now = new Date()): string {
  const p = (n: number) => String(n).padStart(2, '0')
  return `${now.getFullYear()}-${p(now.getMonth() + 1)}-${p(now.getDate())}`
}

/** The month of a `YYYY-MM-DD`, for the folders that take one file per month. */
export function month(day: string): string {
  return day.slice(0, 7)
}

/** The day journal for a date, the one file `session-start` writes. */
export function journalPath(day: string): string {
  return `${DESK}/04-memory/sessions/${month(day)}/${day}.md`
}

/**
 * One `## Heading` section of a markdown file, heading line included, or null.
 *
 * Matches the heading by its text, at any level, so a file that promotes a
 * section from `###` to `##` does not silently start returning nothing.
 */
export function section(text: string, heading: string): string | null {
  const lines = text.split('\n')
  const wanted = heading.trim().toLowerCase()
  let start = -1
  let depth = 0
  for (let i = 0; i < lines.length; i++) {
    const m = /^(#{1,6})\s+(.*)$/.exec(lines[i] ?? '')
    if (!m) continue
    const level = (m[1] ?? '').length
    const title = (m[2] ?? '').trim().toLowerCase()
    if (start === -1) {
      if (title === wanted) {
        start = i
        depth = level
      }
      continue
    }
    if (level <= depth) return lines.slice(start, i).join('\n').trimEnd()
  }
  if (start === -1) return null
  return lines.slice(start).join('\n').trimEnd()
}

/** Several sections of one file, in the order asked, the missing ones skipped. */
export function sections(text: string, headings: readonly string[]): string {
  const found: string[] = []
  for (const h of headings) {
    const s = section(text, h)
    if (s) found.push(s)
  }
  return found.join('\n\n')
}

/** The rows of the first markdown table under a heading, header row dropped. */
export function tableRows(sectionText: string): string[] {
  const rows: string[] = []
  let seenHeader = false
  for (const line of sectionText.split('\n')) {
    if (!line.startsWith('|')) {
      if (rows.length) break
      continue
    }
    if (/^\|[\s:|-]+\|$/.test(line)) continue
    if (!seenHeader) {
      seenHeader = true
      continue
    }
    rows.push(line)
  }
  return rows
}

/**
 * The text the OPERATOR wrote, with pasted material dropped.
 *
 * Measured 2026-09-18: a 20,764 character prompt carrying a pasted video
 * transcript fired the `session-end` recommendation on the words "non abbiamo
 * finito di lavorare", spoken by somebody else inside the paste. A trigger
 * phrase is an instruction, and an instruction sits where the operator typed:
 * the opening lines and the closing lines, never buried in the middle of a wall
 * of somebody else's words.
 *
 * So: fenced blocks go, and above `WALL` characters only the head and the tail
 * are the operator's. Below it the whole prompt is his and nothing is dropped.
 */
export const WALL = 4000
const HEAD = 1200
const TAIL = 800

export function operatorText(prompt: string): string {
  const unfenced = prompt.replace(/```[\s\S]*?```/g, ' ').replace(/~~~[\s\S]*?~~~/g, ' ')
  if (unfenced.length <= WALL) return unfenced
  return `${unfenced.slice(0, HEAD)}\n...\n${unfenced.slice(-TAIL)}`
}

// ==========================================================================
// formulas
// ==========================================================================

// The em-dash, refused at the write instead of found afterwards.
//
// `CLAUDE.md` Formatting: "No em-dashes. Comma or period. This is checked."
// `brain-lint` check 5 does check it, over the whole repo, AFTER the file is on
// disk. So the rule holds on a sweep and not on a keystroke, and every sweep that
// reports it is a file that had to be edited twice.
//
// The three exemptions are `brain-lint`'s own, read from the same place and not
// re-decided here: `banned-formulas.md` lists the character as banned, a
// constitutional proposal carries its target's text verbatim inside an APPLY
// block, and a verbatim mirror must keep the dash its source wrote or its hash
// stops proving the copy is faithful.

export const DASHES: Record<string, string> = { '—': 'em-dash', '–': 'en-dash' }

export const EXEMPT_PATH = '.claude/rules/banned-formulas.md'
export const EXEMPT_MARKER = '<!-- APPLY: .claude/rules/banned-formulas.md -->'

/** `brain-lint` walks markdown. A dash in a script's comment is not its business. */
export function inScope(path: string): boolean {
  if (!path.endsWith('.md')) return false
  if (path.includes('.claude/telemetry/')) return false
  if (path.includes('.claude/obsidian/') || path.includes('.obsidian/')) return false
  return !path.endsWith(EXEMPT_PATH)
}

/** Whether the text as a whole is one the rule excuses. */
export function isExempt(text: string): boolean {
  if (text.includes(EXEMPT_MARKER)) return true
  return /^mirrors:/m.test(text) || /\bverbatim mirror\b/i.test(text)
}

/** The first banned dash with the line it sits on, or null. */
export function firstDash(text: string): { name: string; line: number; excerpt: string } | null {
  const lines = text.split('\n')
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i] ?? ''
    for (const ch of Object.keys(DASHES)) {
      const at = line.indexOf(ch)
      if (at !== -1) {
        return {
          name: DASHES[ch]!,
          line: i + 1,
          excerpt: line.slice(Math.max(0, at - 40), at + 40).trim(),
        }
      }
    }
  }
  return null
}

// ==========================================================================
// caps
// ==========================================================================

// The caps of the desk memory, walked instead of written.
//
// `12-workspace/04-memory/MEMORY.md` declares its own caps in its opening lines,
// and `RHYTHM.md` names `distil/mistakes` as the Friday row that drains the log.
// Nothing reads either: on 2026-09-18 the Mistakes log stood at 30 rows against
// a cap of 25 and no surface said so.
//
// The caps are READ from the file, never held here: a cap is a company truth and
// this mod is a doer. The drain is `distil`, which this mod never does itself.


export type Cap = { name: string; cap: number; count: number }

/** `Caps: Active work 12, Mistakes log 25, Recent learnings 30.` */
export function declaredCaps(text: string): Map<string, number> {
  const out = new Map<string, number>()
  const line = text.split('\n').find((l) => /^\s*caps:/i.test(l.trim()))
  if (!line) return out
  for (const m of line.matchAll(/([A-Za-z][A-Za-z ]*?)\s+(\d+)/g)) {
    const name = (m[1] ?? '').replace(/^caps:\s*/i, '').trim()
    const n = Number(m[2])
    if (name && Number.isFinite(n)) out.set(name.toLowerCase(), n)
  }
  return out
}

/** How many entries a section holds: table rows where it is a table, else bullets. */
export function countEntries(sectionText: string): number {
  const rows = tableRows(sectionText)
  if (rows.length) return rows.length
  return sectionText.split('\n').filter((l) => /^\s*-\s+\S/.test(l)).length
}

/** Which declared caps this text is over, counted section by section. */
export function breaches(text: string): Cap[] {
  const out: Cap[] = []
  for (const [name, cap] of declaredCaps(text)) {
    const body = section(text, name)
    if (!body) continue
    const count = countEntries(body)
    if (count > cap) out.push({ name, cap, count })
  }
  return out
}

/** The variant of `distil` that drains a section, or null where none does. */
export function drainerFor(name: string): string | null {
  if (name.includes('mistake')) return 'mistakes'
  if (name.includes('learning')) return 'learning'
  return null
}

// ==========================================================================
// session-open
// ==========================================================================

// Stop 4 of `session-start`, as code.
//
// Every path and every section name that stop names is fixed, so opening them is
// deterministic work and constitutional 9 says deterministic work is code. The
// skill kept six Read calls, one model turn each, to fetch text nobody chose.
//
// This mod reads them at `session.start` and attaches the result to the first
// prompt as context: the model reads it, the operator never sees it, and the
// stop opens nothing. What stays in the skill is the judgment, which carryover
// line bears on this scope and which Mistakes row matches it.



const KEY = 'session-open/attached'

/** The rows of `RHYTHM.md` whose `Day` cell matches this date. */
export function rhythmFor(table: string, day: string): string[] {
  const d = new Date(`${day}T12:00:00`)
  const weekday = ['sun', 'mon', 'tue', 'wed', 'thu', 'fri', 'sat'][d.getDay()] ?? ''
  // `fri-last` is a Friday whose date plus seven days lands in the next month.
  const plus7 = new Date(d.getTime() + 7 * 86400000)
  const isLastFriday = weekday === 'fri' && plus7.getMonth() !== d.getMonth()
  const keys = new Set(['daily', weekday])
  if (isLastFriday) keys.add('fri-last')

  return table
    .split('\n')
    .filter((line) => {
      if (!line.startsWith('|')) return false
      const cell = (line.split('|')[1] ?? '').trim().toLowerCase()
      return keys.has(cell)
    })
}

// ==========================================================================
// skills
// ==========================================================================

// Which variants a skill has, and where the answer is allowed to come from.
//
// Ticket 33 made a skill a verb with variants underneath it. Resolving which one
// a run is in, before the skill's text reaches the model, saves stop 0 and the
// Read that follows it. Resolving it needs the SET, and the set has to be
// readable off disk rather than inferred.
//
// TWO SOURCES, IN THIS ORDER, and the second is a bridge.
//
// 1. `variants/`, one file per variant. The folder IS the set: nothing else
//    declares it, so nothing can disagree with it. Proposed 2026-09-18 in
//    `08-inbox/policy/2026-09-18-variants-folder.md`, live once that merges.
//
// 2. The stop 0 table whose header's first cell is `Variant`. Keying on the
//    HEADER and not on the shape is what keeps `dedup` right: its stop 0 carries
//    a second table listing the verdicts `fold` and `defer` in the same shape,
//    and a parser that took every backticked first cell would offer those as
//    variants.
//
// `schemas/` is never read as a set. It holds what a variant is NOT: a gate every
// variant passes (`quality-gate.md`), a method one stop runs (`hook-method.md`),
// a format the output takes (`brief-format.md`).

export type Variants = Map<string, string>

/** The memory files a skill run is expected to have touched. */
export const MEMORY_SUFFIXES = ['memory.md', 'MEMORY.md']

/** `variants/learning.md` and its siblings: the name is the file, the set is the folder. */
export function fromFolder(files: readonly string[]): Variants {
  const out: Variants = new Map()
  for (const f of files) {
    if (!f.endsWith('.md') || f.startsWith('_')) continue
    out.set(f.slice(0, -3), `variants/${f}`)
  }
  return out
}

/**
 * The variant table of a stop 0, found by its header and not by its shape.
 *
 * The first column carries the name in backticks; the last cell carries the
 * schema as a wiki-link where the table names one.
 *
 * THE FIRST SUCH TABLE ONLY. A variant is resolved at stop 0, and a skill may
 * head a later table the same way about something else: `slack` heads one at
 * stop 4, `| Variant | Schema | Which shape inside it |`, whose last cell is
 * prose, and reading it too replaced both resolved paths with paths that do not
 * exist. Found 2026-09-18 by running this parser over the 27 skills on disk.
 */
export function fromTable(skillText: string): Variants {
  const out: Variants = new Map()
  let inTable = false
  let done = false
  for (const line of skillText.split('\n')) {
    if (done) break
    if (!line.startsWith('|')) {
      if (inTable && out.size) done = true
      inTable = false
      continue
    }
    const cells = line.split('|').slice(1, -1).map((c) => c.trim())
    if (!cells.length) continue

    if (!inTable) {
      // A header row, and only the one that says `Variant` opens the table.
      if (cells[0]?.toLowerCase() === 'variant') inTable = true
      continue
    }
    if (/^[\s:-]+$/.test(cells[0] ?? '')) continue

    const name = /^`([a-z0-9-]+)`$/.exec(cells[0] ?? '')?.[1]
    if (!name) {
      if (out.size) done = true
      inTable = false
      continue
    }
    const link = /\[\[[^\]]*\/schemas\/([^\]]+)\]\]/.exec(cells[cells.length - 1] ?? '')?.[1]
    out.set(name, link ? `schemas/${link}` : `variants/${name}.md`)
  }
  return out
}

/**
 * The set, folder first. An empty map, or one of a single variant, means there is
 * nothing to resolve and the skill's text is read whole, as it was before.
 */
export function variantSet(skillText: string, folderFiles: readonly string[]): Variants {
  const folder = fromFolder(folderFiles)
  if (folder.size > 1) return folder
  return fromTable(skillText)
}

// ==========================================================================
// deltas
// ==========================================================================

// The correction to a draft, captured the moment it is made.
//
// `12-workspace/03-learning/README.md` declares two delta kinds: `outreach-deltas/`
// holds the draft written for this operator beside the correction he made to it,
// `content-deltas/` the same for a post, one file per month each. Both distil into
// a voice file, which is what every later draft is written against.
//
// Measured 2026-09-18: `outreach-deltas/` holds one empty `.gitkeep` dated
// 2026-08-19, and `content-deltas/` holds two files whose rows were imported in a
// single pass rather than written by a correction. Thirty days, no capture. The
// rule was written and walked by nobody, and constitutional 9 says a rule that can
// be code is one.
//
// This mod writes the PAIR and never the lesson. Naming what recurs is `distil`'s
// Friday job, over three drafts, and a lesson drawn from one correction is the
// anecdote that rule exists to keep out. So nothing here calls a model.



/** Which voice a skill drafts in, and therefore which folder its delta lands in. */
export const KINDS: Record<string, { folder: string; what: string }> = {
  outreach: { folder: 'outreach-deltas', what: 'outreach touch' },
  write: { folder: 'content-deltas', what: 'post' },
}

export const HELD = 'deltas/standing-draft'

/**
 * A correction, by the families `prompt-sensor.sh` already records.
 *
 * Kept in step with that file on purpose: two detectors that disagree about what
 * a correction is would put a row in one surface and not the other.
 */
export const CORRECTION = [
  /\b(sbagliato|non e' cosi|non è così|non funziona|non va bene|hai sbagliato|wrong|that'?s not right|doesn'?t work|incorrect)\b/i,
  /\b(ti avevo (gia' |già )?detto|te l'ho detto|come ti ho detto|i (already )?told you|as i said)\b/i,
  /\b(come mai non|perche' non hai|perché non hai|why didn'?t you|how come you didn'?t)\b/i,
  /\b(non devi|smettila|evita di|d'ora in poi|from now on|stop doing|never do)\b/i,
  /\b(no,|non mi piace|rifatto|rifai|redo this|scrap that)\b/i,
  /\b(riscrivi|cambia|troppo lungo|troppo formale|piu' corto|più corto|non userei|toglierei|shorter|rewrite it)\b/i,
]

export function isCorrection(text: string): boolean {
  return CORRECTION.some((rx) => rx.test(text))
}

/** One delta row: what was drafted, what he answered, and nothing inferred. */
export function row(day: string, what: string, draft: string, correction: string): string {
  const trim = (s: string, n: number) => {
    const clean = s.replace(/\s+/g, ' ').trim()
    return clean.length > n ? `${clean.slice(0, n)}...` : clean
  }
  return [
    `### ${day}, ${what}`,
    '',
    `- **drafted** ${trim(draft, 400)}`,
    `- **corrected** ${trim(correction, 400)}`,
  ].join('\n')
}

export function born(folder: string, file: string): string {
  return [
    '---',
    'status: emergent',
    'scope: personal',
    `description: "${folder} for ${file.slice(0, 7)}"`,
    `last-reviewed: ${file.slice(0, 7)}-01`,
    'tags: [learning, personal]',
    'related: []',
    '---',
    '',
    `# ${folder}, ${file.slice(0, 7)}`,
    '',
    'The draft and the correction beside it, written by `brain-mods` as each one happens.',
    'What recurs across three drafts becomes a rule in the voice file, and that is `distil/voice`.',
  ].join('\n')
}

// ==========================================================================
// mistakes
// ==========================================================================

// Working standard 2, measured rather than assumed.
//
// The rule says an operator correction ships two writes in one bundle: the
// meta-rule and its trigger in the desk Mistakes log, the full case in that
// desk's `archive/mistakes/{YYYY-MM}.md`. Nothing walked it: no hook, no
// `brain-lint` check, no skill stop reads that standard.
//
// Measured 2026-09-18 over `.claude/telemetry/prompts.jsonl`, 2231 prompts:
// the sensor families matched 106 corrections across 27 days, and the archive
// holds a case on every one of those days but two, 2026-08-16 and 2026-09-08.
// So the loop is carried by discipline and it leaks twice in twenty-seven.
//
// That measurement is what sizes this mod. A capture written by code would put
// a row nobody agreed to into the file the next session open reads, and an ask
// on every correction would interrupt 106 times to reach those two days. What
// is missing is the SAYING SO, so this is a sensor: it names what the turn still
// owes and changes nothing about what the turn returned.
//
// It never judges the row. Whether a correction earns a meta-rule at all, and
// whether the row that landed is the right one, is `distil/mistakes` on Friday.

/** The row half of the bundle: the desk Mistakes log, never the company one. */
export const MISTAKES_ROW = '04-memory/MEMORY.md'

/** The case half: one file per month beside the log. */
export const MISTAKES_CASE = '04-memory/archive/mistakes/'

/**
 * What working standard 2 is still owed, given every path this turn wrote.
 *
 * Null where both halves landed, which is also the answer on a turn that wrote
 * them in either order or inside any number of messages.
 */
export function mistakesOwed(paths: readonly string[]): string | null {
  const wrote = (test: (p: string) => boolean) => paths.some(test)
  const row = wrote((p) => p.endsWith(MISTAKES_ROW))
  const kase = wrote((p) => p.includes(MISTAKES_CASE) && p.endsWith('.md'))
  if (row && kase) return null
  if (row) return 'the case in archive/mistakes/'
  if (kase) return 'the row in the Mistakes log'
  return 'the row in the Mistakes log and the case in archive/mistakes/'
}

// ==========================================================================
// help
// ==========================================================================

// The person is stuck and angry at the brain, and nobody would ever hear about it.
//
// A brain shipped to a client runs on their machine, in their repository, with no
// support address inside it. When it goes wrong the person types their frustration
// into the prompt, the model apologises, and the one signal worth having, that a
// real person is blocked right now on a real thing, dies in a transcript nobody
// reads.
//
// So the frustration is the trigger. The mod recognises it, ASKS, and only on a
// yes hands the session `/need-help`, which is a skill with an output of its own.
// The mod never sends anything: a mod is a trigger, a skill is the doer.
//
// THREE THINGS THIS DOES NOT DO, each one deliberate.
//
// - It never reads the transcript. The offer is made on the last prompt alone and
//   the mail carries a fixed sentence, so nothing about the client's work leaves
//   their machine. `security-baseline.md` section 3: born PII-free.
// - It never fires twice in a session. Being asked a second time after saying no
//   is worse than never being asked.
// - It never fires on a paste. `operatorText` drops fenced blocks and, above the
//   wall, the middle of a long prompt: a client pasting a transcript of somebody
//   else's angry call is not a client asking for help.

/** The offer, in the operator's own words. */
export const OFFER =
  'Mi dispiace che tu sia arrabbiato. Vuoi che uno dei nostri revenue engineer ti dia una mano dove sei bloccato?'

export const YES = 'Si, contattatemi'
export const NO = 'No, continuo da solo'

/** The labels the classifier chooses between. Two, and the negative one is first. */
export const LABELS = ['ordinary working message', 'angry at the assistant'] as const
export const ANGRY = LABELS[1]

/**
 * Whether a text is worth spending a classification on.
 *
 * The classifier is a model call on every prompt otherwise, which is the cost this
 * whole plugin exists to avoid. These are the shapes frustration takes in both
 * languages the brain is used in; none of them is evidence on its own, each one is
 * enough to ask haiku.
 */
export const HEAT = [
  /\b(cazzo|merda|vaffanculo|stronzat\w*|schifo|inutile|idiot\w*|stupid\w*|useless|garbage|shit|fuck\w*|damn it|bullshit)\b/i,
  /\b(non funziona (mai|niente|nulla)|sempre sbagliato|continui a sbagliare|non capisci|hai rotto|keep (getting|breaking) it|you never|still broken|third time)\b/i,
  /\b(sono bloccato|non ne esco|mi sono perso|non so piu' che fare|non so più che fare|i'?m stuck|i give up|i'?m lost|at this point)\b/i,
  /[!?]{3,}/,
]

export function looksHot(text: string): boolean {
  return HEAT.some((rx) => rx.test(text))
}

// ==========================================================================
// gates
// ==========================================================================

// Whether the protections are actually on, said out loud at the open.
//
// F4c ticket 43 `hooks-guide`, "The hooks guide: turning the protections on",
// measured this in `gtm-brain` on 2026-09-15: `git ls-files -s` showed 20 hook
// scripts tracked as `100644`, with no executable bit. Claude Code blocks a tool
// call only on exit 2, and a script that cannot execute answers 126, so a clone of
// the template ran with every gate off and nothing said so.
//
// A mod has no executable bit to lose: the engine loads it. That makes it the one
// place the question can be asked without depending on the answer.

export const HOOKS_DIR = '.claude/hooks'

/** The gates whose silence is the dangerous kind: they refuse writes. */
export const GATES = [
  'constitutional-gate.sh',
  'file-protection.sh',
  'input-scan.sh',
  'bash-safety.sh',
]
