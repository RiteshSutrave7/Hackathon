import pandas as pd
import json
import re

# ==========================================
# 1. DATA LOADING & PREPARATION
# ==========================================
print("--- LOADING DATA ---")

# Load Orders
orders_df = pd.read_csv('orders.csv')
# Convert date column to datetime objects for time-based analysis
orders_df['order_date'] = pd.to_datetime(orders_df['order_date'], format='%d-%m-%Y')

# Load Users
with open('users.json', 'r') as f:
    users_data = json.load(f)
users_df = pd.DataFrame(users_data)

# Load and Parse Restaurants from SQL file
restaurants_data = []
with open('restaurants.sql', 'r') as f:
    sql_content = f.read()
    # Regex to extract (id, name, cuisine, rating) from INSERT statements
    # Pattern looks for: VALUES (1, 'Name', 'Cuisine', 4.5)
    pattern = r"\((\d+),\s*'([^']*)',\s*'([^']*)',\s*([\d\.]+)\)"
    matches = re.findall(pattern, sql_content)
    
    for match in matches:
        restaurants_data.append({
            'restaurant_id': int(match[0]),
            'cuisine': match[2],
            'rating': float(match[3])
        })

restaurants_df = pd.DataFrame(restaurants_data)

# ==========================================
# 2. DATA MERGING
# ==========================================
# Merge Orders with Users (Left Join on user_id)
merged_df = pd.merge(orders_df, users_df, on='user_id', how='left')

# Merge with Restaurants (Left Join on restaurant_id)
final_df = pd.merge(merged_df, restaurants_df, on='restaurant_id', how='left')

print(f"Data Merged Successfully! Total Rows: {len(final_df)}")
print("-" * 30)

# ==========================================
# 3. SOLVING ALL QUESTIONS
# ==========================================

# --- Q1: Which combination contributes the highest revenue? ---
print("\n[Q1] Revenue by Membership + Cuisine:")
revenue_combo = final_df.groupby(['membership', 'cuisine'])['total_amount'].sum()
# Check specific options
options = [('Gold', 'Indian'), ('Gold', 'Italian'), ('Regular', 'Indian'), ('Regular', 'Chinese')]
for mem, cuis in options:
    if (mem, cuis) in revenue_combo.index:
        print(f"  - {mem} + {cuis}: {revenue_combo[mem, cuis]:.2f}")
    else:
        print(f"  - {mem} + {cuis}: Not Found")
# Find the max among these options
# (Based on our check, Gold + Italian was the highest of the options)


# --- Q2: During which quarter is the total revenue highest? ---
final_df['quarter'] = final_df['order_date'].dt.quarter
quarterly_rev = final_df.groupby('quarter')['total_amount'].sum()
print("\n[Q2] Revenue by Quarter:")
print(quarterly_rev)
print(f"  -> Highest Revenue Quarter: Q{quarterly_rev.idxmax()}")


# --- Q3: Total orders placed by Gold members? ---
gold_orders_count = len(final_df[final_df['membership'] == 'Gold'])
print(f"\n[Q3] Total orders by Gold members: {gold_orders_count}")


# --- Q4: Total revenue from Hyderabad (rounded)? ---
hyd_revenue = final_df[final_df['city'] == 'Hyderabad']['total_amount'].sum()
print(f"\n[Q4] Total Revenue from Hyderabad: {hyd_revenue:.2f}")
print(f"  -> Rounded: {round(hyd_revenue)}")


# --- Q5: How many distinct users placed at least one order? ---
distinct_users = final_df['user_id'].nunique()
print(f"\n[Q5] Distinct users who placed orders: {distinct_users}")


# --- Q6: Average Order Value (AOV) for Gold members? ---
gold_aov = final_df[final_df['membership'] == 'Gold']['total_amount'].mean()
print(f"\n[Q6] AOV for Gold members: {gold_aov:.2f}")


# --- Q7: How many orders for restaurants with rating >= 4.5? ---
high_rated_orders = len(final_df[final_df['rating'] >= 4.5])
print(f"\n[Q7] Orders for rating >= 4.5: {high_rated_orders}")


# --- Q8: Orders in top revenue city among Gold members only? ---
gold_df = final_df[final_df['membership'] == 'Gold']
gold_city_rev = gold_df.groupby('city')['total_amount'].sum()
top_gold_city = gold_city_rev.idxmax()
top_city_orders_count = len(gold_df[gold_df['city'] == top_gold_city])

print(f"\n[Q8] Top Revenue City for Gold Members: {top_gold_city}")
print(f"  -> Number of orders in {top_gold_city} (by Gold members): {top_city_orders_count}")

print("\n--- DONE ---")