import streamlit as st
import pandas as pd
import plotly.express as px
from data_loader import load_data

# 페이지 설정
st.set_page_config(page_title="🧾 국가 프로필", page_icon="🧾", layout="wide")

def main():
    st.title("🧾 국가별 GDP 프로필")
    st.markdown("특정 국가의 GDP 추이, 순위 변화, 점유율 등 자세한 프로필을 확인합니다.")

    try:
        df = load_data('gdp2015-2024.csv')
        countries = sorted(df['국가별'].unique())
        selected_country = st.selectbox(
            '🇰🇷 국가를 선택하세요',
            options=countries,
            index=countries.index('대한민국') if '대한민국' in countries else 0
        )

        country_df = df[df['국가별'] == selected_country].sort_values('시점')
        if country_df.empty:
            st.warning('선택한 국가의 데이터가 없습니다.')
            return

        st.subheader('📈 GDP 추이')
        fig = px.line(
            country_df,
            x='시점',
            y='데이터',
            markers=True,
            title=f'{selected_country}의 연도별 GDP 추이',
            labels={'시점': '연도', '데이터': 'GDP (USD)'},
            template='plotly_white'
        )
        fig.update_layout(font_family='AppleGothic')
        st.plotly_chart(fig, use_container_width=True)

        st.write('---')
        st.subheader('🏅 국가 순위 변화')
        rank_df = df[df['시점'].isin(country_df['시점'])].copy()
        rank_df['순위'] = rank_df.groupby('시점')['데이터'].rank(method='min', ascending=False)
        country_rank = rank_df[rank_df['국가별'] == selected_country][['시점', '데이터', '순위', '대륙']]

        fig_rank = px.line(
            country_rank,
            x='시점',
            y='순위',
            markers=True,
            title=f'{selected_country}의 연도별 GDP 순위 변화',
            labels={'시점': '연도', '순위': '순위'},
            template='plotly_white'
        )
        fig_rank.update_yaxes(autorange='reversed')
        fig_rank.update_layout(font_family='AppleGothic')
        st.plotly_chart(fig_rank, use_container_width=True)

        st.write('---')
        st.subheader('📊 주요 통계')
        first_gdp = country_df.iloc[0]['데이터']
        last_gdp = country_df.iloc[-1]['데이터']
        years = int(country_df['시점'].iloc[-1]) - int(country_df['시점'].iloc[0])
        cagr = ((last_gdp / first_gdp) ** (1 / years) - 1) * 100 if years > 0 else 0
        latest_rank = int(country_rank.iloc[-1]['순위'])
        continent = country_df.iloc[-1]['대륙']
        total_latest = df[df['시점'] == country_df['시점'].iloc[-1]]['데이터'].sum()
        global_share = last_gdp / total_latest * 100

        stats = pd.DataFrame([
            {
                '항목': '국가',
                '값': selected_country
            },
            {
                '항목': '소속 대륙',
                '값': continent
            },
            {
                '항목': '최초 GDP',
                '값': f"{first_gdp:,.0f}"
            },
            {
                '항목': '최신 GDP',
                '값': f"{last_gdp:,.0f}"
            },
            {
                '항목': '연평균 성장률',
                '값': f"{cagr:.2f}%"
            },
            {
                '항목': '최근 순위',
                '값': str(latest_rank)
            },
            {
                '항목': '전 세계 점유율',
                '값': f"{global_share:.2f}%"
            }
        ])

        st.dataframe(
            stats,
            use_container_width=True,
            column_config={
                '항목': st.column_config.TextColumn('항목'),
                '값': st.column_config.TextColumn('값')
            }
        )

        st.write('---')
        st.subheader('📑 연도별 프로필 데이터')
        st.dataframe(
            country_rank.rename(columns={'데이터': 'GDP'}),
            use_container_width=True,
            column_config={
                'GDP': st.column_config.NumberColumn('GDP (USD)', format='%,.0f'),
                '순위': st.column_config.NumberColumn('순위', format='%d'),
                '시점': st.column_config.TextColumn('연도'),
                '대륙': st.column_config.TextColumn('대륙')
            }
        )

    except Exception as e:
        st.error(f"데이터를 처리하는 중 오류가 발생했습니다: {e}")

if __name__ == '__main__':
    main()
