import sqlite3
import pandas as pd

# Connect to our freshly made database
conn = sqlite3.connect("ecommerce.db")

# This massive SQL query cleans the data, calculates RFM, and segments customers
sql_query = """
WITH cleaned_data AS (
    -- Step 1: Clean the data (Filter out missing IDs and negative/cancelled orders)
    SELECT 
        CustomerID,
        InvoiceNo,
        Quantity,
        UnitPrice,
        (Quantity * UnitPrice) as TotalLineValue,
        -- Convert text date to a format SQLite can calculate with
        strftime('%Y-%m-%d', InvoiceDate) as InvoiceDay
    FROM retail_data
    WHERE CustomerID IS NOT NULL 
      AND Quantity > 0
      AND UnitPrice > 0
),

customer_rfm AS (
    -- Step 2: Calculate Recency, Frequency, and Monetary values per customer
    SELECT 
        CustomerID,
        -- Recency: Days between the latest date in the dataset (2026-05-15) and their last purchase
        ((strftime('%s', '2026-05-15') - strftime('%s', MAX(InvoiceDay))) / 86400) as RecencyDays,
        -- Frequency: Count of unique invoices
        COUNT(DISTINCT InvoiceNo) as Frequency,
        -- Monetary: Total money spent
        ROUND(SUM(TotalLineValue), 2) as TotalSpend
    FROM cleaned_data
    GROUP BY CustomerID
)

-- Step 3: Use business logic to segment customers based on their RFM metrics
SELECT 
    CustomerID,
    RecencyDays,
    Frequency,
    TotalSpend,
    CASE 
        WHEN TotalSpend > 1000 AND Frequency >= 15 THEN 'High-Value Customer'
        WHEN RecencyDays > 300 THEN 'Inactive Customer'
        WHEN Frequency >= 10 AND RecencyDays <= 90 THEN 'Frequent Buyer'
        ELSE 'Seasonal / Regular Buyer'
    END as CustomerSegment
FROM customer_rfm
ORDER BY TotalSpend DESC;
"""

print("Running SQL Customer Segmentation query...")
df_segmented = pd.read_sql(sql_query, conn)

print("\n--- RESULTS PREVIEW (Top 10 High-Value Spenders) ---")
print(df_segmented.head(10).to_string(index=False))

# Save our results to a new table in the database so Power BI can read it easily later
df_segmented.to_sql("segmented_customers", conn, if_exists="replace", index=False)
print("\nSuccess! Segmented results saved into a new database table: 'segmented_customers'")

# Let's see a quick count of how many customers fell into each bucket
print("\n--- SEGMENT BREAKDOWN COUNT ---")
summary_query = """
SELECT CustomerSegment, COUNT(*) as CustomerCount, ROUND(AVG(TotalSpend), 2) as AvgSpend
FROM segmented_customers
GROUP BY CustomerSegment;
"""
df_summary = pd.read_sql(summary_query, conn)
print(df_summary.to_string(index=False))

conn.close()