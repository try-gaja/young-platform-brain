---
status: emergent
scope: company
description: "From a computer without the brain to a brain at work"
last-reviewed: 2026-11-25
tags: [setup, navigation]
related: []
---

# Quickstart

From a computer without the brain to a brain that knows who you are and is ready to fill itself, in the Claude Desktop app. Claude does the work: you answer, click and, once or twice, sign in.

## Before you start

- **The Claude Desktop app**, from https://claude.com/download, signed in with a paid Claude plan: Pro, Max, Team or Enterprise. You work in its **Code** tab.
- **A GitHub account, when your brain's repository is private**: you sent your GitHub username to whoever shares the brain and accepted the invitation GitHub emailed you. No account yet: create one for free at https://github.com/signup, then send the username.
- **Worktree off, always.** In the Code tab, the row under the prompt box holds a **Worktree** button. It must be off before you send the first message of a session. When it is on, Claude works in a separate copy of the brain where your name and your desk are missing. The app remembers your choice: turn it off once, then glance at it each time you start a session.

## How to start

1. Download this file from the brain's repository on GitHub: open this file there and click **Download raw file**. It lands in your Downloads folder.
2. Open the Claude Desktop app, click **Code**, and start a session on your Downloads folder, with Worktree off.
3. Write: `Install the brain: follow QUICKSTART.md in my Downloads folder.`

Claude installs the brain (part A), then you open it in a new session, where Claude sets it up with you (part B). Part C, the tour, and part D, your tools, run whenever you ask for them.

**The brain is already on your computer?** Start a session on its folder in your Documents folder, `gtm-brain` or the brain named after your company, with Worktree off, and write: `Good morning Claude, let's start my onboarding.`

## Part A, Claude installs the brain

**For Claude.** You are running outside the brain, on a computer that does not have it yet, because the operator pointed you at this file. Run A1 to A4 in order. Say the quoted lines as written, without the quote marks, and add nothing around them. Run every command yourself. The operator answers and clicks: nothing else. When a command asks for permission, they click **Yes**.

The brain lives at `~/Documents/{repository}`, named after the repository A3 clones: `gtm-brain` for the template, the company's own name for a brain built for a company, `qomodo-brain` for Qomodo. Use that absolute path in every command, whatever folder this session opened in.

### A1. Hello

**Check.** `find ~/Documents -maxdepth 4 -path '*/.claude/skills/brain-fill' -type d`. Each path it prints is a brain already on this computer, the folder that holds that `.claude`. None: say the line below and go on. One or more: ask with AskUserQuestion "Is the brain you are installing one of these?", each folder's name an option and "No, a new one" the last; on a folder, that folder is `{repository}` and you go to A4; on "No, a new one", say the line below and go on, and A3 puts the new brain beside them.

**Say.**

> "Hi! I'm going to install your go-to-market brain on this computer. It takes about five minutes and I run every command. When I ask permission to run a command, click Yes, and if your computer asks whether Claude may open a folder, click OK."

### A2. Git and Python

**Check.** `git --version`, then `python3 --version` on a Mac or `py -3 --version` on Windows. Install only what fails.

**Write.**

- **Mac**: the first `git --version` offers the command line developer tools. The operator clicks **Install**, and they bring both git and Python.
- **Windows**: `winget install --id Git.Git -e --source winget` and `winget install --id Python.Python.3.12 -e --source winget`. Where winget is missing, the installers of https://git-scm.com/downloads and https://www.python.org/downloads/, with **Add python.exe to PATH** ticked.

Windows needs the app restart of A4 after an install.

### A3. Get the brain

**A brain named in the request is public.** When the operator's message names a repository of `try-gaja`, as the prompt of trygaja.com/brains does, skip the question and the GitHub account: run `GIT_TERMINAL_PROMPT=0 git clone -c core.longpaths=true https://github.com/try-gaja/{repository}.git ~/Documents/{repository}`, then go to **Then, for every brain**.

**Ask**, with AskUserQuestion, when the request names none: "Which brain are you installing?"

