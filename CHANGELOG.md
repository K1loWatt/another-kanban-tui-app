# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

## [1.10.1]

### Fixed

- Refinar, Próximo bache por hacer and Trabajar: `pageup` / `pagedown`
  move the selection a screenful of tasks (they only scrolled the list, so
  the selection was left behind); `home` / `end` go to the first / last task.
- Those panels on a narrow window: when the title does not fit beside the
  order and tags, the row stacks them below the title instead of wrapping the
  title one letter per line.
- `escape` in a popup opened from the board (edit form, settings, metrics,
  objectives, …) went on to open the start menu; now it only closes the popup.

## [1.10.0]

### Changed

- Board cards are three lines tall: the full title (wrapped if long), then
  type, labels and the start of the description. Columns still show five
  cards per page.
- Refinar, Próximo bache por hacer and Trabajar rows show the full title
  (wrapped if long) and up to two lines of the description.

### Removed

- The Recarga Energía bar (health of recurring tasks) from the stats banner.
- The Intangibles pendientes counter from the stats banner.

## [1.9.1]

### Changed

- Cumulative Flow Diagram uses four clearly different textures: `█` Hecho
  (solid), `▚` En progreso (checkered), `╱` Refinadas (hatched), `·`
  Pendientes (dotted).
- Refinar, Próximo bache por hacer and Trabajar show on the right of each
  row, lined up in columns, what decides their order: due date (or `sin
  fecha`), objective rot, objective and its priority, and the task's
  priority. The order rule is printed at the top of each panel. The
  type/labels box has a fixed width so the columns align.

## [1.9.0]

### Added

- **Métricas** in the start menu (`6`, or `m` on the board): a single
  ANSI **Cumulative Flow Diagram** of the whole board (every objective that
  isn't paused), with stacked bands for Hecho / En progreso / Refinadas /
  Pendientes, axes, dates and a legend with current counts. Shows at least
  the last 14 days and redraws on resize.
- `refined_at` in task files: set when a task enters Refinadas, cleared if
  it goes back to Pendientes. Older tasks count as refined when started.

### Changed

- The board shows the rot word (fresco / pasándose / podrido / muy
  podrido) next to each objective's meter, right after its name.

### Removed

- The previous metrics (throughput, lead/cycle time, WIP counts, blocked,
  stuck, service-class distribution).

## [1.8.0]

### Added

- New **Refinadas** column between Pendientes and En progreso
  (`status: refined`). `.` / `,` move through the four columns.
- New **Refinar** panel: lists Pendientes; `enter` / `e` edits a task, `x`
  marks it and **Pasar a refinadas** (`t`) moves the marked ones to
  Refinadas.
- **Próximo bache por hacer** (the previous Refinar panel) now lists
  Refinadas; `x` marks, `enter` / `e` edits, and **Pasar a todo** (`t`)
  moves the marked tasks to En progreso in panel order, respecting the WIP
  limit (the ones that don't fit stay marked, with a notice).
- **Tareas repetitivas** (Recarga) in the start menu. Menu is now Tablón,
  Refinar, Próximo bache por hacer, Trabajar, Tareas repetitivas (`1`–`5`).

### Changed

- Rot meter has two phases so *podrido* and *muy podrido* look different:
  full blocks empty out until the deadline, then `╳` fill the gaps, and a
  bar full of `╳` means *muy podrido* (twice the deadline's rot or more).
- Panel rows show the objective (with its rot meter) on the right, before
  the type/labels box.
- The `planned` mark is cleared whenever a task changes column.

### Note

- Task files in the Refinadas column use `status: refined`, which older
  versions can't read: update every machine that syncs the tasks folder.

## [1.7.0]

### Added

- Start menu over a dark background instead of opening straight on the
  board: Tablón, Refinar and Trabajar (`1`/`2`/`3` or arrows + `enter`).
  `escape` on the board brings it back.
- Refinar panel: backlog tasks that aren't blocked and whose objective
  isn't paused. `x` marks a task to work on next (whole row white with
  black text), saved as `planned` in the task file and cleared when the
  task leaves the backlog.
- Panel rows show the objective's rot meter with a word (fresco /
  pasándose / podrido / muy podrido) and `vence dd/mm/aaaa` when the task
  has a due date.

### Changed

- The lane meter now measures rot: fully rotten after 4 days without
  finishing anything for P0, 6 for P1 ... 14 for P5, accelerating every
  day (30% for P0 down to 5% for P5). Archived completed tasks still count
  as completions.
- Refinar and Trabajar (F12) order: tasks with a due date first, then the
  rest; within each group the most rotten objective first, then objective
  priority, due date and task priority.

## [1.6.1]

### Fixed

- `pageup` / `pagedown` (Re Pág / Av Pág) move the selection one task at a
  time instead of jumping a whole page, stopping at the first/last task.

## [1.6.0]

### Changed

- F12 panel: sorted by objective priority, then task priority. Type and
  labels sit in a box at the right end of each row, apart from the title.
  `enter` opens the task (same as `d`).
- The active lane's horizontal line is no longer highlighted; every lane
  separator looks the same.
- The freshness meter next to the lane name is followed by the number of
  completed tasks (`▕██████░░▏ 4 completadas`) instead of fresco / tibio /
  frío.

## [1.5.0]

### Added

- `F12` opens **Trabajo en curso**: every In-progress task across all
  lanes in one list. `d` shows its detail and lets you comment, `x` marks
  it Hecho.

### Changed

- Columns always have the height of 5 tasks, so the lane no longer changes
  height when paging. The last page shows the last 5 tasks (with 8 tasks:
  1–5, then 4–8) instead of a half-empty page.
- Columns are separated by a vertical line.
- Colors now come only from Textual themes: every hard-coded color was
  replaced by the active theme's variables. Pick a theme with the command
  palette (`ctrl+p`); the choice is saved in
  `~/.config/kanban-tui/config.json`.
- New `kanban-high-contrast` theme, pure black and white, registered as a
  regular Textual theme and used by default.
- Lane freshness is a block meter next to the objective's name
  (`▕██████░░▏ fresco` / `tibio` / `frío`) instead of a colored border.
- Alerts are told apart by the shape of the card's left border (`║` blocked,
  `█` expedite, `╏` stuck, `┃` approaching, `▌` overdue, `|` low priority).
