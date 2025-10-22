import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import os
import json

# Page config
st.set_page_config(page_title="Basketball Stats Tracker", layout="wide", page_icon="🏀")

# Initialize directories
os.makedirs("games", exist_ok=True)
os.makedirs("season_data", exist_ok=True)

# Define functions BEFORE using them
def load_players():
    """Load players from file"""
    if os.path.exists('players.json'):
        with open('players.json', 'r') as f:
            return json.load(f)
    return []

def save_players(players):
    """Save players to file"""
    with open('players.json', 'w') as f:
        json.dump(players, f)

def get_game_files():
    """Get list of all game CSV files"""
    return [f for f in os.listdir('games') if f.endswith('.csv')]

def create_game_csv(game_id, date, opponent):
    """Create a new game CSV file"""
    filename = f"games/game_{game_id}_{opponent.replace(' ', '_')}_{date}.csv"
    df = pd.DataFrame(columns=[
        'timestamp', 'quarter', 'player', 'action_type', 'shot_type', 
        'made', 'contested', 'location_x', 'location_y', 
        'assisted_by', 'turnover_type', 'foul_type', 'details'
    ])
    df.to_csv(filename, index=False)
    return filename

def append_action_to_csv(filename, action):
    """Append action to game CSV"""
    df = pd.read_csv(filename)
    df = pd.concat([df, pd.DataFrame([action])], ignore_index=True)
    df.to_csv(filename, index=False)

def aggregate_season_stats():
    """Aggregate all game CSVs into season CSV"""
    all_games = []
    for file in get_game_files():
        df = pd.read_csv(f"games/{file}")
        df['game_file'] = file
        all_games.append(df)
    
    if all_games:
        season_df = pd.concat(all_games, ignore_index=True)
        year = datetime.now().year
        season_df.to_csv(f"season_data/season_{year}_stats.csv", index=False)
        return season_df
    return pd.DataFrame()

# Initialize session state AFTER defining functions
if 'current_game' not in st.session_state:
    st.session_state.current_game = None
if 'game_actions' not in st.session_state:
    st.session_state.game_actions = []
if 'players' not in st.session_state:
    st.session_state.players = load_players()

# ============= SIDEBAR NAVIGATION =============
st.sidebar.title("🏀 Basketball Stats")
page = st.sidebar.radio("Navigation", [
    "🏠 Home",
    "🎮 Live Game Tracker", 
    "📊 Game Dashboard",
    "🏆 Season Dashboard",
    "👥 Manage Players"
])

# ============= HOME PAGE =============
if page == "🏠 Home":
    st.title("🏀 Basketball Team Stats Tracker")
    st.markdown("### Welcome to your comprehensive basketball statistics system")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Games", len(get_game_files()))
    with col2:
        st.metric("Players", len(st.session_state.players))
    with col3:
        if get_game_files():
            season_df = aggregate_season_stats()
            st.metric("Total Actions", len(season_df))
    
    st.markdown("---")
    st.markdown("""
    #### Quick Start Guide:
    1. **Manage Players** - Add your team roster
    2. **Live Game Tracker** - Record actions during the game
    3. **Game Dashboard** - View individual game statistics
    4. **Season Dashboard** - Analyze cumulative season data
    """)

# ============= MANAGE PLAYERS =============
elif page == "👥 Manage Players":
    st.title("👥 Manage Players")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Add New Player")
        with st.form("add_player"):
            name = st.text_input("Player Name")
            number = st.number_input("Jersey Number", min_value=0, max_value=99, step=1)
            position = st.selectbox("Position", ["PG", "SG", "SF", "PF", "C"])
            submitted = st.form_submit_button("Add Player")
            
            if submitted and name:
                new_player = {"name": name, "number": number, "position": position}
                st.session_state.players.append(new_player)
                save_players(st.session_state.players)
                st.success(f"Added {name}!")
                st.rerun()
    
    with col2:
        st.subheader("Current Roster")
        if st.session_state.players:
            for i, player in enumerate(st.session_state.players):
                col_a, col_b = st.columns([3, 1])
                col_a.write(f"**#{player['number']} {player['name']}** ({player['position']})")
                if col_b.button("🗑️", key=f"del_{i}"):
                    st.session_state.players.pop(i)
                    save_players(st.session_state.players)
                    st.rerun()
        else:
            st.info("No players added yet")

