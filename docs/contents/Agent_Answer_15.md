# Agent Answer 15

* Recorded CC BY 4.0 for the Kaggle source in `data/raw/README.md` on `docs/source-inventory`.
* Created branch `feat/data-extract`, stacked on `docs/source-inventory`, with:
  * `requirements.txt` and `src/config.py` (shared paths and the analysis window, January 2019 to October 2026).
  * `src/extract/fetch_holidays.py`: Thai public holidays from the `holidays` package (MIT), saved as `data/raw/holidays/2019_2026_thai_public_holidays.json` (213 records). Nager.Date was replaced because the package can be installed in the cloud container and encodes the official Thai lunar holidays.
  * `src/extract/fetch_weather.py`: geocodes each province and downloads daily weather from Open Meteo into `data/raw/openmeteo/`. The cloud container still cannot reach open-meteo.com, so this script must be run on a machine with internet access.
