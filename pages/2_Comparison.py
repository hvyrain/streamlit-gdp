import streamlit as st
import pandas as pd
import plotly.express as px
from data_loader import load_data

# 페이지 설정
st.set_page_config(page_title="📈 국가별 비교", page_icon="📈", layout="wide")

def main():
    st.title("🌍 국가별 GDP 비교")
    st.markdown("선택한 국가들의 시계열 GDP 추이를 비교합니다.")

    try:
        # 데이터 로드
        df = load_data('gdp2015-2024.csv')

        # 1. 국가 선택 (멀티셀렉트)
        countries = sorted(df['국가별'].unique())
        selected_countries = st.multiselect(
            "🏙️ 비교할 국가를 선택하세요 (최소 1개 이상)",
            options=countries,
            default=['대한민국', '중국', '일본'] if '대한민국' in countries and '중국' in countries and '일본' in countries else [countries[0]] if countries else []
        )

        if not selected_countries:
            st.warning("비교할 국가를 선택해주세요.")
            return

        # 2. 선택된 국가의 데이터 필터링
        comparison_df = df[df['국가별'].isin(selected_countries)].copy()
        comparison_df = comparison_df.sort_values(by=['국가별', '시점'])

        # 3. 시계열 라인 차트
        st.subheader("📈 연도별 GDP 추이")
        
        fig = px.line(
            comparison_df,
            x='시점',
            y='데이터',
            color='국가별',
            markers=True,
            title="국가별 GDP 시계열 비교",
            labels={'시점': '연도', '데이터': 'GDP (USD)'},
            template="plotly_white"
        )

        fig.update_layout(font_family="AppleGothic")
        st.plotly_chart(fig, use_container_width=True)

        # 4. 상세 데이터 테이블
        st.write("---")
        st.subheader("📑 상세 데이터")
        
        display_df = comparison_df.sort_values(by=['국가별', '시점'])
        st.dataframe(
            display_df,
            use_container_width=True,
            column_config={
                "데이터": st.column_config.NumberColumn("GDP (USD)", format="%,.0f"),
                "시점": st.column_config.TextColumn("연도"),
                "국가별": st.column_config.TextColumn("국가"),
                "대륙": st.column_config.TextColumn("대륙")
            }
        )

        # 5. 통계 요약
        st.write("---")
        st.subheader("📊 통계 요약")
        
        stats = comparison_df.groupby('국가별')['데이터'].agg([
            ('최대 GDP', 'max'),
            ('최소 GDP', 'min'),
            ('평균 GDP', 'mean'),
            ('성장률', lambda x: ((x.iloc[-1] - x.iloc[0]) / x.iloc[0] * 100) if len(x) > 1 and x.iloc[0] > 0 else 0)
        ]).reset_index()
        
        st.dataframe(
            stats,
            use_container_width=True,
            column_config={
                "최대 GDP": st.column_config.NumberColumn("최대 GDP (USD)", format="%,.0f"),
                "최소 GDP": st.column_config.NumberColumn("최소 GDP (USD)", format="%,.0f"),
                "평균 GDP": st.column_config.NumberColumn("평균 GDP (USD)", format="%,.0f"),
                "성장률": st.column_config.NumberColumn("성장률 (%)", format="%.2f%%"),
                "국가별": st.column_config.TextColumn("국가")
            }
        )

    except Exception as e:
        st.error(f"데이터를 처리하는 중 오류가 발생했습니다: {e}")

if __name__ == "__main__":
    main()
