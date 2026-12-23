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
| Docker | `docker image prune`, `docker builder prune` | Images with no tag (`-a`: every image no container uses), and the build cache. `docker system prune` also removes every stopped container and unused network, so a stopped container's data goes too: use it only when the owner chose that. All need Docker running, and act on whichever engine is selected: name it ("The right engine" below). |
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

One file holds everything a tool's Linux machine, or a whole VM, keeps. On this Mac it uses what was ever written inside and not trimmed since, up to its cap: a plain listing shows the cap (`ls -l`), `du -k` what it uses. The scan finds these by general signs, so expect tools not listed here: find such a tool's own `list`, `df` and `prune` in its `--help`.

1. **Which machine holds it, and is it running?** Ask the tool with the command the last column names for it and no other, because some tools start their machine for anything else. The machine must be in that list: its name is the one to give in every command about it, and the disk's folder can carry another (Colima's `default` is in `colima`; a Lima disk belongs to the instance whose `lima.yaml` names it under `additionalDisks`). Not in the list means gone or unknown: report that and start nothing, because Colima and Lima make a new machine for a name they don't know. On a scheduled run, stop here when it isn't running.
2. **Start it only if you must, and keep the owner's settings.** The start commands below carry the flags for that; for another tool, read what its `start --help` says it saves, and ask the owner if that's unclear. Note the saved default first, without the shell's own overrides: `env -u DOCKER_CONTEXT -u DOCKER_HOST docker context show`, or the default in `podman system connection list`.
3. **Look with the tool's listing.** A tool's cleanup sees only what its running machine tells it.
4. **Clear with the tool's command,** never by deleting the file.
5. **Trim,** so the freed blocks leave the file: `sudo fstrim -av` inside the Linux machine. That `sudo` is the machine's, not the Mac's.
6. **Leave it as you found it, also when a step failed.** Stop the machine if you started it. If the saved default from step 2 changed, put it back: `env -u DOCKER_CONTEXT -u DOCKER_HOST docker context use <before>`, or `podman system connection default <before>`. Then measure the file with `du -k`.

**The right engine.** `docker` acts on whichever engine is selected, which can be another tool's or one on another computer. Give it the disk's own socket, which overrides any selection: `docker -H "unix://$HOME/<socket>"`, with `.docker/run/docker.sock` for Docker Desktop, `.orbstack/run/docker.sock` for OrbStack and `.colima/<profile>/docker.sock` for Colima. It is there only while the machine runs; without it, clear nothing. `<docker>` below stands for this whole command. For Podman, name the machine's connection, from `podman system connection list`. Use the same one for looking, rechecking and clearing.

Versions these were written for: cua 0.31.18 (with Colima 0.10.3 and Lima 2.2.0), Lume 0.6.1, Docker 29.8. Check `--help` before you run one.

