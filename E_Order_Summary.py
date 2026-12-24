
import streamlit as st
import pandas as pd
import json

from datetime import date
from openai import (
    OpenAI,
    AuthenticationError,
    APIConnectionError,
    APIStatusError,
    RateLimitError
)

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AI E-Commerce Order Summary",
    page_icon="🛒",
    layout="wide"
)

st.title("🛒 AI E-COMMERCE ORDER SUMMARY")

st.subheader(
    "Smart Order Management & AI Business Analysis"
)

st.write(
    "Enter your order details, calculate the order value "
    "and generate an intelligent AI-powered order summary."
)

# ==========================================
# 2. NVIDIA API CONFIGURATION
# ==========================================

try:
    NVIDIA_API_KEY = st.secrets["NVIDIA_API_KEY"]

    client = OpenAI(
        base_url="https://integrate.api.nvidia.com/v1",
        api_key=NVIDIA_API_KEY,
        timeout=90.0,
        max_retries=2
    )

except Exception:
    st.error(
        "NVIDIA API Key not found. "
        "Check .streamlit/secrets.toml"
    )
    st.stop()

MODEL = "nvidia/nemotron-3.5-lightning-30b-a3b"

# ==========================================
# 3. SESSION STATE
# ==========================================

if "order_summary" not in st.session_state:
    st.session_state.order_summary = None

if "ai_analysis" not in st.session_state:
    st.session_state.ai_analysis = None

# ==========================================
# 4. HELPER FUNCTIONS
# ==========================================

def format_currency(value):
    return f"₹{value:,.2f}"


def get_order_data(data):

    gross_subtotal = 0
    total_discount = 0

    products = []

    for _, row in data.iterrows():

        product = str(row["Product"]).strip()

        if not product:
            continue

        quantity = float(row["Quantity"])
        price = float(row["Unit Price"])
        discount_pct = float(row["Discount (%)"])

        gross = quantity * price
        discount = gross * discount_pct / 100
        line_total = gross - discount

        gross_subtotal += gross
        total_discount += discount

        products.append({
            "product": product,
            "quantity": quantity,
            "unit_price": price,
            "discount_percent": discount_pct,
            "gross_amount": round(gross, 2),
            "discount_amount": round(discount, 2),
            "final_amount": round(line_total, 2)
        })

    return gross_subtotal, total_discount, products


# ==========================================
# 5. NVIDIA API CONNECTION TEST
# ==========================================

with st.expander("🔌 NVIDIA API Connection Test"):

    if st.button("Test NVIDIA API Connection"):

        try:

            with st.spinner("Connecting to NVIDIA Nemotron..."):

                response = client.chat.completions.create(

                    model=MODEL,

                    messages=[
                        {
                            "role": "user",
                            "content": (
                                "Reply with exactly: "
                                "NVIDIA API Connected Successfully"
                            )
                        }
                    ],

                    temperature=0.2,
                    max_tokens=50,
                    stream=False,

                    extra_body={
                        "chat_template_kwargs": {
                            "enable_thinking": False
                        }
                    }
                )

                result = response.choices[0].message.content

                if result and result.strip():

                    st.success("NVIDIA API Connected Successfully!")
                    st.write(result)

                else:
                    st.warning("NVIDIA returned an empty response.")

        except AuthenticationError:
            st.error("Invalid NVIDIA API Key.")

        except RateLimitError as e:
            st.error(f"NVIDIA API quota exceeded: {e}")

        except APIConnectionError as e:
            st.error(f"Connection Error: {e}")

        except APIStatusError as e:
            st.error(
                f"NVIDIA API Error {e.status_code}: {e.message}"
            )

        except Exception as e:
            st.error(f"Unexpected Error: {e}")


# ==========================================
# 6. ORDER INFORMATION
# ==========================================

st.divider()

st.header("📦 Order Information")

