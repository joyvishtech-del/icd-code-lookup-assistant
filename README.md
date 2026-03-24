# ICD-10 Code Lookup Assistant

A GenAI-powered clinical coding assistant built with **Streamlit** and **LangChain**. Describe any medical condition, symptom, or diagnosis in plain language and get accurate ICD-10-CM codes with full coding guidance — instantly.

![Python](https://img.shields.io/badge/Python-3.10+-blue) ![Streamlit](https://img.shields.io/badge/Streamlit-1.35+-red) ![LangChain](https://img.shields.io/badge/LangChain-0.2+-green) ![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o-orange)

---

## What it does

- Takes a plain-text description of a condition (e.g. *"Type 2 diabetes with CKD stage 3"*)
- Returns primary and secondary ICD-10-CM codes
- Provides official coding notes, sequencing rules, and common mistakes to avoid
- Supports follow-up Q&A (e.g. *"What's the difference between E11.65 and E11.649?"*)
- Keeps a session history of recent lookups in the sidebar

## Tech stack

| Layer | Technology |
|---|---|
| UI | Streamlit |
| LLM Orchestration | LangChain LCEL (prompt | llm | parser) |
| LLM | OpenAI GPT-4o |
| Prompting | PromptTemplate from langchain_core |
| Output parsing | StrOutputParser from langchain_core |
| Session history | st.session_state |
| Config | python-dotenv |

## Setup

### 1. Clone the repo

```bash
git clone https://github.com/joyvishtech-del/icd-code-lookup-assistant.git
cd icd-code-lookup-assistant
```

### 2. Create and activate a virtual environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac / Linux
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up your OpenAI API key

Create a `.env` file in the project root:

```
OPENAI_API_KEY=sk-your-key-here
```

### 5. Run

```bash
streamlit run app.py
```

App opens at http://localhost:8501

## Project structure

```
icd-code-lookup-assistant/
├── app.py              <- Main Streamlit application
├── requirements.txt    <- Python dependencies
├── .env                <- Your API key (never commit this!)
├── .gitignore          <- Excludes .env and venv
└── README.md           <- This file
```

## .gitignore

```
.env
venv/
__pycache__/
*.pyc
.streamlit/secrets.toml
```

## Disclaimer

This tool is for reference and educational purposes only. Always verify ICD-10-CM codes against the current ICD-10-CM Official Guidelines for Coding and Reporting. Consult a certified medical coder (CPC/CCS) for clinical billing decisions.

## License

MIT

## 👤 Author

Viswaath Ganesan  
Healthcare AI Product Leader
