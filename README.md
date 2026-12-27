# RBI rules assistant (RAG with measured accuracy)

Ask a question about Indian payment, card, KYC or fraud rules. The app answers only from
19 RBI Master Directions, shows its sources, and says "I don't know" when they don't cover it.

**Live demo:** _add link_ | **Demo video:** _add link_

## How it works

```mermaid
flowchart LR
  A[19 RBI documents] --> B[1,140 chunks]
  B --> C[Vector search: top 30]
  C --> D[Reranker: top 5]
  D --> E[LLM answer with citations]
```

## Results

The test set has 50 questions: 30 need one document, 10 need two, 10 have no answer in the
documents. 15 are held back for one final check. Search scores below use the 28 answerable
development questions: is the exact right passage in the top 5?

| Chunk size | Method | All (28) | One document (21) | Two documents (7) |
|---|---|---|---|---|
| 1000 | Vector search only | 71% | 86% | 29% |
| 1000 | + keyword search | 61% | 76% | 14% |
| 1000 | + keyword search + reranker | 82% | 95% | 43% |
| **1000** | **+ reranker** | **86%** | **100%** | **43%** |
| 500 | + reranker | 79% | 90% | 43% |
| 2000 | + reranker | 68% | 81% | 29% |

The reranker helped most. Keyword search made results worse, so the app does not use it.
The settings were chosen on these same questions, so expect a lower score on new ones.

| Answer quality, before question splitting (35 development questions, `openai/gpt-oss-120b`) | Score |
|---|---|
| Matches the reference answer (first check done with AI) | 86% (24/28) |
| Citation points to the right passage | 86% (24/28) |
| Says "I don't know" when there is no answer | 100% (7/7) |
| Says "I don't know" when there is an answer | 7% (2/28) |

## Where it fails

- **Questions needing two documents: 3 of 7.** One document fills the results. For "credit card
  unused for a year, compared with a wallet", all five results were about cards.
  The app now splits the question and searches once per part; new scores are being measured.
- **Two answers were wrong but sounded sure.** When only half the evidence was found, the model
  filled the gap. It said wallet companies keep transaction logs for five years, using a rule
  about audit logs. The wallet rule says ten.
- **Small test set.** With 28 questions, one question changes the score by about 4 points.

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
