import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

def create_score_bar_chart(ranked_candidates: list) -> go.Figure:
    """Create a sleek horizontal bar chart of candidate scores."""
    if not ranked_candidates:
        return go.Figure()
        
    df = pd.DataFrame([{
        'Name': cand['name'],
        'Score': cand['final_score'],
        'Similarity': cand['semantic_score'],
        'Skills': cand['skill_match_score'],
        'Experience': cand['experience_score'],
        'Education': cand['education_score']
    } for cand in ranked_candidates])
    
    # Sort ascending for horizontal display (highest score at the top)
    df = df.sort_values(by='Score', ascending=True)
    
    fig = px.bar(
        df,
        x='Score',
        y='Name',
        orientation='h',
        title='Candidate Final Scores & Rankings',
        text='Score',
        color='Score',
        color_continuous_scale='Tealgrn', # Premium Teal gradient
        labels={'Score': 'Final Score (%)', 'Name': 'Candidate'}
    )
    
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Outfit, Inter, sans-serif", size=11, color="#E5E7EB"),
        title_font=dict(size=16, color="#0D9488", family="Outfit, sans-serif"),
        xaxis=dict(showgrid=True, gridcolor="#374151", range=[0, 105]),
        yaxis=dict(showgrid=False),
        coloraxis_showscale=False,
        height=450,
        margin=dict(l=20, r=20, t=55, b=20)
    )
    
    fig.update_traces(
        textposition='outside',
        texttemplate='%{text:.1f}%',
        marker=dict(line=dict(width=1, color='#111827')),
        hovertemplate="<b>%{y}</b><br>Final Score: %{x:.1f}%<extra></extra>"
    )
    
    return fig

def create_match_pie_chart(ranked_candidates: list) -> go.Figure:
    """Create a donut chart showing candidate breakdown across standard match levels."""
    if not ranked_candidates:
        return go.Figure()
        
    levels = {
        'Excellent Match (≥80%)': 0,
        'Good Match (70-79%)': 0,
        'Average Match (50-69%)': 0,
        'Poor Match (<50%)': 0
    }
    
    for cand in ranked_candidates:
        score = cand['final_score']
        if score >= 80:
            levels['Excellent Match (≥80%)'] += 1
        elif score >= 70:
            levels['Good Match (70-79%)'] += 1
        elif score >= 50:
            levels['Average Match (50-69%)'] += 1
        else:
            levels['Poor Match (<50%)'] += 1
            
    df = pd.DataFrame([{'Level': k, 'Count': v} for k, v in levels.items() if v > 0])
    
    # Premium tailored HSL colors
    colors = {
        'Excellent Match (≥80%)': '#0D9488', # Deep Teal
        'Good Match (70-79%)': '#3B82F6',      # Sleek Blue
        'Average Match (50-69%)': '#F59E0B',    # Warm Amber
        'Poor Match (<50%)': '#EF4444'          # Soft Red
    }
    
    fig = px.pie(
        df,
        values='Count',
        names='Level',
        title='Candidate Match Quality Distribution',
        color='Level',
        color_discrete_map=colors,
        hole=0.45
    )
    
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Outfit, Inter, sans-serif", size=11, color="#E5E7EB"),
        title_font=dict(size=16, color="#0D9488", family="Outfit, sans-serif"),
        legend=dict(orientation="h", yanchor="bottom", y=-0.25, xanchor="center", x=0.5),
        height=400,
        margin=dict(l=20, r=20, t=55, b=20)
    )
    
    fig.update_traces(
        textposition='inside',
        textinfo='percent+value',
        marker=dict(line=dict(width=2, color='#111827')),
        hovertemplate="<b>%{label}</b><br>Count: %{value} (%{percent})<extra></extra>"
    )
    
    return fig

def create_score_histogram(ranked_candidates: list) -> go.Figure:
    """Create a histogram displaying the distribution of final candidate scores."""
    if not ranked_candidates:
        return go.Figure()
        
    scores = [cand['final_score'] for cand in ranked_candidates]
    df = pd.DataFrame({'Score': scores})
    
    fig = px.histogram(
        df,
        x='Score',
        nbins=10,
        title='Distribution of Final Scores',
        color_discrete_sequence=['#8B5CF6'], # Violet
        labels={'Score': 'Final Score (%)'}
    )
    
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Outfit, Inter, sans-serif", size=11, color="#E5E7EB"),
        title_font=dict(size=16, color="#0D9488", family="Outfit, sans-serif"),
        xaxis=dict(showgrid=True, gridcolor="#374151", range=[0, 100]),
        yaxis=dict(showgrid=True, gridcolor="#374151"),
        height=350,
        margin=dict(l=20, r=20, t=55, b=20)
    )
    
    fig.update_traces(
        marker=dict(line=dict(width=1, color='#111827')),
        opacity=0.85,
        hovertemplate="Score range: %{x}<br>Count: %{y}<extra></extra>"
    )
    
    return fig

