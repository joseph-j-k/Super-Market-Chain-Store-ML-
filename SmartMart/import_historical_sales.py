import os
import django
import csv
from datetime import datetime

# =======================================================
# ✅ SET UP DJANGO ENVIRONMENT
# =======================================================
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'SmartMart.settings')
django.setup()

# =======================================================
# ✅ IMPORT MODEL
# =======================================================
from AdminApp.models import SmartMartEcommerceSales20242025

# =======================================================
# ✅ PATH TO CSV FILE
# =======================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
csv_path = os.path.join(BASE_DIR, 'MLModule', 'datasets', 'smartmart_ecommerce_sales_2024_2025.csv')

print("📂 Looking for file at:", csv_path)
if not os.path.exists(csv_path):
    raise FileNotFoundError(f"❌ CSV file not found at: {csv_path}")

# =======================================================
# ✅ READ AND IMPORT DATA
# =======================================================
records = []
with open(csv_path, encoding='utf-8') as csvfile:
    reader = csv.DictReader(csvfile)
    print(f"🧾 Detected columns: {reader.fieldnames}")

    for i, row in enumerate(reader, start=1):
        try:
            # ✅ Parse date field safely
            order_date_str = row.get('Order Date', '').strip()
            order_date = None
            if order_date_str:
                try:
                    # Support both DD-MM-YYYY and YYYY-MM-DD
                    if "-" in order_date_str:
                        order_date = datetime.strptime(order_date_str, '%d-%m-%Y').date()
                except ValueError:
                    try:
                        order_date = datetime.strptime(order_date_str, '%Y-%m-%d').date()
                    except ValueError:
                        print(f"⚠️ Skipped invalid date format at row {i}: {order_date_str}")

            # ✅ Convert and clean data types
            record = SmartMartEcommerceSales20242025(
                order_date=order_date,
                customer_name=str(row.get('Customer Name', '')).strip(),
                category=str(row.get('Category', '')).strip(),
                sub_category=str(row.get('Sub-Category', '')).strip(),
                product_name=str(row.get('Product Name', '')).strip(),
                quantity=int(row.get('Quantity', 0) or 0),
                unit_price=int(row.get('Unit Price', 0) or 0),
                discount=int(row.get('Discount', 0) or 0),
                sales=float(row.get('Sales', 0.0) or 0.0),
                profit=float(row.get('Profit', 0.0) or 0.0),
                payment_mode=str(row.get('Payment Mode', '')).strip(),
            )
            records.append(record)

        except Exception as e:
            print(f"⚠️ Skipped row {i} due to error: {e}")

# =======================================================
# ✅ BULK INSERT INTO DATABASE
# =======================================================
if records:
    SmartMartEcommerceSales20242025.objects.bulk_create(records)
    print(f"✅ Successfully imported {len(records)} records into the database!")
else:
    print("⚠️ No valid records to import. Please check CSV headers or formats.")
