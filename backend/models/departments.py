from __future__ import annotations

from dataclasses import dataclass

@dataclass(frozen=True)
class DepartmentProfile:
    code: str
    name: str
    services: tuple[str, ...]
    keywords: tuple[str, ...]

DEPARTMENT_PROFILES: dict[str, DepartmentProfile] = {
    "cdo_dao": DepartmentProfile(
        code="cdo_dao",
        name="District Administration Office",
        services=(
            "citizenship", "national identity card", "passport recommendation",
            "marriage registration", "migration certificate", "character certificate",
            "administrative recommendation",
        ),
        keywords=(
            "citizenship", "national id", "nid", "passport", "marriage registration",
            "migration certificate", "character certificate", "cdo", "dao",
            "district administration",
        ),
    ),
    "nepal_police": DepartmentProfile(
        code="nepal_police",
        name="Nepal Police (including Cyber Bureau)",
        services=(
            "online bullying", "social media harassment", "cybercrime", "online fraud",
            "fir procedure", "missing person report", "theft report", "emergency complaint",
        ),
        keywords=(
            "police", "cyber bureau", "cybercrime", "hacked", "harassment", "bullying",
            "online fraud", "scam", "fir", "missing person", "theft", "stolen", "complaint",
            "emergency",
        ),
    ),
    "municipality": DepartmentProfile(
        code="municipality",
        name="Municipality / Metropolitan Office",
        services=(
            "birth registration", "death registration", "business registration",
            "building permit", "property tax", "local recommendation",
            "household registration",
        ),
        keywords=(
            "municipality", "metropolitan", "birth registration", "death registration",
            "business registration", "building permit", "property tax", "house map",
            "household registration", "ward office",
        ),
    ),
    "public_health": DepartmentProfile(
        code="public_health",
        name="Public Health Office",
        services=(
            "health certificate", "vaccination program", "government health scheme",
            "public health advisory", "hospital referral", "disease prevention",
        ),
        keywords=(
            "health certificate", "vaccination", "vaccine", "immunization", "hospital",
            "health scheme", "disease", "outbreak", "referral", "clinic", "epidemic",
        ),
    ),
}

def all_codes() -> list[str]:
    return list(DEPARTMENT_PROFILES.keys())
