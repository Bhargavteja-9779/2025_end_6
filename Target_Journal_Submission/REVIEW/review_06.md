# Review round 6 — Handling editor (scope, readability for Talanta readers)

**Recommendation before revision:** minor revision

| # | Comment | Response | Change |
|---|---|---|---|
| F1 | The theory section is hard to follow for analytical chemists. | Added an "Intuition" paragraph that explains the betting interpretation in plain words. | §2.2. |
| F2 | Abstract ≤ 250 words, unstructured. | 249 words (checked automatically by the build script). | Abstract trimmed. |
| F3 | Highlights (3–5, ≤ 85 characters) and a graphical abstract are required. | Five highlights (69–74 characters, checked automatically); graphical abstract at 1992 × 796 px (minimum 1328 × 531). | manuscript/highlights.md; figures/graphical_abstract.png. |
| F4 | Fig. 1 is never cited in the text. | Fixed. | §2.3. |
| F5 | Tables are too wide for a page. | DOCX tables set to 7.5 pt; the PDF uses a compact table style. | build_manuscript.py. |
