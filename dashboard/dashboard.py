
import json
from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="EventFlow AI | Dashboard",
    page_icon="🎉",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

# --------------------------------------------------
# DATA LOADING
# --------------------------------------------------

def load_json(filename, default=None):
    path = DATA_DIR / filename

    if not path.exists():
        return default if default is not None else []

    try:
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return default if default is not None else []


def as_list(data, possible_keys=()):
    if isinstance(data, list):
        return data

    if isinstance(data, dict):
        for key in possible_keys:
            if isinstance(data.get(key), list):
                return data[key]

    return []


event = load_json("event_data.json", {})
vendors_data = load_json("vendor_data.json", [])
vendors = as_list(vendors_data, ("vendors", "vendor_data"))

selections_data = load_json("vendor_selections.json", [])
selections = as_list(
    selections_data,
    ("selections", "selected_vendors", "vendors")
)

enquiries_data = load_json("enquiries.json", [])
enquiries = as_list(enquiries_data, ("enquiries",))

approvals_data = load_json("approvals.json", [])
approvals = as_list(approvals_data, ("approvals",))

# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>
    .stApp {
        background: #0b1020;
        color: #f1f5f9;
    }

    [data-testid="stSidebar"] {
        background: #111827;
        border-right: 1px solid #263247;
    }

    [data-testid="stSidebar"] h1 {
        color: #a78bfa;
    }

    .hero {
        background: linear-gradient(120deg, #1e1b4b, #172554, #164e63);
        padding: 30px;
        border-radius: 18px;
        border: 1px solid #334155;
        margin-bottom: 24px;
    }

    .hero h1 {
        color: white;
        font-size: 32px;
        margin-bottom: 8px;
    }

    .hero p {
        color: #cbd5e1;
        font-size: 15px;
    }

    .section-title {
        color: #c4b5fd;
        font-size: 21px;
        font-weight: 700;
        margin-top: 20px;
        margin-bottom: 12px;
    }

    div[data-testid="stMetric"] {
        background: #151e30;
        border: 1px solid #29364c;
        padding: 18px;
        border-radius: 14px;
    }

    div[data-testid="stMetricLabel"] {
        color: #94a3b8;
    }

    div[data-testid="stMetricValue"] {
        color: #f8fafc;
    }

    .info-card {
        background: #151e30;
        border: 1px solid #29364c;
        border-radius: 14px;
        padding: 20px;
        min-height: 115px;
    }

    .info-card h3 {
        color: #a78bfa;
        font-size: 15px;
    }

    .info-card p {
        color: #f8fafc;
        font-size: 20px;
        font-weight: 600;
    }

    .footer {
        text-align: center;
        color: #64748b;
        padding: 25px;
        font-size: 12px;
    }

    #MainMenu {
        visibility: hidden;
    }

    footer {
        visibility: hidden;
    }
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

with st.sidebar:
    st.title("🎉 EventFlow AI")
    st.caption("SMART EVENT MANAGEMENT")
    st.divider()

    page = st.radio(
        "MAIN MENU",
        [
            "Overview",
            "Event Details",
            "Vendors",
            "Enquiries",
            "Approvals",
            "Analytics"
        ],
        label_visibility="visible"
    )

    st.divider()

    st.markdown("### System Status")
    st.success("Dashboard Online")
    st.info("JSON Data Connected")
    st.caption("Read-only mode")

# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown("""
<div class="hero">
    <h1>🎉 EventFlow AI Dashboard</h1>
    <p>Your intelligent event planning and vendor coordination workspace.</p>
