import streamlit as st
import plotly.express as px
from data_loader import load_data

# 페이지 설정
st.set_page_config(page_title="대륙별 개요", layout="wide")

def main():
    st.title("🌏 대륙별 GDP 개요")
    st.markdown("선택한 연도의 대륙별 및 국가별 GDP 분포를 Treemap을 통해 확인합니다.")

    try:
        # 데이터 로드
        df = load_data('gdp2015-2024.csv')

        # 1. 연도 선택 슬라이더
        years = sorted(df['시점'].unique())
        selected_year = st.select_slider(
            "📅 분석 연도를 선택하세요", 
            options=years, 
            value=max(years)
        )

        # 해당 연도 데이터 필터링
        filtered_df = df[df['시점'] == selected_year]

        # 2. Treemap 시각화
        st.subheader(f"📊 {selected_year}년 대륙/국가별 GDP 비중")
        
        # 대륙 -> 국가 계층 구조로 Treemap 생성
        fig = px.treemap(
            filtered_df,
            path=['대륙', '국가별'],
            values='데이터',
            color='대륙',
            hover_data=['데이터'],
            template="plotly_white"
        )

        # 3. 한글 폰트 적용 (지침 준수: AppleGothic)
        fig.update_layout(font_family="AppleGothic")

        st.plotly_chart(fig, use_container_width=True)

        # 4. 데이터 상세 정보 (천 단위 콤마 포맷팅 지침 준수)
        st.write("---")
        st.subheader("📑 상세 데이터")
        st.dataframe(
            filtered_df.sort_values(by="데이터", ascending=False),
            use_container_width=True,
            column_config={
                "데이터": st.column_config.NumberColumn("GDP (USD)", format="%d"),
                "시점": st.column_config.TextColumn("연도")
            }
        )

    except Exception as e:
        st.error(f"데이터를 처리하는 중 오류가 발생했습니다: {e}")

if __name__ == "__main__":
    main()