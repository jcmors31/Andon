import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import time
import json


st.set_page_config(
    page_title="BPO Andon System",
    page_icon="🚨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .agent-card {
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        transition: transform 0.2s;
    }
    .agent-card:hover {
        transform: translateY(-5px);
    }
    .status-red {
        background: linear-gradient(135deg, #ff6b6b 0%, #ee5a6f 100%);
        color: white;
        animation: pulse 2s infinite;
    }
    .status-amber {
        background: linear-gradient(135deg, #feca57 0%, #ff9ff3 100%);
        color: #333;
    }
    .status-green {
        background: linear-gradient(135deg, #48c774 0%, #3bb371 100%);
        color: white;
    }
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.7; }
    }
    .alert-banner {
        background: #ff6b6b;
        color: white;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
        font-weight: bold;
        animation: pulse 1.5s infinite;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'agents' not in st.session_state:
    st.session_state.agents = [
        {'id': 'A001', 'name': 'John Doe', 'contact_rate': 0, 'hourly_goal': 25, 'status': 'green', 'alert_active': False, 'last_update': datetime.now()},
        {'id': 'A002', 'name': 'Jane Smith', 'contact_rate': 0, 'hourly_goal': 25, 'status': 'green', 'alert_active': False, 'last_update': datetime.now()},
        {'id': 'A003', 'name': 'Mike Johnson', 'contact_rate': 0, 'hourly_goal': 25, 'status': 'green', 'alert_active': False, 'last_update': datetime.now()},
        {'id': 'A004', 'name': 'Sarah Williams', 'contact_rate': 0, 'hourly_goal': 25, 'status': 'green', 'alert_active': False, 'last_update': datetime.now()},
        {'id': 'A005', 'name': 'David Brown', 'contact_rate': 0, 'hourly_goal': 25, 'status': 'green', 'alert_active': False, 'last_update': datetime.now()},
        {'id': 'A006', 'name': 'Emily Davis', 'contact_rate': 0, 'hourly_goal': 25, 'status': 'green', 'alert_active': False, 'last_update': datetime.now()},
    ]

if 'alert_log' not in st.session_state:
    st.session_state.alert_log = []

if 'resolved_alerts' not in st.session_state:
    st.session_state.resolved_alerts = []

# Thresholds (percentage of hourly goal)
RED_THRESHOLD = 0.60  # Below 60% = Red
AMBER_THRESHOLD = 0.80  # 60-80% = Amber, Above 80% = Green

def calculate_status(contact_rate, hourly_goal):
    """Calculate agent status based on contact rate"""
    if hourly_goal == 0:
        return 'green'
    
    percentage = contact_rate / hourly_goal
    
    if percentage < RED_THRESHOLD:
        return 'red'
    elif percentage < AMBER_THRESHOLD:
        return 'amber'
    else:
        return 'green'

def check_and_create_alerts():
    """Check agent status and create alerts"""
    for agent in st.session_state.agents:
        old_status = agent['status']
        new_status = calculate_status(agent['contact_rate'], agent['hourly_goal'])
        agent['status'] = new_status
        
        # Create alert if status changed to red or amber and not already alerted
        if new_status in ['red', 'amber'] and not agent['alert_active']:
            agent['alert_active'] = True
            st.session_state.alert_log.append({
                'agent_id': agent['id'],
                'agent_name': agent['name'],
                'status': new_status,
                'contact_rate': agent['contact_rate'],
                'hourly_goal': agent['hourly_goal'],
                'timestamp': datetime.now(),
                'resolved': False
            })

def resolve_alert(agent_id, team_leader_name, action_taken):
    """Resolve an alert with team leader credentials"""
    # Find the agent
    agent = next((a for a in st.session_state.agents if a['id'] == agent_id), None)
    if agent:
        agent['alert_active'] = False
        
        # Update alert log
        for alert in reversed(st.session_state.alert_log):
            if alert['agent_id'] == agent_id and not alert['resolved']:
                alert['resolved'] = True
                alert['resolved_by'] = team_leader_name
                alert['action_taken'] = action_taken
                alert['resolved_at'] = datetime.now()
                st.session_state.resolved_alerts.append(alert)
                break

# Header
st.markdown('<h1 class="main-header">🚨 BPO Andon System - Real-Time Monitoring</h1>', unsafe_allow_html=True)

# Sidebar for controls
with st.sidebar:
    st.header("⚙️ System Controls")
    
    st.subheader("📊 Update Agent Data")
    selected_agent_id = st.selectbox("Select Agent", [a['id'] + ' - ' + a['name'] for a in st.session_state.agents])
    agent_id = selected_agent_id.split(' - ')[0]
    
    new_contact_rate = st.number_input("Contact Rate (Hourly)", min_value=0, max_value=100, value=0)
    
    if st.button("Update Contact Rate", type="primary"):
        for agent in st.session_state.agents:
            if agent['id'] == agent_id:
                agent['contact_rate'] = new_contact_rate
                agent['last_update'] = datetime.now()
                check_and_create_alerts()
                st.success(f"Updated {agent['name']}")
                st.rerun()
    
    st.divider()
    
    # Simulate random data for demo
    st.subheader("🎲 Demo Mode")
    if st.button("Simulate Random Data"):
        for agent in st.session_state.agents:
            agent['contact_rate'] = np.random.randint(10, 30)
            agent['last_update'] = datetime.now()
        check_and_create_alerts()
        st.rerun()
    
    if st.button("Reset All Data"):
        for agent in st.session_state.agents:
            agent['contact_rate'] = 0
            agent['status'] = 'green'
            agent['alert_active'] = False
        st.session_state.alert_log = []
        st.session_state.resolved_alerts = []
        st.rerun()

# Main dashboard
col1, col2, col3, col4 = st.columns(4)

with col1:
    total_agents = len(st.session_state.agents)
    st.metric("👥 Total Agents", total_agents)

with col2:
    red_count = sum(1 for a in st.session_state.agents if a['status'] == 'red')
    st.metric("🔴 Critical", red_count)

with col3:
    amber_count = sum(1 for a in st.session_state.agents if a['status'] == 'amber')
    st.metric("🟡 Warning", amber_count)

with col4:
    green_count = sum(1 for a in st.session_state.agents if a['status'] == 'green')
    st.metric("🟢 On Track", green_count)

st.divider()

# Active Alerts Section
active_alerts = [a for a in st.session_state.alert_log if not a['resolved']]

if active_alerts:
    st.markdown('<div class="alert-banner">⚠️ ACTIVE ALERTS - Immediate Action Required</div>', unsafe_allow_html=True)
    
    for alert in active_alerts:
        with st.expander(f"🚨 {alert['agent_name']} ({alert['agent_id']}) - {alert['status'].upper()}", expanded=True):
            col1, col2, col3 = st.columns([2, 2, 3])
            
            with col1:
                st.write(f"**Status:** {alert['status'].upper()}")
                st.write(f"**Contact Rate:** {alert['contact_rate']}/{alert['hourly_goal']}")
                percentage = (alert['contact_rate'] / alert['hourly_goal'] * 100) if alert['hourly_goal'] > 0 else 0
                st.write(f"**Performance:** {percentage:.1f}%")
            
            with col2:
                st.write(f"**Alert Time:** {alert['timestamp'].strftime('%H:%M:%S')}")
                duration = datetime.now() - alert['timestamp']
                st.write(f"**Duration:** {duration.seconds // 60} min {duration.seconds % 60} sec")
            
            with col3:
                st.subheader("Resolve Alert")
                with st.form(f"resolve_form_{alert['agent_id']}_{alert['timestamp']}"):
                    team_leader = st.text_input("Team Leader Name", key=f"tl_{alert['agent_id']}")
                    action = st.text_area("Action Taken", key=f"action_{alert['agent_id']}", 
                                         placeholder="Describe the action taken to resolve this issue...")
                    
                    if st.form_submit_button("✅ Resolve Alert", type="primary"):
                        if team_leader and action:
                            resolve_alert(alert['agent_id'], team_leader, action)
                            st.success("Alert resolved successfully!")
                            time.sleep(1)
                            st.rerun()
                        else:
                            st.error("Please fill in all fields")

st.divider()

# Agent Dashboard
st.header("👥 Agent Performance Dashboard")

# Create grid layout for agents
cols_per_row = 3
for i in range(0, len(st.session_state.agents), cols_per_row):
    cols = st.columns(cols_per_row)
    for j in range(cols_per_row):
        if i + j < len(st.session_state.agents):
            agent = st.session_state.agents[i + j]
            
            with cols[j]:
                status_class = f"status-{agent['status']}"
                percentage = (agent['contact_rate'] / agent['hourly_goal'] * 100) if agent['hourly_goal'] > 0 else 0
                
                status_emoji = {'red': '🔴', 'amber': '🟡', 'green': '🟢'}[agent['status']]
                
                st.markdown(f"""
                <div class="agent-card {status_class}">
                    <h3>{status_emoji} {agent['name']}</h3>
                    <p style="font-size: 0.9em; opacity: 0.8;">ID: {agent['id']}</p>
                    <h2 style="margin: 1rem 0;">{agent['contact_rate']}/{agent['hourly_goal']}</h2>
                    <div style="background: rgba(255,255,255,0.2); border-radius: 10px; padding: 0.5rem;">
                        <div style="background: white; height: 8px; border-radius: 5px; width: {min(percentage, 100)}%;"></div>
                    </div>
                    <p style="margin-top: 0.5rem; font-size: 1.2em; font-weight: bold;">{percentage:.1f}%</p>
                    <p style="font-size: 0.8em;">Status: {agent['status'].upper()}</p>
                </div>
                """, unsafe_allow_html=True)

st.divider()

# Alert History
st.header("📋 Alert History")

tab1, tab2 = st.tabs(["Active Alerts", "Resolved Alerts"])

with tab1:
    if active_alerts:
        df_active = pd.DataFrame([
            {
                'Agent ID': a['agent_id'],
                'Agent Name': a['agent_name'],
                'Status': a['status'].upper(),
                'Contact Rate': f"{a['contact_rate']}/{a['hourly_goal']}",
                'Alert Time': a['timestamp'].strftime('%Y-%m-%d %H:%M:%S'),
            }
            for a in active_alerts
        ])
        st.dataframe(df_active, use_container_width=True)
    else:
        st.info("No active alerts. All agents are performing well! 🎉")

with tab2:
    if st.session_state.resolved_alerts:
        df_resolved = pd.DataFrame([
            {
                'Agent ID': a['agent_id'],
                'Agent Name': a['agent_name'],
                'Status': a['status'].upper(),
                'Contact Rate': f"{a['contact_rate']}/{a['hourly_goal']}",
                'Resolved By': a.get('resolved_by', 'N/A'),
                'Action Taken': a.get('action_taken', 'N/A'),
                'Alert Time': a['timestamp'].strftime('%Y-%m-%d %H:%M:%S'),
                'Resolved At': a.get('resolved_at', datetime.now()).strftime('%Y-%m-%d %H:%M:%S'),
            }
            for a in st.session_state.resolved_alerts
        ])
        st.dataframe(df_resolved, use_container_width=True)
    else:
        st.info("No resolved alerts yet.")

# Auto-refresh
st.markdown("---")
st.caption("💡 Use the sidebar to update agent data or simulate random data for testing")
st.caption(f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

# Auto-refresh every 30 seconds (optional - uncomment to enable)
# time.sleep(30)
# st.rerun()