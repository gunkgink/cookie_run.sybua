import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
STATS_DIR = PROJECT_ROOT / "stats"
# ---------------------------------------------------------
# Streamlit Page Configuration
# ---------------------------------------------------------
st.set_page_config(
    page_title="Cookie Run Play Stats Dashboard",
    page_icon="🍪",
    layout="wide"
)

st.title("🍪 Cookie Run Interactive Gameplay Analytics")
st.markdown("Explore tap positions, timeline sequences, and human-likeness metrics interactively.")

csv_files = sorted(
    STATS_DIR.glob("*.csv"),
    key=lambda path: path.stat().st_mtime,
    reverse=True,
)

if not csv_files:
    st.error(f"No CSV files found in `{STATS_DIR}`.")
    st.stop()

dataPath = st.sidebar.selectbox(
    "Stats CSV",
    options=csv_files,
    format_func=lambda path: path.name,
)

st.caption(f"Loaded `{dataPath.name}`")

# ---------------------------------------------------------
# Load & Process Data
# ---------------------------------------------------------
@st.cache_data(ttl=60)
def load_data(data_path):
    df = pd.read_csv(data_path)
    df['clean_target'] = (
        df['target_name']
        .str.replace('.png', '', regex=False)
        .str.replace('_', ' ', regex=False)
        .str.title()
    )
    return df

try:
    df = load_data(dataPath)
except FileNotFoundError:
    st.error("⚠️ `farm_run_stats.csv` not found. Please place the CSV file in the same directory as this script.")
    st.stop()

# ---------------------------------------------------------
# Sidebar Filters
# ---------------------------------------------------------
st.sidebar.header("🔍 Interactive Filters")

# Round filter
all_loops = sorted(df['loop_id'].unique())
show_all_loops = st.sidebar.checkbox("Show all rounds", value=True)
if show_all_loops:
    selected_loops = all_loops
else:
    selected_loops = st.sidebar.multiselect(
        "Select Rounds (Loop IDs):",
        options=all_loops,
        default=all_loops
    )

# Button filter
all_targets = sorted(df['clean_target'].unique())
show_all_targets = st.sidebar.checkbox("Show all targets", value=True)
if show_all_targets:
    selected_targets = all_targets
else:
    selected_targets = st.sidebar.multiselect(
        "Select Buttons/Targets:",
        options=all_targets,
        default=all_targets
    )

# Apply filters
filtered_df = df[
    (df['loop_id'].isin(selected_loops)) & 
    (df['clean_target'].isin(selected_targets))
].copy()

# ---------------------------------------------------------
# Streamlit Tabs
# ---------------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📍 Tap Positions (1600x900 Canvas)",
    "🔥 Heatmap Density",
    "⏱️ Event Timeline per Round",
    "📊 Human-Likeness Metrics",
    "📄 Raw Data & Stats"
])

# =========================================================
# TAB 1: Screen Tap Positions (Interactive Tablet Screen)
# =========================================================
with tab1:
    st.subheader("📍 Screen Tap Positions (1600 × 900 Tablet Layout)")
    st.caption("Hover over points to inspect coordinates. The aspect ratio is locked to mimic a true 16:9 tablet display.")
    

    fig_scatter = px.scatter(
        filtered_df,
        x='tap_x',
        y='tap_y',
        color='clean_target',
        symbol='clean_target',
        hover_data=['loop_id', 'relative_time_str', 'reaction_delay_ms', 'action_duration_ms'],
        labels={
            'tap_x': 'X Position (pixels)',
            'tap_y': 'Y Position (pixels)',
            'clean_target': 'Target Name',
            'loop_id': 'Round ID'
        },
        title="Tap Scatter Plot on 1600x900 Canvas"
    )

    # Configure axes for tablet aspect ratio (Inverted Y-axis for screen coordinates)
    fig_scatter.update_xaxes(
        range=[0, 1600], 
        showgrid=True, 
        gridcolor="rgba(200,200,200,0.2)",
        constrain="domain"
    )
    fig_scatter.update_yaxes(
        range=[900, 0], # Inverted top-left origin
        scaleanchor="x",
        scaleratio=1,
        showgrid=True,
        gridcolor="rgba(200,200,200,0.2)",
        constrain="domain"
    )

    fig_scatter.update_traces(marker=dict(size=10, opacity=0.85))
    fig_scatter.update_layout(
        height=600,
        width=1000,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(15,23,42,0.9)",
        legend=dict(orientation="h", yanchor="bottom", y=-0.35, xanchor="left", x=0)
    )

    st.plotly_chart(fig_scatter, use_container_width=True)

