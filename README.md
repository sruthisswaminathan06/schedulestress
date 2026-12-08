# ScheduleStress — Family Logistics Early-Warning System

**Developed for the Chicago Education Advocacy Cooperative (ChiEAC) Fellowship**

ScheduleStress turns a household's scattered school, work, childcare, transit, and activity schedules into one unified timeline, warns families ahead of time where the week will break, forecasts daily schedule stress, and uses constraint optimization to propose workable alternatives.

### Core Pipeline
`Upload or Enter` -> `Normalize (Pydantic + LangGraph)` -> `Detect (Deterministic Interval Rules)` -> `Forecast (Gradient Boosted ML)` -> `Propose Alternatives (OR-Tools CP-SAT)` -> `Share One-Page Plan`

### Privacy & Safety Guarantees
* **Zero Database Storage:** All schedule processing runs strictly in-session and is discarded when the browser tab closes.
* **No PII Collected:** Uses first names or labels only; never collects last names, street addresses, or CPS student IDs.
* **LLM Guardrails:** Language models map CSV headers and explain rule-traced `Conflict` objects via structured outputs; they never write or edit timestamps.

### Quickstart
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest -v



---

## File 3: `requirements.txt` *(Python Dependencies)*
1. Click **Add file** $\rightarrow$ **Create new file**.
2. In **"Name your file..."**, type:
   `requirements.txt`
3. Paste this exact text and click **Commit changes**:

```text
pandas==2.2.3
pydantic==2.9.2
openpyxl==3.1.5
icalendar==6.0.1
ortools==9.11.4210
scikit-learn==1.5.2
langgraph==0.2.39
anthropic==0.37.1
streamlit==1.39.0
plotly==5.24.1
faker==30.8.1
pytest==8.3.3
ruff==0.7.1
