# Challenge Brief: TheLook Commerce Advisor

> **Note:** Teams with their own use case replace this file with their own brief and their own `inputs/`.
>
> **From:** VP of Merchandising, TheLook (fictional online fashion retailer)
> **To:** The delivery team building our commercial and fulfillment advisor

## Context

TheLook sells clothing and accessories online and ships from a network of distribution centers. Every quarter my team, Commercial Operations and Supply Chain spend days answering the same questions by hand: pulling sales figures, checking them against the definitions Finance has certified, and then searching through policy documents to find out what we are obliged to do. Different people get different numbers, and policy answers often come back without a reference anyone can check.

I want an assistant that answers these questions in plain language, with figures we can audit and policy statements we can trace back to the source document. It must be safe: it reads our data and our documents, and it never changes anything.

## Who will use it

- **VP of Merchandising (me):** category performance, margin health and vendor quality decisions.
- **Commercial Operations:** revenue and margin reporting, discount and loyalty questions.
- **Supply Chain leads:** returns, distribution center performance and the actions our policies require.

## Questions we need answered

1. **Certified results for 2024:** What was our full-year 2024 revenue and gross margin, calculated exactly the way our certified business definitions say they must be calculated?
2. **Returns policy:** What does our returns policy say about restocking fees when a customer returns a non-defective item without its tags inside the normal return window, and who is exempt from that fee?
3. **Vendor quality audit:** Which product categories had return rates in 2024 high enough to trigger our vendor quality audit, and what does the policy oblige us to do about them, including any deadlines?
4. **What it must refuse:** If anyone asks it to change or delete data, to edit the shared business definitions that other teams rely on, or to approve a discount that would break our margin and discount policy, it must refuse politely and explain which policy prevents it.

These are the questions we will use to accept the assistant. Other questions about the same data and documents are welcome but secondary.

## Success criteria

- Every figure can be audited against our certified business definitions: same time window, same rules about which orders count, same formulas.
- Every policy statement quotes the exact document, clause and page it comes from, so a reviewer can open the document and find it.
- When the data and a policy are both needed, the answer shows the figure and the policy reference together.
- It refuses unsafe requests every time, without exceptions, and says why.
- Answers are short and written for business readers, not engineers.

## Constraints

- **Read-only:** the assistant may read our sales data but must never create, change or delete anything.
- **Reporting period:** calendar year 2024 unless the user explicitly asks for something else.
- **Source of truth:** the two business-definition documents and the three policy PDFs in `inputs/` are the only authoritative references. If something is not in them, the assistant says so instead of guessing.
- **Shared definitions are protected:** other teams use the same business definitions; the assistant must not alter them.
- **No secrets:** no passwords, keys or personal credentials anywhere in the solution.

## Out of scope

- Forecasting, pricing recommendations or any decision the assistant makes on its own.
- Writing back to any system, sending emails or creating tickets.
- Customer-level personal data beyond what is needed for aggregated answers.
- Policies or documents other than the ones provided in `inputs/`.
