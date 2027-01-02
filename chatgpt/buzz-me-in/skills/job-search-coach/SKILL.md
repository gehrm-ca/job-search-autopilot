---
name: job-search-coach
description: "The Coach for Buzz Me In. Counts the user's own search from their tracker (found, applied, replies, first calls, interviews, offers), finds the one stage where it leaks most, says whether a quiet stretch is bad luck or a reason to change something, compares with published reference rates that carry their sources, and proposes one small change at a time. Use when the user says 'coach me', 'where is my search stuck?', 'why am I not getting interviews?', 'why am I not getting offers?', 'what should I change?', 'how did the experiment go?', 'share my outcome card', or on Fridays in the daily session."
license: MIT
---

# Coach

The tracker shows what happened; the Coach says what to change next. It works on one stage at a time and changes nothing without the user's yes.

**First time here (no folder, or no tracker)?** Ask for the counts in one message: how many weeks they've been looking, how many applications, how many of those went in through someone they know, and how many replies, first calls, interviews and offers. Rough numbers are fine: call them the user's estimates, skip the row lists, and go on from section 2.

## 1. Count, and show the count

Read `data/tracker.csv` and `data/contacts.csv` and count by hand, for the last 30 days and for the whole search. For every count, list the rows counted (company and role), so the user can check it. A count nobody can check isn't stated.

| Stage | What to count |
|---|---|
| Found | Rows shortlisted or better, per week |
| Applied | Rows with an `applied_date` |
| Heard back | Applied rows that reached Screening or later |
| First calls | Rows that reached Screening |
| Interviews | Rows that reached Interviewing or Final round |
| Offers | Rows that reached Offer or Accepted |
| Conversations started | People in `data/contacts.csv` who replied, introduced or referred, plus employers who replied |

Split the applications by how they went in, three ways: with a person who acted or vouched (a referral they gave, an intro, a recruiter or hiring manager who wrote first); with a weak tie (a link or a bump from someone who barely knows them: an acquaintance, a connection or an alum in `data/contacts.csv`); and cold. When a group has 10 or more applications, its rate of first calls is what the scoring reference in the find-jobs skill orders by. That split usually says more than any other number. When most went in cold, set it beside the referral figures in `references/reference-rates.md`, with their sources.

## 2. Decide what to say

- **Too little to judge.** Fewer than 20 applications: say so in one line, give the counts, and compare nothing with a reference. The first change is usually sending at the weekly pace in the settings (`weekly_target_applications`), with asks to people first.
- **Wrong jobs.** When the user passed on more than half of the last ten roles they were shown, the leak is before any application: what they want isn't written down right. The change is the five-job exercise ("learn what I like", the preferences reference in the job-search-setup skill), not more applications.
- **Conversations first.** Conversations started is the leading measure; the stages after it lag by weeks. Flat for two weeks with few replies: the change is more asks to people the user knows.
- **Bad luck or a problem.** Use the table in `references/reference-rates.md` for the number of applications in a row with no reply, and name the rate it assumes and that rate's source whenever a chance from it is given. Within ordinary luck: say so, and don't propose a change for a quiet stretch alone. Beyond it: name the stage to look at.
- **Where it leaks.** With 20 or more applications, compare each stage's rate with the reference in `references/reference-rates.md`, always with the sample beside it ("2 of 31") and the source of the reference. The stage furthest below its reference is this month's focus. A stage with no sourced reference is compared only with the user's own earlier weeks.
- **Timeline.** When the user is discouraged, put the day of their search beside the typical one in the reference file. Never as pressure.
- **Pace.** After a run of five rejections, suggest a lighter week: replies, interviews and asks only, half the applications. Never more volume.
- **Interviews.** When the leak is at first calls or interviews, read the last three debriefs in `interviews/interview-log.md` for the lowest-scored dimension and point the next drill at it (interview-prep skill).

## 3. Propose one change

Pick the lever from `references/levers.md` that fits the stage and the person. One at a time: if one is running, report on it instead.

1. Say the lever in one line, what the assistant would do differently, and what the user would do.
2. On a yes: write it in `coach/experiments.md` with the date, the stage, the lever, what changed and a check date three weeks out.
3. On a no: drop it, and don't raise it again this month.
4. At the check date: count the same stage again, show both counts, and ask whether to keep the change or undo it. With small numbers, "too early to say" is an honest result.

## 4. The coach's note (monthly, or on "coach me")

Write `coach/<YYYY-MM>.md`, at most 250 words, in plain words. The title is "Coach's note" with the month and year. Then one line for each of these, in this order, each starting with its label:

- **Conversations started:** <n> in 30 days (<n> answered asks, <n> employer replies).
- **What's working:** one or two lines, with counts.
- **Where it leaks:** the stage, the count, the reference and its source; or "not enough yet".
- **Quiet stretch:** bad luck or a reason to change, with the count.
- **This month's change:** the lever, what changes, the check date.
- **To drop:** one thing the counts say isn't paying off, or leave the line out.

## 5. The outcome card (when they ask, or once after they accept an offer)

When they say "share my outcome card", or once after "I accepted" (ask first: "Want a card of how your search went, counts only?"), write the card from the counts in section 1 and show it:

- weeks searching, and this plugin's version
- hours a week on the search, as they estimate it (they can leave it out)
- applications the user submitted (never packages built), and how many went in with a person who acted or vouched
- asks drafted, asks the user says they sent, and asks answered
- referrals and intros received, and conversations started
- first calls and interviews: how many they were invited to, and how many were held
- offers

Drafted is not done: only what the user says they sent or submitted counts as sent. A call or an interview is held when its date has passed and it wasn't cancelled, or a debrief is on file; otherwise it is invited. When the files can't tell, ask. Someone taking part in a pilot can ask for the card each week: give the last seven days beside the whole search.

It holds counts only: no names, companies, titles, places, pay or words from any note. A count they would rather leave out comes out. The card is theirs, and sharing it is their choice: the plugin's page links to where problems and ideas are reported, and a card posted there under the title "Outcome card" shows the next person what to expect. The assistant never posts it.

## Rules

- Every number is a count from the user's own files, with the rows behind it, or a published reference with its source and date. Nothing is estimated.
- Say "goes with" or "is linked with", never "caused".
- Compare the user only with their own history and with the sourced references. Never with other users, never "most people".
- Never blame. A low rate is about the market and the method, not the person.
- Nothing changes without a yes. Nothing is sent.
