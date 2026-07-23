import streamlit as st
import pandas as pd
import plotly.express as px
import os

st.set_page_config(
    page_title="European Bank Customer Churn Dashboard",
    page_icon="🏦",
    layout="wide"
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

st.write("Current folder:", BASE_DIR)
st.write("Files available:", os.listdir(BASE_DIR))

csv_path = os.path.join(BASE_DIR, "European_Bank_Project_1.csv")

st.write("CSV path:", csv_path)

try:
    df = pd.read_csv(csv_path, engine="python")
    st.success("CSV loaded successfully!")
    st.write(df.head())
except Exception as e:
    st.error(str(e))
# ---------------- CREATE AGE GROUP ---------------- #

df["Age Group"] = pd.cut(
    df["Age"],
    bins=[18,30,40,50,60,100],
    labels=["18-30","31-40","41-50","51-60","60+"]
)

# ---------------- SIDEBAR ---------------- #

st.sidebar.title("Dashboard Filters")

selected_geo = st.sidebar.multiselect(
    "Geography",
    options=df["Geography"].unique(),
    default=df["Geography"].unique()
)

selected_gender = st.sidebar.multiselect(
    "Gender",
    options=df["Gender"].unique(),
    default=df["Gender"].unique()
)

selected_age = st.sidebar.multiselect(
    "Age Group",
    options=df["Age Group"].unique(),
    default=df["Age Group"].unique()
)

selected_active = st.sidebar.multiselect(
    "Active Member",
    options=df["IsActiveMember"].unique(),
    default=df["IsActiveMember"].unique()
)

selected_card = st.sidebar.multiselect(
    "Credit Card Holder",
    options=df["HasCrCard"].unique(),
    default=df["HasCrCard"].unique()
)

# ---------------- FILTER DATA ---------------- #

filtered_df = df[
    (df["Geography"].isin(selected_geo)) &
    (df["Gender"].isin(selected_gender)) &
    (df["Age Group"].isin(selected_age)) &
    (df["IsActiveMember"].isin(selected_active)) &
    (df["HasCrCard"].isin(selected_card))
]

# ---------------- DASHBOARD TITLE ---------------- #

st.title("🏦 European Bank Customer Churn Dashboard")

st.markdown("Customer Churn Analysis using Streamlit")

st.divider()

# ---------------- KPI CALCULATIONS ---------------- #

total_customers = len(filtered_df)

churned_customers = filtered_df["Exited"].sum()

retained_customers = total_customers - churned_customers

churn_rate = (
    churned_customers / total_customers * 100
    if total_customers > 0 else 0
)

average_balance = filtered_df["Balance"].mean()

# ---------------- KPI CARDS ---------------- #

kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)

kpi1.metric(
    "Total Customers",
    f"{total_customers:,}"
)

kpi2.metric(
    "Churned Customers",
    f"{churned_customers:,}"
)

kpi3.metric(
    "Retained Customers",
    f"{retained_customers:,}"
)

kpi4.metric(
    "Churn Rate",
    f"{churn_rate:.2f}%"
)

kpi5.metric(
    "Average Balance",
    f"${average_balance:,.0f}"
)

st.divider()
# ---------------- VISUALIZATIONS ---------------- #

st.header("Customer Churn Analysis")

# ---------------- ROW 1 ---------------- #

col1, col2 = st.columns(2)

with col1:

    geo = (
        filtered_df.groupby("Geography")["Exited"]
        .mean()
        .reset_index()
    )

    geo["Exited"] = geo["Exited"] * 100

    fig_geo = px.bar(
        geo,
        x="Geography",
        y="Exited",
        color="Geography",
        text=geo["Exited"].round(1),
        title="Churn Rate by Geography"
    )

    fig_geo.update_layout(
        xaxis_title="Geography",
        yaxis_title="Churn Rate (%)"
    )

    st.plotly_chart(fig_geo, use_container_width=True)

