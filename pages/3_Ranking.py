import streamlit as st
import pandas as pd
import plotly.express as px
from data_loader import load_data

# 페이지 설정
st.set_page_config(page_title="🏆 GDP 순위", page_icon="🏆", layout="wide")

def main():
    st.title("🏆 GDP 순위")
    st.markdown("선택한 연도의 상위/하위 국가들의 GDP 순위를 확인합니다.")

    try:
        # 데이터 로드
        df = load_data('gdp2015-2024.csv')

        # 1. 연도 선택
        years = sorted(df['시점'].unique())
        selected_year = st.select_slider(
            "📅 분석 연도를 선택하세요",
            options=years,
            value=max(years)
        )

        # 해당 연도 데이터 필터링
        year_df = df[df['시점'] == selected_year].copy()

        # 2. 대륙별 필터
        continents = sorted(df['대륙'].dropna().unique())
        selected_continent = st.selectbox(
            "🌍 대륙을 선택하세요 (전체 보기 또는 특정 대륙)",
            options=['전체'] + continents,
            index=0
        )

        if selected_continent != '전체':
            year_df = year_df[year_df['대륙'] == selected_continent]

        # 3. 상위/하위 N개 선택
        col1, col2 = st.columns(2)
        with col1:
            ranking_type = st.radio(
                "📊 순위 유형",
                ('상위 N개', '하위 N개'),
                horizontal=True
            )
        with col2:
            n_countries = st.slider(
                "표시 국가 수",
                min_value=1,
                max_value=min(20, len(year_df)),
                value=min(10, len(year_df))
            )

        # 4. 데이터 정렬 및 필터링
        year_df_sorted = year_df.sort_values(by='데이터', ascending=(ranking_type == '하위 N개'))
        ranking_df = year_df_sorted.head(n_countries).copy()
        
        # 순위 추가
        ranking_df = ranking_df.sort_values(by='데이터', ascending=False).reset_index(drop=True)
        ranking_df.insert(0, '순위', range(1, len(ranking_df) + 1))

        # 5. 바 차트 시각화
        st.subheader(f"📈 {selected_year}년 GDP {'상위' if ranking_type == '상위 N개' else '하위'} {n_countries}개 국가")
        
        # 차트용 데이터 (역순으로 정렬)
        chart_df = ranking_df.sort_values(by='데이터', ascending=True)
        
        fig = px.bar(
            chart_df,
            x='데이터',
            y='국가별',
            orientation='h',
            color='대륙',
            title=f"{selected_year}년 GDP {'상위' if ranking_type == '상위 N개' else '하위'} {n_countries}개 국가",
            labels={'데이터': 'GDP (USD)', '국가별': '국가'},
            template="plotly_white"
        )

        fig.update_layout(font_family="AppleGothic")
        st.plotly_chart(fig, use_container_width=True)

        # 6. 순위 테이블
        st.write("---")
        st.subheader("🏅 상세 순위")
        
        display_df = ranking_df[['순위', '국가별', '대륙', '데이터']].copy()
        st.dataframe(
            display_df,
            use_container_width=True,
            column_config={
                "순위": st.column_config.NumberColumn("순위", format="%d"),
                "데이터": st.column_config.NumberColumn("GDP (USD)", format="%,.0f"),
                "국가별": st.column_config.TextColumn("국가"),
                "대륙": st.column_config.TextColumn("대륙")
            },
            hide_index=True
        )

        # 7. 통계 요약
        st.write("---")
        st.subheader("📊 통계 요약")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("총 GDP", f"${ranking_df['데이터'].sum():,.0f}")
        
        with col2:
            st.metric("평균 GDP", f"${ranking_df['데이터'].mean():,.0f}")
        
        with col3:
            st.metric("최고 GDP", f"${ranking_df['데이터'].max():,.0f}")
        
        with col4:
            st.metric("최저 GDP", f"${ranking_df['데이터'].min():,.0f}")

    except Exception as e:
        st.error(f"데이터를 처리하는 중 오류가 발생했습니다: {e}")

if __name__ == "__main__":
    main()
