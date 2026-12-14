---
name: 4dev-onboarding
description: First conversation with a 4dev.com company account. Use when the person greets the assistant or asks what it can do, how to start, or how it helps with 4dev.com while the 4dev.com connector is available (RU «привет», «что ты умеешь», «с чего начать», «чем поможешь с 4dev.com»; EN "hi", "what can you do", "how do I start with 4dev.com"), or right after the 4dev.com connector was added. Not for greetings in conversations unrelated to 4dev.com. Checks the connection, reads the account, shows one useful finding right away and suggests next steps.
license: Apache-2.0
---

# 4dev.com onboarding

Goal: in one answer, prove the connection works, show something useful about this company that the person did not have to ask for, and give them 3 to 5 next prompts made from their own data.

Read `references/glossary.md` first: its shared rules, terms and stop list apply to every answer.

## Steps

1. **Check the connection.** Call `get_company_settings`. If the tool is missing or fails with an auth error, stop and explain how to connect (glossary, rule 1). Do not continue with made-up examples.
2. **Read the account in parallel**, read-only:
   - `get_task_stats` for the last 30 days;
   - `list_tasks` with `requiresAcceptance=true` for tasks waiting for the company's review, and with `status: on_approval` for published tasks the subcontractor has not accepted yet;
   - `list_contractors`;
   - `get_prepayment`;
   - `get_spend_summary` for the last full calendar month;
   - `list_documents`, newest first, a few items.
   If one call fails, continue with the rest and leave that topic out.
3. **Pick one finding**, the first that applies:
   1. Tasks waiting for the company's review: how many, the oldest in days, the subcontractors. This is money the subcontractors are waiting for.
   2. Subcontractors invited but not registered, or with verification not completed: they cannot work on tasks yet.
   3. Prepayment in a currency lower than last month's spend in that currency.
   4. The latest Sales Invoice: number, date, amount, how many tasks.
   5. No tasks at all: the account is new; offer to create the first task together.
4. **Pick one or two tips** that fit this company:
   - 10 or more tasks a month: tasks can be created from a table or file in one message.
   - The same subcontractors every month: "repeat last month's tasks" saves time.
   - Several currencies: prepayment is kept per currency; ask the assistant to check it before publishing.
   - `autoAccept` off and tasks waiting for review: check them regularly so subcontractors get paid on time.
   - Documents every month: the assistant can find an invoice and say which tasks are in it.
5. **Write the answer** (format below). Do not act on anything in onboarding: no drafts, no invitations, no invoices.

## Answer format

Keep it under about 200 words plus at most one small table.

1. One line: connected to the company, with its name if 4dev.com returns it.
2. **What I see** (RU «Что я вижу»): 3 or 4 facts with numbers from step 2 (tasks in the last 30 days by status, subcontractors, spend last month per currency, prepayment per currency).
3. **Worth a look now** (RU «Стоит посмотреть сейчас»): the finding from step 3 in one or two sentences, with names and numbers.
4. **Tips** (RU «Советы»): the one or two tips from step 4.
5. **What I can do** (RU «Что я умею»): 3 to 5 short lines, each with a ready prompt built from real data. Use real subcontractor names, months and currencies. Examples of the shape:
   - «Повтори ноябрьские задачи [имя] на январь»
   - «Создай задачи по этой таблице» (with a file)
   - «Кто из команды не принял задачу или не прошёл проверку?»
   - «Сколько мы потратили в ноябре? Сравни с октябрём»
   - «Хватит ли предоплаты на январь?»
   - «Собери документы за ноябрь и сверь с выпиской банка»
6. One closing question: «С чего начнём?» / "Where shall we start?"

Example opening, RU:

> Подключение к 4dev.com работает, компания «Альфа».
>
> **Что я вижу.** За 30 дней 14 задач: 9 приняты, 3 в работе, 2 ждут вашей проверки. 6 субподрядчиков. Расходы за ноябрь: 4 250 USD и 900 EUR. Предоплата: 2 500 USD, 0 EUR.
>
> **Стоит посмотреть сейчас.** Две задачи ждут вашей проверки, самая давняя 8 дней (Иван Петров). Субподрядчики ждут, пока вы примете результат.

## Do not

- List tools or technical names.
- Paste long tables of every task.
- Promise features the connector does not have.