- **"The brain built for my company"**: the private repository in `try-gaja` the operator was invited to. Run steps 1 to 4.
- **"The template, to build my own"**: `try-gaja/gtm-brain`. Run `GIT_TERMINAL_PROMPT=0 git clone -c core.longpaths=true https://github.com/try-gaja/gtm-brain.git ~/Documents/gtm-brain`. When it fails, the template is private: run steps 1 and 2, then `gh repo clone try-gaja/gtm-brain ~/Documents/gtm-brain -- -c core.longpaths=true`.

1. **The GitHub command line.** `gh --version` or `~/.local/bin/gh --version` prints a version. When both fail, on a Mac install it in the operator's home, which needs no password:

        TAG=$(curl -sI https://github.com/cli/cli/releases/latest | awk -F/ 'tolower($1) ~ /^location:/ {print $NF}' | tr -d '\r')
        V=${TAG#v}; A=$(uname -m | sed 's/x86_64/amd64/')
        mkdir -p ~/.local/bin ~/.local/gh && cd ~/.local/gh
        curl -sL -o gh.zip "https://github.com/cli/cli/releases/download/$TAG/gh_${V}_macOS_${A}.zip"
        unzip -q -o gh.zip && ln -sf ~/.local/gh/gh_${V}_macOS_${A}/bin/gh ~/.local/bin/gh
        grep -q '.local/bin' ~/.zshrc 2>/dev/null || echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc

   On Windows, `winget install --id GitHub.cli -e --source winget`. From here on, call `gh` by its full path when the short name is not found.
2. **Sign in to GitHub.** `gh auth status` names an account, or start the sign-in in the background, so its code can be read while it waits:

        nohup gh auth login --web -h github.com -p https < /dev/null > /tmp/gh-login.txt 2>&1 &

   Read `/tmp/gh-login.txt`, which prints a one-time code, then say:

   > "Open https://github.com/login/device in your browser, paste this code: {code}, then click Continue and Authorize GitHub. Tell me when the page says you're done."

   Then `gh auth setup-git`, so git signs in through it.
3. **Find the brain.** `gh repo list try-gaja --limit 200 --json name --jq '.[].name'`, keeping the names that end in `-brain` other than `gtm-brain`. One name: that is the brain. Several: ask which with AskUserQuestion, the operator typing it when there are more than four. None: the invitation is not accepted yet, so say "Open the email GitHub sent you about try-gaja, click Accept invitation, and tell me when it's done.", then list again.
4. **Clone it.** `gh repo clone try-gaja/{repository} ~/Documents/{repository} -- -c core.longpaths=true`.

**Every clone sets `core.longpaths`.** Git on Windows refuses a path longer than 260 characters, which a brain inside a deep folder reaches; the setting lives in that brain's own Git config and changes nothing on a Mac.

**Then, for every brain.** `git -C ~/Documents/{repository} remote rename origin template`: the brain is the operator's from now on, and a save must never pull changes from the repository it came from or send its work there.

**Prove.** `git -C ~/Documents/{repository} log --oneline -1` prints a commit, and `git -C ~/Documents/{repository} remote -v` shows `template` and no `origin`.

### A4. Open it

**Say**, adding "quit the app with Cmd+Q, or close it on Windows, and reopen it, then" before "press" when A2 installed something:

> "Done, the brain is on your computer! Now open it in a new session: press Cmd+N on a Mac or Ctrl+N on Windows, choose the folder {repository} in your Documents, and check that the Worktree button under the prompt box is off. Then paste this: `Good morning Claude, let's start my onboarding.` See you there!"

## Part B, with Claude

**For Claude.** You are here because `.operator` is missing at the root of the repository, whatever the operator's first message was: a greeting, a question or a task. Start B1 at once, without asking them to type a command or open a file. Part B runs in this one conversation, in English, and the operator can switch the language at B10. Every phase runs the same way:

1. **Say the quoted lines as written**, without the quote marks, filling only the `{braces}`. Add nothing technical around them: no command, no command output, no line number, unless something failed. One phase per message, unless the phase says to go straight on.
2. **Narrate before you act.** Before a check, a search or a read, say in one plain line what you are about to do and why.
3. **Choices are clicks.** A question with proposed answers is asked with AskUserQuestion: the proposals are the options, and the operator can always type their own.
4. **Our team as an option.** Where the step is work our team sets up for companies, the repository, the protections, the plugins, the tools, one option offers it in the operator's own voice: "I'd like the gaja team's support". Chosen, run [[.claude/skills/need-help/SKILL.md]] with the phase as the step: it shows the support request, sends it from the operator's mail connected at B6 on their ok, and prints the address to write to when no mail is connected. Then go on to the next phase. **Never on a personal question**: the name, the role, the language.
5. **Link what you write.** Every file you write is named as a link the operator can click to open.
6. **Run every command yourself.** Ask the operator only for what only they can do: an answer, a click, a sign-in in the browser.
7. **Check before you ask.** When a phase's check already passes, say nothing about it and move to the next phase.
8. **One conversation.** Never ask the operator to restart the app or open a new conversation during part B, except when B1 finds a worktree.
9. **A refusal that names Python stops the onboarding**, once the protections of B8 are on. Give the operator the Python line of A2 for their computer, the restart of A4, then "Good morning Claude" in a new session.

### B1. Welcome

**Check.** `pwd` does not contain `/.claude/worktrees/`. When it does, the session runs in a copy of the brain: say the worktree line and stop.

**Say**, only when the check fails:

> "One second before we start: this session runs in a copy of the brain, not in the brain itself, so your desk would stay in that copy. Close this session, start a new one on the gtm-brain folder with the Worktree button under the prompt box turned off, and write Good morning Claude again."

**Say**, and go straight on to the question of B2 in the same message:

> "Good morning, and welcome to your go-to-market brain! Let's set you up: about fifteen minutes, all in this conversation, and I run every command. You answer and click when I ask. We run the setup in English; at the end you can switch me to any language you like."

### B2. Your name

**Check.** `cat .operator` prints one line.

**Say**, asking it with AskUserQuestion, the first option the operator's first name in lowercase, read with `git config user.name`:

> "First question: what should the brain call you? One word, lowercase, for example `{their first name, lowercase}`."

**Write.** The word, one line, into `.operator` at the root of the repository. It never leaves this machine.

**Prove.** `cat .operator` prints the word, and `git status --short` does not list `.operator`. Then say, and go straight on to B3:

> "Nice to meet you, {Name}. From now on every session opens knowing who it is working with."

### B3. You and your quarter

**Check.** `12-workspace/USER.md` exists with a `## Role` section.

**Say**, then ask both questions in one AskUserQuestion call:

> "Two questions, then I build your desk on my own."

1. "What is your role?" Founder or CEO, Head of Sales or Account Executive, SDR or BDR, Marketing, Revenue operations.
2. "What is the company chasing this quarter? These are examples: pick the closest, or write your own." Several answers allowed. Where [[07-memory/MEMORY.md]] already holds a current state, the options are read off it and the pages of `01-foundations/`; otherwise: hit this quarter's number, build next quarter's pipeline, open a new segment.

**Write.** The answers to question 2, one line each, into the `## Strategic priorities` of [[07-memory/MEMORY.md]], the operator as their source. Every session reads them.

**Say**, with the file as a link:

> "I've saved your goals in {the link}, which every session reads, so the work I do points at them. They are a starting point: once your tools are connected I'll ask you about them, and you can change them whenever you like."


### B4. Your desk

**Check.** `12-workspace/04-memory/MEMORY.md`, `12-workspace/01-workstreams/gtm/README.md` and `12-workspace/RHYTHM.md` exist.

**Say.**

> "Now I'm building your desk: your corner of the brain, the same shape as the company's brain, but yours alone. It stays on this computer and nobody else writes in it."

**Write**, with no question and only what is missing, each file with the frontmatter every page carries, `scope: personal`. **Narrate as you build**: after each write below, one line in chat saying what the file does for the operator, with its link, so they can open it and see how the brain works. "Your profile, the first file every session reads: {link}." Any question that comes up is a card, rule 3.

1. **The folders.** `12-workspace/01-workstreams`, `02-projects`, `03-learning`, `04-memory/sessions`, `04-memory/archive`, `05-inbox`, `06-sources/raw` and `06-sources/research`.
2. **`12-workspace/USER.md`**, the profile every session reads first:

        # USER, {the word in .operator}

        ## Role
        {the role}

        ## How to talk to the operator
        - Language: English

3. **`12-workspace/04-memory/MEMORY.md`**, the operator's memory:

        # MEMORY, {the word in .operator}

        ## Active work
        - {one line per answer to question 2 of B3}

        ## Mistakes log
        | Meta-rule | Trigger |
        | --- | --- |

        ## Recent learnings

4. **The gtm workbench**, `12-workspace/01-workstreams/gtm/`, with a `README.md` holding its purpose in one line and its folders with what each holds: `01-knowledge/` (the voice file and the operator's own material), `02-prospecting/lists/` (working lists before qualification), `02-prospecting/campaigns/` (one file per outbound campaign, with its result), `02-prospecting/accounts/{slug}/` (one folder per account under outreach: `pov.md` the research on the company, `enrichment.md` the people, `outreach-log.md` the messages), `03-pipeline/{slug}/` (the accounts that booked a first call), `04-artifacts/` (what serves many accounts: collateral, the `pipeline-review` reports as `{YYYY-MM-DD}-pipeline-review.md`), `05-archive/`. The README states the promotion: when an account books its first call, its whole folder moves from `02-prospecting/accounts/` to `03-pipeline/`, and at signature it leaves the desk for `04-customers/`.
5. **`12-workspace/RHYTHM.md`**, the week, read by a machine: `Day` takes `mon tue wed thu fri sat sun` or `daily`, and `Call` is the exact skill name, or the name of a chain in `.claude/sops/`.

        | Day | What | Call |
        |---|---|---|
        | daily | Prepare today's calls | `research/meeting-prep` |
        | mon | Review the pipeline | `pipeline-review` |
        | fri | Check that every call of the week is processed | `process-call` |
        | fri | Make the brain learn from the week: the calls, the conversations, what recurred | `learning-chain` |
        | fri | Check the brain | `brain-lint` |

6. **Today's journal**, `12-workspace/04-memory/sessions/{YYYY-MM}/{YYYY-MM-DD}.md`, from the template in the Output of [[.claude/skills/session-start/SKILL.md]], then claim this conversation's block with `.claude/skills/session-start/scripts/claim-session.sh onboarding`.

**Prove.** Every file above exists, and `git check-ignore -v 12-workspace/USER.md` prints the `.gitignore` line that keeps the desk off GitHub. Then say:

> "Your desk is ready: {the links}. It fills in as we work: each time you correct me, the correction lands in your memory, so I don't make the same mistake twice."

### B5. The research tools

**Check.** Ask the operator to type `/mcp`. It passes when `exa` and `firecrawl` show **Connected**, and `claude plugin list` shows `playwright` enabled.

**Say.**

> "To fill your brain I read your website, your LinkedIn page and your competitors' sites. Three tools do it: Exa finds pages, Firecrawl reads them, and a real browser opens the ones built in JavaScript. Firecrawl also reads the LinkedIn ID of every person and company the brain records, so each one keeps a single record however its name is spelled. Exa and Firecrawl have a free allowance, Firecrawl's is 1,000 credits a month, and connect with a browser login, no key."

**Write.** The operator does this, one step at a time: approve `exa` and `firecrawl` if the app asks whether to trust this project's servers, then `/mcp`, select `exa`, authenticate in the browser, the same for `firecrawl`. Claude runs `claude plugin marketplace add anthropics/claude-plugins-official` and `claude plugin install playwright@claude-plugins-official --scope project`.

**Prove.** Search the company name with Exa and show the first result, read the company's LinkedIn ID with Firecrawl as [[.claude/tools/connections.md]] says and show it, and open the company's home page in the browser and show its first headline. Fill the Search provider, Scraper and Browser rows of [[.claude/tools/connections.md]]: the vendor, the route and `connected`.

### B6. Your mail

**Check.** A mail connector answers in this session: the Gmail connector of claude.ai, or the connector of the operator's other mail, returns the subject of the operator's latest email. When it does, fill the Mail row of [[.claude/tools/connections.md]] with the vendor, `claude.ai connector` and `connected`, and move to B7 without a word, as rule 7 says.

**Say**, only when the check fails:

> "One more connection: your mail. When you ask the gaja team for support from inside the brain, I write the request, show it to you and send it from your mailbox once you say yes. Later the brain reads your contacts and drafts your outreach there. Gmail connects to Claude from its settings, with your Google login and no key."

**Ask**, with AskUserQuestion: "Which mail do you use?" The options: Gmail, another mail, not now.

**Write.** On Gmail, the operator does this, one step at a time: in the Claude app, Settings, Connectors, Gmail, Connect, and the Google sign-in in the browser; then **+** next to the prompt box, and Gmail turned on for this session. When the prove below still finds no connector, Gmail is ready for the next session: go on to B7. On another mail, the six steps of part D for the Mail role. On not now, go on to B7: a support request then ends with the address to write to.

**Prove.** Show the subject of the latest email in the inbox, written nowhere, then fill the Mail row of [[.claude/tools/connections.md]] as in the check.

### B7. Where your brain lives

**Check.** `.claude/hooks/governance-profile.sh` prints the profile.

**Ask**, with AskUserQuestion: "Where should your brain live?"

- **"Only on this computer"**: nothing to set up. A change to the brain's rules is a proposal in `08-inbox/policy/` that the operator applies at their terminal with `.claude/hooks/apply-constitutional.sh 08-inbox/policy/{the file}.md`.
- **"On my own private GitHub"**: the operator creates an empty private repository on GitHub, no README, licence or `.gitignore`, and pastes its address. Claude runs `git remote add origin {address}` and `git push -u origin main`.
- **"Shared with my team, with approvals"**: the repository above, then: copy `.github/CODEOWNERS.example` to `.github/CODEOWNERS` with the team's name and commit it; on GitHub, a branch rule on `main` that requires a pull request and a code owner's review and blocks force pushes (a private repository needs a paid GitHub plan); in Slack, `/github subscribe {org}/{repo} pulls`, typed as plain text.
- **The help option** of rule 4.

**Prove.** `.claude/hooks/governance-profile.sh` prints `local-solo`, `remote-solo` or `governed-multiplayer`, as chosen.

### B8. The protections

**Check.** `.claude/settings.json` holds a `hooks` key.

**Ask**, with AskUserQuestion: "The brain has protections that stop an edit to its rules, refuse an API key written into a file and record every change. Shall I turn them on?" The options: turn them on, not now, and the help option.

**Write**, on a yes:

1. `python3 -c "import sys; print(sys.version_info[0])"` prints `3`, then `.claude/hooks/prove-python-resolver.sh` passes. On Windows, Settings, Apps, Advanced app settings, App execution aliases: `python.exe` and `python3.exe` off.
2. `chmod +x .claude/hooks/*.sh .claude/hooks/*.py`.
3. The `hooks` key of `.claude/hooks/settings.hooks.json` merged into `.claude/settings.json`, every other key untouched. The app reads the change by itself and a new session loads it in any case: never ask the operator to reload anything.

**Prove.** `printf '%s' '{"tool_input":{"file_path":"CLAUDE.md"}}' | .claude/hooks/constitutional-gate.sh; echo "exit $?"` prints `BLOCKED` and `exit 2`.

### B9. The plugins

**Ask**, with AskUserQuestion: "Do you want me to install the plugins that help you get the most from Claude?" The options: install the recommended ones, show me the list first, not now, and the help option.

**Write.** The list is the README of https://github.com/pietroacerbis/claude-code-daily, read at this step: each tool with what it gives, its install line and what it costs on every message. Offer only the tools a skill of this brain names, each found with `grep -rli '{tool}' .claude/skills .claude/tools/connections.md`: a tool no skill uses, video or code tools among them, stays out of the question. Install the ones chosen with their own line, `--scope local` for a plugin, then `claude plugin details {name}` shows its always-on cost.

**Prove.** `claude plugin list` shows them enabled.

### B10. Your language

**Say**, then ask with AskUserQuestion, the options English, Italian, French, Spanish, German:

> "That's the setup done, welcome to your brain! Which language do you want me to talk to you in from now on? The brain's files stay in English whatever you choose, and you can change it again at any moment, just by asking."

**Write.** The `Language:` line under `## How to talk to the operator` in `12-workspace/USER.md`, and answer in that language from the next message.

### B11. What next

**Say**, in the new language, then ask with AskUserQuestion:

> "One habit to keep: when you stop, write That's all for today, and I close the session and save your work. Now, what would you like to do?"

- **"Complete my brain"**: open [[05-projects/complete-your-brain/map.md]] at its first ticket that is not ✅, say in one line what that ticket fills, and ask: "Shall I go and find the information and fill these pages for you?" On a yes, run the ticket's brief.
- **"Show me how it works first"**: part C, from stop 0.
- **"I'd like to talk with the gaja team"**: say what gaja builds with a team, the tickets of the map still open, from the company's documents, CRM, calls and contacts, then run [[.claude/skills/need-help/SKILL.md]] as rule 4 says, the step being the tickets still open.

## Part C, the tour

**For Claude.** The tour shows what the brain lets the operator do, each page with the work it makes possible. One stop per message, every stop in three moves:

1. **Three bullets in chat** on the page the stop opens: what it holds, read from the page itself; how it works; why it matters for the operator's work. Then the page as a link, to check it. The bullets come first, because most people will not read the page.
2. **One skill and one use case**, written for this company from its own pages: what the operator would type, and what comes back. When the skill cannot run yet, the table "What the prospecting skills can run on" of the step report says what it lacks: name the ticket of [[05-projects/complete-your-brain/map.md]] that fills it.
3. **The close**: "Tell me when you're done. Next stop: {its name}, {one line on what it shows}."

The stops:

0. **What a brain is.** Claude alone knows nothing about the company, so it writes generic copy. The brain is the company's context written once, who it sells to, what it sells, how it differs, what happened with each account, and Claude reads it before every task. What becomes possible, said with the company's own ICP and segments: a two-minute brief before a call, an email written for one segment's problem, a list already filtered on the ICP. Every correction and every call the team records stays, so whoever joins next starts from what the team learned. This stop opens no file.
1. **Five folders.** "Your brain has twelve folders, and five are worth knowing today: foundations, the wiki, entities, customers and learning." Every skill reads them before it acts. Skill: `query`, any question about the company answered with the link of the page.
2. **Foundations**, what the company IS, approved before it changes: [[01-foundations/02-audience/01-icp/icp.md]], [[01-foundations/03-offer/offerings.md]]. Skill: `list-build`, a list of companies inside the ICP from one sentence.
3. **The wiki**, how each area works, built on the foundations: [[02-wiki/01-product-marketing/01-context/01-messaging/use-cases.md]], [[02-wiki/01-product-marketing/01-context/01-messaging/messaging-matrix.md]], [[02-wiki/04-revenue-operations/01-context/02-scoring/account-scoring.md]]. Never a page the step report lists as still missing. Skill: `outreach`, a first email for one segment.
4. **Who the company deals with**: one folder per company in `03-entities/org/`, one page per person in `03-entities/people/`, and the timeline of each, [[03-entities/org/_TEMPLATE/history.md]]: its six types of line, and why the whole story of an account in one place lets anyone on the team pick it up. A signed client also gets a folder in `04-customers/` for the work done for them. Skill: `research`, variant `meeting-prep`, the two-minute brief before a booked call.
5. **Learning**, what the field teaches before it is approved: [[06-learning/CLAUDE.md]], objections, triggers, win and loss reasons, and the skill its door names as their writer. Skill: `call-mining`, once a week over the week's new calls, and over the back catalogue in the `your-calls` ticket.
6. **What is built and what is missing**: the step reports in `05-projects/complete-your-brain/03-artifacts/`. The preview before the link: the count of pages written, the count still waiting by source, and two or three questions where the company's own surfaces disagree, each with what two of them say. Then the first ticket of [[05-projects/complete-your-brain/map.md]] that is not ✅ and what it fills: "This project finishes your brain, one ticket at a time." With no step report yet, the brain holds its templates, and ticket 1 fills them from the company's website.
7. **Your editorial calendar**: put in the chat, as a link, the `/copy` link of the Editorial calendar row of [[02-wiki/02-demand-generation/02-docs/links.md]]. Say what it is: 36 posts over twelve weeks, built on the three subjects that recur most in the company's LinkedIn posts and its founders' posts, [[02-wiki/02-demand-generation/01-context/04-content/pillars.md]]; a first draft, to post on a steady rhythm and bring in customers. `content-plan` builds the next quarter's, and `write` turns a row into a post. Opening the link gives the operator their own copy, where they fill in the dates. Then count the other rows of the five `links.md` files in `02-wiki/` and name them as one to-do, never one by one: "The other {N} exercise sheets are in the links.md of each area: do each one when you work on that area."
8. **How the skills work together**: a skill does one job, and an SOP in `.claude/sops/` chains skills. The prospecting chain, [[.claude/sops/prospecting-chain.md]]: `list-build`, `icp-qualifier`, `research`, `enrich-persona`, `outreach`, one line each on what it hands to the next.
9. **Your desk**, `12-workspace/`, your personal workspace: your profile, your todos, your day journals. Only you write it, and it never leaves this computer, [[12-workspace/CLAUDE.md]]. Skill: `update`, "remind me to call them back on Thursday" becomes a todo.
10. **Your day**: "Good morning Claude" opens a session and reads your desk; "That's all for today" closes it, saves your work and gives you the link to a fresh session. Open today's journal.
11. **The skills**: seven named with what each does for the operator, `research`, `outreach`, `process-call`, `list-build`, `write`, `competitor-watch`, `pipeline-review`, then the count of the folders in `.claude/skills/`. Each skill improves itself: its `memory.md` is read at the start of every run and written at each correction the operator makes, so a mistake corrected once is not made again.
12. **Your first questions**, with AskUserQuestion, three the brain can answer today: "Who is our ICP?", "Who are our three competitors, and how do we differ?", "Which skill builds a list, and what does it need?" Answer from the brain with `query`, with the links.
13. **The end of the tour**, with AskUserQuestion: "We finished the tour. What would you like me to help you with?" Build a list, prepare a call, complete your brain, talk with the gaja team. Run what is chosen; the session stays open.

## Part D, your tools

**For Claude.** Run when the operator asks to connect their tools, and when a ticket of [[05-projects/complete-your-brain/map.md]] needs one: the notetaker for `your-calls`, the CRM key for `your-crm`, the `.mbox` export of the mailbox for `your-contacts-and-outreach`, read by `audit`, variant `sends`. A skill names a ROLE and reads the vendor that fills it in [[.claude/tools/connections.md]].

**The same six steps for every tool.** A role whose row already reads `connected`, the mail of B6 above all, gets step 5 alone.

1. **Ask which vendor**, with AskUserQuestion, two or three named and the operator's own answer accepted.
2. **Read the vendor's own documentation** on connecting it to Claude. Never guess an endpoint, a scope or a header.
3. **Pick the route**: a claude.ai connector (Settings, Connectors, no key), a server in [[.mcp.json]] signed in from `/mcp`, or a command line or API that reads a key from `.env`.
4. **Walk the operator through it**, one step at a time. A connector connected in claude.ai is added to this session with **+** next to the prompt box.
5. **Prove it with a real record** from their own account: the latest meeting title, the count of companies, the subject of the latest email.
6. **Fill its row** in [[.claude/tools/connections.md]]: the role, the vendor, the route, `connected`. A key's variable name goes in [[.env.example]], its value only in `.env`.

**The roles, in the order they pay back:**

| Role | Ask | Used by |
|---|---|---|
| Notetaker | "Do you record your calls? Which tool?" | `your-calls`, `process-call` |
| CRM | "Where do your deals and contacts live?" Show which workspace and whether the key reads only | `your-crm`, `sync` |
| Mail, calendar, documents | "Which mail, calendar and document store does the team use?" | `your-contacts-and-outreach`, `research/meeting-prep` |
| Enrichment | "How do you get to the right person and their email today?" Say how it is billed before wiring it | `enrich-persona` |
| Team chat | "Where does the team talk, and should the brain read and post there?" | `slack` |
| Anything else | "What else do you use every day?" | one row each, `not integrated` with its reason when there is no route |

**A tool with no route at all** can go through Composio, one account that authorises many apps, or stays `not integrated` with its reason.

The help option of rule 4 is offered on each tool.

<!-- CTA -->
---

## Want your brain built for you?

This guide sets the brain up. Filling it well is the work of reading your website, your competitors, your documents, your CRM and your calls the way a go-to-market strategist would.

gaja builds it with you, with the go-to-market engineering method we run on our own brain and on the brains we build for our customers. Get in touch.

- Gianluca D'Auria, co-founder of [gaja](https://www.trygaja.com), gianluca@trygaja.com, [LinkedIn](https://www.linkedin.com/in/gianlucadauria-gaja/)
- Pietro Acerbis, co-founder of [gaja](https://www.trygaja.com), pietro@trygaja.com, [LinkedIn](https://www.linkedin.com/in/pietroacerbis-gaja/)
