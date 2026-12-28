"""AI Study Notes & Quiz Generator
Streamlit + Groq API. Enter a topic -> get short notes, 5 MCQs and an answer key.
"""
import json
import os

import streamlit as st
from dotenv import load_dotenv
from groq import Groq, APIConnectionError, AuthenticationError, RateLimitError, APIStatusError

load_dotenv()  # reads the .env file (kept out of GitHub by .gitignore)

# Model name is configurable, so you can change it in .env if Groq retires it.
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

SYSTEM_PROMPT = """You are a helpful teacher. For the given topic, reply with ONLY valid JSON
(no markdown fences, no extra text) in exactly this format:
{
  "notes": "Short, clear study notes in simple English (about 150-200 words). Use short paragraphs or '-' bullet points.",
  "questions": [
    {
      "question": "Question text",
      "options": {"A": "...", "B": "...", "C": "...", "D": "..."},
      "answer": "A",
      "explanation": "One-line reason why this answer is correct"
    }
  ]
}
Rules: exactly 5 questions, exactly 4 options (A-D) each, only one correct answer per question,
and the facts must be accurate."""


def generate_content(topic: str) -> dict:
    """Call the Groq API and return notes + questions as a Python dict."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY is missing. Add it to your .env file.")

    client = Groq(api_key=api_key)
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Topic: {topic}"},
        ],
        temperature=0.4,
        response_format={"type": "json_object"},
    )
    text = response.choices[0].message.content.strip()

    # Safety net in case the model wraps the JSON in ``` fences
    if text.startswith("```"):
        text = text.strip("`").removeprefix("json").strip()

    data = json.loads(text)
    if "notes" not in data or len(data.get("questions", [])) == 0:
        raise ValueError("The AI response was incomplete. Please try again.")
    return data


# ---------------- Streamlit UI ----------------
st.set_page_config(page_title="AI Study Notes & Quiz Generator", page_icon="📚")
st.title("📚 AI Study Notes & Quiz Generator")
st.write("Enter any topic to get short study notes, 5 multiple-choice questions and an answer key.")

topic = st.text_input("Study topic", placeholder="e.g. Artificial Intelligence")

if st.button("Generate Study Notes", type="primary"):
    if not topic.strip():
        st.warning("Please enter a topic first.")
    else:
        try:
            with st.spinner("Generating your notes and quiz..."):
                st.session_state["result"] = generate_content(topic.strip())
                st.session_state["topic"] = topic.strip()
        except ValueError as e:
            st.error(str(e))
        except AuthenticationError:
            st.error("Invalid API key. Check GROQ_API_KEY in your .env file.")
        except RateLimitError:
            st.error("Free usage limit reached. Please wait a minute and try again.")
        except APIConnectionError:
            st.error("Could not connect to Groq. Check your internet connection.")
        except APIStatusError as e:
            st.error(f"Groq API error ({e.status_code}). The model name may be outdated; check GROQ_MODEL.")
        except json.JSONDecodeError:
            st.error("The AI returned an unreadable response. Please click Generate again.")
        except Exception as e:  # last-resort catch so the app never crashes
            st.error(f"Something went wrong: {e}")

result = st.session_state.get("result")
if result:
    st.header(f"📝 Study Notes: {st.session_state['topic']}")
    st.markdown(result["notes"])

    st.header("❓ Quiz")
    for i, q in enumerate(result["questions"], start=1):
        st.markdown(f"**Q{i}. {q['question']}**")
        for letter, text in q["options"].items():
            st.write(f"{letter}. {text}")
        st.write("")

    st.header("✅ Answer Key")
    with st.expander("Click to show answers"):
        for i, q in enumerate(result["questions"], start=1):
            st.markdown(f"**Q{i}: {q['answer']}**: {q.get('explanation', '')}")

    st.caption("AI-generated content may contain mistakes. Please verify important facts.")