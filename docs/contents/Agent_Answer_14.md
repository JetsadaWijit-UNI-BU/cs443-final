# Agent Answer 14

Inspected every uploaded file and renamed them to `{year}_{content}` names, grouped by source into `data/raw/kaggle/` and `data/raw/mots/`. Added `data/raw/README.md` mapping each new name to its original name and content.

With the MOTS monthly files for 2024, 2025 and 2026 (January to October), the province by month data now runs from January 2019 to October 2026: 94 months x 77 provinces x 2 visitor types = about 14,476 fact rows. The quarterly regional, inbound and outbound files are extra context and are not needed for the main fact table.
