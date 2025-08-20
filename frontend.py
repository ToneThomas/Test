import streamlit as st
import pandas as pd
from backend_fin import (
    create_tables, add_product, get_all_products, update_stock,
    add_order, get_all_orders, get_order_details,
    add_shipment, get_all_shipments, get_business_insights, get_low_stock_alerts
)

# Initialize the database and tables
create_tables()

st.set_page_config(layout="wide")

st.title("Supply Chain Operations Dashboard 📊")
st.markdown("---")

# Main menu sidebar
menu = st.sidebar.radio("Navigation", ["Dashboard", "Inventory Management", "Order & Shipment Tracking", "Business Insights"])

if menu == "Dashboard":
    st.header("Real-Time Dashboard")

    st.subheader("Key Metrics")
    insights = get_business_insights()
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(label="Total Products", value=insights.get('total_products', 0))
    with col2:
        st.metric(label="Total Stock", value=insights.get('total_stock', 0))
    with col3:
        st.metric(label="Total Orders", value=insights.get('total_orders', 0))

    st.markdown("---")

    st.subheader("Low Stock Alerts ⚠️")
    low_stock_items = get_low_stock_alerts(threshold=20) # Alert if stock is below 20
    if low_stock_items:
        df_low_stock = pd.DataFrame(low_stock_items, columns=["Product Name", "SKU", "Stock Quantity"])
        st.warning("The following products are running low on stock!")
        st.table(df_low_stock)
    else:
        st.success("All products are well-stocked!")

    st.markdown("---")
    
    st.subheader("Inventory Summary")
    products = get_all_products()
    if products:
        df_products = pd.DataFrame(products, columns=["ID", "Name", "SKU", "Stock Quantity"])
        st.table(df_products)
    else:
        st.info("No products found in inventory.")

elif menu == "Inventory Management":
    st.header("Inventory Management")
    st.markdown("Manage your product inventory with ease. You can **add new products** or **update existing stock levels**.")
    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Add New Product 📦")
        with st.form("add_product_form"):
            name = st.text_input("Product Name", key="add_name")
            sku = st.text_input("SKU", key="add_sku")
            stock_quantity = st.number_input("Initial Stock Quantity", min_value=0, key="add_stock")
            submitted = st.form_submit_button("Add Product")
            if submitted:
                if add_product(name, sku, stock_quantity):
                    st.success(f"Product '{name}' added successfully!")
                else:
                    st.error("Error adding product. Please check the SKU for duplicates.")

    with col2:
        st.subheader("Update Stock Level ⬆️⬇️")
        products = get_all_products()
        if products:
            product_dict = {p[1]: p[0] for p in products}
            selected_product_name = st.selectbox("Select Product", list(product_dict.keys()))
            if selected_product_name:
                selected_product_id = product_dict[selected_product_name]
                current_stock = [p[3] for p in products if p[0] == selected_product_id][0]
                new_stock = st.number_input(f"New Stock Quantity (Current: {current_stock})", min_value=0, value=current_stock)
                if st.button("Update Stock"):
                    if update_stock(selected_product_id, new_stock):
                        st.success("Stock updated successfully!")
                    else:
                        st.error("Error updating stock.")
        else:
            st.info("Please add products first.")

