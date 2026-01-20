import os
import json
from typing import Optional, Dict, Any
from ..core.schemas import AsanaDef, AngleRange

class LLMClient:
    def __init__(self, api_key: str = None):
        # Support both standard key names
        self.api_key = api_key or os.getenv("GENAI_API_KEY") or os.getenv("LLM_API_KEY")
        self.model = None
        
        if self.api_key:
            try:
                import google.generativeai as genai
                genai.configure(api_key=self.api_key)
                self.model = genai.GenerativeModel('gemini-1.5-flash')
                print(f"[LLM Client] Initialized Gemini with API Key: {self.api_key[:4]}...")
            except ImportError:
                print("[LLM Client] 'google-generativeai' package not found. Running in MOCK mode.")
            except Exception as e:
                print(f"[LLM Client] Gemini Init failed: {e}")
        else:
             print("[LLM Client] No API Key provided. Running in MOCK mode.")

    def generate_asana_definition(self, asana_name: str) -> Optional[AsanaDef]:
        """
        Fetches Asana definition from Gemini or returns Mock.
        """
        if not self.model:
            return self._mock_asana_def(asana_name)

        prompt = f"""
        Act as a Yoga expert. Provide the ideal geometric angles for the Yoga pose "{asana_name}".
        Return valid JSON matching this schema:
        {{
            "name": "{asana_name}",
            "key_joints": ["right_knee", "left_shoulder", "etc"],
            "ideal_angles": {{ 
                "joint_name": {{ "min_deg": 0.0, "max_deg": 180.0 }} 
            }},
            "alignment_rules": {{
                "joint_name < min_deg": "Correction instruction"
            }}
        }}
        Ensure joint names match MediaPipe standard (right_knee, left_hip, etc).
        RETURN ONLY JSON.
        """
        
        try:
            print(f"[LLM Client] Sending request to Gemini for: {asana_name}")
            response = self.model.generate_content(
                prompt,
                generation_config={"response_mime_type": "application/json"}
            )
            
            data = json.loads(response.text)
            return AsanaDef(**data)
            
        except Exception as e:
            print(f"[LLM Client] Error calling Gemini: {e}. Falling back to Mock.")
            return self._mock_asana_def(asana_name)

    def generate_report(self, summarized_data: str) -> str:
        """
        Generates a text report via Gemini.
        """
        if not self.model:
            return self._mock_report(summarized_data)
            
        prompt = f"""
        You are a supportive Yoga Coach using the "Sandwich Method" (Praise-Correct-Praise).
        Analyze this session data and write a short, personalized paragraph for the user.
        
        Data:
        {summarized_data}
        """
        
        try:
            print("[LLM Client] Generating Report via Gemini...")
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            print(f"[LLM Client] Error: {e}")
            return self._mock_report(summarized_data)

    def _mock_asana_def(self, asana_name: str) -> Optional[AsanaDef]:
        # MOCK RESPONSE for "Tree Pose"
        if "tree" in asana_name.lower():
            return AsanaDef(
                name="Tree Pose",
                key_joints=["left_knee", "shoulders"],
                ideal_angles={
                    "left_knee": AngleRange(min_deg=45, max_deg=75),
                    "right_knee": AngleRange(min_deg=170, max_deg=180),
                    "right_shoulder": AngleRange(min_deg=160, max_deg=180) 
                },
                alignment_rules={}
            )
        return None

    def _mock_report(self, data: str) -> str:
        return f"**MOCK REPORT**\nGreat job! (LLM not connected)\nData: {data[:50]}..."
