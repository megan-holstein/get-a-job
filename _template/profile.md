# Profile

The standing facts and decisions every resume for this user carries. Agents read this before writing any resume and update it when the user confirms or overturns a framing decision.

## Contact line

**Full Name**  
email ♦ phone ♦ [website](https://example.com) ♦ City, ST

## Constraints

- Is the search discreet (currently employed)? If so, nothing from this folder is published or referenced anywhere public.
- Confidential employers, if any, and what must stay generalized for each (headcounts, data volumes, system or team names).
- Document: a resume (the default) or a CV, for a user whose targets are academic (graduate programs, fellowships, faculty posts); `docs/cv.md`. A user may need both, each for its own targets.
- Format: page limit (default two; one is the norm for early-career candidates; a CV has none unless a target sets one), font (default Helvetica; one of arial, calibri, cambria, georgia, helvetica, palatino, times, verdana) and contact-line divider (default ♦; or | · • ◆ ▪). Agents pass them to the build script as `--pages N --font NAME --divider SYM`; the script enforces them and ATS-safe output.

## What the next job must have

The user's criteria for the next role, dated, in their words where they gave them: must-haves (remote, pay floor, tools, hours, meeting load), preferences, how each is screened in a posting or recruiter screen, and any reason behind a criterion that must never be disclosed to an employer. Step 5 checks every target against them.

## Standing framing decisions

Dated, one per line, with the user's words where they gave them: the roles that are separate entries and the ones that merge, the ordering of skills groups, framings the user rejected and must not be tried again, items dropped and why. Agents append here when the user confirms or overturns a judgment call; nothing is logged elsewhere.

## Application answers

Standing answers to the questions application forms repeat, recorded the first time the user gives one, dated: work authorization and sponsorship, salary expectation, earliest start date and notice period, relocation and remote or on-site preference, how they heard of a role. Agents read these and never guess one.
