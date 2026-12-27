
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(
    page_title="EnerVision | Smart Energy",
    page_icon="⚡",
    layout="wide"
)

# ---------- DESIGN ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #F4F7FA;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1450px;
}

[data-testid="stSidebar"] {
    background: #142638;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF;
}

.hero {
    background: linear-gradient(120deg,#142638,#24465A);
    padding: 30px;
    border-radius: 16px;
    color: white;
    margin-bottom: 25px;
}

.hero h1 {
    font-size: 34px;
    font-weight: 800;
    margin: 0;
}

.hero p {
    color: #C5D5DF;
    margin-bottom: 0;
}

.metric-card {
    background: white;
    border: 1px solid #E5EBF0;
    padding: 20px;
    border-radius: 14px;
    min-height: 125px;
}

.metric-label {
    color: #718096;
    font-size: 13px;
    font-weight: 600;
}

.metric-value {
    color: #142638;
    font-size: 27px;
    font-weight: 800;
    margin-top: 12px;
}

.metric-unit {
    color: #718096;
    font-size: 12px;
}

.section-title {
    color: #142638;
    font-size: 19px;
    font-weight: 700;
    margin-top: 15px;
}

[data-testid="stMetric"] {
    background: white;
    padding: 17px;
    border-radius: 13px;
    border: 1px solid #E5EBF0;
}

.stButton button {
    border-radius: 8px;
}
</style>
""", unsafe_allow_html=True)

# ---------- SIDEBAR ----------
st.sidebar.markdown("# ⚡ EnerVision")
st.sidebar.caption("SMART ENERGY MANAGEMENT")
st.sidebar.divider()

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Overview",
        "Energy Monitoring",
        "Household Energy"
    ],
)

st.sidebar.divider()
st.sidebar.caption("IISF 2026 | Smart Energy Challenge")

# ---------- SAMPLE DATA ----------
rng = np.random.default_rng(42)

dates = pd.date_range(
    end=pd.Timestamp.today().normalize(),
    periods=7
)

buildings = ["Classrooms", "Laboratory", "Library"]

records = []

for date in dates:
    for building in buildings:
        for hour in range(24):

            if 8 <= hour <= 17:
                base = {
                    "Classrooms": 7,
                    "Laboratory": 10,
                    "Library": 5
                }[building]
            else:
                base = 1

            usage = max(0.1, base + rng.normal(0, 1))

            records.append({
                "date": date,
                "hour": hour,
                "building": building,
                "energy_kwh": round(usage, 2)
            })

df = pd.DataFrame(records)

# ---------- FILE UPLOAD ----------
uploaded = st.sidebar.file_uploader(
    "Upload energy CSV",
    type="csv"
)

if uploaded is not None:
    try:
        new_df = pd.read_csv(uploaded)

        required = [
            "date", "hour", "building", "energy_kwh"
        ]

        if not set(required).issubset(new_df.columns):
            st.error(
                "CSV must contain date, hour, building and energy_kwh."
            )
            st.stop()

        new_df["date"] = pd.to_datetime(
            new_df["date"], errors="coerce"
        )
        new_df["hour"] = pd.to_numeric(
            new_df["hour"], errors="coerce"
        )
        new_df["energy_kwh"] = pd.to_numeric(
            new_df["energy_kwh"], errors="coerce"
        )

        new_df = new_df.dropna(subset=required)

        if new_df.empty or (new_df["energy_kwh"] < 0).any():
            st.error("No valid non-negative energy readings found.")
            st.stop()

        df = new_df
        st.sidebar.success("Dataset uploaded successfully.")

    except Exception as error:
        st.error(f"Unable to read CSV: {error}")
        st.stop()

# ---------- HEADER ----------
st.markdown("""
<div class="hero">
    <h1>Energy Overview ⚡</h1>
    <p>Monitor consumption. Understand energy usage.
    Make smarter energy decisions.</p>
</div>
""", unsafe_allow_html=True)

if uploaded is None:
    st.info("Demo mode: displaying simulated electricity readings.")

# ---------- CALCULATIONS ----------
total = df["energy_kwh"].sum()
daily = df.groupby("date")["energy_kwh"].sum()
average = daily.mean()

peak_day = daily.idxmax()
peak_building = (
    df.groupby("building")["energy_kwh"].sum().idxmax()
)

# ---------- METRIC CARDS ----------
c1, c2, c3, c4 = st.columns(4)

metrics = [
    ("TOTAL ENERGY", f"{total:,.1f}", "kWh"),
    ("DAILY AVERAGE", f"{average:,.1f}", "kWh / day"),
    ("BUILDINGS", str(df["building"].nunique()), "Monitored"),
    ("HIGHEST USAGE", peak_day.strftime("%d %b"), "Peak day")
]

for col, (label, value, unit) in zip(
    [c1, c2, c3, c4], metrics
):
    with col:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-unit">{unit}</div>
        </div>
        """, unsafe_allow_html=True)

