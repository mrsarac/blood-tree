# The brief

> This is the brief Claude Code got for the film. It was edited only for privacy: private paths, names and references to unreleased projects are gone. Files carry the names they have in this repository.

# A git repository grows into a tree, 20 second trial film

You are the author. A coordinator runs the work, the owner owns the project. Reports and notes to the coordinator in Turkish, short. Code, comments and every word inside the film in English, because it will be open source later.

Paths used below:
- `E`, your working directory. It is a checkout of anomalyco/bloodshot at `dec5773`, already set up and proven: `copper_relay` verifies CLEAN and renders 150 frames of 1080p60 in 5 seconds on this Mac.
- `P`, the project folder.

## Why

This round answers one question: **is the film beautiful enough to go on?** If the owner does not like it, the project stops here.

## The film

Subject: the public repository anomalyco/blood, the language the film itself is written in. 20 seconds, 1920x1080, 60 fps, h264 mp4 with sound.

What must be readable without an explanation:
- The repository starts as almost nothing and becomes a large tree.
- Main limbs are the top-level folders, smaller branches are subfolders, leaves are files. Only the biggest limbs carry a name.
- Time is visible: rings on the ground disc, one per day, and a date.
- A commit is light that travels to the place it changed. With about 5,400 commits they become a stream; single ones should still be visible at the quiet start.
- Deleted files leave the tree. Releases are the big moments.
- The end holds a composed final picture for at least 2 seconds with the repository name and a few true numbers.

Everything that moves comes from the data. No invented commits, no random events. Seeded variation of shape is fine.

Look: near-black background, warm amber, pale cyan for fresh activity, off-white points, thin lines, OpenMono type (`P/fonts/`). Go further than that: this is a film, with depth, camera, light and rhythm. Direction, staging and pacing are yours.

Sound: synthesised with the engine, tied to real events in the film. No samples from elsewhere.

## Data

- `P/blood.git` is a bare clone without file contents (blobs are not there). Paths, dates and tree changes are complete. Read it offline: set `GIT_NO_LAZY_FETCH=1`, use `--no-renames`, never fetch.
- `P/releases.json` has the release names and times.
- History is uneven: 2 commits before 22 December, then 350 to 1,000 per day. Decide how film time maps to real time and say so in your report.
- Never read, store or show e-mail addresses. Do not show people's names either; a count of commit authors is fine.
- Write one extractor, `P/history.py` (Python standard library only), that turns the repository into a compact data file the film reads. Same input, same output.

## Where you write

- `E/src/examples/flagship/blood_tree.blood`, plus `blood_tree_*.blood` next to it if you need to split it.
- Anything inside `P/`.
- Renders go to `E/target/`. Nothing else in `E` changes. If the engine lacks something, work around it and mention it in the report.

Learn the engine from `E/AGENTS.md`, `E/skills/bloodshot/` and `E/docs/`. They are reference material for the engine; this brief decides the task.

## Order of work

1. Extractor and data. Check the totals against git.
2. **First evidence: a sheet of 6 stills** of the rough film. Look at it critically before you polish anything. If the tree does not read as a tree, change the approach now.
3. The film. Render, look at frames across the whole length, fix, render again.
4. The mp4, a sheet of 12 frames in order, and the final picture at full size.

## Done when

- `./scripts/bloodshot verify blood_tree` says CLEAN, and the engine's `qa` passes on the mp4.
- No more than 2 flashes in any second.
- Names never overlap or get cut off, and are readable at half size.
- The numbers in the film equal the numbers from git.
- You have looked at the final mp4's frames yourself, not only at stills.

Stop there. No command line tool, no packaging, no README, no second repository, no commit, no push, no network.

## Final report, in Turkish, at most 25 lines

What the film shows, how time is mapped, what is weak in your own opinion, what the engine could not do, which checks ran with their results, and whether the same code would work for another repository (what is hard-wired to blood).
