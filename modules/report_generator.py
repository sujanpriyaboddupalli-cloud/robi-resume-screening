"""
Report Generator Module for ROBI AI Assistant.
Generates CSV export reports for recruiters and hiring managers.
Includes Pandas implementation and standard library csv fallback.
"""
import io
import csv
from typing import List, Dict, Any

try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except (ImportError, Exception):
    PANDAS_AVAILABLE = False


def generate_csv_report(candidates: List[Dict[str, Any]]) -> str:
    """Generate CSV string containing candidate screening metrics and skills."""
    if not candidates:
        return ""

    if PANDAS_AVAILABLE:
        rows = []
        for cand in candidates:
            rows.append({
                "Rank": cand.get("rank", "-"),
                "Candidate Name": cand.get("name", "Unknown"),
                "Resume Filename": cand.get("filename", ""),
                "Overall Match Score (%)": cand.get("overall_score", 0),
                "TF-IDF Similarity (%)": cand.get("tfidf_score", 0),
                "Skill Coverage (%)": cand.get("skill_coverage_score", 0),
                "Matched Skills": ", ".join(cand.get("matched_skills", [])),
                "Missing Skills to Verify": ", ".join(cand.get("missing_skills", [])),
                "Additional Skills": ", ".join(cand.get("additional_skills", [])),
                "Recruiter Status": cand.get("status", "Under Review"),
                "Notes": cand.get("reviewer_notes", "")
            })
        df = pd.DataFrame(rows)
        return df.to_csv(index=False)
    else:
        # Standard library CSV fallback
        output = io.StringIO()
        fieldnames = [
            "Rank", "Candidate Name", "Resume Filename", "Overall Match Score (%)",
            "TF-IDF Similarity (%)", "Skill Coverage (%)", "Matched Skills",
            "Missing Skills to Verify", "Additional Skills", "Recruiter Status", "Notes"
        ]
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()
        for cand in candidates:
            writer.writerow({
                "Rank": cand.get("rank", "-"),
                "Candidate Name": cand.get("name", "Unknown"),
                "Resume Filename": cand.get("filename", ""),
                "Overall Match Score (%)": cand.get("overall_score", 0),
                "TF-IDF Similarity (%)": cand.get("tfidf_score", 0),
                "Skill Coverage (%)": cand.get("skill_coverage_score", 0),
                "Matched Skills": ", ".join(cand.get("matched_skills", [])),
                "Missing Skills to Verify": ", ".join(cand.get("missing_skills", [])),
                "Additional Skills": ", ".join(cand.get("additional_skills", [])),
                "Recruiter Status": cand.get("status", "Under Review"),
                "Notes": cand.get("reviewer_notes", "")
            })
        return output.getvalue()
