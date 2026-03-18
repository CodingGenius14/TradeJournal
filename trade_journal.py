import sqlite3
import datetime
import tabulate


def init_db():
    connection = sqlite3.connect("trade_journal.db")
    cursor = connection.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS trades (
            id INTEGER PRIMARY KEY,
            ticker TEXT,
            direction TEXT,
            entry_price REAL,
            exit_price REAL,
            shares INTEGER,
            date TEXT,
            status TEXT,
            pnl REAL
        )
    ''')

    connection.commit()

    return connection, cursor


def calc_pnl(direction, entry, exit, shares):
    if exit is None or entry is None or shares is None:
        return None
    if direction.lower() == "long":
        pnl = (exit - entry) * shares
    elif direction.lower() == "short":
        pnl = (entry - exit) * shares
    else:
        return None
    return pnl


def add_trade(ticker, direction, entry_price, exit_price, shares, date=None, cursor: sqlite3.Cursor = None, connection: sqlite3.Connection = None):
    if date is None:
        date = datetime.datetime.now().strftime('%Y-%m-%d')
    
    # Determine status based on exit_price
    status = "closed" if exit_price is not None else "open"
    
    # Calculate P&L
    pnl = calc_pnl(direction, entry_price, exit_price, shares)
    
    sql_insert_querry = '''INSERT INTO trades (ticker, entry_price, exit_price, shares, direction, date, status, pnl) VALUES (?, ?, ?, ?, ?, ?, ?, ?)'''
    
    data_tuple = (ticker, entry_price, exit_price, shares, direction, date, status, pnl)

    cursor.execute(sql_insert_querry, data_tuple)

    connection.commit()

    print(f"Record for {ticker} inserted successfully on {date} [{status.upper()}]")


def view_all_trades(cursor: sqlite3.Cursor):
    cursor.execute('SELECT * FROM trades')
    rows = cursor.fetchall()

    if rows:
        print_trades_table(rows)
    else:
        print("No trades found")


def filter_trades(cursor: sqlite3.Cursor):
    print("\nFilter by:")
    print("1. Ticker")
    print("2. Date")
    print("3. Date Range")
    
    choice = input("Enter choice (1-3): ").strip()
    
    if choice == "1":
        ticker = input("Enter ticker symbol: ").strip().upper()
        cursor.execute('SELECT * FROM trades WHERE ticker = ?', (ticker,))
        rows = cursor.fetchall()
        if rows:
            print_trades_table(rows)
        else:
            print(f"No trades found for {ticker}")
    
    elif choice == "2":
        date = input("Enter date (YYYY-MM-DD): ").strip()
        cursor.execute('SELECT * FROM trades WHERE date = ?', (date,))
        rows = cursor.fetchall()
        if rows:
            print_trades_table(rows)
        else:
            print(f"No trades found for {date}")
    
    elif choice == "3":
        start_date = input("Enter start date (YYYY-MM-DD): ").strip()
        end_date = input("Enter end date (YYYY-MM-DD): ").strip()
        cursor.execute('SELECT * FROM trades WHERE date BETWEEN ? AND ?', (start_date, end_date))
        rows = cursor.fetchall()
        if rows:
            print_trades_table(rows)
        else:
            print(f"No trades found between {start_date} and {end_date}")
    
    else:
        print("Invalid choice")


def update_trade(cursor: sqlite3.Cursor, connection: sqlite3.Connection):
    trade_id = input("Enter trade ID to update: ").strip()
    
    # Check if trade exists and get current values
    cursor.execute('SELECT direction, entry_price, exit_price, shares FROM trades WHERE id = ?', (trade_id,))
    trade = cursor.fetchone()
    if not trade:
        print(f"No trade found with ID {trade_id}")
        return
    
    direction, entry_price, exit_price, shares = trade
    
    print("\nWhat would you like to update?")
    print("1. Ticker")
    print("2. Direction")
    print("3. Entry Price")
    print("4. Exit Price")
    print("5. Shares")
    print("6. Date")
    
    choice = input("Enter choice (1-6): ").strip()
    
    if choice == "1":
        new_ticker = input("Enter new ticker: ").strip().upper()
        cursor.execute('UPDATE trades SET ticker = ? WHERE id = ?', (new_ticker, trade_id))
    elif choice == "2":
        direction = input("Enter new direction (long/short): ").strip().lower()
        cursor.execute('UPDATE trades SET direction = ? WHERE id = ?', (direction, trade_id))
        # Recalculate P&L
        pnl = calc_pnl(direction, entry_price, exit_price, shares)
        cursor.execute('UPDATE trades SET pnl = ? WHERE id = ?', (pnl, trade_id))
    elif choice == "3":
        entry_price = float(input("Enter new entry price: ").strip())
        cursor.execute('UPDATE trades SET entry_price = ? WHERE id = ?', (entry_price, trade_id))
        # Recalculate P&L
        pnl = calc_pnl(direction, entry_price, exit_price, shares)
        cursor.execute('UPDATE trades SET pnl = ? WHERE id = ?', (pnl, trade_id))
    elif choice == "4":
        exit_price = float(input("Enter new exit price: ").strip())
        cursor.execute('UPDATE trades SET exit_price = ?, status = ? WHERE id = ?', (exit_price, "closed", trade_id))
        # Recalculate P&L
        pnl = calc_pnl(direction, entry_price, exit_price, shares)
        cursor.execute('UPDATE trades SET pnl = ? WHERE id = ?', (pnl, trade_id))
    elif choice == "5":
        shares = int(input("Enter new shares: ").strip())
        cursor.execute('UPDATE trades SET shares = ? WHERE id = ?', (shares, trade_id))
        # Recalculate P&L
        pnl = calc_pnl(direction, entry_price, exit_price, shares)
        cursor.execute('UPDATE trades SET pnl = ? WHERE id = ?', (pnl, trade_id))
    elif choice == "6":
        new_date = input("Enter new date (YYYY-MM-DD): ").strip()
        cursor.execute('UPDATE trades SET date = ? WHERE id = ?', (new_date, trade_id))
    else:
        print("Invalid choice")
        return
    
    connection.commit()
    print(f"Trade ID {trade_id} updated successfully")


def delete_trade(cursor: sqlite3.Cursor, connection: sqlite3.Connection):
    trade_id = input("Enter trade ID to delete: ").strip()
    
    # Check if trade exists
    cursor.execute('SELECT * FROM trades WHERE id = ?', (trade_id,))
    if not cursor.fetchone():
        print(f"No trade found with ID {trade_id}")
        return
    
    confirm = input(f"Are you sure you want to delete trade ID {trade_id}? (yes/no): ").strip().lower()
    
    if confirm == "yes":
        cursor.execute('DELETE FROM trades WHERE id = ?', (trade_id,))
        connection.commit()
        print(f"Trade ID {trade_id} deleted successfully")
    else:
        print("Deletion cancelled")


def print_trades_table(rows):
    headers = ['ID', 'Ticker', 'Direction', 'Entry Price', 'Exit Price', 'Shares', 'Date', 'Status', 'P&L']
    print(tabulate.tabulate(rows, headers=headers, tablefmt='grid'))


def calculate_overall_pnl(cursor: sqlite3.Cursor):
    cursor.execute('SELECT COALESCE(SUM(pnl), 0) FROM trades WHERE pnl IS NOT NULL')
    result = cursor.fetchone()
    total_pnl = result[0] if result else 0
    print(f"Overall P&L: ${total_pnl:.2f}")


def main_menu(cursor: sqlite3.Cursor, connection: sqlite3.Connection):
    while True:
        print("\n" + "="*40)
        print("TRADE JOURNAL MENU")
        print("="*40)
        print("1. Add Trade")
        print("2. View All Trades")
        print("3. Filter Trades")
        print("4. Update Trade")
        print("5. Delete Trade")
        print("6. View Overall P&L")
        print("7. Exit")
        print("="*40)
        
        choice = input("Enter your choice (1-7): ").strip()
        
        if choice == "1":
            ticker = input("Enter ticker: ").strip().upper()
            direction = input("Enter direction (long/short): ").strip().lower()
            entry_price = float(input("Enter entry price: ").strip())
            
            has_exit = input("Has this trade exited? (yes/no): ").strip().lower()
            exit_price = None
            if has_exit == "yes":
                exit_price = float(input("Enter exit price: ").strip())
            
            shares = int(input("Enter shares: ").strip())
            
            use_today = input(f"Use today's date ({datetime.datetime.now().strftime('%Y-%m-%d')})? (yes/no): ").strip().lower()
            if use_today == "yes":
                date = None
            else:
                date = input("Enter date (YYYY-MM-DD): ").strip()
            
            add_trade(ticker, direction, entry_price, exit_price, shares, date, cursor, connection)
        
        elif choice == "2":
            view_all_trades(cursor)
        
        elif choice == "3":
            filter_trades(cursor)
        
        elif choice == "4":
            update_trade(cursor, connection)
        
        elif choice == "5":
            delete_trade(cursor, connection)
        
        elif choice == "6":
            calculate_overall_pnl(cursor)
        
        elif choice == "7":
            print("Exiting Trade Journal. Goodbye!")
            connection.close()
            break
        
        else:
            print("Invalid choice. Please try again.")


def main():
    connection, cursor = init_db()
    main_menu(cursor, connection)


if __name__ == "__main__":
    main()