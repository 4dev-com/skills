---
name: 4dev-document-audit
description: Collects the company's 4dev.com documents for a period, checks them against tasks and against another system such as a bank statement, accounting or HRIS export, and lists mismatches and unusual items. Use when the person asks for documents for a month, a reconciliation, closing the month or year, or to compare 4dev.com with their bank or accounting data (RU «выгрузи документы за месяц», «сверь с выпиской», «сверка», «закрытие месяца», «найди расхождения»; EN "documents for November", "reconcile with our bank statement", "find discrepancies"). Read-only.
license: Apache-2.0
---

# 4dev.com document audit

Read `references/glossary.md` first: shared rules, terms and stop list.

## Steps

1. **Period.** Default: the last full calendar month. Say which period you use.
2. **Collect documents.** `list_documents` for the period; `get_document` for each: kind, number, date, amount, currency and text. The text names the tasks a document covers (e.g. "Task #11975"). Offer `download_document` only if the person wants the files.
3. **Build the register**: Document | Kind | Date | Amount | Currency | Tasks.
4. **Internal checks** against tasks (`list_tasks`, paid tasks, `status: paid`). Its `dateFrom`/`dateTo` filter uses the task's creation date, while a document follows payment: load tasks created from a few months before the period, otherwise paid tasks show up as missing from documents when they are not.
   - paid tasks not found in any document;
   - a document whose amount differs from the sum of its tasks' amounts. Task amounts from `list_tasks` do not include charges and a document may include them: show the difference and say so, do not call it an error;
   - the same task in two documents of the same kind;
   - duplicate documents: same kind, amount, currency and date;
   - amounts far from the usual for that subcontractor (more than twice the median of their last 6 months): flag for checking, do not judge.
5. **External comparison**, when the person attaches a file (CSV, XLSX, PDF statement):
   - Find the columns: date, amount, currency, reference or description, counterparty. If unsure, show your mapping and ask.
   - Match in this order: document number found in the reference; then same amount and currency within ±5 days.
   - If you can run code, use `scripts/reconcile.py` (usage below). Otherwise match by hand, row by row.
   - Report: matched; only in 4dev.com; only in the other file; matched with a different amount or date.
6. **Answer** (format below). Offer the full register and comparison as a CSV or spreadsheet.

## scripts/reconcile.py

The script needs only Python 3. Run it by its path inside this skill's folder: `${CLAUDE_SKILL_DIR}/scripts/reconcile.py` where that placeholder is filled in, otherwise `scripts/reconcile.py` relative to this file.

```
python3 ${CLAUDE_SKILL_DIR}/scripts/reconcile.py fourdev.csv other.csv --out report.csv \
  [--date-window 5] [--a-cols date,amount,currency,number] [--b-cols date,amount,currency,reference]
```

Both files: CSV with a header row. `--a-cols` and `--b-cols` name the columns in each file in the order date, amount, currency, number or reference. Dates as YYYY-MM-DD or DD.MM.YYYY; amounts with `.` or `,` as the decimal separator; spaces as thousand separators are allowed. Prints a JSON summary; writes every row with its match status to `--out`.

## Answer format

1. First line: «За ноябрь 12 документов на 8 450 USD и 1 200 EUR. Расхождений: 2.»
2. **Расхождения / Discrepancies**: a table, each line with what differs and where to look.
3. **Стоит проверить / Worth checking**: unusual items, stated as facts.
4. **Всё совпало / Matched**: one line with the count.
5. Notes: period, sources, matching rules used.

## Do not

- Call a discrepancy an error or fraud. Say what differs and let the person check.
- Change anything on 4dev.com.
- Convert currencies to match amounts.
