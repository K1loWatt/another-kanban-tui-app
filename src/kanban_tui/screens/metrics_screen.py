from __future__ import annotations

from datetime import date, timedelta

from rich.markup import escape
from textual import on
from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Static

from .. import cfd
from ..models import Task

MIN_DAYS = 14


class MetricsScreen(ModalScreen[None]):
    """Métricas: solo el Diagrama de Flujo Acumulado global (todos los
    objetivos encendidos). Se redibuja al cambiar el tamaño de la terminal
    para aprovechar todo el ancho (un día por columna como mínimo)."""

    def __init__(self, tasks: list[Task]) -> None:
        super().__init__()
        self.tasks = tasks

    def compose(self) -> ComposeResult:
        with Vertical(id="metrics-dialog"):
            yield Static("Métricas  ·  Diagrama de Flujo Acumulado", id="metrics-title")
            yield Static(
                "Todos los objetivos encendidos. Cada banda es el trabajo en esa columna; "
                "si una banda engorda, ahí se está acumulando.",
                id="metrics-hint",
            )
            yield Static("", id="cfd-chart")
            yield Static("", id="cfd-legend")
            with Horizontal(id="metrics-actions"):
                yield Button("Cerrar", id="metrics-done", variant="default")

    def on_mount(self) -> None:
        self.call_after_refresh(self._draw)

    def on_resize(self, event) -> None:
        self.call_after_refresh(self._draw)

    def _draw(self) -> None:
        chart = self.query_one("#cfd-chart", Static)
        legend = self.query_one("#cfd-legend", Static)
        width, height = chart.content_size.width, chart.content_size.height
        if width <= 0 or height <= 0:
            return
        start = cfd.first_day(self.tasks)
        if start is None:
            chart.update("Todavía no hay tareas en objetivos encendidos.")
            legend.update("")
            return
        today = date.today()
        # Al menos MIN_DAYS de ventana (si no, con poca historia saldrían
        # columnas enormes) y como mucho un día por columna disponible.
        max_days = max(1, width - cfd.Y_AXIS_WIDTH)
        start = min(start, today - timedelta(days=MIN_DAYS - 1))
        start = max(start, today - timedelta(days=max_days - 1))
        series = cfd.cumulative_flow(self.tasks, start, today)
        chart.update(escape("\n".join(cfd.render_cfd(series, width, height))))
        legend.update(escape(cfd.legend(series[-1])))

    @on(Button.Pressed, "#metrics-done")
    def done(self) -> None:
        self.dismiss(None)

    def on_key(self, event) -> None:
        if event.key == "escape":
            # Que el escape no llegue a la app (abriría el menú).
            event.stop()
            event.prevent_default()
            self.dismiss(None)
