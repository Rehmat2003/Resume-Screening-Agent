import os
import shutil
import streamlit as st
import pandas as pd
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Set up page configurations
st.set_page_config(
    page_title="AI Resume Screening Agent",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

from utils.helpers import ensure_directories, generate_sample_data
from utils.parser import parse_resume, parse_jd
from utils.ranker import rank_candidates, export_results
from utils.llm import analyze_candidate_with_llm, chat_about_candidate, refine_jd_with_llm
from utils.visualization import (
    create_score_bar_chart,
    create_match_pie_chart,
    create_score_histogram,
    create_radar_chart
)

# Custom Premium Styling
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&family=Inter:wght@300;400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}
h1, h2, h3, h4, h5, h6 {
    font-family: 'Outfit', sans-serif;
    font-weight: 600;
}
.main-title {
    font-size: 2.8rem;
    font-weight: 700;
    background: linear-gradient(90deg, #0D9488 0%, #3B82F6 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0.2rem;
}
.subtitle {
    font-size: 1.1rem;
    color: #9CA3AF;
    margin-bottom: 2rem;
}
.metric-card {
    background-color: #1F2937;
    border: 1px solid #374151;
    padding: 1.2rem;
    border-radius: 12px;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    text-align: center;
}
.metric-val {
    font-size: 2rem;
    font-weight: 700;
    color: #10B981;
}
.metric-lbl {
    font-size: 0.85rem;
    color: #9CA3AF;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}
.badge {
    padding: 4px 10px;
    border-radius: 9999px;
    font-size: 0.75rem;
    font-weight: 600;
    display: inline-block;
}
.badge-recommend {
    background-color: #065F46;
    color: #34D399;
}
.badge-shortlist {
    background-color: #1E3A8A;
    color: #93C5FD;
}
.badge-consider {
    background-color: #78350F;
    color: #FCD34D;
}
.badge-reject {
    background-color: #7F1D1D;
    color: #FCA5A5;
}
</style>
""", unsafe_allow_html=True)

# Ensure folders exist
ensure_directories()

# Initialize Session State
if 'jd_file_path' not in st.session_state:
    st.session_state.jd_file_path = None
if 'resume_file_paths' not in st.session_state:
    st.session_state.resume_file_paths = []
if 'analysis_results' not in st.session_state:
    st.session_state.analysis_results = None
if 'jd_parsed' not in st.session_state:
    st.session_state.jd_parsed = None
if 'warnings' not in st.session_state:
    st.session_state.warnings = []

# Sidebar Navigation
with st.sidebar:
    st.markdown('<div style="font-size: 1.5rem; font-weight: 700; color: #0D9488; font-family: Outfit;">💼 ScreenAI Panel</div>', unsafe_allow_html=True)
    st.markdown("---")
    
    # LLM Settings
    st.markdown('<div style="font-weight: 600; color: #E5E7EB; margin-bottom: 0.5rem;">Groq API Configuration</div>', unsafe_allow_html=True)
    env_key = os.getenv("GROQ_API_KEY", "")
    api_key = st.text_input("Groq API Key", value=env_key, type="password", help="Providing this enables full Llama-3 model screening summaries. If omitted, ScreenAI uses rule-based fallback intelligence.")
    
    model_choice = st.selectbox(
        "Hiring Model",
        options=["llama-3.3-70b-versatile", "llama-3-8b-8192", "mixtral-8x7b-32768"],
        index=0
    )
    
    st.markdown("---")
    st.markdown('<div style="font-weight: 600; color: #E5E7EB; margin-bottom: 0.5rem;">Upload Files</div>', unsafe_allow_html=True)
    
    # Job Description Upload
    uploaded_jd = st.file_uploader("Upload Job Description", type=["pdf", "docx", "txt"], help="Select a single JD file.")
    if uploaded_jd:
        jd_dir = "jd"
        shutil.rmtree(jd_dir, ignore_errors=True)
        os.makedirs(jd_dir, exist_ok=True)
        jd_path = os.path.join(jd_dir, uploaded_jd.name)
        with open(jd_path, "wb") as f:
            f.write(uploaded_jd.getbuffer())
        st.session_state.jd_file_path = jd_path
        st.success(f"JD Loaded: {uploaded_jd.name}")
        
    # Resumes Upload
    uploaded_resumes = st.file_uploader("Upload Resumes (Min. 10)", type=["pdf", "docx", "txt"], accept_multiple_files=True, help="Select multiple candidate resumes.")
    
    if uploaded_resumes:
        resumes_dir = "resumes"
        valid_paths = []
        warnings = []
        os.makedirs(resumes_dir, exist_ok=True)
        
        seen_names = set()
        for r_file in uploaded_resumes:
            if r_file.name in seen_names:
                warnings.append(f"Duplicate resume file '{r_file.name}' skipped.")
                continue
            seen_names.add(r_file.name)
            
            r_path = os.path.join(resumes_dir, r_file.name)
            with open(r_path, "wb") as f:
                f.write(r_file.getbuffer())
            valid_paths.append(r_path)
            
        st.session_state.resume_file_paths = valid_paths
        st.session_state.warnings = warnings
        st.success(f"{len(valid_paths)} Resumes Loaded.")
        for warn in warnings:
            st.warning(warn)

    st.markdown("---")
    st.markdown('<div style="font-weight: 600; color: #E5E7EB; margin-bottom: 0.5rem;">Sample Data QuickStart</div>', unsafe_allow_html=True)
    
    if st.button("🚀 Load 10 Sample Candidates & JD", use_container_width=True, help="Instantly populate the tool with 10 realistic tech resumes and 1 AI developer job description."):
        shutil.rmtree("resumes", ignore_errors=True)
        shutil.rmtree("jd", ignore_errors=True)
        ensure_directories()
        generate_sample_data(force=True)
        st.session_state.jd_file_path = os.path.join("jd", "sample_jd.txt")
        res_dir = "resumes"
        st.session_state.resume_file_paths = [os.path.join(res_dir, f) for f in os.listdir(res_dir) if os.path.isfile(os.path.join(res_dir, f))]
        st.session_state.warnings = []
        st.success("Loaded 10 sample resumes and 1 sample JD!")
        st.rerun()

# Main Screen Dashboard
st.markdown('<div class="main-title">ScreenAI: Candidate Screening Agent</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">AI-powered resume parsing, semantic ranking, and recruitment insights</div>', unsafe_allow_html=True)

# Overview columns for Uploaded files
col_jd, col_res = st.columns(2)

with col_jd:
    st.subheader("📝 Job Description Details")
    if st.session_state.jd_file_path:
        try:
            jd_p = parse_jd(st.session_state.jd_file_path)
            st.session_state.jd_parsed = jd_p
            
            st.markdown(f"**Loaded File:** `{os.path.basename(st.session_state.jd_file_path)}`")
            c1, c2, c3 = st.columns(3)
            with c1:
                st.markdown(f"<div class='metric-card'><div class='metric-val'>{jd_p['experience_years']:.0f}+</div><div class='metric-lbl'>Req. Experience</div></div>", unsafe_allow_html=True)
            with c2:
                st.markdown(f"<div class='metric-card'><div class='metric-val'>{len(jd_p['skills'])}</div><div class='metric-lbl'>Req. Skills</div></div>", unsafe_allow_html=True)
            with c3:
                st.markdown(f"<div class='metric-card'><div class='metric-val'>{jd_p['education_text'].split()[0]}</div><div class='metric-lbl'>Education Target</div></div>", unsafe_allow_html=True)
                
            with st.expander("Show Job Description Text"):
                st.text(jd_p['raw_text'])
        except Exception as e:
            st.error(f"Error parsing JD: {e}")
    else:
        st.info("Please upload a Job Description or load sample data from the sidebar panel.")
        
    # AI JD Refiner Widget
    with st.expander("💡 AI JD Refiner (Prompt Assistant)"):
        st.markdown("Write simple notes below, and let the AI auto-generate a structured Job Description:")
        jd_notes = st.text_area("Recruiter Draft Notes", placeholder="e.g., Python backend engineer, FastAPI, AWS, Docker, Celery, 4 years experience, Masters preferred", height=80)
        if st.button("🪄 Refine JD with AI", use_container_width=True):
            if jd_notes.strip():
                with st.spinner("Expanding into structured Job Description..."):
                    refined_text = refine_jd_with_llm(jd_notes, api_key=api_key, model=model_choice)
                    jd_dir = "jd"
                    os.makedirs(jd_dir, exist_ok=True)
                    jd_path = os.path.join(jd_dir, "sample_jd.txt")
                    with open(jd_path, "w", encoding="utf-8") as f:
                        f.write(refined_text)
                    st.session_state.jd_file_path = jd_path
                    st.success("Structured Job Description loaded!")
                    st.rerun()
            else:
                st.warning("Please type in some draft notes first!")

with col_res:
    st.subheader("👥 Candidates Queue")
    if st.session_state.resume_file_paths:
        st.markdown(f"**Total Resumes in Queue:** `{len(st.session_state.resume_file_paths)}`")
        
        filenames = [os.path.basename(p) for p in st.session_state.resume_file_paths]
        df_queue = pd.DataFrame({"File Name": filenames, "Format": [os.path.splitext(f)[1].upper().replace('.', '') for f in filenames]})
        st.dataframe(df_queue, height=180, use_container_width=True)
    else:
        st.info("Please upload resume files (PDF, DOCX, TXT) or click 'Load Sample' in the sidebar.")

# Screening Execution Button
st.markdown("---")
analyze_btn = st.button("🔍 Run Screening & Ranking Engine", type="primary", use_container_width=True, disabled=not (st.session_state.jd_file_path and len(st.session_state.resume_file_paths) > 0))

if analyze_btn:
    if len(st.session_state.resume_file_paths) < 10:
        st.warning("⚠️ Challenge recommendation: Upload at least 10 resumes to see a diverse ranking distribution. Proceeding with current selection...")
        
    with st.status("Screening Candidates...", expanded=True) as status_box:
        st.write("Parsing Job Description...")
        jd_p = parse_jd(st.session_state.jd_file_path)
        
        st.write("Parsing candidate resumes...")
        candidates = []
        progress_bar = st.progress(0.0)
        
        for idx, r_path in enumerate(st.session_state.resume_file_paths):
            st.write(f"Reading: {os.path.basename(r_path)}")
            try:
                cand_p = parse_resume(r_path)
                if not cand_p['raw_text'].strip():
                    st.warning(f"File '{os.path.basename(r_path)}' is empty or could not be parsed. Scored with base values.")
                candidates.append(cand_p)
            except Exception as e:
                st.error(f"Error parsing resume {os.path.basename(r_path)}: {e}")
                candidates.append({
                    'file_name': os.path.basename(r_path),
                    'name': os.path.splitext(os.path.basename(r_path))[0].title(),
                    'email': 'N/A',
                    'phone': 'N/A',
                    'skills': [],
                    'experience_years': 0.0,
                    'education': {'level': 0, 'degree': 'None', 'text': 'Not Specified'},
                    'certifications': [],
                    'projects': [],
                    'raw_text': ""
                })
            progress_bar.progress((idx + 1) / len(st.session_state.resume_file_paths))
            
        st.write("Computing NLP Semantic Similarity & Match Scores...")
        ranked_cands = rank_candidates(candidates, jd_p)
        
        st.write("Evaluating alignment with Groq Recruiter AI...")
        if not api_key or api_key.strip() == "gsk_your_groq_api_key_goes_here":
            st.info("No active Groq API Key found. Generating rule-based candidate summaries and recommendations.")
            
        llm_progress = st.progress(0.0)
        for idx, cand in enumerate(ranked_cands):
            st.write(f"Screening candidate: {cand['name']}")
            analysis = analyze_candidate_with_llm(cand, jd_p, api_key=api_key, model=model_choice)
            cand['llm_analysis'] = analysis
            llm_progress.progress((idx + 1) / len(ranked_cands))
            
        st.write("Exporting CSV/JSON ranking outputs...")
        csv_p, json_p = export_results(ranked_cands)
        
        st.session_state.analysis_results = {
            'candidates': ranked_cands,
            'csv_path': csv_p,
            'json_path': json_p
        }
        
        status_box.update(label="Screening complete!", state="complete", expanded=False)
        st.balloons()

# Output Results Panels
if st.session_state.analysis_results:
    results = st.session_state.analysis_results
    cands = results['candidates']
    jd_p = st.session_state.jd_parsed
    
    # Create Tabs
    tab_rankings, tab_analytics, tab_explorer, tab_compare = st.tabs([
        "🏆 Leaderboard & Rankings", 
        "📊 Analytics Dashboard", 
        "👤 Candidate Profile Explorer",
        "⚔️ Side-by-Side Comparison"
    ])
    
    with tab_rankings:
        st.subheader("Candidate Rankings Leaderboard")
        
        tbl_data = []
        for c in cands:
            rec = c.get('llm_analysis', {}).get('recommendation', 'Reject')
            badge_class = "badge-recommend" if "Strongly" in rec else ("badge-shortlist" if "Shortlist" in rec else ("badge-consider" if "Consider" in rec else "badge-reject"))
            
            tbl_data.append({
                'Rank': c['rank'],
                'Name': c['name'],
                'Final Score': f"{c['final_score']:.1f}%",
                'Similarity': f"{c['semantic_score']:.1f}%",
                'Skill Match': f"{c['skill_match_score']:.1f}%",
                'Exp Score': f"{c['experience_score']:.1f}%",
                'Edu Score': f"{c['education_score']:.1f}%",
                'Recommendation': f'<span class="badge {badge_class}">{rec}</span>'
            })
            
        df_tbl = pd.DataFrame(tbl_data)
        st.write(df_tbl.to_html(escape=False, index=False), unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        c_dl1, c_dl2, _ = st.columns([1, 1, 2])
        with c_dl1:
            with open(results['csv_path'], 'rb') as f:
                st.download_button(
                    label="📥 Download CSV Output",
                    data=f,
                    file_name="ranked_candidates.csv",
                    mime="text/csv",
                    use_container_width=True
                )
        with c_dl2:
            with open(results['json_path'], 'rb') as f:
                st.download_button(
                    label="📥 Download JSON Output",
                    data=f,
                    file_name="ranked_candidates.json",
                    mime="application/json",
                    use_container_width=True
                )
                
    with tab_analytics:
        st.subheader("Insights & Data Visualizations")
        
        fig_bar = create_score_bar_chart(cands)
        fig_pie = create_match_pie_chart(cands)
        fig_hist = create_score_histogram(cands)
        
        col_g1, col_g2 = st.columns(2)
        with col_g1:
            st.plotly_chart(fig_bar, use_container_width=True)
        with col_g2:
            st.plotly_chart(fig_pie, use_container_width=True)
            
        st.markdown("---")
        st.plotly_chart(fig_hist, use_container_width=True)
        
    with tab_explorer:
        st.subheader("Candidate Profile Deep-Dive")
        
        cand_names = [c['name'] for c in cands]
        selected_name = st.selectbox("Select Candidate to Inspect", options=cand_names)
        
        cand = next(c for c in cands if c['name'] == selected_name)
        llm_a = cand.get('llm_analysis', {})
        
        c_profile, c_evaluation = st.columns([2, 3])
        
        with c_profile:
            st.markdown(f"### 📋 Candidate Profile: {cand['name']}")
            st.markdown(f"**Email:** `{cand['email']}` | **Phone:** `{cand['phone']}`")
            st.markdown(f"**Experience:** `{cand['experience_years']:.1f} years`")
            st.markdown(f"**Highest Education:** `{cand['education']['text']}`")
            
            # Scores sub-table
            st.markdown("#### Score Breakdown")
            scores_df = pd.DataFrame({
                "Metric": ["Final Score", "Semantic Similarity", "Skill Match", "Experience Match", "Education Match"],
                "Weight": ["100%", "60%", "20%", "10%", "10%"],
                "Score": [f"{cand['final_score']:.1f}%", f"{cand['semantic_score']:.1f}%", f"{cand['skill_match_score']:.1f}%", f"{cand['experience_score']:.1f}%", f"{cand['education_score']:.1f}%"]
            })
            st.table(scores_df)
            
            # Radar chart competency
            st.markdown("#### Skill Category Mapping")
            fig_radar = create_radar_chart(cand, jd_p)
            st.plotly_chart(fig_radar, use_container_width=True)
            
            # Skills list
            st.markdown("#### Extracted Technical Skills")
            skills_txt = ", ".join(cand['skills']) if cand['skills'] else "*None parsed*"
            st.markdown(f"`{skills_txt}`")
            
            # Certifications
            st.markdown("#### Certifications")
            certs_txt = ", ".join(cand['certifications']) if cand['certifications'] else "*None parsed*"
            st.markdown(f"`{certs_txt}`")
            
            # Projects
            st.markdown("#### Notable Projects")
            if cand['projects']:
                for p in cand['projects']:
                    st.markdown(f"- {p}")
            else:
                st.markdown("*None parsed*")
                
        with c_evaluation:
            st.markdown("### 🤖 Recruiter AI Evaluation")
            
            rec = llm_a.get('recommendation', 'N/A')
            badge_class = "badge-recommend" if "Strongly" in rec else ("badge-shortlist" if "Shortlist" in rec else ("badge-consider" if "Consider" in rec else "badge-reject"))
            
            st.markdown(f"""
            <div style="background-color: #1F2937; border-left: 5px solid #0D9488; padding: 1rem; border-radius: 8px; margin-bottom: 1.5rem;">
                <h4 style="margin: 0; color: #E5E7EB;">Hiring Recommendation</h4>
                <div style="margin-top: 0.5rem;"><span class="badge {badge_class}" style="font-size: 1.1rem; padding: 6px 15px;">{rec}</span></div>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("#### Summary")
            st.write(llm_a.get('summary', 'N/A'))
            
            st.markdown("#### Key Strengths")
            for s in llm_a.get('strengths', []):
                st.markdown(f"✅ {s}")
                
            st.markdown("#### Gaps & Areas of Concern")
            for w in llm_a.get('weaknesses', []):
                st.markdown(f"⚠️ {w}")
                
            # Missing skills tags
            st.markdown("#### Missing Job Description Skills")
            missing_skills = llm_a.get('missing_skills', [])
            if missing_skills:
                st.markdown(" ".join([f'<span class="badge badge-reject" style="margin-bottom: 5px; display: inline-block;">{s}</span>' for s in missing_skills]), unsafe_allow_html=True)
            else:
                st.markdown("✨ *Candidate matches all required skill keywords!*")
                
            st.markdown("#### Recruiter Reasoning")
            st.write(llm_a.get('reasoning', 'N/A'))
            
            # Interactive Recruiter Chatbot
            st.markdown("---")
            st.markdown("#### 💬 Ask Recruiter AI about this Candidate")
            
            history_key = f"chat_history_{cand['name']}"
            if history_key not in st.session_state:
                st.session_state[history_key] = []
                
            chat_container = st.container()
            with chat_container:
                for q_msg, a_msg in st.session_state[history_key]:
                    st.markdown(f"**Recruiter:** *{q_msg}*")
                    st.markdown(f"🤖 **Assistant:** {a_msg}")
                    st.markdown("---")
                    
            with st.form(key=f"chat_form_{cand['name']}", clear_on_submit=True):
                q_input = st.text_input("Type question about candidate:", placeholder=f"e.g. Does {cand['name']} have experience with PyTorch?")
                submit_chat = st.form_submit_button("Send Query")
                
            if submit_chat and q_input:
                with st.spinner("Analyzing candidate profile..."):
                    ans = chat_about_candidate(cand, q_input, st.session_state[history_key], api_key=api_key, model=model_choice)
                    st.session_state[history_key].append((q_input, ans))
                st.rerun()

    with tab_compare:
        st.subheader("⚔️ Candidate Side-by-Side Comparison")
        
        cand_names = [c['name'] for c in cands]
        selected_cands = st.multiselect(
            "Select candidates to compare (Max 3)", 
            options=cand_names, 
            default=cand_names[:2],
            max_selections=3
        )
        
        if selected_cands:
            cols = st.columns(len(selected_cands))
            for idx, c_name in enumerate(selected_cands):
                with cols[idx]:
                    c = next(cand for cand in cands if cand['name'] == c_name)
                    c_llm = c.get('llm_analysis', {})
                    rec = c_llm.get('recommendation', 'Reject')
                    badge_class = "badge-recommend" if "Strongly" in rec else ("badge-shortlist" if "Shortlist" in rec else ("badge-consider" if "Consider" in rec else "badge-reject"))
                    
                    st.markdown(f"""
                    <div style="background-color: #1F2937; border: 1px solid #374151; padding: 1.2rem; border-radius: 12px; min-height: 500px;">
                        <h3 style="margin:0; text-align:center; color:#10B981;">#{c['rank']} - {c['name']}</h3>
                        <hr style="margin: 8px 0; border-color: #374151;">
                        <div style="text-align:center; margin-bottom:12px;">
                            <span class="badge {badge_class}" style="font-size:0.95rem;">{rec}</span>
                        </div>
                        <p style="margin:4px 0;"><b>Final Match:</b> <span style="font-size:1.15rem; font-weight:700; color:#0D9488;">{c['final_score']:.1f}%</span></p>
                        <p style="margin:4px 0;"><b>Semantic Similarity:</b> {c['semantic_score']:.1f}%</p>
                        <p style="margin:4px 0;"><b>Skill Match %:</b> {c['skill_match_score']:.1f}%</p>
                        <p style="margin:4px 0;"><b>Experience:</b> {c['experience_years']:.1f} years (Score: {c['experience_score']:.1f}%)</p>
                        <p style="margin:4px 0;"><b>Education:</b> {c['education']['text']} (Score: {c['education_score']:.1f}%)</p>
                        <hr style="margin: 8px 0; border-color: #374151;">
                        <p><b>Summary:</b><br><span style="font-size:0.9rem; color:#D1D5DB;">{c_llm.get('summary', 'N/A')}</span></p>
                        <p><b>Top Skills:</b><br><span style="font-size:0.85rem; color:#9CA3AF;">{", ".join(c['skills'][:6])}</span></p>
                    </div>
                    """, unsafe_allow_html=True)
        else:
            st.info("Select candidates in the multiselect box above to see side-by-side metrics.")
