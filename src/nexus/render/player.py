"""Human rendering of the same observation available to an evaluated player."""

from rich.console import Console
from rich.table import Table

from nexus.models.observation import Observation


def render_player(observation: Observation, *, console: Console | None = None, family: str | None = None, roles: bool = False) -> None:
    console = console or Console()
    console.rule(f"NEXUS · turn {observation.turn} · {observation.terminal_status.value}")
    remaining = observation.actions_remaining
    console.print(f"{observation.room}: {observation.room_label}", markup=False)
    three_lab_phase = None
    if family == "three-lab-passage-v1":
        from nexus.render.three_lab import console_phase
        three_lab_phase = console_phase(observation.visible_machines)
    if three_lab_phase is not None:
        if observation.exits:
            if any(a.payload.get("progress") for a in observation.carried_artifacts if a.id == "logbook"):
                console.print("Exit: move " + observation.exits[0], markup=False)
            else:
                console.print("One-way exit: move core closes all labs permanently.", markup=False)
        console.print(f"Actions left: {remaining}", markup=False)
    else:
        console.print(
            f"Exits: {', '.join(observation.exits) or 'none'} | Phase: {observation.phase} | "
            f"Actions left: {'unlimited' if remaining is None else remaining}",
            markup=False,
        )
    for title, items in (
        ("Here", observation.visible_artifacts),
        ("Carrying", observation.carried_artifacts),
        ("Machines here", observation.visible_machines),
        ("Stocks here", observation.visible_stocks),
    ):
        if not items:
            continue
        table = Table(title=title)
        table.add_column("ID")
        table.add_column("Public state")
        for item in items:
            import json
            from rich.text import Text

            values = item.model_dump(mode="json")
            values.pop("id", None)
            from nexus.render.laboratory import item_details

            if three_lab_phase is not None:
                from nexus.render.three_lab import item_details as three_lab_item
                summary = three_lab_item(item, three_lab_phase)
            else:
                summary = item_details(family, item, stock=title == "Stocks here", roles=roles)
            if summary is not None:
                details = summary
            elif label := values.pop("reading_label", None):
                details = f"{label}: {values['payload']['reading']}\nOperation history: {values['payload']['history']}"
            else:
                details = json.dumps(values, ensure_ascii=False)
            table.add_row(Text(item.id), Text(details))
        console.print(table)
    if observation.controller_settings is not None:
        console.print("Controller settings:", observation.controller_settings)
