---
name: 4dev-team-status
description: Status of the company's subcontractors and open tasks on 4dev.com, with what needs attention. Use when the person asks who has not accepted a task, who has not registered or finished verification, which tasks are stuck or waiting for review, or wants a reminder list (RU «статус команды», «кто не принял задачу», «кто не прошёл верификацию», «что зависло», «о чём напомнить»; EN "team status", "who hasn't accepted", "what's stuck"). Read-only; drafts reminder texts but never sends them.
license: Apache-2.0
---

# 4dev.com team status

Read `references/glossary.md` first: shared rules, terms and stop list.

## Data, read-only

- `list_contractors` (and `get_contractor` for details): registration status, verification status, whether enabled, tasks completed for this company.
- `list_tasks` for open tasks and tasks looking for a subcontractor (glossary, «Task statuses»), with service periods. `requiresAcceptance=true` returns only tasks waiting for the company; `acceptanceCount` and `autoAcceptDueAt` say how many and when they are accepted automatically.
- `get_company_settings`: whether results are accepted automatically (`autoAccept`).

## What needs attention, in this order

1. **Waiting for your review.** Status `pending`: the subcontractor submitted the result. Days waiting, and the automatic acceptance date if 4dev.com returns it. The subcontractor is paid only after the result is accepted.
2. **Not accepted by the subcontractor.** Status `on_approval`, with days since publishing. Status `searching_contractor`: no subcontractor yet.
3. **Period over, no result.** The service period has ended and the task is still `progress`.
4. **In dispute.** Status `dispute`: 4dev.com decides the outcome.
5. **Invited, not registered.** Status like `inviteSended`, with days since the invitation if 4dev.com returns it.
6. **Verification not completed.** Any verification status other than completed. Say only that verification is not finished; never show verification details or documents. Such a subcontractor cannot receive payment for tasks until it is finished.
7. **Disabled subcontractors** with open tasks.
8. **Stuck in a short status.** `payment_processing` or `cancelling` usually lasts seconds. If a task stays in it for more than a few minutes, tell the person to contact 4dev.com support.

Status values you do not recognise: show the label as returned, do not interpret.

## Answer format

1. One line summary: «Требуют внимания 5 пунктов: 2 задачи ждут вашей проверки, 1 субподрядчик не прошёл проверку…»
2. A table per group that has items: Subcontractor | Task | Since | Days | What to do. Sort by days, longest first. Skip empty groups.
3. **Reminders.** You cannot message subcontractors. Offer to draft a short reminder the person can send themselves, per subcontractor, in the language the person uses. An invitation is sent again in 4dev.com, not through the connector: say so.
4. If everything is fine, say so in one line.

## Do not

- Accept, return or cancel tasks from this skill. Accepting and returning a result are done in 4dev.com; cancelling is a separate action with confirmation (glossary rule 2).
- Show emails or phone numbers unless asked.
- Judge people. State facts: dates, statuses, days.
