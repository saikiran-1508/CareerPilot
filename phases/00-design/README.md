# Phase 0 · Define what a good email does

[Learning path](../../README.md) · [Git walkthrough](git-workflow.md) · [Next phase](../01-dataset/README.md)

**Status** Initial design. The application itself is still to be built.

## 1. Write a task you can test

A candidate supplies a résumé and a vacancy. CareerPilot should return an editable subject and email body. We will start with applications for an advertised job. A referral request would also need the relationship to the recipient. That can be a later experiment.

Use 150 words as an initial limit for the email body. Treat it as an experiment setting so we can change it. The output should name the right role and employer, highlight relevant evidence and make a clear request.

## 2. Separate the evidence

Imagine a fictional student built a Python API for a library project. A backend vacancy asks for Python and three years of AWS experience.

| Question | Where to look | Answer |
| --- | --- | --- |
| What did the candidate build? | Résumé | Python API |
| What does the employer want? | Posting | Python and AWS |
| How long has the candidate used AWS? | Résumé or confirmation | Unknown |

The sentence “I built a Python API for a library project” is supported. The posting gives us no evidence for “I have three years of AWS experience.” This distinction will guide our data collection, prompting and evaluation.

## 3. Map the modules

1. **Reader** extracts text and preserves a link to the source.
2. **Analyzer** separates candidate facts from employer requirements.
3. **Matcher** finds relevant projects and marks missing evidence.
4. **Writer** takes the selected facts and produces a subject and body.
5. **Reviewer** checks the claims and flags problems for the user.

Each module should accept an input and return a result we can inspect. If a draft gets the employer wrong, check the extracted employer first. This tells us whether to fix extraction or writing.

## 4. Choose the experiment

We will compare a pretrained model, the same model with examples in its prompt and a fine-tuned version. Keep the test cases, scoring rules and output limits consistent. A second model call is useful only if its improvement justifies the extra wait and cost.

**Try it.** Rewrite the library project sentence for a support role that asks for documentation. What evidence is missing?

**Check yourself.** Building an API does not establish that the student wrote documentation. Ask for a relevant example or omit the claim. You are ready for data collection when you can explain why.
