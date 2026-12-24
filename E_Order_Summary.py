import streamlit as st 
from openai import OpenAI
st.title("E-COMMERCE ORDERS PLACED")


# ============================================================
# NVIDIA API Configuration (read from secrets.toml)
# ============================================================
NVIDIA_BASE_URL = "https://integrate.api.nvidia.com/v1"
NVIDIA_MODEL = "nvidia/nemotron-3-ultra-550b-a55b"


def get_nvidia_client():
    """Get NVIDIA API client using st.secrets."""
    api_key = st.secrets.get("NVIDIA_API_KEY")
    if not api_key:
        return None
    return OpenAI(base_url=NVIDIA_BASE_URL, api_key=api_key)


# ============================================================
# Core Calculation Logic
# ============================================================
def calculate_order(item_name, quantity, unit_price, tax_rate=0.08):
    total_cost = quantity * unit_price

    if total_cost > 100:
        discount = total_cost * 0.05
    else:
        discount = 0.0

    discounted_total = total_cost - discount
    tax = discounted_total * tax_rate
    final_amount = discounted_total + tax

    return {
        "item_name": item_name,
        "quantity": quantity,
        "unit_price": unit_price,
        "total_cost": total_cost,
        "discount": discount,
        "tax": tax,
        "final_amount": final_amount,
    }


# ============================================================
# Optional: AI Summary via NVIDIA API
# ============================================================
def generate_ai_summary(order):
    client = get_nvidia_client()
    if client is None:
        return None

    prompt = (
        f"Write a concise English order summary (no more than 60 words) "
        f"based on the following order data:\n"
        f"Item: {order['item_name']}\n"
        f"Quantity: {order['quantity']}\n"
        f"Unit Price: ${order['unit_price']:.2f}\n"
        f"Total Cost: ${order['total_cost']:.2f}\n"
        f"Discount: ${order['discount']:.2f}\n"
        f"Tax: ${order['tax']:.2f}\n"
        f"Final Amount: ${order['final_amount']:.2f}\n"
    )

    try:
        response = client.chat.completions.create(
            model=NVIDIA_MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=150,
            temperature=0.3,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"AI summary generation failed: {e}"


# ============================================================
# Streamlit UI
# ============================================================
st.set_page_config(page_title="E-Commerce Order Summary", layout="centered")
st.subheader("Enter Item Details")

item_name = st.text_input("Item Name", value="Laptop")
quantity = st.number_input("Quantity", min_value=1, value=2, step=1)
unit_price = st.number_input("Price per Unit (USD)", min_value=0.01, value=500.00, step=10.00)

with st.expander("Advanced Options: Custom Tax Rate"):
    tax_rate_percent = st.number_input(
        "Tax Rate (%)", min_value=0.0, max_value=50.0, value=8.0, step=0.5
    )
tax_rate = tax_rate_percent / 100.0

if st.button("Calculate Order Summary", type="primary"):
    order = calculate_order(item_name, quantity, unit_price, tax_rate)

    st.divider()
    st.subheader("Order Summary")

    col1, col2 = st.columns(2)
    with col1:
        st.metric("Item Name", order["item_name"])
        st.metric("Quantity", order["quantity"])
        st.metric("Unit Price", f"${order['unit_price']:.2f}")
    with col2:
        st.metric("Total Cost (Before Discount)", f"${order['total_cost']:.2f}")
        st.metric("Discount", f"-${order['discount']:.2f}")
        st.metric("Tax", f"+${order['tax']:.2f}")

    st.metric("Final Payable Amount", f"${order['final_amount']:.2f}")

    st.divider()
    st.subheader("AI Order Summary (Optional)")

    if st.secrets.get("NVIDIA_API_KEY"):
        if st.button("Generate AI Summary"):
            with st.spinner("Calling NVIDIA NIM..."):
                summary = generate_ai_summary(order)
            if summary:
                st.info(summary)
    else:
        st.caption("NVIDIA_API_KEY not found in secrets.toml. AI summary unavailable.")