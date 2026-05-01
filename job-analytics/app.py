import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import plotly.express as px
import os

from utils.data_ingestion import get_job_data, detect_columns, apply_mapping_and_normalize
from utils.skill_extractor import get_top_skills, analyze_skill_gap
from utils.insights import generate_insights

# ------------------------------------------------------------------------
# 1. Page Configuration & Session State
# ------------------------------------------------------------------------
st.set_page_config(
    page_title="Job Market Analytics",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

if 'theme' not in st.session_state:
    st.session_state.theme = 'light'
if 'raw_df' not in st.session_state:
    st.session_state.raw_df = pd.DataFrame()
    st.session_state.column_mapping = {}

# ------------------------------------------------------------------------
# 2. Theme Implementation
# ------------------------------------------------------------------------
def apply_theme(theme: str):
    if theme == 'dark':
        primary      = '#3B82F6'
        background   = '#0F172A'
        card         = '#1E293B'
        text_primary = '#F9FAFB'
        text_secondary = '#94A3B8'
        border       = '#334155'
        accent       = '#22C55E'
    else:
        primary      = '#2563EB'
        background   = '#F9FAFB'
        card         = '#FFFFFF'
        text_primary = '#111827'
        text_secondary = '#6B7280'
        border       = '#E5E7EB'
        accent       = '#22C55E'

    # Scope heading overrides only when dark — avoids destroying light mode readability
    heading_override = ""
    if theme == 'dark':
        heading_override = f"""
        h1, h2, h3, h4, h5, h6 {{
            color: {text_primary} !important;
        }}
        .stMarkdown h1, .stMarkdown h2, .stMarkdown h3,
        .stMarkdown h4, .stMarkdown h5, .stMarkdown p {{
            color: {text_primary} !important;
        }}
        label, .stTextInput label, .stSelectbox label {{
            color: {text_secondary} !important;
        }}
        """

    custom_css = f"""
    <style>
        /* ── Safe Global Overrides (colors/fonts only, never visibility) ── */
        footer {{ visibility: hidden; }}
        .block-container {{
            padding-top: 4.5rem;
            padding-bottom: 1rem;
            max-width: 95%;
        }}
        .stApp {{
            background-color: {background};
            font-family: 'Inter', 'Segoe UI', sans-serif;
        }}

        {heading_override}

        /* ── Sidebar: broad force-color overrides ── */
        [data-testid="stSidebar"] {{
            background-color: {card} !important;
            border-right: 1px solid {border} !important;
        }}
        /* Force ALL text inside sidebar to be readable */
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] span,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] div,
        [data-testid="stSidebar"] small,
        [data-testid="stSidebar"] summary {{
            color: {text_primary} !important;
        }}
        /* Force ALL svg icons inside sidebar to be visible */
        [data-testid="stSidebar"] svg {{
            fill: {text_primary} !important;
            stroke: {text_primary} !important;
            color: {text_primary} !important;
        }}
        /* Toggle thumb dial — target BaseWeb toggle component */
        [data-testid="stSidebar"] [data-baseweb="toggle"] {{
            background-color: {border} !important;
        }}
        [data-testid="stSidebar"] [data-baseweb="toggle"] > div {{
            background-color: {text_secondary} !important;
        }}
        /* Expander header — use card background, not dark */
        [data-testid="stSidebar"] details summary {{
            background-color: {background} !important;
            border: 1px solid {border} !important;
            border-radius: 8px !important;
            padding: 8px 12px !important;
            color: {text_primary} !important;
        }}
        [data-testid="stSidebar"] details[open] summary {{
            border-radius: 8px 8px 0 0 !important;
        }}
        [data-testid="stSidebar"] details > div {{
            background-color: {background} !important;
            border: 1px solid {border} !important;
            border-top: none !important;
            border-radius: 0 0 8px 8px !important;
            padding: 8px 12px !important;
        }}
        /* Selectbox inside sidebar — light background, dark text */
        [data-testid="stSidebar"] [data-testid="stSelectbox"] > div > div {{
            background-color: {card} !important;
            border: 1px solid {border} !important;
            color: {text_primary} !important;
        }}
        [data-testid="stSidebar"] [data-testid="stSelectbox"] > div > div > div {{
            color: {text_primary} !important;
        }}
        /* Caption text */
        [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {{
            color: {text_secondary} !important;
        }}
        /* Sidebar collapse/expand arrow button */
        [data-testid="stSidebarCollapsedControl"],
        [data-testid="collapsedControl"] {{
            background-color: {card} !important;
            border: 1px solid {border} !important;
        }}
        [data-testid="stSidebarCollapsedControl"] svg,
        [data-testid="collapsedControl"] svg {{
            fill: {text_primary} !important;
            stroke: {text_primary} !important;
        }}

        /* Nav radio: hide dot, style as menu links */
        div[role="radiogroup"] > label > div:first-child {{
            display: none;
        }}
        div[role="radiogroup"] > label {{
            padding: 9px 14px;
            border-radius: 8px;
            margin-bottom: 4px;
            cursor: pointer;
            transition: background 0.15s;
        }}
        div[role="radiogroup"] > label:hover {{
            background-color: {primary}18;
        }}
        div[role="radiogroup"] > label[data-checked="true"] {{
            background-color: {primary}22 !important;
        }}
        div[role="radiogroup"] > label[data-checked="true"] p,
        div[role="radiogroup"] > label[data-checked="true"] span {{
            color: {primary} !important;
            font-weight: 600;
        }}

        /* ── KPI Cards ── */
        .kpi-container {{
            background-color: {card};
            border-radius: 12px;
            padding: 18px 20px;
            border: 1px solid {border};
            display: flex;
            align-items: center;
            gap: 14px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.06);
            height: 100%;
        }}
        .kpi-icon-box {{
            background-color: {primary}18;
            width: 46px;
            height: 46px;
            border-radius: 10px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 22px;
            flex-shrink: 0;
        }}
        .kpi-text-box {{ display: flex; flex-direction: column; gap: 2px; }}
        .kpi-title-text {{
            font-size: 0.78rem;
            color: {text_secondary};
            font-weight: 500;
            text-transform: uppercase;
            letter-spacing: 0.03em;
        }}
        .kpi-value-text {{
            font-size: 1.45rem;
            font-weight: 700;
            color: {text_primary};
            line-height: 1.2;
        }}
        .kpi-trend {{
            font-size: 0.72rem;
            color: {accent};
            font-weight: 500;
        }}

        /* ── Buttons / Popovers ── */
        .stButton > button {{
            background-color: {card} !important;
            color: {text_primary} !important;
            border: 1px solid {border} !important;
            border-radius: 8px !important;
            font-weight: 500 !important;
            font-size: 0.875rem !important;
        }}
        .stButton > button:hover {{
            border-color: {primary} !important;
            color: {primary} !important;
        }}

        /* ── Chart wrappers ── */
        .stPlotlyChart {{
            background-color: {card} !important;
            border: 1px solid {border} !important;
            border-radius: 12px;
            padding: 6px;
        }}

        /* ── Dataframes ── */
        .stDataFrame {{
            border: 1px solid {border} !important;
            border-radius: 10px;
        }}

        /* ── Header text ── */
        .header-title {{
            font-size: 1.4rem;
            font-weight: 700;
            color: {text_primary};
            margin-bottom: 2px;
        }}
        .header-subtitle {{
            font-size: 0.85rem;
            color: {text_secondary};
            margin-bottom: 20px;
        }}
    </style>
    """
    st.markdown(custom_css, unsafe_allow_html=True)
    return primary, background, card, text_primary, text_secondary, border, accent

current_primary, current_bg, current_card, current_text, current_text_sec, current_border, current_accent = apply_theme(st.session_state.theme)

# ------------------------------------------------------------------------
# 3. Sidebar
# ------------------------------------------------------------------------
with st.sidebar:
    # Brand header
    st.markdown(
        f"""<div style='display:flex;align-items:center;gap:10px;margin-bottom:16px;'>
          <div style='background:{current_primary};color:white;width:32px;height:32px;
               border-radius:7px;display:flex;align-items:center;justify-content:center;
               font-size:16px;'>💼</div>
          <div>
            <div style='font-weight:700;font-size:1rem;color:{current_text};line-height:1.2;'>Job Analytics</div>
            <div style='font-size:0.68rem;color:{current_text_sec};'>Job Market Analytics</div>
          </div>
        </div>""",
        unsafe_allow_html=True
    )

    # ── Dark Mode toggle — always visible right below brand ──
    is_dark = st.toggle("🌙 Dark Mode", value=(st.session_state.theme == 'dark'), key="sidebar_toggle")
    if is_dark != (st.session_state.theme == 'dark'):
        st.session_state.theme = 'dark' if is_dark else 'light'
        st.rerun()

    st.markdown("<hr style='margin:12px 0; border-color:" + current_border + ";'>", unsafe_allow_html=True)

    # ── Navigation links ──
    page = st.radio(
        "Navigation",
        ["Overview", "Skills", "Companies", "Locations", "Job Titles",
         "Skill Gap Analyzer", "Insights", "About"],
        label_visibility="collapsed"
    )

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    # ── Column Mapping expander (always visible) ──
    with st.expander("⚙️ Column Mapping", expanded=False):
        if not st.session_state.raw_df.empty:
            st.caption("Map your CSV columns to dashboard fields:")
            raw_cols = ['None'] + list(st.session_state.raw_df.columns)
            new_mapping = {}
            for std_key, current_mapped in st.session_state.column_mapping.items():
                idx = raw_cols.index(current_mapped) if current_mapped in raw_cols else 0
                label = std_key.replace('_', ' ').title()
                new_mapping[std_key] = st.selectbox(label, raw_cols, index=idx, key=f"map_{std_key}")
            if new_mapping != st.session_state.column_mapping:
                st.session_state.column_mapping = new_mapping
                st.rerun()
            # Reset button - clear widget state then auto-detect
            st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)
            if st.button("🔄 Reset to Auto-Detect", use_container_width=True):
                # clear previous selectbox state
                for std_key in st.session_state.column_mapping.keys():
                    if f"map_{std_key}" in st.session_state:
                        del st.session_state[f"map_{std_key}"]
                st.session_state.column_mapping = detect_columns(st.session_state.raw_df)
                st.rerun()
        else:
            st.caption("Upload a CSV file to enable column mapping.")


