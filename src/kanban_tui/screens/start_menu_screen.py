from __future__ import annotations

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Vertical
from textual.screen import Screen
from textual.widgets import Static

# (acción devuelta, texto mostrado)
MENU_OPTIONS: list[tuple[str, str]] = [
    ("board", "Tablón"),
    ("refine", "Refinar"),
    ("batch", "Próximo bache por hacer"),
    ("work", "Trabajar"),
    ("recurring", "Tareas repetitivas"),
    ("metrics", "Métricas"),
]


class StartMenuScreen(Screen[None]):
    """Menú de arranque sobre fondo oscuro (tapa el tablero por completo).

    No se cierra solo: «Tablón» lo quita de la pila y los demás abren su
    panel encima, de modo que al cerrarlo se vuelve aquí."""

    BINDINGS = [
        Binding("up,k", "move(-1)", "Arriba", show=False),
        Binding("down,j", "move(1)", "Abajo", show=False),
        Binding("enter", "choose", "Elegir"),
        Binding("1", "pick(0)", show=False),
        Binding("2", "pick(1)", show=False),
        Binding("3", "pick(2)", show=False),
        Binding("4", "pick(3)", show=False),
        Binding("5", "pick(4)", show=False),
        Binding("6", "pick(5)", show=False),
    ]

    def __init__(self) -> None:
        super().__init__()
        self.selected_index = 0

    def compose(self) -> ComposeResult:
        with Vertical(id="menu-dialog"):
            yield Static("Tablero Kanban", id="menu-title")
            for i, (key, label) in enumerate(MENU_OPTIONS):
                yield Static(f"{i + 1}  {label}", classes="menu-option", id=f"menu-{key}")
            yield Static("↑/↓ elegir  ·  enter abrir  ·  q salir", id="menu-hint")

    def on_mount(self) -> None:
        self._refresh_selection()

    def _refresh_selection(self) -> None:
        for i, option in enumerate(self.query(".menu-option")):
            option.set_class(i == self.selected_index, "selected")

    def action_move(self, delta: int) -> None:
        self.selected_index = (self.selected_index + delta) % len(MENU_OPTIONS)
        self._refresh_selection()

    def action_pick(self, index: int) -> None:
        self.selected_index = index
        self._refresh_selection()
        self.action_choose()

    def action_choose(self) -> None:
        key = MENU_OPTIONS[self.selected_index][0]
        if key == "board":
            self.app.pop_screen()
        elif key == "refine":
            self.app.action_show_refine()
        elif key == "batch":
            self.app.action_show_batch()
        elif key == "work":
            self.app.action_show_wip()
        elif key == "recurring":
            self.app.action_show_recurring()
        elif key == "metrics":
            self.app.action_show_metrics()
