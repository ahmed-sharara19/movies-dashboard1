# 🎬 Movies Data Analytics Dashboard

A professional data analytics dashboard built with **Streamlit** and **Plotly** for portfolio use.

## 📁 Project Structure

```
movies_dashboard/
├── app.py            # Main Streamlit application
├── movies.csv        # TMDB movie dataset
├── requirements.txt  # Python dependencies
└── README.md
```

## 🚀 Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the app
```bash
streamlit run app.py
```

The dashboard will open at `http://localhost:8501`

---

## 📊 Features

### KPI Cards
| Metric | Description |
|--------|-------------|
| Total Movies | Count of filtered movies |
| Average Rating | Mean rating across selection |
| Most Common Genre | Mode genre |
| Total Revenue | Sum of box-office revenue |

### Charts
- **Top 10 Movies by Rating** — Horizontal bar chart
- **Genre Distribution** — Donut pie chart
- **Movies Released per Year** — Area chart with trend
- **Revenue by Year** — Colour-scaled bar chart
- **Average Rating by Genre** — Bar chart with labels
- **Total Revenue by Genre** — Comparative bar chart
- **Rating Distribution** — Histogram
- **Rating Trend Over Years** — Scatter + LOWESS trendline

### Interactive Filters (Sidebar)
- 📅 Year range slider
- 🎭 Multi-select genre filter
- ⭐ Minimum rating threshold

### Insights Section
Dynamically generated key findings based on the active filters.

---

## 🛠 Tech Stack
| Tool | Purpose |
|------|---------|
| Streamlit | Web app framework |
| Pandas | Data manipulation |
| Plotly Express | Interactive charts |
| statsmodels | LOWESS trendline |

## 📌 Dataset Columns
| Column | Description |
|--------|-------------|
| title | Movie title |
| release_year / year | Release year |
| vote_average / rating | TMDB rating (0–10) |
| vote_count | Number of votes |
| genre | Movie genre |
| director | Director name |
| budget | Production budget ($) |
| revenue | Box-office revenue ($) |
