import json
from pathlib import Path

TEMPLATE_PATH = Path.home() / "AppData" / "Local" / "FolderManager" / "template.json"

CONSULTANTS = [
    "civil", "structural", "electricity", "sanitry", "safety",
    "traffic", "waterproofing", "cranes", "maintenance", "shielding", "survey",
]

CONSULTANT_NAMES = {
    "civil":         "Civil / Infrastructure",
    "structural":    "Structural",
    "electricity":   "Electrical",
    "sanitry":       "Plumbing / Sanitary",
    "safety":        "Fire Safety",
    "traffic":       "Traffic",
    "waterproofing": "Waterproofing",
    "cranes":        "Cranes",
    "maintenance":   "Maintenance",
    "shielding":     "Shielding",
    "survey":        "Survey",
}
# Legacy alias
CONSULTANT_NAMES_HE = CONSULTANT_NAMES

GARM_AUTHORITIES = ["Health", "IEC", "MMM", "permit", "Water"]

GARM_NAMES = {
    "Health": "Ministry of Health",
    "IEC":    "Electric Company (IEC)",
    "MMM":    "Local Authority",
    "permit": "Building Permit",
    "Water":  "Water Authority",
}
GARM_NAMES_HE = GARM_NAMES

RECEIVE_CATEGORIES = ["MUNI", "permit", "PM", "suppliers"]

RECEIVE_NAMES = {
    "MUNI":      "Municipality",
    "permit":    "Permit",
    "PM":        "Project Manager",
    "suppliers": "Suppliers",
}
RECEIVE_NAMES_HE = RECEIVE_NAMES


def _consultant_subtree(c: str) -> dict:
    return {
        "name": f"XXXX-{c}",
        "children": [
            {
                "name": f"XXXX-{c}-plans",
                "children": [
                    {"name": f"XXXX-{c}-plans-@ver"},
                    {"name": f"XXXX-{c}-plans-v01"},
                    {"name": f"XXXX-{c}-updated-PDF"},
                ],
            },
            {
                "name": f"XXXX-{c}-docs",
                "children": [
                    {"name": f"XXXX-{c}-docs-@ver"},
                    {"name": f"XXXX-{c}-docs-v01"},
                    {"name": f"XXXX-{c}-Design Principles"},
                    {"name": f"XXXX-{c}-docs-tender"},
                ],
            },
        ],
    }


def get_default_template() -> dict:
    return {
        "version": 1,
        "consultants": CONSULTANTS,
        "garm_authorities": GARM_AUTHORITIES,
        "structure": [
            {
                "name": "XXXX-work",
                "children": [
                    {"name": "XXXX-plans", "children": [{"name": "XXXX-plans-@ver"}]},
                    {"name": "XXXX-rvt"},
                    {"name": "XXXX-details"},
                    {
                        "name": "XXXX-consultants",
                        "children": [_consultant_subtree(c) for c in CONSULTANTS],
                    },
                    {
                        "name": "XXXX-publish",
                        "children": [
                            {
                                "name": "XXXX-pub-updated",
                                "children": [
                                    {"name": "XXXX-pub-updated-PDF"},
                                    {"name": "XXXX-pub-updated-DWG"},
                                ],
                            },
                            {"name": "XXXX-pub-@sent"},
                        ],
                    },
                    {
                        "name": "XXXX-garm",
                        "children": [
                            {
                                "name": "XXXX-garm-permit",
                                "children": [
                                    {"name": "XXXX-garm-permit-@ver"},
                                    {"name": "XXXX-garm-permit-v01"},
                                ],
                            },
                            {"name": "XXXX-garm-Health"},
                            {"name": "XXXX-garm-IEC"},
                            {"name": "XXXX-garm-MMM"},
                            {"name": "XXXX-garm-Water"},
                        ],
                    },
                ],
            },
            {
                "name": "XXXX-docs",
                "children": [
                    {"name": "XXXX-docs-@ver"},
                    {"name": "XXXX-docs-MOMs"},
                ],
            },
            {
                "name": "XXXX-3D",
                "children": [
                    {
                        "name": "XXXX-3D-SKP",
                        "children": [
                            {"name": "XXXX-3D-SKP-@ver"},
                            {"name": "XXXX-3D-SKP-v01"},
                        ],
                    },
                    {"name": "XXXX-3D-Lum", "children": [{"name": "XXXX-3D-Lum-v01"}]},
                    {"name": "XXXX-3D-renders", "children": [{"name": "XXXX-3D-renders-v01"}]},
                ],
            },
            {
                "name": "XXXX-presentation",
                "children": [
                    {
                        "name": "XXXX-pres-v01",
                        "children": [
                            {"name": "XXXX-pres-v01-JPG"},
                            {"name": "XXXX-pres-v01-PDF"},
                            {"name": "XXXX-pres-v01-PSD"},
                        ],
                    }
                ],
            },
            {
                "name": "XXXX-receive",
                "children": [
                    {"name": "XXXX-receive-MUNI"},
                    {"name": "XXXX-receive-permit"},
                    {"name": "XXXX-receive-PM"},
                    {"name": "XXXX-receive-suppliers"},
                ],
            },
            {
                "name": "XXXX-lib",
                "children": [
                    {"name": "XXXX-lib-acad"},
                    {"name": "XXXX-lib-suppliers"},
                    {"name": "XXXX-lib-TABA"},
                ],
            },
        ],
    }


def load_template() -> dict:
    TEMPLATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    if TEMPLATE_PATH.exists():
        with open(TEMPLATE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    t = get_default_template()
    save_template(t)
    return t


def save_template(template: dict):
    TEMPLATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(TEMPLATE_PATH, "w", encoding="utf-8") as f:
        json.dump(template, f, ensure_ascii=False, indent=2)


def resolve_names(node: dict, code: str) -> dict:
    result = {"name": node["name"].replace("XXXX", code)}
    if "children" in node:
        result["children"] = [resolve_names(c, code) for c in node["children"]]
    return result
