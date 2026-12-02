# DukaanBrain

A voice-first AI business assistant for Indian small businesses. Manage sales, inventory and customer credit in Hindi, Marathi or English.

**Stack:** React + Vite · FastAPI · Gemini · local JSON storage / Firestore configuration.

## What's improved in this edition

- Refreshed premium light UI with a consistent green, warm-neutral design system, responsive navigation and improved typography.
- Business overview with clearer KPIs, sales/expense trend, data-backed daily briefing, proactive insights and recent activity.
- Quick navigation actions from the dashboard.
- Inventory search, stock filters, low-stock summary and an improved product editor.
- Khata summary, customer search, outstanding balances and repayment review flow.
- Transaction search and type filtering with clearer financial activity rows.
- Improved voice assistant styling while preserving the existing speech, bill scan and confirm-before-save flows.

The daily briefing and summaries use the existing API data. The app does not fabricate sales, profit or inventory metrics.

## Run it

### Backend

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
# Copy .env.example to .env and add GEMINI_API_KEY if available
python run.py
```

Backend runs at `http://localhost:8000`.

### Frontend

Open a second terminal:

```bash
cd frontend
npm install
# Optional: copy .env.example to .env and set VITE_API_URL if backend is not localhost:8000
npm run dev
```

Vite prints the local frontend URL (normally `http://localhost:5173`). Use Chrome for browser speech recognition. Typing remains available in browsers without voice support.

## Tests

```bash
cd backend
python -m pytest -q
```

## Safety and configuration

- Do not commit `.env`, API keys, Firebase service-account files or local virtual environments.
- No `GEMINI_API_KEY`: the backend can use its rule-based parser for supported simple commands. Bill scanning and AI question answering require Gemini.
- No Firebase credentials: the backend uses its local JSON store.
- Transactions remain drafts until the user reviews and confirms them. AI interpretation alone does not save a transaction.

## Existing product limitations

- Profit is an estimate based on recorded sales, item costs and expenses, not an audited accounting figure.
- No UPI/banking integration, GST filing, accounting compliance or WhatsApp automation.
