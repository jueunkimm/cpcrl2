import streamlit as st
import pandas as pd
from datetime import datetime

# 페이지 설정
st.set_page_config(
    page_title="세탁기 비교 프로그램",
    page_icon="🧺",
    layout="wide"
)

# 세션 스테이트 초기화
if 'products' not in st.session_state:
    st.session_state.products = []

# 타이틀
st.title("🧺 세탁기 가격 비교 프로그램")
st.markdown("---")

# 사이드바 - 제품 추가
with st.sidebar:
    st.header("📝 제품 정보 입력")
    
    with st.form("product_form"):
        rank = st.number_input("순위", min_value=1, max_value=100, value=len(st.session_state.products) + 1)
        product_name = st.text_input("제품명", placeholder="예: LG 트롬 세탁기 16kg")
        brand = st.selectbox("브랜드", ["LG", "삼성", "대우", "위니아", "하이얼", "기타"])
        price = st.number_input("가격 (원)", min_value=0, value=500000, step=10000)
        capacity = st.number_input("용량 (kg)", min_value=1, max_value=30, value=16)
        
        st.subheader("상세 스펙")
        washing_type = st.selectbox("세탁 방식", ["드럼", "통돌이", "트윈워시"])
        energy_rating = st.selectbox("에너지 효율", ["1등급", "2등급", "3등급", "4등급", "5등급"])
        rpm = st.number_input("탈수 RPM", min_value=0, value=1000, step=100)
        noise_level = st.number_input("소음 (dB)", min_value=0, value=40, step=1)
        
        features = st.multiselect(
            "주요 기능",
            ["AI 세탁", "스팀 살균", "자동 세제 투입", "인버터 모터", 
             "6모션", "터보샷", "애드워시", "건조 겸용"]
        )
        
        url = st.text_input("상품 URL (선택)", placeholder="https://www.coupang.com/...")
        notes = st.text_area("메모 (선택)", placeholder="할인 정보, 특이사항 등")
        
        submit_button = st.form_submit_button("제품 추가 ➕")
        
        if submit_button:
            if product_name:
                new_product = {
                    "순위": rank,
                    "제품명": product_name,
                    "브랜드": brand,
                    "가격": price,
                    "용량": capacity,
                    "세탁방식": washing_type,
                    "에너지효율": energy_rating,
                    "탈수RPM": rpm,
                    "소음": noise_level,
                    "주요기능": ", ".join(features) if features else "-",
                    "URL": url,
                    "메모": notes,
                    "등록일시": datetime.now().strftime("%Y-%m-%d %H:%M")
                }
                st.session_state.products.append(new_product)
                st.success(f"✅ {product_name} 추가 완료!")
                st.rerun()
            else:
                st.error("제품명을 입력해주세요!")
    
    st.markdown("---")
    
    # 전체 삭제 버튼
    if st.button("🗑️ 전체 삭제", type="secondary"):
        st.session_state.products = []
        st.rerun()

# 메인 화면
if len(st.session_state.products) == 0:
    st.info("👈 왼쪽 사이드바에서 제품 정보를 입력해주세요!")
