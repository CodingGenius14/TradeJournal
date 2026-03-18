# Trade Journal App

## What this app tracks and why

This app tracks stock trades, including ticker symbol, direction (long/short), entry and exit prices, number of shares, trade date, status, and profit/loss for each trade. I chose this project because journaling trades in a structured way makes it easier to review decisions, measure performance, and improve trading discipline over time.

## Database schema

The app uses SQLite and creates one table named `trades`.

| Column      | Data Type           | Description                                        |
| ----------- | ------------------- | -------------------------------------------------- |
| id          | INTEGER PRIMARY KEY | Unique ID for each trade                           |
| ticker      | TEXT                | Stock ticker symbol (example: AAPL)                |
| direction   | TEXT                | Trade direction (`long` or `short`)                |
| entry_price | REAL                | Entry price per share                              |
| exit_price  | REAL                | Exit price per share (can be NULL for open trades) |
| shares      | INTEGER             | Number of shares traded                            |
| date        | TEXT                | Date of the trade in YYYY-MM-DD format             |
| status      | TEXT                | Trade status (`open` or `closed`)                  |
| pnl         | REAL                | Profit/Loss value (can be NULL when trade is open) |

## How to run the app

### Requirements

- Python 3
- `tabulate` library

### Install dependency

```bash
pip install tabulate
```

### Run command

```bash
python trade_journal.py
```

When the app starts, it automatically creates a local SQLite database file named `trade_journal.db` if it does not already exist.

## CRUD operations

### Create (Add Trade)

- Menu option: `1. Add Trade`
- User enters ticker, direction, entry price, shares, optional exit price, and date.
- App inserts a new record into the `trades` table.

### Read (View/Filter Trades)

- Menu option: `2. View All Trades` to list all records.
- Menu option: `3. Filter Trades` to search by ticker, exact date, or date range.
- App reads data from the `trades` table and displays results in a formatted table.

### Update (Edit Trade)

- Menu option: `4. Update Trade`
- User enters a trade ID, selects a field to update (ticker, direction, prices, shares, or date), and provides the new value.
- App updates the existing record and recalculates P&L when applicable.

### Delete (Remove Trade)

- Menu option: `5. Delete Trade`
- User enters a trade ID and confirms deletion.
- App deletes the selected record from the `trades` table.
