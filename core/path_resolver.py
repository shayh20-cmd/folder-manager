from pathlib import Path


def resolve(project: dict, role: str, *extra: str) -> Path:
    """
    Resolve a logical folder role to an actual Path using the project's
    stored folder_map, falling back to default naming convention.

    Roles
    -----
    "work"         → project_root / work_dir
    "consultants"  → work / consultants_dir
    "garm"         → work / garm_dir
    "publish"      → work / publish_dir
    "receive"      → project_root / receive_dir   (general receive)

    Extra path parts are appended after the resolved base.
    """
    alpha = project["alpha"]
    root  = Path(project["path"])
    fm    = project.get("folder_map") or {}

    def _d(key: str, default: str) -> str:
        v = fm.get(key)
        return v if v else default

    work = root / _d("work_dir", f"{alpha}-work")

    if role == "work":
        base = work
    elif role == "consultants":
        base = work / _d("consultants_dir", f"{alpha}-consultants")
    elif role == "garm":
        base = work / _d("garm_dir", f"{alpha}-garm")
    elif role == "publish":
        base = work / _d("publish_dir", f"{alpha}-publish")
    elif role == "receive":
        base = root / _d("receive_dir", f"{alpha}-receive")
    else:
        raise ValueError(f"Unknown role: {role!r}")

    for part in extra:
        base = base / part
    return base