else:
    # 탭 구성
    tab1, tab2, tab3, tab4 = st.tabs(["📊 전체 목록", "💰 가격 비교", "📈 스펙 비교", "💾 데이터 관리"])
    
    # 데이터프레임 생성
    df = pd.DataFrame(st.session_state.products)
    df = df.sort_values("순위")
    
    with tab1:
        st.subheader(f"등록된 제품: {len(st.session_state.products)}개")
        
        # 표시할 컬럼 선택
        display_cols = st.multiselect(
            "표시할 항목 선택",
            df.columns.tolist(),
            default=["순위", "제품명", "브랜드", "가격", "용량", "에너지효율", "주요기능"]
        )
        
        if display_cols:
            display_df = df[display_cols].copy()
            
            # 가격 포맷팅
            if "가격" in display_df.columns:
                display_df["가격"] = display_df["가격"].apply(lambda x: f"{x:,}원")
            
            st.dataframe(display_df, use_container_width=True, hide_index=True)
        
        # 개별 삭제 기능
        st.markdown("---")
        col1, col2 = st.columns([3, 1])
        with col1:
            delete_idx = st.selectbox(
                "삭제할 제품 선택",
                range(len(st.session_state.products)),
                format_func=lambda x: st.session_state.products[x]["제품명"]
            )
        with col2:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("선택 삭제 🗑️"):
                st.session_state.products.pop(delete_idx)
                st.success("삭제 완료!")
                st.rerun()
    
    with tab2:
        st.subheader("💰 가격 비교")
        
        # 가격 통계
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("최저가", f"{df['가격'].min():,}원")
        with col2:
            st.metric("최고가", f"{df['가격'].max():,}원")
        with col3:
            st.metric("평균가", f"{df['가격'].mean():,.0f}원")
        with col4:
            st.metric("가격차", f"{df['가격'].max() - df['가격'].min():,}원")
        
        st.markdown("---")
        
        # 가격 순 정렬
        price_df = df.sort_values("가격")[["순위", "제품명", "브랜드", "가격", "용량"]]
        price_df["가격"] = price_df["가격"].apply(lambda x: f"{x:,}원")
        
        st.dataframe(price_df, use_container_width=True, hide_index=True)
        
        # 가격 차트
        st.markdown("---")
        st.subheader("가격 분포")
        chart_data = df[["제품명", "가격"]].set_index("제품명")
        st.bar_chart(chart_data)
    
    with tab3:
        st.subheader("📈 스펙 비교")
        
        # 브랜드별 통계
        st.markdown("#### 브랜드별 분포")
        brand_counts = df["브랜드"].value_counts()
        col1, col2 = st.columns(2)
        with col1:
            st.dataframe(brand_counts, use_container_width=True)
        with col2:
            st.bar_chart(brand_counts)
        
        st.markdown("---")
        
        # 에너지 효율 분포
        st.markdown("#### 에너지 효율 등급")
        energy_counts = df["에너지효율"].value_counts()
        st.bar_chart(energy_counts)
        
        st.markdown("---")
        
        # 용량별 평균 가격
        st.markdown("#### 용량별 평균 가격")
        capacity_price = df.groupby("용량")["가격"].mean().sort_index()
        st.line_chart(capacity_price)
        
        st.markdown("---")
        
        # 상세 스펙 비교
        st.markdown("#### 상세 스펙 표")
        spec_df = df[["제품명", "브랜드", "용량", "세탁방식", "에너지효율", "탈수RPM", "소음"]]
        st.dataframe(spec_df, use_container_width=True, hide_index=True)
    
    with tab4:
        st.subheader("💾 데이터 내보내기")
        
        # CSV 다운로드
        csv = df.to_csv(index=False, encoding='utf-8-sig')
        st.download_button(
            label="📥 CSV 파일 다운로드",
            data=csv,
            file_name=f"세탁기_비교_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )
        
        st.markdown("---")
        
        # 엑셀 다운로드 (openpyxl 필요)
        try:
            from io import BytesIO
            output = BytesIO()
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name='세탁기비교')
            excel_data = output.getvalue()
            
            st.download_button(
                label="📥 Excel 파일 다운로드",
                data=excel_data,
                file_name=f"세탁기_비교_{datetime.now().strftime('%Y%m%d')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        except ImportError:
            st.info("Excel 다운로드 기능을 사용하려면 openpyxl 패키지가 필요합니다.")
        
        st.markdown("---")
        
        # 데이터 미리보기
        st.subheader("현재 저장된 데이터")
        st.json(st.session_state.products)

# 푸터
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: gray;'>
    <p>💡 팁: 쿠팡에서 제품 정보를 복사해서 왼쪽 폼에 붙여넣으세요!</p>
    <p>만든이: Claude AI | 2025</p>
</div>
""", unsafe_allow_html=True)
