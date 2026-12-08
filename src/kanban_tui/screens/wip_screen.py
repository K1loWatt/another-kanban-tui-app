from __future__ import annotations

from pathlib import Path
from typing import Callable

from rich.markup import escape
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.screen import ModalScreen
from textual.widgets import Static

from ..models import Task, oneline
from .select_panel_screen import PANEL_ORDER_HINT, page_target, update_narrow
from ..widgets.task_card import SERVICE_CLASS_NAME
from .task_detail_screen import TaskDetailScreen


class WipScreen(ModalScreen[bool]):
    """Todo el trabajo en curso en una sola lista, sin separar por objetivo.

    Llega ya ordenada desde la app (ver `KanbanApp._sort_for_panels`).
    `enter` / `d` abre el detalle (con comentarios) de la tarea seleccionada
    y `x` la marca como Hecho. Devuelve True si se añadió algún comentario (para que
    el tablero recargue desde el disco)."""

    BINDINGS = [
        Binding("up,k", "move(-1)", "Arriba", show=False),
        Binding("down,j", "move(1)", "Abajo", show=False),
        Binding("home", "edge(-1)", "Inicio", show=False),
        Binding("end", "edge(1)", "Fin", show=False),
        Binding("enter,d", "details", "Ver / comentar", key_display="enter"),
        Binding("x,X", "mark_done", "Marcar hecha"),
        Binding("escape,f12", "close", "Cerrar"),
    ]

    def __init__(
        self,
        tasks: list[Task],
        tasks_dir: Path,
        on_done: Callable[[Task], None],
        priority_text: Callable[[Task], str] | None = None,
    ) -> None:
        super().__init__()
        # Lado derecho de cada fila: lo que decide el orden (lo da la app).
        self.priority_text = priority_text or (lambda task: "")
        self.tasks = list(tasks)
        self.tasks_dir = tasks_dir
        self.on_done = on_done
        self.selected_index = 0
        self.comments_changed = False

    def compose(self) -> ComposeResult:
        with Vertical(id="wip-dialog"):
            yield Static("", id="wip-title")
            yield Static(
                "↑/↓ seleccionar  ·  Re Pág/Av Pág saltar  ·  enter / d ver y comentar  ·  x marcar como hecha  ·  esc / F12 cerrar",
                id="wip-hint",
            )
            yield Static(PANEL_ORDER_HINT, classes="panel-order")
            # Sin foco: si no, se queda con ↑/↓/Inicio/Fin para desplazarse.
            body = VerticalScroll(id="wip-body")
            body.can_focus = False
            yield body

    def on_mount(self) -> None:
        self._render_rows()

    def _row(self, task: Task) -> Horizontal:
        """Título completo y debajo el principio de la descripción a la
        izquierda; a la derecha lo que decide el orden (fecha,
        podredumbre, objetivo y su prioridad, prioridad de la tarea) y el
        recuadro con tipo y etiquetas."""
        description = oneline(task.description, 240) if task.description.strip() else "(sin descripción)"
        objective = self.priority_text(task)
        tags = "  ·  ".join([SERVICE_CLASS_NAME[task.service_class], *task.labels])
        return Horizontal(
            Vertical(
                Static(f"[bold]{escape(task.title)}[/bold]", classes="wip-row-title"),
                Static(escape(description), classes="wip-row-desc"),
                classes="wip-row-left",
            ),
            Static(objective, classes="wip-row-objective"),
            Static(escape(tags), classes="wip-row-tags"),
            classes="wip-row",
        )

    def _render_rows(self) -> None:
        self.query_one("#wip-title", Static).update(f"Trabajo en curso  ·  {len(self.tasks)} tarea(s)")
        body = self.query_one("#wip-body", VerticalScroll)
        body.remove_children()
        if not self.tasks:
            body.mount(Static("No hay tareas en progreso.", classes="empty-hint"))
            return
        self.selected_index = max(0, min(self.selected_index, len(self.tasks) - 1))
        body.mount_all(self._row(t) for t in self.tasks)
        self._update_narrow()
        self.call_after_refresh(self._refresh_selection)

    def _update_narrow(self) -> None:
        update_narrow(self, self.query_one("#wip-body", VerticalScroll), [self.priority_text(t) for t in self.tasks])

    def on_resize(self) -> None:
        self._update_narrow()

    def _refresh_selection(self) -> None:
        rows = list(self.query(".wip-row"))
        for i, row in enumerate(rows):
            row.set_class(i == self.selected_index, "selected")
        if rows:
            rows[self.selected_index].scroll_visible(animate=False)

    def _selected(self) -> Task | None:
        if self.tasks and 0 <= self.selected_index < len(self.tasks):
            return self.tasks[self.selected_index]
        return None

    def action_move(self, delta: int) -> None:
        if not self.tasks:
            return
        self.selected_index = (self.selected_index + delta) % len(self.tasks)
        self._refresh_selection()

    def action_page(self, direction: int) -> None:
        """Re Pág / Av Pág (los llama la app, que tiene esas teclas con
        prioridad)."""
        if not self.tasks:
            return
        rows = list(self.query(".wip-row"))
        body = self.query_one("#wip-body", VerticalScroll)
        self.selected_index = page_target(rows, self.selected_index, direction, body.size.height)
        self._refresh_selection()

    def action_edge(self, direction: int) -> None:
        if not self.tasks:
            return
        self.selected_index = 0 if direction < 0 else len(self.tasks) - 1
        self._refresh_selection()

    def action_details(self) -> None:
        task = self._selected()
        if task is None:
            return

        def handle(changed: bool) -> None:
            if changed:
                self.comments_changed = True

        self.app.push_screen(TaskDetailScreen(task, self.tasks_dir), handle)

    def action_mark_done(self) -> None:
        task = self._selected()
        if task is None:
            return
        self.on_done(task)
        self.tasks = [t for t in self.tasks if t.id != task.id]
        self.notify(f"«{task.title}» marcada como hecha")
        self._render_rows()

    def action_close(self) -> None:
        self.dismiss(self.comments_changed)
