"""Whose a task's folder is, as one table, for run-watch-test (this computer) and run-watch-ssh-test (another one over SSH).

Each case is a folder given to a task as its "worktree", real ones made by Git, and whether the task owns it. check() asks
every line that depends on it: leftover, orphan, hog (what is spared), swap and both cleanup lines."""
import json
import os
import re
import shutil
import subprocess
import sys
import time

GIT_ENV = {**{k: v for k, v in os.environ.items() if not k.startswith("GIT_")}, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
           "GIT_AUTHOR_DATE": "2026-01-05T10:00:00Z", "GIT_COMMITTER_DATE": "2026-01-05T10:00:00Z"}     # long before the run


def git(folder, *args, check=True):
    return subprocess.run(["git", "-C", folder, "-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "protocol.file.allow=always", *args],
                          check=check, capture_output=True, text=True, env=GIT_ENV)


def repository(folder, *init):
    os.makedirs(folder)
    git(folder, "init", "-q", *init)
    git(folder, "commit", "-q", "--allow-empty", "-m", "first")
    return folder


def age(root, seconds=7200):
    """Nothing in there was written lately."""
    then = time.time() - seconds
    for folder, _, files in os.walk(root, topdown=False):
        for path in [os.path.join(folder, f) for f in files] + [folder]:
            os.utime(path, (then, then), follow_symlinks=False)


def linked(admin_root, *folders):
    """Gives plain folders what makes one a linked worktree: a .git file that names a folder with a commondir file."""
    for folder in folders:
        dot_git, stat = os.path.join(folder, ".git"), os.stat(folder)
        if os.path.lexists(dot_git):
            continue
        admin = os.path.join(admin_root, re.sub(r"\W", "-", folder))
        os.makedirs(admin)
        for path, text in ((os.path.join(admin, "commondir"), "../..\n"), (dot_git, f"gitdir: {admin}\n")):
            with open(path, "w") as f:
                f.write(text)
            os.utime(path, (stat.st_mtime - 7200,) * 2)
        os.utime(admin, (stat.st_mtime - 7200,) * 2)
        os.utime(folder, (stat.st_atime, stat.st_mtime))


class Table:
    """root: an empty place for the repositories. run_dir: the run directory on the computer that is checked. wake(tasks,
    repo) gives the lines of one wake there. tag: what stands after a line's subject (" on den-mac")."""

    def __init__(self, root, run_dir, wake, tag=""):
        self.root, self.run_dir, self.wake, self.tag, self.pid = root, run_dir, wake, tag, 700000
        self.rows_file, self.top_file, self.bin = (os.path.join(root, n) for n in ("rows.json", "top", "bin"))
        at = lambda *n: os.path.join(root, *n)
        main, bare = repository(at("main")), at("bare.git")
        lib = repository(at("lib-origin"))
        git(main, "submodule", "add", "-q", lib, "vendor/lib")
        git(main, "commit", "-q", "-m", "a submodule")
        os.makedirs(at("main", "web"))
        subprocess.run(["git", "clone", "-q", "--bare", main, bare], check=True, env=GIT_ENV)
        repository(at("separate"), "--separate-git-dir", at("separate-git"))
        subprocess.run(["git", "clone", "-q", "--bare", main, at("layout", ".bare")], check=True, env=GIT_ENV)
        with open(at("layout", ".git"), "w") as f:
            f.write("gitdir: ./.bare\n")
        for folder in ("plain", "holder/a", os.path.join(run_dir, "INRUN", "copy")):
            os.makedirs(at(folder))
        repository(at("holder", "a", "deep"))
        self.main, self.integration = main, at("wt", "integration")
        trees = {"INSIDE": at("main", ".worktrees", "in"), "OUTSIDE": at("wt", "out"), "LISTED": at("wt", "listed"),
                 "REMOVED": at("wt", "removed"), "REMOVED-IN": at("main", ".worktrees", "removed"),
                 "HALF": at("main", ".worktrees", "half"), "PRUNED": at("wt", "pruned"),
                 "BACK": at("wt", "back"), "BACK-IN": at("main", ".worktrees", "back"), "CHANGED": at("wt", "changed"),
                 "INTEGRATION": self.integration}
        for name, path in trees.items():
            git(main, "worktree", "add", "-q", path, "-b", "lho/" + name)
        for name in ("BARE-WT", "LAYOUT-WT"):
            trees[name] = at("wt", name.lower())
            git(bare if name == "BARE-WT" else at("layout"), "worktree", "add", "-q", trees[name], "-b", "lho/" + name)
        os.symlink(main, at("main-link"))
        shutil.rmtree(trees["LISTED"])      # before any wake saw it, and Git lists it still
        self.cases = {      # task: (its "worktree", whether it owns that, whether that is there)
            "MAIN": (main, False, True), "MAIN-LINK": (at("main-link"), False, True), "SUBFOLDER": (at("main", "web"), False, True),
            "SUBMODULE": (at("main", "vendor", "lib"), False, True), "SEPARATE": (at("separate"), False, True),
            "BARE": (bare, False, True), "LAYOUT": (at("layout"), False, True), "PLAIN": (at("plain"), False, True),
            "HOLDER": (at("holder"), False, True), "CHANGED": (trees["CHANGED"], False, True),
            "NEVER-SEEN": (at("elsewhere", "gone"), False, False),
            "INSIDE": (trees["INSIDE"], True, True), "OUTSIDE": (trees["OUTSIDE"], True, True),
            "BARE-WT": (trees["BARE-WT"], True, True), "LAYOUT-WT": (trees["LAYOUT-WT"], True, True),
            "REMOVED": (trees["REMOVED"], True, False), "REMOVED-IN": (trees["REMOVED-IN"], True, False),
            "HALF": (trees["HALF"], True, True), "PRUNED": (trees["PRUNED"], True, True),
            "BACK": (trees["BACK"], True, True), "BACK-IN": (trees["BACK-IN"], True, True),
            "LISTED": (trees["LISTED"], True, False), "IN-WORKTREES": (at("worktrees", "gone"), True, False),
            "INRUN": (os.path.join(run_dir, "INRUN", "copy"), True, True), "RUNFOLDER": (None, True, False),
            "INTEGRATION": (self.integration, False, True)}
        for name in self.cases:
            os.makedirs(os.path.join(run_dir, name), exist_ok=True)
        self.stand_ins()

    def stand_ins(self):
        """ps, lsof and top: the rows of rows.json, each [pid, parent, seconds since it started, share of a core, command, program, folder]."""
        os.makedirs(self.bin)
        for name, body in (("ps", f"""
import json, sys, time
for pid, ppid, start, share, args, program, _ in json.load(open({self.rows_file!r})):
    cpu = share * (time.time() - start)
    if "lstart=" in " ".join(sys.argv):
        print(pid, ppid, f"{{share * 100:.1f}}", f"{{int(cpu // 60)}}:{{cpu % 60:05.2f}}", time.strftime("%a %b %d %H:%M:%S %Y", time.localtime(start)), args)
    elif "comm=" in " ".join(sys.argv):
        print(pid, program)
"""), ("lsof", f"""
import json, sys
if "cwd" in sys.argv:
    for row in json.load(open({self.rows_file!r})):
        if row[6]: print(f"p{{row[0]}}\\nn{{row[6]}}")
"""), ("top", f"print(open({self.top_file!r}).read())\n")):
            with open(os.path.join(self.bin, name), "w") as f:
                f.write(f"#!{sys.executable}\n{body}")
            os.chmod(f.name, 0o755)

    def env(self, path):
        return {"RUN_WATCH_PS": os.path.join(self.bin, "ps"), "RUN_WATCH_TOP": os.path.join(self.bin, "top"), "RUN_WATCH_SWAP_GB": "25",
                "RUN_WATCH_DISK_FREE_GB": "150", "RUN_WATCH_PMSET": "true", "RUN_WATCH_IOREG": "true", "PATH": self.bin + ":" + path}

    def look(self, repo, rows, big=(), **more):
        """One wake of a run whose tasks have the table's folders: its lines."""
        with open(self.rows_file, "w") as f:
            json.dump(rows, f)
        with open(self.top_file, "w") as f:
            f.write("PID MEM\n" + "".join(f"{pid} {30 - i}G\n" for i, pid in enumerate(big)))
        old = time.time() - 9000
        return self.wake({name: {"worktree": path, "harness": "other", "launched": old, "merged": old + 1800, "status": "merged", **more}
                          for name, (path, _, _) in self.cases.items()}, repo)

    def processes(self):
        """New ones for each task: one in its folder that holds a core, and an agent in its run folder with a busy child in the
        first folder and one elsewhere. {task: (the first, its agent's child, the child elsewhere)}, rows."""
        found, rows, start = {}, [], time.time() - 1500
        for name, (path, _, _) in self.cases.items():
            there = os.path.realpath(path or os.path.join(self.run_dir, name))      # as lsof gives it
            own, agent, child, away = range(self.pid, self.pid + 4)
            self.pid += 4
            found[name] = (own, child, away)
            rows += [[own, 1, start, 0.95, "tool --serve", "/opt/tool", there], [agent, 1, start, 0.0, "claude --resume x", "/opt/claude", os.path.join(self.run_dir, name)],
                     [child, agent, start, 0.5, "node serve.js", "/opt/node", there], [away, agent, start, 0.5, "node away.js", "/opt/node", "/opt/elsewhere"]]
        return found, rows

    def said(self, lines, word):
        return {int(m[1]) for l in lines if (m := re.match(rf"{word} (\d+){re.escape(self.tag)} ", l))}

    def check(self):
        # The first wake sees them as they are; then they are removed, half removed, come back or become something else.
        self.look(self.main, [])
        paths = {name: path for name, (path, _, _) in self.cases.items()}
        for name in ("REMOVED", "REMOVED-IN", "BACK", "BACK-IN", "CHANGED"):
            git(self.main, "worktree", "remove", paths[name])
        for name in ("BACK", "BACK-IN"):
            os.makedirs(os.path.join(paths[name], "dist"))
        repository(paths["CHANGED"])
        os.unlink(os.path.join(paths["HALF"], ".git"))
        shutil.rmtree(os.path.join(self.main, ".git", "worktrees", "pruned"))
        for folder in (self.root, *(os.path.join(self.run_dir, name) for name in self.cases)):
            age(folder)
        self.look(self.main, [])        # once more, so what is noted now has outlived a look at each
        for repo in (self.main, self.integration):      # the run's own checkout is the main one, or a linked worktree
            self.cases["INTEGRATION"] = (self.integration, repo != self.integration, True)
            self.look(repo, [])
            owned = {n for n, (_, own, _) in self.cases.items() if own}
            there = {n for n, (_, own, exists) in self.cases.items() if own and exists}
            # Over: what stands in a task's folder is its leftover, and its agent's busy child unless it works in a folder that
            # is nobody's.
            found, rows = self.processes()
            lines = self.look(repo, rows)
            self.same("leftover, over", repo, found, self.said(lines, "leftover"), {p for n, pids in found.items() for p in (pids if n in owned else pids[2:])})
            self.same("orphan, over", repo, found, self.said(lines, "orphan"), set())
            self.same("hog, over", repo, found, self.said(lines, "hog"), {found[n][0] for n in found if n not in owned})
            assert not any("not this run's" in l for l in lines if l.startswith("leftover ")), lines
            assert all("if this run started it, stop it" in l for l in lines if l.startswith("leftover ")), lines
            for i in range(0, len(found), 3):       # swap names the three largest
                some = list(found)[i:i + 3]
                swap, = [l for l in self.look(repo, rows, [found[n][0] for n in some]) if l.startswith(f"swap{self.tag}: ")]
                for n in some:
                    assert f"{found[n][0]} tool " in swap and re.search(rf"\b{found[n][0]} tool [0-9.]+ GB \(([^)]*)\)", swap)[1] == (f"task {n}" if n in owned else "not the run's"), (n, swap)
            # Running: the same process is the task's orphan, spared as a hog; in a removed folder it is a leftover.
            found, rows = self.processes()
            lines = self.look(repo, rows, status="running")
            self.same("orphan, running", repo, found, self.said(lines, "orphan"), {found[n][0] for n in there | {"RUNFOLDER"}})
            self.same("leftover, running", repo, found, self.said(lines, "leftover"), {found[n][0] for n in owned - there - {"RUNFOLDER"}})
            self.same("hog, running", repo, found, self.said(lines, "hog"), {found[n][0] for n in found if n not in owned})
            # Cleanup, with nothing left running: only for a folder that is there and the task's, by Git's own command.
            for more, words in (({}, "still exists"), ({"cleaned": time.time()}, "marked cleaned, but")):
                lines = [l for l in self.look(repo, [], **more) if l.startswith("cleanup ")]
                got = {re.match(rf"cleanup (\S+?){re.escape(self.tag)}: ", l)[1]: l for l in lines}
                assert set(got) == there and all(words in l for l in lines), (repo, more, sorted(set(got) ^ there), lines)
                assert not any(re.search(r"remove (the|its) (folder|worktree)|remove worktree|rm -", l) for l in lines), lines
                for name, line in got.items():
                    command = re.search(r"git -C (\S+) worktree remove (\S+) \(never --force", line)
                    assert not command or 0 < line.find('"Lasting disk"') < command.start(), line    # what should last is moved first
                    assert bool(command) == (not more) and (more or command[2] == os.path.realpath(paths.get(name, self.integration))), line
                    if name in ("OUTSIDE", "BARE-WT", "INSIDE") and not more:     # the repository named is the one that has it
                        assert os.path.realpath(command[2]) in git(command[1], "worktree", "list", "--porcelain").stdout, line

    def same(self, what, repo, found, got, want):
        """Fails with the cases that differ, and which process of each: its own, its agent's child there, or the child elsewhere."""
        name = {pid: f"{n} ({part})" for n, pids in found.items() for pid, part in zip(pids, ("own", "child", "elsewhere"))}
        assert got == want, (what, os.path.relpath(repo, self.root), "said wrongly", sorted(name.get(p, p) for p in got - want), "missing", sorted(name.get(p, p) for p in want - got))