# =========================================================
# TAB 2: Density Heatmap
# =========================================================
with tab2:
    st.subheader("🔥 Screen Tap Density Heatmap")
    st.caption("2D Contour map highlighting tap clustering density across the tablet display.")

    fig_density = px.density_contour(
        filtered_df,
        x='tap_x',
        y='tap_y',
        color='clean_target',
        title="Tap Density Contour Map"
    )

    fig_density.update_traces(contours_coloring="fill", opacity=0.6)
    
    # Overlay individual tap dots on top of contour
    fig_dots = px.scatter(
        filtered_df,
        x='tap_x',
        y='tap_y',
        color='clean_target',
        hover_data=['loop_id', 'relative_time_str']
    )
    for trace in fig_dots.data:
        trace.update(marker=dict(size=6, opacity=0.8))
        fig_density.add_trace(trace)

    fig_density.update_xaxes(range=[0, 1600], constrain ="domain")
    fig_density.update_yaxes(range=[900, 0], scaleanchor="x", scaleratio=1, constrain ="domain")
    fig_density.update_layout(
        height=600,
        plot_bgcolor="rgba(15,23,42,0.9)",
        legend=dict(orientation="h", yanchor="bottom", y=-0.35, xanchor="left", x=0)
    )

    st.plotly_chart(fig_density, use_container_width=True)

# =========================================================
# TAB 3: Event Timeline per Round
# =========================================================
with tab3:
    st.subheader("⏱️ Tap Event Timeline per Round")
    st.caption("Y-axis represents Round (Loop ID) and X-axis represents Elapsed Time (seconds). Hover over any point to inspect timing.")

    fig_timeline = px.scatter(
        filtered_df,
        x='elapsed_seconds',
        y='loop_id',
        color='clean_target',
        symbol='clean_target',
        hover_data=['relative_time_str', 'tap_x', 'tap_y'],
        labels={
            'elapsed_seconds': 'Elapsed Time in Round (seconds)',
            'loop_id': 'Round (Loop ID)',
            'clean_target': 'Target Name'
        },
        title="Timeline Progression per Loop"
    )

    # Ensure Y-axis shows distinct loop integer ticks
    fig_timeline.update_yaxes(
        tickmode='array',
        tickvals=sorted(df['loop_id'].unique()),
        autorange="reversed"  # Loop 1 on top
    )

    fig_timeline.update_traces(marker=dict(size=12))
    fig_timeline.update_layout(
        height=650,
        plot_bgcolor="rgba(15,23,42,0.9)",
        legend=dict(orientation="h", yanchor="bottom", y=-0.3, xanchor="left", x=0)
    )

    st.plotly_chart(fig_timeline, use_container_width=True)

# =========================================================
# TAB 4: Human-Likeness Behavioral Diagnostics
# =========================================================
with tab4:
    st.subheader("📊 Human-Likeness Behavioral Metrics")
    st.caption("Distributions of reaction delay, hold duration, and spatial variance standard deviation.")

    col1, col2 = st.columns(2)

    with col1:
        fig_delay = px.histogram(
            filtered_df,
            x='reaction_delay_ms',
            nbins=20,
            marginal='box',
            color_discrete_sequence=['#2dd4bf'],
            title="Reaction Delay Distribution (ms)",
            labels={'reaction_delay_ms': 'Reaction Delay (ms)'}
        )
        fig_delay.update_layout(plot_bgcolor="rgba(15,23,42,0.9)")
        st.plotly_chart(fig_delay, use_container_width=True)

    with col2:
        fig_duration = px.histogram(
            filtered_df,
            x='action_duration_ms',
            nbins=20,
            marginal='box',
            color_discrete_sequence=['#fb923c'],
            title="Action Duration Distribution (ms)",
            labels={'action_duration_ms': 'Action Duration (ms)'}
        )
        fig_duration.update_layout(plot_bgcolor="rgba(15,23,42,0.9)")
        st.plotly_chart(fig_duration, use_container_width=True)

    # Spatial Standard Deviation Chart
    target_stats = filtered_df.groupby('clean_target')[['tap_x', 'tap_y']].std().reset_index()
    target_stats_melted = pd.melt(
        target_stats, 
        id_vars=['clean_target'], 
        value_vars=['tap_x', 'tap_y'], 
        var_name='Coordinate', 
        value_name='Std Dev (px)'
    )

    fig_std = px.bar(
        target_stats_melted,
        x='Std Dev (px)',
        y='clean_target',
        color='Coordinate',
        barmode='group',
        title="Tap Coordinate Standard Deviation per Target (Clustering Quality)",
        labels={'clean_target': 'Target Name'}
    )
    fig_std.update_layout(height=450, plot_bgcolor="rgba(15,23,42,0.9)")
    st.plotly_chart(fig_std, use_container_width=True)

# =========================================================
# TAB 5: Raw Data & Stats
# =========================================================
with tab5:
    st.subheader("📄 Raw Dataset & Summary Statistics")

    st.write("### Filtered Data Table")
    st.dataframe(
        filtered_df[['loop_id', 'relative_time_str', 'elapsed_seconds', 'clean_target', 'tap_x', 'tap_y', 'reaction_delay_ms', 'action_duration_ms']],
        use_container_width=True,
        height=400
    )

    st.write("### Statistical Summary")
    st.dataframe(filtered_df[['tap_x', 'tap_y', 'reaction_delay_ms', 'action_duration_ms']].describe(), use_container_width=True)