</div>
""", unsafe_allow_html=True)

st.caption("EVENT MANAGEMENT  /  " + page.upper())

# --------------------------------------------------
# OVERVIEW
# --------------------------------------------------

if page == "Overview":

    st.markdown('<div class="section-title">Event Overview</div>',
                unsafe_allow_html=True)

    customer = event.get("customer_name", "Not available")
    event_name = event.get("event_name", "Event not configured")
    event_type = event.get("event_type", "Not available")
    location = event.get("location", "Not available")
    event_date = event.get("event_date", "Not available")
    guests = event.get("guest_count", 0)
    budget = float(event.get("budget", 0) or 0)

    selected_count = len(selections)
    vendor_count = len(vendors)
    enquiry_count = len(enquiries)

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Vendors", vendor_count)
    col2.metric("Selected Vendors", selected_count)
    col3.metric("Total Enquiries", enquiry_count)
    col4.metric("Guest Count", guests)

    st.markdown('<div class="section-title">Your Event</div>',
                unsafe_allow_html=True)

    c1, c2 = st.columns(2)

    with c1:
        st.markdown(f"""
        <div class="info-card">
            <h3>🎊 EVENT NAME</h3>
            <p>{event_name}</p>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown(f"""
        <div class="info-card">
            <h3>👤 CUSTOMER</h3>
            <p>{customer}</p>
        </div>
        """, unsafe_allow_html=True)

    c3, c4, c5 = st.columns(3)

    with c3:
        st.markdown(f"""
        <div class="info-card">
            <h3>📍 LOCATION</h3>
            <p>{location}</p>
        </div>
        """, unsafe_allow_html=True)

    with c4:
        st.markdown(f"""
        <div class="info-card">
            <h3>📅 EVENT DATE</h3>
            <p>{event_date}</p>
        </div>
        """, unsafe_allow_html=True)

    with c5:
        st.markdown(f"""
        <div class="info-card">
            <h3>💰 PLANNED BUDGET</h3>
            <p>₹{budget:,.0f}</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div class="section-title">Event Summary</div>',
                unsafe_allow_html=True)

    st.write(f"**Event Type:** {event_type}")
    st.write(f"**Preferred Style:** {event.get('preferred_style', 'Not specified')}")

    services = event.get("required_services", [])
    st.write("**Required Services:** " + (
        ", ".join(map(str, services)) if services else "Not specified"
    ))

    if vendors:
        st.markdown('<div class="section-title">Vendor Categories</div>',
                    unsafe_allow_html=True)

        vendor_df = pd.DataFrame(vendors)

        if "service" in vendor_df.columns:
            category_data = (
                vendor_df["service"]
                .fillna("Other")
                .value_counts()
                .reset_index()
            )
            category_data.columns = ["Service", "Vendors"]

            fig = px.bar(
                category_data,
                x="Service",
                y="Vendors",
                color="Service",
                template="plotly_dark",
                title="Vendors by Service"
            )

            fig.update_layout(
                paper_bgcolor="#0b1020",
                plot_bgcolor="#151e30",
                showlegend=False
            )

            st.plotly_chart(fig, use_container_width=True)

# --------------------------------------------------
# EVENT DETAILS
# --------------------------------------------------

elif page == "Event Details":

    st.subheader("📋 Event Information")

    if event:
        st.json(event)
    else:
        st.warning("No event information found.")

# --------------------------------------------------
# VENDORS
# --------------------------------------------------

elif page == "Vendors":

    st.subheader("🤝 Vendor Management")

    if vendors:
        vendor_df = pd.DataFrame(vendors)

        display_columns = [
            col for col in [
                "vendor_id",
                "name",
                "service",
                "location",
                "price",
                "rating",
                "available",
                "demo_data"
            ]
            if col in vendor_df.columns
        ]

        st.dataframe(
            vendor_df[display_columns],
            use_container_width=True,
            hide_index=True
        )

        demo_count = sum(
            1 for vendor in vendors
            if vendor.get("demo_data") is True
        )

        st.info(
            f"{demo_count} of {len(vendors)} vendors are marked as demo data."
        )

    else:
        st.warning("No vendor records found.")

# --------------------------------------------------
# ENQUIRIES
# --------------------------------------------------

elif page == "Enquiries":

    st.subheader("📨 Vendor Enquiry Tracking")

    if enquiries:
        enquiry_df = pd.DataFrame(enquiries)

        if "status" in enquiry_df.columns:
            st.bar_chart(enquiry_df["status"].value_counts())

        st.dataframe(
            enquiry_df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No enquiries available yet.")

# --------------------------------------------------
# APPROVALS
# --------------------------------------------------

elif page == "Approvals":

    st.subheader("✅ Customer Approvals")

    if approvals:
        approval_df = pd.DataFrame(approvals)

        st.dataframe(
            approval_df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No approval records found.")

# --------------------------------------------------
# ANALYTICS
# --------------------------------------------------

elif page == "Analytics":

    st.subheader("📊 Event Analytics")

    col1, col2, col3 = st.columns(3)

    col1.metric("Vendors", len(vendors))
    col2.metric("Selections", len(selections))
    col3.metric("Enquiries", len(enquiries))

    budget = float(event.get("budget", 0) or 0)

    st.markdown("### Budget Information")
    st.metric("Total Planned Budget", f"₹{budget:,.0f}")

    if vendors:
        vendor_df = pd.DataFrame(vendors)

        if "service" in vendor_df.columns:
            counts = vendor_df["service"].fillna("Other").value_counts()

            fig = px.pie(
                values=counts.values,
                names=counts.index,
                title="Vendor Service Distribution",
                template="plotly_dark",
                hole=0.45
            )

            fig.update_layout(
                paper_bgcolor="#0b1020",
                plot_bgcolor="#151e30"
            )

            st.plotly_chart(fig, use_container_width=True)

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown("""
<div class="footer">
    EVENTFLOW AI · INTELLIGENT EVENT MANAGEMENT<br>
    Dashboard Prototype · Read-only Data View
</div>
""", unsafe_allow_html=True)
