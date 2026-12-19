# GeographyTutor

## Introduction

GeographyTutor is a classroom project that demonstrates how a large language
model can be used in a predictable question-answering workflow. A student asks
a geography question, and the application matches it against a small collection
of reviewed answers. The student sees the approved answer for the matched entry.

The project explores an important distinction in LLM applications. A model can
produce different text across calls, even with temperature set to zero. Here,
Python controls topic matching and the final displayed answer. The model call
is checked against the stored answer, so variation in the model response cannot
change the answer shown to the student.

## Project context

Students often ask the same question in different ways while revising. The
prototype uses keywords to recognize a limited set of question types and gives
a fixed response when it cannot choose an entry. It is designed to demonstrate
reproducibility, prompt handling and basic interaction logging in a small project.

The workflow is

1. Enter a geography question in the Streamlit interface.
2. Normalize the question and match it to the JSON knowledge base.
3. Retrieve the approved answer and check the optional LLM response.
4. Display the approved answer or a fixed clarification or fallback message.
5. Record the interaction locally for review.

## What it covers

- Oceans
- Continents
- Rivers
- Climate

The app returns a fixed message for questions outside those topics and asks for
clarification if a question matches more than one topic. Repeated questions use
the same matching rules and approved answer. For a single topic match, the app
sends the student's question and that topic's approved answer to the LLM. The
LLM is instructed to return the approved answer exactly as written, with
temperature zero and fixed generation settings. The app displays only the
approved text: if the LLM is unavailable or returns anything different, the
approved answer is shown directly. Unknown questions receive a fixed fallback;
ambiguous questions receive a fixed clarification. Neither path calls the LLM.

Temperature zero improves consistency, but it does not guarantee identical
output across different models or model updates. Exact-response checking keeps
any variation from changing what the app displays.

## Setup

Use Python 3.10 or later. From the `GeographyTutor` directory, create and
activate a virtual environment, then install the dependencies:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## LLM configuration

The app works without an API key and displays approved answers as written. To
enable LLM answer selection, copy `.env.example` to `.env` and set `LLM_API_KEY`
to your own secret. `LLM_BASE_URL` and `LLM_MODEL` let you select another
OpenAI-compatible chat completions provider without changing the app code.
Keep `.env` private and never commit real API keys.

## Launch

From the project directory, run:

```powershell
streamlit run app.py
```

Streamlit opens the app in your browser. The local interaction log is saved to
`geography_tutor.sqlite3` alongside the project. Questions are not associated
with user accounts; common email addresses, phone numbers, and name phrases are
redacted before being logged. Avoid entering personal information.

## Project files

- `app.py` — Streamlit layout and interaction flow
- `tutor_agent.py` — deterministic matching, approved-answer retrieval, and exact LLM response validation
- `templates.json` — the approved geography knowledge base
- `prompts.py` — fixed LLM approved-answer selection instruction
- `config.py` — environment configuration
- `logger.py` — best-effort local SQLite logging

## Case study

[Deterministic Geography Tutor Case Study](docs/Deterministic_Geography_Tutor_Case_Study.docx)

Student: Siddhesh Sunil Khilari, Second Year IT Engineering, MIT Mumbai.
