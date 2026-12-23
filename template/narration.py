"""Each scene has an ID and a list of lines. Tuples pair spoken words with captions."""
OUT_NAME = "waiting-time"
SUBFIX = []
SCENES = [
    ("question", [
        ("The average wait was twelve minutes.", "The average wait was 12 minutes."),
        "So why did almost everybody get an answer much sooner?",
    ]),
    ("tickets", [
        "Take five support tickets, sorted by response time.",
        ("Four people heard back within five minutes.", "4 people heard back within 5 minutes."),
        dict(parts=[("But the last person waited...", 0.86), ("forty-six minutes.", 0.78)],
             sub="But the last person waited 46 minutes.", pause=0.8),
    ]),
    ("middle", [
        "That one long wait pulls the average up.",
        ("The middle ticket, the median, took just four minutes.",
         "The middle ticket, the median, took just 4 minutes."),
        "Show both the typical wait and the longest one. Otherwise, someone disappears.",
    ]),
]
