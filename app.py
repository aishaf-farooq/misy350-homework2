import streamlit as st
import json
from pathlib import Path

st.set_page_config(
    page_title="Smart Coffee Kiosk",
    layout="centered"
)

st.title("Smart Coffee Kiosk")

json_file = Path("inventory.json")

if json_file.exists():
    with open(json_file, "r") as f:
        inventory = json.load(f)
else:
    inventory = []

if "orders" not in st.session_state:
    st.session_state.orders = []

if "next_order_id" not in st.session_state:
    st.session_state.next_order_id = 1

tab1, tab2, tab3, tab4 = st.tabs([
    "Place Order",
    "View Inventory",
    "Restock",
    "Manage Orders"
])

with tab1:
    st.subheader("Place Order")

    item_names = []

    for item in inventory:
        item_names.append(item["name"])

    selected_item_name = st.selectbox("Select Item", item_names)
    quantity = st.number_input("Quantity", min_value=1, step=1)
    customer_name = st.text_input("Customer Name")

    if st.button("Place Order"):
        selected_item = None

        for item in inventory:
            if item["name"] == selected_item_name:
                selected_item = item

        if selected_item is not None:
            if selected_item["stock"] >= quantity:
                selected_item["stock"] = selected_item["stock"] - quantity

                total_price = selected_item["price"] * quantity

                order = {
                    "order_id": st.session_state.next_order_id,
                    "customer": customer_name,
                    "item": selected_item["name"],
                    "quantity": quantity,
                    "total": total_price,
                    "status": "Placed"
                }

                st.session_state.orders.append(order)
                st.session_state.next_order_id = st.session_state.next_order_id + 1

                with open(json_file, "w") as f:
                    json.dump(inventory, f, indent=4)

                st.success("Order Placed")

                with st.expander("View Receipt"):
                    st.write("Order ID")
                    st.write(order["order_id"])
                    st.write("Customer")
                    st.write(order["customer"])
                    st.write("Item")
                    st.write(order["item"])
                    st.write("Quantity")
                    st.write(order["quantity"])
                    st.write("Total")
                    st.write(order["total"])
                    st.write("Status")
                    st.write(order["status"])
            else:
                st.error("Out of Stock")

with tab2:
    st.subheader("View Inventory")

    search_text = st.text_input("Search Item Name")

    total_items_in_stock = 0

    for item in inventory:
        total_items_in_stock = total_items_in_stock + item["stock"]

    st.write("Total Items in Stock")
    st.write(total_items_in_stock)

    st.write("Inventory List")

    for item in inventory:
        if search_text == "":
            if item["stock"] < 10:
                st.warning(item)
            else:
                st.write(item)
        else:
            if search_text == item["name"]:
                if item["stock"] < 10:
                    st.warning(item)
                else:
                    st.write(item)

with tab3:
    st.subheader("Restock")

    restock_names = []

    for item in inventory:
        restock_names.append(item["name"])

    restock_item_name = st.selectbox("Select Item to Restock", restock_names)
    restock_amount = st.number_input("Add Stock Amount", min_value=1, step=1)

    if st.button("Update Stock"):
        for item in inventory:
            if item["name"] == restock_item_name:
                item["stock"] = item["stock"] + restock_amount

        with open(json_file, "w") as f:
            json.dump(inventory, f, indent=4)

        st.success("Stock Updated")

with tab4:
    st.subheader("Manage Orders")

    st.write("Orders")

    for order in st.session_state.orders:
        st.write(order)

    cancel_order_id = st.number_input("Order ID to Cancel", min_value=1, step=1)

    if st.button("Cancel Order"):
        for order in st.session_state.orders:
            if order["order_id"] == cancel_order_id:
                if order["status"] == "Placed":
                    order["status"] = "Cancelled"

                    for item in inventory:
                        if item["name"] == order["item"]:
                            item["stock"] = item["stock"] + order["quantity"]

                    with open(json_file, "w") as f:
                        json.dump(inventory, f, indent=4)

                    st.success("Order Cancelled")