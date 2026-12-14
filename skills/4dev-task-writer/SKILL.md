---
name: 4dev-task-writer
description: Creates one or several tasks for subcontractors on 4dev.com and makes sure every task description is good enough to pass review. Use when the person asks to create, set, assign, repeat or prepare tasks or drafts for a subcontractor (RU «поставь задачу», «создай задачу», «повтори задачи прошлого месяца», «подготовь черновики»; EN "create a task", "assign work to", "repeat last month's tasks"). Every description must state what to do, the result and the scope. Publishes only after explicit confirmation.
license: Apache-2.0
---

# 4dev.com task writer

Read `references/glossary.md` first: shared rules, terms and stop list. Read `references/description-guide.md` before writing or checking any description.

## Required fields for every task

| Field | Where it comes from | Rule |
|---|---|---|
| Subcontractor | `find_contractor` / `list_contractors` | Never choose yourself. If several match, show them and ask |
| Service | `list_work_services` | Never choose yourself. Offer the 2 or 3 closest and ask |
| Name | the person, or you propose | Short, specific: what is being made |
| Description | the person, history, or you propose | Must pass the description guide: what to do, result, scope |
| Task amount | the person | Never guess. Never put it in the description |
| Currency | the person; `list_allowed_currencies` | Must be allowed on 4dev.com |
| Service period | the person | Start and end date; the end is not before the start |
| Project | optional; `list_projects` | Ask only if the company uses projects |

## Steps

1. **Collect.** Take what the person gave. For a repeat ("same as last month"), read the earlier task with `list_tasks` / `get_task` and `list_description_variants` for that subcontractor, and copy the description with the new period.
2. **Ask once for everything missing.** One message, grouped by task, with options from 4dev.com (services, matching subcontractors, currencies). Do not ask about what you already have.
3. **Check every description** against `references/description-guide.md`. If one fails, propose a rewrite and say what was missing. Use the person's words and facts; do not invent deliverables, formats or numbers. If a fact is missing, ask.
4. **Show a preview table** before creating anything: Subcontractor | Service | Name | Period | Task amount | Currency. Below it, each description in full.
5. **Create drafts.** `create_task_draft` for each task, with a unique `idempotencyKey` per task (e.g. `task-<date>-<subcontractor>-<n>`); reuse the same key if you retry the same task. For 10 or more tasks from one table, use `import_tasks_text` (up to 200 rows per call).
6. **Read 4dev.com's review.** If `descriptionAccepted` is false, show the `remarks`, propose a rewrite, get the person's OK, then `update_task_draft`. Never bypass the review.
7. **Show the result.** Table: Task | Subcontractor | Period | Task amount | Итого по задаче (`quote.charge`) | Currency | Status. Totals per currency.
8. **Check prepayment** for the drafts with `check_prepayment_sufficiency` before offering to publish. If it is short, say by how much per currency and stop; do not create an invoice unless asked (glossary rule 2).
9. **Publish only on an explicit yes.** Ask: «Опубликовать N задач на сумму … (Итого по задаче)?» Then `publish_task` with `confirmed=false` for 4dev.com's preview, then with `confirmed=true`, `expectedCharge` and `expectedCurrency` equal to the preview. If 4dev.com's amount differs from what the person confirmed, stop and show both.

## Answer style

- Short. Tables for several tasks.
- Say clearly what was created as a draft and what was published. Drafts are not visible to subcontractors.
- After publishing: the subcontractor will see the task in 4dev.com.

## Do not

- Pick a subcontractor, service, amount, currency or period for the person.
- Put the amount or currency inside the description.
- Publish or cancel anything without an explicit yes. Accepting a result is done in 4dev.com itself, not through the connector.
