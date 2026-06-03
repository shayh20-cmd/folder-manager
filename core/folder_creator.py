from pathlib import Path
from datetime import date
from models.template_model import load_template, resolve_names


def create_project_folders(
    base_dir: str, numeric_id: str, alpha_code: str, name: str
) -> Path:
    """
    numeric_id ('00-00') — מופיע בשם תיקיית הפרויקט הראשית בלבד.
    alpha_code ('XXXX')  — מופיע בכל שאר תיקיות הפרויקט.
    """
    template = load_template()
    today = date.today()
    root_name = f"{today.year}-{today.month:02d}-{numeric_id} - {name}"
    project_root = Path(base_dir) / root_name
    project_root.mkdir(parents=True, exist_ok=True)

    for node in template["structure"]:
        _create_node(project_root, resolve_names(node, alpha_code))

    return project_root


def _create_node(parent: Path, node: dict):
    d = parent / node["name"]
    d.mkdir(exist_ok=True)
    for child in node.get("children", []):
        _create_node(d, child)
