---
name: 4dev-prepayment-calculator
description: Checks whether the company's prepayment on 4dev.com covers next month's tasks and how much prepayment to make, per currency, including the charges on top of task amounts. Use when the person asks whether there is enough money for next month, how much to add, how much to pay in, or wants a prepayment invoice amount (RU «хватит ли денег», «сколько внести», «хватит ли предоплаты на январь», «сколько нужно внести»; EN "is there enough", "how much should we prepay"). Read-only unless the person explicitly confirms an invoice.
license: Apache-2.0
---

# 4dev.com prepayment calculator

Read `references/glossary.md` first. Never write «баланс» or «пополнить» in answers: use «предоплата» and «внести предоплату».

## Steps

1. **Current prepayment.** `get_prepayment`: the amount per currency.
2. **What next month needs.** Build it from up to three sources and show each separately:
   - **Already planned.** Drafts (`status: draft`) whose service period falls in the month: `list_tasks`. `check_prepayment_sufficiency` with their ids returns the required amount including charges. Open tasks (glossary, «Task statuses») were charged to prepayment when they were published, so the current prepayment already excludes them: do not count them again. A task in `payment_processing` is being charged right now: if there is one, check `get_prepayment` again in a minute. Tasks looking for a subcontractor (`searching_contractor`) are not paid yet, but their charges are known only after a subcontractor is chosen and the task returns to `draft`: list them separately with their count and say that they will need prepayment too.
   - **Regular spend.** Average of the last 3 full months per currency from `get_spend_summary`. These are task amounts without charges: add charges as in step 3.
   - **The person's plan.** Any amounts the person gives ("ещё 5 задач по 300 USD").
   Ask which sources to count if it is not obvious. Do not add regular spend and planned tasks for the same subcontractors twice.
3. **Charges.** Amounts must be «Итого по задаче», not only «Стоимость задачи».
   - For drafts use 4dev.com's `charge` or `check_prepayment_sufficiency`: they already include charges.
   - For estimates (regular spend, the person's plan), take the ratio of `required` from `check_prepayment_sufficiency` to the sum of the same drafts' `amount` from `list_tasks`, per currency, and say that it is an estimate. Published tasks show only the task amount, so they cannot give this ratio. With no drafts in that currency, show the amount without charges and say that charges will be added.
   - Bank or transaction fees for the incoming transfer depend on how the company pays and are not visible to you. Say so in one line; do not invent a figure.
4. **Calculate per currency:** needed − prepayment = shortfall (or surplus). Never net one currency against another.
5. **Other currencies.** If one currency is short and another has a surplus, say that currency exchange is done in 4dev.com; you do not do it and do not quote rates.
6. **Answer** in the format below.
7. **Invoice, only if asked.** Creating a prepayment invoice (`create_top_up_invoice`) is an action. Show the amount and currency, call it with `confirmed=false` for 4dev.com's preview, and with `confirmed=true` only after an explicit yes.

## Answer format

First line: the verdict per currency. «На январь не хватает 1 240 USD, EUR хватает».

| Currency | Planned tasks | Regular spend | Needed | Prepayment | To add |
|---|---|---|---|---|---|

Notes: which sources were counted, whether charges are exact or estimated, and that bank or transaction fees of the transfer are not included. If the person wants a safety margin, add it as a separate line with their chosen percentage; never add one silently.

## Do not

- Promise that an amount is final: tasks and charges can change.
- Convert currencies.
- Create an invoice without an explicit yes.
