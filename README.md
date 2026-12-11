# URL-SHORTNER

A simple, lightweight URL shortener built with **FastAPI**, **Pydantic**, **Streamlit**, and a local JSON file (`urls.json`) for storage.

## Features
- Shorten any valid URL with an auto-generated 6-character code or custom alias
- Validates input URLs and records using Pydantic
- Tracks click counts and redirects via `GET /{short_code}`
- Persists all links in `urls.json`
- Clean Streamlit UI to create and view shortened URLs

## Tech Stack
- **Backend:** FastAPI + Pydantic + Uvicorn
- **Frontend:** Streamlit
- **Storage:** `urls.json`

## Setup & Run

1. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```

2. Start the FastAPI backend:
   ```powershell
   python -m uvicorn backend:app --reload
   ```

3. In another terminal, start the Streamlit UI:
   ```powershell
   python -m streamlit run app.py
   ```
