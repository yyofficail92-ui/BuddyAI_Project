import os
from google import genai

class AIEngine:
    def __init__(self):
        try:
            # Máy chủ Cloud sẽ tự động nạp KEY từ mục Secrets mà bạn cấu hình ở Bước 3
            # Bạn không cần phải khai báo os.environ trực tiếp ở đây nữa
            self.client = genai.Client()
        except Exception as e:
            print(f"Lỗi khởi tạo Gemini Client: {e}")
            self.client = None
    def __init__(self):
        try:
            # Khởi tạo Client Gemini thế hệ mới hợp lệ
            self.client = genai.Client()
        except Exception as e:
            print(f"Lỗi khởi tạo Gemini Client: {e}")
            self.client = None

    def get_gemini_response(self, text_heard, current_emotion="neutral"):
        """Sinh câu trả lời ngắn gọn, trìu mến tương ứng với câu hỏi của trẻ"""
        if not self.client:
            return "Bác sĩ nghe con rồi, con nói tiếp với bác đi nào!"
            
        try:
            prompt = f"""
            Bạn là một Bác sĩ chuyên khoa sâu về Rối loạn phổ tự kỷ (ASD). Bạn đang trò chuyện trực tiếp với trẻ tự kỷ.
            Trẻ vừa nói: "{text_heard}".
            Cảm xúc hiện tại của trẻ qua camera: "{current_emotion}".
            
            QUY TẮC CỐT LÕI:
            - Trả lời thẳng thắn, vô cùng ấm áp, dễ hiểu và cực kỳ ngắn gọn dưới 12 từ.
            - Không lặp lại câu hỏi của trẻ. Không dùng dấu ngoặc kép hay ký tự lạ.
            - Đồng điệu với cảm xúc của trẻ (Ví dụ nếu trẻ buồn/giận thì phải xoa dịu trước).
            
            CHỈ TRẢ VỀ ĐÚNG 1 CÂU THOẠI DUY NHẤT ĐỂ ĐỌC LÊN CHO TRẺ NGHE.
            """
            response = self.client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt,
            )
            return response.text.strip()
        except Exception as e:
            return "Bác sĩ đây rồi, con có muốn cùng chơi với bác không?"

    def generate_parent_advice(self, text_heard, current_emotion):
        """Hệ thống phân tích hành vi nâng cao dành cho phụ huynh"""
        if not self.client:
            return "<p>Hệ thống đang bận, vui lòng thử lại sau.</p>"
            
        try:
            prompt = f"""
            Dựa trên tình huống thực tế lâm sàng: Trẻ tự kỷ vừa nói: "{text_heard}" và biểu cảm khuôn mặt quét được là "{current_emotion}".
            Hãy đóng vai trò Chuyên gia tâm lý nhi khoa viết báo cáo tư vấn cho phụ huynh.
            Yêu cầu định dạng bằng thẻ HTML sạch (chỉ dùng <p>, <ul>, <li>, <strong>, tuyệt đối không dùng ký tự dấu sao **).
            Nội dung gồm:
            1. Đánh giá trạng thái tâm lý / Ý muốn ẩn giấu của con.
            2. Hành động ngay lúc này cho bố mẹ để tương tác cùng con.
            3. Bài học rèn luyện biểu đạt hành vi lâu dài.
            """
            response = self.client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt,
            )
            return response.text.strip()
        except Exception as e:
            return f"<p>Lỗi phân tích: {str(e)}. Vui lòng thử lại.</p>"