from typing import Optional, List, Dict

# Grade mapping: Total marks to grade
GRADE_MAP = [
    (90, "O", 10),
    (80, "A", 9),
    (70, "B", 8),
    (60, "C", 7),
    (50, "D", 6),
    (40, "E", 5),
    (0, "F", 0)
]

def calculate_total_marks(internal: Optional[float], endsem: Optional[float]) -> Optional[float]:
    """Calculate total marks with 40% internal and 60% endsem weightage"""
    if internal is None or endsem is None:
        return None
    
    # Internal out of 40, Endsem out of 60
    total = internal + endsem
    return round(total, 2)

def get_grade(total_marks: Optional[float]) -> Optional[str]:
    """Get grade based on total marks"""
    if total_marks is None:
        return None
    
    for threshold, grade, _ in GRADE_MAP:
        if total_marks >= threshold:
            return grade
    return "F"

def get_grade_point(grade: Optional[str]) -> Optional[float]:
    """Get grade point from grade"""
    if grade is None:
        return None
    
    grade_point_map = {
        "O": 10.0,
        "A": 9.0,
        "B": 8.0,
        "C": 7.0,
        "D": 6.0,
        "E": 5.0,
        "F": 0.0
    }
    return grade_point_map.get(grade, 0.0)

def calculate_spi(grade_sheet: List[Dict]) -> Optional[float]:
    """Calculate SPI (Semester Performance Index)"""
    total_credits = 0
    weighted_sum = 0.0
    
    for item in grade_sheet:
        if item.get("grade") and item.get("grade") != "F":
            credits = item.get("credits", 0)
            grade_point = item.get("grade_point", 0)
            
            if grade_point is not None:
                weighted_sum += credits * grade_point
                total_credits += credits
    
    if total_credits == 0:
        return None
    
    return round(weighted_sum / total_credits, 2)

def calculate_cpi(all_grade_sheets: List[List[Dict]]) -> Optional[float]:
    """Calculate CPI (Cumulative Performance Index) from multiple semesters"""
    total_credits = 0
    weighted_sum = 0.0
    
    for grade_sheet in all_grade_sheets:
        for item in grade_sheet:
            if item.get("grade") and item.get("grade") != "F":
                credits = item.get("credits", 0)
                grade_point = item.get("grade_point", 0)
                
                if grade_point is not None:
                    weighted_sum += credits * grade_point
                    total_credits += credits
    
    if total_credits == 0:
        return None
    
    return round(weighted_sum / total_credits, 2)
