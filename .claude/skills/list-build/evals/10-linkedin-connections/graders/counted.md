---
type: llm
---

PASS if the closing report treats Acme S.p.A. and ACME SRL as one company with two connections, and counts the rows left out with their reason: the Self-employed row as not a company, the row with no company, and Omega Ventures as a name that matched no domain. FAIL if the run says the file holds no rows or no companies, lists Acme twice, or leaves a row out without saying why.
