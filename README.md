# Explainer Video

You've read the same paragraph twice. You still can't explain what the coding agent found. Ask Claude Code or Codex to turn the conversation into a short, narrated video with animated charts and captions.

[**Watch how it works (2 min 37 sec)**](https://raw.githubusercontent.com/thenickevans/explainer-video/main/examples/how-it-works.mp4) · [Read the captions](examples/how-it-works.srt) · [See how this episode was made](examples/how-it-works/SCRIPT.md)

## Install with Claude Code or Codex

**On a work computer that restricts downloads?** [Try it without installing software](#try-it-without-installing-software). The full Mac renderer downloads compiled packages and a voice model.

On a Mac, copy the entire prompt below into your coding agent. It will check your setup first and ask before downloading anything.

```text
Help me install Explainer Video on this Mac.
Source: https://github.com/thenickevans/explainer-video

Check for an existing install, Git, uv, FFmpeg with libx264,
ffprobe, Cairo, pkg-config and Apple command line tools.
Explain what needs downloading, including compiled packages
and the Kokoro model. Ask before downloading or installing.
If company policy blocks this, stop and offer the chat version.

Once approved, clone the repo into the personal skills folder
for the agent I'm using. Never overwrite an existing skill.
Read README.md and inspect the setup script before running it.
Run ./video check and ./video setup from the repo.
Offer the default voice, music, pace and captions or help me
choose my own. Run ./video demo using only the sample data.
Verify the MP4, tell me where to open it, and show me how
to ask for my first video. Don't upload anything.
```

Prefer the terminal? [Install manually](#make-an-mp4-on-a-mac). Already set up? [Copy a video request](PROMPTS.md).

## See the sample you'll make

[Watch the 34-second demo](https://raw.githubusercontent.com/thenickevans/explainer-video/main/examples/waiting-time.mp4) · [Read the captions](examples/waiting-time.srt)

[![Example chart showing four short support waits and one 46-minute wait](examples/preview.png)](https://raw.githubusercontent.com/thenickevans/explainer-video/main/examples/waiting-time.mp4)

## Try it without installing software

**On a managed computer?** Use only tools and data your organization approves. If downloads or scripts are restricted, paste this into your approved AI chat after an analysis.

> Turn the work we just finished into a five-scene explainer. Give each scene a headline, one visual I can picture and two short sentences of narration. Show the result that changed the story, what we still don't know and what to do next. Stay in this chat. Don't run commands or create files.

**Want to hear it?** If local HTML and JavaScript are allowed, open [browser.html](browser.html) on GitHub, click **Download raw file**, then open the saved file in your browser. Click **Play narration** or use the arrow keys. The player uses an available local English voice. If none is available, the slides still work. It includes no third-party libraries, external assets or installation step.

To make your own, give the HTML file to an approved coding assistant along with this request.

> Make a new copy of browser.html about the analysis we just finished. Change only the page title, topic and slide data. Give me five slides, one question per slide. Explain the strongest evidence and one limitation. Keep the player local. Don't install anything or call external services.

Browser slides play in the browser. For a downloadable movie with animated charts, dedicated narration, background music and subtitles, use the Mac renderer below.

## Make an MP4 on a Mac

Tested on Apple silicon with macOS. **This path downloads compiled software** including Python packages and PyTorch, plus model and voice files from Hugging Face. It requires Git, uv, FFmpeg with libx264, Cairo, pkg-config and Apple command line build tools. Allow a few GB of disk space. If your organization restricts binaries, stop here unless IT has approved the dependencies.

If you already have Homebrew and need the prerequisites, run `brew install uv ffmpeg cairo pkg-config`. Install Apple's command line tools with `xcode-select --install` if needed.

### 1. Install and try the sample

These commands put the repo where Claude Code can find it as a personal skill. The demo also works on its own, without an AI account. If you already have a skill at this path, choose another directory and invoke the script manually.

```sh
git clone https://github.com/thenickevans/explainer-video.git ~/.claude/skills/explainer-video &&
cd ~/.claude/skills/explainer-video &&
./video setup &&
./video demo &&
open demo/waiting-time.mp4
```

The first interactive render offers the original style. Press Enter to accept or type **n** to customize. The first run can take a few minutes while Kokoro downloads. The demo uses five fictional support tickets. All rendering happens locally. The scripts have no upload step. Your AI assistant's handling of source material depends on its own settings.

### 2. Ask for a video

Start a fresh Claude Code session in your project. Try this after finishing an analysis.

> Use the explainer-video skill to make a three-minute MP4 about what we just learned. Assume I haven't read the report. Walk through one concrete example, show the key chart, then explain what could change the conclusion. Use a relaxed voice and quiet music.

For other coding assistants, point them to [SKILL.md](SKILL.md) in your checkout. The assistant writes the script and scenes. The renderer turns them into a movie. [More prompts](PROMPTS.md) cover tutorials, decisions, experiments and second drafts.

### 3. Make it yours

Run `./video settings` from the repo to change saved preferences. They live in `~/.config/explainer-video/preferences.json` and survive updates. Override any choice for one run, for example `./video demo --music off --pace brisk`.

| Option | Default | Other choices |
| --- | --- | --- |
| `--music` | soft | quiet, off |
| `--voice` | af_heart | am_michael |
| `--pace` | relaxed | normal, brisk |
| `--captions` | on | off (still writes an SRT file) |

The dark background and soft synth chords were designed for evening viewing. Use music off for a quieter workday. Narration drives the timing so a chart appears as the voice explains it.

## Edit a movie by hand

From the repo, run `./video new ~/my-first-video`. It copies a working example to a new folder and refuses to overwrite an existing one.

- Edit **prep_data.py** for the data, **narration.py** for the words and output name, and **scenes.py** for the visuals. Keep the spoken numbers in sync with the data.
- Run `./video preview ~/my-first-video` and open `~/my-first-video/build/sheet.png` to check the layout.
- Run `./video render ~/my-first-video` to create the MP4 and SRT in that folder. Rebuilding replaces those outputs. Only run trusted projects. The files execute as Python code.

## Updates and checks

```sh
cd ~/.claude/skills/explainer-video
git pull --ff-only
./video setup
```

Updates apply to new projects. Existing projects keep their own copy of the renderer. To customize the shared template, fork the repo and edit [template](template).

- `./video check` checks prerequisites without installing packages. If Cairo fails to build, check that `pkg-config --modversion cairo` works.
- If the model download fails, check whether your network allows Hugging Face. On a restricted system, use the chat version above.
- `.venv/bin/python verify.py demo/waiting-time.mp4` checks decoding, audio/video duration, resolution and subtitle timing after a demo run.
- `node test_browser.js` tests slide navigation and speech selection with simulated voices. Node is optional.