st.write("")

# ---------- CHARTS ----------
if page == "Overview":

    col_left, col_right = st.columns([1.7, 1])

    with col_left:
        st.markdown(
            '<div class="section-title">Daily Consumption Trend</div>',
            unsafe_allow_html=True
        )

        daily_chart = daily.rename_axis(
            "Date"
        ).reset_index(name="Energy (kWh)")

        fig = px.line(
            daily_chart,
            x="Date",
            y="Energy (kWh)",
            markers=True,
            template="plotly_white"
        )

        fig.update_traces(
            line_color="#189B71",
            line_width=3
        )

        fig.update_layout(
            height=330,
            margin=dict(l=10, r=10, t=20, b=10),
            font=dict(color="#526273"),
            paper_bgcolor="white",
            plot_bgcolor="white"
        )

        st.plotly_chart(fig, use_container_width=True)

    with col_right:
        st.markdown(
            '<div class="section-title">Building Comparison</div>',
            unsafe_allow_html=True
        )

        building_data = (
            df.groupby("building", as_index=False)
            ["energy_kwh"].sum()
            .sort_values("energy_kwh", ascending=True)
        )

        fig2 = px.bar(
            building_data,
            x="energy_kwh",
            y="building",
            orientation="h",
            template="plotly_white"
        )

        fig2.update_traces(marker_color="#2B8C75")

        fig2.update_layout(
            height=330,
            margin=dict(l=10, r=10, t=20, b=10),
            showlegend=False,
            paper_bgcolor="white",
            plot_bgcolor="white"
        )

        st.plotly_chart(fig2, use_container_width=True)

    st.markdown(
        '<div class="section-title">Hourly Energy Usage</div>',
        unsafe_allow_html=True
    )

    hourly = (
        df.groupby("hour", as_index=False)
        ["energy_kwh"].mean()
    )

    fig3 = px.area(
        hourly,
        x="hour",
        y="energy_kwh",
        template="plotly_white"
    )

    fig3.update_traces(
        line_color="#3478B9",
        fillcolor="rgba(52,120,185,0.12)"
    )

    fig3.update_layout(
        height=300,
        margin=dict(l=10, r=10, t=20, b=10),
        paper_bgcolor="white",
        plot_bgcolor="white",
        xaxis_title="Hour of day",
        yaxis_title="Average kWh"
    )

    st.plotly_chart(fig3, use_container_width=True)

elif page == "Energy Monitoring":
    
    st.markdown(
        '<div class="section-title">Energy Monitoring Records</div>',
        unsafe_allow_html=True
    )
    st.dataframe(
        df.sort_values(["date", "hour"], ascending=False),
        use_container_width=True,
        hide_index=True
    )
    
