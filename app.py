import streamlit as st
import pandas as pd
import os
import re
import datetime
import calendar
import holidays
from typing import Optional

# ---------------------------
# 설정
# ---------------------------
st.set_page_config(page_title="코스맥스펫 연장근무 조회", page_icon="⏰", layout="wide")

# 스타일(원본 유지)
st.markdown("""
<style>
    @import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard/dist/web/static/pretendard.css');
    html, body, [class*="css"]  { font-family: 'Pretendard', sans-serif !important; font-size: 20px !important; font-weight: 700 !important; color: #111; }
    h1 { font-size: 2.8rem !important; font-weight: 900 !important; margin-bottom: 0px !important; color: #000; letter-spacing: -1px; text-align: left; }
    h3 { font-size: 1.8rem !important; font-weight: 900 !important; color: #004aad !important; margin-bottom: 5px !important; text-align: left; }
    input { font-size: 1.4rem !important; padding: 12px !important; font-weight: 800 !important; text-align: center; }
    .stButton>button { font-size: 1.4rem !important; font-weight: 900 !important; padding: 12px 24px !important; border-radius: 8px !important; letter-spacing: -0.5px; }
    .cal-wrapper { background: white; border: 1px solid #e2e8f0; border-radius: 12px; padding: 20px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05); height: 100%; display: flex; flex-direction: column; justify-content: center; }
    .cal-header { text-align: center !important; font-size: 1.3rem !important; font-weight: 900 !important; color: #1e293b !important; margin-bottom: 15px !important; }
    .cal-table { width: 100%; border-collapse: collapse; }
    .cal-table th { text-align: center; padding: 8px 0; font-size: 0.95rem; color: #64748b; font-weight: 800; border-bottom: 1px solid #f1f5f9; }
    .cal-table td { text-align: center; padding: 6px 0; }
    .cal-day { width: 34px; height: 34px; line-height: 34px; margin: 0 auto; border-radius: 50%; font-weight: 700; font-size: 1.05rem; color: #334155; }
    .cal-sat { color: #3b82f6 !important; } 
    .cal-sun { color: #ef4444 !important; } 
    .cal-worked { background-color: #004aad; color: white !important; box-shadow: 0 4px 10px rgba(0,74,173,0.4); font-weight: 900; transform: scale(1.15); }
    .summary-box-container { display: flex; gap: 15px; margin-bottom: 20px; align-items: center; min-height: 160px; padding: 10px 0; }
    .summary-box-1 { flex: 1; background: #fafafa; border: 1px solid #ddd; border-radius: 10px; display: flex; flex-direction: column; justify-content: center; align-items: center; min-height: 140px; }
    .summary-box-2 { flex: 2; background: #004aad; color: white; border-radius: 10px; display: flex; flex-direction: column; justify-content: center; align-items: center; min-height: 140px; }
    .center-table { width: 100%; border-collapse: collapse; font-size: 17px; margin-top: 10px; background-color: white; border-radius: 8px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }
    .center-table th { background-color: #f8fafc; color: #1e293b; font-weight: 900 !important; text-align: center !important; padding: 10px 8px !important; border-bottom: 2px solid #cbd5e1; white-space: nowrap; vertical-align: middle !important; line-height: normal !important; }
    .center-table td { text-align: center !important; padding: 10px 8px !important; border-bottom: 1px solid #e2e8f0; color: #334155; vertical-align: middle !important; }
    .center-table tr:last-child td { background-color: #f1f5f9 !important; font-weight: 900 !important; color: #004aad !important; border-top: 2px solid #94a3b8; }
    .center-table tr:hover { background-color: #f8fafc; }
    .stRadio label { font-size: 1.2rem !important; font-weight: 800 !important; }
</style>
""", unsafe_allow_html=True)

# 로고/타이틀
logo_html = "<span style='font-size: 2.0rem; vertical-align: middle; margin-right: 8px;'>🐾</span>"
st.markdown(f"<h3>{logo_html}코스맥스펫(주)</h3>", unsafe_allow_html=True)
st.markdown("<h1>⏰ 개인별 연장근무 상세 조회</h1>", unsafe_allow_html=True)
st.markdown("<br>", unsafe_allow_html=True)

# ---------------------------
# 유틸 함수들
# ---------------------------
def safe_str(x):
    return "" if pd.isna(x) else str(x)

def remove_bracket_text(s: str) -> str:
    """괄호/대괄호 안의 요일 등 부가정보 제거, 앞뒤 공백 제거"""
    if pd.isna(s):
        return s
    s = str(s)
    # 괄호/대괄호 내용 제거 (e.g. "11/2 (월)" -> "11/2")
    s = re.sub(r'$.*?$', '', s)
    s = re.sub(r'$.*?$', '', s)
    return s.strip()

def normalize_date_str(s: str) -> str:
    """날짜 문자열을 pandas가 읽기 쉬운 형태로 치환"""
    if pd.isna(s):
        return s
    s = remove_bracket_text(s)
    # 일부 '2026.11.02' 형태, '11/02' 등 일반적 형태로 변환
    s = s.replace('.', '-').replace('/', '-').strip()
    return s

def clean_hours_val(v):
    """ '2.5h' 또는 '2h' 등을 숫자로 정리 """
    if pd.isna(v):
        return v
    s = str(v).strip().lower()
    if s.endswith('h'):
        s = s[:-1].strip()
    try:
        return float(s)
    except:
        return pd.NA

# ---------------------------
# 데이터 로드
# ---------------------------
kr_holidays = holidays.KR()

excel_files = [f for f in os.listdir('.') if f.endswith('.xlsx') and not f.startswith('~')]
FILE_NAME = excel_files[0] if excel_files else None

@st.cache_data(ttl=60)
def load_data(file_path: Optional[str]) -> Optional[pd.DataFrame]:
    if not file_path or not os.path.exists(file_path):
        return None
    try:
        all_sheets = pd.read_excel(file_path, sheet_name=None, header=None)
        combined = []
        for sheet_name, raw in all_sheets.items():
            if raw.empty:
                continue

            header_row = -1
            for i in range(min(60, len(raw))):
                row_text = "".join([str(v) for v in raw.iloc[i].values if pd.notna(v)])
                if any(k in row_text for k in ["이름", "성명", "생년월일", "근무일자", "일자", "날짜"]):
                    header_row = i
                    break
            if header_row == -1:
                try:
                    trial = pd.read_excel(file_path, sheet_name=sheet_name, header=0)
                    trial.columns = [str(c).replace(" ", "").strip() for c in trial.columns]
                    if any(any(k in str(col) for k in ['이름', '성명']) for col in trial.columns) and \
                       any(any(k in str(col) for k in ['일자', '날짜','근무일자']) for col in trial.columns):
                        df_part = trial
                    else:
                        continue
                except Exception:
                    continue
            else:
                df_part = pd.read_excel(file_path, sheet_name=sheet_name, header=header_row)

            # 💡 [핵심 수정] 컬럼명에서 띄어쓰기(공백)를 완벽하게 제거! ("야간 연장근무" -> "야간연장근무")
            df_part.columns = [str(c).replace(" ", "").replace("\n", "").strip() for c in df_part.columns]

            # 1) 병합셀 문제 보정: 가장 먼저 forward-fill 실행
            ffill_candidates = [c for c in df_part.columns if any(k in str(c) for k in ['이름','성명','구분','생년월일','부서','소속','근무일자','일자','날짜'])]
            for c in ffill_candidates:
                df_part[c] = df_part[c].ffill()

            # 2) 합계/소계 행 제거
            mask_sum = df_part.astype(str).apply(lambda
