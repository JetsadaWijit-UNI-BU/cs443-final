# Agent Answer 47

On branch `docs/readme-guide` (stacked on `docs/ai-log`, which adds the guide text and the presentation pages it links):

* **Data pages:** the Kaggle URL replaces the TODO in `data/raw/README.md`, the five MOTS statistics pages are listed there, and `wiki/data/sources.md` gets a Download pages section and the reason for the Central focus. There is no file named `data.md`, so these two data pages were read as the ones meant.
* **Root README rewritten** to follow the guide section by section: group members (placeholder table for names, IDs, sections and roles), introduction with target users, why the Central Region (the owner lives in Samut Prakan), objectives and scope; business questions with a new question, measure and dimension table and the bus matrix; all sources with URL, download date, license and real or created; the 10 steps with evidence; the 14 DQ rules with rows and reasons; grain, dimensions with SCD type and reason, the SCD Type 2 example and the diagram; reconciliation (50 PASS, 3 INFO, 0 FAIL); data mart and aggregates; the 10 OLAP queries with findings; the dashboard with insights and recommendations; the galaxy schema challenge; limitations and future work; AI usage; how to run; the submission file list. Numbers come from a pipeline build on 2026-12-04.
* **Agent rules:** the root README rule in `.agents/wiki.md` and `.agents/project_layout.md` now says the README must hold everything the guide asks for (the old rule said summary only). `.agents/project_state.md` records the reason for the Central focus.

Still open for the owner: member names and roles, the MOTS license, and which MOTS page each workbook came from.
