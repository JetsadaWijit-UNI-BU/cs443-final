# Agent Answer 39

On branch `docs/wiki`, added a human documentation wiki with one topic per page. File names use underscores instead of dashes, following the repository naming rule:

| Page | Topic |
|---|---|
| `wiki/README.md` | Wiki index |
| `wiki/getting_started/installation.md` | Python version, clone, packages |
| `wiki/getting_started/notebook.md` | Run All locally or on Google Colab, where outputs go |
| `wiki/getting_started/command_line.md` | Module commands in order (moved from the README "Getting Started") |
| `wiki/repository/structure.md` | Folder and file table (moved from the README "Repository Structure") |
| `wiki/data/sources.md` | Raw sources, formats, coverage and source of truth rules |
| `wiki/data/weather_download.md` | How to fetch the missing Open Meteo data and rebuild |
| `wiki/warehouse/pipeline_steps.md` | The 10 steps, their code and the tables they write |
| `wiki/warehouse/star_schema.md` | Facts, grain and dimensions in short, linking to `design/` |
| `wiki/warehouse/querying.md` | Open the SQLite warehouse, where to start, an example query, CSV exports |
| `wiki/dashboard/usage.md` | Open the dashboard, filters, charts, rebuild |
| `wiki/usage_log/browsing.md` | View the AI usage log in a browser |

The root `README.md` now has only a summary of the project contents, a table linking every wiki page, and the license. `.agents/project_layout.md` describes the wiki layout and the README rule. Every relative link was checked to point to an existing file.
