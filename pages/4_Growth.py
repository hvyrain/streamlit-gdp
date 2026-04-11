import streamlit as st
import pandas as pd
import plotly.express as px
from data_loader import load_data

# 페이지 설정
st.set_page_config(page_title="📊 GDP 성장률", page_icon="📊", layout="wide")

def main():
    st.title("📈 GDP 성장률 분석")
    st.markdown("선택한 국가들의 GDP 성장률과 누적 성장 추이를 비교합니다.")

    try:
        df = load_data('gdp2015-2024.csv')
        years = sorted(df['시점'].unique())

        # 국가 선택
        countries = sorted(df['국가별'].unique())
        selected_countries = st.multiselect(
            "🇰🇷 비교할 국가를 선택하세요", 
            options=countries,
            default=['대한민국', '중국', '일본'] if set(['대한민국', '중국', '일본']).issubset(countries) else countries[:3]
        )

        if not selected_countries:
            st.warning("국가를 최소 한 개 이상 선택해주세요.")
            return

        # 기간 선택
        selected_range = st.select_slider(
            "📅 분석할 연도 범위를 선택하세요",
            options=years,
            value=(min(years), max(years))
        )
        start_year, end_year = selected_range

        # 필터링
        range_df = df[(df['시점'] >= start_year) & (df['시점'] <= end_year) & (df['국가별'].isin(selected_countries))]
        range_df = range_df.sort_values(['국가별', '시점'])

        if range_df.empty:
            st.warning("선택한 국가와 기간에 데이터가 없습니다.")
            return

        st.subheader("📊 연도별 GDP 성장률")
        growth_df = range_df.copy()
        growth_df['전년대비 성장률'] = growth_df.groupby('국가별')['데이터'].pct_change() * 100
        fig_growth = px.line(
            growth_df,
            x='시점',
            y='전년대비 성장률',
            color='국가별',
            markers=True,
            title=f"{start_year}년부터 {end_year}년까지 국가별 전년 대비 성장률",
            labels={'시점': '연도', '전년대비 성장률': '성장률 (%)'},
            template='plotly_white'
        )
        fig_growth.update_layout(font_family='AppleGothic')
        st.plotly_chart(fig_growth, use_container_width=True)

        st.write('---')
        st.subheader("📈 누적 성장률 (기준 연도 대비)")
        base_df = range_df[range_df['시점'] == start_year][['국가별', '데이터']].rename(columns={'데이터': '기준 GDP'})
        cumulative_df = range_df.merge(base_df, on='국가별', how='left')
        cumulative_df['누적 성장률'] = ((cumulative_df['데이터'] - cumulative_df['기준 GDP']) / cumulative_df['기준 GDP']) * 100

        fig_cumulative = px.line(
            cumulative_df,
            x='시점',
            y='누적 성장률',
            color='국가별',
            markers=True,
            title=f"{start_year}년 대비 누적 성장률",
            labels={'시점': '연도', '누적 성장률': '누적 성장률 (%)'},
            template='plotly_white'
        )
        fig_cumulative.update_layout(font_family='AppleGothic')
        st.plotly_chart(fig_cumulative, use_container_width=True)

        st.write('---')
        st.subheader('📑 성장 통계 요약')
        summary = range_df.groupby('국가별')['데이터'].agg([
            ('시작 GDP', 'first'),
            ('종료 GDP', 'last'),
            ('평균 GDP', 'mean')
        ]).reset_index()
        summary['총 성장률'] = ((summary['종료 GDP'] - summary['시작 GDP']) / summary['시작 GDP']) * 100
        summary['연평균 성장률'] = ((summary['종료 GDP'] / summary['시작 GDP']) ** (1 / (end_year - start_year)) - 1) * 100

        st.dataframe(
            summary,
            use_container_width=True,
            column_config={
                '국가별': st.column_config.TextColumn('국가'),
                '시작 GDP': st.column_config.NumberColumn('시작 GDP (USD)', format='%,.0f'),
                '종료 GDP': st.column_config.NumberColumn('종료 GDP (USD)', format='%,.0f'),
                '평균 GDP': st.column_config.NumberColumn('평균 GDP (USD)', format='%,.0f'),
                '총 성장률': st.column_config.NumberColumn('총 성장률 (%)', format='%.2f%%'),
                '연평균 성장률': st.column_config.NumberColumn('연평균 성장률 (%)', format='%.2f%%')
            }
        )

    except Exception as e:
        st.error(f"데이터를 처리하는 중 오류가 발생했습니다: {e}")

if __name__ == '__main__':
    main()
