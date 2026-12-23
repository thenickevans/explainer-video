# From a wall of text to a movie

[Watch the episode](https://raw.githubusercontent.com/thenickevans/explainer-video/main/examples/how-it-works.mp4) · [Captions](../how-it-works.srt) · [Narration](narration.py) · [Animation](scenes.py) · [Example data](prep_data.py)

This 2 minute 37 second episode uses the same fictional ticket waits as the short demo. The script turns the original experience of struggling to absorb lengthy coding sessions into a worked example. The timeline graphic uses the sound of the narration itself.

## Chapters

- 0:00  The wall of text
- 0:19  Why the skill exists
- 0:42  How to ask for a video
- 1:02  Five fictional support tickets
- 1:24  Choosing the reveal
- 1:41  How the voice drives the animation
- 2:04  What the evidence leaves open
- 2:20  A prompt to try

## Rebuild this episode

After [setup](../../README.md#make-an-mp4-on-a-mac), run these commands from the repo root. Pick a fresh output directory. The new project inherits the shared renderer from the template.

```sh
project="$HOME/explainer-origin"
./video new "$project" &&
cp examples/how-it-works/*.py "$project/" &&
./video render "$project" --voice af_heart --pace relaxed --music soft --captions on &&
.venv/bin/python verify.py "$project/how-it-works.mp4"
```

To vary the story, change the lines in narration.py and the corresponding cues in scenes.py. If you change the ticket waits, update the words and captions to match.
