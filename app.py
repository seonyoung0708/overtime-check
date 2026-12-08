# app.py
# 실행: pip install streamlit pandas openpyxl
#      streamlit run app.py
#
# 관리자 비밀번호는 환경변수 ADMIN_PASSWORD로 변경할 수 있습니다.
# Windows PowerShell 예시:
#   $env:ADMIN_PASSWORD="원하는비밀번호"
#   streamlit run app.py

import os
import re
from pathlib import Path
from datetime import datetime, date

import pandas as pd
import streamlit as st


st.set_page_config(
    page_title="코스맥스펫 개인별 연장근무 상세 조회",
    page_icon="🕒",
    layout="wide",
)

APP_TITLE = "코스맥스펫(주) 개인별 연장근무 상세 조회"
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "1234")

# 엑셀 원본의 실제 열 이름(줄바꿈/공백 차이는 아래에서 정규화합니다)
TIME_COLUMNS = [
    "조기출근",
    "점심근무",
    "연장근무",
    "야간연장근무",
    "휴일근무",
    "휴일연장근무",
    "휴일야간연장근무",
    "야간근무",
]
TOTAL_CANDIDATES = ["총연장시간", "총연장근무시간", "합계연장시간"]
IDENTITY_COLUMNS = ["구분", "성명", "생년월일"]


def clean_col(value):
    """엑셀 열 이름의 줄바꿈과 공백을 제거합니다."""
    value = str(value).replace("\n", "").replace("\r", "")
    value = re.sub(r"\s+", "", value)
    if value.startswith("Unnamed:"):
        return ""
    return value.strip()


def normalize_date(value):
    if pd.isna(value):
        return pd.NaT
    try:
        return pd.to_datetime(value, errors="coerce")
    except Exception:
        return pd.NaT


def find_header_row(raw):
    """'순번, 구분, 성명, 생년월일, 일자'가 있는 행을 찾습니다."""
    for idx in range(min(len(raw), 30)):
        vals = [clean_col(v) for v in raw.iloc[idx].tolist()]
        joined = "|".join(vals)
        if all(k in joined for k in ["순번", "구분", "성명", "생년월일", "일자"]):
            return idx
    return None


def find_col(columns, candidates):
    normalized = {clean_col(c): c for c in columns}
    for candidate in candidates:
        key = clean_col(candidate)
        if key in normalized:
            return normalized[key]
    # 부분 일치도 허용
    for key, original in normalized.items():
        if key and any(clean_col(c) in key for c in candidates):
            return original
    return None


@st.cache_data(show_spinner=False)
def load_workbook_data(file_bytes, file_name):
    """업로드 엑셀의 월별 상세 시트를 읽습니다."""
    from io import BytesIO

    excel = pd.ExcelFile(BytesIO(file_bytes), engine="openpyxl")
    month_frames = {}

    for sheet_name in excel.sheet_names:
        # 시트명에서 월을 읽습니다. 예: 11월(상세)
        month_match = re.search(r"(\d{1,2})\s*월", str(sheet_name))
        if not month_match:
            continue
