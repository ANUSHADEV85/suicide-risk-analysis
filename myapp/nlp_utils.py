import re

def detect_risk(text):
    text = text.lower()
    
    # Keywords indicating a high risk (Suicide attempt/ideation)
    suicide_keywords = [
        r'\bsuicide\b', r'\bkill myself\b', r'\bend my life\b', r'\bdie\b', 
        r'\bwant to die\b', r'\bno reason to live\b', r'\btired of living\b',
        r'\bgive up\b', r'\bend it all\b', r'\bsuicidal\b'
    ]
    
    # Keywords indicating depression
    depression_keywords = [
        r'\bdepressed\b', r'\bsad\b', r'\bunhappy\b', r'\blonely\b', 
        r'\bmiserable\b', r'\bhopeless\b', r'\bcrying\b', r'\bworthless\b',
        r'\bempty\b', r'\bbroken\b'
    ]
    
    for pattern in suicide_keywords:
        if re.search(pattern, text):
            return "Suicidal Risk"
            
    for pattern in depression_keywords:
        if re.search(pattern, text):
            return "Depression"
            
    return "Normal"
