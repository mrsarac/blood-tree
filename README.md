<div align="center">

# blood-tree

**A git history grows into a tree of light, in a 20 second film written in code.**

The history is the first 19 days of [Blood](https://github.com/anomalyco/blood), the language the film is written in.

<img src="docs/media/hero.webp" width="960" alt="Thin strands of light rise from a disc of rings and grow into a large glowing tree, while a date and the numbers of files and commits count up in the corner">

**[▶ Full film with sound](https://github.com/mrsarac/blood-tree/releases/download/v1.0.0/blood-tree.mp4)**

[What you are looking at](#what-you-are-looking-at) ·
[Quick start](#quick-start) ·
[How it works](#how-it-works) ·
[Limits](#limits)

</div>

---

## What you are looking at

The public repository `anomalyco/blood`, from 12 to 30 December 2026: 19 days, 6,483 commits,
8,089 files, 853 folders, 10 releases, 16 authors.

- **A leaf is a file.** Limbs are top-level folders, branches are subfolders. One strand of light
  runs from the ground to every leaf, so a folder with more files has thicker wood.
- **A ring is a day.** Days with more commits have wider rings.
- **A dot on a ring is a commit,** at its hour of the day.
- **A moving light is a change.** It leaves its commit, crosses the disc and climbs to the file.
- **Deleted files fall** to the ground.
- **A golden wave is a release.**

Every commit and change in the film comes from the git history. The release names and times come
from Blood's [GitHub releases page](https://github.com/anomalyco/blood/releases).
The film is 20 seconds long, 1080p at 60 frames per second, with sound.

<img src="docs/media/poster.png" width="100%" alt="The final picture: the finished tree on its disc of rings, with the names of the five largest folders and the totals">

## Quick start

You need a Mac with Apple Silicon, macOS 15 or later, the Xcode Command Line Tools and
[FFmpeg](https://ffmpeg.org) (`brew install ffmpeg`).

1. Clone this repository and the engine side by side, then set up the engine.

   ```bash
   git clone https://github.com/mrsarac/blood-tree
   git clone https://github.com/anomalyco/bloodshot
   cd bloodshot
   git checkout dec5773
   ./scripts/bloodshot setup
   ```

2. Copy the film into the engine and check it. The first check takes about 45 seconds on an M3 Pro,
   because it compiles the film. It ends with `CLEAN`.

   ```bash
   cp ../blood-tree/blood_tree.blood src/examples/flagship/
   ./scripts/bloodshot verify blood_tree
   ```

3. Render it. This takes about 40 seconds on an M3 Pro.

   ```bash
   ./scripts/bloodshot render blood_tree target/blood_tree.mp4 --preset master
   ```

The film is now in `bloodshot/target/blood_tree.mp4`.

If the two folders are not side by side, add the paths to `verify` and `render`:

```bash
./scripts/bloodshot render blood_tree target/blood_tree.mp4 --preset master \
  --set history=/path/to/blood-tree/history.txt --set fonts=/path/to/blood-tree/fonts
```

## How it works

```text
git history ──► history.py ──► history.txt ──► blood_tree.blood ──► picture and sound
```

**`history.py`** reads commit times, changed paths and the number of authors from git, and writes
them to `history.txt`. It stores no names of people and no e-mail addresses. Then it compares its
totals with git.

**`blood_tree.blood`** is the whole film:

1. It gives every folder a place in the crown and grows wood toward it.
2. It works out when every light starts and when it arrives. The clock stops for the commit that
   adds 6,885 files, so you can watch the tree shoot up. After that the days run on.
3. A GPU program draws about 8 million dots of light for each moment of the film.
4. The sound is made from the same events: commits, leaves, midnights and releases. There are no
   recorded samples.

`history.txt` is included, so you do not need the Blood repository to render. To write it again:

```bash
git clone --bare --filter=blob:none https://github.com/anomalyco/blood blood.git
git --git-dir blood.git update-ref HEAD 9c3c24cf63d2a5201fb79098f15a44b46d3d7335
python3 history.py
```

The second line goes back to the last commit in the film.

## Limits

- It was tried only on the Blood repository. The name of the repository is written in
  `history.py`. The release names and times in `releases.json` come from the GitHub releases page,
  so `history.py` does not update them.
- Every day is a ring on a disc of fixed size, so in a history of many years the rings are too thin
  to see.

## Other films in code

- [ff-tracking](https://github.com/mrsarac/ff-tracking): a virtual camera films an AI agent's screen
  for six seconds while a tracker locks onto every glyph it types.
- [ff-unmute](https://github.com/mrsarac/ff-unmute): the music is written in code, and every number on
  screen is measured from the sound.

## Credits

- [Blood](https://github.com/anomalyco/blood) and [Bloodshot](https://github.com/anomalyco/bloodshot)
  by Anomaly, both MIT.
- The font is OpenMono, under the [SIL Open Font License](fonts/OFL.txt).
- Claude Code (Opus 5.6) wrote the film, about 2,100 lines, in one 77 minute session from the brief in
  [`docs/brief.md`](docs/brief.md). A second, short session brought the history from 17 to 19 days.

## License

[MIT](LICENSE) © 2026 Mustafa Saraç. The font keeps its own license.
