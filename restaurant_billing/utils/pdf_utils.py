from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from datetime import datetime
import os

def generate_pdf_bill(order_id, order_type, payment_method, bill, bill_items, output_path="data/bill.pdf"):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    c = canvas.Canvas(output_path, pagesize=A4)
    width, height = A4
    y = height - 40

    c.setFont("Helvetica-Bold", 16)
    c.drawString(200, y, "Restaurant Bill")
    y -= 30

    c.setFont("Helvetica", 10)
    c.drawString(50, y, f"Order ID: {order_id}")
    c.drawString(300, y, f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    y -= 20
    c.drawString(50, y, f"Order Type: {order_type}")
    c.drawString(300, y, f"Payment: {payment_method}")
    y -= 30

    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "Item")
    c.drawString(250, y, "Qty")
    c.drawString(300, y, "Price")
    c.drawString(380, y, "GST")
    y -= 20
    c.line(50, y, 500, y)
    y -= 20

    c.setFont("Helvetica", 10)
    for item in bill_items:
        c.drawString(50, y, item['item'])
        c.drawString(250, y, str(item['qty']))
        c.drawString(300, y, f"₹{item['price']}")
        c.drawString(380, y, f"₹{item['gst']}")
        y -= 20

    y -= 10
    c.line(50, y, 500, y)
    y -= 30

    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, f"Subtotal: ₹{bill['subtotal']}")
    y -= 20
    c.drawString(50, y, f"GST: ₹{round(bill['gst_total'], 2)}")
    y -= 20
    c.drawString(50, y, f"Discount: ₹{bill['discount']}")
    y -= 20
    c.drawString(50, y, f"Final Total: ₹{round(bill['final_total'], 2)}")

    c.save()
    return output_path
