# DataViz Dashboard
Python 3.11 to 3.13 is supported. Open this folder in VS Code.

Windows PowerShell:
```
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```
macOS/Linux:
```
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```
Open http://localhost:8501. Upload a CSV or XLSX or choose the sample dataset. Stop with Ctrl+C.
Charts use raw rows; repeated categories are not pre-aggregated except by Plotly where applicable. Excel reads the first sheet.
