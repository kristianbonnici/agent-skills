# Where space goes on a Mac, and the traps

## Where to look

The scan covers three levels of the home folder. For a closer look:

| Place | What collects there |
|---|---|
| `~/.local/state`, `~/.local/share` | Tools' working copies and backups, the likeliest place for forgotten gigabytes |
| `~/Library/Application Support` | App data, including apps no longer installed, and backups named after them |
| `~/Library/Caches`, `~/.cache` | Caches, downloaded browsers, models |
| `~/Library/Containers` | Sandboxed apps' data, some apps' virtual disks included |
| Folders named like `backup`, `backups_<date>`, `<name>.backup-<date>`, `pre-<version>` | One-off backups nobody came back to |
| Tool version folders | Playwright, Puppeteer, editor extensions, runtimes: several versions side by side |
| `$TMPDIR`, `/private/tmp` | Temporary files; only those not touched for days |
| `~/Library/Mobile Documents` | iCloud Drive files stored on this Mac as well as in iCloud |
| `~/Downloads` | Installers already installed (`.dmg`): mention them, they're the owner's files |

## Clearing with the tool's own command

A command removes all it says below, not just what you listed, so describe that much in the report (SKILL.md, sections 5 and 6).

| Tool | Command | What it removes, and notes |
|---|---|---|
| Homebrew | `brew cleanup --prune=all` | Every old version of every formula and all cached downloads. `brew cleanup <formula>` for one. |
| uv | `uv cache clean` | The whole cache. `uv cache clean <package>` for one. |
| npm | `npm cache clean --force` | The whole package cache. Leaves `~/.npm/_npx`, which is often the bigger part. Delete that only when no process runs from it (`ps -axo command \| grep '/.npm/_npx/'`): MCP servers often do. |
| pnpm | `pnpm store prune` | Frees only packages no project uses. What stays is hard-linked into projects, so deleting the store frees little. |
| Bun | `bun pm cache rm` | Refuses to work outside a project. Run it from one, or remove `~/.bun/install/cache`, which is purely a cache. |
| Cargo | Remove `~/.cargo/registry/cache` and `~/.cargo/registry/src` | Keep the index. |
| Ollama | `ollama rm <model>` | Never delete from `~/.ollama/models/blobs`: blobs are shared between models. |
| Docker | `docker --context <engine> image rm <ID>` | One image per command, by the ID `docker --context <engine> image ls` printed; refused while a container uses it. No `prune` and no build cache: those take more than the item, or act on whichever engine or builder is selected ("Other tools' machines" below). |
| Hugging Face | Remove `~/.cache/huggingface/hub/models--<org>--<name>` | Each model is its own folder. An app may load from here: check first. |

## Shared stores

These hold many things under one folder, and deleting the folder isn't a choice to offer:

| Store | Why | Offer instead |
|---|---|---|
| `~/.ollama/models/blobs` | Every Ollama model lives here, sharing files | Each model from `ollama list` that's unused, one item each |
| pnpm's store (`~/Library/pnpm/store`) | Hard-linked into projects, so deleting it frees little | `pnpm store prune` |
| `~/.npm/_npx` | MCP servers may be running from it | All of it, only when no process runs from it |
| A tool's virtual disk, such as `Docker.raw` | Holds every image, container and volume, or a whole computer | What the tool lists inside it: "Virtual disks" below |

## Virtual disks

One file holds everything a tool's Linux machine, or a whole VM, keeps. On this Mac it uses what was ever written inside and not trimmed since, up to its cap: a plain listing shows the cap (`ls -l`), `du -k` what it uses. The scan finds these by general signs, so expect tools not listed here: treat one as another tool's machine, and find its status and listing commands in its `--help`.

Which tool it is decides what you may do:

- **cua's Linux machine** is private to cua: start it, look, clear and trim as "cua's Linux machine" below says.
- **Other tools' machines** (the next table): start and stop nothing, and run no cleanup that picks what goes. A start can rewrite the owner's settings for `docker`, `podman` or `kubectl`, and a `prune` acts on whichever engine or builder is selected.
- **A whole computer or a disk image** (the table after it): one item, the owner's call.

### Other tools' machines

