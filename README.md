# Adaptive Apartment Concierge Assistant

A small Streamlit chat app built for the MSAI-631 Adaptive UI using AI/HCI
project. A tenant describes a maintenance issue in plain language, and the
assistant adapts its response at runtime:

- If the message matches a common, safely self-fixable issue (clogged
  drain, tripped breaker, AC not cooling, minor sink leak, chirping smoke
  detector), it offers step-by-step self-help instructions first and asks
  whether that resolved the problem.
- If the tenant says the steps did not work, or the message contains a
  safety-related keyword (gas smell, smoke, flooding, no heat, etc.), the
  assistant skips self-help entirely and escalates straight to a
  maintenance request summary.
- If the initial message is too vague to classify, the assistant asks a
  clarifying follow-up question instead of guessing.

The branching decision (self-help vs. clarify vs. escalate) is handled by
simple rule-based logic in `knowledge_base.py` and `app.py`. An OpenAI
chat completion is used only to phrase the assistant's reply in natural
language around that decision; the app still runs and makes the same
decisions correctly without an API key, just with plainer wording.

## Setup

```bash
pip install -r requirements.txt
```

Optional, to enable AI-phrased replies:

```bash
export OPENAI_API_KEY="your-key-here"
```

## Run

```bash
streamlit run app.py
```

Then open the local URL Streamlit prints (usually http://localhost:8501).

## Files

- `app.py` - Streamlit chat interface and the adaptive decision logic.
- `knowledge_base.py` - self-help steps for common issues and the list of
  safety keywords that force immediate escalation.
- `requirements.txt` - Python dependencies.
