# Word Repository

Streamlit app to store and revise vocabulary per language (starting with French), backed by Neon Postgres.

**Structure:** Language → Group (Names, Verbs, Pronouns, Possessive pronouns) → Category (Nouns, Numbers, Days of the week, Months, Years, Clothes, …) → Words.
Edit the `SEED` list in `db.py` to add languages/groups/categories; it syncs on startup and never touches existing words.

## Setup
1. Create a Neon project and copy its connection string.
2. Streamlit Cloud → app → Settings → Secrets: `DATABASE_URL = "postgresql://...sslmode=require"` (see `.streamlit/secrets.toml.example`).
3. Main file: `app.py`. Tables are created automatically on first run.

Local: `pip install -r requirements.txt && streamlit run app.py`.

## Add word button
On a language page, **➕ Add word** opens a form: type the word and its translation and choose the category. For verbs you can also fill in the present tense. No API keys are involved.
