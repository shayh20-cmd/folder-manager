import shutil
from pathlib import Path
from datetime import date
from core.path_resolver import resolve


def publish_files(
    project: dict,
    plan_files: list[Path],
    other_files: list[Path],
    to_updated: bool = True,
    to_sent: bool = True,
    publish_date: date | None = None,
) -> Path:
    """
    Routes to the correct publish strategy based on whether the project has
    a folder_map (existing project) or not (new project using naming convention).
    """
    fm = project.get("folder_map") or {}
    if fm.get("sent_dir") or fm.get("updated_pdf_dir") or fm.get("updated_dwg_dir"):
        return _publish_existing(project, plan_files, other_files, to_updated, to_sent, publish_date)
    return _publish_new(project, plan_files, other_files, to_updated, to_sent, publish_date)


def _publish_new(
    project: dict,
    plan_files: list[Path],
    other_files: list[Path],
    to_updated: bool,
    to_sent: bool,
    publish_date,
) -> Path:
    """Standard publish for new projects — uses the default naming convention."""
    alpha    = project["alpha"]
    today    = publish_date or date.today()
    date_str = f"{today.year},{today.month:02d},{today.day:02d}"
    year_str = str(today.year)

    pub = resolve(project, "publish")

    updated_dirs: dict[str, Path] = {
        ext: pub / f"{alpha}-pub-updated" / f"{alpha}-pub-updated-{ext.upper()}"
        for ext in ("pdf", "dwg", "rvt")
    }

    sent_date = (
        pub
        / f"{alpha}-pub-@sent"
        / f"{alpha}-pub-sent-{year_str}"
        / f"{alpha}-pub-{date_str}"
    )

    if to_sent:
        for sub in ("PDF", "DWG", "RVT", "DOCS"):
            (sent_date / sub).mkdir(parents=True, exist_ok=True)

    if to_updated and to_sent:
        for ext, src in updated_dirs.items():
            if src.exists():
                for f in src.iterdir():
                    if f.is_file():
                        shutil.move(str(f), str(sent_date / ext.upper() / f.name))

    if to_updated:
        for d in updated_dirs.values():
            d.mkdir(parents=True, exist_ok=True)

    for f in plan_files:
        ext = f.suffix.lower().lstrip(".")
        if ext in updated_dirs:
            if to_updated:
                shutil.copy2(str(f), str(updated_dirs[ext] / f.name))
            if to_sent:
                shutil.copy2(str(f), str(sent_date / ext.upper() / f.name))
        else:
            if to_sent:
                shutil.copy2(str(f), str(sent_date / "DOCS" / f.name))

    if to_sent:
        for f in other_files:
            shutil.copy2(str(f), str(sent_date / "DOCS" / f.name))

    return sent_date


def _publish_existing(
    project: dict,
    plan_files: list[Path],
    other_files: list[Path],
    to_updated: bool,
    to_sent: bool,
    publish_date,
) -> Path:
    """
    Publish for existing projects — uses paths stored in folder_map.
    @sent: creates a date subfolder (DD.MM.YYYY) inside the mapped sent_dir.
    UPDATED: copies/overwrites into the mapped updated_pdf_dir / updated_dwg_dir,
             after archiving the previous contents to @sent.
    """
    root  = Path(project["path"])
    fm    = project.get("folder_map") or {}
    today = publish_date or date.today()

    # Date folder name — DD.MM.YYYY (Israeli convention, matches typical office usage)
    date_str = f"{today.day:02d}.{today.month:02d}.{today.year}"

    # ── @sent date folder ──────────────────────────────────────
    sent_date: Path | None = None
    if to_sent and fm.get("sent_dir"):
        sent_date = root / fm["sent_dir"] / date_str
        for sub in ("PDF", "DWG", "RVT", "DOCS"):
            (sent_date / sub).mkdir(parents=True, exist_ok=True)

    # ── Archive old UPDATED → @sent before replacing ──────────
    if to_updated and sent_date:
        for ext, key in (("PDF", "updated_pdf_dir"), ("DWG", "updated_dwg_dir")):
            if fm.get(key):
                upd_dir = root / fm[key]
                if upd_dir.exists():
                    for f in list(upd_dir.iterdir()):
                        if f.is_file():
                            shutil.move(str(f), str(sent_date / ext / f.name))

    # ── Copy new files ─────────────────────────────────────────
    for f in plan_files:
        ext = f.suffix.lower().lstrip(".")

        # → UPDATED folders
        if to_updated:
            upd_key = "updated_pdf_dir" if ext == "pdf" else \
                      "updated_dwg_dir" if ext == "dwg" else None
            if upd_key and fm.get(upd_key):
                upd_dir = root / fm[upd_key]
                upd_dir.mkdir(parents=True, exist_ok=True)
                shutil.copy2(str(f), str(upd_dir / f.name))

        # → @sent subfolders
        if to_sent and sent_date:
            sub = ext.upper() if ext in ("pdf", "dwg", "rvt") else "DOCS"
            (sent_date / sub).mkdir(parents=True, exist_ok=True)
            shutil.copy2(str(f), str(sent_date / sub / f.name))

    if to_sent and sent_date:
        for f in other_files:
            shutil.copy2(str(f), str(sent_date / "DOCS" / f.name))

    return sent_date or root / fm.get("sent_dir", "")