with st.form("order_form"):

    col1, col2, col3 = st.columns(3)

    with col1:

        order_id = st.text_input(
            "Order ID",
            value="ORD-1001"
        )

        customer_name = st.text_input(
            "Customer Name",
            placeholder="Enter customer name"
        )

    with col2:

        order_date = st.date_input(
            "Order Date",
            value=date.today()
        )

        customer_email = st.text_input(
            "Customer Email",
            placeholder="customer@example.com"
        )

    with col3:

        order_status = st.selectbox(
            "Order Status",
            [
                "Pending",
                "Confirmed",
                "Processing",
                "Shipped",
                "Delivered",
                "Cancelled",
                "Returned"
            ]
        )

        payment_status = st.selectbox(
            "Payment Status",
            [
                "Pending",
                "Paid",
                "Partially Paid",
                "Failed",
                "Refunded",
                "Cash on Delivery"
            ]
        )

    delivery_address = st.text_input(
        "Delivery Location",
        placeholder="City, State"
    )

    expected_delivery = st.date_input(
        "Expected Delivery Date",
        value=date.today()
    )

    # ======================================
    # 7. PRODUCT DETAILS
    # ======================================

    st.divider()

    st.header("🛍️ Product Details")

    st.caption(
        "Add products, quantity, unit price and discount percentage."
    )

    initial_products = pd.DataFrame([
        {
            "Product": "Laptop",
            "Quantity": 1,
            "Unit Price": 45000.0,
            "Discount (%)": 5.0
        },
        {
            "Product": "Wireless Mouse",
            "Quantity": 2,
            "Unit Price": 800.0,
            "Discount (%)": 0.0
        }
    ])

    product_data = st.data_editor(

        initial_products,

        num_rows="dynamic",

        use_container_width=True,

        hide_index=True,

        column_config={

            "Product": st.column_config.TextColumn(
                "Product Name",
                required=True
            ),

            "Quantity": st.column_config.NumberColumn(
                "Quantity",
                min_value=1,
                step=1,
                format="%d"
            ),

            "Unit Price": st.column_config.NumberColumn(
                "Unit Price (₹)",
                min_value=0.0,
                step=100.0,
                format="%.2f"
            ),

            "Discount (%)": st.column_config.NumberColumn(
                "Discount (%)",
                min_value=0.0,
                max_value=100.0,
                step=1.0,
                format="%.1f"
            )
        }
    )

    # ======================================
    # 8. ADDITIONAL CHARGES
    # ======================================

    st.divider()

    st.header("💰 Additional Charges")

    col1, col2 = st.columns(2)

    with col1:

        shipping_charge = st.number_input(
            "Shipping Charge (₹)",
            min_value=0.0,
            value=100.0,
            step=10.0
        )

    with col2:

        tax_amount = st.number_input(
            "Tax Amount (₹)",
            min_value=0.0,
            value=0.0,
            step=10.0
        )

    remarks = st.text_area(
        "Order Remarks",
        placeholder="Any special instructions or order notes..."
    )

    submitted = st.form_submit_button(
        "Calculate Order Summary",
        type="primary",
        use_container_width=True
    )


# ==========================================
# 9. CALCULATE ORDER TOTAL
# ==========================================

