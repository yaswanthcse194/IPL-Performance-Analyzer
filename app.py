import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# === STYLE: Premium Dark Theme ===
plt.style.use('dark_background')
st.markdown("""
<style>
    .stApp { background-color: #0e1117; }
    h1, h2, h3 { 
        font-family: 'Segoe UI', sans-serif; 
        font-weight: 600; 
        color: #f0f2f6; 
    }
    .stMetric { 
        background-color: #1a1d24; 
        padding: 16px; 
        border-radius: 12px; 
        box-shadow: 0 2px 6px rgba(0,0,0,0.3);
    }
    div[data-testid="stDataFrame"] { 
        border-radius: 10px; 
        overflow: hidden; 
        border: 1px solid #262730; 
    }
    .caption { 
        color: #888; 
        font-size: 0.9em; 
        margin-top: 20px; 
    }
    /* Center align table headers */
    div[data-testid="stDataFrame"] table thead tr th {
        text-align: center !important;
    }
    /* Make tabs fully occupied in the bar */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0;
        width: 100%;
        display: flex;
    }
    .stTabs [data-baseweb="tab"] {
        flex: 1 1 0;
        text-align: center;
        min-width: 0;
    }
</style>
""", unsafe_allow_html=True)

st.set_page_config(page_title="IPL Performance Analyzer", layout="wide")

# === VERIFIED IPL HISTORICAL DATA (2015–2023) ===
ORANGE_CAP = {
    2015: ("David Warner", "SRH", 562),
    2016: ("Virat Kohli", "RCB", 973),
    2017: ("David Warner", "SRH", 641),
    2018: ("Kane Williamson", "SRH", 735),
    2019: ("David Warner", "SRH", 692),
    2020: ("KL Rahul", "KXIP", 670),
    2021: ("Ruturaj Gaikwad", "CSK", 635),
    2022: ("Jos Buttler", "RR", 863),
    2023: ("Shubman Gill", "GT", 890)
}

PURPLE_CAP = {
    2015: ("Dwayne Bravo", "CSK", 26),
    2016: ("Bhuvneshwar Kumar", "SRH", 23),
    2017: ("Bhuvneshwar Kumar", "SRH", 26),
    2018: ("Andrew Tye", "KXIP", 24),
    2019: ("Imran Tahir", "CSK", 26),
    2020: ("Kagiso Rabada", "DC", 30),
    2021: ("Harshal Patel", "RCB", 32),
    2022: ("Yuzvendra Chahal", "RR", 27),
    2023: ("Mohammed Shami", "GT", 28)
}

IPL_WINNERS = {
    2015: ("Mumbai Indians", "Chennai Super Kings"),
    2016: ("Sunrisers Hyderabad", "Royal Challengers Bangalore"),
    2017: ("Mumbai Indians", "Rising Pune Supergiant"),
    2018: ("Chennai Super Kings", "Sunrisers Hyderabad"),
    2019: ("Mumbai Indians", "Chennai Super Kings"),
    2020: ("Mumbai Indians", "Delhi Capitals"),
    2021: ("Chennai Super Kings", "Kolkata Knight Riders"),
    2022: ("Gujarat Titans", "Rajasthan Royals"),
    2023: ("Chennai Super Kings", "Gujarat Titans")
}

# === HELPER FUNCTIONS ===
def format_column_name(col_name):
    """Convert snake_case to Title Case"""
    # Special case for S.No
    if col_name.lower() == 's.no':
        return 'S.No'
    # Convert snake_case to Title Case
    return col_name.replace('_', ' ').title()

def prepare_dataframe_for_display(df, columns):
    """Prepare dataframe with S.No and formatted column names"""
    df_display = df[columns].copy()
    # Add S.No starting from 1
    df_display.insert(0, 'S.No', range(1, len(df_display) + 1))
    # Format column names
    df_display.columns = ['S.No'] + [format_column_name(col) for col in columns]
    return df_display

# === LOAD MAIN DATA ===
@st.cache_data
def load_full_data():
    df = pd.read_csv("ipl_data.csv")
    df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
    df['Season'] = df['Date'].dt.year
    df = df[(df['Season'] >= 2015) & (df['Season'] <= 2023)]
    df['over_num'] = df['Over'].astype(int)
    return df