def create_radar_chart(candidate: dict, jd_data: dict) -> go.Figure:
    """Generate a premium radar/spider chart comparing candidate skill competencies against JD specifications."""
    categories = {
        'AI / Machine Learning': [
            'pytorch', 'tensorflow', 'scikit-learn', 'openai', 'groq', 'langchain', 'llamaindex', 'rag',
            'sentence-transformers', 'nlp', 'deep learning', 'machine learning', 'computer vision', 
            'vector database', 'semantic search', 'fine-tuning', 'prompt engineering', 'embeddings'
        ],
        'Programming Languages': [
            'python', 'sql', 'go', 'scala', 'java', 'r', 'c++', 'c#', 'c', 'html', 'css', 'javascript', 
            'typescript', 'rust', 'php'
        ],
        'Backend & Web': [
            'fastapi', 'django', 'flask', 'react', 'vue.js', 'angular', 'spring boot', 'celery', 'redis', 
            'tailwindcss', 'bootstrap'
        ],
        'Cloud & DevOps': [
            'docker', 'git', 'aws', 'kubernetes', 'ci/cd', 'terraform', 'linux', 'gcp', 'google cloud', 
            'azure', 'jenkins'
        ],
        'Data & Databases': [
            'postgresql', 'sqlite', 'mysql', 'mongodb', 'snowflake', 'redshift', 'spark', 'apache spark', 
            'kafka', 'apache kafka', 'airflow', 'apache airflow', 'chromadb', 'pinecone', 'pgvector', 
            'weaviate', 'milvus'
        ]
    }
    
    cand_skills_lower = set(s.lower() for s in candidate['skills'])
    jd_skills_lower = set(s.lower() for s in jd_data['skills'])
    
    radar_labels = []
    cand_scores = []
    jd_scores = []
    
    for category_name, skills in categories.items():
        # Intersection of category skills and JD required skills
        jd_req_in_cat = [s for s in skills if s in jd_skills_lower]
        
        if len(jd_req_in_cat) > 0:
            # Candidate matching skills in this category
            cand_val = len([s for s in jd_req_in_cat if s in cand_skills_lower])
            cand_percent = (cand_val / len(jd_req_in_cat)) * 100.0
            jd_percent = 100.0
        else:
            # If JD doesn't require specific skills in category, score based on general skills candidate has
            cand_in_cat = len([s for s in skills if s in cand_skills_lower])
            # Max score of 100% reached with 4 skills
            cand_percent = min(100.0, (cand_in_cat / 4.0) * 100.0)
            jd_percent = 0.0
            
        radar_labels.append(category_name)
        cand_scores.append(cand_percent)
        jd_scores.append(jd_percent)
        
    fig = go.Figure()
    
    # JD target area
    fig.add_trace(go.Scatterpolar(
        r=jd_scores + [jd_scores[0]],
        theta=radar_labels + [radar_labels[0]],
        fill='toself',
        name='Job Description Target',
        line_color='#3B82F6',
        fillcolor='rgba(59, 130, 246, 0.15)'
    ))
    
    # Candidate competence area
    fig.add_trace(go.Scatterpolar(
        r=cand_scores + [cand_scores[0]],
        theta=radar_labels + [radar_labels[0]],
        fill='toself',
        name=candidate['name'],
        line_color='#0D9488',
        fillcolor='rgba(13, 148, 136, 0.25)'
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                gridcolor="#374151",
                tickfont=dict(color="#9CA3AF", size=8)
            ),
            angularaxis=dict(
                gridcolor="#374151",
                tickfont=dict(color="#E5E7EB", size=10)
            ),
            bgcolor="rgba(0,0,0,0)"
        ),
        showlegend=True,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Outfit, Inter, sans-serif", size=11, color="#E5E7EB"),
        title_font=dict(size=14, color="#0D9488", family="Outfit"),
        legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5),
        height=380,
        margin=dict(l=35, r=35, t=50, b=40)
    )
    
    return fig
