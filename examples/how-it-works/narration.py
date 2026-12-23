OUT_NAME = "how-it-works"
SUBFIX = []
SCENES = [
    ("wall", [
        "You ask Claude Code or Codex a question. Why are customers waiting so long?",
        "It checks the data, tests a few ideas, and writes up everything it found.",
        dict(parts=[("You scroll back to the top...", .88), ("and realize you've read the same paragraph twice.", .81)], pause=.8),
        "If someone asked you what happened, could you tell them?",
    ]),
    ("origin", [
        "That's where this skill came from. One long coding session, and one more wall of text.",
        dict(parts=[("So the request changed.", .86), ("Could you make me a video I can watch instead?", .8)], pause=.8),
        "A dark background and soft music made it easy to watch while winding down.",
        "After a little feedback, the recipe was worth saving. That reusable recipe is the skill.",
    ]),
    ("brief", [
        "Here's how to use it. Stay in the conversation where you did the work.",
        "Ask for an explainer. Tell it who needs the answer and what they need to decide.",
        dict(parts=[("For example...", .88), ("Help the support team decide which tickets to investigate.", .82)]),
        "Now the assistant has a reason to leave things out.",
    ]),
    ("tickets", [
        ("Take the five fictional tickets from the sample video. The average wait was twelve minutes.",
         "Take the 5 fictional tickets from the sample video. The average wait was 12 minutes."),
        ("But look at the individual waits. Two, three, four, five...", "But look at the individual waits. 2, 3, 4, 5…"),
        dict(parts=[("and forty-six.", .78)], sub="and 46.", pause=1.1),
        ("The middle ticket took four minutes. One long delay pulled the average up.",
         "The middle ticket took 4 minutes. One long delay pulled the average up."),
        "We know which ticket to investigate. We still don't know why it took so long.",
    ]),
    ("story", [
        "Watch what just happened. The script gave you a number, then a reason to question it.",
        "The chart held back the longest wait until you were ready to see it.",
        dict(parts=[("That's the part the assistant writes for each video.", .9), ("What to say, what to show, and when.", .8)], pause=.7),
    ]),
    ("sync", [
        "Behind the scenes, a voice model called Kokoro reads each line aloud.",
        "The software records when each line starts. Those times become cues for the animation.",
        "Python draws the frames. When the voice reaches the long wait, the gold bar grows.",
        ("Then F F em peg combines the pictures, narration, and optional music into a movie.",
         "Then FFmpeg combines the pictures, narration, and optional music into a movie."),
    ]),
    ("check", [
        "There's a catch. A confident voice can make a shaky conclusion sound settled.",
        "Check the numbers against the source. Look for the part the summary left out.",
        dict(parts=[("If the cause is unknown...", .85), ("the video should say so.", .78)], pause=.8),
    ]),
    ("ask", [
        "The next time you're staring at a wall of text, try this.",
        "Make me a short explainer about what we just learned.",
        "Show me the evidence that changed the story. Tell me what's still uncertain.",
        dict(parts=[("And leave me with one thing...", .84), ("to check next.", .78)], pause=1.3),
    ]),
]
