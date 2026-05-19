import pandas as pd
import sqlite3
import random
from datetime import datetime, timedelta

print("Step 1: Generating local e-commerce dataset...")

# Setup random seed for reproducibility
random.seed(42)

# Generate baseline data
customer_ids = [int(10000 + i) for i in range(1, 500)] # 500 unique customers
products = {
    '85123A': ('WHITE HANGING HEART T-LIGHT HOLDER', 2.55),
    '22423': ('REGENCY CAKESTAND 3 TIER', 12.75),
    '84879': ('ASSORTED COLOUR BIRD ORNAMENT', 1.69),
    '47566': ('PARTY BUNTING', 4.95),
    '22720': ('SET OF 3 CAKE TINS PANTRY DESIGN', 4.95)
}

data = []
start_date = datetime(2025, 1, 1)

# Create 10,000 random transactions
for i in range(10000):
    cust_id = random.choice(customer_ids)
    stock_code = random.choice(list(products.keys()))
    desc, price = products[stock_code]
    
    # Mix up customer behaviors
    if cust_id % 10 == 0:  # High-Value VIPs: shop recently and buy a lot
        qty = random.randint(10, 50)
        days_offset = random.randint(400, 500)  # Recent (late 2026)
    elif cust_id % 7 == 0: # Inactive customers: haven't shopped in ages
        qty = random.randint(1, 5)
        days_offset = random.randint(1, 100)    # Early 2025
    else:                  # Standard/Seasonal buyers
        qty = random.randint(1, 10)
        days_offset = random.randint(100, 450)

    invoice_date = start_date + timedelta(days=days_offset, hours=random.randint(9, 17))
    invoice_no = str(random.randint(536365, 581587))
    
    # Introduce a few cancellations (returns) to make cleaning interesting
    if random.random() < 0.02:
        invoice_no = "C" + invoice_no
        qty = -qty

    data.append([invoice_no, stock_code, desc, qty, invoice_date.strftime('%Y-%m-%d %H:%M'), price, cust_id])

# Build DataFrame
columns = ['InvoiceNo', 'StockCode', 'Description', 'Quantity', 'InvoiceDate', 'UnitPrice', 'CustomerID']
df = pd.DataFrame(data, columns=columns)

# Inject some null CustomerIDs to mimic real messy data
df.loc[df.sample(frac=0.05).index, 'CustomerID'] = None

print(f"Generated {len(df)} simulated transaction rows.")

print("\nStep 2: Creating local SQLite database 'ecommerce.db'...")
conn = sqlite3.connect("ecommerce.db")

# Push to SQLite table
df.to_sql("retail_data", conn, if_exists="replace", index=False)

# Quick verification
query = "SELECT COUNT(*) FROM retail_data;"
total_rows = pd.read_sql(query, conn).iloc[0, 0]

print(f"\nSuccess! Database created locally as 'ecommerce.db'.")
print(f"The 'retail_data' table contains {total_rows:,} transaction rows ready for SQL analysis.")

conn.close()