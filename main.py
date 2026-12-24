import streamlit as st
import pandas as pd
import plotly.express as px


st.set_page_config(
    page_title="Modiji Chai Sales Analytics",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    header[data-testid="stHeader"] { display: none; }
    div[data-testid="stToolbar"] { display: none; }
    footer { display: none; }

    html, body, .stApp {
        background-color: #FFFFFF;
        color: #1C1917;
        font-family: -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", Roboto, sans-serif;
        overflow-x: hidden;
    }

    .block-container {
        max-width: 1080px;
        padding-top: 1.75rem;
        padding-bottom: 2.5rem;
        margin: 0 auto;
    }

    section[data-testid="stSidebar"] {
        background-color: #FAF8F5;
        border-right: 1px solid #E7E5E4;
    }

    .editorial-header {
        border-bottom: 1px solid #E7E5E4;
        padding-bottom: 1rem;
        margin-bottom: 1.25rem;
    }

    .editorial-title {
        font-size: 1.75rem;
        font-weight: 700;
        color: #1C1917;
        letter-spacing: -0.02em;
        margin: 0 0 0.25rem 0;
    }

    .editorial-subtitle {
        font-size: 0.95rem;
        color: #57534E;
        margin: 0;
    }

    .kpi-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
        gap: 0.75rem;
        margin-bottom: 1.5rem;
    }

    .kpi-card {
        background-color: #FFFFFF;
        border: 1px solid #E7E5E4;
        border-radius: 8px;
        padding: 0.95rem 1rem;
    }

    .kpi-label {
        font-size: 0.72rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #78716C;
        margin-bottom: 0.3rem;
    }

    .kpi-value {
        font-size: 1.35rem;
        font-weight: 700;
        color: #1C1917;
        margin: 0;
    }

    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E7E5E4;
        border-radius: 8px;
        padding: 0.85rem 1rem;
    }

    div[data-testid="stDataFrame"] {
        border: 1px solid #E7E5E4;
        border-radius: 8px;
    }

    .stButton > button, .stDownloadButton > button {
        border-radius: 6px;
        border: 1px solid #E7E5E4;
        font-weight: 500;
        box-shadow: none;
    }

    .stButton > button[kind="primary"] {
        background-color: #B45309;
        border-color: #B45309;
        color: #FFFFFF;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_data() -> pd.DataFrame:
    data = pd.read_csv("modiji_chai_sales.csv")
    data["Date"] = pd.to_datetime(data["Date"], errors="coerce")
    data["Revenue_INR"] = pd.to_numeric(data["Revenue_INR"], errors="coerce").fillna(0)
    data["Cups_Sold"] = pd.to_numeric(data["Cups_Sold"], errors="coerce").fillna(0)
    data["Year"] = data["Year"].astype(str).str.strip()
    return data


def style_plotly_chart(fig):
    fig.update_layout(
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(color="#1C1917", family="sans-serif"),
        margin=dict(l=16, r=16, t=44, b=16),
        xaxis=dict(gridcolor="#E7E5E4", linecolor="#E7E5E4"),
        yaxis=dict(gridcolor="#E7E5E4", linecolor="#E7E5E4"),
    )
    return fig


try:
    df = load_data()
except Exception as exc:
    st.error(f"Could not load modiji_chai_sales.csv: {exc}")
    st.stop()

required_cols = [
    "Year",
    "State",
    "City",
    "Customer_Name",
    "Customer_Category",
    "Chai_Type",
    "Cups_Sold",
    "Revenue_INR",
    "Payment_Method",
    "Order_ID",
    "Date",
]
missing_cols = [c for c in required_cols if c not in df.columns]
if missing_cols:
    st.error(f"Missing required columns in dataset: {missing_cols}")
    st.stop()

st.sidebar.header("Filters")

years = sorted(df["Year"].dropna().unique().tolist())
selected_years = st.sidebar.multiselect("Year", options=years, default=years)

states = sorted(df["State"].dropna().unique().tolist())
selected_states = st.sidebar.multiselect("State", options=states, default=states)

categories = sorted(df["Customer_Category"].dropna().unique().tolist())
selected_categories = st.sidebar.multiselect(
    "Customer Category", options=categories, default=categories
)

chai_types = sorted(df["Chai_Type"].dropna().unique().tolist())
selected_chai = st.sidebar.multiselect("Chai Type", options=chai_types, default=chai_types)

payment_methods = sorted(df["Payment_Method"].dropna().unique().tolist())
selected_payments = st.sidebar.multiselect(
    "Payment Method", options=payment_methods, default=payment_methods
)

search_customer = st.sidebar.text_input("Search Customer Name", "")

filtered_df = df[
    (df["Year"].isin(selected_years))
    & (df["State"].isin(selected_states))
    & (df["Customer_Category"].isin(selected_categories))
    & (df["Chai_Type"].isin(selected_chai))
    & (df["Payment_Method"].isin(selected_payments))
].copy()

if search_customer.strip():
    filtered_df = filtered_df[
        filtered_df["Customer_Name"].str.contains(search_customer.strip(), case=False, na=False)
    ]

st.markdown(
    """
    <div class="editorial-header">
        <h1 class="editorial-title">Modiji Chai Sales Before 2014</h1>
        <p class="editorial-subtitle">Historical revenue, volume, regional distribution, and customer ledger explorer.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

total_revenue = filtered_df["Revenue_INR"].sum()
total_cups = filtered_df["Cups_Sold"].sum()
total_orders = len(filtered_df)
avg_order_value = (total_revenue / total_orders) if total_orders > 0 else 0

st.markdown(
    f"""
    <div class="kpi-grid">
        <div class="kpi-card">
            <div class="kpi-label">Total Revenue</div>
            <p class="kpi-value">INR {total_revenue:,.0f}</p>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Total Cups Sold</div>
            <p class="kpi-value">{total_cups:,.0f}</p>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Total Orders</div>
            <p class="kpi-value">{total_orders:,}</p>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Avg Order Value</div>
            <p class="kpi-value">INR {avg_order_value:,.2f}</p>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

if filtered_df.empty:
    st.warning("No records match the current filter selection.")
    st.stop()

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "Overview",
        "VIP Chai Board",
        "Payment Department",
        "Chai Ledger",
        "Data Explorer",
    ]
)

