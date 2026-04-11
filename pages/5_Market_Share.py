import streamlit as st
import pandas as pd
import plotly.express as px
from data_loader import load_data

# 페이지 설정
st.set_page_config(page_title="🧩 시장 점유율", page_icon="🧩", layout="wide")

def main():
    st.title("🧩 GDP 시장 점유율 분석")
    st.markdown("대륙과 국가별 GDP 점유율을 확인하고 연도별 변화를 분석합니다.")

    try:
        df = load_data('gdp2015-2024.csv')
        years = sorted(df['시점'].unique())
        selected_year = st.select_slider(
            "📅 분석할 연도를 선택하세요",
            options=years,
            value=max(years)
        )

        continents = sorted(df['대륙'].dropna().unique())
        selected_continent = st.selectbox(
            "🌍 대륙 필터",
            options=['전체'] + continents,
            index=0
        )

        year_df = df[df['시점'] == selected_year].copy()
        if selected_continent != '전체':
            year_df = year_df[year_df['대륙'] == selected_continent]

        if year_df.empty:
            st.warning('선택한 조건에 해당하는 데이터가 없습니다.')
            return

        st.subheader(f"📌 {selected_year}년 GDP 점유율")
        continent_share = year_df.groupby('대륙')['데이터'].sum().reset_index()
        continent_share['점유율'] = continent_share['데이터'] / continent_share['데이터'].sum() * 100

        fig_continent = px.pie(
            continent_share,
            values='데이터',
            names='대륙',
            title=f"{selected_year}년 대륙별 GDP 점유율",
            hole=0.4,
            template='plotly_white'
        )
        fig_continent.update_layout(font_family='AppleGothic')
        st.plotly_chart(fig_continent, use_container_width=True)

        st.write('---')
        st.subheader('📊 국가별 점유율')
        country_share = year_df.copy()
        country_share['점유율'] = country_share['데이터'] / country_share['데이터'].sum() * 100
        country_share = country_share.sort_values('데이터', ascending=False).head(20)

        fig_country = px.bar(
            country_share,
            x='점유율',
            y='국가별',
            orientation='h',
            color='대륙',
            title=f"{selected_year}년 국가별 GDP 점유율 상위 20",
            labels={'점유율': '점유율 (%)', '국가별': '국가'},
            template='plotly_white'
        )
        fig_country.update_layout(font_family='AppleGothic')
        st.plotly_chart(fig_country, use_container_width=True)

        st.write('---')
        st.subheader('📈 연도별 시장 점유율 변화')
        selected_continents = st.multiselect(
            '비교할 대륙을 선택하세요',
            options=continents,
            default=continents[:3]
        )

        trend_df = df[df['대륙'].isin(selected_continents)].copy()
        continent_year = trend_df.groupby(['시점', '대륙'])['데이터'].sum().reset_index()
        total_year = trend_df.groupby('시점')['데이터'].sum().reset_index().rename(columns={'데이터': '전체 GDP'})
        continent_year = continent_year.merge(total_year, on='시점')
        continent_year['점유율'] = continent_year['데이터'] / continent_year['전체 GDP'] * 100

        fig_trend = px.line(
            continent_year,
            x='시점',
            y='점유율',
            color='대륙',
            markers=True,
            title='선택한 대륙들의 연도별 GDP 점유율 변화',
            labels={'시점': '연도', '점유율': '점유율 (%)'},
            template='plotly_white'
        )
        fig_trend.update_layout(font_family='AppleGothic')
        st.plotly_chart(fig_trend, use_container_width=True)

        st.write('---')
        st.subheader('📑 점유율 데이터')
        st.dataframe(
            country_share[['국가별', '대륙', '데이터', '점유율']].rename(columns={'데이터': 'GDP'}),
            use_container_width=True,
            column_config={
                'GDP': st.column_config.NumberColumn('GDP (USD)', format='%,.0f'),
                '점유율': st.column_config.NumberColumn('점유율 (%)', format='%.2f%%'),
                '국가별': st.column_config.TextColumn('국가'),
                '대륙': st.column_config.TextColumn('대륙')
            }
        )

    except Exception as e:
        st.error(f"데이터를 처리하는 중 오류가 발생했습니다: {e}")

if __name__ == '__main__':
    main()
