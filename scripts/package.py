"""Write datapackage.json (metadata only; data comes from scripts/build.py)."""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
CITIZENSHIP = ["El Salvador", "Guatemala", "Honduras", "Mexico", "Other"]
DEMOGRAPHICS = ["Accompanied minors", "Individuals in family units", "Single adults", "Unaccompanied children"]
F = lambda name, type_, desc, **kw: {"name": name, "type": type_, "description": desc, **kw}
month = F("month", "yearmonth", "Calendar month of the encounter (YYYY-MM).")
fy = F("fiscal_year", "integer", "US federal fiscal year, October to September (fiscal 2026 runs from October 2025 to September 2026).")
pkg = {
    "name": "us-border-encounters",
    "title": "US Southwest Border Encounters",
    "description": "Border Patrol apprehensions at the US-Mexico border fell to about 99,000 in fiscal 2026, the lowest since 1968, from 2.2 million in 2022 (half of them Title 42 expulsions). Monthly encounters by Border Patrol and at ports of entry since October 2018, by citizenship, demographic and legal authority, from US Customs and Border Protection, plus Border Patrol apprehensions by fiscal year since 1960. Updated monthly.",
    "status": "monitored",
    "version": "2026.12.0",
    "keywords": [
        "southwest border encounters", "US Mexico border crossings by month", "border apprehensions by year",
        "CBP encounters data", "Border Patrol apprehensions since 1960", "illegal border crossings statistics",
        "Title 42 expulsions", "migrant encounters by country", "unaccompanied children at the border",
        "family units border", "border crossings 2025 2026", "Office of Field Operations inadmissibles",
    ],
    "licenses": [{
        "name": "US-PD",
        "title": "Public domain in the United States: a work of the US federal government (US Customs and Border Protection), not subject to copyright under 17 U.S.C. 105",
        "path": "https://www.law.cornell.edu/uscode/text/17/105",
    }],
    "sources": [
        {"title": "US Customs and Border Protection, Southwest Land Border Encounters (monthly datasets FY19-FY22 to FY24-FY27)",
         "path": "https://www.cbp.gov/document/stats/southwest-land-border-encounters"},
        {"title": "CBP, Southwest Land Border Encounters Data Dictionary",
         "path": "https://www.cbp.gov/sites/default/files/assets/documents/2022-Dec/southwest-land-border-encounters-data-dictionary.pdf"},
        {"title": "US Border Patrol, Southwest Border Sectors: Total Illegal Alien Apprehensions by Fiscal Year (FY1960-FY2018)",
         "path": "https://www.cbp.gov/sites/default/files/assets/documents/2019-Mar/bp-southwest-border-sector-apps-fy1960-fy2018.pdf"},
    ],
    "upkeep": {
        "mode": "living", "refresh": "monthly", "workflow": ".github/workflows/update.yml", "maxLagDays": 75,
        "gate": {"resources": {
            "encounters-monthly": {"key": "month", "dateField": "month", "maxKeyLoss": 0, "minRows": 98},
            "border-patrol-annual": {"key": "fiscal_year", "dateField": "fiscal_year", "maxKeyLoss": 0, "minRows": 67},
        }},
    },
    "resources": [
        {
            "path": "data/encounters-monthly.csv", "name": "encounters-monthly",
            "title": "Southwest border encounters per month since October 2018",
            "mediatype": "text/csv", "encoding": "utf-8",
            "schema": {"fields": [
                month, fy,
                F("encounters", "integer", "All southwest land border encounters: Border Patrol apprehensions and expulsions between ports of entry plus Field Operations inadmissibles and expulsions at ports of entry."),
                F("border_patrol", "integer", "Border Patrol encounters between ports of entry (Title 8 apprehensions plus Title 42 expulsions)."),
                F("field_operations", "integer", "Office of Field Operations encounters at ports of entry (Title 8 inadmissibles plus Title 42 expulsions)."),
                F("title_42_expulsions", "integer", "Of all encounters, expulsions under the Title 42 public-health order (March 2020 to May 2023)."),
                F("mexico", "integer", "Of all encounters, Mexican citizens."),
                F("single_adults", "integer", "Of all encounters, single adults."),
            ], "primaryKey": ["month"]},
        },
        {
            "path": "data/border-patrol-annual.csv", "name": "border-patrol-annual",
            "title": "Border Patrol apprehensions at the southwest border by fiscal year since 1960",
            "mediatype": "text/csv", "encoding": "utf-8",
            "schema": {"fields": [
                fy,
                F("border_patrol", "integer", "Border Patrol apprehensions at the southwest border in the fiscal year; from fiscal 2020 to 2023 including Title 42 expulsions. Complete fiscal years only."),
                F("basis", "string", "Where the figure comes from: CBP's sector table (1960-2018) or the sum of the monthly dataset (2019 on).",
                  constraints={"enum": ["Apprehensions (CBP sector table)", "Title 8 apprehensions plus Title 42 expulsions (monthly dataset)"]}),
            ], "primaryKey": ["fiscal_year"]},
        },
        {
            "path": "data/encounters.csv", "name": "encounters",
            "title": "Southwest border encounters per month by component, authority, demographic and citizenship",
            "mediatype": "text/csv", "encoding": "utf-8",
            "schema": {"fields": [
                month, fy,
                F("component", "string", "Border Patrol (between ports of entry) or Field Operations (at ports of entry).", constraints={"enum": ["Border Patrol", "Field Operations"]}),
                F("authority", "string", "Legal authority: Title 8 (immigration law) or Title 42 (the 2020-2023 public-health order).", constraints={"enum": ["Title 8", "Title 42"]}),
                F("encounter_type", "string", "Apprehensions (Border Patrol, Title 8), Inadmissibles (Field Operations, Title 8) or Expulsions (Title 42).", constraints={"enum": ["Apprehensions", "Expulsions", "Inadmissibles"]}),
                F("demographic", "string", "Single adults, individuals in family units (people, not families), unaccompanied children, or accompanied minors (Field Operations only).", constraints={"enum": DEMOGRAPHICS}),
                F("citizenship", "string", "Citizenship as CBP groups it: four countries and Other.", constraints={"enum": CITIZENSHIP}),
                F("encounters", "integer", "Number of people encountered (an encounter, not a unique person: someone caught twice counts twice).", constraints={"minimum": 1}),
                F("source_file", "string", "CBP file the row comes from (the newest release covering that fiscal year; copies in the repo's archive folder)."),
            ], "primaryKey": ["month", "component", "authority", "encounter_type", "demographic", "citizenship"]},
        },
        {
            "path": "data/border-patrol-by-sector-1960-2018.csv", "name": "border-patrol-by-sector-1960-2018",
            "title": "Border Patrol apprehensions by southwest border sector, fiscal 1960 to 2018",
            "mediatype": "text/csv", "encoding": "utf-8",
            "schema": {"fields": [fy] + [
                F(s, "integer", f"Apprehensions in the {t} sector.") for s, t in [
                    ("big_bend", "Big Bend (formerly Marfa)"), ("del_rio", "Del Rio"), ("el_centro", "El Centro"),
                    ("el_paso", "El Paso"), ("laredo", "Laredo"), ("rio_grande_valley", "Rio Grande Valley (formerly McAllen)"),
                    ("san_diego", "San Diego"), ("tucson", "Tucson"), ("yuma", "Yuma")]
            ] + [F("total", "integer", "Southwest border total (the sum of the nine sectors).")], "primaryKey": ["fiscal_year"]},
        },
    ],
    "views": [
        {
            "name": "border-patrol-since-1960",
            "title": "Border Patrol apprehensions at the Mexican border in fiscal 2026 were the lowest since 1968",
            "description": "Border Patrol apprehensions between ports of entry on the southwest border per fiscal year (October to September). About 99,000 in 2026, down from 2.2 million in 2022 and below every year since 1968. 2020-2023 include Title 42 expulsions.",
            "resourceName": "border-patrol-annual",
            "specType": "plot",
            "spec": {
                "height": 380, "marginLeft": 60,
                "x": {"tickFormat": "d", "label": "Fiscal year"},
                "y": {"grid": True, "label": "Apprehensions per year", "tickFormat": "~s"},
                "marks": [
                    {"type": "line", "x": "fiscal_year", "y": "border_patrol", "stroke": "#111827"},
                    {"type": "dot", "x": "fiscal_year", "y": "border_patrol", "fill": "#111827", "stroke": "#111827", "r": 3,
                     "filter": [{"field": "fiscal_year", "gte": 2026}]},
                    {"type": "text", "staticData": [{"fiscal_year": 2022, "v": 2206436, "label": "2022: 2.2 million"}],
                     "x": "fiscal_year", "y": "v", "text": "label", "dx": -8, "dy": -4, "textAnchor": "end"},
                    {"type": "text", "staticData": [{"fiscal_year": 2026, "v": 98705, "label": "2026: 99,000"}],
                     "x": "fiscal_year", "y": "v", "text": "label", "dx": -10, "dy": -8, "textAnchor": "end"},
                    {"type": "text", "staticData": [{"fiscal_year": 1968, "v": 96641, "label": "1968: 97,000"}],
                     "x": "fiscal_year", "y": "v", "text": "label", "dx": 0, "dy": -14, "textAnchor": "middle"},
                ],
            },
        },
        {
            "name": "monthly-encounters",
            "title": "Encounters at the southwest border fell from 302,000 in December 2023 to under 8,000 in July 2025",
            "description": "All southwest land border encounters per month (Border Patrol and ports of entry). Since then they have stayed between about 10,000 and 14,000 a month.",
            "resourceName": "encounters-monthly",
            "specType": "plot",
            "spec": {
                "height": 340, "marginLeft": 60,
                "dateFields": ["month"],
                "x": {"label": None},
                "y": {"grid": True, "label": "Encounters per month", "tickFormat": "~s"},
                "marks": [{"type": "line", "x": "month", "y": "encounters", "stroke": "#111827"}],
            },
        },
    ],
}
(ROOT / "datapackage.json").write_text(json.dumps(pkg, indent=2, ensure_ascii=False) + "\n")
