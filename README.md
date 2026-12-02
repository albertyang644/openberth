# OpenBerth

The desktop metaphor for tmux. Every icon is a real terminal — organize, launch, and
group your tmux sessions visually, then eject to a real terminal window whenever you
want. No new session manager to trust: tmux stays the source of truth, OpenBerth is
just a way to *see* it.

![OpenBerth in use](screenshots/openberth_screenshot1.png)

> ### When in doubt, right-click.
>
> OpenBerth has almost no buttons on purpose. **Nearly every action lives in a
> right-click menu on the thing it affects** — a TV, a berth title, or the ungrouped
> section: rename, recolor, move, pop out, close, kill, copy the tmux target, delete
> the berth with or without its TVs. If you're looking for a toolbar, there isn't one.
> The context menus *are* the interface.

## Why

Tmux already solves persistence and multiplexing. What it doesn't give you is a way to
*look* at a dozen sessions at once, remember which one was the deploy script versus the
scratch shell, or group related work without memorizing session names. OpenBerth adds
that layer on top — visual organization over infrastructure that already exists,
instead of a new terminal stack to adopt. Nothing here owns your shell processes or
your data: killing a tmux target is the one destructive action, and it always asks
first.

The UI itself is built for speed, not beauty: color and layout exist so what you need
is visually easy to find at a glance, not to look good in a screenshot. That's also why
the actions live in context menus rather than buttons competing for space in the
layout.

## Concept

- A **TV** represents one tmux target (`session:window.pane`).
- A **berth** is a named, color-coded group of TVs.
- The **Harbor** is the left-side list of berths and TVs, with live activity minimaps.
- The right panel embeds a real terminal (VTE) attached to the active TV.
- **Closing** a TV hides it from OpenBerth without touching tmux; **killing** a target
  is destructive and always requires confirmation.
- **Popping out** hands a TV to a real terminal window (wezterm) attached to the same
  tmux target — the session keeps running, and needs no OpenBerth process, whether
  it's popped out or not.

## Getting rid of things

The single most common question. OpenBerth separates *forgetting* something from
*killing* it, so nothing destructive happens by accident — all of it is on the
right-click menu of the TV or the berth title.

| You want to… | Right-click | Pick | tmux processes |
|---|---|---|---|
| Hide a TV, keep the shell running | the TV | **Close TV** | untouched |
| Actually kill the shell | the TV | **Kill Target** | **killed** (asks first) |
| Empty a berth but keep the TVs | the berth title | **Unlink All TVs** | untouched — TVs go to Ungrouped |
| Remove a berth, keep its TVs | the berth title | **Delete Berth** | untouched — TVs go to Ungrouped |
| Remove a berth *and* its shells | the berth title | **Delete Berth and All TVs** | **killed** (asks first) |

So: **"Delete Berth" is safe** — it only forgets the grouping, and its TVs survive as
ungrouped. The one that kills processes is **"Delete Berth and All TVs"**, and it warns
you with the count before it does anything.

Closed TVs aren't gone either — `Ctrl+Shift+T` restores the last one, the same as a
browser tab.

The skull icon in the header is the nuclear option: it kills *every* TV and clears
*every* berth. It asks twice, on purpose.

## Features

- tmux discovery with periodic polling and alive/dead status tracking
- Chain-link selected TVs into berths; unlink; drag-and-drop; Photoshop-style
  multi-select (click, Ctrl-toggle, Shift-range)
- Berth color palette + custom picker; colors drive the Harbor accents **and each
  session's tmux status bar**, so popped-out terminals still carry the grouping
- Pick up a berth by its hand icon and carry it anywhere in the list to reorder,
  instead of stepping it one slot at a time
