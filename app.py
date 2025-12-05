import streamlit as st
import google.generativeai as genai
from dotenv import load_dotenv
import os
import json
import re

# Load API Key
load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# Set Page Title
st.set_page_config(page_title="Code Correction Tool", layout="wide")

st.title("🛠️ Code Correction Tool using Gemini AI")
st.write("Paste your code below and get corrected code with explanation.")

language = st.selectbox("Select Language", 
                        ["Python", "Java", "C", "C++", "JavaScript", "HTML", "SQL", "Other"])

user_code = st.text_area("Enter your code here:", height=300)

def extract_json(text):
    """Extract valid JSON object from Gemini response"""
    match = re.search(r"\{[\s\S]*\}", text)
    if match:
        return match.group(0)
    return None

if st.button("Correct Code"):
    if user_code.strip() == "":
        st.warning("⚠️ Please paste some code.")
    else:
        with st.spinner("Analyzing your code…"):
            
            model = genai.GenerativeModel("gemini-2.5-flash")
            
            prompt = f"""
You are a professional software engineer.
Correct the following {language} code and explain the corrections.

Return output strictly in this JSON format only:
{{
    "corrected_code": "corrected code here",
    "explanation": "explanation here"
}}

Do NOT add any extra text outside the JSON.

Code:
-----------------------
{user_code}
-----------------------
"""

            response = model.generate_content(prompt)

            raw_text = response.text

            json_str = extract_json(raw_text)

            if json_str is None:
                st.error("❌ Gemini response did not contain valid JSON.")
                st.write("### Raw Response from Gemini:")
                st.code(raw_text)
                st.stop()

            try:
                output = json.loads(json_str)
            except json.JSONDecodeError:
                st.error("❌ JSON parsing failed.")
                st.code(json_str)
                st.stop()

            st.subheader("✅ Corrected Code")
            st.code(output.get("corrected_code", ""), language=language.lower())

            st.subheader("📘 Explanation")
            st.write(output.get("explanation", ""))
