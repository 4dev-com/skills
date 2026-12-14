# Recipes

Each recipe lists the tools, the steps and the table to show. All are read-only.

## 1. Spend for a period, compared with the previous one

Example: «Сколько мы потратили в ноябре и в каких валютах? Сравни с октябрём.»

1. `get_spend_summary` for the period and for the comparison period.
2. Table: Currency | Period 1 | Period 2 | Change | Change %.
3. A currency present in only one period: show "—" for the other and no percentage.

## 2. Tasks by status

Example: «Сколько задач с сентября по ноябрь выполнено, сколько отменено и на какие суммы?»

1. `get_task_stats` for the period.
2. If amounts per status are needed and not returned, `list_tasks` for the period and sum per status and currency.
3. Table: Status | Tasks | Amount per currency.
4. Group statuses for the reader as in the glossary («Task statuses»): paid, open, looking for a subcontractor, cancelled, dispute closed, drafts. Note that `get_task_stats` counts tasks by creation date.

## 3. Top subcontractors and concentration

Example: «Покажи топ-5 субподрядчиков по сумме задач с сентября по ноябрь, долю каждого. У кого расходы выросли сильнее всего?»

1. `get_spend_summary` for the period (totals and count for the completeness check).
2. `list_tasks` for the period, paid tasks only (`status: paid`); group by subcontractor and currency.
3. Share = subcontractor's amount / total in the same currency.
4. Growth: same grouping for the previous period of equal length; compare per currency.
5. Table: Subcontractor | Tasks | Amount (currency) | Share % | Change vs previous period.
6. Note the concentration in one sentence, e.g. «Два субподрядчика дают 64% расходов в USD».

## 4. Spend by project

1. `list_projects` for names.
2. `list_tasks` for the period, paid tasks (`status: paid`), group by project and currency. Tasks without a project go to «Без проекта» / "No project".
3. Table: Project | Tasks | Amount per currency | Share %.

## 5. Monthly trend

Example: «Как менялись расходы по месяцам в этом году?»

1. `get_spend_summary` month by month (one call per calendar month).
2. Table: Month | amount per currency | tasks.
3. Chart: one line per currency, or one chart per currency if scales differ a lot.

## 6. Is prepayment enough for next month

Example: «Хватит ли предоплаты на декабрь, если объём будет как в среднем за три месяца?»

This is the `4dev-prepayment-calculator` skill's question: follow it. It counts drafts, average spend and charges per currency, and knows that open tasks are already charged to prepayment. From this skill give only the spend history it asks for.

## 7. Year-end reconciliation for a subcontractor

Example: «Подготовь сверку по Ивану Петрову за 2026 год: задачи, периоды, суммы, документы. Есть ли задачи без документов?»

1. `find_contractor` by name or email; if several match, ask which one.
2. `list_tasks` for the year filtered to that subcontractor (or filter the list yourself), all statuses except `draft` and `searching_contractor` (nothing charged yet).
3. `list_documents` for the year; for each candidate, `get_document`: the document text lists the tasks it covers (e.g. "Task #11975"). Match tasks to documents by task id.
4. Table: Task id | Name | Service period | Status | Task amount | Currency | Document(s).
5. Second table or list: paid tasks with no document found. Say that this is what the connector shows and the final reconciliation is in 4dev.com.
6. Show document codes as 4dev.com returns them. Known: SI = Sales Invoice, PI = Proforma Invoice (prepayment invoice), MSA = master service agreement. Do not expand other codes; show them as is.

## 8. Tasks waiting for the company's review

This is the `4dev-team-status` skill's question: follow it. In short: `list_tasks` with `requiresAcceptance=true` returns the tasks whose result waits for the company; accepting or returning a result is done in 4dev.com, not through the connector.

## 9. Spend history from operations

Use `list_operations` / `get_operation` only when the user asks about specific operations or documents (e.g. "what is operation PR-…"). For spend analytics prefer `get_spend_summary` and tasks: operations include prepayments and exchanges that are not spend.

When describing an operation, use the glossary: a payment for a task is «Оплата задачи» / "Payment for services", never the internal operation type name.

## 10. What changed and why

Example: «Почему в ноябре расходы выросли?»

1. Totals for the month and the previous month (`get_spend_summary`).
2. Tasks for both months (`list_tasks`); run `scripts/analyze.py` with `--compare previous`.
3. Explain the change by its parts: which subcontractors, projects or single tasks account for most of the difference. Name a large task if one explains the change.
4. Table: Subcontractor | Before | Now | Difference, sorted by the absolute difference.

## 11. Monthly report for the CFO

Example: «Сделай отчёт по расходам за ноябрь для финдиректора, с Excel».

Follow "Monthly report for the CFO" in SKILL.md. Load 6 months of tasks for the trend and forecast; run the script with `--xlsx`. In chat give the summary and top tables; send the file.

## 12. Spend against a budget

Example: «Сравни расходы за квартал с бюджетом» + file.

1. Read the budget and confirm the dimension, currency and amount columns with the person if unsure.
2. Save it as CSV `<dimension>, currency, budget`; run the script with `--budget` and `--budget-by`.
3. Table: Item | Budget | Actual | Difference | % used, overruns first; spend with no budget at the end.

## 13. Average cost and rates

Example: «Сколько в среднем стоит задача на дизайн? У кого ставки выросли?»

1. Tasks for the period and the previous period of equal length.
2. Average and median task value per service, and per subcontractor and service; `rate_change` insights from the script.
3. Table: Service | Tasks | Average | Median | Change vs previous period.