try:
    balls = load_full_data()
    batters = pd.read_csv("ipl_batsman_rankings_2015_2023.csv").rename(columns={'Batter': 'Player'})
    bowlers = pd.read_csv("ipl_bowler_rankings_2015_2023.csv").rename(columns={'Bowler': 'Player'})
    allrounders = pd.read_csv("ipl_allrounders.csv")
except Exception as e:
    st.error(f"Missing data file: {e}")
    st.stop()

# === HEADER ===
st.title("🏏 IPL Performance Analyzer")
st.markdown("<div style='color:#888;'>Advanced Insights • 2015–2023 Seasons • Official Data</div>", unsafe_allow_html=True)

# === PLAYER SEARCH ===
player_search = st.text_input("🔍 Search Player", placeholder="e.g., Kohli, Bumrah, Gill")

if player_search:
    # ... [Keep your existing player profile logic - unchanged] ...
    player_name = None
    batter_match = batters[batters['Player'].str.contains(player_search, case=False, na=False)]
    bowler_match = bowlers[bowlers['Player'].str.contains(player_search, case=False, na=False)]
    
    if not batter_match.empty:
        player_name = batter_match.iloc[0]['Player']
    elif not bowler_match.empty:
        player_name = bowler_match.iloc[0]['Player']
    
    if player_name:
        st.subheader(f"📊 {player_name}")
        
        if not batter_match.empty:
            bat = batter_match.iloc[0]
            st.markdown("### 🏏 Batting")
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Innings", int(bat['innings']))
            col2.metric("Avg", f"{bat['average']:.1f}")
            col3.metric("SR", f"{bat['strike_rate']:.1f}")
            col4.metric("Recent", f"{bat['recent_average']:.1f}")
            
            bat_data = balls[(balls['Batter'] == player_name) & (balls['Valid Ball'] == 1)]
            if not bat_data.empty:
                runs_by_season = bat_data.groupby('Season')['Batter Runs'].sum().reset_index()
                fig, ax = plt.subplots(figsize=(6, 2.5))
                if len(runs_by_season) == 1:
                    ax.bar(runs_by_season['Season'], runs_by_season['Batter Runs'], color='#2E86AB', width=0.6)
                    ax.text(runs_by_season['Season'].iloc[0], runs_by_season['Batter Runs'].iloc[0] + 20,
                            str(int(runs_by_season['Batter Runs'].iloc[0])),
                            ha='center', va='bottom', fontsize=10, weight='bold')
                else:
                    ax.plot(runs_by_season['Season'], runs_by_season['Batter Runs'], 
                            marker='o', color='#2E86AB', linewidth=2)
                    offset = max(runs_by_season['Batter Runs']) * 0.03
                    for _, row in runs_by_season.iterrows():
                        ax.text(row['Season'], row['Batter Runs'] + offset,
                                str(int(row['Batter Runs'])), 
                                ha='center', va='bottom', fontsize=9)
                ax.set_title("Runs per Season", fontsize=11, weight='bold')
                ax.set_xlabel("Season"); ax.set_ylabel("Runs")
                ax.grid(True, alpha=0.2); ax.set_xticks(runs_by_season['Season'])
                st.pyplot(fig)
        
        if not bowler_match.empty:
            bowl = bowler_match.iloc[0]
            st.markdown("### 🎯 Bowling")
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Overs", f"{bowl['overs_bowled']:.1f}")
            col2.metric("Wkts", int(bowl['wickets']))
            col3.metric("Econ", f"{bowl['economy']:.1f}")
            col4.metric("SR", f"{bowl['strike_rate']:.1f}")
            
            bowl_data = balls[balls['Bowler'] == player_name]
            if not bowl_data.empty:
                bowl_data['phase'] = bowl_data['over_num'].apply(
                    lambda x: 'Powerplay' if x < 6 else ('Death' if x >= 15 else 'Middle')
                )
                phase_econ = bowl_data.groupby('phase').apply(
                    lambda g: g['Runs From Ball'].sum() / (g.shape[0] / 6)
                ).reindex(['Powerplay', 'Middle', 'Death'], fill_value=0)
                
                fig, ax = plt.subplots(figsize=(6, 2.5))
                bars = ax.bar(phase_econ.index, phase_econ.values, color=['#A23B72', '#F18F01', '#2E86AB'])
                for bar in bars:
                    h = bar.get_height()
                    ax.text(bar.get_x() + bar.get_width()/2., h + 0.15, f'{h:.1f}',
                            ha='center', va='bottom', fontsize=10, weight='bold')
                ax.set_title("Economy by Phase", fontsize=11, weight='bold')
                ax.set_ylabel("Economy"); ax.set_ylim(0, max(10, max(phase_econ.values) * 1.2))
                st.pyplot(fig)
    else:
        st.warning("Player not found.")
