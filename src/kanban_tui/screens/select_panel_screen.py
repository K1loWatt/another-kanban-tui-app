from __future__ import annotations

from typing import Callable

from rich.markup import escape
from rich.text import Text
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.screen import ModalScreen
from textual.widgets import Button, Static

from ..models import Task, oneline
from ..widgets.task_card import SERVICE_CLASS_NAME

# Cómo se ordenan Refinar, Próximo bache y Trabajar (KanbanApp._sort_for_panels).
PANEL_ORDER_HINT = (
    "Orden: 1) con fecha límite primero  2) objetivo más podrido  "
    "3) objetivo más prioritario  4) fecha más cercana  5) tarea más prioritaria"
)


# Ancho mínimo del título en una fila antes de pasar a la disposición
# apilada (título arriba; orden y etiquetas debajo).
MIN_TITLE_WIDTH = 40
# Etiquetas (28) + márgenes (2 + 2) + borde y relleno de la fila (4).
_ROW_FIXED_WIDTH = 36


def update_narrow(screen, body, priority_texts: list[str]) -> None:
    """Marca la pantalla con `narrow` cuando el título no cabe al lado de la
    prioridad y las etiquetas, para que las filas se apilen en vertical en
    vez de dejar una letra por línea."""
    longest = max((Text.from_markup(t).cell_len for t in priority_texts), default=0)
    needed = longest + _ROW_FIXED_WIDTH + MIN_TITLE_WIDTH
    width = body.content_region.width or screen.size.width
    screen.set_class(width < needed, "narrow")


def page_target(rows: list, index: int, direction: int, viewport_height: int) -> int:
    """Índice al que salta `Re Pág` / `Av Pág`: tantas filas como caben en
    la parte visible (al menos una), sin dar la vuelta."""
    if not rows:
        return 0
    used = 0
    target = index
    i = index + direction
    while 0 <= i < len(rows):
        used += rows[i].outer_size.height or 1
        if used > viewport_height and target != index:
            break
        target = i
        i += direction
    return target


