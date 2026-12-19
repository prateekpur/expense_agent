# Expense Agent

A command-line personal expense assistant. Ask questions in plain English to add, update, delete, list, and analyze expenses stored in a local SQLite database.

The main app is the tool-calling agent in `app/expense_agent.py`. It uses OpenAI (`gpt-4o-mini`) and looks up real expense data through tools.

## Requirements

- Python 3.11 or newer
- An OpenAI API key

## Setup

From the project root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```bash
OPENAI_API_KEY=your_api_key_here
```

The first run creates `expenses.db` in the project root if it does not already exist.

## Run the agent

```bash
python -m app.expense_agent
```

Type a question at the prompt. Type `quit` or `exit` to stop.

Example questions:

```text
Add a $12.50 grocery expense for milk on 2026-11-24
List all expenses
What is my total spending?
How much did I spend on groceries?
Show expenses from 2026-11-01 to 2026-11-30
What was my largest expense?
Give me a monthly summary for November 2026
Compare October 2026 and November 2026
Update expense 3 to $15.00, groceries, milk, 2026-11-24
Delete expense 3
```

The agent is instructed to use tools for expense amounts and records. Dates work best as `YYYY-MM-DD`.

## Other entry points

These scripts are also in the repo:

```bash
# Plain chat with conversation history. Does not call expense tools.
python main.py

# LangGraph analysis flow. Classifies one hardcoded question and prints a report.
python -m app.expense_graph
```

`app/expense_graph.py` currently runs with a sample question in the `if __name__ == "__main__"` block. Edit `user_question` in that block to try a different request.

## Tests

```bash
pytest
```

Notes:

- Service tests write to `expenses.db`.
- Some graph tests call the OpenAI API, so they need a valid `OPENAI_API_KEY`.

## Project layout

```text
main.py                      Simple chat loop
app/expense_agent.py         Tool-calling CLI agent
app/expense_graph.py         LangGraph analysis workflow
app/expense_tools.py         LangChain tools used by the agent
app/expense_service.py       Database queries and expense logic
app/expense_request_parser.py  Extracts intent, category, and dates from a question
app/models.py                Expense table definition
app/database.py              SQLite engine and session setup
app/schemas.py               Structured request schema
app/prompts.py               Parser prompt
app/llm_service.py           Plain LLM chat used by main.py
tests/                       Pytest suite
expenses.db                  Local SQLite database
```

## Data

Each expense has:

- `id`
- `amount_cents` (stored in cents; `$12.50` is `1250`)
- `category`
- `description`
- `expense_date`
- `created_at`

The database file is `expenses.db` in the project root.
