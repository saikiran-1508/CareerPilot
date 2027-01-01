"""Inspect logits, temperature and a masked training loss with invented scores."""
import torch
import torch.nn.functional as F


def run():
    torch.set_num_threads(1)
    choices = [" Python", " AWS", " Java"]
    logits = torch.tensor([3., 2., 0.])
    for temperature in (0.5, 1., 2.):
        probabilities = (logits / temperature).softmax(-1)
        print("Temperature", temperature, dict(zip(choices, probabilities.tolist())))
    greedy = logits.argmax().item()
    top_k_logits = torch.full_like(logits, float("-inf"))
    top_values, top_indices = torch.topk(logits, 2)
    top_k_logits[top_indices] = top_values
    probs = logits.softmax(-1)
    sorted_probs, indices = probs.sort(descending=True)
    # Include the first token that takes cumulative probability above 0.8.
    keep = sorted_probs.cumsum(0) - sorted_probs < 0.8
    nucleus = indices[keep].tolist()
    generator = torch.Generator().manual_seed(7)
    sampled = torch.multinomial(probs, 1, generator=generator).item()
    loss = -probs[0].log()
    assert greedy == 0 and keep.any()
    assert torch.allclose(loss, F.cross_entropy(logits.unsqueeze(0), torch.tensor([0])))
    # Already-aligned prediction positions: two context targets ignored, one answer target.
    aligned_logits = logits.repeat(3, 1)
    labels = torch.tensor([-100, -100, 0])
    masked_loss = F.cross_entropy(aligned_logits, labels, ignore_index=-100)
    assert torch.allclose(loss, masked_loss)
    print("Greedy", choices[greedy], "| seeded sample", choices[sampled])
    print("Top-k=2 probabilities", top_k_logits.softmax(-1).tolist())
    print("Top-p=0.8 candidates", [choices[i] for i in nucleus])
    print("Target ' Python' loss", loss.item(), "| masked mean loss", masked_loss.item())
    print("Scores are invented for this arithmetic exercise.")


if __name__ == "__main__":
    run()
