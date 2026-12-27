import json
from pathlib import Path

from .models import Profile
from .keyword_extractor import canonical_skill
from .skill_catalog import TECH_SKILLS, SOFT_SKILLS

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_profile(path=None):
    if path is None:
        local = DATA_DIR / "profile.json"
        path = local if local.exists() else DATA_DIR / "profile.example.json"

    with Path(path).open(encoding="utf-8") as handle:
        data = json.load(handle)

    if not isinstance(data, dict):
        raise ValueError("Profile must be a JSON object.")

    def text_field(key):
        value = data.get(key)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Profile field '{key}' must be a non-empty string.")
        return value.strip()

    def skills_field(key, catalog):
        values = data.get(key)
        if not isinstance(values, list) or any(
            not isinstance(value, str) or not value.strip() for value in values
        ):
            raise ValueError(f"Profile field '{key}' must be a list of skill names.")
        return sorted({canonical_skill(value, catalog) for value in values})

    return Profile(text_field("name"), text_field("title"),
                   skills_field("tech_skills", TECH_SKILLS),
                   skills_field("soft_skills", SOFT_SKILLS))
