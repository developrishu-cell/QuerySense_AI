"""QuerySense AI: Complaint Management Dashboard."""
import streamlit as st
import requests

API_URL = "http://127.0.0.1:5000"

st.set_page_config(page_title="QuerySense AI | Complaint Desk", page_icon="📨", layout="wide", initial_sidebar_state="expanded")

# Styling only. User-generated text is displayed with native Streamlit widgets.
st.markdown("""<style>
[data-testid="stAppViewContainer"] {background: #f6f8fc;}
[data-testid="stSidebar"] {background: #101e38;}
[data-testid="stSidebar"] * {color: #e9f0ff;}
.block-container {padding-top: 2rem; padding-bottom: 3rem;}
h1,h2,h3 {color:#142444;letter-spacing:-.025em;}
div[data-testid="stMetric"] {background:#fff; border:1px solid #e4eaf3; border-radius:15px; padding:16px 20px; box-shadow:0 2px 10px #1a366008;}
.hero {background:linear-gradient(110deg,#172b51,#26539c); padding:22px 28px; color:white; border-radius:18px; margin-bottom:18px;}
.hero p {opacity:.83;margin:7px 0 0;}
.hero h2 {color:white;margin:0;font-size:1.7rem;}
.pill {display:inline-block;background:#e8efff;color:#2454a8;padding:4px 12px;border-radius:24px;font-size:.83rem;font-weight:650;}
.card {background:white; border:1px solid #e4eaf3;border-radius:15px;padding:18px 20px;margin:10px 0;}
.small-label {color:#66748c;font-size:.81rem;font-weight:650;text-transform:uppercase;letter-spacing:.05em;}
</style>""", unsafe_allow_html=True)


if "selected_id" not in st.session_state:
    st.session_state.selected_id = None


def load_complaints():
    response=requests.get(f"{API_URL}/complaints", timeout=10)
    response.raise_for_status()
    return response.json()

def resolve_complaint(complaint_code):
    response=requests.patch(f"{API_URL}/complaints/{complaint_code}/resolve", timeout=10)
    response.raise_for_status()
    return True

def load_statistics():
    response=requests.get(f"{API_URL}/statistics", timeout=10)
    response.raise_for_status()
    return response.json()



def show_value(value):
    return str(value) if value is not None and str(value).strip() else "Not provided"

with st.sidebar:
    st.markdown("## 📨 QuerySense AI")
    st.caption("COMPLAINT MANAGEMENT")
    st.divider()
    st.markdown("**Workspace**")
    section = st.radio("Navigate", ["📥 Complaint inbox", "✅ Resolved complaints"], label_visibility="collapsed")
    st.divider()

st.markdown('<div class="hero"><h2>Complaint management dashboard</h2><p>Organize, review and resolve banking queries in one place.</p></div>', unsafe_allow_html=True)
try:
    all_complaints = load_complaints()
    stats=load_statistics()

except requests.exceptions.RequestException:
    st.error("Unable to connect to QuerySense AI backend.")
    st.stop()

available_ids = {item["id"] for item in all_complaints}

if all_complaints and st.session_state.selected_id not in available_ids:
    st.session_state.selected_id = all_complaints[0]["id"]

metric_cols = st.columns(3)
metric_cols[0].metric("All complaints", stats["total"])
metric_cols[1].metric("Awaiting resolution", stats["pending"])
metric_cols[2].metric("Resolved", stats["resolved"])
st.write("")

st.subheader("Resolved complaints" if section.startswith("✅") else "Complaint inbox")
search_col, category_col, status_col = st.columns([2.2, 1.2, 1.1])
with search_col:
    search = st.text_input("Search Complaints", placeholder="Type complaint id, category or message…",key="complaint_search", live=True)
with category_col:
    categories = sorted({r["category"] for r in all_complaints if r["category"] is not None})
    category_filter = st.selectbox("Category", ["All categories"] + categories)
with status_col:
    status_filter = st.selectbox("Status", ["All statuses", "Pending", "Resolved"], index=2 if section.startswith("✅") else 0)

visible = []
for r in all_complaints:
    searchable = " ".join(str(r.get(key) or "") for key in ("complaint_code", "name", "email", "category", "message")).lower()
    if search.lower().strip() not in searchable:
        continue
    if category_filter != "All categories" and r["category"] != category_filter:
        continue
    if status_filter != "All statuses" and r["status"] != status_filter:
        continue
    visible.append(r)

displayed_complaints = visible[:30]
list_col, detail_col = st.columns([1, 1.8], gap="large")
with list_col:
    st.markdown(f"**Complaints** · {len(visible)} found")
    if not visible:
        st.info("No complaints match these filters.")
    for item in displayed_complaints:
        selected = item["id"] == st.session_state.selected_id
        mark = "🔵" if selected else ("🟢" if item["status"] == "Resolved" else "🟠")
        title = f"{mark} {item['complaint_code']}"
        if st.button(title, key=f"select_{item['id']}", width="stretch", type="primary" if selected else "secondary"):
            st.session_state.selected_id = item["id"]
            st.rerun()
        st.caption(f"{item['category']} · {item['created_at']} · {item['status']}")
        st.divider()

with detail_col:
    item = next((r for r in visible if r["id"] == st.session_state.selected_id), None)
    if item is None:
        st.info("Select a complaint from the list to view its details.")
    else:
        st.caption("COMPLAINT DETAILS")
        st.subheader(item["complaint_code"])
        st.markdown(f"**Category:** {item['category']}  |  **Status:** {item['status']}")
        st.divider()
        a, b = st.columns(2)
        with a:
            st.caption("CUSTOMER NAME")
            st.write(show_value(item["name"]))
            st.caption("EMAIL")
            st.write(show_value(item["email"]))
            st.caption("PHONE")
            st.write(show_value(item["contact"]))
        with b:
            st.caption("DATE RECEIVED")
            st.write(show_value(item["created_at"]))
            st.caption("PREDICTED CATEGORY")
            st.write(item["category"])
            st.caption("COMPLAINT ID")
            st.write(item["id"])
        st.divider()
        st.markdown("**Customer message**")
        st.info(item["message"])
        if item["status"] == "Pending":

            if st.button(
                "✓ Mark as resolved",
                key=f"resolve_{item['id']}",
                type="primary"
            ):
                try:
                    resolve_complaint(item["complaint_code"])

                    st.session_state.selected_id = item["id"]

                    st.rerun()

                except requests.exceptions.RequestException as e:
                    st.error(f"Unable to resolve complaint: {e}")
        else:
            st.success("Resolved")
            st.caption(f"Resolved at: {show_value(item['resolved_at'])}")

st.divider()
st.caption("QuerySense AI | AI-Powered Complaint Management System")


