#!/usr/bin/env python3
"""Portfolio tracker for the Casablanca Stock Exchange.

Run with:  python3 portfolio.py

All amounts are in Moroccan dirhams (MAD). The portfolio is saved to
portfolio.json, in the same folder as this file, after every change.
"""

import json
import math
import os
import re
import sys

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "portfolio.json")

# Example stocks used only when no portfolio.json exists yet.
EXAMPLE_TICKERS = ("IAM", "ATW", "BCP")  # Maroc Telecom, Attijariwafa Bank, BCP

MAX_SHARES = 1_000_000_000
MAX_PRICE = 1_000_000_000
TICKER_PATTERN = re.compile(r"^[A-Z0-9]{1,10}$")


# ---------------------------------------------------------------------------
# Storage
# ---------------------------------------------------------------------------

def example_portfolio():
    """Return the starting portfolio: three stocks with everything at zero."""
    return {t: {"shares": 0, "buy_price": 0.0, "current_price": 0.0}
            for t in EXAMPLE_TICKERS}


def is_valid_amount(value, maximum):
    """True if value is a finite number between 0 and maximum."""
    return (isinstance(value, (int, float))
            and not isinstance(value, bool)
            and 0 <= value <= maximum
            and math.isfinite(value))


def validate(data):
    """Check the content of the data file. Raise ValueError if it is invalid."""
    if not isinstance(data, dict):
        raise ValueError("unexpected file structure")
    for ticker, stock in data.items():
        if not TICKER_PATTERN.match(ticker) or not isinstance(stock, dict):
            raise ValueError("invalid entry: " + ticker)
        shares = stock.get("shares")
        if not (isinstance(shares, int) and is_valid_amount(shares, MAX_SHARES)):
            raise ValueError("invalid share count for " + ticker)
        for key in ("buy_price", "current_price"):
            if not is_valid_amount(stock.get(key), MAX_PRICE):
                raise ValueError("invalid " + key + " for " + ticker)
    return data


def save_portfolio(portfolio):
    """Write the portfolio to disk. Return True on success.

    The data goes to a temporary file first, so an interrupted save
    does not damage the existing portfolio.json.
    """
    temp_file = DATA_FILE + ".tmp"
    try:
        with open(temp_file, "w", encoding="utf-8") as handle:
            json.dump(portfolio, handle, indent=2)
        os.replace(temp_file, DATA_FILE)
        return True
    except OSError as error:
        print("Warning: could not save the portfolio ({}).".format(error))
        return False


def load_portfolio():
    """Load the saved portfolio, or create the example one on first run."""
    if not os.path.exists(DATA_FILE):
        portfolio = example_portfolio()
        save_portfolio(portfolio)
        return portfolio

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as handle:
            return validate(json.load(handle))
    except OSError as error:
        sys.exit("Cannot read {}: {}".format(DATA_FILE, error))
    except (ValueError, RecursionError) as error:
        # Keep the damaged file under another name instead of overwriting it.
        backup = DATA_FILE + ".bak"
        number = 1
        while os.path.exists(backup):
            number += 1
            backup = "{}.bak{}".format(DATA_FILE, number)
        try:
            os.replace(DATA_FILE, backup)
        except OSError as move_error:
            sys.exit("portfolio.json is damaged and cannot be moved: {}".format(move_error))
        print("portfolio.json is damaged ({}).".format(error))
        print("It was kept as {}. Starting with the examples.".format(os.path.basename(backup)))
        portfolio = example_portfolio()
        save_portfolio(portfolio)
        return portfolio


# ---------------------------------------------------------------------------
# Input helpers (an empty answer always cancels and returns None)
# ---------------------------------------------------------------------------

def ask(prompt):
    """Read one line from the user, without surrounding spaces."""
    return input(prompt).strip()


def ask_ticker():
    """Ask for a ticker made of letters and digits."""
    while True:
        text = ask("Ticker: ").upper()
        if not text:
            return None
        if TICKER_PATTERN.match(text):
            return text
        print("A ticker is 1 to 10 letters or digits, for example IAM.")


def ask_shares():
    """Ask for a whole number of shares greater than zero."""
    while True:
        text = ask("Number of shares: ").replace(" ", "")
        if not text:
            return None
        if re.match(r"^[0-9]{1,10}$", text) and 0 < int(text) <= MAX_SHARES:
            return int(text)
        print("Please enter a whole number greater than 0.")


def ask_price(prompt):
    """Ask for a price greater than zero, with at most two decimals.

    Both 105.50 and 105,50 are accepted. Limiting the decimals means that
    an ambiguous entry such as 1,000 is rejected instead of read as 1.
    """
    while True:
        text = ask(prompt).replace(" ", "").replace(",", ".")
        if not text:
            return None
        if re.match(r"^[0-9]{1,10}(\.[0-9]{1,2})?$", text) and 0 < float(text) <= MAX_PRICE:
            return float(text)
        print("Please enter a price above 0, for example 105.50 or 1250.")


def confirm(question):
    """Ask a yes/no question. Only 'y' or 'yes' means yes."""
    return ask(question + " (y/n): ").lower() in ("y", "yes")


def ask_existing_ticker(portfolio):
    """Ask for a ticker that is already in the portfolio."""
    if not portfolio:
        print("The portfolio is empty.")
        return None
    print("Stocks: " + ", ".join(portfolio))
    ticker = ask_ticker()
    if ticker is not None and ticker not in portfolio:
        print(ticker + " is not in the portfolio.")
        return None
    return ticker


# ---------------------------------------------------------------------------
# Actions
# ---------------------------------------------------------------------------

