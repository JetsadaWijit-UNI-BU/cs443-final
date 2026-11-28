# CS443 Final Project: Thai Tourism Mini Data Warehouse

Final project for **CS443 Data Warehousing** (Bangkok University, semester 1, academic year 2026). It builds a mini data warehouse from real, public Thai tourism data to help tourism executives decide where and when to focus, with the **Central Region** as the main focus and the other regions as a benchmark.

## Business Questions

1. Which Central Region provinces earn the most tourism revenue, and which grow fastest year over year?
2. How does seasonality affect hotel occupancy, and which months are high or low season?
3. Does weather or rainfall affect visitor numbers and occupancy?
4. Do long holidays and festivals really increase visitor numbers?
5. How do government promoted secondary provinces grow compared with main provinces?

## Data Sources

| Source | Format | Coverage |
|---|---|---|
| Kaggle, Thailand domestic tourism statistics (CC BY 4.0) | CSV | Jan 2019 to Feb 2023, 77 provinces |
| Ministry of Tourism and Sports, monthly tourism by province | Excel | 2023 to Oct 2026, 77 provinces |
| Thai public holidays (`holidays` package, MIT) | JSON | 2019 to 2026 |
| Open Meteo daily weather (CC BY 4.0) | JSON | 2019 to Oct 2026 (pending) |

Details, original file names and known data quality issues are in [`data/raw/README.md`](data/raw/README.md).

## Repository Structure

| Path | Content |
|---|---|
| `src/pipeline.ipynb` | End to end pipeline; open from `src/` and choose Run All |
| `src/extract/` | Scripts that download raw sources |
| `data/raw/` | Raw files exactly as downloaded |
| `docs/` | AI usage log (prompts and answers) and its web view |
| `reference/` | Assignment brief and the Data Cafe workshop used as a guideline |
| `AGENTS.md`, `.agents/` | Instructions for AI assistants working in this repository |
| `INSTRUCTION.md` | Project requirements and deadlines |

## Getting Started

```bash
pip install -r requirements.txt
python -m src.extract.fetch_holidays   # Thai public holidays
python -m src.extract.fetch_weather    # daily weather, needs internet access
```

Then open `src/pipeline.ipynb` and choose **Run All**.

To browse the AI usage log, serve the `docs/` folder with any static server, for example `python -m http.server -d docs`, and open http://localhost:8000.

## Progress

- [x] 1. Business requirements
- [ ] 2. Source profiling
- [ ] 3. Extract to staging
- [ ] 4. Transform and data quality
- [ ] 5. Dimensional design
- [ ] 6. Slowly changing dimension
- [ ] 7. Load and reconciliation
- [ ] 8. Data mart and aggregate
- [ ] 9. OLAP queries
- [ ] 10. Dashboard and insight

Due **December 20, 2026 at 23:59**.

## License

See [`LICENSE`](LICENSE). Third party data keeps its original license as listed in `data/raw/README.md`.
