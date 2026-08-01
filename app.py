"""
Adaptive Apartment Concierge Assistant

A small Streamlit chat app that lets a tenant describe a maintenance issue.
The assistant adapts its behavior at runtime based on what the tenant says:

  1. If the message matches a known, commonly self-fixable issue, it offers
     step-by-step self-help instructions first instead of immediately
     creating a maintenance ticket.
  2. It then asks whether the steps resolved the problem. If yes, the
     conversation ends there. If no, or if the issue matches a safety
     keyword (gas smell, flooding, smoke, etc.), the assistant escalates
     and produces a summarized maintenance request instead.
  3. If the initial message is too vague to classify, the assistant asks a
     clarifying follow-up question before deciding which path to take.

This adaptive branching, self-help vs. clarify vs. escalate, is decided by
simple rule-based logic. An OpenAI chat completion is used only to phrase
the assistant's replies in natural language around that decision, similar
in spirit to a wrapper-prompt pattern: enrich the raw decision with context,
then let the model produce the actual sentence shown to the user.
"""

import os
import streamlit as st
from knowledge_base import SELF_HELP_KNOWLEDGE_BASE, ESCALATION_KEYWORDS

st.set_page_config(page_title="Adaptive Apartment Concierge", page_icon="🏢")

# ---------- OpenAI client setup (optional) ----------
client = None
api_key = os.environ.get("OPENAI_API_KEY")
if api_key:
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
    except Exception:
        client = None


def generate_reply(system_context: str, user_message: str) -> str:
    """Phrase a natural-language reply given a decision already made by the
    rule-based logic below. Falls back to the raw context if no API key is
    configured, so the app still runs and demonstrates the adaptive logic
    without requiring OpenAI access."""
    if client is None:
        return system_context
    try:
        completion = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a friendly apartment concierge assistant. "
                        "Rewrite the following instructions or message in a "
                        "warm, concise, conversational tone. Keep all factual "
                        "steps and details exactly as given, do not invent "
                        "new steps or remove any. Keep it under 120 words."
                    ),
                },
                {"role": "user", "content": f"Tenant said: \"{user_message}\"\n\nContext to convey:\n{system_context}"},
            ],
            max_tokens=250,
        )
        return completion.choices[0].message.content.strip()
    except Exception:
        return system_context


def find_matching_issue(message: str):
    message_lower = message.lower().replace("'", "")
    for entry in SELF_HELP_KNOWLEDGE_BASE:
        if any(kw.replace("'", "") in message_lower for kw in entry["keywords"]):
            return entry
    return None


def is_safety_escalation(message: str) -> bool:
    message_lower = message.lower().replace("'", "")
    return any(kw.replace("'", "") in message_lower for kw in ESCALATION_KEYWORDS)


def sounds_resolved(message: str) -> bool:
    message_lower = message.lower()
    positive = ["yes", "resolved", "fixed", "worked", "solved", "good now", "it's fine"]
    return any(p in message_lower for p in positive)


def sounds_unresolved(message: str) -> bool:
    message_lower = message.lower()
    negative = ["no", "not resolved", "still", "didn't work", "did not work", "not fixed", "same issue"]
    return any(n in message_lower for n in negative)


# ---------- Session state ----------
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Hi, I'm your apartment concierge assistant. Tell me what's going on "
                "and I'll try to help, whether that's a quick fix you can try yourself "
                "or getting a maintenance request started for you."
            ),
        }
    ]
if "stage" not in st.session_state:
    st.session_state.stage = "gathering"  # gathering -> self_help_offered -> resolved/escalated
if "active_issue" not in st.session_state:
    st.session_state.active_issue = None
if "interaction_count" not in st.session_state:
    st.session_state.interaction_count = 0

st.title("🏢 Adaptive Apartment Concierge")
st.caption(
    "This assistant adapts its response at runtime: it offers self-help steps for "
    "common issues, asks clarifying questions when a request is vague, and escalates "
    "to a maintenance request when self-help isn't appropriate or doesn't work."
)

# Sidebar adapts to show a running summary of the interaction
with st.sidebar:
    st.subheader("Session Summary")
    st.write(f"Messages exchanged: {st.session_state.interaction_count}")
    st.write(f"Current stage: **{st.session_state.stage.replace('_', ' ').title()}**")
    if st.session_state.active_issue:
        st.write(f"Tracked issue: {st.session_state.active_issue['issue']}")
    if not api_key:
        st.info("No OPENAI_API_KEY detected. Running in rule-based fallback mode; replies will still work, just without AI-generated phrasing.")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

user_input = st.chat_input("Describe the issue you're experiencing...")

if user_input:
    st.session_state.interaction_count += 1
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # ---- Adaptive decision logic ----
    if is_safety_escalation(user_input):
        context = (
            "This sounds like it may be a safety issue, so I'm not going to suggest "
            "self-help steps for it. I'm creating a maintenance request marked urgent "
            "and it will be routed to the on-call team right away. If this is an active "
            "emergency, please also contact building emergency services directly."
        )
        st.session_state.stage = "escalated"

    elif st.session_state.stage == "self_help_offered":
        if sounds_resolved(user_input):
            context = "Glad that resolved it. No maintenance ticket needed. Feel free to reach out again if anything else comes up."
            st.session_state.stage = "resolved"
        elif sounds_unresolved(user_input):
            issue_name = st.session_state.active_issue["issue"] if st.session_state.active_issue else "the reported issue"
            context = (
                f"Thanks for trying those steps. Since the self-help steps did not resolve "
                f"the issue ({issue_name}), I'm creating a maintenance request now with the "
                f"details you've shared so a technician can follow up."
            )
            st.session_state.stage = "escalated"
        else:
            context = "Just to confirm, did the steps I suggested resolve the issue, or is it still happening?"

    else:
        match = find_matching_issue(user_input)
        if match:
            st.session_state.active_issue = match
            steps_text = "\n".join(f"- {s}" for s in match["steps"])
            context = (
                f"This sounds like it could be: {match['issue']}. Here are a few things "
                f"you can try first:\n{steps_text}\n\nLet me know if that resolves it or if "
                f"you'd like me to go ahead and submit a maintenance request instead."
            )
            st.session_state.stage = "self_help_offered"
        else:
            context = (
                "Can you tell me a bit more? For example, is this related to plumbing, "
                "electrical, heating or cooling, or something else? That will help me figure "
                "out whether there's a quick fix or whether this needs a maintenance request."
            )

    reply = generate_reply(context, user_input)
    st.session_state.messages.append({"role": "assistant", "content": reply})
    with st.chat_message("assistant"):
        st.markdown(reply)
