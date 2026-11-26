"""
Skill Extractor Module for ROBI AI Assistant.
Provides a comprehensive technical and soft skill dictionary with regex boundary matching.
"""
import re
from typing import List, Set, Dict

SKILL_DATABASE: Dict[str, List[str]] = {
    "Programming": [
        "Python", "Java", "C++", "JavaScript", "TypeScript", "SQL", "HTML", "CSS",
        "Go", "Rust", "PHP", "C#", "R", "Kotlin", "Swift"
    ],
    "Frameworks": [
        "React", "Node.js", "Django", "Flask", "FastAPI", "Streamlit", "Express",
        "Vue.js", "Angular", "Next.js", "Spring Boot", "Tailwind CSS"
    ],
    "AI & ML": [
        "Machine Learning", "Deep Learning", "NLP", "Natural Language Processing",
        "TensorFlow", "PyTorch", "Scikit-learn", "Computer Vision", "Keras",
        "Hugging Face", "Large Language Models", "Generative AI"
    ],
    "Data": [
        "Pandas", "NumPy", "Data Analysis", "Excel", "Power BI", "Tableau",
        "Spark", "Matplotlib", "Seaborn", "Data Visualization", "Statistics"
    ],
    "Cloud & DevOps": [
        "AWS", "Azure", "Google Cloud", "Docker", "Kubernetes", "Git", "Linux",
        "CI/CD", "GitHub Actions", "Terraform", "Nginx"
    ],
    "Databases": [
        "MySQL", "PostgreSQL", "MongoDB", "Redis", "SQLite", "Oracle",
        "Cassandra", "Elasticsearch", "DynamoDB"
    ],
    "Soft Skills": [
        "Communication", "Teamwork", "Leadership", "Problem Solving",
        "Critical Thinking", "Project Management", "Agile", "Scrum",
        "Time Management", "Collaboration"
    ]
}

# Flattened list of canonical skills
ALL_SKILLS: List[str] = [skill for cat in SKILL_DATABASE.values() for skill in cat]

# Synonym mappings
SYNONYMS: Dict[str, str] = {
    "py": "Python",
    "python3": "Python",
    "js": "JavaScript",
    "ts": "TypeScript",
    "reactjs": "React",
    "react.js": "React",
    "nodejs": "Node.js",
    "node.js": "Node.js",
    "postgres": "PostgreSQL",
    "mongo": "MongoDB",
    "ml": "Machine Learning",
    "dl": "Deep Learning",
    "natural language processing": "NLP",
    "sklearn": "Scikit-learn",
    "scikit learn": "Scikit-learn",
    "amazon web services": "AWS",
    "gcp": "Google Cloud",
    "google cloud platform": "Google Cloud",
    "k8s": "Kubernetes",
    "github": "Git",
    "gitlab": "Git",
    "powerbi": "Power BI",
    "ms excel": "Excel",
    "microsoft excel": "Excel",
}


def normalize_skill_name(skill: str) -> str:
    """Normalize user input skill to canonical standard."""
    clean = skill.strip().lower()
    if clean in SYNONYMS:
        return SYNONYMS[clean]
    for canon in ALL_SKILLS:
        if canon.lower() == clean:
            return canon
    return skill.strip()


def extract_skills(text: str) -> List[str]:
    """Extract recognized skills from text using boundary-safe regex."""
    if not text:
        return []
    
    padded_text = f" {text.lower()} "
    found_skills: Set[str] = set()

    for skill in ALL_SKILLS:
        skill_lower = skill.lower()
        escaped = re.escape(skill_lower)
        pattern = rf'(?:^|[\s,;:.()/[\]{{}}\-])({escaped})(?:$|[\s,;:.()/[\]{{}}\-])'
        if re.search(pattern, padded_text, re.IGNORECASE):
            found_skills.add(skill)

    # Check synonyms
    for syn, canon in SYNONYMS.items():
        escaped = re.escape(syn)
        pattern = rf'(?:^|[\s,;:.()/[\]{{}}\-])({escaped})(?:$|[\s,;:.()/[\]{{}}\-])'
        if re.search(pattern, padded_text, re.IGNORECASE):
            found_skills.add(canon)

    return sorted(list(found_skills))
