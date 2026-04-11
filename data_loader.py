import pandas as pd
import streamlit as st

@st.cache_data
def load_data(file_path: str) -> pd.DataFrame:
    """
    CSV 데이터를 로드하고 지침에 따라 대륙 매핑 및 데이터 정제를 수행합니다.
    """
    # 데이터 로드 (파일 형식에 따라 read_csv 또는 read_excel 사용)
    # 여기서는 일반적인 CSV를 기준으로 작성합니다.
    df = pd.read_csv(file_path)

    # 1. '데이터' 열이 NaN인 행의 '국가별' 값을 추출하여 '대륙' 컬럼 생성
    # 데이터 수치가 없는 행을 대륙 구분자로 간주합니다.
    df['대륙'] = df['국가별'].where(df['데이터'].isna())

    # 2. ffill()을 사용하여 해당 대륙 아래에 있는 국가들에 대륙 이름 매핑
    df['대륙'] = df['대륙'].ffill()

    # 3. '데이터' 컬럼의 결측치 제거(대륙 헤더 행 등) 및 float 형변환
    df = df.dropna(subset=['데이터'])
    df['데이터'] = df['데이터'].astype(float)

    return df
