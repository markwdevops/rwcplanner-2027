# RWC 2027 Planner

Streamlit planner app for Rugby World Cup 2027:
- choose a team and expected pool finish
- view pool fixtures + possible knockout path
- view full match list by date or city
- add matches to planner with adult/child quantities
- export planner to CSV or print-friendly TXT

## Local run

```bash
cd /Users/mark.whelan/mysource/rwc-planner
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Quick deploy (Streamlit Community Cloud)

1. Push this folder to a GitHub repo.
2. Go to [share.streamlit.io](https://share.streamlit.io/) and sign in.
3. Click `New app` and select:
- Repository: your repo
- Branch: `main` (or your chosen branch)
- Main file path: `app.py`
4. Click `Deploy`.

That is enough for this app; no secrets required.

## Notes for hosting

- `price_map.json` is included so ticket category mapping remains accurate in Linux cloud environments.
- If `price_map.json` is missing, the app falls back to PDF parsing (macOS Quartz) or heuristic mapping.

## Data source

Schedule/ticket source PDF:
- https://resources.worldrugby-rims.pulselive.com/worldrugby/document/2026/02/02/46e7bf79-88b6-4e0e-abac-86a341dcb313/RWC-2027_Match-Schedule_Ticketing_Public.pdf
