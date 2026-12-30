"""Turn a git history into the compact text file the film reads.

    python3 history.py [repository.git]     write history.txt and check it against git

Without an argument it reads the bare clone `blood.git` next to this file. Release names and
times come from `releases.json`.

Reads only commit times, tree changes and author names. Names are counted in memory and
never written. E-mail addresses are never asked for. Nothing is fetched: a missing object is an
error, not a download. The same repository always gives the same bytes.

File format, one record per line, sections in this order:

    history 1
    repo <owner/name>
    totals <commits> <authors> <files> <folders> <releases>
    folder <parent> <name>              folder 0 is the root and is not listed
    path <folder> <name>                numbered from 0 in order of first appearance
    release <unix time> <name>
    commit <unix time> <change> ...     in git order, times never run backwards

A change is a path number: "+7" adds it, "-7" deletes it, "7" modifies it. "+7:40" adds the 40
paths from 7 on.
"""
import calendar
import json
import os
import subprocess
import sys
import time

P = os.path.dirname(os.path.abspath(__file__))
REPO = "anomalyco/blood"
GIT_DIR = sys.argv[1] if len(sys.argv) > 1 else os.path.join(P, "blood.git")
OUT = os.path.join(P, "history.txt")
ENV = dict(os.environ, GIT_NO_LAZY_FETCH="1", TZ="UTC", LC_ALL="C")


def git(*args):
    return subprocess.run(["git", "--git-dir", GIT_DIR, *args], env=ENV, check=True,
                          stdout=subprocess.PIPE).stdout


def text(raw):
    """A path as text on one line."""
    return raw.decode("utf-8", "replace").replace("\\", "\\\\").replace("\n", "\\n")


def read_commits():
    """Yield (committer time, [(kind, path)]) from the first commit to the last."""
    raw = git("log", "--reverse", "--first-parent", "-m", "--no-renames", "--raw", "-z",
              "--no-abbrev", "--format=%x01%ct", "HEAD")
    for block in raw.split(b"\x01")[1:]:
        head, _, rest = block.partition(b"\x00")
        fields = rest.lstrip(b"\n").split(b"\x00")
        changes = []
        for i in range(0, len(fields) - 1, 2):
            meta = fields[i].lstrip(b"\n").split(b" ")
            changes.append((meta[4][:1].decode(), text(fields[i + 1])))
        yield int(head), changes


def spans(numbers):
    """Adds are numbered in order, so a commit's new paths form one run per gap."""
    out = []
    for n in numbers:
        if out and out[-1][0] + out[-1][1] == n:
            out[-1][1] += 1
        else:
            out.append([n, 1])
    return ["+%d" % a if c == 1 else "+%d:%d" % (a, c) for a, c in out]


def build():
    folders = {"": 0}
    folder_lines = []
    paths = {}
    path_lines = []
    commit_lines = []
    alive = set()

    def folder(path):
        if path in folders:
            return folders[path]
        parent, _, name = path.rpartition("/")
        up = folder(parent)
        folders[path] = len(folders)
        folder_lines.append("folder %d %s" % (up, name))
        return folders[path]

    clock = 0
    clamped = 0
    for when, changes in read_commits():
        clamped += when < clock
        clock = max(clock, when)
        added, rest = [], []
        for kind, path in changes:
            if path not in paths:
                parent, _, name = path.rpartition("/")
                path_lines.append("path %d %s" % (folder(parent), name))
                paths[path] = len(paths)
            n = paths[path]
            if kind == "A":
                alive.add(path)
                added.append(n)
            elif kind == "D":
                alive.discard(path)
                rest.append("-%d" % n)
            else:
                rest.append("%d" % n)
        commit_lines.append(" ".join(["commit %d" % clock] + spans(sorted(added)) + rest))

    releases = []
    with open(os.path.join(P, "releases.json"), encoding="utf-8") as f:
        for r in json.load(f):
            at = calendar.timegm(time.strptime(r["time"], "%Y-%m-%dT%H:%M:%SZ"))
            releases.append((at, r["name"]))
    releases.sort()

    authors = len(set(git("log", "--first-parent", "--format=%an", "HEAD").splitlines()))
    live_folders = set()
    for path in alive:
        up = path.rpartition("/")[0]
        while up and up not in live_folders:
            live_folders.add(up)
            up = up.rpartition("/")[0]
    head = [
        "history 1",
        "repo " + REPO,
        "totals %d %d %d %d %d" % (len(commit_lines), authors, len(alive), len(live_folders), len(releases)),
    ]
    lines = head + folder_lines + path_lines + ["release %d %s" % r for r in releases] + commit_lines
    return "\n".join(lines) + "\n", clamped


