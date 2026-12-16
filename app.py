
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="City Energy Analysis",
    page_icon="⚡",
    layout="wide"
)

# ---------------- SAMPLE DATA GENERATION ----------------

@st.cache_data
def create_data():

    dates = pd.date_range("2025-01-01", "2025-12-31")

    areas = {
        "Madhapur": 1.15,
        "Gachibowli": 1.30,
        "Kukatpally": 1.05,
        "Secunderabad": 1.25,
        "Miyapur": 0.90,
        "Uppal": 0.95,
        "LB Nagar": 1.00,
        "Kondapur": 1.20
    }

    sectors = {
        "Residential": 1200,
        "Commercial": 950,
        "Industrial": 1800
    }

    rng = np.random.default_rng(42)
    rows = []

    for date in dates:

        seasonal = 1 + 0.12 * np.sin(
            2 * np.pi * (date.dayofyear - 100) / 365
        )

        weekend = 0.85 if date.dayofweek >= 5 else 1.0

        for area, factor in areas.items():

            for sector, base in sectors.items():

                usage = (
                    base * factor * seasonal * weekend
                    * rng.normal(1, 0.08)
                )

                rows.append([
                    date,
                    area,
                    sector,
                    max(usage, 0)
                ])

    return pd.DataFrame(
        rows,
        columns=[
            "Date",
            "Area",
            "Sector",
            "Consumption"
        ]
    )


df = create_data()

# ---------------- SIDEBAR ----------------

st.sidebar.title("⚡ Energy Controls")

st.sidebar.write("Customize your analysis below.")

all_areas = sorted(df["Area"].unique())

selected_areas = st.sidebar.multiselect(
    "Select City Areas",
    all_areas,
    default=all_areas
)

selected_sector = st.sidebar.selectbox(
    "Select Sector",
    ["All Sectors", "Residential",
     "Commercial", "Industrial"]
)

start_date = st.sidebar.date_input(
    "Start Date",
    value=df["Date"].min().date(),
    min_value=df["Date"].min().date(),
    max_value=df["Date"].max().date()
)

end_date = st.sidebar.date_input(
    "End Date",
    value=df["Date"].max().date(),
    min_value=df["Date"].min().date(),
    max_value=df["Date"].max().date()
)

rate = st.sidebar.number_input(
    "Electricity Rate (₹ per kWh)",
    min_value=0.0,
    value=8.0,
    step=0.5
)

emission_factor = st.sidebar.number_input(
    "CO2 Emission Factor (kg/kWh)",
    min_value=0.0,
    value=0.70,
    step=0.05
)

# ---------------- FILTER DATA ----------------

st.title("⚡ City-Wide Energy Consumption Analysis")

st.write(
    "An interactive data visualization system "
    "for analysing electricity consumption "
    "across Hyderabad."
)

if start_date > end_date:
    st.error("Start date cannot be after end date.")
    st.stop()

if not selected_areas:
    st.warning("Please select at least one city area.")
    st.stop()

filtered = df[
    (df["Area"].isin(selected_areas)) &
    (df["Date"] >= pd.Timestamp(start_date)) &
    (df["Date"] <= pd.Timestamp(end_date))
].copy()

if selected_sector != "All Sectors":
    filtered = filtered[
        filtered["Sector"] == selected_sector
    ]

if filtered.empty:
    st.warning("No data available for these filters.")
    st.stop()

# ---------------- KEY STATISTICS ----------------

total = filtered["Consumption"].sum()

days = (end_date - start_date).days + 1

average = total / days

area_usage = filtered.groupby("Area")[
    "Consumption"
].sum()

highest_area = area_usage.idxmax()

estimated_bill = total * rate

carbon = total * emission_factor / 1000

st.subheader("📊 Energy Overview")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Total Consumption",
    f"{total/1000000:.2f} Million kWh"
)

c2.metric(
    "Daily Average",
    f"{average:,.0f} kWh"
)

c3.metric(
    "Highest Usage Area",
    highest_area
)

c4.metric(
    "Estimated Electricity Bill",
    f"₹{estimated_bill:,.0f}"
)

c5, c6 = st.columns(2)

c5.metric(
    "Estimated CO2 Emissions",
    f"{carbon:,.2f} tonnes"
)

c6.metric(
    "Areas Selected",
    len(selected_areas)
)

st.divider()