- Cairo-drawn activity minimaps and live text previews from captured pane output
- Embedded VTE terminal with drag-to-edge autoscroll, copy-on-select, and right-click
  paste — tmux owns the mouse, so it behaves like a normal window
  ([caveats](#status-and-caveats))
- Pop out TVs into wezterm windows, docked as tabs per berth
- Search across names, targets, and berths (Ctrl+P); restore closed TVs (Ctrl+Shift+T)
- SQLite persistence (`~/.openberth.db`); CLI that works without GTK

## Install

```bash
sudo apt install python3-gi gir1.2-gtk-4.0 gir1.2-vte-3.91 libgtk-4-1 tmux wezterm
/usr/bin/python3 -m pip install --user --break-system-packages .
openberth-install-desktop   # KDE/GNOME launcher entry + icon
```

Use the system Python for the UI — conda/miniconda Pythons do not see the
apt-installed GTK bindings.

## Run

```bash
openberth-ui                # GTK UI
openberth --discover        # CLI, no GTK needed
openberth                   # list known TVs
```

Configuration is read from `~/.openberth.toml` (see [.openberth.toml](.openberth.toml)
for a documented example: theme, fonts, colors, poll interval, terminal command).

## Surviving a reboot

The **Save** button only writes a [tmux-resurrect](https://github.com/tmux-plugins/tmux-resurrect)
snapshot. Restoring is done by [tmux-continuum](https://github.com/tmux-plugins/tmux-continuum),
and it only runs **when a tmux server starts**. After a reboot nothing starts one, so
your TVs stay gone until something does. To make it automatic:

`~/.tmux.conf` (above the TPM line):

```tmux
set -g @continuum-restore 'on'
set -g exit-empty off   # lets a bare `tmux start-server` stay up
# The default list skips agents; this relaunches them in their saved directories.
set -g @resurrect-processes '"~claude->claude --continue" "~codex->codex resume --last" "~grok->grok"'
```

`~/.config/systemd/user/tmux.service`:

```ini
[Unit]
After=graphical-session.target
PartOf=graphical-session.target

[Service]
Type=forking
ExecStart=/usr/bin/tmux start-server
ExecStop=%h/.tmux/plugins/tmux-resurrect/scripts/save.sh
ExecStop=/usr/bin/tmux kill-server
KillMode=control-group

[Install]
WantedBy=graphical-session.target
```

```bash
systemctl --user daemon-reload && systemctl --user enable tmux.service
```

At login the server starts and continuum restores into it. At logout or shutdown it saves
first. The server also lives in its own unit, so closing OpenBerth can never take it down.

## Development

```bash
python3 -m unittest discover -s tests -p "test_*.py"
```

The core (discovery, store, grouping, selection, tmux actions) has no GTK dependency
and is fully unit tested; `ui_app.py` is the GTK presentation layer on top of it.

Docs live in [docs/](docs/): [architecture](docs/architecture.md),
[user model](docs/user-model.md), [UI specification](docs/openberth-specifications.md),
[quickstart](docs/quickstart.md). The original hand-drawn design sketch is in
[assets/ui-mockup.png](assets/ui-mockup.png).

## Status and Caveats

Alpha (0.1.0), and honest about it: this is developed against one setup —
Kubuntu/KDE, GTK4, VTE 0.76, wezterm, tmux 3.4. It will meet your machine in ways
it has not met mine.

**The mouse handoff is the brittle part.** To get drag-to-edge autoscroll and
copy-on-select, attaching a TV sets `mouse on` on that tmux session and unbinds
the root `MouseDown3Pane` binding. Those are writes to *your live tmux server*,
not to a sandbox, and they affect every client attached to that session — not
just OpenBerth. An earlier version of this also set a global `copy-command` and
broke copy/paste across the author's sessions badly enough to kill a running
process. That specific cause is fixed, but the mechanism is inherently invasive:
if you have tmux mouse or copy-mode bindings you care about, try OpenBerth
against a scratch tmux server first (`tmux -L scratch`) before pointing it at
work you cannot lose.

Other things worth knowing:

- `ui_app.py` is the large, untested part of the codebase; the core beneath it
  (discovery, store, grouping, selection, tmux actions) is GTK-free and covered
  by tests.
- State lives at `~/.openberth.db` and `~/.openberth.toml`, not in XDG
  directories.
- The default pop-out terminal is wezterm. Other terminals work via
  `[terminal] command`, but wezterm is the only one exercised regularly.
- Killing a target, and the skull-icon purge, are the only destructive actions.
  Both confirm first; the purge confirms twice.

## License

[MIT](LICENSE.md)
