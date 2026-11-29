# Installation

## Requirements

* Python 3.10 or newer (tested with Python 3.13)
* Internet access the first time the notebook runs, to download the raw data from GitHub

## Get the code

```bash
git clone https://github.com/JetsadaWijit-UNI-BU/cs443-final.git
cd cs443-final
```

You can skip the clone if you only want to run the notebook: see [Run the notebook](notebook.md).

## Install packages

```bash
pip install -r requirements.txt
```

`requirements.txt` lists pandas, openpyxl, pyarrow, requests, holidays and plotly. The notebook also installs any missing package by itself in its first code cell.

## Next

* [Run the notebook](notebook.md) to build everything at once.
* [Run from the command line](command_line.md) to run one step at a time.
