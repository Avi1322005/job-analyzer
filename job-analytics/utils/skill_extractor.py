import re
from collections import Counter
from typing import List, Dict, Any

# Predefined skill list as requested
SKILL_LIST = [
    "Python", "SQL", "Excel", "Power BI", "Tableau", "Java", "C++", 
    "JavaScript", "React", "Node.js", "MongoDB", "PostgreSQL", 
    "Machine Learning", "Deep Learning", "Data Analysis", 
    "Data Visualization", "Statistics", "Communication", "AWS", 
    "Docker", "Git", "REST API"
]

def extract_skills(text: str) -> List[str]:
    """
    Extracts skills from a given text based on the predefined SKILL_LIST.
    """
    if not isinstance(text, str):
        return []
        
    extracted = []
    text_lower = text.lower()
    
    for skill in SKILL_LIST:
        # Escape skill name for regex since it may contain ++ or .
        pattern = r'\b' + re.escape(skill.lower()) + r'\b'
        
        # Special case for C++ to handle word boundaries properly
        if skill.lower() == 'c++':
            pattern = r'c\+\+'
            
        if re.search(pattern, text_lower):
            extracted.append(skill)
            
    return extracted

def get_top_skills(df, text_column='job_description', top_n=10) -> List[tuple]:
    """
    Analyzes a dataframe column and returns the most frequent skills.
    """
    if df.empty or text_column not in df.columns:
        return []
        
    all_skills = []
    for text in df[text_column].dropna():
        all_skills.extend(extract_skills(text))
        
    return Counter(all_skills).most_common(top_n)

def analyze_skill_gap(user_skills_str: str, top_demanded_skills: List[tuple]) -> Dict[str, Any]:
    """
    Compares user skills with top demanded skills.
    Returns match percentage, missing skills, and recommendations.
    """
    if not user_skills_str.strip():
        return {
            "match_percentage": 0,
            "missing_skills": [skill for skill, count in top_demanded_skills],
            "recommendation": "Start by learning the most demanded skills like " + 
                              ", ".join([s[0] for s in top_demanded_skills[:3]]) + "."
        }

    # Clean and parse user skills
    user_skills = [s.strip().lower() for s in user_skills_str.split(',')]
    
    demanded_skill_names = [skill for skill, count in top_demanded_skills]
    demanded_skills_lower = [s.lower() for s in demanded_skill_names]
    
    # Identify matching and missing skills
    matched = []
    missing = []
    
    for demanded, demanded_lower in zip(demanded_skill_names, demanded_skills_lower):
        if demanded_lower in user_skills:
            matched.append(demanded)
        else:
            missing.append(demanded)
            
    # Calculate match percentage
    total_demanded = len(demanded_skill_names)
    match_percentage = int((len(matched) / total_demanded) * 100) if total_demanded > 0 else 0
    
    # Formulate career suggestion
    if match_percentage >= 80:
        suggestion = "Excellent match! You are highly competitive for these roles."
    elif match_percentage >= 50:
        suggestion = "Good match. Focus on learning some of the missing skills to boost your profile."
    else:
        suggestion = "Significant skill gap detected. Consider upskilling in the top recommended areas."
        
    return {
        "match_percentage": match_percentage,
        "missing_skills": missing,
        "recommendation": suggestion
    }
