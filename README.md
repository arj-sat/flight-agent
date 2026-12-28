# Flight price assistant

A chat assistant that answers flight price questions from real data.

    GitHub Actions (daily) -> SerpApi (Google Flights) -> Supabase
    User -> Gradio -> OpenAI (tool calling) -> saved or live fares

## Setup (Python 3.12 or later)
1. Supabase: create a project and run `schema.sql` in the SQL editor.
2. Copy `.env.example` to `.env` and fill in your keys. Never commit `.env`.
3. `pip install -r requirements.txt`
4. `python collect.py` to load the first prices (uses 6 SerpApi searches).
5. `python app.py`, then open http://127.0.0.1:7860

## Deploy
- Push to GitHub and add SERPAPI_KEY, SUPABASE_URL and SUPABASE_SECRET_KEY under
  Settings > Secrets and variables > Actions.
- Render: new Web Service from the repo. Build: `pip install -r requirements.txt`.
  Start: `python app.py`. Add all four keys as environment variables.

## Limits
- One-way, one adult, AUD. It links to Google Flights and does not book.
- Daily caps are kept in memory and reset when the app restarts.
- Set a spending limit or small prepaid balance in your OpenAI account.
