"""
Matching Engine Module for ROBI AI Assistant.
Calculates TF-IDF vectorization, Cosine Similarity, Skill Coverage, and Candidate Rankings.
Includes both Scikit-learn implementation and built-in pure Python fallback.
"""
import math
from collections import Counter
from typing import List, Dict, Any

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except (ImportError, Exception):
    SKLEARN_AVAILABLE = False

from .skill_extractor import extract_skills, normalize_skill_name
from .text_preprocessor import clean_text, tokenize_text


def _calculate_pure_python_similarity(job_text: str, resume_texts: List[str]) -> List[float]:
    """Pure Python TF-IDF and Cosine Similarity fallback when scikit-learn is not yet installed."""
    docs = [tokenize_text(job_text)] + [tokenize_text(r) for r in resume_texts]
    vocab = sorted(list({token for doc in docs for token in doc}))
    if not vocab:
        return [0.0] * len(resume_texts)

    N = len(docs)
    df = Counter()
    for doc in docs:
        for word in set(doc):
            df[word] += 1

    # idf = ln((1 + N) / (1 + df)) + 1
    idf = {word: math.log((1 + N) / (1 + df[word])) + 1 for word in vocab}

    # Vectorize docs
    vectors = []
    for doc in docs:
        tf = Counter(doc)
        doc_len = len(doc) or 1
        vec = []
        for word in vocab:
            tf_val = (tf[word] / doc_len)
            vec.append(tf_val * idf[word])
        # L2 norm
        norm = math.sqrt(sum(v * v for v in vec))
        if norm > 0:
            vec = [v / norm for v in vec]
        vectors.append(vec)

    job_vec = vectors[0]
    sims = []
    for res_vec in vectors[1:]:
        dot = sum(j * r for j, r in zip(job_vec, res_vec))
        sims.append(round(max(0.0, min(100.0, dot * 100)), 2))
    return sims


def calculate_similarity(job_text: str, resume_texts: List[str]) -> List[float]:
    """
    Vectorize job description and resume texts using Scikit-Learn TF-IDF (or pure Python fallback),
    and compute cosine similarity scores (0-100%).
    """
    if not resume_texts:
        return []

    if not SKLEARN_AVAILABLE:
        return _calculate_pure_python_similarity(job_text, resume_texts)

    # Preprocess texts
    corpus = [clean_text(job_text)] + [clean_text(res) for res in resume_texts]

    try:
        vectorizer = TfidfVectorizer(
            stop_words='english',
            ngram_range=(1, 2),
            sublinear_tf=True
        )
        tfidf_matrix = vectorizer.fit_transform(corpus)
        job_vector = tfidf_matrix[0:1]
        resume_vectors = tfidf_matrix[1:]

        sim_scores = cosine_similarity(job_vector, resume_vectors).flatten()
        return [round(float(score) * 100, 2) for score in sim_scores]
    except Exception as e:
        print(f"Scikit-learn warning: {e}, using pure Python fallback.")
        return _calculate_pure_python_similarity(job_text, resume_texts)


def screen_resumes(job_data: Dict[str, Any], candidates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Execute full screening pipeline:
    1. Extract skills from resumes
    2. Compute TF-IDF cosine similarity
    3. Calculate required skill coverage
    4. Compute transparent match score:
       Overall Score = (70% × TF-IDF) + (30% × Skill Coverage)
    5. Rank candidates from highest to lowest score
    """
    if not candidates:
        return []

    # Normalize required skills
    raw_req_skills = job_data.get("required_skills", [])
    required_skills = [normalize_skill_name(s) for s in raw_req_skills if s.strip()]

    # Combine job text
    job_full_text = f"{job_data.get('title', '')} {job_data.get('description', '')} {' '.join(required_skills)}"
    resume_texts = [cand.get("raw_text", "") for cand in candidates]

    # Compute TF-IDF Cosine Similarity
    tfidf_scores = calculate_similarity(job_full_text, resume_texts)

    screened_candidates = []

    for idx, cand in enumerate(candidates):
        cand_text = cand.get("raw_text", "")
        extracted_skills = extract_skills(cand_text)
        cand_skill_set = {s.lower() for s in extracted_skills}

        # Matched and missing required skills
        matched_required = [s for s in required_skills if s.lower() in cand_skill_set]
        missing_required = [s for s in required_skills if s.lower() not in cand_skill_set]

        # Additional skills
        req_lower_set = {s.lower() for s in required_skills}
        additional_skills = [s for s in extracted_skills if s.lower() not in req_lower_set]

        # Skill coverage calculation
        if required_skills:
            skill_coverage = round((len(matched_required) / len(required_skills)) * 100, 1)
        else:
            skill_coverage = 100.0 if extracted_skills else 50.0

        tfidf_score = tfidf_scores[idx]

        # Overall Score Formula: (70% × TF-IDF) + (30% × Skill Coverage)
        if required_skills:
            overall_score = round((0.70 * tfidf_score) + (0.30 * skill_coverage), 1)
        else:
            overall_score = round(tfidf_score, 1)

        overall_score = max(0.0, min(100.0, overall_score))

        item = {
            **cand,
            "extracted_skills": extracted_skills,
            "matched_skills": matched_required,
            "missing_skills": missing_required,
            "additional_skills": additional_skills,
            "tfidf_score": tfidf_score,
            "skill_coverage_score": skill_coverage,
            "overall_score": overall_score
        }
        screened_candidates.append(item)

    # Sort descending by overall score, then TF-IDF
    screened_candidates.sort(key=lambda x: (x["overall_score"], x["tfidf_score"]), reverse=True)

    # Assign ranks
    for rank_idx, cand in enumerate(screened_candidates, 1):
        cand["rank"] = rank_idx

    return screened_candidates
