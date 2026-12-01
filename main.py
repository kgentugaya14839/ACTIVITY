import csv
import json
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent
CSV_FILE = BASE / "products.csv"
INVENTORY_FILE = BASE / "inventory.json"
TRANSACTIONS_FILE = BASE / "transactions.json"


def save_json(filename, data):
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


def load_inventory():
    if INVENTORY_FILE.exists():
        with open(INVENTORY_FILE, "r") as file:
            return json.load(file)

    products = []

    with open(CSV_FILE, "r", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            row["price"] = float(row["price"])
            row["stock"] = int(row["stock"])
            products.append(row)

    save_json(INVENTORY_FILE, products)
    return products


def load_transactions():
    if TRANSACTIONS_FILE.exists():
        with open(TRANSACTIONS_FILE, "r") as file:
            return json.load(file)

    save_json(TRANSACTIONS_FILE, [])
    return []


def display_products(products):
    print("\n========== AVAILABLE PRODUCTS ==========")
    print(f"{'ID':<10}{'Product':<20}{'Price':>12}{'Stock':>8}")

    for product in products:
        print(
            f"{product['product_id']:<10}"
            f"{product['product_name']:<20}"
            f"{product['price']:>12,.2f}"
            f"{product['stock']:>8}"
            )


def find_product(products, product_id):
    for product in products:
        if product["product_id"] == product_id:
            return product

    raise ValueError("Product ID does not exist.")


def discount_rate(total):
    if total >= 10000:
        return 0.15
    elif total >= 5000:
        return 0.10
    elif total >= 2000:
        return 0.05
    else:
        return 0


def purchase_products(products, transactions):
    cart = []

    display_products(products)

    while True:
        product_id = input(
            "\nEnter product ID (DONE or CANCEL): "
        ).strip().upper()

        if product_id == "CANCEL":
            print("Transaction cancelled.")
            return

        if product_id == "DONE":
            if not cart:
                print("Error: Your cart is empty.")
                continue
            break

        try:
            product = find_product(products, product_id)

            quantity = int(input("Enter quantity: "))

            if quantity <= 0:
                raise ValueError(
                    "Quantity must be greater than zero."
                )

            reserved = sum(
                item["quantity"]
                for item in cart
                if item["product_id"] == product_id
            )

            if reserved + quantity > product["stock"]:
                raise ValueError("Insufficient stock.")

            cart.append({
                "product_id": product_id,
                "product_name": product["product_name"],
                "price": product["price"],
                "quantity": quantity,
                "subtotal": round(product["price"] * quantity, 2)
            })

            print("Product added successfully.")

        except ValueError as error:
            print("Error:", error)

    subtotal = round(
        sum(item["subtotal"] for item in cart), 2
    )

    rate = discount_rate(subtotal)
    discount = round(subtotal * rate, 2)
    total = round(subtotal - discount, 2)

    transaction = {
        "transaction_id": f"T{len(transactions) + 1:04d}",
        "date": datetime.now().isoformat(timespec="seconds"),
        "products": cart,
        "subtotal": subtotal,
        "discount_rate": rate,
        "discount": discount,
        "total": total
    }

    for item in cart:
        product = find_product(
            products, item["product_id"]
        )

        product["stock"] -= item["quantity"]

    transactions.append(transaction)

    save_json(INVENTORY_FILE, products)
    save_json(TRANSACTIONS_FILE, transactions)

    print_receipt(transaction)


def print_receipt(transaction):
    print("\n========== SALES RECEIPT ==========")
    print("Transaction ID:", transaction["transaction_id"])
    print("Date:", transaction["date"])

    for item in transaction["products"]:
        print(
        f"{item['product_name']} x {item['quantity']}: "
        f"PHP {item['subtotal']:,.2f}"
        )

    print("-----------------------------------")
    print(f"Subtotal: PHP {transaction['subtotal']:,.2f}")
    print(f"Discount Rate: {transaction['discount_rate']:.0%}")
    print(f"Discount: PHP {transaction['discount']:,.2f}")
    print(f"Total Amount: PHP {transaction['total']:,.2f}")
    print("===================================")
    print("Thank you for your purchase!")


def restock_product(products):
    display_products(products)

    product_id = input("Enter product ID: ").strip().upper()

    product = find_product(products, product_id)

    quantity = int(input("Enter additional stock: "))

    if quantity <= 0:
        raise ValueError(
            "Additional stock must be greater than zero."
        )

    product["stock"] += quantity

    save_json(INVENTORY_FILE, products)

    print("Stock updated successfully.")
    print("Updated stock:", product["stock"])


def sales_summary(transactions):
    gross = sum(
        transaction["subtotal"]
        for transaction in transactions
    )

    discounts = sum(
        transaction["discount"]
        for transaction in transactions
    )

    net = sum(
        transaction["total"]
        for transaction in transactions
    )

    units = sum(
        item["quantity"]
        for transaction in transactions
        for item in transaction["products"]
    )

    print("\n========== SALES SUMMARY ==========")
    print("Total transactions:", len(transactions))
    print("Total units sold:", units)
    print(f"Gross sales: PHP {gross:,.2f}")
    print(f"Total discounts: PHP {discounts:,.2f}")
    print(f"Net sales: PHP {net:,.2f}")
    print("===================================")


def main():
    products = load_inventory()
    transactions = load_transactions()

    while True:
        print("\n====== INVENTORY AND SALES SYSTEM ======")
        print("1. Display Available Products")
        print("2. Purchase Products")
        print("3. Restock Product")
        print("4. Sales Summary")
        print("5. Exit")
        print("========================================")

        try:
            choice = input("Enter your choice: ").strip()

            if choice == "1":
                display_products(products)

            elif choice == "2":
                purchase_products(products, transactions)

            elif choice == "3":
                restock_product(products)

            elif choice == "4":
                sales_summary(transactions)

            elif choice == "5":
                print("Program closed.")
                break

            else:
                raise ValueError("Please select 1 to 5.")

        except ValueError as error:
            print("Error:", error)


if __name__ == "__main__":
    main()