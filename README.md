Border Patrol apprehensions at the US-Mexico border fell to about 99,000 in fiscal 2026 (October 2025 to September 2026), the fewest since 1968. In fiscal 2022 there were 2.2 million, about half of them expulsions under the Title 42 public-health order. This dataset has every month of southwest border encounters since October 2018 from US Customs and Border Protection (CBP), split by Border Patrol and ports of entry, citizenship, demographic and legal authority, plus Border Patrol apprehensions for every fiscal year since 1960.

## What stands out

- **The lowest year since 1968.** Border Patrol made 98,705 apprehensions between ports of entry in fiscal 2026, fewer than in any year since 1968 (96,641). The highest years were 2022 (2.2 million), 2023 (2.0 million) and 2021 (1.7 million), counting Title 42 expulsions; before that, 2000 (1.6 million).
- **From 302,000 a month to under 8,000.** All encounters, Border Patrol and ports of entry together, peaked at 301,981 in December 2023 and fell to 7,822 in July 2025. Since then they have stayed between about 10,000 and 14,000 a month.
- **Back to Mexican single adults.** In fiscal 2026, 76% of people encountered were Mexican and 88% were single adults, against 29% Mexican and 61% single adults in fiscal 2023.
- **2.9 million expulsions under Title 42.** From March 2020 to May 2023, CBP turned people back under a public-health order instead of processing them under immigration law.

## Data

- `data/encounters-monthly.csv`: one row per month since October 2018 with total encounters, Border Patrol, Field Operations (ports of entry), Title 42 expulsions, Mexican citizens and single adults.
- `data/border-patrol-annual.csv`: Border Patrol apprehensions at the southwest border per fiscal year, 1960 to the last complete fiscal year. 1960-2018 come from CBP's sector table; 2019 on are summed from the monthly data and include Title 42 expulsions in 2020-2023.
- `data/encounters.csv`: the full monthly detail, one row per month, component (Border Patrol or Field Operations), authority (Title 8 or Title 42), encounter type, demographic and citizenship (El Salvador, Guatemala, Honduras, Mexico, Other), with the CBP file each row comes from. Combinations with no encounters are left out.
- `data/border-patrol-by-sector-1960-2018.csv`: Border Patrol apprehensions in each of the nine southwest sectors, fiscal 1960 to 2018.

## Caveats

- **Encounters are events, not people.** Someone caught twice counts twice. Title 42 expulsions carried no penalty, and CBP has reported that many people expelled under it tried again, so 2020-2023 overstate the number of people compared with other years.
- **Fiscal years, not calendar years.** CBP counts from October to September; the annual table is by fiscal year.
- **The latest months will change.** CBP revises its figures until a fiscal year closes; each fiscal year here comes from the newest CBP file that covers it.
- **Ports of entry before 2019 are not here.** The annual series from 1960 is Border Patrol only, so it leaves out people turned away at ports of entry (about 130,000 of the 980,000 encounters in fiscal 2019).
- **Citizenship is grouped by CBP** into four countries and Other; Venezuelans, Cubans, Haitians and others are all in Other.

## Source and licence

US Customs and Border Protection, [Southwest Land Border Encounters](https://www.cbp.gov/document/stats/southwest-land-border-encounters): the monthly datasets FY19-FY22, FY20-FY23, FY21-FY24, FY22-FY25, FY23-FY26 and FY24-FY27 (November 2026 release), the [data dictionary](https://www.cbp.gov/sites/default/files/assets/documents/2022-Dec/southwest-land-border-encounters-data-dictionary.pdf), and US Border Patrol, [Southwest Border Sectors: Total Illegal Alien Apprehensions by Fiscal Year, FY1960-FY2018](https://www.cbp.gov/sites/default/files/assets/documents/2019-Mar/bp-southwest-border-sector-apps-fy1960-fy2018.pdf). Retrieved 18 December 2026; copies, with the URL, release month and SHA-256 of each file, are in `archive/`.

Public domain in the United States. These are works of the US federal government, which have no copyright under [17 U.S.C. 105](https://www.law.cornell.edu/uscode/text/17/105). Please credit "US Customs and Border Protection".

Changes made here: CBP's fiscal months turned into calendar months, its labels shortened (for example "FMUA" to "Individuals in family units"; CBP renamed "UC / Single Minors" to "UAC" in 2025 and both are "Unaccompanied children" here), rows with zero encounters dropped, monthly and annual totals summed, and the 1960-2018 table read from CBP's PDF (each year's sectors add up to its total).

## Upkeep

Living, updated monthly. A GitHub Action (`.github/workflows/update.yml`) runs on the 20th of each month, after CBP's mid-month release: it reads the dataset page for new files, rebuilds `data/`, runs the data gate and commits. When the data changes it opens an issue so the figures quoted here and in the charts are updated.
