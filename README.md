# CS443 Final Project: Thai Tourism Mini Data Warehouse

Repository for the **CS443 Data Warehousing** final project: a mini data warehouse built from public Thai tourism data. Project progress and scope are tracked in [`ROADMAP.md`](ROADMAP.md).

## Repository Structure

| Path | Content |
|---|---|
| `src/pipeline.ipynb` | Self contained end to end pipeline; open from `src/` or upload to Google Colab and choose Run All (the first code cell downloads the raw data from GitHub) |
| `src/extract/` | Scripts that download raw sources |
| `src/config.py` | Shared paths and the analysis window |
| `data/raw/` | Raw files exactly as downloaded; sources, licenses and known issues in [`data/raw/README.md`](data/raw/README.md) |
| `docs/` | AI usage log (prompts and answers) and its web view |
| `reference/` | Assignment brief and the Data Cafe workshop used as a guideline |
| `AGENTS.md`, `.agents/` | Instructions for AI assistants working in this repository |
| `INSTRUCTION.md` | Project requirements and deadlines |
| `ROADMAP.md` | Progress checklist and deliverables |
| `requirements.txt` | Python dependencies |

## Getting Started

```bash
pip install -r requirements.txt
python -m src.extract.fetch_holidays   # Thai public holidays
python -m src.extract.fetch_weather    # daily weather, needs internet access
```

Then open `src/pipeline.ipynb` and choose **Run All**.

To browse the AI usage log, serve the `docs/` folder with any static server, for example `python -m http.server -d docs`, and open http://localhost:8000.

## License

See [`LICENSE`](LICENSE). Third party data keeps its original license as listed in `data/raw/README.md`.
