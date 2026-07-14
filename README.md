# Basketball Extraction Showdown

This project evaluates four different approaches to Named Entity Recognition (NER) on a small custom basketball dataset:
* **Regex:** Hardcoded pattern matching.
* **spaCy:** Pretrained CPU based NER pipeline.
* **Transformer (BERT):** Pretrained GPU accelerated NER model.
* **LLM (Foundry):** Prompt based extraction via API.

## Domain
* **Domain:** Basketball box scores and game recaps.
* **Entities:** `ROSTER_POSITION`, `STAT_METRIC`, `COURT_ACTION`.
* **Purpose:** Custom domain-specific jargon/vocab. Challenges model generalization compared to standard NER labels (PERSON/ORG/DATE). Provides good test cases for example, slang like dime or fadeaway.

## Label Mismatch Strategy
* **Models:** spaCy (`en_core_web_sm`) and BERT (`dslim/bert-base-NER`).
* **Approach:** No label mapping performed.
* **Why:** Models lack training data for custom basketball labels. Mapping them to categories would produce false data. Score F1=0.0 is an honest reflection of their domain-specific limitations.

## Execution Instructions
1. **Secrets:** Add `FOUNDRY_ENDPOINT`, `FOUNDRY_API_KEY`, `FOUNDRY_DEPLOYMENT`, and `HF_TOKEN` (optional but recommended) to Colab Secrets.
2. **Dependencies:** Run `!pip install openai spacy transformers` followed by `!python -m spacy download en_core_web_sm`.
3. **Running:** Execute all script cells sequentially.
4. **Verification:** Ensure the output confirms 8 test sentences processed. Check results table for F1 scores.
