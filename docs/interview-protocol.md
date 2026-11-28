# Interview protocol

How the agent interviews the user to build `interviews/`. The interview is written, not spoken: the agent writes questions into the interview file with a blank answer space under each, the user answers in their own editor at their own pace, and the agent reads the answers, extracts facts and writes the next round of questions. This builds the record as it goes and costs almost no tokens, because the agent reads and writes a file once per round instead of holding a conversation.

## Interview whenever more detail could help

Soliciting detail is the first goal of the harness (`AGENTS.md`). The interview is not a stage that ends: any later step reopens it. A request to improve a bullet, a new target, a fact the user drops in chat, an edit that exposes a thin claim, each is a reason to append a round to the relevant file. A short round of three questions on one bullet is as valid as a full round of ten on a role. The user is never bothered by being asked; they are let down by a resume written from too little.

The agent opens rounds itself. It does not wait for the user to ask to be interviewed: Round 1 for every role follows the seed at once, and a role whose **Facts** hold only seed lines gets its round before a resume is drafted from it. Drafting does not wait on the answers; the round is opened beside the draft and the user is told which file holds it.

## Before the first round

Read `profile.md` for confidential employers and standing decisions, every existing file in `interviews/` so nothing is asked twice, and `docs/positioning.md` so the questions surface the evidence hiring managers now weight: judgment and autonomy, demonstrated creative use of AI tools, range across domains, management of agents, and working and deciding in the open.

## Seeding from a prior resume

If the user has a resume, it is read first (from `artifacts/` or pasted in chat) and turned into skeleton interview files: one per role or project, with the title and dates, and each claim under **Facts** marked `[from prior resume, unverified]`. Round 1 then asks about each claim: is it true as written, what is the number behind it, what decision did it take, what did it leave out. A claim the user confirms loses its marker; one they correct is rewritten in their words; one they disown is deleted. Nothing else removes a claim: the agent never deletes or weakens one because no artifact, number or record backs it. The marker `unverified` records that the user has not yet been asked, not that proof is missing. Later rounds ask what the resume never mentioned.

## A round

1. The agent copies `_template/interview.md` to `interviews/<employer-or-project>.md` if it does not exist, and appends a `### Round N (YYYY-MM-DD)` section under **Transcript** with five to ten questions. Each question is followed by a line reading `**A:**` and a blank line for the answer. The agent says which file to answer. It opens the file in the user's Markdown editor only when work is waiting on the answers; an optional round, such as one opened beside an answer already delivered, is named and not opened (Megan, 2026-11-20: "You don't have to open markdowns for me unless my input is required").
2. The user answers in the file, in as many sentences as they like, skipping any question with `skip`. They tell the agent when the round is done.
3. The agent reads the answers, adds every claim, number, decision and outcome to **Facts** (one per line, in the user's words where given, marked `[generalized]` or `[unverified]` as needed), and writes the next round: follow-ups on what the answers opened, then new ground. A round with no follow-ups and no new ground closes the interview for that role; the agent says so.

Questions are open and specific. Structure each story as **CAR**: the Challenge (what was broken, missing or at risk, and for whom), the Action (what the user decided and did, and the alternatives they rejected), the Result (what changed, measured where possible). Probe for scope (who it served, how many, how often), the decision that was theirs and what it would have cost to decide otherwise, what would have happened without them, who they influenced and how, the number, and where AI tools or agents did part of the work and what the user kept for human judgment. When the user describes a practice in their own words, the next round asks whether the standard name fits (an intake process is demand management or governance; a merge queue with an admission policy is change control; a workshop series is an enablement program) and records both.

## What the user has not said

Most of a person's best work never reached a resume or a document: they did not think it counted, nobody measured it, or it was simply the job. People keep few records of their work, and many keep none (Megan, 2026-11-28: "most of the things that are special about this candidate are locked in the head of the user"). Assume the work is there and ask for it. Every round carries at least one question on ground that no resume line, artifact or earlier answer covers, and the interview for a role closes only when a round of such questions returns nothing new. Questions that find it:

- What did people come to you for that was not in your job description?
- What did you notice was broken that nobody had asked you to fix, and what did you do about it?
- What did you start, change or stop that was still in place when you left?
- What went worse, or stopped happening, when you were away or after you left?
- What were you trusted with that others at your level were not?
- What were you praised, promoted or given an award for, and what did the person say?
- What did you teach other people, formally or not, and how many of them?
- What work here are you proudest of that the resume does not mention?

A user who answers a general question with "nothing" or "I just did my job" usually has an answer to a specific one, so the next round walks through an ordinary week, the largest thing that went wrong, or the last time someone thanked them. Where the user has no figure on record, ask for their estimate and how they would defend it to an interviewer (a count per week, a team size, a before and an after), and record both in their words. A result is never left out because no record of it exists.

## Rules

- Take the user's word. It is the evidence, and no claim is weaker for having no document behind it. When they confirm a claim already on a resume, record it and move on; do not ask for its source. Record their opinions in the transcript, and build no question or resume material on an opinion unless they offer it as resume material. Probing is for new stories, not for re-auditing the user.
- Correct sloppy or private vocabulary plainly in the **Facts**; the fact base is written in the profession's language.
- For an employer `profile.md` marks confidential, mark anything that must stay vague `[generalized]` and do not ask for specifics no resume can carry.
- When the user names an artifact (a deck, a spec, a report), the next round asks them to drop it in `artifacts/`; the agent reads it and adds what it proves to **Facts** with the filename.
- Interviewing and writing stay separate: a round is written to serve the fact base, not one target.
- One paragraph per line; no hard wrapping. Never rewrite an earlier round; append.