def receive_consultant_file(
    project: dict,
    consultant: str,
    version: str,
    plan_files: list[Path],
    doc_files: list[Path],
) -> Path:
    """
    plan_files → versioned plans folder + updated-PDF refresh.
    doc_files  → flat docs folder (no versioning).
    Destination is inside the existing consultants folder (folder_map aware).
    """
    alpha     = project["alpha"]
    cons_base = resolve(project, "consultants") / f"{alpha}-{consultant}"
    dest      = cons_base

    if plan_files:
        plans_dir  = cons_base / f"{alpha}-{consultant}-plans"
        archive    = plans_dir / f"{alpha}-{consultant}-plans-@ver"
        ver_folder = plans_dir / f"{alpha}-{consultant}-plans-{version}"

        archive.mkdir(parents=True, exist_ok=True)
        if ver_folder.exists():
            arc_dest = archive / ver_folder.name
            if arc_dest.exists():
                shutil.rmtree(str(arc_dest))
            shutil.move(str(ver_folder), str(arc_dest))

        ver_folder.mkdir(parents=True, exist_ok=True)
        for f in plan_files:
            shutil.copy2(str(f), str(ver_folder / f.name))

        updated_pdf = plans_dir / f"{alpha}-{consultant}-updated-PDF"
        updated_pdf.mkdir(exist_ok=True)
        for f in updated_pdf.iterdir():
            if f.is_file():
                f.unlink()
        for f in plan_files:
            if f.suffix.lower() == ".pdf":
                shutil.copy2(str(f), str(updated_pdf / f.name))

        dest = ver_folder

    if doc_files:
        docs_dir = cons_base / f"{alpha}-{consultant}-docs"
        docs_dir.mkdir(parents=True, exist_ok=True)
        for f in doc_files:
            shutil.copy2(str(f), str(docs_dir / f.name))
        if not plan_files:
            dest = docs_dir

    return dest


def receive_garm_file(
    project: dict,
    authority: str,
    direction: str,
    plan_files: list[Path],
    doc_files: list[Path],
) -> Path:
    alpha = project["alpha"]
    base  = resolve(project, "garm") / f"{alpha}-garm-{authority}" / direction

    if plan_files:
        base.mkdir(parents=True, exist_ok=True)
        for f in plan_files:
            shutil.copy2(str(f), str(base / f.name))

    if doc_files:
        docs_dir = base / "docs"
        docs_dir.mkdir(parents=True, exist_ok=True)
        for f in doc_files:
            shutil.copy2(str(f), str(docs_dir / f.name))

    return base


def receive_general_file(
    project: dict,
    category: str,
    plan_files: list[Path],
    doc_files: list[Path],
) -> Path:
    alpha = project["alpha"]
    base  = resolve(project, "receive") / f"{alpha}-receive-{category}"

    if plan_files:
        base.mkdir(parents=True, exist_ok=True)
        for f in plan_files:
            shutil.copy2(str(f), str(base / f.name))

    if doc_files:
        docs_dir = base / "docs"
        docs_dir.mkdir(parents=True, exist_ok=True)
        for f in doc_files:
            shutil.copy2(str(f), str(docs_dir / f.name))

    return base


def get_next_consultant_version(project: dict, consultant: str) -> str:
    alpha     = project["alpha"]
    plans_dir = (
        resolve(project, "consultants")
        / f"{alpha}-{consultant}"
        / f"{alpha}-{consultant}-plans"
    )
    if not plans_dir.exists():
        return "v01"
    prefix = f"{alpha}-{consultant}-plans-v"
    nums = [
        int(item.name[len(prefix):])
        for item in plans_dir.iterdir()
        if item.is_dir()
        and item.name.startswith(prefix)
        and item.name[len(prefix):].isdigit()
    ]
    return f"v{max(nums, default=0) + 1:02d}"
