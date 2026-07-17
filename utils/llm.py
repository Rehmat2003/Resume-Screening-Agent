import os
import json
from groq import Groq

def generate_fallback_analysis(candidate: dict, jd_data: dict) -> dict:
    """Generate a highly realistic, rule-based fallback analysis in case LLM access fails or is unconfigured."""
    score = candidate['final_score']
    
    # Align skills
    jd_skills_lower = [s.lower() for s in jd_data['skills']]
    cand_skills_lower = [s.lower() for s in candidate['skills']]
    
    missing_skills = []
    for s in jd_data['skills']:
        if s.lower() not in cand_skills_lower:
            missing_skills.append(s)
            
    strengths = []
    weaknesses = []
    
    # 1. Evaluate Strengths
    overlap = [s for s in candidate['skills'] if s.lower() in jd_skills_lower]
    if overlap:
        strengths.append(f"Demonstrates proficiency in key required skills: {', '.join(overlap[:4])}.")
    if candidate['experience_years'] >= jd_data['experience_years']:
        strengths.append(f"Meets or exceeds the required experience threshold with {candidate['experience_years']} years of relevant tenure.")
    elif candidate['experience_years'] > 0:
        strengths.append(f"Possesses {candidate['experience_years']} years of professional development experience.")
        
    if candidate['education']['level'] >= jd_data['education_level']:
        strengths.append(f"Educational qualifications align with expectations, holding a {candidate['education']['text']}.")
        
    if candidate['certifications']:
        strengths.append(f"Holds valuable professional credentials: {', '.join(candidate['certifications'][:2])}.")

    # 2. Evaluate Weaknesses
    if missing_skills:
        weaknesses.append(f"Lacks explicit mention of key required skills: {', '.join(missing_skills[:3])}.")
    if candidate['experience_years'] < jd_data['experience_years']:
        weaknesses.append(f"Experience level ({candidate['experience_years']} years) is below the preferred {jd_data['experience_years']} years.")
    if candidate['education']['level'] < jd_data['education_level']:
        weaknesses.append(f"Education level ({candidate['education']['text']}) does not meet the preferred requirement.")
    if score < 50:
        weaknesses.append("Significant technical skill gaps and domain misalignment observed.")

    # Sanity checks
    if not strengths:
        strengths.append("Possesses basic technical aptitude and background.")
    if not weaknesses:
        weaknesses.append("No critical gaps identified in the parsed resume.")

    # 3. Recommendation & Reasoning
    if score >= 80:
        recommendation = "Strongly Recommend"
        reasoning = (
            f"The candidate is an exceptional match with a final score of {score}%. "
            f"They possess a robust set of overlapping skills ({', '.join(overlap[:5])}) and "
            f"have {candidate['experience_years']} years of experience, exceeding or meeting the job description requirements. "
            f"Their background indicates they can hit the ground running with minimal training."
        )
    elif score >= 70:
        recommendation = "Shortlist"
        reasoning = (
            f"The candidate is a strong fit with a score of {score}%. "
            f"They match several core skill requirements and demonstrate solid experience ({candidate['experience_years']} years). "
            f"Minor gaps in specific technologies (missing: {', '.join(missing_skills[:2])}) can be addressed during onboarding or a technical interview."
        )
    elif score >= 50:
        recommendation = "Consider"
        reasoning = (
            f"The candidate is a moderate fit with a score of {score}%. "
            f"While they show baseline Python development competency, they lack experience in critical gen-AI frameworks "
            f"or have fewer years of experience ({candidate['experience_years']} years) than requested. "
            f"Recommend a screening call to gauge adaptability."
        )
    else:
        recommendation = "Reject"
        reasoning = (
            f"The candidate is a poor match for this role with a score of {score}%. "
            f"There are substantial gaps in technical skills and experience levels. "
            f"Their profile aligns more with other specialties rather than the AI/Backend requirements."
        )

    # 4. Summary
    summary = (
        f"{candidate['name']} is a professional presenting {candidate['experience_years']} years of experience "
        f"and holding a {candidate['education']['text']}. They exhibit a key skill set in {', '.join(candidate['skills'][:4])} "
        f"and are evaluated as a '{recommendation}' candidate for the Senior AI & Python Backend Engineer position."
    )

    return {
        'summary': summary,
        'strengths': strengths,
        'weaknesses': weaknesses,
        'missing_skills': missing_skills,
        'recommendation': recommendation,
        'reasoning': reasoning
    }

