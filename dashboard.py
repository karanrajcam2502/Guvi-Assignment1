import streamlit as st
import mysql.connector
import pandas as pd
import matplotlib.pyplot as plt

# ---------------- DB CONNECTION ---------------- #
def get_connection():
    """Open a new MySQL connection using this project's credentials."""
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Cam@1998",   # <-- replace with your MySQL password
        database="PROJECT1"         # <-- replace with your actual DB name
    )


@st.cache_data
def fetch_data(query, params=None):
    """
    Run a query and return the result as a DataFrame.

    Opens and closes its own connection per call (matching the
    reference pattern) rather than holding one connection open for the
    whole app. st.cache_data means repeated calls with the same query
    and params are served from cache instead of hitting MySQL again.
    """
    conn = get_connection()
    try:
        df = pd.read_sql(query, conn, params=params)
    finally:
        conn.close()
    return df


# ---------------- SIDEBAR NAVIGATION ---------------- #
st.sidebar.title("Logistics Dashboard")
option = st.sidebar.radio(
    "Navigate",
    ("Home", "Shipment Analysis")
)

# ---------------- HOME ---------------- #
if option == "Home":
    st.title("Welcome to the Logistics Dashboard")
    st.write(
        "Use the sidebar to explore shipment-level filtering, cost, "
        "and delivery performance data."
    )

    total_shipments = fetch_data("SELECT COUNT(*) AS total FROM shipments")["total"].iloc[0]
    total_couriers = fetch_data("SELECT COUNT(*) AS total FROM courier_staff")["total"].iloc[0]
    total_routes = fetch_data("SELECT COUNT(*) AS total FROM routes")["total"].iloc[0]

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Shipments", f"{total_shipments:,}")
    col2.metric("Total Couriers", f"{total_couriers:,}")
    col3.metric("Total Routes", f"{total_routes:,}")

# ---------------- SHIPMENT ANALYSIS ---------------- #
elif option == "Shipment Analysis":

    st.title("Shipment Analysis")

    # 🔹 Origin list (equivalent to the reference's "Category" filter)
    origin_df = fetch_data("SELECT DISTINCT origin FROM shipments ORDER BY origin")
    origin = st.sidebar.selectbox("Select Origin", origin_df["origin"])

    # 🔹 Destination list, dependent on the selected origin
    # (equivalent to the reference's "Sub-Category" filter — fixed to
    # actually filter by the parent selection using a parameterized query)
    dest_df = fetch_data(
        "SELECT DISTINCT destination FROM shipments WHERE origin = %s ORDER BY destination",
        (origin,)
    )
    destinations = st.sidebar.multiselect(
        "Select Destination(s)",
        dest_df["destination"]
    )

    # 🔹 Search box
    search = st.sidebar.text_input("Search Shipment ID")

    # 🔹 Cost range (equivalent to the reference's sales range)
    min_cost = st.sidebar.number_input("Min Total Cost", value=0)
    max_cost = st.sidebar.number_input("Max Total Cost", value=100000)

    # ---------------- SQL QUERY ---------------- #
    query = """
    SELECT
        s.shipment_id,
        s.order_date,
        s.origin,
        s.destination,
        s.weight,
        s.status,
        cs.name AS courier_name,
        SUM(COALESCE(c.fuel_cost, 0)) AS TotalFuel,
        SUM(COALESCE(c.labor_cost, 0)) AS TotalLabor,
        SUM(COALESCE(c.misc_cost, 0)) AS TotalMisc,
        SUM(COALESCE(c.fuel_cost, 0) + COALESCE(c.labor_cost, 0) + COALESCE(c.misc_cost, 0)) AS TotalCost
    FROM shipments s
    LEFT JOIN courier_staff cs ON s.courier_id = cs.courier_id
    LEFT JOIN costs c ON s.shipment_id = c.shipment_id
    WHERE s.origin = %s
    """

    params = [origin]

    if destinations:
        placeholders = ",".join(["%s"] * len(destinations))
        query += f" AND s.destination IN ({placeholders})"
        params.extend(destinations)

    if search:
        query += " AND s.shipment_id LIKE %s"
        params.append(f"%{search}%")

    query += """
    GROUP BY s.shipment_id, s.order_date, s.origin, s.destination,
             s.weight, s.status, cs.name
    HAVING TotalCost BETWEEN %s AND %s
    """

    params.extend([min_cost, max_cost])

    df = fetch_data(query, tuple(params))

    st.subheader("Filtered Shipment Data")
    st.dataframe(df)

    # ---------------- BAR CHART ---------------- #
    if not df.empty:
        chart_df = df.groupby("destination")["TotalCost"].sum().reset_index()

        fig, ax = plt.subplots()
        ax.bar(chart_df["destination"], chart_df["TotalCost"])
        ax.set_xlabel("Destination")
        ax.set_ylabel("Total Cost ($)")
        ax.set_title(f"Total Cost by Destination — Origin: {origin}")
        plt.xticks(rotation=45, ha="right")
        st.pyplot(fig)
    else:
        st.info("No shipments match the current filters.")
