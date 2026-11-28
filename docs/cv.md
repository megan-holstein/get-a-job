# Writing a CV

A curriculum vitae is the document academic targets ask for: admission to a graduate program, a fellowship or grant, a faculty or research post. This file says how it differs from a resume, what goes in it and in what order, and which steps of the pipeline in `AGENTS.md` change. Everything not named here stays as `AGENTS.md` has it: the facts come from the interviews, nothing is invented, only the user's answer removes a claim, and the agent builds the PDF without asking and rebuilds after every change.

**Be exact about the word.** In the United States and Canada, a CV is the full academic record described here. In the United Kingdom, Ireland, most of Europe and much of the rest of the world, "CV" is the everyday word for what Americans call a resume, so an industry employer there who asks for a CV is asking for a resume, and `docs/style-guide.md` applies. Some American programs write "CV or resume" and mean the academic document. Decide by the reader: a faculty committee takes a CV, a recruiter takes a resume. Where the target's wording leaves it open, ask the user.

**The target's own instructions come first.** A program that sets a length, lists the contents or asks for something near the top (a grade point average, language training) is followed to the letter, over anything in this file. Paste those instructions into the target file verbatim.

## How a CV differs from a resume

| | Resume | CV |
|---|---|---|
| Reader | A recruiter skimming, after an ATS | Faculty in the field, who know its languages, journals, archives and advisors |
| What it is | An argument for one job: a selection from the facts | A record of academic work, sorted by kind of activity |
| Opening | A summary | No summary and no objective. The statement of purpose or cover letter makes the argument |
| Unit | A bullet: action, scale, result | An entry: the degree, post, course, paper or award, with its date. A line of description only where the title does not say what the thing was |
| Order | Experience by recency | Education first, then sections in the order the reader weights them, newest first inside each |
| Length | One or two pages | As long as the record. The target's limit governs, and programs often ask an applicant for one or two pages |
| Skills | A skills section | None. Languages and research methods get their own sections, each with the level reached |

The resume rules on bullets do not carry over: no number in every line, no "what changed for someone", no XYZ shape, no summary. A CV entry that narrates duties reads as a resume to a faculty reader and marks the writer as new to the profession. What does carry over from `docs/style-guide.md`: the field's standard terms, the claim at its true scale, no first person, active voice, and no invented section names.

## The sections

Use the section names the field uses. Leave out any section the user has nothing for; an empty or padded section costs more than a missing one.

**For an applicant to a graduate program,** in this order unless the target says otherwise:

1. **Education.** Each degree with its field, institution and date, newest first. Latin honors, and the GPA where the program asks or where it helps. A thesis or capstone with its title and advisor. Graduate coursework taken outside a degree belongs here, named as coursework. Never a degree the user is applying for or has not begun.
2. **Research interests.** A line or two naming the field, the period or region, and the method. Optional. The statement of purpose carries the argument, so this stays a label.
3. **Research experience.** A thesis, archival or field or laboratory work, a research assistantship, each with what was studied and what it produced.
4. **Languages,** in any field that reads its sources or its scholarship in other languages. See the rules below; in such fields this section decides more than any other after education.
5. **Honors, awards and fellowships.** The award, the granting body and the year.
6. **Publications,** under subheadings by kind, peer-reviewed first.
7. **Presentations.** Conference papers and invited talks, with the meeting, place and date.
8. **Teaching experience.** The role, the institution, the dates and the courses by title.
9. **Related professional experience,** where it bears on the field (museum, archive, editorial or laboratory work).
10. **Service and memberships.** Service to a department, a journal or a society, and the learned societies the user belongs to.
11. **References,** only where the target asks for them on the CV. Application systems collect letters themselves.

**For a candidate for an academic post,** the order follows peer review and competition for the item, the principle Karen Kelsky states for the American CV: education, professional appointments, publications, awards and honors, grants and fellowships, invited talks, conference activity, teaching experience, research experience, service, languages, memberships, references. Teaching moves up for a post that is mainly teaching.

## Rules