def replay(data):
    """Read the written file back the way the film does and return what it says."""
    folders, paths, alive = [""], [], set()
    seen = dict(commits=0, added=0, modified=0, deleted=0, releases=0, biggest=0)
    totals, first, last = None, None, None
    for line in data.splitlines():
        kind, _, rest = line.partition(" ")
        if kind == "totals":
            totals = [int(x) for x in rest.split(" ")]
        elif kind in ("folder", "path"):
            up, _, name = rest.partition(" ")
            full = folders[int(up)] + "/" + name if int(up) else name
            (folders if kind == "folder" else paths).append(full)
        elif kind == "release":
            seen["releases"] += 1
        elif kind == "commit":
            when, *changes = rest.split(" ")
            first = first or int(when)
            assert last is None or int(when) >= last
            last = int(when)
            seen["commits"] += 1
            before = seen["added"]
            for c in changes:
                if c[0] == "+":
                    a, _, n = c[1:].partition(":")
                    for k in range(int(a), int(a) + int(n or 1)):
                        assert paths[k] not in alive
                        alive.add(paths[k])
                        seen["added"] += 1
                elif c[0] == "-":
                    alive.remove(paths[int(c[1:])])
                    seen["deleted"] += 1
                else:
                    assert paths[int(c)] in alive
                    seen["modified"] += 1
            seen["biggest"] = max(seen["biggest"], seen["added"] - before)
    return seen, totals, alive, first, last


def by_top_folder(paths):
    out = {}
    for path in paths:
        top, slash, _ = path.partition("/")
        if slash:
            out[top] = out.get(top, 0) + 1
    return out


def check(data):
    """Compare the file with separate questions to git. Any difference stops the run."""
    seen, totals, alive, first, last = replay(data)
    tree = {text(p) for p in git("ls-tree", "-r", "--name-only", "-z", "HEAD").split(b"\x00") if p}
    tree_folders = [p for p in git("ls-tree", "-r", "-d", "--name-only", "-z", "HEAD").split(b"\x00") if p]

    def touched(kind):
        out = git("log", "--first-parent", "--no-renames", "--diff-filter=" + kind, "--name-only", "-z", "--format=", "HEAD")
        return len([p for p in out.split(b"\x00") if p.strip()])

    adds = git("log", "--first-parent", "--no-renames", "--diff-filter=A", "--name-only", "-z", "--format=%x01", "HEAD")
    biggest = max(len([p for p in block.split(b"\x00") if p.strip()]) for block in adds.split(b"\x01")[1:])
    days = [int(x) // 86400 for x in git("log", "--first-parent", "--format=%ct", "HEAD").split()]
    ours_by_top, git_by_top = by_top_folder(alive), by_top_folder(tree)

    rows = [
        ("commits", seen["commits"], int(git("rev-list", "--first-parent", "--count", "HEAD"))),
        ("with side branches", seen["commits"], int(git("rev-list", "--count", "HEAD"))),
        ("days", last // 86400 - first // 86400 + 1, max(days) - min(days) + 1),
        ("new in one commit", seen["biggest"], biggest),
        ("authors", totals[1], len(git("shortlog", "-s", "--first-parent", "HEAD").splitlines())),
        ("files at the end", len(alive), len(tree)),
        ("folders at the end", totals[3], len(tree_folders)),
        ("files added", seen["added"], touched("A")),
        ("files modified", seen["modified"], touched("M")),
        ("files deleted", seen["deleted"], touched("D")),
        ("header commits", totals[0], seen["commits"]),
        ("header files", totals[2], len(alive)),
        ("header releases", totals[4], seen["releases"]),
    ]
    for top in sorted(git_by_top, key=lambda t: (-git_by_top[t], t))[:5]:
        rows.append(("files in " + top, ours_by_top.get(top, 0), git_by_top[top]))
    bad = alive != tree
    for name, ours, theirs in rows:
        bad |= ours != theirs
        print("%-20s %7d %7d  %s" % (name, ours, theirs, "same" if ours == theirs else "DIFFERENT"))
    print("path list at the end  %s" % ("same" if alive == tree else "DIFFERENT"))
    print("first commit %s, last commit %s" % tuple(
        time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(t)) for t in (first, last)))
    return not bad


def main():
    data, clamped = build()
    again, _ = build()
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(data)
    with open(OUT, encoding="utf-8", newline="\n") as f:
        ok = check(f.read())
    print("built twice, bytes %s" % ("same" if again == data else "DIFFERENT"))
    print("%d commits carried an earlier time than the one before; they keep git's order" % clamped)
    print("%s, %d bytes" % (os.path.basename(OUT), len(data.encode())))
    return 0 if ok and again == data else 1


sys.exit(main())