if submitted:

    if not order_id.strip():
        st.error("Please enter an Order ID.")

    elif not customer_name.strip():
        st.error("Please enter customer name.")

    elif not delivery_address.strip():
        st.error("Please enter delivery location.")

    elif expected_delivery < order_date:
        st.error(
            "Expected delivery date cannot be earlier than order date."
        )

    elif product_data.empty:
        st.error("Please add at least one product.")

    else:

        try:

            if (
                (product_data["Product"].fillna("").astype(str).str.strip() == "")
                .any()
            ):
                st.error("Please enter a name for every product row.")

            elif (
                pd.to_numeric(
                    product_data["Quantity"], errors="coerce"
                ).isna().any()
                or (
                    pd.to_numeric(
                        product_data["Quantity"], errors="coerce"
                    ) <= 0
                ).any()
            ):
                st.error("Every product must have a valid quantity.")

            elif (
                pd.to_numeric(
                    product_data["Unit Price"], errors="coerce"
                ).isna().any()
                or (
                    pd.to_numeric(
                        product_data["Unit Price"], errors="coerce"
                    ) < 0
                ).any()
            ):
                st.error("Please enter valid product prices.")

            elif (
                pd.to_numeric(
                    product_data["Discount (%)"], errors="coerce"
                ).isna().any()
                or (
                    (pd.to_numeric(
                        product_data["Discount (%)"], errors="coerce"
                    ) < 0)
                    | (pd.to_numeric(
                        product_data["Discount (%)"], errors="coerce"
                    ) > 100)
                ).any()
            ):
                st.error("Discount must be between 0 and 100.")

            else:

                gross, discount, products = get_order_data(
                    product_data
                )

                if not products:
                    st.error("Please add at least one valid product.")

                else:

                    subtotal = gross - discount

                    grand_total = (
                        subtotal
                        + shipping_charge
                        + tax_amount
                    )

                    st.session_state.order_summary = {

                        "order_id": order_id,
                        "customer_name": customer_name,
                        "customer_email": customer_email,
                        "order_date": str(order_date),
                        "order_status": order_status,
                        "payment_status": payment_status,
                        "delivery_address": delivery_address,
                        "expected_delivery": str(expected_delivery),
                        "products": products,
                        "gross_subtotal": round(gross, 2),
                        "discount": round(discount, 2),
                        "subtotal": round(subtotal, 2),
                        "shipping": round(shipping_charge, 2),
                        "tax": round(tax_amount, 2),
                        "grand_total": round(grand_total, 2),
                        "remarks": remarks
                    }

                    st.session_state.ai_analysis = None

                    st.success("Order calculated successfully!")

        except Exception as e:

            st.error(f"Calculation Error: {e}")


# ==========================================
# 10. DISPLAY ORDER SUMMARY
# ==========================================

