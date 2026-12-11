import requests
import streamlit as st

API_BASE = "http://localhost:8000"

st.set_page_config(page_title="URL Shortener", page_icon="🔗", layout="centered")
st.title("🔗 Simple URL Shortener")

with st.form("shorten_form"):
    long_url = st.text_input("Enter a URL to shorten", placeholder="https://example.com/some/long/path")
    custom_code = st.text_input("Custom alias (optional)", placeholder="my-link")
    submitted = st.form_submit_button("Shorten")

if submitted:
    if not long_url.strip():
        st.error("Please enter a URL.")
    else:
        payload = {"url": long_url.strip()}
        if custom_code.strip():
            payload["custom_code"] = custom_code.strip()

        try:
            resp = requests.post(f"{API_BASE}/shorten", json=payload, timeout=5)
            if resp.status_code == 200:
                data = resp.json()
                short_url = f"{API_BASE}/{data['short_code']}"
                st.success(f"Short URL created: [{short_url}]({short_url})")
            else:
                detail = resp.json().get("detail", resp.text)
                st.error(f"Error: {detail}")
        except requests.RequestException as exc:
            st.error(f"Could not reach FastAPI backend at {API_BASE}: {exc}")

st.divider()
st.subheader("Saved URLs")

try:
    resp = requests.get(f"{API_BASE}/urls", timeout=5)
    if resp.status_code == 200:
        records = resp.json()
        if records:
            for item in reversed(records):
                item["short_url"] = f"{API_BASE}/{item['short_code']}"
            st.dataframe(
                records,
                column_order=["short_url", "original_url", "clicks", "created_at"],
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("No URLs shortened yet.")
    else:
        st.warning("Could not load URLs from backend.")
except requests.RequestException:
    st.info(f"Start the FastAPI server on {API_BASE} to view and create short URLs.")