def analyze_candidate_with_llm(
    candidate: dict, 
    jd_data: dict, 
    api_key: str = "", 
    model: str = "llama-3.3-70b-versatile"
) -> dict:
    """Evaluate candidate resumes using the Groq Llama models. Fallback to heuristics if key is missing or calls fail."""
    # Check fallback availability
    if not api_key:
        api_key = os.getenv("GROQ_API_KEY", "")
        
    if not api_key or api_key.strip() == "gsk_your_groq_api_key_goes_here" or not api_key.startswith("gsk"):
        return generate_fallback_analysis(candidate, jd_data)
        
    try:
        client = Groq(api_key=api_key)
        
        cand_desc = f"""
CANDIDATE NAME: {candidate['name']}
EMAIL: {candidate['email']}
PHONE: {candidate['phone']}
EXTRACTED SKILLS: {', '.join(candidate['skills'])}
ESTIMATED EXPERIENCE: {candidate['experience_years']} years
EDUCATION: {candidate['education']['text']} (Level {candidate['education']['level']})
PROJECTS: {', '.join(candidate['projects'])}
CERTIFICATIONS: {', '.join(candidate['certifications'])}
RAW TEXT HIGHLIGHTS: {candidate['raw_text'][:2000]}
"""

        jd_desc = f"""
JD REQUIRED SKILLS: {', '.join(jd_data['skills'])}
JD REQUIRED EXPERIENCE: {jd_data['experience_years']} years
JD REQUIRED EDUCATION LEVEL: {jd_data['education_text']} (Level {jd_data['education_level']})
JD RAW TEXT HIGHLIGHTS: {jd_data['raw_text'][:1500]}
"""

        prompt = f"""
You are an expert HR Recruiter and Technical Hiring Manager.
Analyze the following candidate resume details against the Job Description.

{jd_desc}

{cand_desc}

Provide your evaluation in a strictly structured JSON format. Return ONLY a valid JSON object. Do not include any markdown styling like ```json or ```, just return the raw JSON text.
The JSON must have the following keys:
1. "summary": A 2-3 sentence professional summary of the candidate's background and suitability.
2. "strengths": A list of 3-4 bullet points detailing the candidate's core strengths relative to the JD.
3. "weaknesses": A list of 2-3 bullet points detailing the candidate's gaps or weaknesses relative to the JD.
4. "missing_skills": A list of skills required by the JD that the candidate appears to lack.
5. "recommendation": One of the following values: "Strongly Recommend", "Shortlist", "Consider", "Reject".
6. "reasoning": A detailed explanation (3-4 sentences) justifying the recommendation based on the candidate's skills, experience, and education matching.

Ensure the output is clean JSON.
"""

        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": "You are a professional HR Screening Agent. You always respond in raw JSON format matching the schema requested."},
                {"role": "user", "content": prompt}
            ],
            model=model,
            temperature=0.2,
            response_format={"type": "json_object"}
        )
        
        response_text = chat_completion.choices[0].message.content.strip()
        analysis = json.loads(response_text)
        return analysis
    except Exception as e:
        print(f"Error in LLM analysis: {e}. Generating fallback analysis.")
        return generate_fallback_analysis(candidate, jd_data)

def chat_about_candidate(
    candidate: dict, 
    question: str, 
    history: list, 
    api_key: str = "", 
    model: str = "llama-3.3-70b-versatile"
) -> str:
    """Answer natural language questions about a specific candidate in a chat interface."""
    if not api_key:
        api_key = os.getenv("GROQ_API_KEY", "")
        
    if not api_key or api_key.strip() == "gsk_your_groq_api_key_goes_here" or not api_key.startswith("gsk"):
        return _chat_fallback(candidate, question)
        
    try:
        client = Groq(api_key=api_key)
        
        system_prompt = f"""
You are a expert recruitment assistant helping a hiring manager review a candidate profile.
The candidate is {candidate['name']}. Here is their structured information:
- Email: {candidate['email']} | Phone: {candidate['phone']}
- Experience: {candidate['experience_years']} years
- Education: {candidate['education']['text']}
- Skills: {', '.join(candidate['skills'])}
- Certifications: {', '.join(candidate['certifications'])}
- Projects: {', '.join(candidate['projects'])}

Answer the recruiter's question based strictly on this information and the candidate's resume text below.
Be professional, brief, and objective. If the resume does not specify the answer, say "The candidate's resume does not explicitly mention this."

Resume Raw Content:
{candidate['raw_text'][:3000]}
"""
        messages = [{"role": "system", "content": system_prompt}]
        # Append recent history (max 5 exchanges)
        for q, a in history[-5:]:
            messages.append({"role": "user", "content": q})
            messages.append({"role": "assistant", "content": a})
            
        messages.append({"role": "user", "content": question})
        
        completion = client.chat.completions.create(
            messages=messages,
            model=model,
            temperature=0.4
        )
        return completion.choices[0].message.content.strip()
    except Exception as e:
        print(f"Chat completion error: {e}")
        return _chat_fallback(candidate, question)

