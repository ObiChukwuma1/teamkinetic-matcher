# TeamKinetic – Intelligent Volunteer Matching Prototype

## Overview

This prototype was developed as part of the TeamKinetic and Nottingham Trent University KTP Associate recruitment exercise.

The system matches volunteers with suitable opportunities by checking hard constraints before ranking opportunities based on individual preferences.

## Key Features

- Concept-based matching beyond exact keywords.
- Hard constraint checks for availability, travel distance, participation mode and safeguarding requirements.
- Weighted preference ranking with adjustable weights.
- Separate reporting of eligible, unconfirmed and excluded opportunities.
- Explainable recommendations.
- Interactive Streamlit interface with editable volunteer preferences.
- Comparison against an exact-phrase matching baseline.

## Technologies

- Python
- Streamlit
- JSON
- pytest

No external AI services, API keys or user accounts are required.

## Installation

Clone the repository:

```bash
git clone https://github.com/ObiChukwuma1/teamkinetic-matcher.git
cd teamkinetic-matcher
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the virtual environment on macOS or Linux:

```bash
source .venv/bin/activate
```

For Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

## Running the Application

```bash
python -m streamlit run app.py
```

Open http://localhost:8501 in your browser if the application does not open automatically.

## Testing the Scenarios

Select a scenario from the sidebar:

- **Case A:** The volunteer is available on weekday evenings, can travel up to three miles and can participate online.
- **Case B:** The same volunteer profile, but online participation is no longer possible.
- **Custom:** Modify the volunteer's interests, availability, travel distance, participation mode, safeguarding status and preference weights.

The application displays ranked recommendations, opportunities requiring verification, excluded opportunities and a baseline comparison.

## Expected Results

| Opportunity | Case A | Case B |
|---|---|---|
| Digital access buddy | 1st – 100% | Excluded |
| Digital skills facilitator | 2nd – 60% | 1st – 60% |
| Food parcel packer | 3rd – 0% | 2nd – 0% |
| Youth reading mentor | Unconfirmed | Unconfirmed |
| Form-filling volunteer | Unconfirmed | Unconfirmed |
| Community café host | Excluded | Excluded |
| Conversation partner | Excluded | Excluded |

Scores represent weighted preference fit, not probabilities of successful placements.

The food parcel packer is presented as a feasible fallback rather than a strong preference match.

## Running Automated Tests

```bash
python -m pytest -v
```

The prototype includes 28 automated tests covering constraint validation, missing information, concept extraction, ranking and scenario behaviour.

## Running the Baseline Comparison

```bash
python evaluate.py
```

This compares concept-based matching with exact-phrase matching using the same hard constraints.

## Project Structure

- `app.py` – Streamlit user interface.
- `cli.py` – Command-line interface.
- `evaluate.py` – Baseline comparison.
- `src/models.py` – Data models.
- `src/constraints.py` – Hard constraint validation.
- `src/semantic.py` – Concept extraction.
- `src/ranking.py` – Weighted preference scoring.
- `src/explanations.py` – Recommendation explanations.
- `src/matcher.py` – Matching workflow.
- `src/baseline.py` – Exact-phrase matching baseline.
- `src/cases.py` – Volunteer test scenarios.
- `src/data_loader.py` – Opportunity data loading.
- `data/opportunities.json` – Supplied opportunity records.
- `tests/` – Automated tests.

## Limitations

- The concept dictionary is manually defined and may not recognise unfamiliar expressions.
- Preference weights are demonstration assumptions rather than validated user preferences.
- Evaluation is limited to the supplied dataset and additional automated test cases.
- Missing eligibility information requires verification before an opportunity can be confirmed.

## Author

Chukwuma Obi

KTP Associate – Pre-interview Exercise