elif menu == "Order & Shipment Tracking":
    st.header("Order & Shipment Tracking")
    st.markdown("Track **customer orders** and **manage shipment statuses** from this section.")
    st.markdown("---")

    tab1, tab2 = st.tabs(["Orders", "Shipments"])

    with tab1:
        st.subheader("Create New Order 🛒")
        products = get_all_products()
        if products:
            product_dict = {p[1]: p[0] for p in products}
            with st.form("add_order_form"):
                customer_name = st.text_input("Customer Name")
                items = []
                st.write("Add Order Items:")
                item_count = st.number_input("Number of different items", min_value=1, value=1)
                for i in range(item_count):
                    col_item1, col_item2 = st.columns(2)
                    with col_item1:
                        product_name = st.selectbox(f"Product {i+1}", list(product_dict.keys()), key=f"product_{i}")
                    with col_item2:
                        quantity = st.number_input(f"Quantity for {product_name}", min_value=1, key=f"quantity_{i}")
                    if product_name:
                        items.append({'product_id': product_dict[product_name], 'quantity': quantity})
                
                submitted = st.form_submit_button("Place Order")
                if submitted:
                    if add_order(customer_name, items):
                        st.success("Order placed successfully and stock updated!")
                    else:
                        st.error("Error placing order.")

            st.subheader("Recent Orders")
            orders = get_all_orders()
            if orders:
                df_orders = pd.DataFrame(orders, columns=["ID", "Customer Name", "Order Date"])
                st.table(df_orders)
                
                selected_order_id = st.selectbox("Select an Order to View Details", [o[0] for o in orders])
                if selected_order_id:
                    details = get_order_details(selected_order_id)
                    df_details = pd.DataFrame(details, columns=["Product Name", "Quantity"])
                    st.write(f"**Order Details for Order ID: {selected_order_id}**")
                    st.table(df_details)

            else:
                st.info("No orders have been placed yet.")

    with tab2:
        st.subheader("Manage Shipments 🚚")
        
        st.markdown("Add a New Shipment")
        orders_for_shipment = get_all_orders()
        if orders_for_shipment:
            order_id_list = [o[0] for o in orders_for_shipment]
            col_ship1, col_ship2 = st.columns(2)
            with col_ship1:
                selected_order_id_ship = st.selectbox("Select Order to Ship", order_id_list)
            with col_ship2:
                status = st.selectbox("Select Status", ["Pending", "In Transit", "Delivered"])
            
            if st.button("Create Shipment"):
                if add_shipment(selected_order_id_ship, status):
                    st.success(f"Shipment for order {selected_order_id_ship} created successfully!")
                else:
                    st.error("Error creating shipment.")
        else:
            st.info("No orders to ship.")

        st.markdown("---")
        st.subheader("Shipment History")
        shipments = get_all_shipments()
        if shipments:
            df_shipments = pd.DataFrame(shipments, columns=["Shipment ID", "Status", "Customer Name", "Order Date"])
            st.table(df_shipments)
        else:
            st.info("No shipment history found.")

elif menu == "Business Insights":
    st.header("Business Insights & Analytics 📊")
    st.markdown("Gain valuable insights into your supply chain with key performance indicators.")
    st.markdown("---")

    insights = get_business_insights()
    
    st.subheader("Aggregate Insights")
    st.markdown("These insights are generated using `COUNT`, `SUM`, `AVG`, `MIN`, and `MAX` database functions.")
    
    if insights:
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Number of Products", insights.get('total_products', 0))
            st.metric("Total Stock Quantity", insights.get('total_stock', 0))
        with col2:
            st.metric("Total Number of Orders", insights.get('total_orders', 0))
            st.metric("Average Stock per Product", insights.get('avg_stock_per_product', 0))
        with col3:
            if insights.get('most_stocked_product'):
                st.metric("Most Stocked Item", f"{insights['most_stocked_product'][0]}", f"({insights['most_stocked_product'][1]} units)")
            if insights.get('least_stocked_product'):
                st.metric("Least Stocked Item", f"{insights['least_stocked_product'][0]}", f"({insights['least_stocked_product'][1]} units)")
    else:
        st.warning("No data available to generate insights.")
    
    st.markdown("---")
    
    st.subheader("Low Stock Alert Report")
    low_stock_items = get_low_stock_alerts()
    if low_stock_items:
        st.warning("The following items have stock levels below the default threshold (10 units).")
        df_low_stock = pd.DataFrame(low_stock_items, columns=["Product Name", "SKU", "Stock Quantity"])
        st.table(df_low_stock)
    else:
        st.success("No products are currently at a low stock level.")