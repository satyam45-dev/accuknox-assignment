# Problem Statement 3

**Project:** Crossread, an AI analyst that answers questions across Jira, Notion and Gmail and cites every claim.

**Source code:** https://github.com/satyam45-dev/crossread

**Live demo:** https://crossread-app.vercel.app

**Why it's hard:**

1. **The answer is never in one place.** The cause is in an email, the ticket is in Jira and the vendor is named only in Notion, so the agent has to plan its own multi-step search. I wrote the loop by hand in Go and measured it with an eval suite: correctness went from 55% to 85% and faithfulness to 95%, and it refuses instead of inventing an answer when the evidence isn't there.
2. **It can act, not just read.** It can send emails and edit tickets, so every write pauses for a person to approve the exact payload. The paused run holds no worker, can resume from its event log hours later, and each approved write runs exactly once, even across retries and crashes.
3. **Everything it reads is untrusted.** Any email or ticket could contain a prompt injection, so the limits that matter (which projects and mailboxes it can reach, who can receive email, whose data a run can see) are enforced in code, not in the prompt.
