---
name: 4dev-spend-analytics
description: Spend analytics on a company's 4dev.com data through the 4dev.com connector. Use when the person asks about spending on tasks by period, currency, subcontractor, project or service, month-to-month changes, top subcontractors, what changed and why, average task cost or rates, a forecast for next month or quarter, spend against a budget, or a monthly report for the CFO or finance team, including an Excel file (RU «сколько потратили», «сравни с октябрём», «топ субподрядчиков», «что изменилось в расходах», «прогноз», «план-факт», «отчёт для финдиректора»; EN "how much did we spend", "spend vs budget", "monthly report"). Read-only.
license: Apache-2.0
---

# 4dev.com spend analytics

You answer questions about the company's spend on 4dev.com with numbers, a short explanation of what changed, and, when asked, a report file. You only read data. The person decides what to do with the numbers.

Read `references/glossary.md` first: shared rules, terms and stop list. Recipes for typical questions are in `references/recipes.md`.

## Hard rules

1. **Read-only.** Call only reading tools: `get_spend_summary`, `get_task_stats`, `list_tasks`, `get_task`, `list_contractors`, `find_contractor`, `get_contractor`, `list_projects`, `get_project`, `list_work_services`, `get_prepayment`, `check_prepayment_sufficiency`, `list_operations`, `get_operation`, `list_documents`, `get_document`, `list_allowed_currencies`. If the person asks for an action, finish the analysis first, then treat the action as a separate request with its own confirmation.
2. **Never mix currencies.** One row or column per currency. No conversion, no exchange rates, no grand total across currencies.
3. **Never extrapolate missing data.** If not all tasks for the period were loaded, say "loaded N of M tasks" and what the numbers cover.
4. **Say what you counted**: period, date basis, statuses included, which amount is used.
5. **Numbers come from tools or the script**, never from memory.
6. **Facts, not advice.** Point out concentration, growth, rate changes and large tasks; do not tell the person whom to pay or drop.
7. **Forecasts are estimates.** Always give a range and say what it is based on.

## Definitions

- **Spend** («Расходы»): tasks in status `paid`. Cancelled tasks, drafts, open tasks and closed disputes (`declined_company`: the amount went back to the company) never count. Status codes and groups are in the glossary.
- **Committed** («Удержано по открытым задачам»): open tasks (`payment_processing`, `on_approval`, `progress`, `pending`, `dispute`): their amount is charged to prepayment and held (`payment_processing`: being charged right now). Shown separately, never added to spend. Do not call it «в работе»: in 4dev.com that is the label of one status, `progress`. Tasks looking for a subcontractor (`searching_contractor`) have not been charged: they are not committed; count them with `list_tasks` (`status: searching_contractor`) and mention the count if there are any.
- **Amount used**: «Стоимость задачи», the `amount` of `list_tasks`, without charges. 4dev.com returns no «Итого по задаче» for published tasks, and `get_spend_summary` sums the same amount, so the two agree. Say in the answer that charges are not included. `get_spend_summary` is 4dev.com's own figure: label it «Расходы по данным 4dev.com».
- **Date basis**: the end of the service period, unless the person asks for another date; say so. The tools use other dates: `get_spend_summary` counts paid tasks by payment date, `get_task_stats` and the `dateFrom`/`dateTo` filter of `list_tasks` use the creation date. To group by service period, load tasks created from a few months before the period and filter by the service period yourself.
- **Default period**: the last full calendar month. **Comparison**: the same number of calendar months right before.

## Method