# ---------- HOUSEHOLD ENERGY DASHBOARD ----------
else:
    st.markdown("""
    <div class="hero">
        <h1>Household Energy ⚡</h1>
        <p>Monitor appliances and understand household electricity consumption.</p>
    </div>
    """, unsafe_allow_html=True)

    st.info("Demo mode: household readings are simulated.")

    # Generate seven days of household energy readings
    household_rng = np.random.default_rng(21)

    household_dates = pd.date_range(
        end=pd.Timestamp.today().normalize(),
        periods=7
    )

    appliances = [
        "AC",
        "Refrigerator",
        "Geyser",
        "Lights and Fans",
        "Standby Devices"
    ]

    household_records = []

    for date in household_dates:
        for hour in range(24):
            for appliance in appliances:

                # Simulated hourly electricity consumption
                if appliance == "AC":
                    base = 1.2 if 12 <= hour <= 22 else 0.05

                elif appliance == "Refrigerator":
                    base = 0.15

                elif appliance == "Geyser":
                    base = 1.5 if hour in [6, 7, 8, 19, 20, 21] else 0.02

                elif appliance == "Lights and Fans":
                    base = 0.4 if 6 <= hour <= 23 else 0.08

                else:
                    base = 0.08

                usage = max(
                    0,
                    base + household_rng.normal(0, base * 0.12)
                )

                household_records.append({
                    "date": date,
                    "hour": hour,
                    "appliance": appliance,
                    "energy_kwh": round(usage, 3)
                })

    household_df = pd.DataFrame(household_records)

    # Household consumption calculations
    household_total = household_df["energy_kwh"].sum()

    household_daily = (
        household_df.groupby("date")["energy_kwh"].sum()
    )

    household_average = household_daily.mean()

    appliance_totals = (
        household_df.groupby("appliance")["energy_kwh"]
        .sum()
        .sort_values(ascending=False)
    )

    highest_appliance = appliance_totals.idxmax()

    # KPI cards
    h1, h2, h3, h4 = st.columns(4)

    h1.metric("TOTAL CONSUMPTION", f"{household_total:.1f} kWh")
    h2.metric("DAILY AVERAGE", f"{household_average:.1f} kWh")
    h3.metric("APPLIANCES", len(appliances))
    h4.metric("HIGHEST CONSUMER", highest_appliance)

    st.write("")

    # Appliance-wise consumption chart
    left, right = st.columns(2)

    with left:
        st.markdown(
            '<div class="section-title">Appliance-wise Consumption</div>',
            unsafe_allow_html=True
        )

        appliance_chart = (
            appliance_totals.rename_axis("Appliance")
            .reset_index(name="Energy (kWh)")
        )

        fig_appliance = px.bar(
            appliance_chart,
            x="Appliance",
            y="Energy (kWh)",
            color="Appliance",
            template="plotly_white",
            title="Total usage by appliance"
        )

        fig_appliance.update_layout(height=350)

        st.plotly_chart(
            fig_appliance,
            use_container_width=True
        )

    # Hourly consumption chart
    with right:
        st.markdown(
            '<div class="section-title">Hourly Household Usage</div>',
            unsafe_allow_html=True
        )

        household_hourly = (
            household_df.groupby("hour", as_index=False)
            ["energy_kwh"].sum()
        )

        fig_hourly = px.area(
            household_hourly,
            x="hour",
            y="energy_kwh",
            template="plotly_white",
            title="Total household usage by hour"
        )

        fig_hourly.update_layout(
            height=350,
            xaxis_title="Hour of day",
            yaxis_title="Energy (kWh)"
        )

        st.plotly_chart(
            fig_hourly,
            use_container_width=True
        )

    # Appliance consumption table
    st.markdown(
        '<div class="section-title">Appliance Consumption Details</div>',
        unsafe_allow_html=True
    )

    st.dataframe(
        appliance_chart.sort_values(
            "Energy (kWh)", ascending=False
        ),
        use_container_width=True,
        hide_index=True
    )
    

st.divider()

st.caption(
    "EnerVision | IISF 2026 | Simulated data unless actual readings are uploaded."
)
