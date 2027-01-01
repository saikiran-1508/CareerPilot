"""A hand-sized causal attention calculation. All vectors here are invented."""
import math
import torch
import torch.nn.functional as F


def run():
    torch.set_num_threads(1)
    # Three positions, two coordinates each. Labels only aid the explanation.
    labels = ["Python", "API", "experience"]
    x = torch.tensor([[1., 0.], [0., 1.], [1., 1.]])
    wq = torch.eye(2)
    wk = torch.eye(2)
    wv = torch.tensor([[1., 2.], [0., 1.]])
    q, k, v = x @ wq, x @ wk, x @ wv
    scores = q @ k.T / math.sqrt(q.shape[-1])
    allowed = torch.ones(3, 3, dtype=torch.bool).tril()
    weights = scores.masked_fill(~allowed, float("-inf")).softmax(dim=-1)
    context = weights @ v
    reference = F.scaled_dot_product_attention(q, k, v, is_causal=True, dropout_p=0.0)
    assert torch.allclose(context, reference, atol=1e-6)
    assert torch.allclose(weights.sum(dim=-1), torch.ones(3))
    assert weights.triu(1).eq(0).all()
    # Change the final position and show earlier positions cannot use it.
    future = x.clone()
    future[-1] = torch.tensor([9., -4.])
    altered_scores = (future @ wq) @ (future @ wk).T / math.sqrt(2)
    altered = altered_scores.masked_fill(~allowed, float("-inf")).softmax(-1) @ (future @ wv)
    assert torch.allclose(context[:2], altered[:2])
    residual = x + context
    mlp = F.relu(residual @ torch.tensor([[1., -1.], [0., 1.]]))
    print("Positions", labels)
    print("Input vectors\n", x)
    print("Q\n", q, "\nK\n", k, "\nV\n", v)
    print("Causal attention weights\n", weights)
    print("Context vectors\n", context)
    print("Residual plus illustrative feed-forward output\n", residual + mlp)
    print("Verified row sums, zero future weights, future isolation and agreement with PyTorch SDPA.")
    print("Illustrative block uses identity Q/K projections and omits position encoding and normalization.")


if __name__ == "__main__":
    run()
