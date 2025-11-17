from __future__ import annotations

import sys
from pathlib import Path
from typing import Dict, List

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from models import Student

SCORING_RULES: Dict[str, Dict[str, int]] = {
    "name": {"label": "姓名", "points": 4},
    "political_status": {"label": "政治面貌", "points": 2},
    "ethnicity": {"label": "民族", "points": 2},
    "grade_major": {"label": "年级专业", "points": 3},
    "dorm": {"label": "宿舍楼及楼号", "points": 2},
    "hometown": {"label": "生源地", "points": 2},
    "financial_status": {"label": "家庭经济情况/特殊身份", "points": 2},
    "scholarship": {"label": "奖助情况", "points": 2},
    "failed_courses": {"label": "挂科情况", "points": 2},
    "psychological_record": {"label": "心理档案情况", "points": 2},
}


def student_total(student: Student) -> int:
    total = 0
    for key, rule in SCORING_RULES.items():
        if getattr(student, key, None):
            total += rule["points"]
    return total


def student_details(student: Student) -> List[Dict[str, object]]:
    details: List[Dict[str, object]] = []
    for key, rule in SCORING_RULES.items():
        details.append(
            {
                "key": key,
                "label": rule["label"],
                "value": getattr(student, key, "无"),
                "points": rule["points"],
            }
        )
    return details