# ============= LIVE GAME TRACKER =============
elif page == "🎮 Live Game Tracker":
    st.title("🎮 Live Game Tracker")
    
    if not st.session_state.players:
        st.warning("⚠️ Please add players first in 'Manage Players'")
        st.stop()
    
    # Initialize or load game
    if st.session_state.current_game is None:
        st.subheader("Start New Game")
        with st.form("new_game"):
            col1, col2, col3 = st.columns(3)
            game_id = col1.text_input("Game ID", value=f"{len(get_game_files())+1:03d}")
            game_date = col2.date_input("Date", value=datetime.now())
            opponent = col3.text_input("Opponent Team")
            
            if st.form_submit_button("Start Game"):
                if opponent:
                    filename = create_game_csv(game_id, str(game_date), opponent)
                    st.session_state.current_game = {
                        'id': game_id,
                        'date': str(game_date),
                        'opponent': opponent,
                        'filename': filename
                    }
                    st.session_state.game_actions = []
                    st.success(f"Game started: {filename}")
                    st.rerun()
                else:
                    st.error("Please enter opponent team name")
    
    else:
        # Active game interface
        game = st.session_state.current_game
        st.success(f"**Active Game:** {game['id']} vs {game['opponent']} ({game['date']})")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.subheader("Record Action")
            
            with st.form("record_action", clear_on_submit=True):
                cols = st.columns([2, 2, 1])
                
                player = cols[0].selectbox("Player", 
                    [f"#{p['number']} {p['name']}" for p in st.session_state.players])
                action_type = cols[1].selectbox("Action Type", 
                    ["Shot", "Rebound", "Assist", "Steal", "Block", "Turnover", "Foul"])
                quarter = cols[2].selectbox("Quarter", [1, 2, 3, 4, "OT"])
                
                # Conditional fields based on action type
                shot_type = made = contested = loc_x = loc_y = None
                assisted_by = turnover_type = foul_type = details = None
                
                if action_type == "Shot":
                    c1, c2, c3 = st.columns(3)
                    shot_type = c1.selectbox("Shot Type", ["2PT", "3PT", "Free Throw"])
                    made = c2.selectbox("Made?", ["Yes", "No"])
                    contested = c3.selectbox("Contested?", ["Yes", "No"])
                    
                    c4, c5 = st.columns(2)
                    loc_x = c4.slider("Location X (court width)", 0, 50, 25)
                    loc_y = c5.slider("Location Y (from basket)", 0, 94, 20)
                
                elif action_type == "Assist":
                    assisted_by = st.selectbox("Assisted To", 
                        [f"#{p['number']} {p['name']}" for p in st.session_state.players])
                
                elif action_type == "Turnover":
                    turnover_type = st.selectbox("Type", ["Bad Pass", "Traveling", "Offensive Foul", "Other"])
                
                elif action_type == "Foul":
                    foul_type = st.selectbox("Type", ["Personal", "Shooting", "Offensive", "Technical"])
                
                details = st.text_input("Additional Notes (optional)")
                
                if st.form_submit_button("Record Action", type="primary"):
                    action = {
                        'timestamp': datetime.now().strftime("%H:%M:%S"),
                        'quarter': quarter,
                        'player': player,
                        'action_type': action_type,
                        'shot_type': shot_type,
                        'made': made,
                        'contested': contested,
                        'location_x': loc_x,
                        'location_y': loc_y,
                        'assisted_by': assisted_by,
                        'turnover_type': turnover_type,
                        'foul_type': foul_type,
                        'details': details
                    }
                    
                    append_action_to_csv(game['filename'], action)
                    st.session_state.game_actions.append(action)
                    st.success(f"✅ Recorded: {player} - {action_type}")
                    st.rerun()
        
        with col2:
            st.subheader("Game Actions")
            st.metric("Total Actions", len(st.session_state.game_actions))
            
            if st.button("🏁 End Game", type="primary"):
                st.session_state.current_game = None
                st.session_state.game_actions = []
                st.success("Game ended successfully!")
                st.rerun()
            
            if st.button("📥 Download Game CSV"):
                df = pd.read_csv(game['filename'])
                csv = df.to_csv(index=False)
                st.download_button(
                    "Download CSV",
                    csv,
                    file_name=os.path.basename(game['filename']),
                    mime='text/csv'
                )
        
        # Display recent actions
        if st.session_state.game_actions:
            st.subheader("Recent Actions")
            recent = st.session_state.game_actions[-10:][::-1]
            for action in recent:
                st.text(f"{action['timestamp']} Q{action['quarter']} | {action['player']} - {action['action_type']}")

