import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

# Local cache for SentenceTransformer to prevent reloading during execution
_model_cache = None

def get_embedding_model():
    """Load and cache the sentence transformer model. Works both in Streamlit and stand-alone CLI environments."""
    global _model_cache
    if _model_cache is None:
        try:
            import streamlit as st
            # If running inside a streamlit context, cache the resource
            @st.cache_resource
            def _cached_load():
                return SentenceTransformer('all-MiniLM-L6-v2')
            _model_cache = _cached_load()
        except Exception:
            # Fallback for standalone scripts
            _model_cache = SentenceTransformer('all-MiniLM-L6-v2')
    return _model_cache

def calculate_semantic_similarity(jd_text: str, resume_text: str) -> float:
    """Calculate the cosine similarity between the Job Description and the Resume text."""
    if not jd_text.strip() or not resume_text.strip():
        return 0.0
        
    model = get_embedding_model()
    
    # Generate embeddings
    embeddings = model.encode([jd_text, resume_text])
    
    # Calculate cosine similarity
    sim = cosine_similarity([embeddings[0]], [embeddings[1]])
    
    # Map from [-1, 1] to [0, 100]
    score = float(sim[0][0]) * 100.0
    return max(0.0, min(100.0, score))

def calculate_skill_match(jd_skills: list, candidate_skills: list) -> dict:
    """Compare candidate skills with required JD skills and calculate match percentage, missing, and extra skills."""
    if not jd_skills:
        return {
            'score': 100.0,
            'matched': [],
            'missing': [],
            'extra': candidate_skills
        }
        
    # Standardize to lowercase for comparison
    jd_set = set(s.lower() for s in jd_skills)
    cand_set = set(s.lower() for s in candidate_skills)
    
    matched_set = jd_set.intersection(cand_set)
    missing_set = jd_set - cand_set
    extra_set = cand_set - jd_set
    
    # Map back to original casing for readability
    orig_jd_map = {s.lower(): s for s in jd_skills}
    orig_cand_map = {s.lower(): s for s in candidate_skills}
    
    matched = [orig_jd_map[s] for s in matched_set]
    missing = [orig_jd_map[s] for s in missing_set]
    extra = [orig_cand_map[s] for s in extra_set]
    
    score = (len(matched_set) / len(jd_set)) * 100.0
    
    return {
        'score': round(score, 2),
        'matched': sorted(matched),
        'missing': sorted(missing),
        'extra': sorted(extra)
    }

def calculate_experience_match(jd_years: float, candidate_years: float) -> float:
    """Assess candidate's experience against JD requirements, returns a score 0-100."""
    if jd_years <= 0:
        return 100.0
    if candidate_years >= jd_years:
        return 100.0
    # Proportional score if candidate has less experience
    score = (candidate_years / jd_years) * 100.0
    return round(max(0.0, min(100.0, score)), 2)

def calculate_education_match(jd_level: int, candidate_level: int) -> float:
    """Assess candidate's education level against JD requirements, returns a score 0-100."""
    if jd_level <= 0:
        return 100.0
    if candidate_level >= jd_level:
        return 100.0
    # Proportional score based on education level hierarchy
    score = (candidate_level / jd_level) * 100.0
    return round(max(0.0, min(100.0, score)), 2)
