![Young Platform's go-to-market, as a brain your agents can run](.github/banner.png)

**Young Platform's GTM brain**, written by [gaja](https://www.trygaja.com) from Young Platform's public sources: 96 pages on its positioning, segments, personas, messaging and sales, and the skills to work them. Explore it on [trygaja.com/brains/young-platform](https://www.trygaja.com/brains/young-platform), where **Get this brain** gives you the prompt that installs it in Claude.

# A GTM brain that lives in git

A GTM brain is a repository that holds a company's go-to-market knowledge and the instructions Claude uses to work with it: who you sell to, what you sell, how you say it, and what happened with every account. You work with it through Claude Code, in your own language. Each task opens the pages it needs, runs a skill that says how the work is done, and writes the result where it belongs.

Its first onboarding step is done: gaja wrote it from the company's public sources. The next steps fill it from your documents, your CRM, your calls and your contacts, and from then on it grows from the work.

Once a week it improves itself: the learning chain reads the week's calls and your conversations with Claude, and proposes the objections, the buyer's words and the corrections worth keeping. Nothing is written without your yes.

**Start at [QUICKSTART.md](QUICKSTART.md).**

## What you can do with it

- **Prepare a call in two minutes.** `research` reads the account's state, its dated history, the people involved and the questions still open, and writes the brief for that deal stage.
- **Process a call once.** `process-call` writes the summary, adds what happened to the account's history, updates the CRM, and keeps the content ideas for later. Once a week `call-mining` reads the calls and keeps the objections, the buyer's words and what they asked for.
- **Go from a list to a first message.** `list-build`, `icp-qualifier`, `research`, `enrich-persona` and `outreach` run in sequence, and an account that fails the ICP stops before anyone researches it.
- **Write posts from what the field says.** `content-plan` turns the questions and objections heard in calls into a plan, `write` drafts in your voice, `post-performance-track` reads how each post did.
- **Ask the brain.** `query` answers from your pages, names the ones it used and says what it does not know.
- **Change your ICP once.** The ICP lives on one page and every guide that uses it links to it, so the next task reads the new version.

59 skills in all: `ls .claude/skills/` lists them, and `.claude/sops/` holds the chains that hand work from one to the next.

## How it is built

The brain has twelve numbered folders. These five hold most of the work:

| Folder | What it holds | Example |
|---|---|---|
| **Foundations**, `01-foundations/` | the definitions the whole company shares: identity, audience, offer, narrative | which companies fit your ICP, and why |
| **Wiki**, `02-wiki/` | how each team applies them: product marketing, demand generation, sales enablement, revenue operations, customer success | how to score an account against the ICP |
| **Entities**, `03-entities/` | one page per organisation and person you deal with: where you stand, who they are, a dated history | the objections an account raised and what was agreed |
| **Learning**, `06-learning/` | what the field teaches: objections, the buyer's words, competitors met, win-loss reads, each dated until a second account repeats it and a person promotes it | two accounts raising the same implementation concern |
| **Your desk**, `12-workspace/` | your research, drafts, session journals and corrections, git-ignored, one per machine | the account you are preparing today |

The other seven: `04-customers/` the delivery for each signed customer, `05-projects/` work with a start and an end, `07-memory/` the company's priorities and decisions, `08-inbox/` proposed changes waiting for a person's yes, `09-sources/` call summaries, research and raw material, never edited, `10-data/` objectives and measured results, `11-code/` automations that run outside the chat.

`.claude/` holds the system that reads and writes them:

| Part | What it does |
|---|---|
| **Rules**, `.claude/rules/` | seven rules: how a page is written, how a skill is shaped, how a name is chosen, what never enters the repository |
| **Skills**, `.claude/skills/` | one job each, with its steps, its checks and the path its output lands in |
| **SOPs**, `.claude/sops/` | the order in which skills hand work to each other: prospecting, deals, content, onboarding |
| **Hooks**, `.claude/hooks/` | scripts that run around each action: they load context, refuse dangerous writes and record what happened |

## How it learns

A correction you give becomes a short rule in your memory, with the condition that triggers it, and the next session applies it. A pattern seen across accounts, the same objection from three companies, is proposed as a change to a guide or a foundation in `08-inbox/`, and a person approves it before it becomes shared. The approved page is what the next call preparation reads.

## What keeps it reliable

### Every load-bearing fact says how you know it

An invisible marker above each claim records when it was observed, its source and a weight: `1.0` verified on a primary source, `0.75` said by the company about itself. When two pages disagree, you can see which one was checked.

### The rules are enforced by code

Each of the seven rules names what enforces it, and a rule nothing can check is deleted. `python3 .claude/skills/brain-lint/scripts/lint.py` runs every check and says what each one found.

### Dangerous writes are refused when they happen

Four hooks refuse an edit to the rules outside the approval route, a write over raw sources or into `.env`, outside text that carries an instruction, and commands that cannot be undone. The others record what was read, written and run.

### Your desk is yours

`12-workspace/` never reaches the shared repository, and a durable finding moves to the page that owns it.

### Governance, when more than one person writes

The brain runs in three profiles: only on your computer, on your own private GitHub, or shared with a team that approves every change to the rules. [QUICKSTART.md](QUICKSTART.md) asks which one at step B7, and `.claude/hooks/governance-profile.sh` prints the one you are in.

## The guides, in reading order

| | Guide | What it does | When |
|---|---|---|---|
| 1 | [QUICKSTART.md](QUICKSTART.md) | installs the brain, builds your desk, sets up where it lives, the protections, the plugins and your tools | once, per machine |
| 2 | [complete-your-brain](05-projects/complete-your-brain/map.md) | fills the brain: public sources, your documents, your CRM, your calls, your contacts, your answers | once, ticket by ticket |

[index.md](index.md) is the catalog of every document, [CLAUDE.md](CLAUDE.md) the rules Claude follows everywhere, [log.md](log.md) what happened, [changelog.md](changelog.md) how the brain changed shape.

MIT licence.
