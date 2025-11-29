import streamlit as st
import pandas as pd
import requests

API = "http://127.0.0.1:8000"

st.set_page_config(page_title="LogSight Dashboard", layout="wide")

st.title("📊 LogSight - CloudWatch Log Analytics Dashboard")

# -------------------------------------------------------
# Fetch Data Functions
# -------------------------------------------------------
def color_level(val):
    """Return CSS color styles for log level."""
    if val == "ERROR":
        color = "red"
    elif val == "WARNING":
        color = "orange"
    elif val == "CRITICAL":
        color = "darkred"
    elif val == "INFO":
        color = "blue"
    elif val == "DEBUG":
        color = "green"
    else:
        color = "black"
    return f"color: {color}; font-weight: bold;"


@st.cache_data
def get_logs():
    res = requests.get(f"{API}/logs?limit=5000")
    return pd.DataFrame(res.json())

@st.cache_data
def get_summary():
    return requests.get(f"{API}/stats/summary").json()

@st.cache_data
def get_errors_by_service():
    data = requests.get(f"{API}/stats/errors-by-service").json()
    return pd.DataFrame(list(data.items()), columns=["service", "errors"])

@st.cache_data
def get_errors_over_time():
    data = requests.get(f"{API}/stats/errors-over-time").json()
    df = pd.DataFrame(data)
    if not df.empty:
        df["hour"] = pd.to_datetime(df["hour"])
    return df

@st.cache_data
def get_response_time_stats():
    res = requests.get(f"{API}/stats/response-time")
    if res.status_code != 200:
        return None
    try:
        return res.json()
    except:
        return None


@st.cache_data
def get_top_error_messages():
    data = requests.get(f"{API}/stats/top-errors").json()
    df = pd.DataFrame(list(data.items()), columns=["message", "count"])
    return df


# -------------------------------------------------------
# Logs Explorer Section
# -------------------------------------------------------
st.subheader("📄 Logs Explorer")

# 1️⃣ Load all logs
df = get_logs()
# 2️⃣ Keyword Search
query = st.text_input("Search log messages")
if query:
    res = requests.get(f"{API}/logs/search", params={"query": query})
    if res.status_code == 200:
        df = pd.DataFrame(res.json())

# 3️⃣ Date Filter
start_date = st.date_input("Start Date", value=None)
end_date = st.date_input("End Date", value=None)

if start_date and end_date:
    res = requests.get(
        f"{API}/logs/filter",
        params={"start": str(start_date), "end": str(end_date)}
    )
    if res.status_code == 200:
        df = pd.DataFrame(res.json())
# 🚨 SAFETY CHECK (prevents KeyError)
if df.empty or "service" not in df.columns or "level" not in df.columns:
    st.warning("No logs found or required fields missing.")
    st.dataframe(df)
    st.stop()

# 4️⃣ Local Filters
services = ["All"] + sorted(df["service"].unique().tolist())
levels = df["level"].unique().tolist()

selected_service = st.selectbox("Filter by Service", services)
selected_levels = st.multiselect("Filter by Level", levels, default=levels)

filtered_df = df.copy()

if selected_service != "All":
    filtered_df = filtered_df[filtered_df["service"] == selected_service]

filtered_df = filtered_df[filtered_df["level"].isin(selected_levels)]

st.write(f"Showing {len(filtered_df)} logs")
styled_df = filtered_df.style.applymap(color_level, subset=["level"])
st.dataframe(styled_df, use_container_width=True, height=300)



# -------------------------------------------------------
# Summary Metrics
# -------------------------------------------------------
st.subheader("📌 Summary Metrics")

summary = get_summary()

col1, col2 = st.columns(2)
col1.metric("Total Logs", summary["total_logs"])
col2.metric("Total Errors", summary["total_errors"])


# -------------------------------------------------------
# Charts Section
# -------------------------------------------------------
st.subheader("📈 Visual Analytics")

tab1, tab2, tab3, tab4 = st.tabs([
    "Errors Over Time",
    "Errors by Service",
    "Response Times",
    "Top Error Messages"
])

# 1️⃣ Errors Over Time
with tab1:
    df_time = get_errors_over_time()
    if not df_time.empty:
        st.line_chart(df_time, x="hour", y="errors")
    else:
        st.info("No error data available.")

# 2️⃣ Errors by Service
with tab2:
    df_service = get_errors_by_service()
    if not df_service.empty:
        st.bar_chart(df_service, x="service", y="errors")
    else:
        st.info("No service error data available.")

# 3️⃣ Response Time Stats
with tab3:
    stats = get_response_time_stats()
    st.json(stats)

# 4️⃣ Top Error Messages
with tab4:
    df_top = get_top_error_messages()
    if not df_top.empty:
        st.bar_chart(df_top, x="message", y="count")
    else:
        st.info("No top error info available.")
