"""
East Africa NGO Impact Footprint
==================================
Streamlit Dashboard — Self-Contained Edition

All data generated at runtime. No pre-processing needed.
Works on Streamlit Cloud out of the box.

Run:
    streamlit run streamlit_app/app.py
"""

from __future__ import annotations

import json
import random
from collections import Counter
from pathlib import Path

import folium
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from streamlit_folium import st_folium

ROOT = Path(__file__).parent.parent

st.set_page_config(
    page_title="East Africa NGO Impact Footprint",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Design tokens ──────────────────────────────────────────────────────────────
C = {
    "primary" : "#1F3A5F",
    "blue"    : "#4A90E2",
    "accent"  : "#F5A623",
    "canvas"  : "#F4F6F8",
    "card"    : "#FFFFFF",
    "border"  : "#E1E5EA",
    "shadow"  : "rgba(31,58,95,0.07)",
    "success" : "#27AE60",
    "warning" : "#F2C94C",
    "danger"  : "#EB5757",
    "info"    : "#2D9CDB",
    "teal"    : "#50E3C2",
    "purple"  : "#9013FE",
    "text_b"  : "#4A4A4A",
    "text_m"  : "#7B8A8B",
}

SECTOR_COLOURS = {
    "Health"              : "#EB5757",
    "Education"           : "#4A90E2",
    "WASH"                : "#50E3C2",
    "Food Security"       : "#F5A623",
    "Livelihoods"         : "#27AE60",
    "Protection"          : "#9013FE",
    "Gender & Inclusion"  : "#F2C94C",
    "Nutrition"           : "#D0021B",
    "Climate & Environment": "#2D9CDB",
    "Governance"          : "#1F3A5F",
}

PRIORITY_COLOURS = {
    "Critical": "#EB5757",
    "High"    : "#F5A623",
    "Moderate": "#F2C94C",
    "Low"     : "#27AE60",
}

COUNTRY_COLOURS = {
    "Kenya"      : "#1F3A5F",
    "Tanzania"   : "#4A90E2",
    "Uganda"     : "#27AE60",
    "Rwanda"     : "#F5A623",
    "Ethiopia"   : "#EB5757",
    "South Sudan": "#9013FE",
}

STATUS_COLOURS = {
    "Active"   : "#27AE60",
    "Completed": "#4A90E2",
    "Pipeline" : "#F5A623",
    "On Hold"  : "#EB5757",
}

# ── CSS ────────────────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap');
html,body,[class*="css"]{{font-family:'Inter',sans-serif;background:{C['canvas']};color:{C['text_b']};-webkit-font-smoothing:antialiased;}}
.stApp{{background:{C['canvas']};}}
[data-testid="stSidebar"]{{background:{C['primary']} !important;}}
[data-testid="stSidebar"] label{{color:rgba(255,255,255,0.6)!important;font-size:0.68rem!important;text-transform:uppercase!important;letter-spacing:1px!important;font-weight:600!important;}}
.ph{{background:{C['card']};border-radius:10px;padding:20px 26px;margin-bottom:16px;box-shadow:0 2px 12px {C['shadow']};border-top:4px solid {C['primary']};display:flex;justify-content:space-between;align-items:center;}}
.ph-ey{{font-size:0.6rem;text-transform:uppercase;letter-spacing:2.5px;color:{C['blue']};font-weight:700;margin-bottom:4px;}}
.ph-title{{font-size:1.45rem;font-weight:700;color:{C['primary']};letter-spacing:-0.4px;}}
.ph-sub{{font-size:0.78rem;color:{C['text_m']};margin-top:4px;line-height:1.6;}}
.tag{{display:inline-block;background:{C['canvas']};border:1px solid {C['border']};border-radius:4px;padding:2px 8px;font-size:0.65rem;color:{C['text_m']};font-family:'IBM Plex Mono',monospace;margin:2px;}}
.tag.a{{background:#FFF8EC;border-color:rgba(245,166,35,.3);color:{C['accent']};font-weight:600;}}
.kpi{{background:{C['card']};border-radius:9px;padding:16px 18px;box-shadow:0 2px 10px {C['shadow']};border:1px solid {C['border']};border-top:4px solid {C['primary']};}}
.kpi.blue{{border-top-color:{C['blue']};}} .kpi.red{{border-top-color:{C['danger']};}}
.kpi.oran{{border-top-color:{C['accent']};}} .kpi.grn{{border-top-color:{C['success']};}}
.kpi.warn{{border-top-color:{C['warning']};}} .kpi.teal{{border-top-color:{C['teal']};}}
.kpi-lbl{{font-size:0.6rem;text-transform:uppercase;letter-spacing:1.2px;color:{C['text_m']};font-weight:700;margin-bottom:7px;}}
.kpi-val{{font-size:2rem;font-weight:700;color:{C['primary']};line-height:1;font-family:'IBM Plex Mono',monospace;letter-spacing:-1px;}}
.kpi-sub{{font-size:0.68rem;color:{C['text_m']};margin-top:5px;}}
.sec{{font-size:0.62rem;text-transform:uppercase;letter-spacing:1.8px;color:{C['text_m']};font-weight:700;border-bottom:2px solid {C['border']};padding-bottom:7px;margin:18px 0 12px;display:flex;align-items:center;gap:8px;}}
.dot{{width:6px;height:6px;border-radius:50%;display:inline-block;flex-shrink:0;}}
.badge{{display:inline-block;padding:2px 8px;border-radius:4px;font-size:0.6rem;font-weight:700;letter-spacing:.7px;text-transform:uppercase;}}
.b-c{{background:rgba(235,87,87,.1);color:{C['danger']};border:1px solid rgba(235,87,87,.2);}}
.b-h{{background:rgba(245,166,35,.1);color:{C['accent']};border:1px solid rgba(245,166,35,.2);}}
.b-m{{background:rgba(242,201,76,.12);color:#9A6D00;border:1px solid rgba(242,201,76,.3);}}
.b-l{{background:rgba(39,174,96,.1);color:{C['success']};border:1px solid rgba(39,174,96,.2);}}
.gap-card{{background:{C['card']};border:1px solid {C['border']};border-radius:10px;padding:16px 18px;box-shadow:0 2px 8px {C['shadow']};margin-bottom:10px;}}
.prog-card{{background:{C['card']};border:1px solid {C['border']};border-radius:8px;padding:14px 16px;box-shadow:0 1px 4px {C['shadow']};margin-bottom:8px;border-left:4px solid {C['blue']};}}
.stTabs [data-baseweb="tab-list"]{{background:{C['card']};border-radius:10px 10px 0 0;padding:6px 6px 0;gap:4px;border-bottom:2px solid {C['border']};box-shadow:0 2px 10px {C['shadow']};}}
.stTabs [data-baseweb="tab"]{{border-radius:6px 6px 0 0;color:{C['text_m']};font-weight:500;font-size:0.8rem;padding:10px 18px;background:transparent;}}
.stTabs [aria-selected="true"]{{background:{C['primary']}!important;color:#fff!important;font-weight:700!important;}}
#MainMenu,footer,header{{visibility:hidden;}} .stDeployButton{{display:none;}}
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# DATA GENERATION
# ══════════════════════════════════════════════════════════════════════════════

COUNTRIES_DATA = {
    "Kenya"      : {"iso":"KEN","centroid":[37.9062,0.0236],"population":54_000_000,"hdi":0.601,"gini":40.8,"poverty_pct":36.1,"regions":["Nairobi","Coast","Central","Rift Valley","Western","Nyanza","Eastern","North Eastern"]},
    "Tanzania"   : {"iso":"TZA","centroid":[34.8888,-6.3690],"population":63_000_000,"hdi":0.549,"gini":37.8,"poverty_pct":26.4,"regions":["Dar es Salaam","Mwanza","Dodoma","Arusha","Mbeya","Morogoro","Tanga","Zanzibar"]},
    "Uganda"     : {"iso":"UGA","centroid":[32.2903,1.3733],"population":48_000_000,"hdi":0.544,"gini":42.8,"poverty_pct":21.4,"regions":["Central","Eastern","Northern","Western","Kampala"]},
    "Rwanda"     : {"iso":"RWA","centroid":[29.8739,-1.9403],"population":14_000_000,"hdi":0.534,"gini":43.7,"poverty_pct":38.2,"regions":["Kigali","Northern","Southern","Eastern","Western"]},
    "Ethiopia"   : {"iso":"ETH","centroid":[40.4897,9.1450],"population":120_000_000,"hdi":0.498,"gini":35.0,"poverty_pct":23.5,"regions":["Addis Ababa","Oromia","Amhara","SNNPR","Tigray","Somali","Afar","Benishangul-Gumuz"]},
    "South Sudan": {"iso":"SSD","centroid":[31.3070,6.8770],"population":11_000_000,"hdi":0.385,"gini":44.1,"poverty_pct":82.3,"regions":["Central Equatoria","Western Equatoria","Eastern Equatoria","Jonglei","Upper Nile","Unity","Warrap","Northern Bahr el Ghazal"]},
}

SECTORS = ["Health","Education","WASH","Food Security","Livelihoods","Protection","Gender & Inclusion","Nutrition","Climate & Environment","Governance"]

SECTOR_WEIGHTS = {
    "Kenya"      : [0.20,0.18,0.12,0.10,0.12,0.08,0.08,0.06,0.04,0.02],
    "Tanzania"   : [0.18,0.20,0.14,0.12,0.10,0.07,0.06,0.07,0.04,0.02],
    "Uganda"     : [0.22,0.16,0.13,0.11,0.09,0.10,0.07,0.06,0.04,0.02],
    "Rwanda"     : [0.16,0.22,0.11,0.09,0.13,0.08,0.09,0.05,0.05,0.02],
    "Ethiopia"   : [0.15,0.14,0.10,0.20,0.09,0.12,0.06,0.10,0.03,0.01],
    "South Sudan": [0.18,0.10,0.14,0.22,0.06,0.18,0.05,0.05,0.01,0.01],
}

NGO_NAMES = [
    "ActionAid","Save the Children","Oxfam","CARE International","World Vision",
    "Plan International","Mercy Corps","IRC","MSF","WFP","UNICEF","FAO",
    "Catholic Relief Services","Lutheran World Federation","Norwegian Refugee Council",
    "Danish Refugee Council","Tearfund","Concern Worldwide","Christian Aid",
    "ChildFund","Heifer International","TechnoServe","One Acre Fund",
    "Amref Health Africa","Living Goods","IntraHealth","Jhpiego","PSI","FHI 360",
    "Pathfinder International","WaterAid","Water.org","WASH Alliance",
    "Solidarités International","ACF","INTERSOS","ACTED","Handicap International",
    "Sightsavers","CBM Global","Environment for Development","SNV","Helvetas",
    "BRAC","Self Help Africa","Farm Africa","Vi Agroforestry","Caritas",
    "Diakonia","ADRA","World Relief","Aga Khan Foundation","Medair","GOAL",
    "Trocaire","People in Need","ZOA","DRC","Palladium","DAI Global",
    "RTI International","Social Impact","Chemonics","GIZ Partnership",
    "Development Alternatives","Management Systems Intl","African Women Dev Fund",
    "East Africa Community","Aga Khan Health Services","Light for the World",
    "IUCN East Africa","WWF Africa","Send a Cow","ICRAF","Africa Lead",
    "Banyan Global","Première Urgence","Triangle GH","All We Can",
    "SWISSAID","Trócaire","Première Urgence Intl",
]

STATUS_OPTIONS = ["Active","Completed","Pipeline","On Hold"]
STATUS_WEIGHTS = [0.65,0.20,0.10,0.05]

DONORS = ["USAID","FCDO","EU","ECHO","GIZ","Gates Foundation","DFAT","Sida","NORAD","AFD","World Bank","Private"]
SDG_LIST = ["SDG 1","SDG 2","SDG 3","SDG 4","SDG 5","SDG 6","SDG 8","SDG 10","SDG 13","SDG 16"]


@st.cache_data
def build_data():
    random.seed(42)
    np.random.seed(42)

    # NGOs
    ngos = []
    for i, name in enumerate(NGO_NAMES):
        rng = np.random.default_rng(i*13)
        countries_active = random.sample(list(COUNTRIES_DATA.keys()), k=int(rng.integers(1,7)))
        ngos.append({
            "ngo_id"           : f"NGO-{i+1:03d}",
            "name"             : name,
            "type"             : random.choice(["International NGO","UN Agency","National NGO","Bilateral","Foundation","Social Enterprise"]),
            "hq_country"       : random.choice(["USA","UK","France","Germany","Switzerland","Kenya","Netherlands","Canada"]),
            "annual_budget_usd_M": round(float(rng.uniform(0.5,280.0)),1),
            "staff_count"      : int(rng.integers(10,4500)),
            "countries_active" : countries_active,
            "primary_sector"   : random.choice(SECTORS),
        })

    # Programs
    programs = []
    pid = 1
    for ngo in ngos:
        for _ in range(int(np.random.randint(2,9))):
            rng = np.random.default_rng(pid*7)
            country = random.choice(ngo["countries_active"])
            cinfo   = COUNTRIES_DATA[country]
            region  = random.choice(cinfo["regions"])
            sector  = np.random.choice(SECTORS, p=SECTOR_WEIGHTS[country])
            lat     = cinfo["centroid"][1] + float(rng.uniform(-3.5,3.5))
            lon     = cinfo["centroid"][0] + float(rng.uniform(-3.5,3.5))
            start_yr= int(rng.integers(2015,2025))
            duration= int(rng.integers(1,5))
            budget  = round(float(rng.uniform(0.05,12.0)),2)
            benef   = int(rng.integers(500,250_000))
            status  = np.random.choice(STATUS_OPTIONS, p=STATUS_WEIGHTS)

            beff   = min(100, benef/(budget*1000)*10)
            scale  = min(100, benef/2500)
            impact = round(0.5*beff + 0.3*scale + 0.2*(100-cinfo["poverty_pct"]),1)
            impact = max(5.0, min(99.0, impact))
            gap    = round(100 - cinfo["hdi"]*100 + float(rng.uniform(-10,10)),1)
            gap    = max(5.0, min(99.0, gap))

            programs.append({
                "program_id"    : f"PRG-{pid:04d}",
                "ngo_id"        : ngo["ngo_id"],
                "ngo_name"      : ngo["name"],
                "title"         : f"{sector} Programme — {region}",
                "country"       : country,
                "region"        : region,
                "sector"        : sector,
                "latitude"      : round(lat,4),
                "longitude"     : round(lon,4),
                "start_year"    : start_yr,
                "end_year"      : start_yr + duration,
                "budget_usd_M"  : budget,
                "beneficiaries" : benef,
                "status"        : status,
                "impact_score"  : impact,
                "gap_score"     : gap,
                "sdg_alignment" : random.sample(SDG_LIST, k=int(rng.integers(1,4))),
                "donor"         : random.choice(DONORS),
            })
            pid += 1

    # Country metrics
    metrics = {}
    for country, info in COUNTRIES_DATA.items():
        cp = [p for p in programs if p["country"]==country]
        active = [p for p in cp if p["status"]=="Active"]
        if not cp: continue
        metrics[country] = {
            "country"             : country,
            "iso"                 : info["iso"],
            "population"          : info["population"],
            "hdi"                 : info["hdi"],
            "poverty_pct"         : info["poverty_pct"],
            "n_programs"          : len(cp),
            "n_active"            : len(active),
            "n_ngos"              : len(set(p["ngo_id"] for p in cp)),
            "total_budget_usd_M"  : round(sum(p["budget_usd_M"] for p in cp),2),
            "total_beneficiaries" : sum(p["beneficiaries"] for p in cp),
            "avg_impact_score"    : round(np.mean([p["impact_score"] for p in cp]),1),
            "coverage_pct"        : round(sum(p["beneficiaries"] for p in active)/info["population"]*100,2),
            "top_sector"          : max(SECTORS, key=lambda s: sum(1 for p in cp if p["sector"]==s)),
            "budget_per_benef_usd": round(sum(p["budget_usd_M"] for p in cp)*1e6/max(1,sum(p["beneficiaries"] for p in cp)),2),
        }

    # Gap analysis
    gaps = []
    for country, info in COUNTRIES_DATA.items():
        for region in info["regions"]:
            rp = [p for p in programs if p["country"]==country and p["region"]==region]
            rng2 = np.random.default_rng(hash(country+region) % 10000)
            n_prog = len(rp)
            sectors_present = list(set(p["sector"] for p in rp))
            sectors_missing = [s for s in SECTORS if s not in sectors_present]
            need = round((1-info["hdi"])*100 + (10-n_prog)*2 + float(rng2.uniform(-5,5)),1)
            need = max(5.0, min(99.0, need))
            gaps.append({
                "country"            : country,
                "region"             : region,
                "n_programs"         : n_prog,
                "total_budget_usd_M" : round(sum(p["budget_usd_M"] for p in rp),2),
                "total_beneficiaries": sum(p["beneficiaries"] for p in rp),
                "sectors_present"    : sectors_present,
                "sectors_missing"    : sectors_missing,
                "need_score"         : need,
                "priority_tier"      : ("Critical" if need>=70 else "High" if need>=50 else "Moderate" if need>=30 else "Low"),
                "recommended_sectors": sectors_missing[:3],
            })
    gaps.sort(key=lambda x: -x["need_score"])

    df_prog = pd.DataFrame(programs)
    df_gaps = pd.DataFrame(gaps)
    df_ngos = pd.DataFrame(ngos)
    return df_prog, df_gaps, metrics, df_ngos


# ══════════════════════════════════════════════════════════════════════════════
# MAP
# ══════════════════════════════════════════════════════════════════════════════

def build_map(df_prog, metrics, map_metric, show_sectors, show_status, show_countries):
    m = folium.Map(location=[2.0, 35.0], zoom_start=5,
                   tiles="CartoDB Positron", control_scale=True)

    # Country choropleth via GeoJSON from CDN
    country_data = {}
    for country, info in metrics.items():
        val = info.get(map_metric, 0)
        country_data[info["iso"]] = val

    # Plot program dots
    filtered = df_prog[
        (df_prog["sector"].isin(show_sectors)) &
        (df_prog["status"].isin(show_status)) &
        (df_prog["country"].isin(show_countries))
    ]

    for _, row in filtered.iterrows():
        colour = SECTOR_COLOURS.get(row["sector"], C["blue"])
        s_col  = STATUS_COLOURS.get(row["status"], C["blue"])
        radius = max(4, min(14, row["beneficiaries"] / 15000))

        popup_html = f"""<div style='font-family:Inter,sans-serif;min-width:240px'>
          <div style='background:{colour};color:white;border-radius:6px;padding:8px 12px;margin-bottom:8px'>
            <b style='font-size:11px'>{row['title']}</b><br>
            <span style='font-size:9px;opacity:.85'>{row['ngo_name']}</span>
          </div>
          <table style='font-size:11px;width:100%'>
            <tr><td style='color:#7B8A8B'>Country</td><td style='font-weight:600;text-align:right'>{row['country']}</td></tr>
            <tr><td style='color:#7B8A8B'>Region</td><td style='font-weight:600;text-align:right'>{row['region']}</td></tr>
            <tr><td style='color:#7B8A8B'>Sector</td><td style='font-weight:600;text-align:right'>{row['sector']}</td></tr>
            <tr><td style='color:#7B8A8B'>Budget</td><td style='font-weight:600;text-align:right'>${row['budget_usd_M']}M</td></tr>
            <tr><td style='color:#7B8A8B'>Beneficiaries</td><td style='font-weight:600;text-align:right'>{row['beneficiaries']:,}</td></tr>
            <tr><td style='color:#7B8A8B'>Status</td><td style='font-weight:700;text-align:right;color:{s_col}'>{row['status']}</td></tr>
            <tr><td style='color:#7B8A8B'>Impact Score</td><td style='font-weight:600;text-align:right'>{row['impact_score']}</td></tr>
            <tr><td style='color:#7B8A8B'>Donor</td><td style='font-weight:600;text-align:right'>{row['donor']}</td></tr>
          </table></div>"""

        folium.CircleMarker(
            location=[row["latitude"], row["longitude"]],
            radius=radius,
            color="#ffffff", weight=1,
            fill=True, fill_color=colour, fill_opacity=0.82,
            popup=folium.Popup(popup_html, max_width=270),
            tooltip=f"{row['ngo_name']} · {row['sector']} · {row['country']}",
        ).add_to(m)

    # Country label markers
    for country, info in COUNTRIES_DATA.items():
        if country not in show_countries:
            continue
        m_info = metrics.get(country, {})
        val = m_info.get(map_metric, 0)
        label_html = f"""<div style='background:white;border:1px solid #E1E5EA;border-radius:4px;
                         padding:3px 7px;font-family:Inter,sans-serif;font-size:10px;
                         font-weight:600;color:#1F3A5F;box-shadow:0 1px 4px rgba(0,0,0,.12);
                         white-space:nowrap'>{country}</div>"""
        folium.Marker(
            location=[info["centroid"][1], info["centroid"][0]],
            icon=folium.DivIcon(html=label_html, icon_size=(100,28), icon_anchor=(50,14)),
            tooltip=f"{country}: {val:,}" if isinstance(val,int) else f"{country}: {val}",
        ).add_to(m)

    # Legend
    sector_legend_items = ""
    for s in show_sectors[:7]:
        sc = SECTOR_COLOURS.get(s, C["blue"])
        sector_legend_items += f"<div style='display:flex;align-items:center;gap:7px;margin-bottom:5px'><div style='width:10px;height:10px;border-radius:50%;background:{sc};flex-shrink:0'></div><span style='font-size:10px;color:#4A4A4A'>{s}</span></div>"
    legend_html = f"""
    <div style='position:fixed;bottom:28px;right:12px;z-index:1000;background:white;
                border-radius:8px;padding:14px 16px;border:1px solid #E1E5EA;
                box-shadow:0 2px 12px rgba(31,58,95,.12);font-family:Inter,sans-serif;min-width:160px'>
      <div style='font-size:10px;text-transform:uppercase;letter-spacing:1px;color:#7B8A8B;font-weight:700;margin-bottom:10px'>Sector</div>
      {sector_legend_items}
      <hr style='border-color:#E1E5EA;margin:8px 0'>
      <div style='font-size:9px;color:#7B8A8B'>Bubble size = beneficiaries</div>
    </div>"""
    m.get_root().html.add_child(folium.Element(legend_html))
    return m


# ══════════════════════════════════════════════════════════════════════════════
# CHARTS
# ══════════════════════════════════════════════════════════════════════════════

def themed(fig, title="", height=320):
    fig.update_layout(
        title=dict(text=title,font=dict(size=10,color=C["text_m"],family="Inter"),x=0),
        height=height, paper_bgcolor=C["card"], plot_bgcolor=C["card"],
        font=dict(family="Inter",color=C["text_b"],size=12),
        margin=dict(l=10,r=18,t=38,b=10),
        legend=dict(bgcolor="rgba(0,0,0,0)",bordercolor=C["border"],borderwidth=1),
        xaxis=dict(gridcolor="#EAECEF",linecolor=C["border"],tickfont=dict(color=C["text_m"],size=11),zeroline=False),
        yaxis=dict(gridcolor="#EAECEF",linecolor=C["border"],tickfont=dict(color=C["text_m"],size=11),zeroline=False),
    )
    return fig


def chart_budget_by_country(metrics):
    df = pd.DataFrame([{"Country":k,"Budget ($M)":v["total_budget_usd_M"],"NGOs":v["n_ngos"]} for k,v in metrics.items()])
    df = df.sort_values("Budget ($M)",ascending=True)
    colours = [COUNTRY_COLOURS.get(c,C["blue"]) for c in df["Country"]]
    fig = go.Figure(go.Bar(x=df["Budget ($M)"],y=df["Country"],orientation="h",
        marker_color=colours,marker_line_color=C["card"],marker_line_width=2,
        text=df["Budget ($M)"].apply(lambda v:f"${v:.1f}M"),textposition="outside",
        textfont=dict(size=10,family="IBM Plex Mono",color=C["text_m"])))
    themed(fig,"TOTAL PROGRAM BUDGET BY COUNTRY",300)
    fig.update_yaxes(showgrid=False); fig.update_xaxes(tickprefix="$",showgrid=True)
    return fig


def chart_beneficiaries_by_country(metrics):
    df = pd.DataFrame([{"Country":k,"Beneficiaries":v["total_beneficiaries"],"Coverage %":v["coverage_pct"]} for k,v in metrics.items()])
    df = df.sort_values("Beneficiaries",ascending=False)
    colours = [COUNTRY_COLOURS.get(c,C["blue"]) for c in df["Country"]]
    fig = go.Figure(go.Bar(x=df["Country"],y=df["Beneficiaries"],
        marker_color=colours,marker_line_color=C["card"],marker_line_width=2,
        text=df["Beneficiaries"].apply(lambda v:f"{v/1000:.0f}K"),textposition="outside",
        textfont=dict(size=10,family="IBM Plex Mono",color=C["text_m"])))
    themed(fig,"TOTAL BENEFICIARIES BY COUNTRY",300)
    fig.update_xaxes(showgrid=False); fig.update_yaxes(showgrid=True)
    return fig


def chart_sector_breakdown(df_prog, show_countries):
    df = df_prog[df_prog["country"].isin(show_countries)]
    cnt = Counter(df["sector"])
    labels = list(cnt.keys()); values = [cnt[l] for l in labels]
    colours = [SECTOR_COLOURS.get(l,C["blue"]) for l in labels]
    fig = go.Figure(go.Pie(labels=labels,values=values,marker_colors=colours,
        hole=0.55,textinfo="percent+label",textfont=dict(size=10,family="Inter")))
    total = sum(values)
    fig.add_annotation(text=f"<b>{total}</b><br><span style='font-size:10px'>Programs</span>",
        x=0.5,y=0.5,showarrow=False,font=dict(size=13,color=C["primary"],family="IBM Plex Mono"))
    fig.update_layout(height=340,paper_bgcolor=C["card"],font=dict(family="Inter",color=C["text_b"]),
        margin=dict(l=10,r=10,t=38,b=10),legend=dict(bgcolor="rgba(0,0,0,0)",font=dict(size=10)),
        title=dict(text="PROGRAMS BY SECTOR",font=dict(size=10,color=C["text_m"]),x=0),showlegend=True)
    return fig


def chart_impact_vs_budget(df_prog, show_countries):
    df = df_prog[df_prog["country"].isin(show_countries)].copy()
    fig = px.scatter(df,x="budget_usd_M",y="impact_score",
        size="beneficiaries",size_max=22,color="sector",
        color_discrete_map=SECTOR_COLOURS,hover_name="title",
        hover_data={"ngo_name":True,"country":True,"beneficiaries":True,"status":True,"sector":False},
        labels={"budget_usd_M":"Program Budget ($M)","impact_score":"Impact Score","sector":"Sector"},
        opacity=0.78)
    themed(fig,"IMPACT SCORE vs PROGRAM BUDGET — bubble size = beneficiaries",380)
    fig.update_traces(marker=dict(line=dict(width=0.8,color=C["card"])))
    return fig


def chart_status_distribution(df_prog, show_countries):
    df = df_prog[df_prog["country"].isin(show_countries)]
    cnt = Counter(df["status"])
    order = ["Active","Completed","Pipeline","On Hold"]
    vals = [cnt.get(s,0) for s in order]
    colours = [STATUS_COLOURS.get(s,C["blue"]) for s in order]
    fig = go.Figure(go.Bar(x=order,y=vals,marker_color=colours,
        marker_line_color=C["card"],marker_line_width=2,
        text=vals,textposition="outside",
        textfont=dict(size=11,family="IBM Plex Mono",color=C["text_m"]),width=0.55))
    themed(fig,"PROGRAM STATUS DISTRIBUTION",280)
    fig.update_xaxes(showgrid=False); fig.update_yaxes(showgrid=True)
    return fig


def chart_sector_by_country(df_prog, show_countries):
    df = df_prog[df_prog["country"].isin(show_countries)]
    pivot = df.groupby(["country","sector"]).size().reset_index(name="count")
    fig = px.bar(pivot,x="country",y="count",color="sector",
        color_discrete_map=SECTOR_COLOURS,barmode="stack",
        labels={"count":"Programs","country":"Country","sector":"Sector"})
    themed(fig,"PROGRAM COUNT BY COUNTRY AND SECTOR",340)
    fig.update_xaxes(showgrid=False); fig.update_yaxes(showgrid=True)
    return fig


def chart_hdi_vs_coverage(metrics):
    df = pd.DataFrame([{
        "Country":k,"HDI":v["hdi"],"Coverage %":v["coverage_pct"],
        "Population ($M)":v["population"]/1e6,"Budget ($M)":v["total_budget_usd_M"]}
        for k,v in metrics.items()])
    colours = [COUNTRY_COLOURS.get(c,C["blue"]) for c in df["Country"]]
    fig = go.Figure()
    for _, row in df.iterrows():
        fig.add_trace(go.Scatter(
            x=[row["HDI"]], y=[row["Coverage %"]],
            mode="markers+text",
            marker=dict(size=row["Population ($M)"]*1.2+8, color=COUNTRY_COLOURS.get(row["Country"],C["blue"]), opacity=0.8, line=dict(width=1,color=C["card"])),
            text=[row["Country"]], textposition="top center",
            textfont=dict(size=10, color=C["text_b"]),
            name=row["Country"], showlegend=False,
            hovertemplate=f"<b>{row['Country']}</b><br>HDI: {row['HDI']}<br>Coverage: {row['Coverage %']}%<br>Budget: ${row['Budget ($M)']}M<extra></extra>",
        ))
    themed(fig,"HDI vs PROGRAM COVERAGE % — bubble = population",360)
    fig.update_xaxes(title_text="Human Development Index",title_font=dict(size=10))
    fig.update_yaxes(title_text="Coverage % (active programs)",title_font=dict(size=10),ticksuffix="%")
    return fig


def chart_need_score_gaps(df_gaps, n=15):
    top = df_gaps.head(n).copy()
    colours = [PRIORITY_COLOURS.get(t,C["blue"]) for t in top["priority_tier"]]
    fig = go.Figure(go.Bar(
        x=top["need_score"],
        y=top["country"]+" · "+top["region"],
        orientation="h",
        marker_color=colours, marker_line_color=C["card"], marker_line_width=1,
        text=top["need_score"].apply(lambda v:f"{v:.0f}"),
        textposition="outside", textfont=dict(size=10,family="IBM Plex Mono",color=C["text_m"]),
    ))
    fig.add_vline(x=50,line_dash="dash",line_color=C["text_m"],line_width=1,
        annotation_text="High need threshold",annotation_font=dict(size=9,color=C["text_m"]))
    themed(fig,f"TOP {n} UNDERSERVED REGIONS BY NEED SCORE",max(320,n*28))
    fig.update_xaxes(range=[0,105]); fig.update_yaxes(showgrid=False,tickfont=dict(size=9))
    return fig


def chart_donor_breakdown(df_prog, show_countries):
    df = df_prog[df_prog["country"].isin(show_countries)]
    pivot = df.groupby("donor")["budget_usd_M"].sum().sort_values(ascending=True)
    fig = go.Figure(go.Bar(
        x=pivot.values, y=pivot.index, orientation="h",
        marker_color=C["blue"], marker_line_color=C["card"], marker_line_width=1,
        text=pivot.values.round(1), textposition="outside",
        textfont=dict(size=9,family="IBM Plex Mono",color=C["text_m"]),
    ))
    themed(fig,"TOTAL BUDGET BY DONOR ($M)",max(300,len(pivot)*26))
    fig.update_yaxes(showgrid=False,tickfont=dict(size=10))
    fig.update_xaxes(showgrid=True,tickprefix="$")
    return fig


def chart_programs_over_time(df_prog, show_countries):
    df = df_prog[df_prog["country"].isin(show_countries)]
    by_year = df.groupby(["start_year","country"]).size().reset_index(name="count")
    fig = px.line(by_year,x="start_year",y="count",color="country",
        color_discrete_map=COUNTRY_COLOURS,markers=True,
        labels={"start_year":"Start Year","count":"Programs","country":"Country"})
    themed(fig,"NEW PROGRAMS STARTED BY YEAR",300)
    fig.update_traces(line=dict(width=2),marker=dict(size=6))
    return fig


# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════

def render_sidebar(df_prog, metrics):
    st.sidebar.markdown(f"""
    <div style="padding:6px 0 20px;border-bottom:1px solid rgba(255,255,255,.12);margin-bottom:18px;">
        <div style="font-size:.58rem;text-transform:uppercase;letter-spacing:2.5px;color:rgba(255,255,255,.38);font-weight:700;">East Africa · NGO Intelligence</div>
        <div style="font-size:.98rem;font-weight:700;color:#fff;margin-top:4px;letter-spacing:-.3px;line-height:1.3;">NGO Impact<br>Footprint</div>
        <div style="margin-top:10px;background:rgba(245,166,35,.12);border:1px solid rgba(245,166,35,.25);border-radius:5px;padding:7px 9px;">
            <div style="font-size:.55rem;text-transform:uppercase;letter-spacing:1px;color:rgba(245,166,35,.7);font-weight:700;">Coverage</div>
            <div style="font-size:.68rem;color:#F5A623;font-weight:600;margin-top:1px;">6 Countries · {len(df_prog):,} Programs</div>
        </div>
    </div>""", unsafe_allow_html=True)

    st.sidebar.markdown("**Map Settings**")
    map_metric = st.sidebar.selectbox("Choropleth Metric",
        ["total_budget_usd_M","total_beneficiaries","n_programs","avg_impact_score","coverage_pct"],
        format_func=lambda x:{"total_budget_usd_M":"Total Budget ($M)","total_beneficiaries":"Total Beneficiaries",
            "n_programs":"Number of Programs","avg_impact_score":"Avg Impact Score","coverage_pct":"Coverage %"}[x])

    show_countries = st.sidebar.multiselect("Countries",list(COUNTRIES_DATA.keys()),default=list(COUNTRIES_DATA.keys()))
    show_sectors   = st.sidebar.multiselect("Sectors",SECTORS,default=SECTORS)
    show_status    = st.sidebar.multiselect("Status",STATUS_OPTIONS,default=["Active"])

    st.sidebar.markdown(f"""
    <div style="border-top:1px solid rgba(255,255,255,.1);margin-top:22px;padding-top:16px;">
        <div style="font-size:.58rem;text-transform:uppercase;letter-spacing:1.5px;color:rgba(255,255,255,.38);font-weight:700;margin-bottom:10px;">Platform Info</div>
        {"".join([f'<div style="display:flex;justify-content:space-between;padding:4px 0;border-bottom:1px solid rgba(255,255,255,.07)"><span style="font-size:.62rem;color:rgba(255,255,255,.38)">{k}</span><span style="font-size:.64rem;font-weight:600;color:#fff;font-family:IBM Plex Mono">{v}</span></div>' for k,v in [("Countries","6"),("Sectors","10"),("NGOs",str(df_prog["ngo_id"].nunique())),("Donors","12"),("SDGs","10")]])}
    </div>""", unsafe_allow_html=True)

    return map_metric, show_countries, show_sectors, show_status


# ══════════════════════════════════════════════════════════════════════════════
# KPIs
# ══════════════════════════════════════════════════════════════════════════════

def render_kpis(df_prog, metrics, show_countries):
    df = df_prog[df_prog["country"].isin(show_countries)]
    active = df[df["status"]=="Active"]
    total_budget = df["budget_usd_M"].sum()
    total_benef  = df["beneficiaries"].sum()
    n_ngos       = df["ngo_id"].nunique()
    avg_impact   = df["impact_score"].mean()
    n_programs   = len(df)

    c1,c2,c3,c4,c5,c6 = st.columns(6)
    kpis = [
        (c1, f"{n_programs:,}",          "Programs",           f"{len(active):,} active","blue"),
        (c2, f"{n_ngos}",                "NGOs Active",        f"Across {len(show_countries)} countries","teal"),
        (c3, f"${total_budget:.0f}M",    "Total Budget",       f"${active['budget_usd_M'].sum():.0f}M active","grn"),
        (c4, f"{total_benef/1e6:.1f}M",  "Beneficiaries",      "Cumulative across programs","oran"),
        (c5, f"{avg_impact:.0f}",        "Avg Impact Score",   "0–100 composite index","warn"),
        (c6, f"{df['sector'].nunique()}", "Sectors Covered",    f"{len(SECTORS)-df['sector'].nunique()} gaps","red"),
    ]
    for col,val,lbl,sub,cls in kpis:
        with col:
            st.markdown(f"""<div class="kpi {cls}"><div class="kpi-lbl">{lbl}</div><div class="kpi-val">{val}</div><div class="kpi-sub">{sub}</div></div>""",unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# GAP ANALYSIS PANEL
# ══════════════════════════════════════════════════════════════════════════════

def render_gap_panel(df_gaps, show_countries):
    top = df_gaps[df_gaps["country"].isin(show_countries)].head(10)
    for _, row in top.iterrows():
        col   = PRIORITY_COLOURS.get(row["priority_tier"],C["blue"])
        badge = {"Critical":"b-c","High":"b-h","Moderate":"b-m","Low":"b-l"}.get(row["priority_tier"],"b-l")
        missing = ", ".join(row["recommended_sectors"]) if row["recommended_sectors"] else "None identified"
        present = ", ".join(row["sectors_present"][:4]) + ("…" if len(row["sectors_present"])>4 else "") if row["sectors_present"] else "None"
        st.markdown(f"""<div class="gap-card" style="border-top:4px solid {col};">
            <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:8px;">
                <div>
                    <div style="font-size:.62rem;font-family:'IBM Plex Mono';color:{C['text_m']};margin-bottom:3px;">{row['country']}</div>
                    <div style="font-size:.92rem;font-weight:700;color:{C['primary']}">{row['region']}</div>
                </div>
                <div style="text-align:right;">
                    <div style="font-size:1.6rem;font-weight:700;font-family:'IBM Plex Mono';color:{col};letter-spacing:-1px">{row['need_score']:.0f}</div>
                    <span class="badge {badge}">{row['priority_tier']}</span>
                </div>
            </div>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:10px;">
                <div style="background:{C['canvas']};border:1px solid {C['border']};border-radius:6px;padding:8px 10px;">
                    <div style="font-size:.58rem;text-transform:uppercase;letter-spacing:1px;color:{C['text_m']};font-weight:700;margin-bottom:3px">Active Programs</div>
                    <div style="font-size:1.1rem;font-weight:700;font-family:'IBM Plex Mono';color:{C['primary']}">{row['n_programs']}</div>
                </div>
                <div style="background:{C['canvas']};border:1px solid {C['border']};border-radius:6px;padding:8px 10px;">
                    <div style="font-size:.58rem;text-transform:uppercase;letter-spacing:1px;color:{C['text_m']};font-weight:700;margin-bottom:3px">Total Budget</div>
                    <div style="font-size:1.1rem;font-weight:700;font-family:'IBM Plex Mono';color:{C['primary']}">${row['total_budget_usd_M']:.1f}M</div>
                </div>
            </div>
            <div style="margin-top:10px;font-size:.78rem;color:{C['text_b']}">
                <b>Sectors present:</b> <span style="color:{C['text_m']}">{present}</span>
            </div>
            <div style="margin-top:4px;font-size:.78rem;color:{C['text_b']}">
                <b>Recommended additions:</b> <span style="color:{C['danger']}">{missing}</span>
            </div>
        </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# COUNTRY DEEP-DIVE
# ══════════════════════════════════════════════════════════════════════════════

def render_country_deepdive(df_prog, metrics, country):
    m  = metrics.get(country, {})
    cd = COUNTRIES_DATA.get(country, {})
    c_col = COUNTRY_COLOURS.get(country, C["blue"])

    st.markdown(f"""<div style="background:{C['card']};border:1px solid {C['border']};border-radius:10px;
        padding:20px 24px;border-top:4px solid {c_col};box-shadow:0 2px 10px {C['shadow']};margin-bottom:16px;">
        <div style="display:flex;justify-content:space-between;align-items:flex-start;">
            <div>
                <div style="font-size:.6rem;text-transform:uppercase;letter-spacing:2px;color:{C['text_m']};font-weight:700;margin-bottom:5px">Country Profile</div>
                <div style="font-size:1.5rem;font-weight:700;color:{C['primary']};letter-spacing:-.4px">{country}</div>
                <div style="font-size:.82rem;color:{C['text_m']};margin-top:4px">Capital: {cd.get('capital','—')} · ISO: {cd.get('iso','—')} · Pop: {cd.get('population',0)/1e6:.0f}M</div>
            </div>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;text-align:center;">
                <div style="background:{C['canvas']};border:1px solid {C['border']};border-radius:6px;padding:8px 12px">
                    <div style="font-size:1.2rem;font-weight:700;font-family:'IBM Plex Mono';color:{c_col}">{cd.get('hdi',0):.3f}</div>
                    <div style="font-size:.6rem;text-transform:uppercase;letter-spacing:.8px;color:{C['text_m']};font-weight:700">HDI</div>
                </div>
                <div style="background:{C['canvas']};border:1px solid {C['border']};border-radius:6px;padding:8px 12px">
                    <div style="font-size:1.2rem;font-weight:700;font-family:'IBM Plex Mono';color:{C['danger']}">{cd.get('poverty_pct',0):.1f}%</div>
                    <div style="font-size:.6rem;text-transform:uppercase;letter-spacing:.8px;color:{C['text_m']};font-weight:700">Poverty</div>
                </div>
            </div>
        </div>
    </div>""", unsafe_allow_html=True)

    mc1,mc2,mc3,mc4 = st.columns(4)
    kpis2 = [
        (mc1,f"{m.get('n_programs',0)}","Programs",""),
        (mc2,f"{m.get('n_ngos',0)}","NGOs",""),
        (mc3,f"${m.get('total_budget_usd_M',0):.1f}M","Budget",""),
        (mc4,f"{m.get('total_beneficiaries',0)/1000:.0f}K","Beneficiaries",""),
    ]
    for col,val,lbl,sub in kpis2:
        with col:
            st.markdown(f"""<div style="background:{C['card']};border:1px solid {C['border']};border-radius:8px;padding:12px 14px;text-align:center;box-shadow:0 1px 4px {C['shadow']}">
                <div style="font-size:1.3rem;font-weight:700;font-family:'IBM Plex Mono';color:{c_col}">{val}</div>
                <div style="font-size:.62rem;text-transform:uppercase;letter-spacing:.9px;color:{C['text_m']};margin-top:3px;font-weight:700">{lbl}</div>
            </div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
    cp = df_prog[df_prog["country"]==country]
    if len(cp) > 0:
        sec_cnt = Counter(cp["sector"])
        c1,c2 = st.columns(2)
        with c1:
            fig = go.Figure(go.Bar(
                x=list(sec_cnt.values()), y=list(sec_cnt.keys()), orientation="h",
                marker_color=[SECTOR_COLOURS.get(s,C["blue"]) for s in sec_cnt.keys()],
                marker_line_color=C["card"],marker_line_width=1,
                text=list(sec_cnt.values()),textposition="outside",
                textfont=dict(size=10,family="IBM Plex Mono")))
            themed(fig,f"PROGRAMS BY SECTOR — {country}",300)
            fig.update_yaxes(showgrid=False,tickfont=dict(size=10))
            st.plotly_chart(fig,use_container_width=True)
        with c2:
            status_cnt = Counter(cp["status"])
            vals_s = [status_cnt.get(s,0) for s in STATUS_OPTIONS]
            fig2 = go.Figure(go.Bar(x=STATUS_OPTIONS,y=vals_s,
                marker_color=[STATUS_COLOURS.get(s,C["blue"]) for s in STATUS_OPTIONS],
                marker_line_color=C["card"],marker_line_width=2,
                text=vals_s,textposition="outside",textfont=dict(size=11,family="IBM Plex Mono"),width=0.55))
            themed(fig2,f"PROGRAM STATUS — {country}",300)
            fig2.update_xaxes(showgrid=False); fig2.update_yaxes(showgrid=True)
            st.plotly_chart(fig2,use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════════════════════════════════════════

def main():
    df_prog, df_gaps, metrics, df_ngos = build_data()
    map_metric, show_countries, show_sectors, show_status = render_sidebar(df_prog, metrics)

    n_countries = len(COUNTRIES_DATA)
    total_budget= df_prog["budget_usd_M"].sum()

    st.markdown(f"""<div class="ph">
        <div>
            <div class="ph-ey">East Africa · NGO Intelligence Platform</div>
            <div class="ph-title">NGO Impact Footprint</div>
            <div class="ph-sub">
                Choropleth mapping of NGO program coverage and impact across {n_countries} East African countries ·
                Donor reporting and strategic gap analysis for underserved regions
            </div>
        </div>
        <div style="text-align:right;">
            <div><span class="tag a">● Live Dashboard</span></div>
            <div style="margin-top:5px;">
                <span class="tag">{n_countries} Countries</span>
                <span class="tag">{len(df_prog):,} Programs</span>
                <span class="tag">GeoPandas · Plotly</span>
                <span class="tag">${total_budget:.0f}M Tracked</span>
            </div>
        </div></div>""", unsafe_allow_html=True)

    render_kpis(df_prog, metrics, show_countries)
    st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)

    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "  🗺️  Coverage Map  ",
        "  📊  Portfolio Overview  ",
        "  🔴  Gap Analysis  ",
        "  🌍  Country Deep-Dive  ",
        "  📈  Donor Intelligence  ",
        "  📋  Program Register  ",
    ])

    with tab1:
        mc1,mc2 = st.columns([3,1])
        with mc1:
            m = build_map(df_prog, metrics, map_metric, show_sectors, show_status, show_countries)
            st_folium(m, width="100%", height=580)
        with mc2:
            st.markdown(f'<div class="sec"><span class="dot" style="background:{C["primary"]}"></span>Country Summary</div>', unsafe_allow_html=True)
            for country in show_countries:
                m_info = metrics.get(country,{})
                c_col  = COUNTRY_COLOURS.get(country,C["blue"])
                st.markdown(f"""<div style="display:flex;justify-content:space-between;align-items:center;padding:7px 0;border-bottom:1px solid {C['border']}">
                    <div style="display:flex;align-items:center;gap:8px">
                        <div style="width:8px;height:8px;border-radius:50%;background:{c_col};flex-shrink:0"></div>
                        <span style="font-size:.78rem;color:{C['text_b']};font-weight:500">{country}</span>
                    </div>
                    <span style="font-size:.72rem;font-family:'IBM Plex Mono';color:{C['text_m']}">{m_info.get('n_programs',0)} prg</span>
                </div>""", unsafe_allow_html=True)

            st.markdown(f"""<div style="background:{C['canvas']};border:1px solid {C['border']};border-radius:6px;padding:10px 12px;margin-top:12px">
                <div style="font-size:.6rem;text-transform:uppercase;letter-spacing:1px;color:{C['text_m']};font-weight:700;margin-bottom:5px">Showing</div>
                <div style="font-size:1rem;font-weight:700;font-family:'IBM Plex Mono';color:{C['primary']}">{sum(1 for s in show_status)}</div>
                <div style="font-size:.65rem;color:{C['text_m']};margin-top:2px">{", ".join(show_status)}</div>
            </div>""", unsafe_allow_html=True)

    with tab2:
        c1,c2 = st.columns(2)
        with c1: st.plotly_chart(chart_budget_by_country(metrics), use_container_width=True)
        with c2: st.plotly_chart(chart_beneficiaries_by_country(metrics), use_container_width=True)
        c3,c4 = st.columns(2)
        with c3: st.plotly_chart(chart_sector_breakdown(df_prog, show_countries), use_container_width=True)
        with c4: st.plotly_chart(chart_status_distribution(df_prog, show_countries), use_container_width=True)
        st.plotly_chart(chart_sector_by_country(df_prog, show_countries), use_container_width=True)
        st.plotly_chart(chart_impact_vs_budget(df_prog, show_countries), use_container_width=True)

    with tab3:
        st.markdown(f'<div class="sec"><span class="dot" style="background:{C["danger"]}"></span>Need Score Ranking — Underserved Regions</div>', unsafe_allow_html=True)
        st.plotly_chart(chart_need_score_gaps(df_gaps[df_gaps["country"].isin(show_countries)]), use_container_width=True)
        st.markdown(f'<div class="sec"><span class="dot" style="background:{C["accent"]}"></span>Top 10 Priority Regions for Intervention</div>', unsafe_allow_html=True)
        render_gap_panel(df_gaps, show_countries)

    with tab4:
        country_sel = st.selectbox("Select country", show_countries if show_countries else list(COUNTRIES_DATA.keys()))
        render_country_deepdive(df_prog, metrics, country_sel)
        st.plotly_chart(chart_hdi_vs_coverage(metrics), use_container_width=True)
        st.plotly_chart(chart_programs_over_time(df_prog, show_countries), use_container_width=True)

    with tab5:
        st.plotly_chart(chart_donor_breakdown(df_prog, show_countries), use_container_width=True)
        c1,c2 = st.columns(2)
        with c1:
            sdg_all = []
            for sdgs in df_prog[df_prog["country"].isin(show_countries)]["sdg_alignment"]:
                if isinstance(sdgs, list): sdg_all.extend(sdgs)
            sdg_cnt = Counter(sdg_all)
            sdg_df  = pd.DataFrame(sdg_cnt.items(),columns=["SDG","Count"]).sort_values("SDG")
            fig_sdg = go.Figure(go.Bar(x=sdg_df["SDG"],y=sdg_df["Count"],
                marker_color=C["blue"],opacity=0.82,
                text=sdg_df["Count"],textposition="outside",
                textfont=dict(size=10,family="IBM Plex Mono",color=C["text_m"]),width=0.6))
            themed(fig_sdg,"SDG ALIGNMENT ACROSS ALL PROGRAMS",300)
            fig_sdg.update_xaxes(showgrid=False,tickangle=-20)
            st.plotly_chart(fig_sdg,use_container_width=True)
        with c2:
            ngo_budget = df_ngos[["name","annual_budget_usd_M"]].sort_values("annual_budget_usd_M",ascending=False).head(12)
            fig_ngo = go.Figure(go.Bar(
                x=ngo_budget["annual_budget_usd_M"],y=ngo_budget["name"],orientation="h",
                marker_color=C["primary"],opacity=0.8,
                text=ngo_budget["annual_budget_usd_M"].apply(lambda v:f"${v:.0f}M"),
                textposition="outside",textfont=dict(size=9,family="IBM Plex Mono",color=C["text_m"])))
            themed(fig_ngo,"TOP NGOs BY ANNUAL BUDGET",300)
            fig_ngo.update_yaxes(showgrid=False,tickfont=dict(size=9))
            st.plotly_chart(fig_ngo,use_container_width=True)

    with tab6:
        st.markdown(f'<div class="sec"><span class="dot" style="background:{C["primary"]}"></span>Program Register</div>', unsafe_allow_html=True)
        df_disp = df_prog[df_prog["country"].isin(show_countries)].copy()
        fc1,fc2,fc3,fc4 = st.columns(4)
        with fc1: f_country = st.selectbox("Country",["All"]+sorted(df_disp["country"].unique()))
        with fc2: f_sector  = st.selectbox("Sector",["All"]+sorted(df_disp["sector"].unique()))
        with fc3: f_status  = st.selectbox("Status",["All"]+STATUS_OPTIONS)
        with fc4: f_donor   = st.selectbox("Donor",["All"]+sorted(df_disp["donor"].unique()))

        mask = pd.Series([True]*len(df_disp), index=df_disp.index)
        if f_country!="All": mask &= df_disp["country"]==f_country
        if f_sector!="All":  mask &= df_disp["sector"]==f_sector
        if f_status!="All":  mask &= df_disp["status"]==f_status
        if f_donor!="All":   mask &= df_disp["donor"]==f_donor
        fil = df_disp[mask][["program_id","ngo_name","title","country","region","sector","budget_usd_M","beneficiaries","status","impact_score","start_year","end_year","donor"]].reset_index(drop=True)
        fil.columns=["ID","NGO","Title","Country","Region","Sector","Budget ($M)","Beneficiaries","Status","Impact","Start","End","Donor"]
        st.dataframe(fil, use_container_width=True, hide_index=True, height=500)
        st.markdown(f'<div style="font-size:.72rem;color:{C["text_m"]};margin-top:8px">Showing {len(fil):,} of {len(df_disp):,} programs</div>',unsafe_allow_html=True)


if __name__ == "__main__":
    main()
