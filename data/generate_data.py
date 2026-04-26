"""
East Africa NGO Impact Footprint
==================================
Synthetic Data Generator

Generates realistic NGO program data across 6 East African countries:
Kenya, Tanzania, Uganda, Rwanda, Ethiopia, South Sudan

Outputs:
  - ngos.json            — 85 NGOs with profiles
  - programs.json        — 420 programs with location, sector, budget, beneficiaries
  - country_metrics.json — Aggregate country-level impact metrics
  - gap_analysis.json    — Underserved region scoring

Run:
    python data/generate_data.py
"""

from __future__ import annotations

import json
import random
from pathlib import Path

import numpy as np

SEED = 42
np.random.seed(SEED)
random.seed(SEED)

OUT = Path(__file__).parent

# ── Country definitions ────────────────────────────────────────────────────────
COUNTRIES = {
    "Kenya": {
        "iso": "KEN", "capital": "Nairobi",
        "centroid": [37.9062, 0.0236], "population": 54_000_000,
        "regions": ["Nairobi","Coast","Central","Rift Valley","Western",
                    "Nyanza","Eastern","North Eastern"],
        "hdi": 0.601, "gini": 40.8, "poverty_pct": 36.1,
    },
    "Tanzania": {
        "iso": "TZA", "capital": "Dodoma",
        "centroid": [34.8888, -6.3690], "population": 63_000_000,
        "regions": ["Dar es Salaam","Mwanza","Dodoma","Arusha","Mbeya",
                    "Morogoro","Tanga","Zanzibar"],
        "hdi": 0.549, "gini": 37.8, "poverty_pct": 26.4,
    },
    "Uganda": {
        "iso": "UGA", "capital": "Kampala",
        "centroid": [32.2903, 1.3733], "population": 48_000_000,
        "regions": ["Central","Eastern","Northern","Western","Kampala"],
        "hdi": 0.544, "gini": 42.8, "poverty_pct": 21.4,
    },
    "Rwanda": {
        "iso": "RWA", "capital": "Kigali",
        "centroid": [29.8739, -1.9403], "population": 14_000_000,
        "regions": ["Kigali","Northern","Southern","Eastern","Western"],
        "hdi": 0.534, "gini": 43.7, "poverty_pct": 38.2,
    },
    "Ethiopia": {
        "iso": "ETH", "capital": "Addis Ababa",
        "centroid": [40.4897, 9.1450], "population": 120_000_000,
        "regions": ["Addis Ababa","Oromia","Amhara","SNNPR","Tigray",
                    "Somali","Afar","Benishangul-Gumuz"],
        "hdi": 0.498, "gini": 35.0, "poverty_pct": 23.5,
    },
    "South Sudan": {
        "iso": "SSD", "capital": "Juba",
        "centroid": [31.3070, 6.8770], "population": 11_000_000,
        "regions": ["Central Equatoria","Western Equatoria","Eastern Equatoria",
                    "Jonglei","Upper Nile","Unity","Warrap","Northern Bahr el Ghazal"],
        "hdi": 0.385, "gini": 44.1, "poverty_pct": 82.3,
    },
}

SECTORS = [
    "Health", "Education", "WASH", "Food Security",
    "Livelihoods", "Protection", "Gender & Inclusion",
    "Nutrition", "Climate & Environment", "Governance",
]

SECTOR_WEIGHTS = {
    "Kenya"      : [0.20,0.18,0.12,0.10,0.12,0.08,0.08,0.06,0.04,0.02],
    "Tanzania"   : [0.18,0.20,0.14,0.12,0.10,0.07,0.06,0.07,0.04,0.02],
    "Uganda"     : [0.22,0.16,0.13,0.11,0.09,0.10,0.07,0.06,0.04,0.02],
    "Rwanda"     : [0.16,0.22,0.11,0.09,0.13,0.08,0.09,0.05,0.05,0.02],
    "Ethiopia"   : [0.15,0.14,0.10,0.20,0.09,0.12,0.06,0.10,0.03,0.01],
    "South Sudan": [0.18,0.10,0.14,0.22,0.06,0.18,0.05,0.05,0.01,0.01],
}

