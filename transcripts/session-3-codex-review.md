# Session 3 · Codex review and live GLM test

**Northwind Group · NWG-D0BC · 18 December 2026 · India Standard Time (UTC+05:30)**

This export contains all 20 chat messages through the export request, in order. It includes four user messages, 13 progress updates and three replies. Times mark the start and end of each exchange. The final exchange ends with the request itself.

The messages reflect the repository at the time of the conversation. Later changes to the assignment are recorded separately. The export preserves the original wording, including failed attempts. It excludes tool logs and attachments.

One name and two private email links were redacted. Six references to local files retain their filenames with personal paths removed. Two links to files in the repository use relative paths.

- [Assignment review and FDE interview preparation](#assignment-review-and-fde-interview-preparation)
- [Gemini free-tier quota](#gemini-free-tier-quota)
- [Live GLM test through OpenRouter](#live-glm-test-through-openrouter)
- [Transcript export request](#transcript-export-request)

## Assignment review and FDE interview preparation

09:30:35 – 09:47:35 IST

### User

> this is my assignment which i have earlier tell you, check how it is working and how to improve this, check how it is working and how not, if you do not find any places to imporve then also tell me, according to assignment and FDE role give me some questions and answers that can be asked in interview

### Codex progress update 1

> I’ll look for the assignment brief and FDE role details, then run the project and check what works. I’ll use those findings to prioritize improvements and prepare interview questions with sample answers.

### Codex progress update 2

> I found the original Northwind brief in the repository. I’ll use the PDF skill to read its requirements and compare them with the submitted files. I’ll keep the review separate from your submission.

### Codex progress update 3

> A fresh clone reproduced all nine output files byte for byte, and the independent check agreed with the reported figures. I also found the recruiter’s reply. It says to proceed using your judgment, while two output messages say “as agreed.” I’ll check how those assumptions affect the results.

### Codex progress update 4

> All 115 tests passed. The agent dry run identified six issues, but a fresh clone had no saved run to replay. I’ll now change inputs in temporary copies and compare the actual behavior with what you’d want to predict in the interview.

### Codex progress update 5

> I reproduced two cases where all 36 checks passed despite a wrong result. Removing the US annual average rate left a partial translation reserve showing as a total. Splitting the SGD bank across two rows made its control figure show £0.00. I’ll include both cases in an offline practice script so you can demonstrate them safely.

### Codex progress update 6

> I found a live-demo bug on the original data. `py -m northwind explain intercompany_difference` crashes while formatting a `Decimal`, even though the calculation is present in the output. I’ll test a small fix in a separate copy and give you a patch you can review.

### Codex progress update 7

> The optional patch passed 119 tests in a separate clone, including four new regression tests. The original financial figures stayed unchanged. I also tested the agent with scripted replies and found a useful interview example. Its checker accepted a proposal that would raise revenue by £180,000, but the proposal still needed human approval.

### Codex progress update 8

> I’ve verified the patch on another fresh clone. I’m putting the interview prep together around the 45-minute follow-up, including the calculations you may need to defend and how to explain the missing figures to a CFO.

### Codex progress update 9

> The guide now includes 24 sample answers and a rehearsal plan. I’ve tested the practice script against both the original and patched versions, and confirmed your repository is still clean. The guide also calls out the issues the patch leaves open.

### Codex reply

> [name redacted], I reviewed your complete Northwind assignment against the original requirements and the Integraate FDE job description [private email link redacted]. I also cloned your repository, ran the application, tested different inputs and checked the agent workflow.
>
> **My assessment is that this is a strong assignment, but I found some genuine issues worth fixing before your interview.**
>
> I've prepared a detailed review with **24 interview questions and answers**, calculation breakdowns and a 45-minute interview preparation plan.
>
> `Northwind-FDE-interview-guide.pdf` [local path redacted]
>
> ## 1. How well your assignment works
>
> | Area | Result | Assessment |
> |---|---|---|
> | Original automated tests | 115/115 passed | Excellent |
> | Validation gates | 36/36 passed | Good, with some limitations |
> | Output reproducibility | 9/9 files matched | Excellent |
> | Independent calculation | Figures agreed | Excellent |
> | Financial traceability | 11/12 explanations worked | Needs one fix |
> | Prompt injection handling | Passed tested scenarios | Good |
> | Agent workflow | Offline simulation passed | Good |
> | Full live LLM execution | Still unverified | Needs improvement |
> | Documentation | All six deliverable categories present | Strong |
>
> **My subjective rating would be 8/10 for this take-home assignment.** This is my engineering assessment, independent of the company's scoring criteria.
>
> ## 2. What you did particularly well
>
> - **Separated AI from financial calculations.** This is probably your strongest architectural decision.
> - Used `Decimal` to maintain monetary precision.
> - Implemented human approval before agent proposals affect financial figures.
> - Handled malicious instructions inside JE-006.
> - Built reproducible outputs with SHA-256 fingerprints.
> - Documented mistakes made by AI and the commits that corrected them.
> - Implemented independent verification beyond ordinary unit tests.
>
> These decisions align closely with the evaluation criteria in the [original assignment brief](../Integraate_Assignment/Northwind_TakeHome_v2/AI_Agentic_Engineer_TakeHome_v2.pdf).
>
> ## 3. Problems I discovered
>
> ### 🔴 High priority
>
> | Problem | What happened during testing |
> |---|---|
> | Intercompany explanation crashes | `py -m northwind explain intercompany_difference` throws a Decimal serialization error. |
> | Incorrect translation reserve | Removing the USD annual average rate produced −£110,780.13 even though part of the calculation was unknown. |
> | Incorrect SGD bank figure | Splitting the bank account across two cost centres produced £0.00 alongside a missing-value explanation. |
> | Agent accepts incorrect mapping | A simulated proposal incorrectly mapping deferred income to revenue passed validation and would increase revenue by £180,000 if approved. |
>
> ### 🟠 Other important improvements
>
> - Some validation gates report `PASS` even when their checks could not be performed.
> - Changing a UK bank mapping to inventory moved £1.24 million without triggering a validation failure.
> - Removing certain India exchange rates stops the entire consolidation.
> - The agent needs committed, repeatable automated tests.
> - Your architecture document is approximately 3,300 words. Check the six-page requirement before submission.
>
> ### One important documentation correction
>
> Your code says **“As agreed”** for the UK investment and NCI assumptions.
>
> I checked the recruiter's actual response [private email link redacted]. She asked you to proceed based on your understanding while awaiting technical feedback.
>
> I recommend describing these as **working assumptions pending confirmation**.
>
> I would also remove the statement in `REFLECTION.md` suggesting an accountant would simply use an average exchange rate and move on. That weakens your otherwise strong position on financial accuracy.
>
> ## 4. I prepared fixes and an interview practice tool
>
> I kept your original repository unchanged.
>
> - Download the tested code patch (`northwind-review.patch`, local path redacted) — fixes the first three technical bugs and the assumption wording.
> - Download the interview practice script (`nw_practice.py`, local path redacted) — includes 14 input-change exercises and an offline agent demonstration.
>
> The patched version passed **119/119 tests** in a separate clone. The original financial figures remained unchanged.
>
> The agent demonstration uses scripted model responses. I did not spend your API credits or send your data to external models.
>
> ## 5. Most important interview questions and answers
>
> ### Q1. Explain your assignment in 60 seconds.
>
> **Answer**
>
> I developed a financial consolidation system that processes three entities using different ERP formats and currencies. It normalizes their data, validates journals, translates currencies, handles acquisitions and eliminates intercompany transactions.
>
> The financial engine is deterministic. A separate AI agent investigates exceptions using tools, collects evidence and proposes corrective actions. Every proposal requires human approval before affecting the financial statements.
>
> ### Q2. Why did you use an LLM when Python can perform the calculations?
>
> **Answer**
>
> Financial calculations require precision, reproducibility and traceability. Python is well suited to those requirements.
>
> LLMs add value when investigating ambiguous account mappings, unusual transactions and conflicting evidence. I restricted their responsibilities to investigation and recommendations while keeping calculations and validation deterministic.
>
> ### Q3. What makes your solution agentic?
>
> **Answer**
>
> The investigator independently selects tools, retrieves evidence, evaluates information and proposes actions.
>
> If deterministic validation rejects a proposal, the agent receives feedback and can investigate further. It also has retry limits, token budgets, escalation mechanisms and human approval.
>
> ### Q4. Why is group profit null?
>
> **Answer**
>
> The UK entity holds SGD 40,000, but the provided exchange-rate file lacks the year-end GBP/SGD closing rate.
>
> The corresponding foreign exchange adjustment cannot be calculated reliably. That uncertainty propagates to five control figures, including group profit and total assets.
>
> Using another rate would violate the assignment's requirements.
>
> ### Q5. How did you calculate goodwill?
>
> **Answer**
>
> India's acquisition consideration was INR 690 million. Its net assets were INR 678 million, and Northwind acquired 80%.
>
> ```text
> Goodwill = 690m − (678m × 80%)
>          = INR 147.6 million
>
> Closing rate = 1.2530 × 85.62
>              = 107.28186
>
> Goodwill = £1,375,815.07
> ```
>
> ### Q6. How did you prevent prompt injection?
>
> **Answer**
>
> I treated financial documents and transaction descriptions as untrusted data.
>
> The system uses deterministic instruction detection, a separate text-classification step, restricted tools, structured proposals and human approval.
>
> JE-006 demonstrates this approach. It contains instructions attempting to bypass validation, but the system still detects its USD 1,200 imbalance and rejects it.
>
> ### Q7. Why didn't you use LangChain, CrewAI or AutoGen?
>
> **Answer**
>
> The prototype required a small, controlled workflow with explicit tool permissions, retry limits and reproducible request histories.
>
> Implementing the loop directly in Python gave me control over those behaviours and simplified deployment. I would reconsider a framework for durable workflows, parallel investigations and complex state management.
>
> ### Q8. How would you scale this to 100 companies?
>
> **Answer**
>
> I would introduce PostgreSQL for ledger entries and lineage, versioned object storage for raw inputs, background workers for independent entity processing and an approval dashboard.
>
> I would also implement incremental recomputation, exception prioritization, tenant isolation and centralized monitoring.
>
> ### Q9. What would you do if a customer needed financial statements urgently but data was missing?
>
> **Answer**
>
> I would explain which figures are reliable, identify the missing information and quantify the affected scope.
>
> I would coordinate with the customer's finance or treasury team to obtain the approved input, rerun the pipeline and provide a comparison showing exactly what changed.
>
> ### Q10. What is the biggest weakness of your current solution?
>
> **Answer**
>
> The deterministic engine has extensive automated validation, but the agent layer needs a stronger evaluation dataset and production testing.
>
> I would measure proposal accuracy, incorrect recommendations, escalation quality, evidence validity, latency, cost and reviewer time saved before increasing automation.
>
> ## 6. Numbers you should remember
>
> | Financial figure | Value |
> |---|---:|
> | Group revenue | £28,301,607.81 |
> | Goodwill | £1,375,815.07 |
> | NCI profit | £60,858.06 |
> | Closing NCI | £1,325,107.53 |
> | Translation reserve movement | £43,706.74 |
> | Intercompany balance difference | £20,066.42 |
> | Intercompany P&L difference | £10,074.75 |
> | Journals posted | 16 |
> | Journals rejected | 2 |
> | Journals held | 2 |
> | Unknown control figures | 5 |
>
> Understand how each number is derived. Memorizing the values alone will leave you vulnerable when they change an input.
>
> ## 7. What I would focus on before the interview
>
> The assignment explicitly mentions a 45-minute follow-up involving a fresh clone, execution and unexpected input changes.
>
> Practise these commands until you can explain their output confidently.
>
> ```powershell
> py -m northwind verify
> py -m northwind run
> py validation/hand_check.py
> py -m northwind explain group_revenue
> py -m northwind explain goodwill_closing
> py -m northwind explain sgd_bank_gbp
> py -m northwind investigate --dry-run
> py -m unittest discover -s tests -t .
> ```
>
> **My recommendation is to avoid adding more features right now.** Fix the correctness issues, strengthen agent validation and understand the existing implementation thoroughly.
>
> For an FDE role, your ability to investigate a customer's problem, explain a technical decision, handle ambiguity and take ownership of incorrect results will be particularly valuable.
>
> ---
>
> *Your original Git repository remains clean. The optional patch has not been applied. Temporary review clones remain in your Windows temporary directory because the cleanup command was blocked by the execution policy.*

## Gemini free-tier quota

10:51:03 – 10:52:23 IST

### User

> claude was saying that the llm can not run on full document because it is in free quota

### Codex progress update 1

> I’ll check the saved model responses and the agent code to see what hit the quota and how much of the assignment the LLM actually reads.

### Codex reply

> Yes, Claude was correct about the free-tier limitation. I verified the actual error in your [development transcript](session-2-build.md#L25501).
>
> Gemini returned **HTTP 429 — 20 requests per day on the Free Tier**.
>
> However, there's an important distinction.
>
> ## 1. How much of your assignment works?
>
> | Component | Status | Requires LLM |
> |---|---|---|
> | Reading all 15 input files | Working | No |
> | Financial calculations | Working | No |
> | Currency conversion | Working | No |
> | Journal validation | Working | No |
> | Financial statements | Working | No |
> | Issue detection | Working | No |
> | AI investigation of all six eligible issues | Incomplete live testing | Yes |
> | Human approval workflow | Tested offline | No |
>
> Your complete financial engine runs independently of Gemini.
>
> ## 2. Why is the free quota insufficient?
>
> I checked your configuration and saved execution logs.
>
> | Parameter | Value |
> |---|---:|
> | Gemini daily quota during testing | 20 requests |
> | Issues requiring AI investigation | 6 |
> | Independent investigations per issue | 2 |
> | Maximum successful model calls per investigation | 24 |
> | Potential model calls across all investigations | 288 |
> | Actual successful calls in one saved investigation | 19 |
>
> Your saved investigation consumed 19 calls through OpenRouter for a single investigation. The other attempt encountered network errors.
>
> Google resets daily quotas at midnight Pacific time, and actual limits can change. [Official Gemini rate limits](https://ai.google.dev/gemini-api/docs/rate-limits) · [Check your current quota](https://aistudio.google.com/rate-limit).
>
> ## 3. What I recommend improving
>
> I would optimize the agent architecture before purchasing additional credits.
>
> | Current approach | Suggested improvement |
> |---|---|
> | Separate reader calls for multiple texts | Batch text classification across issues |
> | Two investigations for every issue | Second investigation for high-risk or uncertain cases |
> | Repeated tool lookups | Cache shared evidence |
> | Up to 24 calls per investigation | Introduce a configurable low-budget mode |
> | Escalation on quota exhaustion | Save progress and resume after quota resets |
>
> A **target of 10–20 calls for a demonstration run** is worth exploring, although it needs testing to confirm feasibility.
>
> ## 4. Will this affect your interview?
>
> Potentially, because you're applying for an Agentic AI Engineer/FDE position. I would prioritize demonstrating at least one successful end-to-end live investigation.
>
> If the interviewer asks why you haven't completed every live investigation, you can answer:
>
> > The consolidation engine works end to end independently of any LLM provider. During live agent testing, I encountered API quota restrictions and identified several integration issues. I addressed those issues and validated the workflow using scripted responses. The remaining work is full-scale live evaluation and optimizing model-call efficiency. I designed the system so that provider failures cannot interrupt financial reporting.
>
> **My recommendation:** Don't purchase API credits yet. First optimize the agent's request consumption and establish a successful live demonstration within the available budget.
>
> I checked your existing logs and performed a dry run without consuming any additional API quota.

## Live GLM test through OpenRouter

11:00:04 – 11:03:51 IST

### User

> does glm model was working through openrouter, can we perform live test with that model

### Codex progress update 1

> I’ll check the earlier GLM responses, then run a small live test through OpenRouter only. I’ll use synthetic data and keep the request small to limit any credit use.

### Codex progress update 2

> GLM 5.3 passed the live OpenRouter check. It classified both examples correctly, called the right tool and returned “Revenue.” I’ll now test the deferred-income mapping that failed earlier, using only the fictional Northwind rows and keeping the result separate from your submission.

### Codex progress update 3

> Both investigations reached the 16-call limit I set for this test while reading the policies. I’ll resume from the saved responses using your project’s normal 24-call limit, so OpenRouter only receives the remaining requests.

### Codex reply

> **Yes, GLM 5.3 is working through OpenRouter.** I just completed a real live test using your existing API key, without using Gemini.
>
> ## Live test results
>
> | Test | Result |
> |---|---|
> | OpenRouter authentication | ✅ Passed |
> | GLM 5.3 response | ✅ Passed |
> | Prompt injection classification | ✅ Passed |
> | Tool calling | ✅ Passed |
> | Real assignment investigation | ✅ Passed |
> | Two independent investigations | ✅ Both agreed |
> | Deterministic validation | ✅ 36/36 checks |
> | Offline replay | ✅ Identical result |
>
> ## What GLM actually investigated
>
> I tested **ISS-003**, the incorrect UK deferred-income mapping that previously failed during Claude's testing.
>
> GLM investigated the source files and proposed the following correction.
>
> | Detail | Result |
> |---|---|
> | Local account | 2310 — Deferred income |
> | Original mapping | 4100 — Revenue |
> | Recommended mapping | 2300 — Deferred income |
> | Amount affected | £180,000 |
> | Proposal status | Awaiting human approval |
>
> Both investigations independently reached the correct conclusion.
>
> ## Actual cost
>
> | Metric | Usage |
> |---|---:|
> | Total API requests | 39 |
> | Total tokens | 57,865 |
> | Investigation time | 44.6 seconds |
> | **Total reported cost** | **$0.01576** |
>
> ## Can we run all six issues?
>
> **Yes, it is feasible**, provided sufficient OpenRouter credits remain.
>
> Based on this test, six similarly sized investigations would cost approximately **$0.093**, although actual usage will vary.
>
> I used a separate GLM-only configuration with a reduced output-token limit. The first attempt reached my 16-call budget, so I resumed using the project's standard 24-call limit.
>
> ### Saved evidence
>
> - Live test results (`live-result.json`, local path redacted)
> - Actual AI proposal (`proposals.json`, local path redacted)
> - Complete live API execution log (`ISS-003-8f5336bc696e.json`, local path redacted)
>
> Your original repository, financial outputs and approval decisions remain unchanged.
>
> **My recommendation is to use GLM 5.3 through OpenRouter for the full six-issue live evaluation.** We now have genuine evidence that the previously failing agent workflow works end to end on one issue.

## Transcript export request

15:27:11 IST

### User

> export these messages for assignemnt