if st.session_state.order_summary:

    data = st.session_state.order_summary

    st.divider()

    st.header("📊 Order Summary Dashboard")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Order ID",
        data["order_id"]
    )

    col2.metric(
        "Total Products",
        len(data["products"])
    )

    col3.metric(
        "Total Discount",
        format_currency(data["discount"])
    )

    col4.metric(
        "Grand Total",
        format_currency(data["grand_total"])
    )

    # ======================================
    # 11. PRODUCT TABLE
    # ======================================

    st.subheader("Product-wise Breakdown")

    table_data = []

    for item in data["products"]:

        table_data.append({

            "Product": item["product"],
            "Quantity": item["quantity"],
            "Unit Price": format_currency(item["unit_price"]),
            "Discount": format_currency(item["discount_amount"]),
            "Final Amount": format_currency(item["final_amount"])

        })

    st.dataframe(
        pd.DataFrame(table_data),
        use_container_width=True,
        hide_index=True
    )

    # ======================================
    # 12. FINANCIAL BREAKDOWN
    # ======================================

    st.subheader("Financial Breakdown")

    financial_data = pd.DataFrame({

        "Description": [
            "Gross Subtotal",
            "Product Discount",
            "Subtotal After Discount",
            "Shipping Charge",
            "Tax Amount",
            "Grand Total"
        ],

        "Amount": [
            format_currency(data["gross_subtotal"]),
            format_currency(data["discount"]),
            format_currency(data["subtotal"]),
            format_currency(data["shipping"]),
            format_currency(data["tax"]),
            format_currency(data["grand_total"])
        ]
    })

    st.table(financial_data)

    # ======================================
    # 13. ORDER STATUS
    # ======================================

    st.subheader("Order and Delivery Status")

    col1, col2 = st.columns(2)

    with col1:

        st.write("**Order Status:**", data["order_status"])

        st.write("**Payment Status:**", data["payment_status"])

    with col2:

        st.write("**Order Date:**", data["order_date"])

        st.write(
            "**Expected Delivery:**",
            data["expected_delivery"]
        )

    # ======================================
    # 14. NVIDIA AI ORDER ANALYSIS
    # ======================================

    st.divider()

    st.header("🤖 NVIDIA AI Business Analysis")

    if st.button(
        "Generate AI Order Summary",
        type="primary",
        use_container_width=True
    ):

        try:

            with st.spinner(
                "NVIDIA Nemotron is analysing your order..."
            ):

                order_json = json.dumps(
                    data,
                    indent=2,
                    ensure_ascii=False
                )

                response = client.chat.completions.create(

                    model=MODEL,

                    messages=[

                        {
                            "role": "system",
                            "content": """
You are an expert E-Commerce Order Management
and Business Analysis AI assistant.

Analyse the supplied order information and
generate a professional business report.

Include the following sections:

1. ORDER OVERVIEW
Summarise order ID, customer, products and order value.

2. FINANCIAL ANALYSIS
Explain subtotal, discounts, shipping, taxes
and final payable amount.

3. PRODUCT ANALYSIS
Identify high-value products and quantities.

4. PAYMENT ANALYSIS
Explain the payment status and any outstanding
payment concerns based on the supplied data.

5. ORDER FULFILMENT
Analyse the current order status and expected
delivery date.

6. RISK AND ATTENTION POINTS
Highlight only issues supported by the order data.

7. BUSINESS RECOMMENDATIONS
Suggest practical next steps for the seller.

8. CUSTOMER COMMUNICATION
Prepare a short, professional customer update
based only on the supplied order details.

IMPORTANT RULES:

- Use the supplied information only.
- Never invent missing information.
- Do not assume payment is complete.
- Do not claim an order has shipped unless its
  status confirms shipment.
- Do not calculate a different order total.
- Use INR (₹) for all currency values.
- Clearly distinguish facts from recommendations.
- Use headings and bullet points.
- Keep the report professional and easy to understand.
"""
                        },

                        {
                            "role": "user",
                            "content": (
                                "Analyse this e-commerce order:\n\n"
                                + order_json
                            )
                        }

                    ],

                    temperature=0.3,
                    max_tokens=2200,
                    stream=False,

                    extra_body={
                        "chat_template_kwargs": {
                            "enable_thinking": False
                        }
                    }
                )

                result = response.choices[0].message.content

                if result and result.strip():

                    st.session_state.ai_analysis = result

                else:

                    st.warning(
                        "NVIDIA returned an empty response."
                    )

        except AuthenticationError:

            st.error("Invalid NVIDIA API Key.")

        except RateLimitError as e:

            st.error(f"NVIDIA API quota exceeded: {e}")

        except APIConnectionError as e:

            st.error(f"Unable to connect to NVIDIA API: {e}")

        except APIStatusError as e:

            st.error(
                f"NVIDIA API Error {e.status_code}: {e.message}"
            )

        except Exception as e:

            st.error(f"Unexpected Error: {e}")

    # ======================================
    # 15. DISPLAY AI ANALYSIS
    # ======================================

    if st.session_state.ai_analysis:

        st.success("AI Order Analysis Generated Successfully!")

        st.markdown(st.session_state.ai_analysis)

        # Download AI report
        st.download_button(
            label="Download AI Order Report",
            data=st.session_state.ai_analysis,
            file_name=f"{data['order_id']}_AI_Report.txt",
            mime="text/plain",
            use_container_width=True
        )

    # ======================================
    # 16. DOWNLOAD ORDER DATA
    # ======================================

    st.divider()

    st.subheader("Download Order Information")

    order_report = json.dumps(
        data,
        indent=4,
        ensure_ascii=False
    )

    st.download_button(
        label="Download Order Data (JSON)",
        data=order_report,
        file_name=f"{data['order_id']}_Order.json",
        mime="application/json"
    )


# ==========================================
# 17. FOOTER
# ==========================================

st.divider()

st.markdown(
    """
    <div style="text-align:center;">

    <h3>🛒 AI E-COMMERCE ORDER SUMMARY</h3>

    <p>Smart Orders. Intelligent Business Decisions.</p>

    <p>Powered by NVIDIA Nemotron AI</p>

    </div>
    """,
    unsafe_allow_html=True
)