| Tool, and its disk | Look inside | Clear, and what it removes | Start, stop and trim |
|---|---|---|---|
| **cua**, `~/.cua/runtimes/linux/vm/_lima/_disks/colima-cua/datadisk` | `cua cache du`, `cua cache ls`. "container engine not reachable" means its images were not counted | `cua cache prune --dry-run`, then `cua cache prune`: least recently used cache down to its budget, and orphans. `--all` removes every unused entry. Neither removes a sandbox or what one uses | See "cua's Linux machine" below |
| **Docker Desktop**, `~/Library/Containers/com.docker.docker/Data/vms/0/data/Docker.raw` | `<docker> system df -v` | `<docker> image prune` removes untagged images, `-a` every image no container uses; `… builder prune` the build cache. `… volume prune` deletes data: only as an item of its own | `docker desktop status`, `docker desktop start`, `docker desktop stop`. Shrinks after images are deleted, within minutes; `<docker> run --rm --privileged --pid=host docker/desktop-reclaim-space` forces it. Lowering the disk's size in Settings deletes everything in it |
| **Colima**, `~/.colima/_lima/` | Docker's command above | Docker's commands above. `colima prune` removes only cached downloads, every profile's; `colima delete --data <profile>` everything | `colima list` tells. `DOCKER_CONFIG=$(mktemp -d) colima start <profile> --activate=false --ssh-config=false --save-config=false`, `DOCKER_CONFIG=$(mktemp -d) colima stop <profile>`: the empty folder keeps Colima from adding and removing Docker contexts among the owner's, and the last flag from saving the others as settings. Trims when it starts, or `colima ssh -p <profile> -- sudo fstrim -av`. The first profile is `default` |
| **Lima**, `~/.lima/<instance>/`, `~/.lima/_disks/` | `limactl list`, `limactl disk list`; inside, `limactl shell <instance> df -h` | `limactl delete <instance>` and `limactl disk delete <disk>` remove all of it; `limactl prune` cached downloads, every instance's | `limactl list` tells. `limactl start <instance>`, `limactl stop <instance>`, `limactl shell <instance> sudo fstrim -av` |
| **OrbStack**, `~/Library/Group Containers/HUAQ24HBR6.dev.orbstack/data/` | `orb list`, Docker's command above | Docker's commands above; `orb delete <machine>` a whole Linux machine | `orb status`, `orb start`, `orb stop`. Shrinks by itself |
| **Podman machine**, `~/.local/share/containers/podman/machine/` | `podman --connection <connection> system df -v` | `podman --connection <connection> system prune` removes stopped containers, unused networks and untagged images, `--all` every unused image, `--volumes` data too; `podman machine rm <name>` the whole machine | `podman machine list` tells. `podman machine start --update-connection=false <name>` (without the flag where `--help` doesn't list it), `podman machine stop <name>`, `podman machine ssh <name> sudo fstrim -av` (measure: Podman doesn't promise it) |
| **Apple's `container`**, its application data folder: the tool's own commands may clear it, though its name starts with `com.apple.` | `container system df` | `container image prune` removes untagged images, `--all` every unused one; `container prune` stopped containers | `container system status`, `container system start`, `container system stop` |
| **Lume**, `~/.lume/<vm>/` | `lume ls`, `lume images` | `lume delete <vm>` a whole VM, the owner's call; `lume prune` every cached image | Each VM is its own disk: nothing to trim unless files were cleared inside |
| **Tart**, `~/.tart/vms/`, `~/.tart/cache/` | `tart list` | `tart delete <vm>` a whole VM; `tart prune --older-than=<days>` pulled images and installers not used since | As for Lume |
| **UTM**, `<name>.utm` | UTM's window, or its AppleScript `virtual machines` | Delete the VM in UTM: its data goes too | Trim in the guest, shut it down, then "Reclaim Space" in the drive's settings (experimental: back up first, and no snapshots) |
| **Android emulator**, `~/.android/avd/<name>.avd/` | `emulator -list-avds`; `sdkmanager --list` for system images | `avdmanager delete avd -n <name>` a whole device; `emulator @<name> -wipe-data` its apps and data; `sdkmanager --uninstall "<package>"` a system image | Nothing to start |
| **A `.sparsebundle` or `.sparseimage`** | Only when the owner asks, never on a scheduled run: `hdiutil attach -readonly -nobrowse <image>`, then `hdiutil detach <mount point>`. It's often a backup, and a plain mount can write to it | The owner's work | `hdiutil compact <image>` once unmounted |

### cua's Linux machine

cua keeps its containers in a Colima machine of its own (profile `cua`) and stops it about two minutes after the last Linux Space ends. So its automatic cleanup, and `cua cache prune`, usually run while the images can't be seen. `cua cache du` then says "container engine not reachable: SDK container images and containers are not counted".

To look, start the machine (its version folder's name changes with updates):

```sh
r=~/.cua/runtimes/linux; c=$(ls -d "$r"/colima-*/ | sort -V | tail -1); : "${c:?no Colima here}"
cua_colima() { env -u DOCKER_HOST -u DOCKER_CONTEXT -u COLIMA_PROFILE HOME="$r/home" DOCKER_CONFIG="$r/home/.docker" COLIMA_HOME="$r/vm" LIMA_HOME="$r/vm/_lima" PATH="${c}bin:${c}lima/bin:$PATH" "${c}bin/colima" "$@"; }
cua_colima list                           # read-only: is it running?
cua_colima start cua --activate=false --ssh-config=false --save-config=false
cua cache du; cua cache prune --dry-run   # then, once the owner chose it: cua cache prune
cua_colima ssh -p cua -- sudo fstrim -av
cua_colima stop cua                       # only if it was stopped before
```

cua's daemon stops a machine with no Space in it at its five-minute check, so a step may find it stopped: start it again. Never stop it while a Space runs (`cua sb ls`).

**What fills it:** the warm pool. With `pool.auto` on (the default), cua prepares images so a new Linux Space opens at once, and makes them again each time the base image updates, which can be several times a day; the old ones stay while the cleanup can't see them. `cua config set pool.auto off` stops that. The cost: the first Linux Space takes a minute or two to start. `cua config list` shows the setting and where it comes from, and `cua config unset pool.auto` brings the default back.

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
