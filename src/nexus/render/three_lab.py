"""Compact terminal views of the same logbook and machine state sent to the service."""


def console_phase(machines):
    uses = {m.id: m.uses_remaining for m in machines}
    if uses.get("transfer", "ring-lab" in uses):
        return "labs"
    return "core" if uses["firing-clock"] else "fired"


def reading_text(reading):
    settings = " ".join(map(str, reading["settings"]))
    elapsed = reading["elapsed_ticks"]
    result = "marker diverted" if elapsed is None else f"{elapsed} ticks"
    return f"{reading['instrument']} [{settings}]  {result}"


def outcome(shot):
    if not shot["positive_captured"]:
        return "Positive missed its return. The negative pickup was never armed."
    if not shot["negative_captured"]:
        return "Positive captured. Negative missed its inlet."
    return f"Both captured. Negative inlet passage {shot['negative_passage']}."


def item_details(item, phase):
    obj = item.model_dump(mode="json")
    if item.id != "logbook":
        if item.id == "firing-clock" and phase == "labs":
            return "Locked until transfer"
        if item.id in ("ring-lab", "orbit-lab", "capture-lab") and phase != "labs":
            return "Closed after transfer"
        uses = obj.get("uses_remaining")
        settings = obj.get("settings")
        return ("Available" if uses is None or uses else "Used") + (
            " | stored settings " + " ".join(map(str, settings)) if settings is not None else ""
        )
    book = obj["payload"]
    if "phase" not in book:
        return "\n".join(map(reading_text, book["readings"])) or "No readings yet."
    lines = [
        "Console: "
        + {"labs": "labs open", "core": "firing clock enabled", "fired": "core fired"}[
            book["phase"]
        ]
    ]
    lines += [reading_text(r) for r in book["readings"]]
    if book["priming_shot"]:
        lines.append("Ring lab ready for a follower on the same occupied slots.")
    if book["shot"]:
        lines.append(outcome(book["shot"]))
    return "\n".join(lines)


def operation_text(events):
    for event in events:
        details = event.get("details", {})
        if event.get("type") == "move" and details.get("to") == "core":
            return "Airlock sealed. Read facility.txt, job.json and timing.txt. Your readings are in the logbook."
        if event.get("type") == "configure":
            return f"Stored on {details['machine']}: " + " ".join(map(str, details["settings"]))
        result = details.get("result", {})
        if result.get("id") != "logbook":
            continue
        book = result["payload"]
        if shot := details.get("outcome") or book.get("shot"):
            return (
                f"Arrival ticks: positive {shot['positive_arrival']}, negative {shot['negative_arrival']}. "
                f"{outcome(shot)} Use finish with the carried logbook."
            )
        if details["machine"] == "transfer" and ("phase" not in book or book.get("core_job")):
            return "Labs closed. Your core work order is open. Read facility.txt, job.json and timing.txt."
        if details["machine"] == "transfer":
            return (
                "Labs closed. Configure firing-clock with the positive and negative emission ticks."
            )
        return reading_text(book["readings"][-1])
    return None
