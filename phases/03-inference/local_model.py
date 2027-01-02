"""Load the pinned CPU model and measure one generation call."""
import os
from pathlib import Path
import sys
from time import perf_counter

os.environ.setdefault("USE_TF", "0")
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, GenerationConfig

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "02-llm-fundamentals"))
from download_model import MODEL_DIR, SPEC, verify_file


def load_model(threads):
    if type(threads) is not int or threads < 1:
        raise ValueError("threads must be a positive integer")
    torch.set_num_threads(threads)
    verify_file(MODEL_DIR / "model.safetensors", SPEC["files"]["model.safetensors"], SPEC["weights_sha256"])
    started = perf_counter()
    tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_DIR, local_files_only=True, torch_dtype=torch.float32,
        attn_implementation="eager").eval()
    return tokenizer, model, {
        "load_seconds": round(perf_counter() - started, 6),
        "parameters": sum(p.numel() for p in model.parameters()),
        "parameter_storage_bytes": sum(p.numel() * p.element_size() for p in model.parameters()),
        "context_limit_tokens": model.config.max_position_embeddings,
    }


def generate_response(tokenizer, model, messages, max_new_tokens, use_cache):
    if type(max_new_tokens) is not int or max_new_tokens < 1:
        raise ValueError("max_new_tokens must be a positive integer")
    if type(use_cache) is not bool:
        raise ValueError("use_cache must be true or false")
    inputs = tokenizer.apply_chat_template(messages, add_generation_prompt=True, return_tensors="pt")
    input_length = inputs.shape[1]
    if input_length + max_new_tokens > model.config.max_position_embeddings:
        raise ValueError("Prompt plus output budget exceeds the model context limit")
    config = GenerationConfig(
        max_new_tokens=max_new_tokens, do_sample=False, use_cache=use_cache,
        eos_token_id=tokenizer.eos_token_id, pad_token_id=tokenizer.pad_token_id,
        bos_token_id=tokenizer.bos_token_id)
    started = perf_counter()
    with torch.inference_mode():
        output = model.generate(input_ids=inputs, attention_mask=torch.ones_like(inputs),
                                generation_config=config)
    elapsed = perf_counter() - started
    generated = output[0, input_length:]
    ids = generated.tolist()
    if ids and ids[-1] == tokenizer.eos_token_id:
        stop_reason = "eos"
    elif len(ids) == max_new_tokens:
        stop_reason = "max_new_tokens"
    else:
        stop_reason = "other"
    return {
        "max_new_tokens": max_new_tokens, "use_cache": use_cache, "do_sample": False,
        "input_tokens": input_length, "generated_tokens": len(ids),
        "generation_seconds": round(elapsed, 6),
        "generated_tokens_per_second": round(len(ids) / elapsed, 3),
        "stop_reason": stop_reason, "generated_token_ids": ids,
        "raw_generated_text": tokenizer.decode(generated, skip_special_tokens=False,
                                               clean_up_tokenization_spaces=False),
        "generated_text": tokenizer.decode(generated, skip_special_tokens=True,
                                           clean_up_tokenization_spaces=False),
    }