def add_stock(portfolio):
    """Add a stock, or fill in / replace the position of an existing one."""
    print("\nAdd a stock (press Enter to cancel)")
    ticker = ask_ticker()
    if ticker is None:
        return

    existing = portfolio.get(ticker)
    if existing and existing["shares"] > 0:
        question = "{} already holds {} shares. Replace this position?".format(
            ticker, existing["shares"])
        if not confirm(question):
            print("Nothing changed.")
            return

    shares = ask_shares()
    if shares is None:
        return
    buy_price = ask_price("Buy price per share (MAD): ")
    if buy_price is None:
        return

    current_price = existing["current_price"] if existing else 0.0
    portfolio[ticker] = {"shares": shares, "buy_price": buy_price,
                         "current_price": current_price}
    if save_portfolio(portfolio):
        print(ticker + " saved.")
    if current_price == 0:
        print("Use option 2 to enter its current price.")


def update_price(portfolio):
    """Change the current market price of a stock."""
    print("\nUpdate a current price (press Enter to cancel)")
    ticker = ask_existing_ticker(portfolio)
    if ticker is None:
        return
    price = ask_price("Current price per share (MAD): ")
    if price is None:
        return
    portfolio[ticker]["current_price"] = price
    if save_portfolio(portfolio):
        print(ticker + " price updated.")


def remove_stock(portfolio):
    """Delete a stock after confirmation."""
    print("\nRemove a stock (press Enter to cancel)")
    ticker = ask_existing_ticker(portfolio)
    if ticker is None:
        return
    if not confirm("Remove {}?".format(ticker)):
        print("Nothing changed.")
        return
    del portfolio[ticker]
    if save_portfolio(portfolio):
        print(ticker + " removed.")


# ---------------------------------------------------------------------------
# Display
# ---------------------------------------------------------------------------

def compute(stock):
    """Return (value, cost, gain, percent), or None if data is missing.

    A stock needs shares, a buy price and a current price before a gain or
    loss means anything.
    """
    if not (stock["shares"] and stock["buy_price"] and stock["current_price"]):
        return None
    value = stock["shares"] * stock["current_price"]
    cost = stock["shares"] * stock["buy_price"]
    gain = value - cost
    return value, cost, gain, gain / cost * 100


def signed(number):
    """Format a gain or loss with its sign."""
    if round(number, 2) == 0:
        return "0.00"
    return "{:+,.2f}".format(number)


def show_portfolio(portfolio, sort_by_gain=False):
    """Print the table and the totals.

    With sort_by_gain, rows go from the biggest gain in dirhams to the
    biggest loss. Incomplete stocks come last.
    """
    if not portfolio:
        print("\nThe portfolio is empty.")
        return

    rows = [(ticker, stock, compute(stock)) for ticker, stock in portfolio.items()]
    if sort_by_gain:
        rows.sort(key=lambda row: (row[2] is None, -row[2][2] if row[2] else 0))

    line_format = "{:<10} {:>8} {:>11} {:>11} {:>14} {:>14} {:>9}"
    header = line_format.format("Ticker", "Shares", "Buy", "Current",
                                "Value", "Gain/Loss", "Percent")
    separator = "-" * len(header)

    print()
    print("Sorted by gain/loss (MAD)" if sort_by_gain else "Portfolio (MAD)")
    print(separator)
    print(header)
    print(separator)

    total_value = total_cost = 0.0
    incomplete = []

    for ticker, stock, result in rows:
        if result is None:
            incomplete.append(ticker)
            value_text = gain_text = percent_text = "-"
        else:
            value, cost, gain, percent = result
            total_value += value
            total_cost += cost
            value_text = "{:,.2f}".format(value)
            gain_text = signed(gain)
            percent_text = signed(percent) + "%"
        print(line_format.format(
            ticker,
            stock["shares"],
            "{:,.2f}".format(stock["buy_price"]),
            "{:,.2f}".format(stock["current_price"]),
            value_text, gain_text, percent_text))

    print(separator)
    total_gain = total_value - total_cost
    print("Total portfolio value : {:,.2f} MAD".format(total_value))
    if total_cost:
        print("Total gain/loss       : {} MAD ({}%)".format(
            signed(total_gain), signed(total_gain / total_cost * 100)))
    else:
        print("Total gain/loss       : -")
    if incomplete:
        print("Not counted in totals (missing shares or price): " + ", ".join(incomplete))


# ---------------------------------------------------------------------------
# Main menu
# ---------------------------------------------------------------------------

MENU = """
=== Bourse Maroc Tracker ===
1. Add a stock
2. Update a current price
3. Remove a stock
4. Show portfolio
5. Show portfolio sorted by gain/loss
0. Quit"""


def main():
    """Load the portfolio and run the menu until the user quits."""
    try:
        portfolio = load_portfolio()
        actions = {
            "1": add_stock,
            "2": update_price,
            "3": remove_stock,
            "4": show_portfolio,
            "5": lambda data: show_portfolio(data, sort_by_gain=True),
        }
        while True:
            print(MENU)
            choice = ask("Choice: ")
            if choice == "0":
                break
            action = actions.get(choice)
            if action:
                action(portfolio)
            else:
                print("Please choose a number from the menu.")
    except (KeyboardInterrupt, EOFError):
        # Ctrl+C or Ctrl+D: leave quietly. Changes are already saved.
        print()
    except UnicodeDecodeError:
        print("\nThe terminal sent unreadable characters. Please restart the program.")
    print("Goodbye.")


if __name__ == "__main__":
    main()
