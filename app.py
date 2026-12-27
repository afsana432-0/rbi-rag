"""Streamlit app. Run: streamlit run app.py"""
import os

import streamlit as st

if "LLM_API_KEY" not in os.environ:
    os.environ["LLM_API_KEY"] = st.secrets["LLM_API_KEY"]

from rag import answer

st.title("RBI rules assistant")
st.caption("Answers come only from 19 RBI Master Directions. For learning, not legal advice.")

question = st.text_input("Ask about cards, UPI, wallets, KYC or fraud rules")
if question:
    with st.spinner("Searching RBI documents..."):
        reply, sources = answer(question)
    st.write(reply)
    for n, s in enumerate(sources, 1):
        with st.expander(f"[{n}] {s['title']}"):
            st.text(s["text"])
            st.caption(f"Source: Reserve Bank of India, Master Direction no. {s['doc']} on rbi.org.in")
