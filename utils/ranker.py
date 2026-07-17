import os
import json
import pandas as pd
from utils.scorer import (
    calculate_semantic_similarity,
    calculate_skill_match,
    calculate_experience_match,
    calculate_education_match
)

def rank_candidates(candidates: list, jd_data: dict) -> list:
    """Calculate sub-scores and final weighted scores for all candidates and sort them."""
    ranked = []
    
    for cand in candidates:
        # 1. Semantic similarity score (60%)
        semantic_score = calculate_semantic_similarity(jd_data['raw_text'], cand['raw_text'])
        
        # 2. Skill match score (20%)
        skill_res = calculate_skill_match(jd_data['skills'], cand['skills'])
        skill_score = skill_res['score']
        
        # 3. Experience match score (10%)
        experience_score = calculate_experience_match(
            jd_data['experience_years'], 
            cand['experience_years']
        )
        
        # 4. Education match score (10%)
        education_score = calculate_education_match(
            jd_data['education_level'], 
            cand['education']['level']
        )
        
        # Final weighted score
        final_score = (
            0.60 * semantic_score +
            0.20 * skill_score +
            0.10 * experience_score +
            0.10 * education_score
        )
        
        # Clone candidate structure and append calculated scores
        cand_ranked = cand.copy()
        cand_ranked.update({
            'final_score': round(final_score, 2),
            'semantic_score': round(semantic_score, 2),
            'skill_match_score': round(skill_score, 2),
            'skill_match_info': skill_res,
            'experience_score': round(experience_score, 2),
            'education_score': round(education_score, 2)
        })
        ranked.append(cand_ranked)
        
    # Sort candidates by final score descending
    ranked.sort(key=lambda x: x['final_score'], reverse=True)
    
    # Assign ranks sequentially
    for i, cand_data in enumerate(ranked, 1):
        cand_data['rank'] = i
        
    return ranked

def export_results(ranked_candidates: list, output_dir: str = "output") -> tuple:
    """Export ranked candidate list as CSV and JSON file formats."""
    os.makedirs(output_dir, exist_ok=True)
    
    # CSV Exporter Format
    csv_rows = []
    for cand in ranked_candidates:
        llm_analysis = cand.get('llm_analysis', {})
        csv_rows.append({
            'Rank': cand.get('rank', 0),
            'Name': cand['name'],
            'Score': cand['final_score'],
            'Similarity': cand['semantic_score'],
            'Skill Match': cand['skill_match_score'],
            'Experience Score': cand['experience_score'],
            'Education Score': cand['education_score'],
            'Recommendation': llm_analysis.get('recommendation', 'N/A'),
            'Reasoning': llm_analysis.get('reasoning', 'N/A')
        })
        
    df = pd.DataFrame(csv_rows)
    csv_path = os.path.join(output_dir, 'ranked_candidates.csv')
    df.to_csv(csv_path, index=False)
    
    # JSON Exporter Format (Complete details)
    json_path = os.path.join(output_dir, 'ranked_candidates.json')
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(ranked_candidates, f, indent=4, ensure_ascii=False)
        
    return csv_path, json_path