NGO_NAMES = [
    "ActionAid","Save the Children","Oxfam","CARE International",
    "World Vision","Plan International","Mercy Corps","IRC",
    "MSF","UNHCR","WFP","UNICEF","WHO","FAO","UNDP",
    "Catholic Relief Services","Lutheran World Federation",
    "Norwegian Refugee Council","Danish Refugee Council",
    "Tearfund","Concern Worldwide","Christian Aid",
    "ChildFund","Heifer International","TechnoServe",
    "One Acre Fund","Amref Health Africa","Alive & Thrive",
    "Living Goods","IntraHealth","Jhpiego","PSI","FHI 360",
    "Pathfinder International","EngenderHealth",
    "WaterAid","Water.org","WASH Alliance",
    "GIZ","USAID-implementing partners","EU Aid Volunteers",
    "Solidarités International","ACF","Première Urgence",
    "Triangle GH","INTERSOS","ACTED","DRC",
    "Handicap International","Light for the World",
    "Sightsavers","CBM Global",
    "Environment for Development","IUCN","WWF",
    "SNV","SWISSAID","Helvetas",
    "BRAC","Self Help Africa","Send a Cow",
    "Farm Africa","Vi Agroforestry","ICRAF",
    "Africa Lead","Banyan Global","DAI Global",
    "Development Alternatives Inc","Nathan Associates",
    "RTI International","Palladium","Chemonics",
    "Management Systems International","Social Impact",
    "GOAL","Trocaire","Trócaire","Medair",
    "All We Can","ZOA","People in Need",
    "Caritas","Diakonia","ADRA","World Relief",
    "African Women's Development Fund",
    "East African Community Secretariat",
    "Aga Khan Foundation","Aga Khan Health Services",
]

STATUS_OPTIONS = ["Active","Completed","Pipeline","On Hold"]
STATUS_WEIGHTS = [0.65, 0.20, 0.10, 0.05]

def generate_ngos() -> list:
    ngos = []
    for i, name in enumerate(NGO_NAMES[:85]):
        rng = np.random.default_rng(i * 13)
        ngos.append({
            "ngo_id"        : f"NGO-{i+1:03d}",
            "name"          : name,
            "type"          : random.choice(["International NGO","UN Agency",
                                             "National NGO","Bilateral Donor-Funded",
                                             "Foundation","Social Enterprise"]),
            "hq_country"    : random.choice(["USA","UK","France","Germany",
                                             "Switzerland","Kenya","Netherlands","Canada"]),
            "founding_year" : int(rng.integers(1945, 2015)),
            "annual_budget_usd_M": round(float(rng.uniform(0.5, 280.0)), 1),
            "staff_count"   : int(rng.integers(10, 4500)),
            "countries_active": random.sample(list(COUNTRIES.keys()),
                                              k=int(rng.integers(1, 7))),
            "primary_sector": random.choice(SECTORS),
            "website"       : f"www.{name.lower().replace(' ','-').replace('&','and')}.org",
        })
    return ngos


def generate_programs(ngos: list) -> list:
    programs = []
    pid = 1
    for ngo in ngos:
        n_programs = int(np.random.randint(2, 9))
        for _ in range(n_programs):
            rng = np.random.default_rng(pid * 7)
            country = random.choice(ngo["countries_active"])
            c_info  = COUNTRIES[country]
            region  = random.choice(c_info["regions"])
            sector  = np.random.choice(SECTORS,
                        p=SECTOR_WEIGHTS[country])
            # Geo: jitter around country centroid
            lat = c_info["centroid"][1] + float(rng.uniform(-3.5, 3.5))
            lon = c_info["centroid"][0] + float(rng.uniform(-3.5, 3.5))

            start_yr = int(rng.integers(2015, 2025))
            duration = int(rng.integers(1, 5))
            budget   = round(float(rng.uniform(0.05, 12.0)), 2)
            benef    = int(rng.integers(500, 250_000))
            status   = np.random.choice(STATUS_OPTIONS, p=STATUS_WEIGHTS)

            # Impact score: composite of coverage, budget efficiency, completion
            budget_eff  = min(100, benef / (budget * 1000) * 10)
            scale_score = min(100, benef / 2500)
            impact      = round(0.5*budget_eff + 0.3*scale_score +
                                0.2*(100 - c_info["poverty_pct"]), 1)
            impact      = max(5.0, min(99.0, impact))

            # Gap score for region (higher = more underserved)
            gap = round(100 - c_info["hdi"]*100 + rng.uniform(-10, 10), 1)
            gap = max(5.0, min(99.0, gap))

            programs.append({
                "program_id"      : f"PRG-{pid:04d}",
                "ngo_id"          : ngo["ngo_id"],
                "ngo_name"        : ngo["name"],
                "title"           : f"{sector} Programme — {region}",
                "country"         : country,
                "region"          : region,
                "sector"          : sector,
                "latitude"        : round(lat, 4),
                "longitude"       : round(lon, 4),
                "start_year"      : start_yr,
                "end_year"        : start_yr + duration,
                "budget_usd_M"    : budget,
                "beneficiaries"   : benef,
                "status"          : status,
                "impact_score"    : impact,
                "gap_score"       : gap,
                "sdg_alignment"   : random.sample(
                    ["SDG 1","SDG 2","SDG 3","SDG 4","SDG 5",
                     "SDG 6","SDG 8","SDG 10","SDG 13","SDG 16"],
                    k=int(rng.integers(1, 4))
                ),
                "donor"           : random.choice(
                    ["USAID","FCDO","EU","ECHO","GIZ","Gates Foundation",
                     "DFAT","Sida","NORAD","AFD","World Bank","Private"]
                ),
            })
            pid += 1
    return programs


