# FitYar – AI Personal Trainer

FitYar is a desktop application built with **Flet** for creating personalized calisthenics workout and nutrition plans. The application also includes body progress tracking and an AI-based coaching feature using the Groq API.

All user information is stored locally in JSON files, so no external database is required.

---

## Installation

Install the required packages:

```bash
pip install -r requirements.txt
```

---

## Configuration

The first time you run the application, a `config.json` file is created automatically.

Add your Groq API key to the following field:

```json
{
  "groq_api_key": "YOUR_API_KEY"
}
```

You can also enter the API key from the **Settings** page inside the application.

---

## Run the Application

```bash
python main.py
```

---

## Project Structure

```
FitYar/
│
├── application/          # Application logic
├── domain/               # Core models
├── infrastructure/       # AI, storage, security and PDF services
├── presentation/         # User interface
├── data/                 # User data (generated automatically)
├── main.py
├── requirements.txt
└── README.md
```

---

## Main Features

- Generate personalized calisthenics workout plans
- Create nutrition plans
- Track body progress
- AI-powered coaching using the Groq API
- Generate PDF reports
- Store user data locally in JSON format
- Support multiple user accounts

---

## Technologies Used

- Python
- Flet
- Groq API
- JSON