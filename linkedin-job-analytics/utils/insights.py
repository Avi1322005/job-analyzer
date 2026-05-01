import pandas as pd
from typing import List
from .skill_extractor import get_top_skills

def generate_insights(df: pd.DataFrame, user_match_percentage: int = None) -> List[str]:
    """
    Generates simple text insights based on the job data.
    """
    insights = []
    
    if df.empty:
        return ["No data available to generate insights."]
        
    # Top skill insight
    top_skills = get_top_skills(df)
    if top_skills:
        most_demanded = top_skills[0][0]
        insights.append(f"**{most_demanded}** is the most demanded skill in the current job market.")
        
    # Top location insight
    if 'location' in df.columns:
        top_location = df['location'].value_counts().index[0]
        count = df['location'].value_counts().iloc[0]
        location_formatted = top_location.title() if top_location != 'unknown' else "Unknown locations"
        insights.append(f"**{location_formatted}** has the highest number of jobs ({count} roles).")
        
    # Entry-level insight
    if 'experience_level' in df.columns:
        entry_level = df[df['experience_level'].str.lower().isin(['entry level', 'junior', 'fresher', 'entry-level'])]
        if not entry_level.empty:
            entry_skills = get_top_skills(entry_level)
            if entry_skills:
                entry_top = [s[0] for s in entry_skills[:2]]
                insights.append(f"Entry-level roles mostly require **{' and '.join(entry_top)}**.")
                
    # User profile insight
    if user_match_percentage is not None:
        insights.append(f"Your profile matches **{user_match_percentage}%** of current market demand.")
        
    return insights
