"""
Weather Model module for risk assessment and advisory generation
"""
import pandas as pd
import os


def load_risk_rules():
    """
    Load risk rules from CSV file
    
    Returns:
    --------
    pd.DataFrame
        Risk rules DataFrame
    """
    # Get the directory of this file
    current_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(current_dir, "risk_rules.csv")
    
    try:
        df = pd.read_csv(csv_path, quotechar='"', escapechar='\\')
        return df
    except FileNotFoundError:
        print(f"Error: {csv_path} not found")
        return None
    except Exception as e:
        print(f"Error loading risk rules: {str(e)}")
        return None


def assess_risk(crop, parameter, value, risk_rules_df):
    """
    Assess risk level for a specific crop and parameter
    
    Parameters:
    -----------
    crop : str
        Crop name (Paddy, Groundnut, Cotton)
    parameter : str
        Parameter name (humidity_avg, precipitation, wind_speed_avg)
    value : float
        Parameter value
    risk_rules_df : pd.DataFrame
        Risk rules DataFrame
    
    Returns:
    --------
    dict
        Risk assessment with level, message, and tags
    """
    if risk_rules_df is None:
        return {"level": "unknown", "message": "Risk rules not available", "tags": []}
    
    # Filter rules for this crop and parameter
    crop_rules = risk_rules_df[
        (risk_rules_df["crop"] == crop) & 
        (risk_rules_df["parameter"] == parameter)
    ]
    
    if crop_rules.empty:
        return {"level": "low", "message": "No specific risk rules for this parameter", "tags": []}
    
    # Find matching threshold
    for _, rule in crop_rules.iterrows():
        threshold_low = rule["threshold_low"]
        threshold_high = rule["threshold_high"]
        
        if threshold_low <= value < threshold_high:
            risk_level = rule["risk_type"]
            risk_message = rule["risk_message"]
            
            # Generate risk tags
            tags = []
            if risk_level == "high":
                tags.append("high-risk")
            elif risk_level == "medium":
                tags.append("medium-risk")
            else:
                tags.append("low-risk")
            
            # Add specific risk tags based on parameter
            if parameter == "humidity_avg" and risk_level in ["medium", "high"]:
                if crop == "Paddy":
                    tags.append("fungal-disease-risk")
                elif crop == "Groundnut":
                    tags.append("leaf-spot-risk")
                elif crop == "Cotton":
                    tags.append("boll-rot-risk")
            
            if parameter == "precipitation" and risk_level in ["medium", "high"]:
                tags.append("postpone-fertilizer")
                if risk_level == "high":
                    tags.append("waterlogging-risk")
            
            if parameter == "wind_speed_avg" and risk_level in ["medium", "high"]:
                if crop == "Cotton":
                    tags.append("lodging-risk")
                else:
                    tags.append("plant-damage-risk")
            
            return {
                "level": risk_level,
                "message": risk_message,
                "tags": tags
            }
    
    # Default to low risk if no match
    return {"level": "low", "message": "Normal conditions", "tags": ["low-risk"]}


def generate_advisory(forecast_df, crop, risk_rules_df):
    """
    Generate daily advisories for a crop based on forecast
    
    Parameters:
    -----------
    forecast_df : pd.DataFrame
        Forecast DataFrame from weather_api
    crop : str
        Crop name (Paddy, Groundnut, Cotton)
    risk_rules_df : pd.DataFrame
        Risk rules DataFrame
    
    Returns:
    --------
    pd.DataFrame
        Forecast DataFrame with added advisory columns
    """
    if forecast_df is None or forecast_df.empty:
        return None
    
    # Create a copy to avoid modifying original
    df = forecast_df.copy()
    
    # Initialize advisory columns
    df["risk_level"] = "low"
    df["advisory_text"] = ""
    df["risk_tags"] = ""
    
    for idx, row in df.iterrows():
        # Assess risks for each parameter
        humidity_risk = assess_risk(crop, "humidity_avg", row["humidity_avg"], risk_rules_df)
        precipitation_risk = assess_risk(crop, "precipitation", row["precipitation"], risk_rules_df)
        wind_risk = assess_risk(crop, "wind_speed_avg", row["wind_speed_avg"], risk_rules_df)
        
        # Determine overall risk level (highest risk wins)
        risk_levels = {
            "high": 3,
            "medium": 2,
            "low": 1
        }
        
        max_risk = max(
            risk_levels.get(humidity_risk["level"], 1),
            risk_levels.get(precipitation_risk["level"], 1),
            risk_levels.get(wind_risk["level"], 1)
        )
        
        # Set overall risk level
        if max_risk == 3:
            df.at[idx, "risk_level"] = "high"
        elif max_risk == 2:
            df.at[idx, "risk_level"] = "medium"
        else:
            df.at[idx, "risk_level"] = "low"
        
        # Combine all risk tags
        all_tags = set()
        all_tags.update(humidity_risk.get("tags", []))
        all_tags.update(precipitation_risk.get("tags", []))
        all_tags.update(wind_risk.get("tags", []))
        df.at[idx, "risk_tags"] = ", ".join(sorted(all_tags))
        
        # Combine advisory messages
        advisory_parts = []
        if humidity_risk["level"] != "low":
            advisory_parts.append(f"Humidity: {humidity_risk['message']}")
        if precipitation_risk["level"] != "low":
            advisory_parts.append(f"Rainfall: {precipitation_risk['message']}")
        if wind_risk["level"] != "low":
            advisory_parts.append(f"Wind: {wind_risk['message']}")
        
        if not advisory_parts:
            advisory_parts.append("Normal conditions - suitable for farming activities")
        
        df.at[idx, "advisory_text"] = " | ".join(advisory_parts)
    
    return df


def get_crop_advisories(forecast_df, risk_rules_df):
    """
    Get advisories for all supported crops
    
    Parameters:
    -----------
    forecast_df : pd.DataFrame
        Forecast DataFrame from weather_api
    risk_rules_df : pd.DataFrame
        Risk rules DataFrame
    
    Returns:
    --------
    dict
        Dictionary with crop names as keys and advisory DataFrames as values
    """
    crops = ["Paddy", "Groundnut", "Cotton"]
    advisories = {}
    
    for crop in crops:
        advisories[crop] = generate_advisory(forecast_df, crop, risk_rules_df)
    
    return advisories

