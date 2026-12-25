import os
import random
import pandas as pd
from datetime import datetime, timedelta

def generate_retail_dataset(output_path="data/raw/retail_transactions.csv", num_transactions=5000):
    random.seed(42)

    first_names = ["James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael", "Linda", "David", "Elizabeth",
                   "William", "Barbara", "Richard", "Susan", "Joseph", "Jessica", "Thomas", "Sarah", "Charles", "Karen"]
    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez",
                  "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin"]

    categories = ["Electronics", "Clothing", "Groceries", "Home & Kitchen", "Sports", "Beauty", "Books", "Toys"]
    products = {
        "Electronics": ["Wireless Headphones", "Smartphone Case", "USB-C Cable", "Bluetooth Speaker", "Power Bank", "Smart Watch", "Laptop Stand", "Mouse Pad"],
        "Clothing": ["Men's T-Shirt", "Women's Jeans", "Sneakers", "Winter Jacket", "Cotton Shirt", "Running Shorts", "Wool Sweater", "Denim Jacket"],
        "Groceries": ["Organic Rice 5kg", "Almond Milk 1L", "Whole Wheat Bread", "Fresh Apples 1kg", "Olive Oil 500ml", "Green Tea 100g", "Pasta 500g", "Honey 250g"],
        "Home & Kitchen": ["Non-stick Pan", "Cotton Towel Set", "LED Bulb Pack", "Storage Container", "Dish Rack", "Curtain Rod", "Wall Clock", "Table Lamp"],
        "Sports": ["Yoga Mat", "Dumbbells 5kg", "Cricket Bat", "Football", "Tennis Racket", "Jump Rope", "Water Bottle 1L", "Gym Gloves"],
        "Beauty": ["Face Wash 100ml", "Moisturizer 50ml", "Lipstick", "Perfume 50ml", "Hair Oil 200ml", "Sunscreen SPF50", "Eye Cream", "Face Mask"],
        "Books": ["Fiction Novel", "Cookbook", "Science Textbook", "History Book", "Mystery Novel", "Biography", "Self-Help Book", "Children's Storybook"],
        "Toys": ["Board Game", "Lego Set", "Teddy Bear", "Remote Control Car", "Puzzle 500pc", "Dollhouse", "Action Figure", "Coloring Set"]
    }

    store_locations = ["New York", "Los Angeles", "Chicago", "Houston", "Phoenix", "Philadelphia", "San Antonio", "San Diego"]
    payment_methods = ["Credit Card", "Debit Card", "Cash", "Mobile Wallet", "Online Transfer"]

    num_customers = 400
    customer_ids = [f"CUST{str(i).zfill(4)}" for i in range(1, num_customers + 1)]
    customers = {}
    for cid in customer_ids:
        fname = random.choice(first_names)
        lname = random.choice(last_names)
        gender = random.choice(["Male", "Female", "Other"])
        age = random.randint(18, 70)
        customers[cid] = {"name": f"{fname} {lname}", "gender": gender, "age": age}

    store_ids = [f"STORE{str(i).zfill(2)}" for i in range(1, 9)]

    start_date = datetime(2023, 1, 1)
    end_date = datetime(2024, 12, 31)
    date_range = (end_date - start_date).days

    transactions = []
    used_transaction_ids = set()
    for i in range(num_transactions):
        while True:
            tid = f"TXN{random.randint(100000, 999999)}"
            if tid not in used_transaction_ids:
                used_transaction_ids.add(tid)
                break

        customer_id = random.choice(customer_ids)
        customer_name = customers[customer_id]["name"]
        gender = customers[customer_id]["gender"]
        age = customers[customer_id]["age"]

        category = random.choice(categories)
        product_name = random.choice(products[category])
        product_id = f"PROD{random.choice(['ELEC','CLTH','GROC','HOME','SPRT','BTY','BOOK','TOYS'])}{random.randint(100,999)}"

        quantity = random.randint(1, 10)
        unit_price = round(random.uniform(5.0, 500.0), 2)
        discount = round(random.uniform(0, 30), 2) if random.random() < 0.4 else 0.0

        txn_date = start_date + timedelta(days=random.randint(0, date_range))
        transaction_date = txn_date.strftime("%Y-%m-%d")

        store_id = random.choice(store_ids)
        store_location = store_locations[int(store_id.replace("STORE", "")) - 1]
        payment_method = random.choice(payment_methods)

        transactions.append({
            "Transaction_ID": tid,
            "Customer_ID": customer_id,
            "Customer_Name": customer_name,
            "Gender": gender,
            "Age": age,
            "Product_ID": product_id,
            "Product_Name": product_name,
            "Category": category,
            "Quantity": quantity,
            "Unit_Price": unit_price,
            "Discount": discount,
            "Transaction_Date": transaction_date,
            "Store_ID": store_id,
            "Store_Location": store_location,
            "Payment_Method": payment_method
        })

    df = pd.DataFrame(transactions)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"Generated {len(df)} transactions at: {output_path}")
    return df

if __name__ == "__main__":
    generate_retail_dataset()
