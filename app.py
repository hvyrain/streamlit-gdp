import streamlit as st
from data_loader import load_data

# 페이지 기본 설정
st.set_page_config(
    page_title="국가별 GDP 현황 분석",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

def main():
    st.title("📊 국가별 GDP 현황 분석 대시보드")
    
    st.markdown("""
    > 이 프로젝트는 **2015년부터 2024년까지의 국가별 1인당 GDP 데이터**를 분석하고 시각화합니다.  
    데이터 로딩 및 전처리는 공유 모듈(`data_loader.py`)을 통해 효율적으로 관리됩니다. 
         
    >:red[:material/Add_task:] kosis.kr에서 제공하는 데이터를 기반으로 하며, 데이터의 정확성과 최신성은 해당 출처에 의존합니다.   
    >:red[:material/Add_task:] 빈 데이터가 있으므로 정확한 분석이 아닐 수 있습니다.
    """)

    st.subheader("🚀 주요 기능 바로가기")
    try:
        st.page_link("pages/1_Overview.py", label="대륙별 GDP 개요 분석", icon="🌏")
        st.caption("왼쪽 사이드바 메뉴를 통해서도 각 페이지로 이동할 수 있습니다.")
    except Exception:
        st.info("💡 왼쪽 사이드바의 **1_Overview** 메뉴를 클릭하여 분석을 시작해 보세요.")

    # 데이터 로드
    try:
        df = load_data('gdp2015-2024.csv')
        
        st.divider()
        st.subheader("📌 데이터 요약 통계")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("총 국가 수", f"{df['국가별'].nunique()}개")
        with col2:
            year_range = f"{df['시점'].min()} ~ {df['시점'].max()}"
            st.metric("분석 기간", year_range)
        with col3:
            total_records = len(df)
            st.metric("전체 데이터 수", f"{total_records:,} 건")

        st.write("---")
        st.subheader("📑 데이터 미리보기 (상위 10개 행)")
        # 천 단위 콤마 포맷팅 적용
        st.dataframe(
            df.head(10), 
            use_container_width=True,
            column_config={
                "데이터": st.column_config.NumberColumn("GDP (USD)", format="%d"),
                "시점": st.column_config.TextColumn("연도")
            }
        )
        
    except Exception as e:
        st.error(f"데이터를 불러오는 중 오류가 발생했습니다: {e}")
        st.info("파일 경로가 'gdp2015-2024.csv'인지 확인해 주세요.")

if __name__ == "__main__":
    main()