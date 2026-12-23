"""Streamlit UI for the multi-agent flight finder (run: streamlit run app.py)."""

import os

import streamlit as st

st.set_page_config(page_title="FlightFinder Pro", page_icon="✈️", layout="wide")

# ---------- Sidebar: Browserbase configuration ----------
with st.sidebar:
    st.header("Browserbase Configuration")
    st.markdown("[Get your API key](https://www.browserbase.com/)")
    api_key = st.text_input(
        "Enter your Browserbase API Key",
        type="password",
        value=os.environ.get("BROWSERBASE_API_KEY", ""),
    )
    if api_key:
        os.environ["BROWSERBASE_API_KEY"] = api_key
        st.success("API key stored successfully!")

# ---------- Main page ----------
st.title("✈️ FlightFinder Pro")
st.write("Powered by Browserbase and CrewAI")
st.divider()

st.subheader("Search for Flights")
col1, col2 = st.columns(2)
with col1:
    origin = st.text_input("Origin City", placeholder="New York")
with col2:
    destination = st.text_input("Destination City", placeholder="San Francisco")
date = st.date_input("Departure Date")

if st.button("Search Flights", type="primary"):
    if not os.environ.get("BROWSERBASE_API_KEY"):
        st.error("Please enter your Browserbase API key in the sidebar.")
    elif not origin or not destination:
        st.error("Please enter both an origin and a destination city.")
    else:
        # Imported here so the page loads even before Ollama/keys are ready
        from flight_crew import find_flights

        request = f"flights from {origin} to {destination} on {date.strftime('%B %d, %Y')}"
        with st.spinner("Agents are searching Kayak... this can take a few minutes."):
            try:
                result = find_flights(request)
            except Exception as e:  # noqa: BLE001
                st.error(f"Search failed: {e}")
            else:
                st.success("Search completed!")
                st.subheader("Flight Results")
                st.markdown(str(result))
