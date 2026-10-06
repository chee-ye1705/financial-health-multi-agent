# -*- coding: utf-8 -*-
"""
src/agents/llm_client.py - Bộ Điều Hợp LLM (Gemini API / Offline Deterministic Fallback)
Chi phí 0 VNĐ - Hoạt động bền bỉ, độc lập và bảo đảm tính tái lặp tuyệt đối.
"""

import os
import json
import re
from typing import Dict, Any, Callable, Optional

class LLMClient:
    """Client giao tiếp mô hình ngôn ngữ lớn kết hợp cơ chế dự phòng tất định."""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        self._client = None
        if self.api_key:
            try:
                from google import genai
                self._client = genai.Client(api_key=self.api_key)
            except Exception:
                try:
                    import google.generativeai as gai
                    gai.configure(api_key=self.api_key)
                    self._client = gai.GenerativeModel("gemini-1.5-flash")
                except Exception:
                    self._client = None

    def generate_json(
        self,
        system_prompt: str,
        user_prompt: str,
        fallback_generator: Callable[[], Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Thực thi sinh phản hồi JSON từ LLM.
        Nếu không có API key hoặc gặp lỗi mạng/parse, tự động chuyển giao cho fallback tất định.
        """
        if not self._client:
            return fallback_generator()

        try:
            combined_prompt = f"{system_prompt}\n\n---\n{user_prompt}\n\nHãy trả về DUY NHẤT một chuỗi JSON hợp lệ không có markdown bọc quanh."
            # Gọi API
            if hasattr(self._client, "models"):
                # google.genai client
                response = self._client.models.generate_content(
                    model="gemini-2.0-flash",
                    contents=combined_prompt
                )
                text = response.text
            else:
                # google.generativeai client
                response = self._client.generate_content(combined_prompt)
                text = response.text

            # Parse JSON một cách mạnh mẽ
            clean_text = text.strip()
            # Tìm block code markdown ```json ... ``` hoặc ``` ... ```
            code_block = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", clean_text)
            if code_block:
                clean_text = code_block.group(1).strip()
            # Nếu vẫn còn text bao quanh, trích xuất từ { đầu tiên đến } cuối cùng
            if not (clean_text.startswith("{") and clean_text.endswith("}")):
                json_match = re.search(r"\{[\s\S]*\}", clean_text)
                if json_match:
                    clean_text = json_match.group(0)

            return json.loads(clean_text)

        except Exception as e:
            # Gặp lỗi API hoặc parse JSON -> Dùng fallback tất định toán học
            return fallback_generator()
