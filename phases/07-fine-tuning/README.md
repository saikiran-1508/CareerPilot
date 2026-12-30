# Phase 7 · Supervised fine-tuning

[Learning path](../../README.md) · [Previous phase](../06-evaluation/README.md) · [Next phase](../08-comparison/README.md)

**Status** Planned lesson. The steps below describe the experiment to run when we reach this phase.

## Adapt the model with reviewed examples

Supervised fine-tuning adjusts model behavior using desired responses. We will consider it when the baseline shows a recurring issue that better examples might fix. The candidate's current résumé will still supply the facts for each application.

### 1. Check the training data

Use examples with known origin, permission to train and a reviewed subject and body. Keep validation and test candidates separate. The cover-letter snapshot in Phase 1.1 remains exploratory. Inspect a few records after formatting so a hidden reference cannot leak into a prompt.

### 2. Prepare the training objective

Format each example with the same chat template used for inference. In an assistant-only training setup, mark prompt and padding positions so they do not contribute to the loss. Inspect the unmasked tokens. They should include the intended subject and body. A truncated example could lose the very response we want to teach.

### 3. Start with a small adapter

LoRA learns a small set of additional weights while holding the base model fixed. QLoRA stores the base weights in lower precision to reduce memory demands. Choose a supported approach after checking the hardware. Record the base revision, learning rate, adapter settings, batch size and seed.

### 4. Run a small diagnostic

Try fitting a few training examples to see whether the loss changes and the output format improves. Then train on the intended training pool, checking validation loss and factuality. If training loss falls while validation performance worsens, investigate overfitting.

**Exercise** Explain why reproducing a training email word for word is weak evidence that the model handles a new candidate.

**Completion check** Save a versioned adapter, a training summary and a validation comparison against the unchanged base model. Keep the final test sealed until Phase 8.
