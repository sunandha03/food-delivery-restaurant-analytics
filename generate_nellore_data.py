import numpy as np
import pandas as pd

np.random.seed(42)
N = 5000

zones = {
    "Magunta Layout": (0.24, 340, 28, 26),
    "Pogathota": (0.20, 290, 42, 24),
    "Dargamitta": (0.16, 310, 22, 27),
    "Trunk Road": (0.14, 270, 38, 25),
    "Vedayapalem": (0.11, 250, 14, 31),
    "Muthukur Road": (0.08, 260, 11, 33),
    "Stonehousepet": (0.07, 280, 19, 28),
}

cuisines = {
    "Nellore Biryani & Pulao": (0.30, 260, 0.34, 4.4),
    "Andhra Meals & Tiffins": (0.24, 160, 0.38, 4.3),
    "Chinese & Fast Food": (0.18, 210, 0.42, 4.1),
    "North Indian & Curries": (0.13, 290, 0.36, 4.2),
    "Shawarma & Rolls": (0.09, 170, 0.45, 4.3),
    "Desserts & Juices": (0.06, 150, 0.48, 4.4),
}

zone_names = list(zones.keys())
zone_probs = [zones[z][0] for z in zone_names]

cuisine_names = list(cuisines.keys())
cuisine_probs = [cuisines[c][0] for c in cuisine_names]

chosen_zones = np.random.choice(zone_names, size=N, p=zone_probs)
chosen_cuisines = np.random.choice(cuisine_names, size=N, p=cuisine_probs)

hours = np.random.choice(
    range(8, 24),
    size=N,
    p=[
        0.04, 0.06, 0.04, 0.03, 0.11, 0.14, 0.09, 0.04,
        0.03, 0.04, 0.06, 0.10, 0.11, 0.07, 0.03, 0.01,
    ],
)

dates = pd.date_range("2026-06-01", "2026-11-30", freq="D")
order_dates = np.random.choice(dates, size=N)

rows = []
for i in range(N):
    z = chosen_zones[i]
    c = chosen_cuisines[i]
    _, z_aov, comp_count, base_deliv = zones[z]
    _, c_price, margin_pct, base_rating = cuisines[c]

    qty = np.random.choice([1, 2, 3, 4], p=[0.48, 0.34, 0.13, 0.05])
    has_combo = np.random.choice([0, 1], p=[0.62, 0.38])
    item_total = round(
        c_price * qty * np.random.uniform(0.9, 1.15) + (75 if has_combo else 0), 0
    )

    discount_pct = np.random.choice([0, 10, 15, 20], p=[0.45, 0.25, 0.20, 0.10])
    discount_amt = round(item_total * discount_pct / 100, 0)
    final_bill = item_total - discount_amt

    net_profit = round((final_bill * margin_pct) - (final_bill * 0.22) - 18, 2)

    prep_time = int(np.clip(np.random.normal(14, 4), 6, 30))
    delivery_time = int(np.clip(np.random.normal(base_deliv, 6), 12, 55))
    total_time = prep_time + delivery_time

    status = "Delivered"
    cancel_reason = "None"
    if total_time > 52 and np.random.rand() < 0.35:
        status = "Cancelled"
        cancel_reason = "Late Delivery"
    elif np.random.rand() < 0.04:
        status = "Cancelled"
        cancel_reason = np.random.choice(
            ["Out of Stock", "Customer Cancelled", "Rider Unavailable"]
        )

    rating = (
        round(
            np.clip(
                base_rating - (0.4 if total_time > 45 else 0) + np.random.normal(0, 0.3),
                2.5,
                5.0,
            ),
            1,
        )
        if status == "Delivered"
        else np.nan
    )

    customer_id = f"NLR_CUST_{np.random.randint(1000, 2600)}"
    platform = np.random.choice(
        ["Swiggy", "Zomato", "Direct/WhatsApp"], p=[0.48, 0.42, 0.10]
    )

    rows.append([
        f"ORD_{10000+i}", str(order_dates[i])[:10], hours[i], customer_id,
        z, comp_count, c, qty, has_combo, item_total, discount_pct,
        final_bill, net_profit, prep_time, delivery_time, status,
        cancel_reason, rating, platform,
    ])

cols = [
    "order_id", "order_date", "order_hour", "customer_id", "nellore_zone",
    "zone_competitors", "cuisine", "quantity", "has_combo", "item_total",
    "discount_pct", "final_bill", "net_profit", "prep_time_mins",
    "delivery_time_mins", "status", "cancel_reason", "rating", "platform",
]

df = pd.DataFrame(rows, columns=cols)
df.to_csv("nellore_orders.csv", index=False)
print("Success! nellore_orders.csv created.")
