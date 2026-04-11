import streamlit as st
import pandas as pd
import plotly.express as px
from data_loader import load_data

# 페이지 설정
st.set_page_config(page_title="📉 대륙 동향", page_icon="📉", layout="wide")

def main():
    st.title("🌐 대륙별 GDP 동향 분석")
    st.markdown("대륙 간 GDP 추세와 경제 격차 변화를 한눈에 확인합니다.")

    try:
        df = load_data('gdp2015-2024.csv')
        years = sorted(df['시점'].unique())
        start_year, end_year = st.select_slider(
            '📅 분석할 연도 범위를 선택하세요',
            options=years,
            value=(min(years), max(years))
        )

        trend_df = df[(df['시점'] >= start_year) & (df['시점'] <= end_year)].copy()
        continent_total = trend_df.groupby(['시점', '대륙'])['데이터'].sum().reset_index()

        st.subheader('📈 대륙별 GDP 추이')
        fig = px.line(
            continent_total,
            x='시점',
            y='데이터',
            color='대륙',
            markers=True,
            title=f'{start_year}년부터 {end_year}년까지 대륙별 GDP 추이',
            labels={'시점': '연도', '데이터': 'GDP (USD)'},
            template='plotly_white'
        )
        fig.update_layout(font_family='AppleGothic')
        st.plotly_chart(fig, use_container_width=True)

        st.write('---')
        st.subheader('📊 대륙 간 경제 격차')
        pivot = continent_total.pivot(index='시점', columns='대륙', values='데이터').fillna(0)
        pivot['총합'] = pivot.sum(axis=1)
        pivot['최대/최소 비율'] = pivot.max(axis=1) / pivot.min(axis=1).replace(0, pd.NA)
        pivot['표준편차'] = pivot.drop(columns='총합').std(axis=1)
        disparity_df = pivot[['최대/최소 비율', '표준편차']].reset_index()

        fig_gap = px.line(
            disparity_df,
            x='시점',
            y=['최대/최소 비율', '표준편차'],
            markers=True,
            title='대륙 간 GDP 격차 지표 변화',
            labels={'value': '지표 값', '시점': '연도', 'variable': '지표'},
            template='plotly_white'
        )
        fig_gap.update_layout(font_family='AppleGothic')
        st.plotly_chart(fig_gap, use_container_width=True)

        st.write('---')
        st.subheader('📈 대륙별 GDP 점유율 변화')
        total_by_year = continent_total.groupby('시점')['데이터'].sum().reset_index().rename(columns={'데이터': '전체 GDP'})
        share_df = continent_total.merge(total_by_year, on='시점')
        share_df['점유율'] = share_df['데이터'] / share_df['전체 GDP'] * 100

        fig_share = px.area(
            share_df,
            x='시점',
            y='점유율',
            color='대륙',
            title='연도별 대륙 GDP 점유율 변화',
            labels={'시점': '연도', '점유율': '점유율 (%)'},
            template='plotly_white'
        )
        fig_share.update_layout(font_family='AppleGothic')
        st.plotly_chart(fig_share, use_container_width=True)

        st.write('---')
        st.subheader('📑 동향 데이터 요약')
        st.dataframe(
            disparity_df,
            use_container_width=True,
            column_config={
                '최대/최소 비율': st.column_config.NumberColumn('최대/최소 비율', format='%.2f'),
                '표준편차': st.column_config.NumberColumn('표준편차', format='%.0f'),
                '시점': st.column_config.TextColumn('연도')
            }
        )

    except Exception as e:
        st.error(f"데이터를 처리하는 중 오류가 발생했습니다: {e}")

if __name__ == '__main__':
    main()