1. **Is it running?** Ask with the first command of its row and no other, because some tools start their machine for anything else. If it isn't, report the disk's size and growth as "not looked inside", say the owner can start the tool and ask for another look, and stop there.
2. **Have the engine say who it is.** An address doesn't prove it: one tool's socket can link to another's, or lead to another computer. Use the tool's own named context from `docker context ls`, with a `unix://` endpoint and never `default`, and give it in every command. `docker --context <engine> info --format '{{.OperatingSystem}} / {{.Name}}'` must name the disk's tool: `Docker Desktop / docker-desktop`, `OrbStack / orbstack`, or for Colima its Linux and `colima` (`colima-<profile>` for another profile). Podman and Apple's `container` have no such answer that tells two machines or stores apart, so theirs is always "not looked inside": the owner clears them. Any other answer, or none: "not looked inside". Not covered: another computer's engine of the same tool that the owner forwards onto this tool's own socket; the item still shows them which images go.
3. **Offer single images from its listing,** each with the engine's context, what it called itself and the image's ID in the item, so the owner chooses exactly what goes. Never a volume, a container or the whole machine: those hold data, so they are the owner's to clear.
4. **Clear by that ID.** Right before it, run step 2's check and the listing again: the same answer and the same ID, or leave the item. One command each, never with `--force`. Anything wider, such as every unused image or the build cache, is the owner's to run: say what it removes, and that a `prune` on the command line acts on whichever engine and builder is selected.
5. **Measure the disk's file with `du -k`.** If it didn't shrink, say so with the last column: that step is the owner's too.

Versions these were written for: Docker 29.8, Colima 0.10.3, Lima 2.2.0, Lume 0.6.1. Check `--help` before you run one.

| Tool, and its disk | Running? | Look inside | Clear one thing | How the space comes back |
|---|---|---|---|---|
| **Docker Desktop**, `~/Library/Containers/com.docker.docker/Data/vms/0/data/Docker.raw` | `docker desktop status` | `docker --context <engine> image ls` | `docker --context <engine> image rm <ID>` | By itself within minutes. Lowering the disk's size in Settings deletes everything in it |
| **Colima**, `~/.colima/_lima/` | `colima list` | As Docker Desktop | As Docker Desktop | When Colima next starts |
| **OrbStack**, `~/Library/Group Containers/HUAQ24HBR6.dev.orbstack/data/` | `orb status` | As Docker Desktop | As Docker Desktop | By itself |
| **Podman machine**, `~/.local/share/containers/podman/machine/` | `podman machine list` | The owner's | The owner's | `fstrim` inside the machine; Podman doesn't promise it |
| **Apple's `container`**, its application data folder | `container system status` | The owner's | The owner's | By itself |

### Whole computers and disk images

Each is one item: everything in it goes. Don't start one just to look.

| Tool, and its disk | List | Delete, once the owner chose it |
|---|---|---|
| **Lume**, `~/.lume/<vm>/` | `lume ls` | `lume delete <vm>` |
| **Tart**, `~/.tart/vms/` | `tart list` | `tart delete <vm>` |
| **Lima**, `~/.lima/<instance>/`, `~/.lima/_disks/` | `limactl list`, `limactl disk list` | `limactl delete <instance>`, `limactl disk delete <disk>` |
| **UTM**, `<name>.utm` | UTM's window | The owner deletes it in UTM |
| **Android emulator**, `~/.android/avd/<name>.avd/` | `emulator -list-avds`, `sdkmanager --list` | `avdmanager delete avd -n <name>`; a system image, `sdkmanager --uninstall "<package>"` |
| **A `.sparsebundle` or `.sparseimage`** | Only when the owner asks, never on a scheduled run: `hdiutil attach -readonly -nobrowse <image>`, then `hdiutil detach <mount point>`. A plain mount can write to it | The owner's work, often a backup |

### cua's Linux machine

cua keeps its containers in a Colima machine of its own (profile `cua`) and stops it about two minutes after the last Linux Space ends. So its automatic cleanup, and `cua cache prune`, usually run while the images can't be seen. `cua cache du` then says "container engine not reachable: SDK container images and containers are not counted".

