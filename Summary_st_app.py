import os
from dotenv import load_dotenv
import requests
from bs4 import BeautifulSoup
from IPython.display import display, Markdown
from openai import OpenAI
import streamlit as st

load_dotenv(override=True)
google_api_key = os.getenv("GOOGLE_API_KEY")
gemini = OpenAI(api_key=google_api_key, base_url="https://generativelanguage.googleapis.com/v1beta/openai")

st.set_page_config("Gemini 2.5 Flash Summarizer")
st.title("Text summarizer with Gemini 2.5 Flash")

class Website:
    """This class fetches and processes the content of a given URL."""
    def __init__(self, url):
        self.url = url
        response = requests.get(url)
        soup = BeautifulSoup(response.content, "html.parser")
        self.title = soup.title.string if soup.title else "No Title Found"
        for irrelevant in soup.body(["script", "style", "img", "input"]):
            irrelevant.decompose()
        self.text = soup.body.get_text(separator="\n", strip=True)

def summarize_with_gemini(url):
    """Summarize the content of a blog into three sentences using Gemini."""
    meta_blog = Website(url)
    system_prompt = "You are an assistant that analyzes the contents of a website \
    and provides a short summary, ignoring text that might be navigation related \
    Respond in markdown."
    user_prompt = f"You are looking at the website titled {meta_blog.title}"
    user_prompt += " The contents of this website are as follows; \
    please provide a three sentence summary of this website in markdown. \
    If it includes news or announcements, please summarize them as well.\n\n"
    user_prompt += meta_blog.text
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]
    response = gemini.chat.completions.create(
        model="gemini-2.5-flash",
        messages=messages,
        max_tokens=1024,
        temperature=0.7
    )
    return response.choices[0].message.content

url = st.text_area("Enter url to summarize:")

if st.button("Summarize"):
    if url:
        try:
            summary = summarize_with_gemini(url)
            st.subheader("Summary:")
            st.write(summary)
        except Exception as e:
            st.error(f"An error has occured: {e}")
    else:
        st.warning("Please enter a valid url")