- **Every entry traces to a line in `interviews/*/Facts`.** The CV follows the same rule as the resume: nothing invented, inferred or rounded up, and a gap goes to an interview round.
- **Keep the categories honest.** The reader ranks an item by its category before reading it, so the category is a claim. Peer-reviewed work sits apart from everything else, and nothing goes under that heading unless reviewers in the field read it before an editor accepted it. Writing for the public (essays, a magazine, a blog, a newsletter) is listed and labeled as what it is, under `Public scholarship`, `Public writing` or `Other publications`. A manuscript is "in preparation" only when a draft exists, and "under review" only once it has been submitted, with the journal named. A talk is invited only when someone invited it.
- **State the role, since the title alone can overclaim.** Instructor of record, teaching assistant, grader and guest lecturer are different claims. So are author, co-author, editor and contributor. Ask which it was.
- **Courses by title.** List what was taught by its title, with the terms; a catalog number means nothing outside the institution. No account of duties. A course the user designed may say so in a clause.
- **Languages by skill, level and evidence.** For each language, name the skill (reading, speaking, writing), the level, and what stands behind the level: years of university study, the authors or texts read, an examination passed, time spent in the country. "Advanced" with nothing behind it is discounted, and a level the user cannot show at a translation examination is an overclaim that fails in the first term.
- **Citations in the field's style, the same throughout:** Chicago in history and classics, MLA in literary fields, APA in the social sciences. Give the user's own name as it appears on the work.
- **Dates in one format,** newest first inside every section.
- **What stays off.** A summary or objective. A list of soft skills. Software every applicant has (office suites, a learning management system). Anything from before university. Non-academic employment, except where it bears on the field or the user chooses a short `Other employment` section to account for the years. "References available on request." A photograph, a date of birth or marital status, for any target in the United States.
- **Description is rare and short.** Add a line under an entry only where the title leaves the reader not knowing what the thing was (a research project, a post with an unusual title). Write it verb-first with no "I", in two lines or fewer.
- **Section names the field already uses.** `Education`, `Research Interests`, `Research Experience`, `Publications`, `Presentations`, `Teaching Experience`, `Honors and Awards`, `Grants and Fellowships`, `Languages`, `Professional Service`, `Professional Memberships`, `References`. No coined header.

## What changes in the pipeline