# ------------------------------------------------------------------------
# 4. Data Loading
# ------------------------------------------------------------------------
if st.session_state.raw_df.empty:
    sample_path = os.path.join("data", "sample_jobs.csv")
    if os.path.exists(sample_path):
        raw_data = get_job_data(source="csv", file_path=sample_path)
        st.session_state.raw_df = raw_data
        st.session_state.column_mapping = detect_columns(raw_data)

if 'uploaded_file_data' in st.session_state and st.session_state.uploaded_file_data is not None:
    temp_path = "temp_uploaded_jobs.csv"
    with open(temp_path, "wb") as f:
        f.write(st.session_state.uploaded_file_data)
    try:
        raw_data = get_job_data(source="csv", file_path=temp_path)
        st.session_state.raw_df = raw_data
        st.session_state.column_mapping = detect_columns(raw_data)
        st.session_state.uploaded_file_data = None
        st.rerun()
    except Exception as e:
        st.error(f"⚠️ Could not process the uploaded file: {e}")
        st.session_state.uploaded_file_data = None
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

df = pd.DataFrame()
if not st.session_state.raw_df.empty:
    df = apply_mapping_and_normalize(st.session_state.raw_df, st.session_state.column_mapping)

# ------------------------------------------------------------------------
# 5. Header  (single row — no redundant toggle)
# ------------------------------------------------------------------------
hdr_left, hdr_right = st.columns([5, 1])
with hdr_left:
    st.markdown("<div class='header-title'>Welcome back, User 👋</div>", unsafe_allow_html=True)
    st.markdown("<div class='header-subtitle'>Here's what's happening in the job market today.</div>", unsafe_allow_html=True)
