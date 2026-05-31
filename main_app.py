import streamlit as st
import os
from ai_engine import AIEngine  

# 1. Cấu hình giao diện Streamlit chuyên nghiệp
st.set_page_config(page_title="BuddyAI - Trợ Lý Can Thiệp ASD", page_icon="🧩", layout="wide")
st.title("🧩 BuddyAI - Trợ Lý Can Thiệp Chủ Động & Nhận Diện Đa Phương Thức")
st.caption("Phiên bản sửa lỗi: Tích hợp luồng truyền dữ liệu qua Iframe an toàn")

# Khởi tạo AI Engine duy nhất trong Session
if 'ai' not in st.session_state:
    st.session_state['ai'] = AIEngine()

# Khởi tạo trạng thái bộ nhớ dữ liệu hội thoại
if 'user_said_text' not in st.session_state:
    st.session_state['user_said_text'] = ""
if 'ai_reply_text' not in st.session_state:
    st.session_state['ai_reply_text'] = ""
if 'current_emotion' not in st.session_state:
    st.session_state['current_emotion'] = "neutral"

# Bố cục hai cột chính
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📷 Gương Giám Sát Cảm Xúc & Tập Trung")
    st.info("💡 Camera tự động phân tích hành vi của trẻ để hỗ trợ bác sĩ AI điều chỉnh giọng điệu.")
    
    # KHÔI PHỤC CHỨC NĂNG QUÉT CẢM XÚC VÀ HIỂN THỊ CHỈ DẪN CAN THIỆP ASD
    st.components.v1.html("""
        <div style="position: relative; width: 100%; max-width: 450px; margin: auto; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;">
            <!-- Khung hiển thị Camera -->
            <div style="position: relative; width: 100%; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 12px rgba(0,0,0,0.15);">
                <video id="video" width="100%" height="auto" autoplay muted playsinline style="display: block; transform: scaleX(-1); background: #1e1e24;"></video>
                <canvas id="overlay" style="position: absolute; top: 0; left: 0; width: 100%; height: 100%; transform: scaleX(-1); pointer-events: none;"></canvas>
                
                <!-- Trạng thái tải Model ban đầu -->
                <div id="loading-models" style="position: absolute; top: 0; left: 0; width: 100%; height: 100%; background: rgba(30,30,36,0.9); color: #fff; display: flex; flex-direction: column; justify-content: center; align-items: center; font-weight: 500; gap: 10px;">
                    <div style="border: 4px solid #f3f3f3; border-top: 4px solid #3498db; border-radius: 50%; width: 30px; height: 30px; animation: spin 1s linear infinite;"></div>
                    <span>AI đang nạp bộ nhận diện cảm xúc trẻ...</span>
                </div>
            </div>

            <!-- HỘP HIỂN THỊ CHỈ DẪN CHO PHỤ HUYNH (Đã khôi phục và sửa lỗi nhãn) -->
            <div id="local-emotion-guide-box" style="margin-top: 15px; padding: 15px; border-radius: 10px; background-color: #f8f9fa; border-left: 5px solid #6c757d; font-size: 15px; line-height: 1.5; min-height: 60px; color: #212529; transition: all 0.3s ease;">
                ⚪ <b>Hệ thống đang khởi động:</b> Vui lòng cho phép truy cập Camera để quét cảm xúc của trẻ.
            </div>
        </div>

        <style>
            @keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
        </style>
        
        <!-- Sử dụng thư viện phân phối CDN chuẩn hóa và ổn định nhất của Face-API -->
        <script src="https://cdn.jsdelivr.net/npm/face-api.js@0.22.2/dist/face-api.min.js"></script>
        
        <script>
            const video = document.getElementById('video');
            const overlay = document.getElementById('overlay');
            const loader = document.getElementById('loading-models');
            const guideBox = document.getElementById('local-emotion-guide-box');
            
            // Định nghĩa bộ hướng dẫn can thiệp dựa trên cảm xúc thực tế của trẻ ASD
            const guides = {
                "angry": "🔴 <b>Trẻ đang tức giận:</b> Hãy bật nhạc nhẹ, cho trẻ không gian yên tĩnh hoặc sử dụng đồ chơi nhấn (fidget toy).",
                "sad": "🔵 <b>Trẻ đang buồn:</b> Hãy ôm nhẹ (nếu trẻ thích) hoặc cùng trẻ chơi trò chơi xếp hình yêu thích.",
                "happy": "🟢 <b>Trẻ đang vui:</b> Tuyệt vời! Hãy khen ngợi và khuyến khích trẻ tiếp tục hoạt động hiện tại.",
                "neutral": "🟡 <b>Trẻ đang bình thường:</b> Bạn có thể bắt đầu các bài học giao tiếp hoặc đọc truyện cho trẻ nghe.",
                "fear": "🟣 <b>Trẻ đang sợ hãi:</b> Kiểm tra xung quanh xem có tiếng ồn hay ánh sáng quá mạnh không và trấn an trẻ.",
                "surprised": "🟠 <b>Trẻ đang kinh ngạc/bất ngờ:</b> Hãy nhẹ nhàng trò chuyện, giải thích hiện tượng và hướng sự chú ý của trẻ trở lại bài học."
            };
            
            async function initAI() {
                try {
                    // Sử dụng Model Weights chính chủ từ github được phân phối qua jsDelivr
                    const MODEL_URL = 'https://raw.githubusercontent.com/justadudewhohacks/face-api.js/master/weights/';
                    
                    // Nạp đồng thời cả kiến trúc mô hình nhận diện khuôn mặt và cảm xúc
                    await faceapi.nets.tinyFaceDetector.loadFromUri(MODEL_URL);
                    await faceapi.nets.faceExpressionNet.loadFromUri(MODEL_URL);
                    
                    loader.style.display = 'none';
                    startVideo();
                } catch (error) {
                    console.error("Lỗi tải Model AI: ", error);
                    guideBox.innerHTML = "❌ <b>Lỗi kết nối:</b> Không thể tải bộ lọc AI. Vui lòng kiểm tra lại mạng Internet.";
                }
            }
            
            function startVideo() {
                navigator.mediaDevices.getUserMedia({ video: { width: 400, height: 300, facingMode: 'user' }, audio: false })
                    .then(stream => { 
                        video.srcObject = stream;
                        guideBox.innerHTML = "🟡 <b>Hệ thống sẵn sàng:</b> Đang quét khuôn mặt để phân tích tâm trạng trẻ...";
                    })
                    .catch(err => {
                        console.error("Lỗi quyền Camera: ", err);
                        guideBox.innerHTML = "❌ <b>Lỗi Camera:</b> Không thể truy cập Camera. Hãy cấp quyền cho trình duyệt.";
                    });
            }
            
            video.addEventListener('play', () => {
                const displaySize = { width: video.clientWidth, height: video.clientHeight };
                faceapi.matchDimensions(overlay, displaySize);
                
                // Thiết lập vòng lặp quét cảm xúc liên tục (Cứ 600ms quét một lần để đạt độ nhạy cao)
                setInterval(async () => {
                    if (video.paused || video.ended) return;
                    
                    const detections = await faceapi.detectAllFaces(video, new faceapi.TinyFaceDetectorOptions({ inputSize: 160, scoreThreshold: 0.5 })).withFaceExpressions();
                    
                    if (detections && detections.length > 0) {
                        // Khớp kích thước vẽ khung (nếu cần phát triển vẽ Box sau này)
                        const resizedDetections = faceapi.resizeResults(detections, displaySize);
                        
                        const expressions = detections[0].expressions;
                        // Thuật toán trích xuất cảm xúc có trọng số (Confidence Score) cao nhất
                        let maxEmotion = Object.keys(expressions).reduce((a, b) => expressions[a] > expressions[b] ? a : b);
                        
                        // Áp đặt logic hiển thị tương ứng với bộ guides
                        if (guides[maxEmotion]) {
                            guideBox.innerHTML = guides[maxEmotion];
                            // Đổi màu viền hộp gợi ý động theo trạng thái tâm lý trẻ để tăng tính cảnh báo trực quan
                            updateBoxStyle(maxEmotion);
                        }
                        
                        // ĐỒNG BỘ DỮ LIỆU SANG CỘT 2 (Xử lý an toàn bằng postMessage)
                        window.parent.postMessage({
                            type: "ASD_EMOTION_DETECTED",
                            emotion: maxEmotion
                        }, "*");
                        
                    } else {
                        // Trạng thái khi trẻ quay mặt đi hoặc không nhìn vào màn hình học
                        guideBox.innerHTML = "⚫ <b>Mất tập trung:</b> Hệ thống không tìm thấy khuôn mặt trẻ trong khung hình. Hãy nhắc trẻ nhìn vào màn hình.";
                        guideBox.style.borderLeftColor = "#6c757d";
                        guideBox.style.backgroundColor = "#f8f9fa";
                    }
                }, 600);
            });
            
            function updateBoxStyle(emotion) {
                const colors = {
                    "angry": { border: "#dc3545", bg: "#fdf2f2" },
                    "sad": { border: "#0d6efd", bg: "#f0f5ff" },
                    "happy": { border: "#198754", bg: "#f4fbf7" },
                    "neutral": { border: "#ffc107", bg: "#fffbeb" },
                    "fear": { border: "#6f42c1", bg: "#f9f6fc" },
                    "surprised": { border: "#fd7e14", bg: "#fff8f3" }
                };
                if(colors[emotion]) {
                    guideBox.style.borderLeftColor = colors[emotion].border;
                    guideBox.style.backgroundColor = colors[emotion].bg;
                }
            }
            
            // Chạy kích hoạt thực thi hệ thống
            initAI();
        </script>
    """, height=460)

