"""Command-line inventory tracker for clinic healthcare materials.

Run from the repository root folder:
    python3 analysis/inventory.py
"""

import json


class HealthcareMaterials:
    """Represent a medical supply item tracked in clinic inventory."""

    def __init__(self, name, quantity, category):
        """Initialize a healthcare material with its name, quantity, and category."""
        self.name = name
        self.quantity = quantity
        self.category = category

    def is_low_stock(self):
        """Return True when this material's quantity is 5 or less."""
        return self.quantity <= 5


def read_batch_file(filepath):
    """Read the batch file at `filepath` and return a list of raw line strings."""
    with open(filepath, "r", encoding="utf-8") as batch_file:
        return batch_file.readlines()


def validate_line(line):
    """Parse a comma-separated ADD, REMOVE, or SEARCH transaction line.

    ADD lines require 4 fields (command, name, positive quantity, category);
    REMOVE lines require 3 fields (command, name, positive quantity);
    SEARCH lines require 2 fields (command, name).

    Return a dictionary with the parsed transaction fields, or None if the
    line is blank, malformed, or contains an invalid quantity.
    """
    if not isinstance(line, str) or not line.strip():
        return None

    fields = [field.strip() for field in line.split(",")]
    action = fields[0].upper()

    if action == "SEARCH":
        if len(fields) != 2 or not fields[1]:
            return None
        return {"action": action, "name": fields[1]}

    if action == "REMOVE":
        if len(fields) != 3 or not fields[1]:
            return None
        try:
            quantity = int(fields[2])
        except ValueError:
            return None
        if quantity <= 0:
            return None
        return {"action": action, "name": fields[1], "quantity": quantity}

    if action == "ADD":
        if len(fields) != 4 or not fields[1] or not fields[3]:
            return None
        try:
            quantity = int(fields[2])
        except ValueError:
            return None
        if quantity <= 0:
            return None
        return {
            "action": action,
            "name": fields[1],
            "quantity": quantity,
            "category": fields[3],
        }

    return None


def find_item(items, name):
    """Return the HealthcareMaterials object matching `name` (case-blurry), or None."""
    target = name.lower()
    for item in items:
        if item.name.lower() == target:
            return item
    return None


def process_transactions(lines):
    """Process batch transaction lines and return the resulting list of items.

    ADD creates a new item or adds to an existing item's quantity, REMOVE
    subtracts stock when sufficient quantity exists, and SEARCH reports the
    current stock count. Impossible transactions are reported and
    skipped without modifying inventory counts.
    """
    items = []

    for line in lines:
        transaction = validate_line(line)
        if transaction is None:
            print(
                f"Skipping invalid line: {line.strip() if isinstance(line, str) else line}"
            )
            continue

        action = transaction["action"]
        name = transaction["name"]

        if action == "ADD":
            item = find_item(items, name)
            if item is None:
                items.append(
                    HealthcareMaterials(
                        name,
                        transaction["quantity"],
                        transaction["category"],
                    )
                )
            else:
                item.quantity += transaction["quantity"]

        elif action == "REMOVE":
            item = find_item(items, name)
            if item is None:
                print(f"Cannot remove {name}: item not found")
            elif item.quantity < transaction["quantity"]:
                print(
                    f"Cannot remove {transaction['quantity']} {name}: "
                    f"only {item.quantity} in stock"
                )
            else:
                item.quantity -= transaction["quantity"]

        elif action == "SEARCH":
            item = find_item(items, name)
            if item is None:
                print(f"{name} not found")
            else:
                print(f"Found {item.name}: quantity {item.quantity}")

    return items


def export_to_json(items, filepath="inventory.json"):
    """Serialize all inventory items and their low-stock status to a JSON file."""
    inventory_data = [
        {
            "name": item.name,
            "quantity": item.quantity,
            "category": item.category,
            "low_stock": item.is_low_stock(),
        }
        for item in items
    ]
    with open(filepath, "w", encoding="utf-8") as json_file:
        json.dump(inventory_data, json_file, indent=2)


def print_summary(items):
    """Print total unique items, combined unit count, and low-stock materials."""
    total_quantity = sum(item.quantity for item in items)
    low_stock_items = [item for item in items if item.is_low_stock()]

    print(f"Inventory items: {len(items)}")
    print(f"Total quantity: {total_quantity}")
    if low_stock_items:
        print("Low-stock materials:")
        for item in low_stock_items:
            print(f"- {item.name} ({item.category}): {item.quantity}")
    else:
        print("Low-stock materials: none")


if __name__ == "__main__":
    lines = read_batch_file("data/healthcare_transactions.txt")
    items = process_transactions(lines)
    print_summary(items)
    export_to_json(items)
