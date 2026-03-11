import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ─────────────────────────────────────────
#  PAGE CONFIG
# ─────────────────────────────────────────
st.set_page_config(
    page_title="Movies Analytics Dashboard",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────
#  CUSTOM CSS
# ─────────────────────────────────────────
st.markdown("""
<style>
/* ── Global ── */
[data-testid="stAppViewContainer"] {
    background: #0d0d14;
    color: #e8e8f0;
}
[data-testid="stSidebar"] {
    background: #13131e;
    border-right: 1px solid rgba(245,197,24,0.15);
}
[data-testid="stHeader"] { background: transparent; }
.block-container { padding: 2rem 2.5rem; }

/* ── KPI cards ── */
.kpi-card {
    background: #1a1a27;
    border: 1px solid rgba(245,197,24,0.18);
    border-radius: 16px;
    padding: 22px 26px;
    text-align: center;
    transition: transform .2s, border-color .2s;
}
.kpi-card:hover {
    transform: translateY(-3px);
    border-color: rgba(245,197,24,0.45);
}
.kpi-icon  { font-size: 28px; margin-bottom: 8px; }
.kpi-value { font-size: 30px; font-weight: 800;
             color: #f5c518; font-family: monospace; }
.kpi-label { font-size: 13px; color: #8888a8; margin-top: 4px; }

/* ── Section header ── */
.section-header {
    font-size: 13px; font-weight: 700; letter-spacing: 3px;
    color: #f5c518; text-transform: uppercase;
    margin: 2rem 0 1rem; opacity: .75;
    border-bottom: 1px solid rgba(245,197,24,0.12);
    padding-bottom: 8px;
}

/* ── Insight cards ── */
.insight-card {
    background: #1a1a27;
    border-left: 3px solid #f5c518;
    border-radius: 10px;
    padding: 16px 20px;
    margin-bottom: 12px;
    font-size: 14px; line-height: 1.6;
    color: #c8c8e0;
}
.insight-card strong { color: #f5c518; }

/* ── Sidebar labels ── */
[data-testid="stSidebar"] label { color: #9090b8 !important; font-size: 13px; }
[data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] {
    background: #0d0d14;
    border-color: rgba(245,197,24,0.25) !important;
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────
#  DATA LOADING & CLEANING
# ─────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv("movies.csv")

    # Normalise column names
    df.columns = df.columns.str.strip().str.lower()

    # Rename to expected names
    rename_map = {
        "release_year": "year",
        "vote_average": "rating",
    }
    df.rename(columns=rename_map, inplace=True)

    # Drop rows missing critical fields
    df.dropna(subset=["title", "year", "rating", "genre"], inplace=True)

    # Coerce types
    df["year"]    = pd.to_numeric(df["year"],    errors="coerce").astype("Int64")
    df["rating"]  = pd.to_numeric(df["rating"],  errors="coerce")
    df["revenue"] = pd.to_numeric(df["revenue"], errors="coerce").fillna(0)
    df["budget"]  = pd.to_numeric(df["budget"],  errors="coerce").fillna(0)

    df.dropna(subset=["year", "rating"], inplace=True)
    return df

df_raw = load_data()

# ─────────────────────────────────────────
#  SIDEBAR FILTERS
# ─────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🎬 Dashboard Filters")
    st.markdown("---")

    year_min = int(df_raw["year"].min())
    year_max = int(df_raw["year"].max())
    year_range = st.slider(
        "📅 Year Range",
        min_value=year_min,
        max_value=year_max,
        value=(1995, year_max),
        step=1,
    )

    all_genres = sorted(df_raw["genre"].dropna().unique())
    selected_genres = st.multiselect(
        "🎭 Genre",
        options=all_genres,
        default=all_genres,
    )

    min_rating = st.slider(
        "⭐ Minimum Rating",
        min_value=0.0,
        max_value=10.0,
        value=5.0,
        step=0.1,
    )

    st.markdown("---")
    st.markdown(
        "<small style='color:#555577;'>Data: TMDB Comprehensive Dataset<br>"
        "Built with Streamlit + Plotly</small>",
        unsafe_allow_html=True,
    )

# ─────────────────────────────────────────
#  APPLY FILTERS
# ─────────────────────────────────────────
df = df_raw[
    (df_raw["year"] >= year_range[0]) &
    (df_raw["year"] <= year_range[1]) &
    (df_raw["genre"].isin(selected_genres)) &
    (df_raw["rating"] >= min_rating)
].copy()

# ─────────────────────────────────────────
#  PLOTLY THEME DEFAULTS
# ─────────────────────────────────────────
TEMPLATE    = "plotly_dark"
GOLD        = "#f5c518"
BG_CARD     = "#1a1a27"
GRID_COLOR  = "rgba(255,255,255,0.05)"
PALETTE     = [
    "#f5c518", "#4a9eff", "#4ecb71", "#e05c5c",
    "#9b6dff", "#ff7c43", "#00d4aa", "#ff6b9d",
    "#ffd700", "#7ecfff",
]

def style_fig(fig, height=380):
    fig.update_layout(
        plot_bgcolor=BG_CARD,
        paper_bgcolor=BG_CARD,
        font=dict(family="Cairo, sans-serif", color="#c8c8e0"),
        height=height,
        margin=dict(l=16, r=16, t=40, b=16),
        xaxis=dict(gridcolor=GRID_COLOR, zeroline=False),
        yaxis=dict(gridcolor=GRID_COLOR, zeroline=False),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(size=11),
        ),
    )
    return fig

# ─────────────────────────────────────────
#  HEADER
# ─────────────────────────────────────────
st.markdown(
    "<h1 style='font-size:2.1rem; font-weight:900; margin-bottom:0;'>"
    "🎬 <span style='color:#f5c518;'>Movies</span> Data Analytics Dashboard"
    "</h1>",
    unsafe_allow_html=True,
)
st.markdown(
    "<p style='color:#6666aa; margin-top:4px; margin-bottom:1.5rem;'>"
    f"Showing <b style='color:#f5c518;'>{len(df):,}</b> movies · "
    f"{year_range[0]}–{year_range[1]} · "
    f"Genres: {len(selected_genres)} selected · "
    f"Min rating: {min_rating}"
    "</p>",
    unsafe_allow_html=True,
)

# ─────────────────────────────────────────
#  KPI CARDS
# ─────────────────────────────────────────
st.markdown('<div class="section-header">Key Performance Indicators</div>', unsafe_allow_html=True)

k1, k2, k3, k4 = st.columns(4)

total_movies   = len(df)
avg_rating     = df["rating"].mean() if total_movies else 0
top_genre      = df["genre"].mode()[0] if total_movies else "—"
total_revenue  = df["revenue"].sum()

def fmt_revenue(val):
    if val >= 1e9: return f"${val/1e9:.1f}B"
    if val >= 1e6: return f"${val/1e6:.0f}M"
    return f"${val:,.0f}"

with k1:
    st.markdown(f"""
    <div class="kpi-card">
      <div class="kpi-icon">🎥</div>
      <div class="kpi-value">{total_movies:,}</div>
      <div class="kpi-label">Total Movies</div>
    </div>""", unsafe_allow_html=True)

with k2:
    st.markdown(f"""
    <div class="kpi-card">
      <div class="kpi-icon">⭐</div>
      <div class="kpi-value">{avg_rating:.2f}</div>
      <div class="kpi-label">Average Rating</div>
    </div>""", unsafe_allow_html=True)

with k3:
    st.markdown(f"""
    <div class="kpi-card">
      <div class="kpi-icon">🎭</div>
      <div class="kpi-value">{top_genre}</div>
      <div class="kpi-label">Most Common Genre</div>
    </div>""", unsafe_allow_html=True)

with k4:
    st.markdown(f"""
    <div class="kpi-card">
      <div class="kpi-icon">💰</div>
      <div class="kpi-value">{fmt_revenue(total_revenue)}</div>
      <div class="kpi-label">Total Revenue</div>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ─────────────────────────────────────────
#  CHARTS — ROW 1
# ─────────────────────────────────────────
st.markdown('<div class="section-header">Ratings & Genre Analysis</div>', unsafe_allow_html=True)

col1, col2 = st.columns([1.4, 1])

# ── Top 10 Movies by Rating
with col1:
    top10 = (
        df.nlargest(10, "rating")[["title", "rating", "genre", "year"]]
        .sort_values("rating")
    )
    fig_top = px.bar(
        top10,
        x="rating", y="title",
        orientation="h",
        color="rating",
        color_continuous_scale=["#2a2a3f", GOLD],
        text="rating",
        title="🏆 Top 10 Movies by Rating",
        template=TEMPLATE,
        hover_data=["genre", "year"],
    )
    fig_top.update_traces(texttemplate="%{text:.1f}", textposition="outside")
    fig_top.update_layout(coloraxis_showscale=False, yaxis_title="", xaxis_title="Rating")
    st.plotly_chart(style_fig(fig_top, 420), use_container_width=True)

# ── Genre Distribution Pie
with col2:
    genre_counts = df["genre"].value_counts().reset_index()
    genre_counts.columns = ["genre", "count"]
    fig_pie = px.pie(
        genre_counts,
        names="genre", values="count",
        color_discrete_sequence=PALETTE,
        title="🎭 Genre Distribution",
        template=TEMPLATE,
        hole=0.45,
    )
    fig_pie.update_traces(
        textposition="inside",
        textinfo="percent+label",
        marker=dict(line=dict(color=BG_CARD, width=2)),
    )
    st.plotly_chart(style_fig(fig_pie, 420), use_container_width=True)

# ─────────────────────────────────────────
#  CHARTS — ROW 2
# ─────────────────────────────────────────
st.markdown('<div class="section-header">Trends Over Time</div>', unsafe_allow_html=True)

col3, col4 = st.columns(2)

# ── Movies per Year
with col3:
    movies_yr = df.groupby("year").size().reset_index(name="count")
    fig_yr = px.area(
        movies_yr, x="year", y="count",
        title="📅 Movies Released per Year",
        template=TEMPLATE,
        color_discrete_sequence=[GOLD],
    )
    fig_yr.update_traces(
        fill="tozeroy",
        fillcolor="rgba(245,197,24,0.12)",
        line=dict(color=GOLD, width=2.5),
    )
    fig_yr.update_layout(xaxis_title="Year", yaxis_title="Number of Movies")
    st.plotly_chart(style_fig(fig_yr), use_container_width=True)

# ── Revenue by Year
with col4:
    rev_yr = df.groupby("year")["revenue"].sum().reset_index()
    rev_yr["revenue_m"] = rev_yr["revenue"] / 1e6
    fig_rev = px.bar(
        rev_yr, x="year", y="revenue_m",
        title="💰 Total Revenue by Year (Millions $)",
        template=TEMPLATE,
        color="revenue_m",
        color_continuous_scale=["#1a1a27", "#4a9eff"],
    )
    fig_rev.update_layout(
        coloraxis_showscale=False,
        xaxis_title="Year",
        yaxis_title="Revenue (M$)",
    )
    st.plotly_chart(style_fig(fig_rev), use_container_width=True)

# ─────────────────────────────────────────
#  CHARTS — ROW 3
# ─────────────────────────────────────────
st.markdown('<div class="section-header">Genre Deep Dive</div>', unsafe_allow_html=True)

col5, col6 = st.columns(2)

# ── Average Rating by Genre
with col5:
    avg_genre = (
        df.groupby("genre")["rating"]
        .mean()
        .reset_index()
        .sort_values("rating", ascending=False)
    )
    avg_genre.columns = ["genre", "avg_rating"]
    fig_avg = px.bar(
        avg_genre,
        x="genre", y="avg_rating",
        title="⭐ Average Rating by Genre",
        template=TEMPLATE,
        color="avg_rating",
        color_continuous_scale=["#1a1a27", GOLD],
        text="avg_rating",
    )
    fig_avg.update_traces(texttemplate="%{text:.2f}", textposition="outside")
    fig_avg.update_layout(
        coloraxis_showscale=False,
        xaxis_title="Genre", yaxis_title="Avg Rating",
        xaxis_tickangle=-30,
    )
    st.plotly_chart(style_fig(fig_avg), use_container_width=True)

# ── Revenue by Genre (box)
with col6:
    rev_genre = (
        df.groupby("genre")["revenue"]
        .sum()
        .reset_index()
        .sort_values("revenue", ascending=False)
    )
    rev_genre["revenue_m"] = rev_genre["revenue"] / 1e6
    fig_rg = px.bar(
        rev_genre,
        x="genre", y="revenue_m",
        title="💵 Total Revenue by Genre (Millions $)",
        template=TEMPLATE,
        color="revenue_m",
        color_continuous_scale=["#1a1a27", "#4ecb71"],
        text="revenue_m",
    )
    fig_rg.update_traces(
        texttemplate="%{text:,.0f}M", textposition="outside"
    )
    fig_rg.update_layout(
        coloraxis_showscale=False,
        xaxis_title="Genre", yaxis_title="Revenue (M$)",
        xaxis_tickangle=-30,
    )
    st.plotly_chart(style_fig(fig_rg), use_container_width=True)

# ─────────────────────────────────────────
#  CHARTS — ROW 4  (Rating Distribution)
# ─────────────────────────────────────────
st.markdown('<div class="section-header">Rating Distribution</div>', unsafe_allow_html=True)

col7, col8 = st.columns([1, 1.6])

with col7:
    fig_hist = px.histogram(
        df, x="rating", nbins=30,
        title="📊 Rating Distribution",
        template=TEMPLATE,
        color_discrete_sequence=[GOLD],
    )
    fig_hist.update_traces(marker_line_color=BG_CARD, marker_line_width=1)
    fig_hist.update_layout(xaxis_title="Rating", yaxis_title="Count")
    st.plotly_chart(style_fig(fig_hist, 340), use_container_width=True)

with col8:
    rating_yr = df.groupby("year")["rating"].mean().reset_index()
    rating_yr.columns = ["year", "avg_rating"]
    fig_ryr = px.scatter(
        rating_yr, x="year", y="avg_rating",
        title="📈 Average Rating Trend Over Years",
        template=TEMPLATE,
        trendline="lowess",
        color_discrete_sequence=[GOLD],
        trendline_color_override="#4a9eff",
    )
    fig_ryr.update_traces(marker=dict(size=7, opacity=0.7))
    fig_ryr.update_layout(xaxis_title="Year", yaxis_title="Avg Rating")
    st.plotly_chart(style_fig(fig_ryr, 340), use_container_width=True)

# ─────────────────────────────────────────
#  DATA TABLE
# ─────────────────────────────────────────
st.markdown('<div class="section-header">Dataset Preview</div>', unsafe_allow_html=True)

with st.expander("📋 View Filtered Data Table", expanded=False):
    display_cols = [c for c in ["title", "year", "genre", "rating", "revenue", "director"] if c in df.columns]
    st.dataframe(
        df[display_cols]
        .sort_values("rating", ascending=False)
        .reset_index(drop=True),
        use_container_width=True,
        height=320,
    )
    st.caption(f"Showing {len(df):,} rows after filters applied.")

# ─────────────────────────────────────────
#  INSIGHTS SECTION
# ─────────────────────────────────────────
st.markdown('<div class="section-header">Key Insights</div>', unsafe_allow_html=True)

# Compute dynamic insights
best_movie   = df.nlargest(1, "rating").iloc[0] if total_movies else None
best_genre   = avg_genre.iloc[0] if total_movies else None
peak_year_row = movies_yr.loc[movies_yr["count"].idxmax()] if total_movies else None
top_rev_genre = rev_genre.iloc[0] if total_movies else None

ins1, ins2 = st.columns(2)

with ins1:
    if best_movie is not None:
        st.markdown(f"""
        <div class="insight-card">
        🏆 <strong>Highest Rated Film:</strong> <em>{best_movie['title']}</em>
        ({int(best_movie['year'])}) scored <strong>{best_movie['rating']:.1f}/10</strong>
        in the <strong>{best_movie['genre']}</strong> genre — the gold standard in the dataset.
        </div>""", unsafe_allow_html=True)

    if best_genre is not None:
        st.markdown(f"""
        <div class="insight-card">
        ⭐ <strong>Best-Rated Genre:</strong> <strong>{best_genre['genre']}</strong>
        leads with an average rating of <strong>{best_genre['avg_rating']:.2f}</strong>,
        suggesting audiences reward this genre the most consistently.
        </div>""", unsafe_allow_html=True)

with ins2:
    if peak_year_row is not None:
        st.markdown(f"""
        <div class="insight-card">
        📈 <strong>Production Peak:</strong> The year <strong>{int(peak_year_row['year'])}</strong>
        saw the highest number of releases with
        <strong>{int(peak_year_row['count'])}</strong> movies —
        reflecting industry growth or a particularly active period.
        </div>""", unsafe_allow_html=True)

    if top_rev_genre is not None:
        st.markdown(f"""
        <div class="insight-card">
        💰 <strong>Top Revenue Genre:</strong> <strong>{top_rev_genre['genre']}</strong>
        generated the most revenue at
        <strong>${top_rev_genre['revenue_m']:,.0f}M</strong>,
        confirming its dominance at the box office within the selected filters.
        </div>""", unsafe_allow_html=True)

st.markdown(f"""
<div class="insight-card">
📊 <strong>Dataset Summary:</strong> Under the current filters,
<strong>{total_movies:,}</strong> movies were analysed across
<strong>{len(selected_genres)}</strong> genres spanning
<strong>{year_range[0]}–{year_range[1]}</strong>,
with an overall average rating of <strong>{avg_rating:.2f}/10</strong>
and combined box-office revenue of <strong>{fmt_revenue(total_revenue)}</strong>.
</div>""", unsafe_allow_html=True)

# ─────────────────────────────────────────
#  FOOTER
# ─────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
st.markdown(
    "<hr style='border-color:rgba(245,197,24,0.1);'>"
    "<p style='text-align:center; color:#444466; font-size:12px;'>"
    "🎬 Movies Analytics Dashboard · Built with Streamlit & Plotly · TMDB Dataset"
    "</p>",
    unsafe_allow_html=True,
)
