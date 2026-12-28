"""Streamlit app. Run: streamlit run app.py"""
import os

import streamlit as st

if "LLM_API_KEY" not in os.environ:
    os.environ["LLM_API_KEY"] = st.secrets["LLM_API_KEY"]

from openai import APIError

from agent import agent_search
from rag import answer, search_parts

st.title("RBI rules assistant")
st.caption("Answers come only from 19 RBI Master Directions. For learning, not legal advice.")

question = st.text_input("Ask about cards, UPI, wallets, KYC or fraud rules", max_chars=500)
use_agent = st.toggle("Let an AI agent search step by step (slower)")
if question:
    try:
        with st.spinner("Searching RBI documents..."):
            reply, sources = answer(question, agent_search if use_agent else search_parts)
    except APIError:  # usually the free AI limit
        st.error("The free AI service is busy or has reached its limit. Please try again in a minute.")
        st.stop()
    st.write(reply)
    for n, s in enumerate(sources, 1):
        with st.expander(f"[{n}] {s['title']}"):
            st.text(s["text"])
            st.caption(f"Source: Reserve Bank of India, Master Direction no. {s['doc']} on rbi.org.in")