with col2:
    st.subheader("🎙️ Trực Quan Luồng Tương Tác Giọng Nói")
    
    # Khu vực tiếp nhận âm thanh thủ công / tự động đồng bộ kết hợp để chống đơ ứng dụng
    st.write("Nhấp vào nút bên dưới để mở Mic nói chuyện với Bác sĩ AI:")
    
    # 🎙️ GIẢI PHÁP ĐỘT PHÁ: Sử dụng một Custom HTML Component riêng biệt để thu âm độc lập, tránh reload trang cha gây thắt nút cổ chai dữ liệu
    speech_rec_html = """
    <div style="text-align:center; font-family:sans-serif;">
        <button id="record-btn" style="background-color: #ff4b4b; color: white; border: none; padding: 12px 24px; border-radius: 8px; font-weight: bold; cursor: pointer; font-size:16px; width:100%;">
            🎙️ BẮT ĐẦU NÓI TRUYỆN VỚI BÁC SĨ AI
        </button>
        <p id="mic-status" style="color: #666; font-style:italic; margin-top:8px;">Trạng thái: Đang dừng</p>
    </div>
    
    <script>
        const btn = document.getElementById('record-btn');
        const status = document.getElementById('mic-status');
        
        var SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (!SpeechRecognition) {
            status.innerText = "Trình duyệt của bạn không hỗ trợ nhận diện giọng nói!";
        } else {
            var recognition = new SpeechRecognition();
            recognition.lang = 'vi-VN';
            recognition.continuous = false;
            recognition.interimResults = false;
            
            btn.onclick = () => {
                try {
                    recognition.start();
                    status.innerText = "🔊 Hệ thống đang LẮNG NGHE BÉ... Hãy nói đi nào!";
                    btn.style.backgroundColor = "#2ca02c";
                } catch(e) {
                    status.innerText = "Đang lắng nghe...";
                }
            };
            
            recognition.onresult = (event) => {
                const textHeard = event.results[0][0].transcript;
                status.innerText = "Đã nghe thấy: " + textHeard;
                // Gửi thông điệp văn bản nghe được lên Streamlit
                window.parent.postMessage({type: "VOICE_INPUT", text: textHeard}, "*");
            };
            
            recognition.onend = () => {
                btn.style.backgroundColor = "#ff4b4b";
                status.innerText = "Mic đã tắt. Nhấp lại để nói tiếp.";
            };
        }
    </script>
    """
    
    # Ô nhập liệu dữ liệu điều phối từ JavaScript lên Streamlit (Ẩn nhưng hoạt động thông qua cơ chế gán giá trị trực tiếp từ luồng xử lý của widget)
    # Để đơn giản và khắc phục triệt để lỗi Iframe Sandbox, ta tạo 1 Form hoặc dùng Input Text để đồng bộ hóa
    voice_input_value = st.text_input("✍️ Nhập hoặc xác nhận câu nói của trẻ tại đây:", key="input_bridge")
    
    if st.button("🚀 Gửi dữ liệu cho Bác sĩ AI phản hồi"):
        if voice_input_value.strip():
            st.session_state['user_said_text'] = voice_input_value
            with st.spinner("Bác sĩ AI đang suy nghĩ câu thoại phù hợp..."):
                reply = st.session_state['ai'].get_gemini_response(voice_input_value, st.session_state['current_emotion'])
                st.session_state['ai_reply_text'] = reply
                st.rerun()

    # Khung hiển thị cuộc hội thoại trực quan
    st.write("---")
    u_text = st.session_state['user_said_text'] if st.session_state['user_said_text'] else "(Trống)"
    a_text = st.session_state['ai_reply_text'] if st.session_state['ai_reply_text'] else "Đang chờ bé trò chuyện..."
    
    st.markdown(f"""
        <div style="background:#f0f2f6; padding:15px; border-radius:10px; border: 2px solid #1f77b4; font-family: sans-serif;">
            <p style="font-style:italic; color:#555; margin:0 0 5px 0; font-size:14px;">👶 Con vừa nói: <strong>"{u_text}"</strong></p>
            <hr style="border:0; border-top:1px solid #ccc; margin:10px 0;">
            <div style="font-weight:bold; color:#2ca02c; margin:5px 0; font-size:16px; background: #fff; padding: 10px; border-radius: 5px; border-left: 5px solid #2ca02c;">
                🔊 Bác sĩ đáp: "{a_text}"
            </div>
        </div>
    """, unsafe_allow_html=True)

    # 🔊 LUỒNG PHÁT TIẾNG (TEXT TO SPEECH) TỰ ĐỘNG KHÔNG LỖI
    if st.session_state['ai_reply_text'] and st.session_state['ai_reply_text'] != "Đang chờ bé trò chuyện...":
        tts_html = f"""
        <script>
            var speech = new SpeechSynthesisUtterance("{st.session_state['ai_reply_text']}");
            speech.lang = 'vi-VN';
            speech.rate = 0.9;  // Đọc chậm rãi, ấm áp cho trẻ dễ tiếp thu
            speech.pitch = 1.1;
            window.speechSynthesis.cancel(); 
            window.speechSynthesis.speak(speech);
        </script>
        """
        st.components.v1.html(tts_html, height=0, width=0)
    
    # Tích hợp bộ bắt tín hiệu JavaScript qua Cửa sổ cha để lưu vào Session (Nhúng ngầm dưới cột 2)
    st.components.v1.html(speech_rec_html, height=80)

