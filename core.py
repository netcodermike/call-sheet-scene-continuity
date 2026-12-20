"""Compare tracked costume and prop states in story order."""

GROUPS = ("costumes", "props")


def label(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be nonempty text")
    return value


def states(value, field):
    if not isinstance(value, dict):
        raise ValueError(f"{field} must map item names to state descriptions")
    extra = value.keys() - set(GROUPS)
    if extra:
        raise ValueError(f"unrecognized item group in {field}: {min(extra)}")
    result = {}
    for group in GROUPS:
        items = value.get(group, {})
        if not isinstance(items, dict):
            raise ValueError(f"{field}.{group} must be an object")
        result[group] = {label(name, "item name"): label(state, "item state")
                         for name, state in items.items()}
    return result


def analyze(data):
    rows = data.get("scenes")
    if not isinstance(rows, list) or not rows:
        raise ValueError("scenes must be a nonempty list")
    scenes = []
    ids = set()
    positions = set()
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("each scene must be an object")
        name = label(row.get("id"), "scene id")
        position = row.get("story_order")
        if type(position) is not int or position < 1:
            raise ValueError(f"{name}: story_order must be a positive integer")
        if name in ids or position in positions:
            raise ValueError("scene IDs and story_order values must be unique")
        reset = row.get("reset_before")
        if reset is not None:
            label(reset, f"{name}.reset_before")
        scenes.append((position, name, states(row.get("start"), f"{name}.start"),
                       states(row.get("end"), f"{name}.end"), reset))
        ids.add(name)
        positions.add(position)
    scenes.sort()

    handoffs = []
    for earlier, later in zip(scenes, scenes[1:]):
        _, previous, _, closing, _ = earlier
        _, current, opening, _, reset = later
        changes = []
        untracked = []
        if reset is None:
            for group in GROUPS:
                a, b = closing[group], opening[group]
                for item in sorted(a.keys() | b.keys()):
                    entry = {"group": group, "item": item, "before": a.get(item), "after": b.get(item)}
                    if item not in a or item not in b:
                        untracked.append(entry)
                    elif a[item] != b[item]:
                        changes.append(entry)
        handoffs.append({"from": previous, "to": current, "reset": reset,
                         "mismatches": changes, "untracked": untracked})
    return {"review_scenes": [h["to"] for h in handoffs if h["mismatches"] or h["untracked"]],
            "story_order": [scene[1] for scene in scenes], "handoffs": handoffs}


def render(report):
    lines = ["Story order: " + " > ".join(report["story_order"]), ""]
    for link in report["handoffs"]:
        route = f'{link["from"]} > {link["to"]}'
        if link["reset"] is not None:
            lines.append(f'{route}   Reset: {link["reset"]}')
            continue
        lines.append(f'{route}   {len(link["mismatches"])} mismatches, {len(link["untracked"])} untracked')
        for issue in link["mismatches"] + link["untracked"]:
            before = issue["before"] if issue["before"] is not None else "(untracked)"
            after = issue["after"] if issue["after"] is not None else "(untracked)"
            lines.append(f'  {issue["group"]} / {issue["item"]}: {before} > {after}')
    lines.append(f'Review scenes: {report["review_scenes"]}')
    return "\n".join(lines)
