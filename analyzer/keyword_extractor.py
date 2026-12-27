import re
import unicodedata
from collections import Counter

STOP_WORDS = set("""about above after again also among and are because been before being
below between both could description during each either every from have having here
ideal into job more most must need other over please role should skills skill some such
than that their them then there these they this those through under until upon
very want were what when where which while will with within would your you
looking experience required requirements candidate strong work working""".split())


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).casefold()
    text = re.sub(r"[‐‑‒–—]", "-", text)
    return re.sub(r"\s+", " ", text).strip()


def canonical_skill(skill, catalog):
    key = normalize(skill)
    for canonical, aliases in catalog.items():
        if key == canonical or key in aliases:
            return canonical
    return key


def detect(text, catalog, extra_skills):
    vocabulary = dict(catalog)
    for skill in extra_skills:
        key = canonical_skill(skill, catalog)
        vocabulary.setdefault(key, ())
    matches = []
    for skill, aliases in vocabulary.items():
        for term in (skill, *aliases):
            pattern = r"(?<!\w)" + re.escape(term) + r"(?!\w)"
            if re.search(pattern, text):
                matches.append(skill)
                break
    return sorted(matches)


def extract_keywords(job_text, known_tech, known_soft):
    from .skill_catalog import TECH_SKILLS, SOFT_SKILLS

    normalized = normalize(job_text)
    words = re.findall(r"[^\W\d_]+", normalized)
    counts = Counter(w for w in words if len(w) > 3 and w not in STOP_WORDS)
    return {
        "job_tech_skills": detect(normalized, TECH_SKILLS, known_tech),
        "job_soft_skills": detect(normalized, SOFT_SKILLS, known_soft),
        "common_keywords": [word for word, _ in counts.most_common(15)],
    }
