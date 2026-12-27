# AI Proposal Analyzer

A local Python/Flask portfolio project that compares English job-description skill mentions with a configurable candidate profile and suggests topics to address in a job proposal.

Despite the project name, this is a **rule-based text analyzer**, not a trained ML model or generative AI service. It does not call an external API or require an API key.

## Features

- Detects technical and soft skills using an independent, editable vocabulary and profile-specific skills.
- Distinguishes mentioned skills that are listed in the profile from those that are not.
- Handles common aliases, phrase boundaries and punctuation in skills such as C++, C# and .NET.
- Extracts frequent keywords and provides writing prompts rather than inventing experience.
- Loads a JSON profile, validates inputs and handles missing/invalid configuration.
- Retains the original dark Flask/Jinja interface with responsive styling.

## Original application screenshots

These are screenshots of the earlier interface; the current version includes improved matching, missing soft skills and revised writing prompts.

![Original empty form](docs/screenshots/original-empty.png)

![Original analysis example](docs/screenshots/original-analysis.png)

## Technology stack

Python 3.14 (tested), Flask 3.1, Jinja2, HTML, CSS, JSON and Python unittest.

## Run locally

Windows (PowerShell), from the repository root:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000). Alternatively, after creating the virtual environment and installing requirements, run `start_app.bat`.

The bundled example profile is fictional and works immediately. To customize it, copy `data/profile.example.json` to `data/profile.json` and edit the fields. The custom file is excluded by Git. Data is processed locally in memory; the app does not store submitted job descriptions.

## Example

Paste: "We need a developer with Python, Docker, React, teamwork and time management."

The sample profile matches Python, React and teamwork; Docker and time management are not listed in the profile.

## Project structure

```text
app.py                      Flask entry point and configuration
analyzer/
  models.py                 Data models
  skill_catalog.py          Independent editable skill vocabulary
  keyword_extractor.py      Skill and keyword extraction
  profile_repository.py     Profile loading and validation
  proposal_suggester.py     Matching and writing prompts
data/profile.example.json   Fictional sample profile
templates/index.html        Jinja template
static/style.css            UI styles
tests/test_analyzer.py      Unit and Flask test-client checks
docs/screenshots/           Original application screenshots
start_app.bat               Windows launcher
requirements.txt           Dependencies
```

## Testing

```powershell
.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Limitations

- English vocabulary and lexical matching only; does not interpret negation, seniority, proficiency or whether a skill is required versus optional.
- A skill not listed in the profile is not necessarily a skill the candidate lacks.
- Some terms are ambiguous outside their technical context. Unrecognized skills may be missed.
- Keyword frequency is not a measure of relevance.
- Intended for local use with the Flask development server, not public production deployment.

## Author

Aleksa Jevtic — Bachelor of Information Technology.