with col2:

    gender = (
        filtered_df.groupby("Gender")["Exited"]
        .mean()
        .reset_index()
    )

    gender["Exited"] *= 100

    fig_gender = px.pie(
        gender,
        names="Gender",
        values="Exited",
        hole=0.60,
        title="Churn Rate by Gender"
    )

    st.plotly_chart(fig_gender, use_container_width=True)

# ---------------- ROW 2 ---------------- #

col3, col4 = st.columns(2)

with col3:

    product = (
        filtered_df.groupby("NumOfProducts")["Exited"]
        .mean()
        .reset_index()
    )

    product["Exited"] *= 100

    fig_product = px.bar(
        product,
        x="NumOfProducts",
        y="Exited",
        color="NumOfProducts",
        text=product["Exited"].round(1),
        title="Churn Rate by Number of Products"
    )

    st.plotly_chart(fig_product, use_container_width=True)

with col4:

    age = (
        filtered_df.groupby("Age Group")["Exited"]
        .mean()
        .reset_index()
    )

    age["Exited"] *= 100

    fig_age = px.bar(
        age,
        x="Age Group",
        y="Exited",
        color="Age Group",
        text=age["Exited"].round(1),
        title="Churn Rate by Age Group"
    )

    st.plotly_chart(fig_age, use_container_width=True)

# ---------------- ROW 3 ---------------- #

col5, col6 = st.columns(2)

with col5:

    active = (
        filtered_df["IsActiveMember"]
        .value_counts()
        .reset_index()
    )

    active.columns = ["Status", "Customers"]

    active["Status"] = active["Status"].replace(
        {
            1: "Active",
            0: "Inactive"
        }
    )

    fig_active = px.pie(
        active,
        names="Status",
        values="Customers",
        hole=0.60,
        title="Active vs Inactive Members"
    )

    st.plotly_chart(fig_active, use_container_width=True)

with col6:

    fig_balance = px.scatter(
        filtered_df,
        x="Balance",
        y="EstimatedSalary",
        color="Exited",
        hover_data=["Geography", "Gender", "Age"],
        title="Balance vs Estimated Salary"
    )

    st.plotly_chart(fig_balance, use_container_width=True)
    # ---------------- ADDITIONAL ANALYSIS ---------------- #

st.header("Additional Customer Insights")

# ---------------- ROW 4 ---------------- #

col7, col8 = st.columns(2)

with col7:

    fig_credit = px.histogram(
        filtered_df,
        x="CreditScore",
        nbins=25,
        title="Credit Score Distribution"
    )

    st.plotly_chart(fig_credit, use_container_width=True)

with col8:

    fig_balance_dist = px.histogram(
        filtered_df,
        x="Balance",
        nbins=30,
        title="Balance Distribution"
    )

    st.plotly_chart(fig_balance_dist, use_container_width=True)

# ---------------- ROW 5 ---------------- #

st.subheader("Tenure vs Churn")

tenure = (
    filtered_df.groupby("Tenure")["Exited"]
    .mean()
    .reset_index()
)

tenure["Exited"] *= 100

fig_tenure = px.line(
    tenure,
    x="Tenure",
    y="Exited",
    markers=True,
    title="Average Churn Rate by Tenure"
)

st.plotly_chart(fig_tenure, use_container_width=True)

# ---------------- DATASET PREVIEW ---------------- #

st.header("Filtered Dataset")

st.dataframe(filtered_df, use_container_width=True)

# ---------------- DOWNLOAD BUTTON ---------------- #

csv = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="📥 Download Filtered Data",
    data=csv,
    file_name="Filtered_Bank_Customers.csv",
    mime="text/csv"
)

# ---------------- FOOTER ---------------- #

st.markdown("---")

st.markdown(
    """
    **European Bank Customer Churn Dashboard**

    Developed using **Python, Streamlit, Pandas, and Plotly**

    Dataset: European Bank Customer Churn
    """
)