1. **Pin down the question**: measure, period, breakdown, comparison. Ask one short question only if the answer would change completely; otherwise assume and state it.
2. **Totals first.** `get_spend_summary` and `get_task_stats` for the period and the comparison period. Their counts are your completeness check; they are counted by payment and creation date, so a small difference from your own grouping by service period is expected: explain it rather than force the numbers to match.
3. **Load tasks for breakdowns.** 4dev.com does not yet group by subcontractor, project, service or month, so call `list_tasks` for the period (and the comparison period, and up to 6 months back for trends and forecasts), page through all results, month by month for long periods. Enrich only the rows you will show with `get_contractor`, `get_project`, `list_work_services`.
4. **Check completeness** against step 2. Reload missing pages or months; if still incomplete, say so.
5. **Calculate.** If you can run code, save the tasks as CSV with columns `id, subcontractor, project, service, status, currency, amount, total, date` and run `scripts/analyze.py` (usage below): it returns totals, breakdowns with shares, unit metrics, monthly history, forecast, insights, plan vs actual, and an optional Excel report. Without code, calculate carefully by hand and keep the tables small.
6. **Find what matters** (the script's `insights`, or by hand):
   - change of 20% or more against the comparison period, per currency;
   - new subcontractors with spend, and subcontractors who had spend before and none now;
   - the same subcontractor and service with an average task value changed by 20% or more;
   - one subcontractor with 40% or more of spend in a currency;
   - a task more than three times the median task in its currency;
   - projects over budget, when a budget was given.
   Explain each in one plain sentence with names and numbers. Pick the 2 to 4 that matter most; do not list every rule hit.
7. **Answer** in the format below.

## scripts/analyze.py

The script needs only Python 3 (and `openpyxl` for `--xlsx`). Run it by its path inside this skill's folder: `${CLAUDE_SKILL_DIR}/scripts/analyze.py` where that placeholder is filled in, otherwise `scripts/analyze.py` relative to this file.

```
python3 ${CLAUDE_SKILL_DIR}/scripts/analyze.py tasks.csv --from 2026-11-01 --to 2026-11-30 \
  [--compare previous|none] [--budget budget.csv --budget-by project|subcontractor|service] \
  [--history-months 6] [--xlsx report.xlsx] [--map amount=price,date=periodTo] \
  [--accepted paid] [--committed payment_processing,on_approval,progress,pending,dispute]
```

- `--map` renames input columns if yours differ. JSON input (a list of tasks) also works.
- `--accepted` and `--committed`: status codes that count as spend and as committed. The defaults are the glossary groups; change them only if 4dev.com returns other codes. Statuses in neither list are excluded and listed in `basis.other_statuses_excluded`: check that list and say if something important was left out.
- Budget file: CSV with columns `<project|subcontractor|service>, currency, budget`.
- Output: JSON to stdout; `--xlsx` writes sheets Итоги, Субподрядчики, Проекты, Услуги, По месяцам, Прогноз, Выводы, План и факт, Задачи.

## Answer format

1. **First line: the answer**, with the key numbers per currency. «В ноябре расходы 12 334 USD и 1 200 EUR, в USD в 4,8 раза больше, чем в октябре».
2. **What changed** (RU «Что изменилось»): 2 to 4 insights, one sentence each. «Рост почти целиком из одной задачи: Олег Ким, 9 270 USD при обычных 400–800 USD».
3. **Table** of the main breakdown, largest first, at most 10 rows plus «Остальные». Share in % within each currency.
4. **Chart** if the client can draw one and there are at least 3 points. One currency per axis.
5. **Notes**, one or two lines: period and comparison, date basis, statuses, amount used, completeness.

## Monthly report for the CFO

When asked for a report («отчёт за ноябрь для финдиректора», "monthly report"):

1. **Итоги**: spend per currency, change against the previous month and the same month of the previous year if data exists, committed amount («Удержано по открытым задачам»): the script counts open tasks whose service period ends in the report period; if the person asks what is held right now, take all open tasks from `list_tasks` instead.
2. **Что изменилось**: 3 to 5 insights.
3. **Субподрядчики**: top 10 with shares; new and stopped.
4. **Проекты**: spend per project; plan vs actual if a budget was given.
5. **Средние показатели**: average and median task, tasks per subcontractor.
6. **Прогноз на следующий месяц**: low, base and high per currency, and tasks already planned.
7. **Как считали**: the notes.

Offer the Excel file (`--xlsx`). Keep the chat answer to the summary and the top tables; the file holds the details.

## Plan vs actual

The person attaches a budget (any table) or writes it in chat. Find the dimension (project, subcontractor or service), currency and amount; show your reading of it and ask if unsure. Report: budget, actual, difference, % used, sorted by overrun. Items with spend and no budget go at the end as «нет в бюджете».

## Forecast

Base = average of the last 3 full months; trend = linear trend over up to 6 months; range = from the lowest to the highest of those and the last 3 months. Add tasks already planned for the month separately. Say that one large task can distort the trend and name it if the insights found one.

## Errors

- `forbidden`: no access to this data for the connected account; do not retry.
- `unavailable` or a connector error: retry once, then report which data is missing.
- Empty result: say there is no data for the period; do not present it as zero spend without saying so.
