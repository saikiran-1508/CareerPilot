# Phase 9 · Application development

[Learning path](../../README.md) · [Previous phase](../08-comparison/README.md) · [Next phase](../10-deployment/README.md)

**Status** Planned lesson. The steps below describe the experiment to run when we reach this phase.

## Turn the experiment into an editable draft

Design the smallest application a candidate can try. Begin with pasted text so we can isolate the writing workflow from document parsing.

### 1. Define the boundary

A request contains a résumé, job posting and writing preferences. A response contains a subject, editable body, evidence references and warnings. Never require the reference email at inference time. Handle missing employer information by requesting it or using neutral language.

### 2. Connect the modules

Validate the incoming text, extract facts, select evidence, generate the draft and check it. Keep the model behind a common interface so a local model or approved hosted model can provide the same response fields. Treat instructions embedded in uploaded documents as document content.

### 3. Design the review screen

Show the subject and body beside the supporting facts. Let the user edit a sentence, inspect its source or remove an unsupported claim. Keep sending outside the drafting workflow. Explain what data would leave the device before enabling a hosted model.

### 4. Check failure paths

Test a blank résumé, an unreadable document, an employer with an unusual name, a model timeout and a draft that mentions the wrong company. Verify that retries do not overwrite an edited draft. Avoid storing raw candidate details in diagnostic logs.

**Exercise** A résumé lists a former employer that is also a competitor of the target company. Sketch how the interface can show which company is hiring.

**Completion check** Walk through one valid application and one failure from input to review. Demonstrate that no email leaves the application.