palette = ["#B45309", "#D97706", "#78716C", "#92400E", "#A8A29E", "#57534E"]

with tab1:
    col1, col2 = st.columns(2)

    with col1:
        yearly_rev = (
            filtered_df.groupby("Year", as_index=False)["Revenue_INR"].sum().sort_values("Year")
        )
        fig_year = px.line(
            yearly_rev,
            x="Year",
            y="Revenue_INR",
            markers=True,
            title="Chai Revenue Over the Years",
            color_discrete_sequence=["#B45309"],
        )
        st.plotly_chart(style_plotly_chart(fig_year), use_container_width=True)

    with col2:
        chai_rev = (
            filtered_df.groupby("Chai_Type", as_index=False)["Revenue_INR"]
            .sum()
            .sort_values("Revenue_INR", ascending=False)
        )
        fig_chai = px.bar(
            chai_rev,
            x="Chai_Type",
            y="Revenue_INR",
            title="Revenue by Chai Type",
            color_discrete_sequence=["#B45309"],
        )
        st.plotly_chart(style_plotly_chart(fig_chai), use_container_width=True)

    col3, col4 = st.columns(2)

    with col3:
        state_rev = (
            filtered_df.groupby("State", as_index=False)["Revenue_INR"]
            .sum()
            .sort_values("Revenue_INR", ascending=False)
            .head(10)
        )
        fig_state = px.bar(
            state_rev,
            x="Revenue_INR",
            y="State",
            orientation="h",
            title="Top 10 States by Revenue",
            color_discrete_sequence=["#D97706"],
        )
        fig_state.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(style_plotly_chart(fig_state), use_container_width=True)

    with col4:
        cat_rev = (
            filtered_df.groupby("Customer_Category", as_index=False)["Revenue_INR"]
            .sum()
            .sort_values("Revenue_INR", ascending=False)
        )
        fig_cat = px.pie(
            cat_rev,
            names="Customer_Category",
            values="Revenue_INR",
            title="Revenue Share by Customer Category",
            hole=0.45,
            color_discrete_sequence=palette,
        )
        st.plotly_chart(style_plotly_chart(fig_cat), use_container_width=True)

with tab2:
    st.subheader("Top Customers by Revenue")
    vip_df = (
        filtered_df.groupby(["Customer_Name", "Customer_Category"], as_index=False)
        .agg(
            Total_Cups=("Cups_Sold", "sum"),
            Total_Revenue=("Revenue_INR", "sum"),
            Orders=("Order_ID", "count"),
        )
        .sort_values("Total_Revenue", ascending=False)
    )
    fig_vip = px.bar(
        vip_df.head(15),
        x="Total_Revenue",
        y="Customer_Name",
        color="Customer_Category",
        orientation="h",
        title="Top 15 Customers by Revenue",
        color_discrete_sequence=palette,
    )
    fig_vip.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(style_plotly_chart(fig_vip), use_container_width=True)
    st.dataframe(vip_df.head(25), use_container_width=True, hide_index=True)

with tab3:
    st.subheader("Payment Method Breakdown")
    pay_df = (
        filtered_df.groupby("Payment_Method", as_index=False)
        .agg(
            Total_Orders=("Order_ID", "count"),
            Total_Cups=("Cups_Sold", "sum"),
            Total_Revenue=("Revenue_INR", "sum"),
        )
        .sort_values("Total_Revenue", ascending=False)
    )
    col_p1, col_p2 = st.columns(2)
    with col_p1:
        fig_pay_rev = px.bar(
            pay_df,
            x="Payment_Method",
            y="Total_Revenue",
            title="Revenue by Payment Method",
            color_discrete_sequence=["#B45309"],
        )
        st.plotly_chart(style_plotly_chart(fig_pay_rev), use_container_width=True)
    with col_p2:
        fig_pay_orders = px.pie(
            pay_df,
            names="Payment_Method",
            values="Total_Orders",
            title="Order Count by Payment Method",
            hole=0.45,
            color_discrete_sequence=palette,
        )
        st.plotly_chart(style_plotly_chart(fig_pay_orders), use_container_width=True)

    st.dataframe(pay_df, use_container_width=True, hide_index=True)

with tab4:
    st.subheader("Chai Ledger")
    ledger_df = (
        filtered_df.groupby(["Year", "Chai_Type"], as_index=False)
        .agg(
            Orders=("Order_ID", "count"),
            Cups_Sold=("Cups_Sold", "sum"),
            Revenue_INR=("Revenue_INR", "sum"),
        )
        .sort_values(["Year", "Revenue_INR"], ascending=[True, False])
    )
    st.dataframe(ledger_df, use_container_width=True, hide_index=True)

with tab5:
    st.subheader("Data Explorer")
    st.dataframe(filtered_df, use_container_width=True, hide_index=True)

    col_d1, col_d2 = st.columns(2)
    with col_d1:
        filtered_csv = filtered_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Download Filtered CSV",
            data=filtered_csv,
            file_name="modiji_chai_sales_filtered.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with col_d2:
        full_csv = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Download Full Original Dataset",
            data=full_csv,
            file_name="modiji_chai_sales.csv",
            mime="text/csv",
            use_container_width=True,
        )