# ---------------- MONTHLY ANALYSIS ----------------

st.subheader("📅 Monthly Energy Consumption")

monthly = (
    filtered.groupby(filtered["Date"].dt.month)["Consumption"]
    .sum()
)

monthly.index = [
    pd.Timestamp(2025, int(m), 1).strftime("%b")
    for m in monthly.index
]

fig, ax = plt.subplots(figsize=(12, 4))

monthly.plot(
    kind="line",
    marker="o",
    linewidth=2,
    ax=ax
)

ax.set_xlabel("Month")
ax.set_ylabel("Consumption (kWh)")
ax.set_title("Monthly Electricity Consumption")
ax.grid(alpha=0.3)

st.pyplot(fig)
plt.close(fig)

# ---------------- AREA COMPARISON ----------------

st.subheader("🏙️ Area-wise Energy Comparison")

fig, ax = plt.subplots(figsize=(12, 5))

area_usage.sort_values().plot(
    kind="bar",
    ax=ax
)

ax.set_xlabel("City Areas")
ax.set_ylabel("Consumption (kWh)")
ax.set_title("Energy Consumption by Area")
ax.tick_params(axis="x", rotation=35)

st.pyplot(fig)
plt.close(fig)

# ---------------- SECTOR ANALYSIS ----------------

st.subheader("🏭 Sector-wise Consumption")

sector_usage = filtered.groupby("Sector")[
    "Consumption"
].sum()

col1, col2 = st.columns(2)

with col1:

    fig, ax = plt.subplots(figsize=(7, 5))

    sector_usage.plot(
        kind="pie",
        autopct="%1.1f%%",
        startangle=90,
        ax=ax
    )

    ax.set_ylabel("")
    ax.set_title("Consumption Distribution")

    st.pyplot(fig)
    plt.close(fig)

with col2:

    fig, ax = plt.subplots(figsize=(7, 5))

    sns.barplot(
        x=sector_usage.index,
        y=sector_usage.values,
        ax=ax
    )

    ax.set_xlabel("Sector")
    ax.set_ylabel("Consumption (kWh)")
    ax.set_title("Sector Comparison")

    st.pyplot(fig)
    plt.close(fig)

# ---------------- DAILY TREND ----------------

st.subheader("📈 Daily Energy Consumption")

daily = filtered.groupby("Date")[
    "Consumption"
].sum()

st.line_chart(daily)

# ---------------- WEEKDAY ANALYSIS ----------------

st.subheader("📆 Day-wise Consumption Pattern")

weekday = filtered.copy()

weekday["Day"] = weekday["Date"].dt.day_name()

weekday_usage = weekday.groupby("Day")[
    "Consumption"
].mean()

weekday_order = [
    "Monday", "Tuesday", "Wednesday",
    "Thursday", "Friday", "Saturday", "Sunday"
]

weekday_usage = weekday_usage.reindex(weekday_order)

fig, ax = plt.subplots(figsize=(11, 4))

weekday_usage.plot(
    kind="bar",
    ax=ax
)

ax.set_xlabel("Day")
ax.set_ylabel("Average Consumption (kWh)")
ax.set_title("Average Energy Usage by Weekday")
ax.tick_params(axis="x", rotation=30)

st.pyplot(fig)
plt.close(fig)

# ---------------- ENERGY RECOMMENDATIONS ----------------

st.subheader("💡 Energy Saving Recommendations")

top_sector = sector_usage.idxmax()

st.info(
    f"The {top_sector} sector has the highest "
    "consumption in the selected data. "
    "Consider energy-efficient equipment "
    "and regular energy audits."
)

st.success(
    "Recommendations: Use LED lighting, "
    "energy-efficient appliances, smart meters "
    "and reduce unnecessary electricity usage."
)

# ---------------- DATA TABLE ----------------

st.subheader("📋 Energy Consumption Records")

with st.expander("View Detailed Energy Data"):

    st.dataframe(
        filtered,
        use_container_width=True
    )

# ---------------- DOWNLOAD REPORT ----------------

st.subheader("📥 Download Energy Report")

csv = filtered.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download CSV Report",
    data=csv,
    file_name="city_energy_analysis.csv",
    mime="text/csv"
)

st.divider()

st.caption(
    "City-Wide Energy Consumption Analysis | "
    "DVP Project | Sample simulated data - 2025"
)