Written for cua 0.31.18. `cua cache du` and `cua cache ls` list what it keeps. `cua cache prune` removes the least recently used cache down to its budget, and orphans; `--all` every unused entry; neither a sandbox or what one uses. To look, start the machine (its version folder's name changes with updates); it touches none of the owner's settings, so it needs no question, but never on a scheduled run:

```sh
r=~/.cua/runtimes/linux; c=$(ls -d "$r"/colima-*/ | sort -V | tail -1); : "${c:?no Colima here}"
cua_colima() { env -u KUBECONFIG -u DOCKER_HOST -u DOCKER_CONTEXT -u COLIMA_PROFILE HOME="$r/home" DOCKER_CONFIG="$r/home/.docker" COLIMA_HOME="$r/vm" LIMA_HOME="$r/vm/_lima" PATH="${c}bin:${c}lima/bin:$PATH" "${c}bin/colima" "$@"; }
cua_colima list                           # read-only: is it running? If cua isn't listed, stop here: a start would make a new machine
cua_colima start cua --activate=false --ssh-config=false --save-config=false
cua cache du; cua cache prune --dry-run   # then, once the owner chose it: cua cache prune
cua_colima ssh -p cua -- sudo fstrim -av   # frees the blocks on the Mac; that sudo is the machine's own
cua_colima stop cua                       # only if it was stopped before, and also when a step failed
```

cua's daemon stops a machine with no Space in it at its five-minute check, so a step may find it stopped: start it again. Never stop it while a Space runs (`cua sb ls`).

**What fills it:** two makers, each with its own switch. Turning one off leaves the other.

- **The automatic pool.** With `pool.auto` on (the default), cua prepares images so a new Linux Space opens at once, and makes them again each time the base image updates, which can be several times a day; the old ones stay while the cleanup can't see them. `cua config set pool.auto off` turns it off, but cua's daemon was seen to keep the value it started with, so nothing changes until the daemon starts again. `cua config list` shows the saved value and where it comes from, not the one the daemon uses, and `cua config unset pool.auto` brings the default back.
- **Cua Spaces' [Warm start](https://cua.ai/docs/spaces/guides/warm-start)** (read on 2026-12-23) keeps one hidden Linux Space ready whatever `pool.auto` says, with a saved copy of about 5.7 GB. It is always on and has no setting: only `CUA_WARM_START=0` in the daemon's own environment turns it off, which cua calls an emergency override. It gives the waiting Space back after 30 minutes without a new one, so the saved copy, not the Space, is what stays and what to look for.

The cost of turning off either: the next Linux Space takes a minute or two to start. The daemon serves every Space and starts with Cua Spaces, so restart it only with no Space running (`cua sb ls`) and with the owner's yes; else the change waits for the next start. Record "not confirmed" until all three hold, counting from when the daemon started with the new value, not from when you saved it:

1. The daemon has started since you saved the change.
2. A new base image has come since that start: it is their usual trigger, and one listed in `cua cache ls` with a later date is expected, not a sign that something is still on. Without one, finding nothing new shows nothing.
3. A round after that finds, in `cua cache ls`, no prepared image and no saved copy of Warm start's made since that start. Older ones only wait to be cleared. No hidden Space in `cua sb ls` proves nothing, because it goes away by itself after 30 minutes.

Turning off only one of the two can confirm only that one's part:
- **Only the pool:** that no prepared image was made since that start. Warm start still makes its saved copy, so the entry says "Warm start left on", and one new copy is expected. An image you can't place as either's keeps the entry "not confirmed".
- **Only Warm start:** that no saved copy was made since that start. The pool still makes images again with each new base image, so the disk goes on filling, and the entry says "pool left on".

## Editor extensions

VS Code, Cursor and their forks keep old versions beside the new. Each extensions folder has an `extensions.json` listing what's in use: remove only folders it doesn't list, and only for an extension with a listed version. Don't work out "newest" from the version numbers.

## Traps

- **"Operation not permitted" is not empty.** macOS privacy controls hide folders such as `~/.Trash`, and `du` carries on past them. Report what it couldn't read.
- **`du` shows 0 for iCloud files that aren't downloaded,** and a folder can look almost empty on this Mac while holding gigabytes in iCloud. Removing an iCloud folder removes it from iCloud too, so look at what's in it, not its local size.
- **New iCloud files stay downloaded.** "Remove Download" in Finder (`brctl evict <path>`) frees this Mac and keeps the file in iCloud. It isn't deletion.
- **Hard links and clones:** the same data can show up under several paths, as in pnpm projects, or as VMs cloned from one another, whose disks each count in full. Measure what a deletion freed with `df -k ~` before and after, not by adding up `du`.
- **`df` moves by itself:** macOS and running apps use and release space while you work, and iCloud frees purgeable space, so small differences mean nothing.
- **zsh aborts the whole command when any pattern matches nothing:** `rm -f a b*` then deletes nothing, not even `a`. Expect it, or pass exact paths.
- **Temp folders hold macOS's own service folders** (`com.apple.*`, `TemporaryItems`). Filter by your own items and by age, and don't delete those.
- **An app folder can be in use with no window open:** menu bar apps and background agents count. Look at processes, not at what's on screen.
- **A LaunchAgent pointing at a removed app** keeps failing quietly. Unload it (`launchctl bootout gui/$(id -u)/<label>`) before removing its plist.
- **A build folder can be running:** a local app or MCP server may start from a project's `dist` or `target` folder, and the file a LaunchAgent starts may be inside a project. Check before clearing.
