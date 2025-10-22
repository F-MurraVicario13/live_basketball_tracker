# Basketball Stats Tracker - Deployment Guide

## Required Files

### 1. `requirements.txt`
```txt
streamlit>=1.31.0
pandas>=2.2.0
plotly>=5.18.0
```

### 2. `README.md`
```markdown
# Basketball Stats Tracker

Real-time basketball statistics tracking system with live game recording, CSV exports, and comprehensive dashboards.

## Features
- Live game action tracking
- Per-game CSV exports
- Season-wide statistics aggregation
- Interactive visualizations (shot charts, player stats, leaderboards)
- Multi-user access

## Installation
```bash
pip install -r requirements.txt
streamlit run app.py
```
```

### 3. `.gitignore`
```txt
*.pyc
__pycache__/
.streamlit/
*.csv
*.json
games/
season_data/
```

---