- **Profile.** `profile.md` records that the user's targets take a CV, and its page limit applies only where a target sets none.
- **Seed and interview.** Besides one interview file per post, keep three that a resume has no use for: `interviews/education.md` (each degree, its coursework in the field, thesis, advisor, honors), `interviews/research.md` (each project, publication and talk) and `interviews/languages.md`. Round 1 on a seeded CV asks what stands behind each level and category it claims, and where two of the user's own documents disagree, which is right. An academic record is short facts, so a first round may put every file's questions to the user at once.
- **Target.** The "posting" is the program's or funder's application instructions, pasted verbatim, and the pages of the faculty the user would work with. The **Scorecard** lists what the target says it selects on, what it says the CV must contain, its length limit, and its stated prerequisites (language preparation, a prior degree, a grade threshold).
- **Fit.** Set the prerequisites against the facts and say plainly where the user falls short, as for a job. Name the adjacent target the facts do support: a master's or post-baccalaureate program that supplies the missing preparation, a program with an advisor in the field, the same degree at a less selective department.
- **Draft.** Copy `_template/cv.md` to `resumes/<target>/cv.md`, one document per folder; the untargeted CV is `resumes/base-cv/cv.md`. A CV is drafted in two passes, not three. The drafting agent enters every fact a section takes, orders the sections for this reader, cuts to the target's limit and lists what it left out; a CV is entries copied from the facts, so there is no prose for a separate selection pass to rewrite. The reader's check stays a separate agent (a subagent, or a fresh session where the plan's usage limit rules subagents out), given only the CV and the **Scorecard** and reading as a faculty member in the field. That reader answers: after ten seconds on page one, what does this person study and is the preparation for it visible; which entries sit in a category they have not earned; which entries narrate duties; what a committee would look for and not find.
- **Build.** `python3 build_resume.py resumes/<target>/cv.md`, with `--pages N` only where the target sets a limit. The script takes the kind from the file name, accepts any section heading, sets larger type and wider margins than a resume, writes `<Name>_CV.pdf`, and puts the name and page number at the foot of each page after the first.
- **Application answers.** A statement of purpose, a personal statement and a diversity statement are the user's own argument and voice. Follow `docs/application-answers.md`: write from the facts, ask for the reasons only the user holds, and where a program forbids AI assistance in a statement, do not draft it.

## Field notes: history and classics

- **A CV counts for less than the writing sample and the statement of purpose in history admissions,** and faculty say so; keep it lean. One line on coursework at most, and nothing unrelated to the field.
- **Programs name what they read the CV for.** History departments that describe the CV ask for education, academic accomplishments and awards, teaching and research experience, publications, and above all "training in foreign languages" with "the degree of competence in each", in one or two pages.
- **Ancient history and classics admit on the languages.** Departments state the usual minimum as three years of university-level Latin or Greek and two of the other, and ask which authors and works were read and how much of each. Reading knowledge of German and French is examined once enrolled, so list every modern language with its reading level. Where the user's preparation is below a program's stated minimum, that is a fit finding for step 5, not a wording problem.
- **Ancient languages are listed by reading level and texts,** modern ones by reading and speaking separately.
- **Public history and public writing count in history,** and the American Historical Association has asked departments to credit them; they are still listed apart from refereed work.

## Sources

Gathered 2026-11-28. Career-office guides agree on the outline and differ on order; the order above follows the two that state a principle.

- University of Massachusetts Amherst, College of Humanities and Fine Arts, "CVs": a CV is "a list of accomplishments and qualifications"; order by "the relevance it holds for your audience"; "CVs don't usually include as much explanatory text as resumes." https://www.umass.edu/humanities-arts/book/guide-resumes-cvs-and-cover-letters/cvs
- Karen Kelsky, "Dr. Karen's Rules of the Academic CV" (The Professor Is In, 2016): "The organizing principle of the CV is prioritizing peer review and competitiveness"; no bullets or narrative; courses by title; adjunct teaching under teaching, not appointments. Written for job candidates. https://theprofessorisin.com/2016/08/19/dr-karens-rules-of-the-academic-cv/
- Sherman Dorn, on what "refereed" covers and what it does not. https://shermandorn.com/?p=8644
- Ohio State University, Department of History, application information: a CV of one to two pages listing "education, academic accomplishments, awards, and qualifications for graduate study" and "any training in foreign languages or specific skills and the degree of competence in each." https://history.osu.edu/graduate/prospective/app-info
- University of Michigan, Department of History, application checklist: colleges attended "plus teaching experience, research, special programs, honors and awards, publications." https://prod.lsa.umich.edu/history/graduates/admissions-procedures/application-materials-checklist.html
- University of Kentucky, Department of History: "no more than a page or two", showing "education, qualifications for graduate study (such as language training), and other appropriate accomplishments." https://history.as.uky.edu/history-graduate-program/applying-program
- University of Virginia, Department of History, admission to the Ph.D. program in ancient history: "a minimum of three years of university-level Latin or Greek and two years of the other ancient language", with the authors and works read. https://history.virginia.edu/admission-phd-program-ancient-history
- University of Colorado Boulder, Department of Classics, advice on applying: the CV should "reflect your academic accomplishments first and foremost"; "You can list ancient authors you've read, or languages you have studied and your level of proficiency." https://www.colorado.edu/classics/graduate/prospective-students/advice-applying-graduate-school
- Villanova University graduate history blog, "Climbing the Ivory Tower Part 2: Applying" (2018), quoting faculty: "Less is more on a CV"; "Coursework should go more in your personal statement than your CV." https://vugradhistory.wordpress.com/2018/09/29/climbing-the-ivory-tower-part-2-applying/
- American Historical Association, "Guidelines for Broadening the Definition of Historical Scholarship" (2023), as reported by Times Higher Education. https://www.timeshighereducation.com/news/reward-historians-doing-public-facing-work-aha-says