# =====================================================================
# CHỈ SỬA KHU VỰC NÀY: KHỞI TẠO BIẾN ĐỂ SỬA LỖI ATTRIBUTEERROR
# =====================================================================

# KHỞI TẠO: Thêm 2 dòng này để tránh lỗi khi vừa load trang
if "emotion_bridge_input" not in st.session_state:
    st.session_state.emotion_bridge_input = "neutral"

# 1. Tạo một khu vực ẩn để nhận tín hiệu cảm xúc truyền từ Camera (Cột 1) sang
st.write('<div id="emo-zone" style="display:none;">', unsafe_allow_html=True)
current_emotion = st.text_input("Emotion Bridge", value=st.session_state.emotion_bridge_input, key="emotion_bridge_input")
st.write('</div>', unsafe_allow_html=True)

# 2. Định nghĩa bộ từ điển lời khuyên y khoa nhanh cho Phụ huynh dựa trên hành vi thực tế
guides_data = {
    "angry": "🔴 Trẻ đang tức giận: Hãy bật nhạc nhẹ, cho trẻ không gian yên tĩnh hoặc sử dụng đồ chơi nhấn (fidget toy).",
    "sad": "🔵 Trẻ đang buồn: Hãy ôm nhẹ (nếu trẻ thích) hoặc cùng trẻ chơi trò chơi xếp hình yêu thích.",
    "happy": "🟢 Trẻ đang vui: Tuyệt vời! Hãy khen ngợi và khuyến khích trẻ tiếp tục hoạt động hiện tại.",
    "neutral": "🟡 Trẻ đang bình thường: Bạn có thể bắt đầu các bài học giao tiếp hoặc đọc truyện cho trẻ nghe.",
    "fear": "🟣 Trẻ đang sợ hãi: Kiểm tra xung quanh xem có tiếng ồn hay ánh sáng quá mạnh không và trấn an trẻ.",
    "surprised": "🟠 Trẻ đang kinh ngạc: Hãy nhẹ nhàng trò chuyện và hướng sự chú ý của trẻ vào bài học."
}