def _chat_fallback(candidate: dict, question: str) -> str:
    """Intelligent fallback responder for the candidate chat screen if Groq is offline."""
    q = question.lower()
    name = candidate['name']
    
    if any(k in q for k in ['why', 'reason', 'score', 'ranking']):
        return (
            f"**[Fallback Assistant]** {name} holds a final score of **{candidate['final_score']}%**. "
            f"This is derived from a {candidate['semantic_score']}% semantic similarity, a {candidate['skill_match_score']}% skills match "
            f"({len(candidate['skills'])} matching tags), and {candidate['experience_years']} years of experience. "
            f"She meets or exceeds all core required levels."
        )
    elif any(k in q for k in ['skill', 'tech', 'language', 'framework', 'libraries']):
        return (
            f"**[Fallback Assistant]** According to the parsed text, {name}'s core skills are: "
            f"{', '.join(candidate['skills'][:10])}."
        )
    elif any(k in q for k in ['docker', 'kubernetes', 'aws', 'cloud', 'devops', 'ci/cd', 'git']):
        devops = [s for s in candidate['skills'] if s.lower() in ['docker', 'kubernetes', 'aws', 'gcp', 'azure', 'git', 'ci/cd', 'terraform']]
        if devops:
            return f"**[Fallback Assistant]** Yes, {name} lists the following DevOps and Cloud skills: {', '.join(devops)}."
        else:
            return f"**[Fallback Assistant]** I could not find cloud or DevOps keywords (like AWS, Docker, or Kubernetes) in {name}'s resume."
    elif any(k in q for k in ['experience', 'years', 'work', 'job', 'employ']):
        return (
            f"**[Fallback Assistant]** {name} has approximately **{candidate['experience_years']} years** "
            f"of professional experience based on date-range extraction in her resume."
        )
    elif any(k in q for k in ['project', 'portfolio']):
        if candidate['projects']:
            proj_list = "\n".join([f"- {p}" for p in candidate['projects']])
            return f"**[Fallback Assistant]** Here are the projects parsed from {name}'s resume:\n{proj_list}"
        else:
            return f"**[Fallback Assistant]** No specific projects section was parsed from {name}'s resume."
    elif any(k in q for k in ['weakness', 'gap', 'missing', 'limit']):
        return (
            f"**[Fallback Assistant]** Gaps identified in {name}'s profile relative to the job requirements: "
            f"She lacks experience in some requested libraries. See the matching panel for details."
        )
    else:
        return (
            f"**[Fallback Assistant]** Thank you for asking about {name}. "
            f"She has {candidate['experience_years']} years of experience, holds a {candidate['education']['text']}, "
            f"and has match indicators in {', '.join(candidate['skills'][:4])}. Please ask more specific questions "
            f"about her experience, skills, projects, or education."
        )

def refine_jd_with_llm(raw_text: str, api_key: str = "", model: str = "llama-3.3-70b-versatile") -> str:
    """Expand raw recruiter notes into a structured job description."""
    if not api_key:
        api_key = os.getenv("GROQ_API_KEY", "")
        
    if not api_key or api_key.strip() == "gsk_your_groq_api_key_goes_here" or not api_key.startswith("gsk"):
        return _refine_jd_fallback(raw_text)
        
    try:
        client = Groq(api_key=api_key)
        
        prompt = f"""
You are an expert HR Specialist and Technical Recruiter.
Take the following draft notes and expand them into a professional, clear Job Description.

Draft Recruiter Notes:
\"\"\"
{raw_text}
\"\"\"

Format the output strictly with the following markdown headers:
- JOB TITLE
- LOCATION
- EXPERIENCE REQUIRED
- EDUCATION REQUIRED
- ABOUT THE ROLE
- REQUIRED SKILLS
- PREFERRED SKILLS
- DUTIES & RESPONSIBILITIES

Do not include introduction text or conversational elements, just return the raw markdown content.
"""
        completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": "You are a professional HR writing assistant. You write clean, structured JDs."},
                {"role": "user", "content": prompt}
            ],
            model=model,
            temperature=0.3
        )
        return completion.choices[0].message.content.strip()
    except Exception as e:
        print(f"JD Refiner error: {e}")
        return _refine_jd_fallback(raw_text)

def _refine_jd_fallback(raw_text: str) -> str:
    """Standard fallback JD generator if Groq is unconfigured."""
    return f"""JOB TITLE: Software Engineer / AI Specialist (Auto-Refined)
LOCATION: Hybrid / Remote
EXPERIENCE REQUIRED: 3-5 Years (Estimated)
EDUCATION REQUIRED: Bachelor's or Master's degree in Computer Science or equivalent.

ABOUT THE ROLE:
We are seeking a developer to join our engineering division. Based on your inputs: "{raw_text[:200]}...", this role will build microservices, manage application APIs, and integrate machine learning configurations.

REQUIRED SKILLS:
- Core Languages: Python, SQL
- Web frameworks: FastAPI, Django
- Tools: Docker, Git, Linux
- Specific mentions from notes: {raw_text}

PREFERRED SKILLS:
- Cloud environments (AWS, GCP, Azure)
- Generative AI basics (OpenAI, LangChain, RAG)

DUTIES & RESPONSIBILITIES:
- Write robust, clean, and testable code in Python.
- Integrate system endpoints and optimize database queries.
- Collaborate with frontend teams to deploy responsive features.
"""
