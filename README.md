# RBI rules assistant (RAG with measured accuracy)

Ask a question about Indian payment, card, KYC or fraud rules. The app answers only from
19 RBI Master Directions, shows its sources, and says "I don't know" when they don't cover it.

**Live demo:** https://rbi-rag-5hpzp4e2x8dzgwpv8zs6ub.streamlit.app

![The app comparing an unused credit card with an unused wallet](screenshot.png)

## How it works

```mermaid
flowchart LR
  Q[Question] --> S[LLM splits it and adds RBI terms]
  S --> V[Vector search over 1,140 chunks: top 30]
  V --> R[Reranker: top 5, or top 3 per part]
  R --> L[LLM answer with citations]
```

## Results

50 test questions: 30 need one document, 10 need two, 10 have no answer in the documents.
I made choices using 35 development questions, then answered the 15 held-back questions once.
The held-back score is the fair one.

| | Development (35) | Held back (15) |
|---|---|---|
| Right passage found | 96% (27/28) | 75% (9/12) |
| Answer is right, with nothing wrong added (checked with AI) | 96% (27/28) | **75% (9/12)** |
| Citation points to the right passage | 96% (27/28) | 75% (9/12) |
| Says "I don't know" when there is no answer | 7/7 | 3/3 |

What each search step did (right passage found, 1,000-character chunks):

| Method | Development (28) | Held back (12) |
|---|---|---|
| Vector search only | 71% | 83% |
| + keyword search (BM25) | 61% | not run |
| + reranker | 86% | 67% |
| + reranker, question splitting and RBI terms (used in the app) | 96% | 75% |

- Keyword search made development results worse, with or without the reranker, so I dropped it.
- Chunks of 500 and 2,000 characters scored lower with the reranker (79% and 68%).
- **The reranker's gain did not hold up on the held-back questions.** Over all 40 answerable
  questions, vector search found 30, the reranker 32 and the full system 36. I need more test
  questions to know whether the reranker helps on its own.

## Where it fails

- **Confidently wrong when evidence is missing.** It says wallet companies keep transaction logs
  for six months. The rule says ten years, but that passage was not retrieved.
- **Mixes up dates.** Asked for a compliance deadline, it gave the date the rules were issued.
- **Adds details from nearby rules.** It gave the right 30-day limit for wallet complaints, then
  added a 90-day limit that applies only to unauthorised transactions. I count that answer as wrong.
- **Small test set.** On the held-back questions, one answer changes the score by 8 points.

## Run it

```
pip install -r requirements.txt
streamlit run app.py
```

Set `LLM_API_KEY` first (free key from console.groq.com). Any OpenAI-compatible service works:
set `LLM_BASE_URL` and `LLM_MODEL` too. `python download.py` fetches any
missing documents. Delete `db/` if you change them.

Score it with `python evaluate.py search` and `python evaluate.py answers`.

Documents: Reserve Bank of India, rbi.org.in, reproduced with acknowledgement. RBI has not
endorsed this project. Not legal advice. Test questions and code were
written with AI help.