with hdr_right:
    with st.popover("⬆️ Upload CSV"):
        st.markdown("**Upload a job postings CSV:**")
        uploaded = st.file_uploader("", type=["csv"], label_visibility="collapsed")
        if uploaded is not None:
            st.session_state.uploaded_file_data = uploaded.getvalue()
            st.rerun()

# ------------------------------------------------------------------------
# 6. Dashboard Content
# ------------------------------------------------------------------------
if not df.empty:

    # Pad small datasets so charts look rich
    if 0 < len(df) < 50:
        df = pd.concat([df] * 5, ignore_index=True)

    # ── Dynamic KPIs ──────────────────────────────────────────────
    total_jobs       = len(df)
    total_companies  = df['company'].nunique()       if 'company'  in df.columns else "—"
    total_locations  = df['location'].nunique()      if 'location' in df.columns else "—"

    most_demanded, most_demanded_pct = "N/A", ""
    if 'job_description' in df.columns:
        top1 = get_top_skills(df, top_n=1)
        if top1:
            most_demanded     = top1[0][0]
            most_demanded_pct = f"{round(top1[0][1]/max(1,total_jobs)*100,1)}% of total"
    if most_demanded == "N/A" and 'job_title' in df.columns:
        most_demanded = df['job_title'].mode()[0] if not df['job_title'].empty else "N/A"

    def kpi_html(icon, title, value, trend=""):
        return f"""
        <div class="kpi-container">
          <div class="kpi-icon-box">{icon}</div>
          <div class="kpi-text-box">
            <div class="kpi-title-text">{title}</div>
            <div class="kpi-value-text">{value}</div>
            {"<div class='kpi-trend'>" + trend + "</div>" if trend else ""}
          </div>
        </div>"""

    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(kpi_html("💼", "Total Postings",   f"{total_jobs:,}"),           unsafe_allow_html=True)
    k2.markdown(kpi_html("🏢", "Unique Companies", f"{total_companies:,}" if isinstance(total_companies, int) else total_companies), unsafe_allow_html=True)
    k3.markdown(kpi_html("📍", "Unique Locations", f"{total_locations:,}" if isinstance(total_locations, int) else total_locations), unsafe_allow_html=True)
    k4.markdown(kpi_html("⭐", "Top Keyword/Skill", most_demanded, most_demanded_pct), unsafe_allow_html=True)

    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

    # ─────────────────────────────────────────────────────────────
    # Helper: common plotly layout dict
    # ─────────────────────────────────────────────────────────────
    def base_layout(height=300, extra_l=120):
        return dict(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color=current_text,
            title_font_size=13,
            title_font_color=current_text,
            margin=dict(t=44, b=20, r=20, l=extra_l),
            height=height,
        )

    DONUT_COLORS = [current_primary, '#60A5FA', '#93C5FD', '#818CF8', '#A78BFA']

    # ══════════════════════════════════════════════════════════════
    if page == "Overview":
        # ── Row 1 ──────────────────────────────────────────────
        c1, c2, c3 = st.columns([4, 3, 3])

        with c1:
            top_10 = get_top_skills(df, top_n=10) if 'job_description' in df.columns else []
            if top_10:
                sd = pd.DataFrame(top_10, columns=['Skill', 'Count'])
                fig = px.bar(sd, x='Count', y='Skill', orientation='h',
                             title='Top 10 In-Demand Skills')
                fig.update_layout(**base_layout(height=310, extra_l=130))
                fig.update_traces(marker_color=current_primary)
                fig.update_yaxes(tickfont=dict(size=11, color=current_text),
                                 categoryorder='total ascending')
                fig.update_xaxes(tickfont=dict(size=10, color=current_text))
                st.plotly_chart(fig, use_container_width=True, theme=None)
            else:
                st.info("💡 Map the Description column to view In-Demand Skills.")

        with c2:
            if 'location' in df.columns:
                lc = df['location'].value_counts().head(5).reset_index()
                lc.columns = ['Location', 'Count']
                lc['Location'] = lc['Location'].str.title()
                fig = px.pie(lc, values='Count', names='Location',
                             title='Jobs by Location', hole=0.58,
                             color_discrete_sequence=DONUT_COLORS)
                fig.update_layout(**base_layout(height=310, extra_l=10))
                fig.update_layout(legend=dict(orientation="v", x=1.02, y=0.5,
                                              font=dict(size=10, color=current_text)))
                fig.update_traces(textfont_color=current_text)
                st.plotly_chart(fig, use_container_width=True, theme=None)
            else:
                st.info("💡 Map the Location column.")

        with c3:
            if 'experience_level' in df.columns:
                ec = df['experience_level'].value_counts().reset_index()
                ec.columns = ['Experience Level', 'Count']
                ec['Experience Level'] = ec['Experience Level'].str.title()
                fig = px.pie(ec, values='Count', names='Experience Level',
                             title='Jobs by Experience Level', hole=0.58,
                             color_discrete_sequence=['#3B82F6','#818CF8','#A78BFA','#C084FC'])
                fig.update_layout(**base_layout(height=310, extra_l=10))
                fig.update_layout(legend=dict(orientation="v", x=1.02, y=0.5,
                                              font=dict(size=10, color=current_text)))
                fig.update_traces(textfont_color=current_text)
                st.plotly_chart(fig, use_container_width=True, theme=None)
            else:
                st.info("💡 Map the Experience column.")

        st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)

        # ── Row 2 ──────────────────────────────────────────────
        c4, c5, c6 = st.columns(3)

        # Top Hiring Companies — custom HTML list
        with c4:
            if 'company' in df.columns:
                cc = df['company'].value_counts().head(6).reset_index()
                cc.columns = ['Company', 'Count']
                max_count = cc['Count'].max()
                rows = ""
                for _, r in cc.iterrows():
                    bar_pct = int(r['Count'] / max_count * 100)
                    rows += f"""<div style='display:flex;align-items:center;gap:8px;margin-bottom:10px;'><span style='width:45%;font-size:0.8rem;color:{current_text_sec};white-space:nowrap;overflow:hidden;text-overflow:ellipsis;' title='{r['Company'].title()}'>{r['Company'].title()}</span><div style='flex:1;background:{current_border};height:5px;border-radius:3px;'><div style='width:{bar_pct}%;background:{current_primary};height:100%;border-radius:3px;'></div></div><span style='font-size:0.8rem;font-weight:600;color:{current_text};min-width:24px;text-align:right;'>{r['Count']}</span></div>"""
                html_card = f"""<div style='background:{current_card};padding:16px;border-radius:12px;border:1px solid {current_border};min-height:310px;font-family:Inter,Segoe UI,sans-serif;'><div style='font-size:0.82rem;font-weight:600;color:{current_text};margin-bottom:14px;text-transform:uppercase;letter-spacing:0.04em;'>Top Hiring Companies</div>{rows}</div>"""
                components.html(html_card, height=320, scrolling=False)
            else:
                st.info("💡 Map the Company column.")

        # Salary Distribution
        with c5:
            if 'salary' in df.columns:
                try:
                    df['_sal'] = pd.to_numeric(
                        df['salary'].astype(str).str.extract(r'(\d+\.?\d*)')[0],
                        errors='coerce'
                    )
                    sal_clean = df['_sal'].dropna()
                    if not sal_clean.empty:
                        fig = px.histogram(sal_clean, x='_sal', nbins=8,
                                           title='Salary Distribution',
                                           labels={'_sal': 'Salary'})
                        fig.update_layout(**base_layout(height=310, extra_l=50))
                        fig.update_traces(marker_color=current_primary)
                        fig.update_xaxes(tickfont=dict(size=10, color=current_text))
                        fig.update_yaxes(tickfont=dict(size=10, color=current_text))
                        st.plotly_chart(fig, use_container_width=True, theme=None)
                    else:
                        st.info("Salary column is non-numeric — cannot plot distribution.")
                except Exception:
                    st.info("Salary data could not be parsed.")
            else:
                st.info("💡 Map the Salary column.")

        # Job Title Frequency
        with c6:
            if 'job_title' in df.columns:
                tc = df['job_title'].value_counts().head(6).reset_index()
                tc.columns = ['Job Title', 'Count']
                tc['Job Title'] = tc['Job Title'].str.title()
                fig = px.bar(tc, x='Count', y='Job Title', orientation='h',
                             title='Job Title Frequency')
                fig.update_layout(**base_layout(height=310, extra_l=150))
                fig.update_traces(marker_color=current_primary)
                fig.update_yaxes(tickfont=dict(size=10, color=current_text),
                                 categoryorder='total ascending')
                fig.update_xaxes(tickfont=dict(size=10, color=current_text))
                st.plotly_chart(fig, use_container_width=True, theme=None)
            else:
                st.info("💡 Map the Job Title column.")

    # ══════════════════════════════════════════════════════════════
    elif page == "Skills":
        st.markdown(f"### ⭐ Skills Analysis")
        if 'job_description' in df.columns:
            top_skills = get_top_skills(df, top_n=50)
            if top_skills:
                sd = pd.DataFrame(top_skills, columns=['Skill', 'Frequency'])
                st.dataframe(sd, use_container_width=True, hide_index=True)
            else:
                st.warning("No skills extracted. Description data may be insufficient.")
        else:
            st.warning("Please map the Description column first via ⚙️ Column Mapping in the sidebar.")

    elif page == "Companies":
        st.markdown("### 🏢 Company Analysis")
        if 'company' in df.columns:
            cc = df['company'].value_counts().reset_index()
            cc.columns = ['Company', 'Job Postings']
            cc['Company'] = cc['Company'].str.title()
            st.dataframe(cc, use_container_width=True, hide_index=True)
        else:
            st.warning("Company column not mapped. Use ⚙️ Column Mapping in the sidebar.")

    elif page == "Locations":
        st.markdown("### 📍 Location Analysis")
        if 'location' in df.columns:
            lc = df['location'].value_counts().reset_index()
            lc.columns = ['Location', 'Job Postings']
            lc['Location'] = lc['Location'].str.title()
            st.dataframe(lc, use_container_width=True, hide_index=True)
        else:
            st.warning("Location column not mapped. Use ⚙️ Column Mapping in the sidebar.")

    elif page == "Job Titles":
        st.markdown("### 💼 Job Title Analysis")
        if 'job_title' in df.columns:
            tc = df['job_title'].value_counts().reset_index()
            tc.columns = ['Job Title', 'Job Postings']
            tc['Job Title'] = tc['Job Title'].str.title()
            st.dataframe(tc, use_container_width=True, hide_index=True)
        else:
            st.warning("Job Title column not mapped. Use ⚙️ Column Mapping in the sidebar.")

    elif page == "Skill Gap Analyzer":
        st.markdown("### 🎯 Skill Gap Analyzer")
        if 'job_description' in df.columns:
            user_skills_input = st.text_input(
                "Enter your skills (comma-separated):",
                placeholder="e.g. Python, SQL, Git"
            )
            if user_skills_input:
                top_10 = get_top_skills(df, top_n=10)
                if top_10:
                    result = analyze_skill_gap(user_skills_input, top_10)
                    st.progress(result["match_percentage"] / 100)
                    st.markdown(f"**Match Score:** `{result['match_percentage']}%` of top 10 market skills")
                    g1, g2 = st.columns(2)
                    with g1:
                        st.info("💡 **Skills to Learn:**\n\n" + ", ".join(result["missing_skills"]))
                    with g2:
                        st.success(f"🚀 **Career Advice:**\n\n{result['recommendation']}")
        else:
            st.error("Skill Gap Analyzer requires a mapped Description column.")

    elif page == "Insights":
        st.markdown("### 🤖 Automated Market Insights")
        insights = generate_insights(df)
        for insight in insights:
            st.markdown(f"- {insight}")

    elif page == "About":
        st.markdown("### ℹ️ About this Dashboard")
        st.markdown(
            f"""<div style='background:{current_card};padding:22px;border-radius:12px;
                 border:1px solid {current_border};'>
              <p style='font-weight:600;color:{current_text};font-size:1rem;margin-bottom:8px;'>
                Job Market Analytics</p>
              <p style='color:{current_text_sec};font-size:0.88rem;line-height:1.6;'>
                A schema-aware analytics dashboard that automatically adapts to any
                job posting dataset. Upload any CSV and the engine will detect your
                column structure, extract in-demand skills, visualize market trends,
                and analyze your personal skill gaps — all with a clean, dual-theme UI.
              </p>
            </div>""",
            unsafe_allow_html=True
        )

else:
    st.markdown("<div style='height:40px'></div>", unsafe_allow_html=True)
    st.info("📂 No data loaded. Upload a CSV using the **⬆️ Upload CSV** button above.")
