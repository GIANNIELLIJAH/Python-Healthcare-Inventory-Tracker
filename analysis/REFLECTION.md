# Written Reflection

## Assumptions (Question, Assumption, Risk)

1. Assumption 1
   - **Question:** What quantity threshold counts as "low stock" for clinic supplies, and do transaction counts represent standalone batch shipments or adjustments to an existing clinic baseline?
   - **Assumption:** A material is low stock when `quantity <= 5` (matching `HealthcareMaterials.is_low_stock()`), and `process_transactions` starts from an empty inventory list (`items = []`) for the batch file.
   - **Risk:** If the clinic considers `<= 10` low stock or expects a pre-existing baseline count, low-stock alerts or final totals could undercount needed supplies. I would check this by reviewing the stakeholder/rubric threshold and inspecting the starting lines of `data/healthcare_transactions.txt`.
2. Assumption 2
   - **Question:** Are all valid `ADD` transactions guaranteed to have four comma-separated fields (`ADD,name,quantity,category`), and should item names match regardless of letter casing?
   - **Assumption:** Valid `ADD` lines always have 4 fields with a positive integer quantity, and item names should match case-insensitively (`item.name.lower() == target`) so casing differences don't split the same supply item.
   - **Risk:** If valid `ADD` lines include an extra field or if two distinct items differ only by capitalization, items could be wrongly skipped or merged. I would check this by scanning `data/healthcare_transactions.txt` for all `ADD` line formats and item name variations.

## The 3+ edge cases you found and handled

1. Exact line: `ADDD,Blood Pressure Cuffs,5,Equipment` and `add,Surgical Face Masks,5,PPE`. `ADDD` is an invalid command spelling, while `add` is lowercase. `validate_line` uppercases the command with `action = fields[0].upper()`—fixing `add` into `"ADD"`, and skipping `ADDD,Blood Pressure Cuffs,5,Equipment` because it is not a valid action.
2. Exact line: `ADD,Elastic Bandages,7,Wound Care,extra,fields`. The line has 6 comma-separated fields instead of the required 4 fields (`COMMAND,name,quantity,category`). `validate_line` checks `len(fields) != 4` for `ADD` lines and skips the line without changing inventory.
3. Exact line: `SEARCH,`. There is no item name after the comma, leaving `fields[1]` blank. `validate_line` checks `not fields[1]` for `SEARCH` lines and skips the line.

## Function scope

>In Python, variables assigned inside a function—such as `fields`, `action`, and `quantity` in `validate_line`, or `target` in `find_item`—belong to that function's local scope and exist only while the function is running, whereas variables defined at the top level of the script (like `lines` and `items` inside `if __name__ == "__main__":`) live in the module/global scope. Keeping temporary variables local to each function prevents values in one function from overwriting variables with the same name elsewhere in `inventory.py`.

## Search complexity: linear scan vs. dict lookup

>My inventory stores items in a Python `list` (`items`) of `HealthcareMaterials` objects. `find_item(items, name)` performs a **linear scan**: it sets `target = name.lower()`, loops through `items` from index 0, and checks `if item.name.lower() == target:` until it finds a match or reaches the end of the list.

`find_item`'s time complexity is **O(n)** (where `n` is the current number of items in `items`), compared to **O(1)** on average if `items` were a `dict` keyed by lowercase item name (`items_by_name[target]`).

Growing the inventory from **25 items** to **10,000 items** increases the worst-case number of comparisons per `find_item` call by roughly **400x** (`10,000 / 25 = 400`). In `process_transactions`, `find_item` runs on every `ADD`, `REMOVE`, and `SEARCH` line, so each lookup takes longer as `n` grows—especially when an item is missing or sits near the end of the list. For a small batch file, a list scan is plenty fast, whereas a `dict` keyed by name would keep average lookup time roughly constant at **O(1)** even at 10,000 items.

## AI-assisted edge-case discovery

To uncover more bad or unexpected inputs, I would ask: *"Here is my `validate_line` function and a sample of `healthcare_transactions.txt`—what malformed lines, boundary quantities, or formatting edge cases could break parsing or inventory updates that I haven't tested yet?"* I would check each suggestion by testing it against `validate_line` and `process_transactions` on `data/healthcare_transactions.txt` and writing a quick assertion check for that specific input case.

## One real AI prompt, checked

```text
Hey Gemini, can you help me tighten up my reflection section and check how my code handles edge cases in healthcare_transactions.txt?
