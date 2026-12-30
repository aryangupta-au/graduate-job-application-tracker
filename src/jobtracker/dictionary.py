"""Curated skill dictionary for keyword extraction.

This is deliberately transparent and simplified: it matches known terms and
aliases in advertisement text. It is not a language model and it cannot judge
depth of experience. See docs/skill-gap.md.
"""

SKILL_ALIASES = {
    "Python": ["python"],
    "TypeScript": ["typescript"],
    "JavaScript": ["javascript", "js"],
    "React": ["react", "react.js", "reactjs"],
    "Next.js": ["next.js", "nextjs"],
    "Node.js": ["node.js", "nodejs", "node"],
    "Express": ["express"],
    "FastAPI": ["fastapi"],
    "Java": ["java"],
    "C#": ["c#", "csharp"],
    ".NET": [".net", "dotnet", "asp.net"],
    "Go": ["golang"],
    "PHP": ["php", "laravel"],
    "SQL": ["sql"],
    "PostgreSQL": ["postgresql", "postgres"],
    "MySQL": ["mysql"],
    "SQLite": ["sqlite"],
    "Docker": ["docker"],
    "Kubernetes": ["kubernetes", "k8s"],
    "AWS": ["aws", "amazon web services"],
    "Azure": ["azure"],
    "Git": ["git", "github"],
    "GitHub Actions": ["github actions"],
    "Linux": ["linux"],
    "REST API": ["rest api", "restful", "rest apis"],
    "Testing": ["unit testing", "unit tests", "pytest", "jest", "test automation"],
    "CI/CD": ["ci/cd", "continuous integration", "continuous delivery"],
    "Networking": ["networking", "tcp/ip", "dns", "dhcp", "routing", "switching"],
    "Cybersecurity": ["cybersecurity", "cyber security", "information security"],
    "SIEM": ["siem", "splunk", "sentinel"],
    "Incident Response": ["incident response"],
    "IT Support": ["it support", "service desk", "help desk", "helpdesk"],
    "Microsoft 365": ["microsoft 365", "office 365", "m365"],
    "Active Directory": ["active directory"],
    "Agile": ["agile", "scrum"],
    "HTML/CSS": ["html", "css"],
    "Data Analysis": ["data analysis", "pandas", "excel"],
    "Communication": ["communication skills", "stakeholder"],
}

# Reverse lookup: alias -> canonical skill
ALIAS_TO_SKILL = {alias: skill for skill, aliases in SKILL_ALIASES.items() for alias in aliases}

def canonical_skill(name):
    key = str(name or "").strip().lower()
    if key in ALIAS_TO_SKILL:
        return ALIAS_TO_SKILL[key]
    for skill in SKILL_ALIASES:
        if skill.lower() == key:
            return skill
    return str(name or "").strip()
