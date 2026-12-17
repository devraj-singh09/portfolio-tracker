"""Portfolio Tracker - a simple command-line investment tracker.

Concepts used: functions, classes/objects, inheritance, lists & dicts,
file handling (JSON/CSV) and exception handling.
"""

import csv
import json
import os

DATA_FILE = "portfolio.json"


class Investment:
    """A single holding in the portfolio."""

    asset_type = "Generic"

    def __init__(self, symbol, name, quantity, buy_price, current_price=None):
        self.symbol = symbol.upper()
        self.name = name
        self.quantity = quantity
        self.buy_price = buy_price
        self.current_price = current_price if current_price is not None else buy_price

    @property
    def invested(self):
        return self.quantity * self.buy_price

    @property
    def current_value(self):
        return self.quantity * self.current_price

    @property
    def profit_loss(self):
        return self.current_value - self.invested

    @property
    def return_pct(self):
        return (self.profit_loss / self.invested * 100) if self.invested else 0.0

    def to_dict(self):
        return {
            "type": self.asset_type,
            "symbol": self.symbol,
            "name": self.name,
            "quantity": self.quantity,
            "buy_price": self.buy_price,
            "current_price": self.current_price,
        }


class Stock(Investment):
    asset_type = "Stock"


class MutualFund(Investment):
    asset_type = "Mutual Fund"


class Crypto(Investment):
    asset_type = "Crypto"


ASSET_CLASSES = {"Stock": Stock, "Mutual Fund": MutualFund, "Crypto": Crypto}


class Portfolio:
    """Collection of investments with save/load and reporting."""

    def __init__(self):
        self.holdings = {}  # symbol -> Investment

    def add(self, investment):
        if investment.symbol in self.holdings:
            raise ValueError(f"{investment.symbol} already exists. Use update price instead.")
        self.holdings[investment.symbol] = investment

    def remove(self, symbol):
        if self.holdings.pop(symbol.upper(), None) is None:
            raise KeyError(f"{symbol.upper()} not found.")

    def update_price(self, symbol, new_price):
        holding = self.holdings.get(symbol.upper())
        if holding is None:
            raise KeyError(f"{symbol.upper()} not found.")
        holding.current_price = new_price

    @property
    def total_invested(self):
        return sum(h.invested for h in self.holdings.values())

    @property
    def total_value(self):
        return sum(h.current_value for h in self.holdings.values())

    @property
    def total_profit_loss(self):
        return self.total_value - self.total_invested

    def best_and_worst(self):
        if not self.holdings:
            return None, None
        ranked = sorted(self.holdings.values(), key=lambda h: h.return_pct)
        return ranked[-1], ranked[0]

    def save(self, path=DATA_FILE):
        with open(path, "w") as f:
            json.dump([h.to_dict() for h in self.holdings.values()], f, indent=2)

    def load(self, path=DATA_FILE):
        if not os.path.exists(path):
            return
        with open(path) as f:
            for item in json.load(f):
                cls = ASSET_CLASSES.get(item["type"], Investment)
                self.holdings[item["symbol"]] = cls(
                    item["symbol"], item["name"], item["quantity"],
                    item["buy_price"], item["current_price"],
                )

    def export_csv(self, path="portfolio_report.csv"):
        with open(path, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Symbol", "Name", "Type", "Qty", "Buy", "Current",
                             "Invested", "Value", "P/L", "Return %"])
            for h in self.holdings.values():
                writer.writerow([h.symbol, h.name, h.asset_type, h.quantity,
                                 h.buy_price, h.current_price, round(h.invested, 2),
                                 round(h.current_value, 2), round(h.profit_loss, 2),
                                 round(h.return_pct, 2)])
        return path

    def print_summary(self):
        if not self.holdings:
            print("\nPortfolio is empty.")
            return
        header = f"{'Symbol':<8}{'Type':<12}{'Qty':>8}{'Buy':>10}{'Now':>10}{'P/L':>12}{'Ret%':>9}"
        print("\n" + header)
        print("-" * len(header))
        for h in self.holdings.values():
            print(f"{h.symbol:<8}{h.asset_type:<12}{h.quantity:>8g}{h.buy_price:>10.2f}"
                  f"{h.current_price:>10.2f}{h.profit_loss:>12.2f}{h.return_pct:>8.2f}%")
        print("-" * len(header))
        print(f"Invested : {self.total_invested:,.2f}")
        print(f"Value    : {self.total_value:,.2f}")
        print(f"P/L      : {self.total_profit_loss:,.2f}")
        best, worst = self.best_and_worst()
        print(f"Best     : {best.symbol} ({best.return_pct:.2f}%)")
        print(f"Worst    : {worst.symbol} ({worst.return_pct:.2f}%)")


def ask_float(prompt):
    while True:
        try:
            value = float(input(prompt))
            if value <= 0:
                raise ValueError
            return value
        except ValueError:
            print("Please enter a positive number.")


def choose_type():
    types = list(ASSET_CLASSES)
    for i, t in enumerate(types, 1):
        print(f"  {i}. {t}")
    while True:
        choice = input("Type number: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(types):
            return ASSET_CLASSES[types[int(choice) - 1]]
        print("Invalid choice.")


MENU = """
===== PORTFOLIO TRACKER =====
1. Add investment
2. Update current price
3. Remove investment
4. View portfolio
5. Export CSV report
6. Exit
"""


def main():
    portfolio = Portfolio()
    portfolio.load()

    while True:
        print(MENU)
        choice = input("Choose: ").strip()
        try:
            if choice == "1":
                cls = choose_type()
                symbol = input("Symbol: ").strip()
                name = input("Name: ").strip()
                qty = ask_float("Quantity: ")
                price = ask_float("Buy price: ")
                portfolio.add(cls(symbol, name, qty, price))
                print("Added.")
            elif choice == "2":
                portfolio.update_price(input("Symbol: ").strip(), ask_float("New price: "))
                print("Updated.")
            elif choice == "3":
                portfolio.remove(input("Symbol: ").strip())
                print("Removed.")
            elif choice == "4":
                portfolio.print_summary()
            elif choice == "5":
                print("Saved to", portfolio.export_csv())
            elif choice == "6":
                portfolio.save()
                print("Portfolio saved. Bye!")
                break
            else:
                print("Invalid option.")
        except (ValueError, KeyError) as err:
            print("Error:", err)
        portfolio.save()


if __name__ == "__main__":
    main()