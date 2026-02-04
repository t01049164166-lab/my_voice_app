import streamlit as st
from audio_recorder_streamlit import audio_recorder
import speech_recognition as sr
from io import BytesIO

# 1. 앱 페이지 설정 (브라우저 탭 이름과 아이콘)
st.set_page_config(page_title="나만의 수동 음성메모", page_icon="🎙️")

st.title("🎙️ 수동 제어 음성 메모장")
st.write("---")

# 사용 방법 안내
st.info("""
**사용 방법:**
1. 아래 마이크 아이콘을 누르면 녹음이 시작됩니다.
2. 할 말을 다 한 뒤, **반드시 마이크 아이콘을 다시 눌러야** 녹음이 종료되고 변환이 시작됩니다.
3. 중간에 말을 멈춰도 끊기지 않으니 안심하세요!
""")

# 2. 음성 녹음 UI (수동 종료 설정)
audio_bytes = audio_recorder(
    text="클릭하여 시작/종료",
    recording_color="#e74c3c",   # 녹음 중일 때 빨간색
    neutral_color="#95a5a6",     # 대기 중일 때 회색
    icon_size="3x",
    pause_threshold=600.0,       # 10분 동안 조용해도 자동으로 안 끊기게 설정
)

# 3. 녹음이 완료(버튼 재클릭)되어 데이터가 들어온 경우
if audio_bytes:
    # 녹음된 소리 미리듣기
    st.audio(audio_bytes, format="audio/wav")
    
    # 음성 인식을 위한 처리
    r = sr.Recognizer()
    audio_file = BytesIO(audio_bytes)
    with sr.AudioFile(audio_file) as source:
        audio = r.record(source)
    
    try:
        with st.spinner("AI가 글자로 바꾸는 중... 잠시만 기다려주세요."):
            # 구글 무료 음성인식 엔진 사용
            text = r.recognize_google(audio, language='ko-KR')
            
            st.success("✅ 변환에 성공했습니다!")
            
            # 결과 표시 및 직접 수정 가능하게 만들기
            final_text = st.text_area("인식된 내용 (수정 가능):", value=text, height=200)
            
            # 저장 버튼들 (한 줄에 배치)
            col1, col2 = st.columns(2)
            with col1:
                st.download_button(
                    label="📂 텍스트 파일로 저장",
                    data=final_text,
                    file_name="memo.txt",
                    mime="text/plain"
                )
            with col2:
                if st.button("🗑️ 화면 새로고침"):
                    st.rerun()
            
    except sr.UnknownValueError:
        st.error("⚠️ 음성을 정확히 인식하지 못했습니다. 다시 녹음해 주세요.")
    except Exception as e:
        st.error(f"⚠️ 오류 발생: {e}")

st.write("---")
st.caption("작성된 메모는 브라우저를 닫기 전까지 유지되거나 파일로 저장할 수 있습니다.")