class SelectPanelScreen(ModalScreen[None]):
    """Lista de tareas en la que se marcan con `x` (toda la fila en blanco con
    letras negras; se guarda en el archivo como `planned`) y se mandan las
    marcadas a la siguiente columna con el botón de abajo (o `t`).

    Lo usan dos paneles (ver `KanbanApp.action_show_refine` y
    `action_show_batch`):

    - «Refinar»: Pendientes → Refinadas. Con `enter` / `e` se edita la tarea.
    - «Próximo bache por hacer»: Refinadas → En progreso, respetando el WIP.

    La lista la da `load_tasks` (ya filtrada y ordenada) y se vuelve a pedir
    tras editar o mover, así siempre refleja el tablero. Es circular: al
    pasar del final se vuelve al principio."""

    BINDINGS = [
        Binding("up,k", "move(-1)", "Arriba", show=False),
        Binding("down,j", "move(1)", "Abajo", show=False),
        Binding("home", "edge(-1)", "Inicio", show=False),
        Binding("end", "edge(1)", "Fin", show=False),
        Binding("x,X", "toggle_planned", "Marcar"),
        Binding("t", "advance", "Pasar"),
        Binding("enter,e", "edit", "Editar", key_display="enter"),
        Binding("escape", "close", "Cerrar"),
    ]

    def __init__(
        self,
        *,
        title: str,
        button_label: str,
        empty_text: str,
        load_tasks: Callable[[], list[Task]],
        priority_text: Callable[[Task], str],
        on_change: Callable[[Task], None],
        on_advance: Callable[[list[Task]], list[Task]],
        on_edit: Callable[[Task, Callable[[], None]], None] | None = None,
    ) -> None:
        super().__init__()
        self.title_text = title
        self.button_label = button_label
        self.empty_text = empty_text
        self.load_tasks = load_tasks
        # Lado derecho de cada fila: lo que decide el orden (lo da la app).
        self.priority_text = priority_text
        self.on_change = on_change
        # Recibe las marcadas (en el orden del panel) y devuelve las que
        # realmente pasaron de columna.
        self.on_advance = on_advance
        # Abre el formulario de edición y llama al callback al guardar.
        self.on_edit = on_edit
        self.tasks: list[Task] = []
        self.selected_index = 0

    def compose(self) -> ComposeResult:
        hint = "↑/↓ seleccionar  ·  Re Pág/Av Pág saltar  ·  x marcar / desmarcar  ·  "
        if self.on_edit is not None:
            hint += "enter / e editar  ·  "
        hint += f"t {self.button_label.lower()}  ·  esc cerrar"
        with Vertical(classes="panel-dialog"):
            yield Static("", classes="panel-title")
            yield Static(hint, classes="panel-hint")
            yield Static(PANEL_ORDER_HINT, classes="panel-order")
            # Sin foco: si no, se queda con ↑/↓/Inicio/Fin para desplazarse.
            body = VerticalScroll(classes="panel-body")
            body.can_focus = False
            yield body
            with Horizontal(classes="panel-actions"):
                # Sin foco: así ↑/↓/enter siguen siendo de la lista.
                button = Button(self.button_label, classes="panel-advance", variant="primary")
                button.can_focus = False
                yield button

    def on_mount(self) -> None:
        self.reload()

    def reload(self) -> None:
        """Vuelve a pedir la lista a la app, manteniendo la tarea seleccionada
        si sigue en ella."""
        current = self._selected()
        self.tasks = self.load_tasks()
        if current is not None:
            for i, task in enumerate(self.tasks):
                if task.id == current.id:
                    self.selected_index = i
                    break
        self._render_rows()

    def _render_rows(self) -> None:
        body = self.query_one(".panel-body", VerticalScroll)
        body.remove_children()
        if not self.tasks:
            body.mount(Static(self.empty_text, classes="empty-hint"))
        else:
            self.selected_index = max(0, min(self.selected_index, len(self.tasks) - 1))
            body.mount_all(self._row(t) for t in self.tasks)
        self._update_narrow()
        self._update_title()
        self.call_after_refresh(self._refresh_selection)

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
                Static(f"[bold]{escape(task.title)}[/bold]", classes="panel-row-title"),
                Static(escape(description), classes="panel-row-desc"),
                classes="panel-row-left",
            ),
            Static(objective, classes="panel-row-objective"),
            Static(escape(tags), classes="panel-row-tags"),
            classes="panel-row planned" if task.planned else "panel-row",
        )

    def _update_narrow(self) -> None:
        update_narrow(
            self, self.query_one(".panel-body", VerticalScroll), [self.priority_text(t) for t in self.tasks]
        )

    def on_resize(self) -> None:
        self._update_narrow()

    def _update_title(self) -> None:
        planned = sum(1 for t in self.tasks if t.planned)
        self.query_one(".panel-title", Static).update(
            f"{self.title_text}  ·  {len(self.tasks)} tarea(s)  ·  {planned} marcada(s)"
        )
        button = self.query_one(".panel-advance", Button)
        button.label = f"{self.button_label} ({planned})" if planned else self.button_label
        button.disabled = planned == 0

    def _rows(self) -> list:
        return list(self.query(".panel-row"))

    def _refresh_selection(self) -> None:
        rows = self._rows()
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
        body = self.query_one(".panel-body", VerticalScroll)
        self.selected_index = page_target(self._rows(), self.selected_index, direction, body.size.height)
        self._refresh_selection()

    def action_edge(self, direction: int) -> None:
        if not self.tasks:
            return
        self.selected_index = 0 if direction < 0 else len(self.tasks) - 1
        self._refresh_selection()

    def action_toggle_planned(self) -> None:
        task = self._selected()
        if task is None:
            return
        task.planned = not task.planned
        self.on_change(task)
        self._rows()[self.selected_index].set_class(task.planned, "planned")
        self._update_title()

    def action_edit(self) -> None:
        task = self._selected()
        if task is None or self.on_edit is None:
            return
        self.on_edit(task, self.reload)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.has_class("panel-advance"):
            self.action_advance()

    def action_advance(self) -> None:
        planned = [t for t in self.tasks if t.planned]
        if not planned:
            self.notify("Marca primero con x las tareas.")
            return
        if self.on_advance(planned):
            self.reload()

    def action_close(self) -> None:
        self.dismiss(None)
