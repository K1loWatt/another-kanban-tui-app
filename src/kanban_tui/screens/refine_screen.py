from __future__ import annotations

from typing import Callable

from rich.markup import escape
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.screen import ModalScreen
from textual.widgets import Static

from ..models import Task, format_date
from ..widgets.task_card import SERVICE_CLASS_NAME


class RefineScreen(ModalScreen[None]):
    """Backlog listo para trabajar: tareas de la primera columna, no
    bloqueadas y de objetivos encendidos. Llegan ya ordenadas desde la app
    (ver `KanbanApp._sort_for_panels`).

    `x` marca/desmarca la tarea como «a trabajar» (se guarda en el archivo).
    La lista es circular: al pasar del final se vuelve al principio."""

    BINDINGS = [
        Binding("up,k", "move(-1)", "Arriba", show=False),
        Binding("down,j", "move(1)", "Abajo", show=False),
        Binding("x,X", "toggle_planned", "Marcar a trabajar"),
        Binding("escape", "close", "Cerrar"),
    ]

    def __init__(
        self,
        tasks: list[Task],
        objective_meters: dict[str, str],
        on_change: Callable[[Task], None],
    ) -> None:
        super().__init__()
        self.meters = objective_meters
        self.tasks = list(tasks)
        self.on_change = on_change
        self.selected_index = 0

    def compose(self) -> ComposeResult:
        with Vertical(id="refine-dialog"):
            yield Static("", id="refine-title")
            yield Static(
                "↑/↓ seleccionar  ·  x marcar / desmarcar para trabajar  ·  esc cerrar",
                id="refine-hint",
            )
            yield VerticalScroll(id="refine-body")

    def on_mount(self) -> None:
        body = self.query_one("#refine-body", VerticalScroll)
        if not self.tasks:
            body.mount(Static("No hay tareas listas en el backlog.", classes="empty-hint"))
        else:
            body.mount_all(self._row(t) for t in self.tasks)
        self._update_title()
        self.call_after_refresh(self._refresh_selection)

    def _row(self, task: Task) -> Horizontal:
        left = (
            f"[bold]{escape(task.title)}[/bold]   "
            f"P{task.priority} · {escape(task.objective or '-')} "
            f"{self.meters.get(task.objective, '')}"
            f"{'  ·  vence ' + format_date(task.due_date) if task.due_date else ''}"
        )
        tags = "  ·  ".join([SERVICE_CLASS_NAME[task.service_class], *task.labels])
        return Horizontal(
            Static(left, classes="refine-row-title"),
            Static(escape(tags), classes="refine-row-tags"),
            classes="refine-row planned" if task.planned else "refine-row",
        )

    def _update_title(self) -> None:
        planned = sum(1 for t in self.tasks if t.planned)
        self.query_one("#refine-title", Static).update(
            f"Refinar  ·  {len(self.tasks)} tarea(s) en backlog  ·  {planned} marcada(s) para trabajar"
        )

    def _rows(self) -> list:
        return list(self.query(".refine-row"))

    def _refresh_selection(self) -> None:
        rows = self._rows()
        for i, row in enumerate(rows):
            row.set_class(i == self.selected_index, "selected")
        if rows:
            rows[self.selected_index].scroll_visible(animate=False)

    def action_move(self, delta: int) -> None:
        if not self.tasks:
            return
        self.selected_index = (self.selected_index + delta) % len(self.tasks)
        self._refresh_selection()

    def action_toggle_planned(self) -> None:
        if not self.tasks:
            return
        task = self.tasks[self.selected_index]
        task.planned = not task.planned
        self.on_change(task)
        self._rows()[self.selected_index].set_class(task.planned, "planned")
        self._update_title()

    def action_close(self) -> None:
        self.dismiss(None)
