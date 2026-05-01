import os
import logging
import pandas as pd
import requests

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

STANDARD_COLUMNS = {
    'job_title': ["title", "job", "role", "position", "category"],
    'company': ["company", "organization", "dept", "department", "org", "employer"],
    'location': ["location", "city", "place", "region", "state", "country"],
    'job_description': ["description", "details", "summary", "text", "about"],
    'experience_level': ["experience", "level", "type", "seniority"],
    'salary': ["salary", "pay", "income", "compensation", "wage"]
}

def detect_columns(df: pd.DataFrame) -> dict:
    """
    Automatically identify columns based on keyword matching.
    Returns a dictionary mapping standard keys to the detected raw column names.
    """
    mapping = {key: "None" for key in STANDARD_COLUMNS.keys()}
    if df.empty:
        return mapping
        
    raw_cols = list(df.columns)
    
    for std_key, keywords in STANDARD_COLUMNS.items():
        # 1. Exact match attempt
        exact_matches = [col for col in raw_cols if col.lower() == std_key]
        if exact_matches:
            mapping[std_key] = exact_matches[0]
            continue
            
        # 2. Keyword match attempt
        matched = False
        for kw in keywords:
            for col in raw_cols:
                if kw in col.lower() and mapping[std_key] == "None":
                    mapping[std_key] = col
                    matched = True
                    break
            if matched:
                break
                
    return mapping

def apply_mapping_and_normalize(df: pd.DataFrame, mapping: dict) -> pd.DataFrame:
    """
    Renames columns based on the mapping and applies normalization.
    """
    if df.empty:
        return df
        
    df = df.copy()
    
    # Rename columns
    rename_dict = {}
    for std_key, raw_col in mapping.items():
        if raw_col != "None" and raw_col in df.columns:
            rename_dict[raw_col] = std_key
            
    df = df.rename(columns=rename_dict)
    
    # Fallback Logic: Synthesize job description if missing
    if 'job_description' not in df.columns or df['job_description'].isna().all():
        components = []
        if 'job_title' in df.columns:
            components.append(df['job_title'].fillna('').astype(str))
        if 'company' in df.columns:
            components.append(df['company'].fillna('').astype(str))
        
        if components:
            df['job_description'] = components[0]
            if len(components) > 1:
                df['job_description'] += " at " + components[1]
        else:
            df['job_description'] = "" # Absolute fallback
            
    # Normalize string columns safely – works for Series or duplicate column DataFrames
    for col in df.select_dtypes(include=['object']):
        try:
            # Ensure we are dealing with a Series; if a DataFrame (duplicate cols), apply to each column
            if isinstance(df[col], pd.DataFrame):
                for subcol in df[col].columns:
                    df[col][subcol] = df[col][subcol].astype(str).apply(lambda x: x.lower().strip())
            else:
                df[col] = df[col].astype(str).apply(lambda x: x.lower().strip())
        except Exception as e:
            logger.warning(f"String normalization failed for column {col}: {e}")
            # Fallback: just cast to string without lower/strip
            df[col] = df[col].astype(str)
        
    # Remove duplicate rows
    df = df.drop_duplicates()
    
    # Fill remaining NaNs for normalized columns
    for col in STANDARD_COLUMNS.keys():
        if col in df.columns:
            df[col] = df[col].fillna("unknown")
            
    return df

def load_csv_data(file_path: str) -> pd.DataFrame:
    """
    Loads raw data from a CSV file without strict validation.
    """
    if not os.path.exists(file_path):
        logger.error(f"File not found: {file_path}")
        raise FileNotFoundError(f"File not found: {file_path}")
        
    try:
        df = pd.read_csv(file_path)
        logger.info(f"Successfully loaded raw CSV data from {file_path}")
        return df
    except Exception as e:
        logger.error(f"Error reading CSV file: {e}")
        raise

def fetch_jobs_from_api(query: str, location: str) -> pd.DataFrame:
    """
    Fetches job postings from a public API (Adzuna) with strict internal schema.
    """
    app_id = os.environ.get("ADZUNA_APP_ID", "DEMO_ID")
    app_key = os.environ.get("ADZUNA_APP_KEY", "DEMO_KEY")
    
    url = f"https://api.adzuna.com/v1/api/jobs/us/search/1"
    
    params = {
        'app_id': app_id,
        'app_key': app_key,
        'results_per_page': 50,
        'what': query,
        'where': location
    }
    
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        
        results = data.get("results", [])
        
        parsed_jobs = []
        for job in results:
            parsed_jobs.append({
                'job_title': job.get('title', ''),
                'company': job.get('company', {}).get('display_name', ''),
                'location': job.get('location', {}).get('display_name', ''),
                'job_description': job.get('description', ''),
                'salary': job.get('salary_min', ''),
                'experience_level': pd.NA,
                'posted_date': job.get('created', '')
            })
            
        df = pd.DataFrame(parsed_jobs)
        return df
        
    except requests.exceptions.RequestException as e:
        logger.error(f"API request failed: {e}")
        return pd.DataFrame()

def get_job_data(source="csv", file_path=None, query=None, location=None) -> pd.DataFrame:
    """
    Unified loader for RAW data.
    """
    if source == "csv":
        if not file_path:
            raise ValueError("file_path must be provided when source is 'csv'")
        return load_csv_data(file_path)
        
    elif source == "api":
        if not query or not location:
            raise ValueError("query and location must be provided when source is 'api'")
        return fetch_jobs_from_api(query, location)
        
    else:
        raise ValueError("source must be either 'csv' or 'api'")
