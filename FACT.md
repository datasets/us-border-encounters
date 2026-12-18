# Fact check: us-border-encounters

Claims to check: the README lede, "What stands out" and caveats, the `description` and the two `views` (titles, descriptions, labels).

Rebuild from the archive and confirm `data/` is unchanged: `python3 scripts/build.py && git diff --stat data/`.

Independent checks from the archived CBP files (not via our build): in `archive/sbo-encounters-fy24-fy27-nov.csv`, the sum of `Encounter Count` for Fiscal Year 2024, Month DEC is 301,981, for 2025 JUL 7,822; Border Patrol (Component "U.S. Border Patrol") for Fiscal Year 2026 sums to 98,705. In the sector table (`archive/bp-southwest-border-sector-apps-fy1960-fy2018.pdf`), the FY1968 total is 96,641 and FY2000 is 1,643,679. Title 42 rows across the newest file for each fiscal year sum to 2,912,200.

Claims not in the data: the licence (17 U.S.C. 105; CBP is a US federal agency); "Final statistics are available at the conclusion of each fiscal year" (CBP dataset page); repeat crossings under Title 42 (CBP has reported high repeat-encounter rates in 2021-2023, for example in its monthly operational updates).