- Continuous vertical lines between the three columns, from the header to
  the bottom of the board, across every lane; each lane's title rows are
  split into the same three cells.
- No emojis anywhere: cards, lane titles, banner, panels and the title bar
  are plain text. Alert cards no longer change text color or weight;
  only the left border shape marks them.
- In the objectives and Recarga panels the create button ("Crear
  objetivo" / "Crear tarea recurrente") moved to the end, so it's the last
  stop of `tab`.
- `d` now opens the task detail and `v` archives (they were swapped).

### Fixed

- The active lane lost its side padding (a `padding-bottom` rule reset it),
  shifting its columns one cell left of the header.
- Board keys (`n`, `d`, …) no longer fire underneath an open popup.
- `escape` in the task detail view no longer also closes the panel
  underneath it.

## [1.4.0]

### Changed

- Only the active lane shows its tasks; the other lanes collapse to their
  title line (with counts). Switching lanes repaints just two lanes.
- Columns no longer scroll: they show 5 tasks per page (`pág 1/3`).
  `↑`/`↓` flip to the next/previous page past the edge, `pageup` /
  `pagedown` jump a whole page.
- Moving a task between columns is now `,` (back) and `.` (forward)
  instead of `shift+←` / `shift+→`.
- Cards are a single line: icon, title, type and labels.

### Performance

- Creating, editing, moving or archiving a task no longer re-reads every
  file and rebuilds every lane: only the affected lane is repainted.
- Card widgets are reused instead of being removed and re-mounted.
- Removed the blink timer (urgent / approaching cards keep a fixed color)
  and the title-bar clock.
- The app's own saves no longer trigger a full reload on the next external
  change check (which now runs every 5 s instead of 3 s).

## [1.3.0]

### Added

- Delete objectives (`b` / `supr` or the Borrar button in the objectives
  window). The objective disappears from the board and from the list, but
  nothing is removed from disk: task files are untouched and the entry
  stays in `objectives.json` with `"status": "deleted"`.
- Every task card has a soft rounded border; the selected one gets a thick
  pink border, and so does the "Sin tareas" placeholder when the cursor is
  in an empty column.

### Changed

- `pageup` / `pagedown` now step one task at a time without skipping any,
  continuing into the same column of the next/previous lane with tasks,
  and stopping (no wrap-around) at the ends of the board.
- Columns show ~6 tasks before scrolling (cards are now 5 rows tall
  including the border).

### Fixed

- No more crash when pressing board keys after every objective has been
  closed or deleted.

## [1.2.2]

### Changed

- More breathing room around the stats banner: a 1-row gap above it
  (under the title bar) and a 2-row gap below it (before the column
  headers), instead of sitting flush against both.

## [1.2.1]

### Changed

- The stats banner (`WIP global · Intangibles pendientes · Recarga
  Energía`) now has top/bottom padding instead of sitting flush against
  its background band.

## [1.2.0]

### Added

- **Recarga** (`shift+r`): a new panel, separate from the board, for
  tracking recurring chores (name, optional description, interval in
  days, "última vez" done). Stored in its own `recurring.json`,
  independent of tasks.
- **🔋 Recarga Energía**: reflects the aggregate state of everything
  tracked in Recarga as a bold percentage + short bar, colored on a
  red → yellow → green gradient. Each item contributes 1.0 the day it's
  done, decaying to 0.0 at its due date, then going negative and growing
  by a full point per extra day overdue; the percentage is the average
  across every item, floored at 0%. See [Recarga
  Energía](README.md#recarga-energ%C3%ADa).
- The old separate `WIP global` / `Intangibles pendientes` banner and the
  new Recarga Energía indicator are now one single **stats banner**,
  centered, on its own subtly-colored background band so it stands out
  from the rest of the dashboard without being loud. (It went through a
  vertical bar next to the board — read as a scrollbar — and a wide
  three-line banner — too big — before landing here as one merged,
  compact line.)
- Tasks can now carry an optional "Por qué"-style **archived** state: `d`
  archives instead of deleting (see Changed below).

### Changed

- **Removed the dedicated Urgencias lane.** Expedite tasks now belong to
  an objective lane like every other task; their own cross-board `Doing`
  WIP cap (default 2) is unchanged, just no longer tied to a single lane.
  Old Expedite tasks without an objective get migrated to the default one
  on next load, same as any other orphaned task.
- `d` now **archives** a task instead of deleting its file: the task
  disappears from the board/metrics/WIP counts but its `.md` file is never
  removed from disk (sets `archived: true` in its frontmatter instead).
- Every date shown or typed in the UI (cards, task form, task detail,
  summaries, Metrics) now uses the Spanish **dd/mm/aaaa** format. On-disk
  frontmatter dates stay ISO (`aaaa-mm-dd`) — display/input only.

## [1.1.0]

### Added

- Each column (Pendientes/En progreso/Hecho) now caps at ~10 tasks tall
  and scrolls internally beyond that, instead of growing without limit
  and pushing every other lane off-screen.
- Each lane now has a bit of bottom padding, so its content doesn't sit
  flush against the next lane's top border.
- Objective lanes' top border, plus a very faint matching tint across the
  whole lane, is now colored on a green → red gradient based on how
  overdue the lane is for finishing a task, scaled by its own priority
  (P0 expects a task done daily to stay green, doubling the expected
  cadence per priority level down to P5 at 32 days). See [Lane freshness
  color](README.md#lane-freshness-color). The active lane's border
  renders heavy instead of thin to stay distinguishable regardless of
  color. Urgencias is explicitly excluded (its border stays neutral).
- Objectives can now carry an optional **"Por qué"** field (the
  motivation behind them), set at creation time in the objectives
  screen (`o`).

### Changed

- Urgencias' border no longer turns red — it was the only lane colored
  by something other than the new freshness gradient, which was
  confusing next to it. It now stays neutral, same as before any of this
  coloring existed; only its border thickness still marks it active.

## [1.0.2]

### Fixed

- The `v1.0.1` release was still built on `ubuntu-latest` (the
  `ubuntu-22.04` pin below landed in the same commit that tagged `v1.0.1`,
  but that tag had already been pushed from an older commit) and still
  shipped a binary requiring `GLIBC_2.42`. This release actually contains
  the pinned workflow.

## [1.0.1]

### Fixed

- `scripts/install.sh` rewritten in POSIX `sh` (no more `[[ ]]`/bashisms),
  so it no longer errors out under `dash`/`ash`/busybox when invoked as
  `sh install.sh` instead of `bash install.sh`.
- Release binary build pinned to the `ubuntu-22.04` GitHub Actions runner
  instead of `ubuntu-latest`, so the published binary links against an
  older glibc (2.35) and runs on more target machines — glibc is
  backward- but not forward-compatible, and building on too new a distro
  produced a binary that failed with `GLIBC_2.42 not found` on older
  systems.

## [1.0.0]

### Added

- Dracula color theme applied across the whole app (board, popups,
  scrollbars, alert colors).
- `💡 Intangibles pendientes: n` counter in the top bar and in the Metrics
  screen — a purely informational tally across the whole board
  ((Estándar/Fecha fija/Expedito tasks already Hecho) minus (Intangible
  tasks already Hecho)), recomputed on every reload.
- `tab` / `shift+tab` to switch between lanes on the board, and to move
  between fields inside whichever popup is open (task form, objectives,
  settings, metrics, summary, task detail).
- `pageup` / `pagedown` to jump the selection 3 tasks at a time within a
  column (or scroll a popup's body, if one is open).
- Default tasks folder (`KanbanTasks`) now lives next to wherever the
  binary/script is actually running from, instead of a fixed path.
- `.github/workflows/release.yml` now has explicit `contents: write`
  permissions so it can publish GitHub Releases on a `v*` tag push.

### Changed

- Installed binary renamed from `kanban-tui` to `kanban`
  (`scripts/install.sh`, `~/.local/bin/kanban`).
- All popups (task form, objectives, settings, metrics, summary, task
  detail) now open almost full-screen (94% of the terminal) instead of a
  fixed, content-sized box.
- Lane switching moved from `shift+←/→` to `tab` / `shift+tab`;
  `shift+←/→` (`H`/`L`) keep their original job of moving a task between
  columns.

### Removed

- The Intangible-cadence rule that blocked moving/creating a
  Standard/Fecha-fija task into `Doing` until an Intangible task was done
  first, along with its `intangible_cadence` setting. Replaced by the
  informational debt counter above — nothing is blocked anymore.

## [0.1.0]

Initial version: markdown-backed Kanban board with swimlanes per objective,
an Urgencias lane, four service classes (Estándar, Fecha fija, Expedito,
Intangible), configurable global/Urgencias WIP limits, blocked-task and
stuck-in-progress detection, due-date priority escalation, a read-only
metrics screen, per-lane objective summaries, task detail/comments view,
a settings panel, and a PyInstaller-based standalone binary build.
