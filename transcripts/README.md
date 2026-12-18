# AI transcripts

Sessions 1 and 2 were exported from the Claude Code desktop app (Claude Opus 5.5 for the main sessions). Session 3 contains the Codex chat messages about the review and the live GLM test.

| File | Session | What happened |
|---|---|---|
| `session-1-planning.md` | 15–16 December | Reading the brief and the data, finding the traps, alternative approaches, the three clarifying questions, and a hand-off note for the build session |
| `session-2-build.md` | 16–18 December | The design, build steps 1 to 8, every commit, these documents, then the fixes from an outside review, the live GLM runs (the first ran out of credit), the clean and edited data sets, the reader fix, the last full live run, the gate fix from a second review, publishing to GitHub, and this export |
| `session-2-subagent-api-docs.md` | 17 December | A helper agent started in session 2 to read the Gemini and OpenRouter API documentation for the agent layer |
| `session-2-subagent-dashboard.md` | 18 December | A helper agent (Claude Sonnet) started in session 2 to build the read-only dashboard in `dashboard/`; the main session then checked it in a browser |
| [`session-3-codex-review.md`](session-3-codex-review.md) | 18 December | Independent review, FDE interview preparation, Gemini quota discussion and two live GLM investigations of ISS-003 through OpenRouter |

Two earlier log files of session 1 are not exported separately: they are earlier saves of the same conversation, and every message in them is also in `session-1-planning.md`.

Session 2 was exported just before the commit that adds it, so the last few messages (that commit and its push) are not in it.

## Outside Claude Code

- **ChatGPT review:** https://chatgpt.com/s/cx_6b24b5959094819180aa49d228fa789a. The user and ChatGPT reviewed the submission there. The user brought its findings into session 2, where each was checked: the correct ones were fixed, and one suggestion (estimate an average exchange rate once someone approves it) was refused, because the brief forbids estimated values.
- **Second review:** pasted into session 2 by the user ("Misleading validation…"); it is in `session-2-build.md` in full. It led to `VALIDATION.md` row 25.

## Codex export

Session 3 includes every user message, progress update and reply through the export request. It preserves failed attempts and the original observations, some of which predate later fixes in session 2. The export omits tool logs and attachments. Its header lists the personal details and private links removed.

## Claude Code exports

Everything, in order: each message the user typed (including messages sent while the AI was working), each reply, the AI's visible reasoning where the log has it, every tool call with its full input, and every tool result. Dead ends and mistakes are kept. Messages the app added are labelled as such, not as the user's: the summaries the AI wrote when a long conversation was compacted, and system notes such as usage-limit warnings. In the helper file, the messages that start the work are the main session's AI briefing the helper, and are labelled that way.

Left out: the app's internal records, which are not part of the conversation (system prompt snapshots, tool and skill listings, account and organisation ids, telemetry). Images and PDF pages inside tool results are replaced by `[image omitted]` or `[document omitted]`.

### Claude Code redactions

Only secrets and personal data, as the brief allows:

- e-mail addresses (except `noreply@anthropic.com` in commit trailers), shown as `[email redacted]`, and parts of an address typed without the domain, shown as `[email part redacted]`;
- phone numbers, shown as `[phone redacted]`;
- the user's other projects, which are not part of this work: two listings near the end of session 2 (the user's other GitHub repositories, and other project folders on the PC), each line shown as `[line removed: the user's other projects]`, and the same names elsewhere in session 2, shown as `[other project]`;
- the names of two people (the hiring company's directors) that appeared in a web search result, shown as `[name redacted]`;
- lines with details from the user's résumé (in session 1 the AI compared the résumé with the job description; later searches in session 2 quoted those lines), each shown as `[line removed: personal data from the user's résumé]`;
- API keys: none appear in either session (the keys were set in a git-ignored `.env` file and never typed into the chat).

The header of each file gives the count of each kind of redaction.
