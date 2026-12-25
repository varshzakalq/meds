# Get Meds

<p align="center">
  <img src="https://github.com/varshzakalq/meds/blob/main/static/img/logo.png" alt="Get Meds logo" width="180">
</p>

Get Meds is a Flask-based medicine search application designed to help users find generic medicines quickly from a product database and browse health-related notifications. The app combines a local SQLite database with a search interface and AI-assisted result ranking.
It is made with a purpose of spreading awareness about generic meds and its cost effectiveness.

## Features

- Search medicines by generic name, drug code, and group
- Rank and filter search results using Gemini AI for better relevance
- SQLite-backed medicine catalog loaded from CSV data
- Notification panel for updates and pharmacy messages
- Sign-in page and product dashboard UI
- Prescription upload interface for future workflow integration

## Tech Stack

- Python
- Flask
- Flask-SQLAlchemy
- SQLite
- Google Gemini API
- HTML, CSS, and JavaScript

## Language Composition

- Python: 40%
- CSS: 23.3%
- HTML: 20.5%
- JavaScript: 16.2%

## Project Structure

```text
meds/
├── app.py                  # Application entry point and routes
├── models.py              # SQLAlchemy models
├── load_csv.py            # CSV import script for medicine data
├── data/
│   └── medicines.csv     # Medicine dataset
├── static/
│   ├── css/
│   ├── img/
│   └── js/
├── templates/
│   ├── base.html
│   ├── loading.html
│   ├── main.html
│   ├── notif.html
│   └── signin.html
├── .gitignore
├── README.md
└── getmeds.db             # Created locally after app setup
```

## Requirements

- Python 3.10+
- A valid Google Gemini API key

## Setup

1. Clone the repository
2. Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

On Windows:

```powershell
python -m venv .venv
.venv\Scripts\activate
```

3. Install dependencies:

```bash
pip install flask flask-sqlalchemy google-generativeai
```

4. Set your Gemini API key:

```bash
export GEMINI_API_KEY="your_api_key_here"
```

On Windows PowerShell:

```powershell
$env:GEMINI_API_KEY="your_api_key_here"
```

## Load the Medicine Data

The app includes a CSV import tool. To populate the database from the medicine dataset:

```bash
python load_csv.py data/medicines.csv
```

If the database does not exist yet, the app will create it automatically when you start the server.

## Run the App

```bash
python app.py
```

Then open:

- http://127.0.0.1:5000/
- Dashboard is available at http://127.0.0.1:5000/main

## App Behavior

- The root route renders the loading screen.
- The main dashboard provides a medicine search bar and upload button.
- Search requests are processed through `/search?q=<query>`.
- The backend searches the local SQLite medicine table and uses Gemini to refine results.
- Notification entries are managed through the `/notifications` page.

## Notes

- The app currently uses a local SQLite database (`getmeds.db`) for development.
- The prescription upload section is implemented in the UI but still needs backend storage logic.
- Search relevance depends on a valid `GEMINI_API_KEY` being available in the environment.

## License

This project does not currently include a license file. If you want, you can add one based on your preferred open-source license.

## Future Improvements

- Add real authentication for sign-in
- Save uploaded prescription files securely
- Improve medicine search ranking and fallback logic
- Add admin tools for managing notifications and products
- Add tests for CSV import and API search behavior
