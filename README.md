# AI Study Notes & Quiz Generator

A beginner-friendly web app built with Python, Streamlit and the Groq API.
Enter a topic and get short study notes, 5 multiple-choice questions and an answer key.

## Features
- Topic input and "Generate Study Notes" button
- Short AI-generated notes
- 5 MCQs with an answer key and explanations
- Error handling (empty topic, bad API key, rate limit, no internet, bad AI response)

## Setup
1. Install Python 3.9+ from https://www.python.org/downloads/ (tick "Add Python to PATH").
2. Get a free API key at https://console.groq.com/ (API Keys -> Create API Key).
3. Open this folder in VS Code and open the terminal.
4. (Optional) create a virtual environment:
   - Windows: `python -m venv venv` then `venv\Scripts\activate`
   - Mac/Linux: `python3 -m venv venv` then `source venv/bin/activate`
5. Install packages: `pip install -r requirements.txt`
6. Copy `.env.example` to `.env` and paste your API key in it.
7. Run: `streamlit run app.py`

The app opens at http://localhost:8501

## Notes
- Never share or upload your `.env` file or API key.
- The default model is `openai/gpt-oss-120b`. Change `GROQ_MODEL` in `.env` if Groq retires it.
- AI output can contain errors, so always review it.