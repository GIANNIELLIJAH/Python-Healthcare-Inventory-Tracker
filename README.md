# Programming Fundamentals Project: Inventory Tracker

# Healthcare Materials Inventory Tracker

A command-line Python inventory tracker built for clinic operations to process supply transactions, track low-stock materials, and export inventory status to JSON.

## Business scenario

Hello employer, my name is Gianni. This is my Mod 1 Project for an inventory tracker for healthcare materials using Python. My stakeholder is a healthcare clinic team (including Priya), whose problem is knowing which materials are low in stock, out of stock, or tied to contored/missing transaction records. This matters because an influx of patients makes shortages and bad data risky—leaving room for operational error and making the clinic unsanitary.

## What it does
`analysis/inventory.py` reads transaction lines from `data/healthcare_transactions.txt`, validates `ADD`, `REMOVE`, and `SEARCH` commands, creates or updates `HealthcareMaterials` items, prints an inventory summary (item count, total unit count, and low-stock items with `quantity <= 5`), and exports the final state to `inventory.json`. Malformed(bashed) lines, negative or non-numeric quantities, missing items, or `REMOVE` commands requesting more stock than available are reported and skipped cleanly.

## Findings

Running `python3 analysis/inventory.py` on `data/healthcare_transactions.txt` produced the following results:

- **Inventory totals:** **26** unique tracked materials and **1,629** total units across the inventory.
- **Low-stock materials (`quantity <= 5`):** **Blood Pressure Cuffs** (`Equipment`: `0`) and **Elastic Bandages** (`Wound Care`: `1`).
- **Skipped/invalid lines:** Malformed and out-of-range lines were skipped without modifying stock—including blank lines, missing or non-integer quantities (`ADD,Gauze Pads 4x4,,Wound Care`, `ADD,Saline Solution 500mL,five,Medication`, `ADD,Medical Tape,N/A,Wound Care`), invalid commands (`ADDD,Blood Pressure Cuffs,5,Equipment`), extra fields (`ADD,Elastic Bandages,7,Wound Care,extra,fields`), missing `REMOVE` quantities (`REMOVE,Acetaminophen 500mg`), and empty search targets (`SEARCH,`), alongside guarded `REMOVE` messages for items with insufficient stock or missing items.
- **Skipped/invalid lines:** `[Z]` lines skipped due to invalid commands (`ADDD,...`), extra comma-separated fields (`ADD,...,extra,fields`), blank search targets (`SEARCH,`), or missing/non-numeric quantities.

## Key decisions
- **Class attributes (`HealthcareMaterials`):** Stores `name`, `quantity`, and `category` with an `is_low_stock()` method (`self.quantity <= 5`), keeping low-stock threshold logic inside the item class.
- **Main assumption** Valid `ADD` lines have four comma-separated fields (`ADD,name,quantity,category`) with a positive integer quantity, item lookups match case bluntly (`item.name.lower() == target`), and batch processing starts from an empty list (`items = []`).
- **Search approach and Big-O** Items are in a Python `list` (`items`) and `find_item` uses a **linear scan** (**O(n)** time complexity), checking items one by one until a match is found or the list ends—compared to **O(1)** average lookup time if stored in a `dict` keyed by lowercase item name. These differ by how long it takes the code to run.

## How to run it

Run from the repository root folder:

```zsh
python3 analysis/inventory.py
