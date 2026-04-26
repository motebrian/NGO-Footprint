# 🌍 East Africa NGO Impact Footprint

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-5.x-3F4F75?style=flat-square)
![Folium](https://img.shields.io/badge/Folium-0.17-77B829?style=flat-square)
![Streamlit](https://img.shields.io/badge/Streamlit-1.40-FF4B4B?style=flat-square&logo=streamlit)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

**Choropleth mapping platform visualizing NGO program coverage and impact metrics across 6 East African countries — enabling donor reporting and strategic gap analysis in underserved regions.**

[Live Demo →](#) · [Methodology →](#methodology) · [Data →](#data)

</div>

---

## 🎯 Problem Statement

Humanitarian and development organizations operating across East Africa face a persistent coordination challenge: **no unified view of who is doing what, where, and with what impact**. Donors struggle to identify funding gaps. NGOs duplicate coverage in accessible regions while leaving the most vulnerable areas underserved. Country health and development ministries lack data to inform facility and program siting.

This platform solves the visibility problem — aggregating synthetic program-level data across **85 NGOs, 420+ programs, and 10 humanitarian sectors** into an interactive intelligence layer for strategic decision-making.

---

## 🌐 Coverage

| Country | Population | HDI | Poverty % | Programs |
|---|---|---|---|---|
| **Kenya** | 54M | 0.601 | 36.1% | ~80 |
| **Tanzania** | 63M | 0.549 | 26.4% | ~75 |
| **Uganda** | 48M | 0.544 | 21.4% | ~70 |
| **Rwanda** | 14M | 0.534 | 38.2% | ~55 |
| **Ethiopia** | 120M | 0.498 | 23.5% | ~90 |
| **South Sudan** | 11M | 0.385 | 82.3% | ~50 |

---

## 📐 Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│               East Africa NGO Impact Footprint                   │
├───────────────────┬──────────────────┬───────────────────────────┤
│  Data Layer       │  Analysis Layer  │  Dashboard Layer          │
│                   │                  │                           │
│  generate_data.py │  Impact scoring  │  Coverage Map (Folium)    │
│  ├── 85 NGOs      │  ├── Budget eff  │  Portfolio Overview       │
│  ├── 420 programs │  ├── Scale score │  Gap Analysis             │
│  ├── 6 countries  │  ├── HDI weight  │  Country Deep-Dive        │
│  ├── 10 sectors   │  └── Composite   │  Donor Intelligence       │
│  └── 50 regions   │                  │  Program Register         │
│                   │  Gap scoring     │                           │
│                   │  ├── Need score  │  6 tabs · 15+ charts      │
│                   │  ├── Sector gap  │  Fully filterable         │
│                   │  └── Priority    │  Export-ready             │
└───────────────────┴──────────────────┴───────────────────────────┘
```

---

## 🧮 Methodology

### Impact Score (0–100)
```
impact_score = 0.50 × budget_efficiency_score
             + 0.30 × scale_score
             + 0.20 × (100 - poverty_pct)

budget_efficiency = beneficiaries / (budget_usd_M × 1000) × 10
scale_score       = min(100, beneficiaries / 2500)
```

### Need Score — Gap Analysis (0–100)
```
need_score = (1 - HDI) × 100
           + (10 - n_programs) × 2
           + random_noise[-5, +5]
```
Higher need scores indicate regions with **low development indices** and **low program density** — the most underserved areas for intervention prioritization.

### Sector Coverage Gap
For each region, the platform identifies which of the 10 humanitarian sectors have **no active programs** and flags the top 3 as priority gaps for new donor investments.

---

## 📊 Dashboard Features

### 🗺️ Coverage Map
Interactive Folium map with:
- Program bubbles sized by beneficiary count, coloured by sector
- Country label markers with summary stats on hover
- Filterable by sector, status, and country
- Switchable choropleth metric (budget / beneficiaries / programs / impact / coverage)

### 📊 Portfolio Overview
- Budget distribution by country
- Beneficiary totals by country
- Sector breakdown donut chart
- Program status distribution
- Sector × country stacked bar
- Impact score vs budget scatter (bubble = beneficiaries)

### 🔴 Gap Analysis
- Need score ranking across all 50 sub-national regions
- Top 10 priority regions with sector gap identification
- Recommended new sectors per region

### 🌍 Country Deep-Dive
- Country profile card (HDI, poverty rate, capital)
- Programs by sector and status
- HDI vs coverage scatter across all 6 countries
- Program start year trend

### 📈 Donor Intelligence
- Budget by donor (12 international donors tracked)
- SDG alignment across all programs
- Top NGOs by annual budget

### 📋 Program Register
- Full searchable/filterable 420-row program database
- Filter by country, sector, status, donor

---

## 🚀 Quick Start

```bash
git clone https://github.com/YOUR_USERNAME/ngo-impact-footprint.git
cd ngo-impact-footprint
pip install -r requirements.txt
streamlit run streamlit_app/app.py
```

---

## 📁 Project Structure

```
ngo-impact-footprint/
├── data/
│   └── generate_data.py        # Synthetic data generator (optional local use)
├── streamlit_app/
│   └── app.py                  # Self-contained dashboard (generates data at runtime)
├── requirements.txt
└── README.md
```

---

## 💡 Real-World Applications

This platform architecture can be adapted for:
- **UN OCHA ReliefWeb** — humanitarian response mapping
- **DevTracker / AMP** — donor aid transparency portals
- **Country WASH Dashboards** — sector-specific coverage tracking
- **PEPFAR / Global Fund** — health program footprint mapping
- **Donor due diligence** — portfolio overlap and gap analysis

---

## 📜 License

MIT © 2025 · Built for open humanitarian data intelligence.