else:
    # === MAIN TABS ===
    tab1, tab2, tab3, tab4 = st.tabs(["🪄 Batsman", "🎯 Bowler", "⚖️ All-rounders", "🏆 IPL History"])
    
    with tab1:
        st.subheader("Top Batsmen (2015–2023)")
        min_inns = st.slider("Min Innings", 10, 100, 20, key="b")
        df = batters[batters['innings'] >= min_inns].head(20)
        df_display = prepare_dataframe_for_display(df, ['Player', 'innings', 'total_runs', 'average', 'strike_rate'])
        st.dataframe(df_display, use_container_width=True, hide_index=True)

    with tab2:
        st.subheader("Top Bowlers (2015–2023)")
        min_overs = st.slider("Min Overs", 30, 200, 50, key="w")
        df = bowlers[bowlers['overs_bowled'] >= min_overs].head(20)
        df_display = prepare_dataframe_for_display(df, ['Player', 'overs_bowled', 'wickets', 'economy', 'average'])
        st.dataframe(df_display, use_container_width=True, hide_index=True)

    with tab3:
        st.subheader("Top All-rounders")
        # Merge with batters to get innings data
        allrounders_with_innings = allrounders.merge(
            batters[['Player', 'innings']], 
            on='Player', 
            how='left'
        )
        allrounders_with_innings['innings'] = allrounders_with_innings['innings'].fillna(0).astype(int)
        
        col1, col2, col3 = st.columns(3)
        with col1:
            min_overs = st.slider("Min Overs", 30, 200, 30, key="ar_overs")
        with col2:
            min_inns = st.slider("Min Innings", 10, 100, 10, key="ar_inns")
        with col3:
            min_wkts = st.slider("Min Wickets", 10, 50, 15, key="ar_wkts")
        
        df = allrounders_with_innings[
            (allrounders_with_innings['overs_bowled'] >= min_overs) &
            (allrounders_with_innings['innings'] >= min_inns) &
            (allrounders_with_innings['wickets'] >= min_wkts)
        ].head(15)
        df_display = prepare_dataframe_for_display(df, ['Player', 'batting_impact_score', 'wickets', 'allrounder_score'])
        st.dataframe(df_display, use_container_width=True, hide_index=True)

    with tab4:
        st.subheader("IPL History (2015–2023)")
        
        st.markdown("### 🥇 Orange Cap (Most Runs)")
        oc_data = [{"Season": s, "Player": p, "Team": t, "Runs": r} for s, (p, t, r) in ORANGE_CAP.items()]
        oc_df = pd.DataFrame(oc_data)
        oc_df.insert(0, 'S.No', range(1, len(oc_df) + 1))
        st.dataframe(oc_df, use_container_width=True, hide_index=True)
        
        st.markdown("### 🥇 Purple Cap (Most Wickets)")
        pc_data = [{"Season": s, "Player": p, "Team": t, "Wickets": w} for s, (p, t, w) in PURPLE_CAP.items()]
        pc_df = pd.DataFrame(pc_data)
        pc_df.insert(0, 'S.No', range(1, len(pc_df) + 1))
        st.dataframe(pc_df, use_container_width=True, hide_index=True)
        
        st.markdown("### 🏆 Champions & Finalists")
        win_data = [{"Season": s, "Champion": c, "Runner-up": r} for s, (c, r) in IPL_WINNERS.items()]
        win_df = pd.DataFrame(win_data)
        win_df.insert(0, 'S.No', range(1, len(win_df) + 1))
        st.dataframe(win_df, use_container_width=True, hide_index=True)

st.markdown('<div class="caption">Data: Official IPL Records (2015–2023) • Built with precision by Yash</div>', unsafe_allow_html=True)