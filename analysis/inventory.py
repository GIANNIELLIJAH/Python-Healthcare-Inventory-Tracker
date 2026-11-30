"""
Command-line inventory tracker -- you choose the scenario.

See ../PROJECT_OVERVIEW.md to pick your stakeholder and data file. Design your own
class for one inventory item, based on what *your* stakeholder needs.
There's no single right set of attributes, and that's on purpose.

Run it from your repo's top folder (not from inside this folder):
    python3 starter/inventory.py
Before your final push you'll rename this folder to analysis/.
"""
import json


class HealthcareMaterials:
    """
    TODO: Making my own parameters for the low stock healthcare materials.
    """

    def __init__(self, name, quantity, category, categoryname, ):
        """storing the parameters and making quantites for the attributes."""
        self.name = name
        self.quantity = quantity
        self.category = category
        self.categoryname = categoryname

    def is_low_stock(self):
        """Return True when this material's quantity is 5 or less."""
        return self.quantity <= 5


def read_batch_file(filepath):
    """
    Read the batch file at `filepath` and return a list of its lines
    (strings), unchanged. Deciding whether a line is usable happens in
    validate_line(), not here. Use this docstring as the model for the
    ones you write below: what the function does, what it takes, and what
    it returns.
    """
    with open(filepath, "r", encoding="utf-8") as batch_file:
        return batch_file.readlines()


def validate_line(line):
    """Parse a comma-separated ADD, REMOVE, or SEARCH transaction.

    ADD lines contain a name, positive quantity, category, and category
    name; REMOVE lines contain a name and positive quantity; SEARCH lines
    contain only a name. Return the parsed transaction as a dictionary,
    or None when the line is blank, malformed, or has an invalid quantity.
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
        if len(fields) != 5 or not fields[1] or not fields[3] or not fields[4]:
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
            "categoryname": fields[4],
        }

    return None


def process_transactions(lines):
    """Process valid inventory transactions and return the resulting item list.

    ADD transactions create or increase an item, REMOVE transactions decrease
    an existing item, and SEARCH transactions look for an item by name. Invalid
    lines are reported and ignored.
    """
    items = []

    for line in lines:
        transaction = validate_line(line)
        if transaction is None:
            print(f"Skipping invalid line: {line.strip() if isinstance(line, str) else line}")
            continue

        action = transaction["action"]
        name = transaction["name"]

        if action == "ADD":
            item = find_item(items, name)
            if item is None:
                items.append(HealthcareMaterials(
                    name,
                    transaction["quantity"],
                    transaction["category"],
                    transaction["categoryname"],
                ))
            else:
                item.quantity += transaction["quantity"]

        elif action == "REMOVE":
            item = find_item(items, name)
            if item is None:
                print(f"Cannot remove {name}: item not found")
            elif item.quantity < transaction["quantity"]:
                print(f"Cannot remove {transaction['quantity']} {name}: only {item.quantity} in stock")
            else:
                item.quantity -= transaction["quantity"]

        elif action == "SEARCH":
            item = find_item(items, name)
            if item is None:
                print(f"{name} not found")
            else:
                print(f"Found {item.name}: quantity {item.quantity}")

    return items


def find_item(items, name):
    """TODO: write your own docstring."""
    # TODO: implement
    pass


def export_to_json(items, filepath="inventory.json"):
    """TODO: write your own docstring. json.dump can't write your objects
    directly, so turn each one into a dict first."""
    # TODO: implement
    pass


def print_summary(items):
    """TODO: write your own docstring."""
    # TODO: implement. This one only prints, so it doesn't need to return
    # anything.
    pass


# TODO: point this at the data file for the scenario you chose.
lines = read_batch_file("data/healthcare_transactions.txt")
items = process_transactions(lines)
print_summary(items)
export_to_json(items)