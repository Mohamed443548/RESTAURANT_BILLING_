# utils/calculator.py

def calculate_bill(quantities, menu_df, discount_type="None", discount_value=0):
    items = []
    subtotal = 0.0
    gst_total = 0.0
    discount = 0.0

    for item_name, qty in quantities.items():
        # Ensure only one row per item
        item_row = menu_df[menu_df['item_name'] == item_name]

        if item_row.empty:
            continue  # skip if item not found

        row = item_row.iloc[0]
        try:
            price = float(row['price'])
            gst_rate = float(row.get('gst_rate', 0.0))
        except:
            price = 0.0
            gst_rate = 0.0

        gst = round((price * gst_rate / 100) * qty, 2)
        total = price * qty

        items.append({
            "item": item_name,
            "qty": qty,
            "price": round(price, 2),
            "gst": gst
        })

        subtotal += total
        gst_total += gst

    # Apply discount
    if discount_type == "Flat ₹":
        discount = float(discount_value)
    elif discount_type == "Percentage %":
        discount = subtotal * (float(discount_value) / 100)

    final_total = subtotal + gst_total - discount

    return {
        "subtotal": round(subtotal, 2),
        "gst_total": round(gst_total, 2),
        "discount": round(discount, 2),
        "final_total": round(final_total, 2)
    }, items
