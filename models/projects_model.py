import json
import re
from pathlib import Path
from datetime import date

PROJECTS_PATH = Path.home() / "AppData" / "Local" / "FolderManager" / "projects.json"


def _ensure():
    PROJECTS_PATH.parent.mkdir(parents=True, exist_ok=True)


def load_projects() -> list[dict]:
    _ensure()
    if PROJECTS_PATH.exists():
        with open(PROJECTS_PATH, "r", encoding="utf-8") as f:
            return json.load(f).get("projects", [])
    return []


def save_projects(projects: list[dict]):
    _ensure()
    with open(PROJECTS_PATH, "w", encoding="utf-8") as f:
        json.dump({"projects": projects}, f, ensure_ascii=False, indent=2)


def add_project(
    numeric_id: str,
    alpha_code: str,
    name: str,
    path: str,
    folder_map: dict | None = None,
) -> dict:
    """
    numeric_id — קוד מספרי בפורמט '00-00', מופיע בתיקייה הראשית בלבד
    alpha_code — 4 אותיות באנגלית, מופיעות בכל שאר התיקיות בפרויקט
    """
    projects = load_projects()
    projects = [p for p in projects if p["id"] != numeric_id]
    project: dict = {
        "id": numeric_id,
        "alpha": alpha_code.upper(),
        "name": name,
        "path": path,
        "added": str(date.today()),
    }
    if folder_map:
        project["folder_map"] = folder_map
    projects.insert(0, project)
    save_projects(projects)
    return project


def remove_project(numeric_id: str):
    projects = [p for p in load_projects() if p["id"] != numeric_id]
    save_projects(projects)


def scan_folder_map(folder_path: str, alpha: str) -> dict:
    """
    Scan an existing project (BFS, max depth 5) for publish-related folders:
      sent_dir        — the @sent / sent base folder
      updated_pdf_dir — the UPDATED folder for PDF files
      updated_dwg_dir — the UPDATED folder for DWG files

    All values are relative POSIX paths from folder_path.
    """
    from collections import deque

    root = Path(folder_path)
    fm: dict = {}

    _SENT_HINTS    = {"@sent", "sent", "שלוח", "שליחה", "שלוחות", "pub-sent"}
    _UPD_PDF_HINTS = {"updated-pdf", "pub-updated-pdf", "upd-pdf", "updated_pdf"}
    _UPD_DWG_HINTS = {"updated-dwg", "pub-updated-dwg", "upd-dwg", "updated_dwg"}
    _UPD_GEN_HINTS = {"updated", "מעודכן", "pub-updated", "current-issue", "current"}

    def _bfs(hints: set[str], max_depth: int = 5) -> Path | None:
        q = deque([(root, 0)])
        while q:
            cur, d = q.popleft()
            if d >= max_depth:
                continue
            try:
                for item in sorted(cur.iterdir()):
                    if not item.is_dir():
                        continue
                    if any(h in item.name.lower() for h in hints):
                        return item
                    q.append((item, d + 1))
            except PermissionError:
                continue
        return None

    def _rel(p: Path) -> str:
        return p.relative_to(root).as_posix()

    # ── @sent ──────────────────────────────────────────────────
    hit = _bfs(_SENT_HINTS)
    if hit:
        fm["sent_dir"] = _rel(hit)

    # ── UPDATED PDF / DWG (try specific names first) ───────────
    pdf_hit = _bfs(_UPD_PDF_HINTS)
    dwg_hit = _bfs(_UPD_DWG_HINTS)

    # fallback: generic UPDATED folder, look for PDF/DWG subfolders
    if not pdf_hit or not dwg_hit:
        upd_hit = _bfs(_UPD_GEN_HINTS)
        if upd_hit:
            if not pdf_hit:
                sub = upd_hit / "PDF"
                fm["updated_pdf_dir"] = _rel(sub if sub.exists() else upd_hit)
            if not dwg_hit:
                sub = upd_hit / "DWG"
                fm["updated_dwg_dir"] = _rel(sub if sub.exists() else upd_hit)

    if pdf_hit:
        fm["updated_pdf_dir"] = _rel(pdf_hit)
    if dwg_hit:
        fm["updated_dwg_dir"] = _rel(dwg_hit)

    return fm


def detect_alpha_from_folder(folder_path: str) -> str | None:
    """
    סורק תתי-תיקיות ברמה הראשונה ומחפש קידומת בפורמט XXXX-
    מחזיר את קוד ה-alpha שנמצא, או None.
    """
    p = Path(folder_path)
    try:
        for item in sorted(p.iterdir()):
            if item.is_dir():
                m = re.match(r'^([A-Za-z]{3,5})-', item.name)
                if m:
                    return m.group(1).upper()
    except PermissionError:
        pass
    return None


def parse_project_folder(folder_path: str) -> tuple[str, str] | None:
    """
    נסה לחלץ (numeric_id, name) משם תיקייה בפורמט:
    'YYYY-MM-NN-NN - Project Name'
    מחזיר None אם הפורמט לא מוכר.
    """
    folder_name = Path(folder_path).name
    parts = folder_name.split(" - ", 1)
    if len(parts) != 2:
        return None
    prefix, name = parts
    segs = prefix.split("-")
    if len(segs) == 4:
        try:
            int(segs[0])  # year
            int(segs[1])  # month
            int(segs[2])  # first pair
            int(segs[3])  # second pair
            return f"{segs[2]}-{segs[3]}", name
        except ValueError:
            pass
    return None