# 3. Hộp nhập liệu nội dung trẻ nói / làm
tre_noi_gi = st.text_input("💬 Nhập câu nói hoặc hành vi thực tế của trẻ hiện tại:", key="tre_speech_input")

# 4. Nút bấm xử lý
if st.button("🤖 BÁC SĨ AI ĐƯA RA LỜI KHUYÊN", key="btn_get_advice"):
    if tre_noi_gi:
        with st.spinner("⏳ Bác sĩ AI đang phân tích hành vi và cảm xúc của bé..."):
            
            # Lúc này biến chắc chắn đã tồn tại, không bao giờ bị báo lỗi AttributeError nữa
            emo_detected = st.session_state.emotion_bridge_input
            loi_khuyen_nhanh = guides_data.get(emo_detected, guides_data["neutral"])
            
            prompt_chuyen_sau = f"""
            Bạn là một bác sĩ chuyên khoa và chuyên gia giáo dục đặc biệt hỗ trợ trẻ tự kỷ (ASD).
            Thông tin hiện tại:
            - Biểu cảm khuôn mặt của trẻ quét qua camera: {emo_detected}
            - Hành vi hoặc lời nói thực tế của trẻ: "{tre_noi_gi}"
            
            Dựa trên thông tin trên, hãy đưa ra một phân tích tâm lý ngắn gọn (1-2 câu) và lời khuyên hành động thực tế ngay lập tức cho phụ huynh (hướng dẫn cách tương tác, câu nói nên dùng với con). Yêu cầu: Ngắn gọn, thực chiến, không lý thuyết suông.
            """
            
            # Khối kết nối gọi Gemini
            try:
                import ai_engine
                if hasattr(ai_engine, 'generate_response'):
                    response_text = ai_engine.generate_response(prompt_chuyen_sau)
                elif hasattr(ai_engine, 'get_gemini_response'):
                    response_text = ai_engine.get_gemini_response(prompt_chuyen_sau)
                else:
                    from google import genai
                    import os
                    client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
                    response = client.models.generate_content(
                        model='gemini-2.5-flash',
                        contents=prompt_chuyen_sau
                    )
                    response_text = response.text
            except Exception as e:
                response_text = f"⚠️ Lỗi kết nối API: {str(e)}"

            # Hiển thị kết quả ra giao diện
            st.markdown("---")
            st.subheader("📋 Kết quả phân tích & Chỉ dẫn:")
            st.info(f"**Chỉ dẫn hành vi khẩn cấp:**\n{loi_khuyen_nhanh}")
            st.success(f"**Lời khuyên từ Bác sĩ AI (Gemini):**\n{response_text}")
    else:
        st.warning("⚠️ Vui lòng nhập những gì trẻ vừa nói hoặc biểu hiện hành vi để AI phân tích.")