
import streamlit as st
from groq import Groq


def get_chatbot_response(prompt):
    """Generate a chatbot response using the Groq cloud API."""

    try:
        api_key = st.secrets["GROQ_API_KEY"]

        client = Groq(
            api_key=api_key,
            timeout=60.0
        )

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a helpful AI assistant. "
                        "Give clear, accurate and educational responses."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.7,
            max_completion_tokens=1024
        )

        answer = response.choices[0].message.content

        return answer or "The chatbot returned an empty response."

    except KeyError:
        return "Chatbot configuration error: GROQ_API_KEY is missing from Streamlit Secrets."

    except Exception as e:
        st.error(f"Groq chatbot error: {type(e).__name__}: {e}")
        return "Sorry, the chatbot could not generate a response. Please try again."