def generate_country_metrics(programs: list) -> dict:
    metrics = {}
    for country, info in COUNTRIES.items():
        cp = [p for p in programs if p["country"] == country]
        if not cp:
            continue
        active = [p for p in cp if p["status"] == "Active"]
        metrics[country] = {
            "country"            : country,
            "iso"                : info["iso"],
            "population"         : info["population"],
            "hdi"                : info["hdi"],
            "poverty_pct"        : info["poverty_pct"],
            "gini"               : info["gini"],
            "n_programs"         : len(cp),
            "n_active_programs"  : len(active),
            "n_ngos"             : len(set(p["ngo_id"] for p in cp)),
            "total_budget_usd_M" : round(sum(p["budget_usd_M"] for p in cp), 2),
            "total_beneficiaries": sum(p["beneficiaries"] for p in cp),
            "avg_impact_score"   : round(np.mean([p["impact_score"] for p in cp]), 1),
            "avg_gap_score"      : round(np.mean([p["gap_score"] for p in cp]), 1),
            "sectors_covered"    : list(set(p["sector"] for p in cp)),
            "top_sector"         : max(set(p["sector"] for p in cp),
                                       key=lambda s: sum(1 for p in cp if p["sector"]==s)),
            "budget_per_beneficiary_usd": round(
                sum(p["budget_usd_M"] for p in cp)*1_000_000 /
                max(1, sum(p["beneficiaries"] for p in cp)), 2),
            "coverage_pct"       : round(
                sum(p["beneficiaries"] for p in active) /
                info["population"] * 100, 2),
        }
    return metrics


def generate_gap_analysis(programs: list) -> list:
    gaps = []
    for country, info in COUNTRIES.items():
        for region in info["regions"]:
            rp = [p for p in programs if p["country"]==country and p["region"]==region]
            rng2 = np.random.default_rng(hash(country+region) % 10000)
            n_prog = len(rp)
            budget = sum(p["budget_usd_M"] for p in rp)
            benef  = sum(p["beneficiaries"] for p in rp)
            sectors_present = list(set(p["sector"] for p in rp))
            sectors_missing = [s for s in SECTORS if s not in sectors_present]
            # Underserved score: inverse of coverage relative to HDI
            need_score = round((1 - info["hdi"]) * 100 +
                               (10 - n_prog) * 2 +
                               float(rng2.uniform(-5, 5)), 1)
            need_score = max(5.0, min(99.0, need_score))
            gaps.append({
                "country"          : country,
                "region"           : region,
                "n_programs"       : n_prog,
                "total_budget_usd_M": round(budget, 2),
                "total_beneficiaries": benef,
                "sectors_present"  : sectors_present,
                "sectors_missing"  : sectors_missing,
                "need_score"       : need_score,
                "priority_tier"    : (
                    "Critical" if need_score >= 70 else
                    "High"     if need_score >= 50 else
                    "Moderate" if need_score >= 30 else "Low"
                ),
                "recommended_sectors": sectors_missing[:3],
            })
    return sorted(gaps, key=lambda x: -x["need_score"])


if __name__ == "__main__":
    print("Generating East Africa NGO Impact Footprint data...")
    ngos     = generate_ngos()
    programs = generate_programs(ngos)
    metrics  = generate_country_metrics(programs)
    gaps     = generate_gap_analysis(programs)

    with open(OUT/"ngos.json",            "w") as f: json.dump(ngos,     f, indent=2)
    with open(OUT/"programs.json",        "w") as f: json.dump(programs, f, indent=2)
    with open(OUT/"country_metrics.json", "w") as f: json.dump(metrics,  f, indent=2)
    with open(OUT/"gap_analysis.json",    "w") as f: json.dump(gaps,     f, indent=2)

    total_budget = sum(p["budget_usd_M"] for p in programs)
    total_benef  = sum(p["beneficiaries"] for p in programs)
    print(f"  ✓ {len(ngos)} NGOs")
    print(f"  ✓ {len(programs)} programs across {len(COUNTRIES)} countries")
    print(f"  ✓ Total budget: ${total_budget:.1f}M")
    print(f"  ✓ Total beneficiaries: {total_benef:,}")
    print(f"  ✓ Gap regions identified: {sum(1 for g in gaps if g['priority_tier']=='Critical')}")
    print(f"  Files saved → {OUT}")