# ============= GAME DASHBOARD =============
elif page == "📊 Game Dashboard":
    st.title("📊 Game Dashboard")
    
    game_files = get_game_files()
    if not game_files:
        st.info("No games recorded yet. Start tracking in 'Live Game Tracker'!")
        st.stop()
    
    selected_game = st.selectbox("Select Game", game_files)
    df = pd.read_csv(f"games/{selected_game}")
    
    if len(df) == 0:
        st.info("No actions recorded in this game yet.")
        st.stop()
    
    col1, col2, col3, col4 = st.columns(4)
    
    # Calculate stats
    shots = df[df['action_type'] == 'Shot']
    made_shots = shots[shots['made'] == 'Yes']
    
    col1.metric("Total Actions", len(df))
    col2.metric("Field Goals", f"{len(made_shots)}/{len(shots)}")
    col3.metric("FG%", f"{len(made_shots)/len(shots)*100:.1f}%" if len(shots) > 0 else "0%")
    col4.metric("Rebounds", len(df[df['action_type'] == 'Rebound']))
    
    st.markdown("---")
    
    tab1, tab2, tab3 = st.tabs(["📈 Shot Chart", "📋 Player Stats", "📊 Action Breakdown"])
    
    with tab1:
        if len(shots) > 0:
            fig = go.Figure()
            
            # Made shots
            made = shots[shots['made'] == 'Yes']
            fig.add_trace(go.Scatter(
                x=made['location_x'], 
                y=made['location_y'],
                mode='markers',
                name='Made',
                marker=dict(size=12, color='green', symbol='circle')
            ))
            
            # Missed shots
            missed = shots[shots['made'] == 'No']
            fig.add_trace(go.Scatter(
                x=missed['location_x'], 
                y=missed['location_y'],
                mode='markers',
                name='Missed',
                marker=dict(size=12, color='red', symbol='x')
            ))
            
            fig.update_layout(
                title="Shot Chart",
                xaxis_title="Court Width",
                yaxis_title="Distance from Basket",
                height=500
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No shots recorded yet")
    
    with tab2:
        player_stats = df.groupby('player').agg({
            'action_type': 'count'
        }).rename(columns={'action_type': 'total_actions'})
        
        for player in player_stats.index:
            player_df = df[df['player'] == player]
            player_shots = player_df[player_df['action_type'] == 'Shot']
            player_made = player_shots[player_shots['made'] == 'Yes']
            
            player_stats.loc[player, 'shots'] = len(player_shots)
            player_stats.loc[player, 'made'] = len(player_made)
            player_stats.loc[player, 'fg_pct'] = (len(player_made)/len(player_shots)*100) if len(player_shots) > 0 else 0
            player_stats.loc[player, 'rebounds'] = len(player_df[player_df['action_type'] == 'Rebound'])
            player_stats.loc[player, 'assists'] = len(player_df[player_df['action_type'] == 'Assist'])
            player_stats.loc[player, 'steals'] = len(player_df[player_df['action_type'] == 'Steal'])
            player_stats.loc[player, 'blocks'] = len(player_df[player_df['action_type'] == 'Block'])
        
        st.dataframe(player_stats, use_container_width=True)
    
    with tab3:
        action_counts = df['action_type'].value_counts()
        fig = px.bar(x=action_counts.index, y=action_counts.values, 
                     labels={'x': 'Action Type', 'y': 'Count'},
                     title='Action Breakdown')
        st.plotly_chart(fig, use_container_width=True)

# ============= SEASON DASHBOARD =============
elif page == "🏆 Season Dashboard":
    st.title("🏆 Season Dashboard")
    
    if st.button("🔄 Refresh Season Stats"):
        season_df = aggregate_season_stats()
        st.success("Season stats updated!")
    
    year = datetime.now().year
    season_file = f"season_data/season_{year}_stats.csv"
    
    if not os.path.exists(season_file):
        st.info("No season data yet. Play some games first!")
        st.stop()
    
    df = pd.read_csv(season_file)
    
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Games", df['game_file'].nunique())
    col2.metric("Total Actions", len(df))
    col3.metric("Total Players", df['player'].nunique())
    
    shots = df[df['action_type'] == 'Shot']
    made = shots[shots['made'] == 'Yes']
    col4.metric("Season FG%", f"{len(made)/len(shots)*100:.1f}%" if len(shots) > 0 else "0%")
    
    st.markdown("---")
    
    tab1, tab2, tab3 = st.tabs(["🏅 Leaderboards", "📈 Trends", "🎯 Efficiency"])
    
    with tab1:
        st.subheader("Season Leaders")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Points Leaders** (Estimated)")
            player_shots = df[df['action_type'] == 'Shot'].groupby('player').apply(
                lambda x: sum((x['shot_type'] == '3PT') & (x['made'] == 'Yes')) * 3 +
                         sum((x['shot_type'] == '2PT') & (x['made'] == 'Yes')) * 2 +
                         sum((x['shot_type'] == 'Free Throw') & (x['made'] == 'Yes'))
            ).sort_values(ascending=False).head(10)
            st.dataframe(player_shots)
        
        with col2:
            st.markdown("**Rebounds Leaders**")
            rebounds = df[df['action_type'] == 'Rebound']['player'].value_counts().head(10)
            st.dataframe(rebounds)
    
    with tab2:
        st.subheader("Performance Trends")
        games_over_time = df.groupby('game_file').size()
        fig = px.line(x=range(len(games_over_time)), y=games_over_time.values,
                     labels={'x': 'Game Number', 'y': 'Total Actions'},
                     title='Actions per Game')
        st.plotly_chart(fig, use_container_width=True)
    
    with tab3:
        st.subheader("Player Efficiency")
        efficiency_df = df.groupby('player').apply(
            lambda x: pd.Series({
                'shots': len(x[x['action_type'] == 'Shot']),
                'made': len(x[(x['action_type'] == 'Shot') & (x['made'] == 'Yes')]),
                'assists': len(x[x['action_type'] == 'Assist']),
                'turnovers': len(x[x['action_type'] == 'Turnover'])
            })
        )
        efficiency_df['fg_pct'] = (efficiency_df['made'] / efficiency_df['shots'] * 100).fillna(0)
        efficiency_df['ast_to_ratio'] = (efficiency_df['assists'] / efficiency_df['turnovers'].replace(0, 1)).fillna(0)
        st.dataframe(efficiency_df.sort_values('fg_pct', ascending=False))
    
    # Download season CSV
    st.markdown("---")
    csv = df.to_csv(index=False)
    st.download_button(
        "📥 Download Season CSV",
        csv,
        file_name=f"season_{year}_stats.csv",
        mime='text/csv'
    )