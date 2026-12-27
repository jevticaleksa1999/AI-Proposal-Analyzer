from .models import AnalysisResult
from .keyword_extractor import canonical_skill, extract_keywords
from .skill_catalog import TECH_SKILLS, SOFT_SKILLS


def analyze_job(job_text, profile):
    tech = {canonical_skill(skill, TECH_SKILLS) for skill in profile.tech_skills}
    soft = {canonical_skill(skill, SOFT_SKILLS) for skill in profile.soft_skills}
    extracted = extract_keywords(job_text, tech, soft)
    job_tech = set(extracted["job_tech_skills"])
    job_soft = set(extracted["job_soft_skills"])
    matched_tech = sorted(job_tech & tech)
    missing_tech = sorted(job_tech - tech)
    matched_soft = sorted(job_soft & soft)
    missing_soft = sorted(job_soft - soft)
    keywords = extracted["common_keywords"]
    suggestions = []
    if matched_tech:
        suggestions.append("Highlight relevant examples of your work with " + ", ".join(matched_tech) + ".")
    if matched_soft:
        suggestions.append("Describe a real example demonstrating " + ", ".join(matched_soft) + ".")
    if missing_tech or missing_soft:
        suggestions.append("Review these skills not listed in your profile before applying: " +
                           ", ".join(missing_tech + missing_soft) +
                           ". Only claim experience you actually have.")
    if keywords:
        suggestions.append("Review the job context for these recurring terms: " + ", ".join(keywords[:5]) + ".")
    if not suggestions:
        suggestions.append("Review the full description manually; no catalog skills or useful keywords were detected.")
    return AnalysisResult(
        job_tech_skills=sorted(job_tech), job_soft_skills=sorted(job_soft),
        matched_tech=matched_tech, missing_tech=missing_tech,
        matched_soft=matched_soft, missing_soft=missing_soft,
        common_keywords=keywords, suggestions=suggestions,
    )
