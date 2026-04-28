import streamlit as st
import requests
import pandas as pd

API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="Dynamic IPL Playoff Re-Optimizer", layout="wide")

st.title("🏆 Dynamic IPL Playoff Re-Optimizer")
st.markdown("Calculate the required match outcomes for a team to reach a target rank.")

@st.cache_data(ttl=60)
def fetch_standings():
    try:
        response = requests.get(f"{API_URL}/standings")
        if response.status_code == 200:
            return response.json()["teams"]
    except:
        return []
    return []

@st.cache_data(ttl=60)
def fetch_fixtures():
    try:
        response = requests.get(f"{API_URL}/fixtures")
        if response.status_code == 200:
            return response.json()["matches"]
    except:
        return []
    return []

# Layout
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("Current Standings")
    standings = fetch_standings()
    if standings:
        df_standings = pd.DataFrame(standings)
        # Reorder columns
        df_standings = df_standings[['team_id', 'played', 'wins', 'losses', 'points', 'nrr']]
        df_standings.index += 1 # 1-based index
        st.dataframe(df_standings, use_container_width=True)
    else:
        st.error("Failed to load standings. Is the API running?")

with col2:
    st.subheader("Scenario Optimization")
    
    if standings:
        team_options = [t["team_id"] for t in standings]
        target_team = st.selectbox("Select Target Team", options=team_options)
        target_rank = st.number_input("Target Rank (e.g., 4 for Top 4)", min_value=1, max_value=len(team_options), value=4)
        
        if st.button("🚀 Generate Scenarios", type="primary"):
            with st.spinner("Running Constraint Solver..."):
                try:
                    payload = {"target_team": target_team, "target_rank": target_rank}
                    response = requests.post(f"{API_URL}/scenarios/solve", json=payload)
                    
                    if response.status_code == 200:
                        data = response.json()
                        if data["is_possible"]:
                            st.success(data["message"])
                            scenario = data["scenarios"][0]
                            st.write(f"**Required Outcomes (Scenario ID: {scenario['scenario_id']}):**")
                            
                            # Format required outcomes
                            outcomes = scenario["required_outcomes"]
                            df_outcomes = pd.DataFrame(outcomes)
                            st.table(df_outcomes)
                        else:
                            st.error(data["message"])
                    else:
                        st.error(f"API Error: {response.text}")
                except Exception as e:
                    st.error(f"Failed to connect to API: {e}")

st.divider()
st.subheader("Remaining Fixtures Constraint Space")
fixtures = fetch_fixtures()
if fixtures:
    df_fixtures = pd.DataFrame(fixtures)
    st.dataframe(df_fixtures[['match_id', 'team_a', 'team_b', 'date_time', 'locked']], use_container_width=True)
