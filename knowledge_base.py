"""
Self-help knowledge base for the Adaptive Apartment Concierge Assistant.

Each entry represents a common maintenance issue that a tenant can often
resolve on their own. The assistant uses this as grounding context when it
decides whether to offer self-help steps or escalate to a human technician.
Issues not covered here, or issues the tenant reports as unresolved after
trying the suggested steps, are treated as requiring a real maintenance
request.
"""

SELF_HELP_KNOWLEDGE_BASE = [
    {
        "issue": "Clogged or slow drain (sink, shower, or tub)",
        "keywords": ["clog", "slow drain", "drain", "sink not draining", "shower drain"],
        "steps": [
            "Try a plunger on the drain for 30 to 60 seconds.",
            "Remove visible hair or debris from the drain cover by hand.",
            "Pour a kettle of hot (not boiling, for plastic pipes) water down the drain.",
            "If available, use a drain snake to clear a few inches down.",
        ],
    },
    {
        "issue": "No power to an outlet or light switch",
        "keywords": ["no power", "outlet not working", "wont turn on", "won't turn on", "light not working", "switch not working", "breaker", "tripped"],
        "steps": [
            "Check your unit's breaker panel for a tripped switch and reset it.",
            "Test whether a nearby GFCI outlet has tripped and press its reset button.",
            "Try a different device in the same outlet to confirm it isn't the device itself.",
        ],
    },
    {
        "issue": "AC not cooling effectively",
        "keywords": ["ac", "air conditioning", "not cooling", "thermostat", "hot apartment"],
        "steps": [
            "Confirm the thermostat is set to cool and below current room temperature.",
            "Check and replace the air filter if it looks dirty or clogged.",
            "Make sure vents are open and not blocked by furniture.",
        ],
    },
    {
        "issue": "Minor leak under a sink",
        "keywords": ["leak", "leaking", "drip", "water under sink"],
        "steps": [
            "Place a bucket or towel under the leak to prevent water damage.",
            "Check whether the leak is coming from a loose supply line fitting and gently hand-tighten it.",
            "If the leak is fast, continuous, or from a pipe rather than a fitting, stop here and submit a maintenance request instead of continuing self-help.",
        ],
    },
    {
        "issue": "Smoke detector chirping",
        "keywords": ["smoke detector", "chirping", "beeping alarm"],
        "steps": [
            "Replace the battery if your unit uses a removable battery.",
            "Press and hold the test or reset button for a few seconds after replacing the battery.",
        ],
    },
]

ESCALATION_KEYWORDS = [
    "gas smell",
    "smell gas",
    "smell of gas",
    "gas leak",
    "smoke",
    "fire",
    "flooding",
    "flood",
    "no water",
    "no heat",
    "electrical spark",
    "sparking",
    "spark",
    "ceiling collapse",
    "mold",
    "break-in",
    "break in",
    "extreme heat",
]
