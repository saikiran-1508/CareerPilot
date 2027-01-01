"""Inspect real embeddings, next-token predictions, and assistant-only labels on CPU."""
from hashlib import sha256
from importlib.metadata import version
import json
import os
import platform

os.environ.setdefault("USE_TF", "0")
import torch
import torch.nn.functional as F
from transformers import AutoModelForCausalLM, AutoTokenizer

from download_model import HERE, MODEL_DIR, SPEC, verify_file


def top_tokens(logits, tokenizer):
    probabilities = logits.float().softmax(-1)
    values, ids = probabilities.topk(5)
    return [{"id": token, "piece": tokenizer.convert_ids_to_tokens(token),
             "probability": round(probability, 8)}
            for probability, token in zip(values.tolist(), ids.tolist(), strict=True)]


def run():
    torch.set_num_threads(1)
    torch.manual_seed(7)
    verify_file(MODEL_DIR / "model.safetensors", SPEC["files"]["model.safetensors"], SPEC["weights_sha256"])
    tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_DIR, local_files_only=True, torch_dtype=torch.float32,
        attn_implementation="eager").eval()

    text = "I built a FastAPI service in Python."
    encoded = tokenizer(text, add_special_tokens=False, return_tensors="pt")
    with torch.inference_mode():
        embedded = model.get_input_embeddings()(encoded["input_ids"])
        forward = model(**encoded, output_hidden_states=True, output_attentions=True, use_cache=False)
    attention = forward.attentions[0]
    assert torch.allclose(attention.sum(-1), torch.ones_like(attention.sum(-1)), atol=1e-5)
    assert attention.triu(1).abs().max().item() == 0
    architecture = {
        "embedding_table": list(model.get_input_embeddings().weight.shape),
        "input_embeddings": list(embedded.shape),
        "last_hidden_state": list(forward.hidden_states[-1].shape),
        "logits": list(forward.logits.shape),
        "layers": model.config.num_hidden_layers,
        "query_heads": model.config.num_attention_heads,
        "key_value_heads": model.config.num_key_value_heads,
        "head_dimension": model.config.hidden_size // model.config.num_attention_heads,
        "first_layer_attention_shape": list(attention.shape),
        "first_head_attention_last_row": [round(v, 6) for v in attention[0, 0, -1].tolist()],
        "causal_future_weights_max": attention.triu(1).abs().max().item(),
        "first_token_embedding_first_8": [round(v, 6) for v in embedded[0, 0, :8].tolist()],
    }
    repeated = tokenizer(" Python API Python", add_special_tokens=False, return_tensors="pt")["input_ids"]
    assert repeated[0, 0] == repeated[0, -1]
    with torch.inference_mode():
        raw_vectors = model.get_input_embeddings()(repeated)
        contextual = model(repeated, output_hidden_states=True, use_cache=False).hidden_states[-1]
    assert torch.equal(raw_vectors[0, 0], raw_vectors[0, -1])
    assert not torch.allclose(contextual[0, 0], contextual[0, -1])
    architecture["repeated_token_demo"] = {
        "text": " Python API Python", "token_ids": repeated[0].tolist(),
        "first_and_last_raw_embeddings_equal": True,
        "contextual_max_absolute_difference": round(
            (contextual[0, 0] - contextual[0, -1]).abs().max().item(), 6),
    }

    train_path = HERE.parents[1] / "phases" / "01-dataset" / "07-splits" / "instructions" / "train.jsonl"
    record = json.loads(train_path.read_bytes().splitlines()[0])
    messages = record["messages"]
    user = json.loads(messages[1]["content"])
    assert user["resume_text"].count("Python") == 1
    comparison = {}
    input_ids_by_condition = {}
    for name, resume in [("with_python", user["resume_text"]),
                         ("without_python", user["resume_text"].replace("Python and ", ""))]:
        current = [dict(message) for message in messages[:2]]
        current[1]["content"] = json.dumps(dict(user, resume_text=resume), ensure_ascii=False)
        ids = tokenizer.apply_chat_template(current, add_generation_prompt=True, return_tensors="pt")
        input_ids_by_condition[name] = ids
        with torch.inference_mode():
            result = model(ids, use_cache=False)
        comparison[name] = {
            "messages": current, "input_tokens": ids.shape[1],
            "top_5": top_tokens(result.logits[0, -1], tokenizer),
        }

    # Show the same candidate token's probability under both conditions.
    probe = comparison["with_python"]["top_5"][0]["id"]
    for name, ids in input_ids_by_condition.items():
        with torch.inference_mode():
            distribution = model(ids, use_cache=False).logits[0, -1].softmax(-1)
        comparison[name]["shared_probe_id"] = probe
        comparison[name]["shared_probe_probability"] = round(distribution[probe].item(), 8)

    continuation = tokenizer("I built a service using", add_special_tokens=False, return_tensors="pt")["input_ids"]
    steps = []
    with torch.inference_mode():
        for step in range(4):
            logits = model(continuation, use_cache=False).logits[0, -1]
            chosen = logits.argmax().item()
            steps.append({"step": step + 1, "top_5": top_tokens(logits, tokenizer), "chosen_id": chosen})
            continuation = torch.cat([continuation, torch.tensor([[chosen]])], dim=1)
            if chosen == tokenizer.eos_token_id:
                break

    prefix = tokenizer.apply_chat_template(messages[:2], add_generation_prompt=True)
    full = tokenizer.apply_chat_template(messages, add_generation_prompt=False)
    assert full[:len(prefix)] == prefix, "Chat template boundary needs inspection"
    assert len(full) <= model.config.max_position_embeddings
    labels = torch.tensor([full])
    labels[:, :len(prefix)] = -100
    input_ids = torch.tensor([full])
    with torch.inference_mode():
        trained = model(input_ids, labels=labels, use_cache=False)
        manual_loss = F.cross_entropy(trained.logits[:, :-1].reshape(-1, model.config.vocab_size),
                                      labels[:, 1:].reshape(-1), ignore_index=-100)
    assert torch.allclose(trained.loss, manual_loss, atol=1e-5)
    training = {
        "sample_id": record["sample_id"], "full_tokens": len(full), "prompt_tokens": len(prefix),
        "supervised_tokens": int(labels[:, 1:].ne(-100).sum()),
        "first_target_token_id": full[len(prefix)],
        "target_decoded": tokenizer.decode(full[len(prefix):], skip_special_tokens=False),
        "last_token_id": full[-1],
        "masked_loss": round(trained.loss.item(), 6),
        "manual_shifted_loss": round(manual_loss.item(), 6),
        "weights_updated": False,
    }
    report = {
        "model": SPEC["model_id"], "revision": SPEC["revision"],
        "runtime": {"python": platform.python_version(), "torch": version("torch"),
                    "transformers": version("transformers"), "device": "cpu",
                    "dtype": "float32", "threads": 1},
        "training_source_sha256": sha256(train_path.read_bytes()).hexdigest(),
        "architecture": architecture, "context_comparison": comparison,
        "greedy_steps": steps,
        "greedy_text": tokenizer.decode(continuation[0], skip_special_tokens=False),
        "assistant_loss": training,
    }
    output = HERE / "results" / "model.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("Embedding table", architecture["embedding_table"], "| logits", architecture["logits"])
    for name, row in comparison.items():
        print(name, row["input_tokens"], "tokens", json.dumps(row["top_5"]))
    print("Four greedy steps:", report["greedy_text"])
    print("Masked loss", training["masked_loss"], "| supervised tokens", training["supervised_tokens"])
    print("Saved results/model.json")


if __name__ == "__main__":
    run()
