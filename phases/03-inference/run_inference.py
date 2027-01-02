"""Run cached, repeated, uncached and short-budget generation on one training example."""
import argparse
from hashlib import sha256
from importlib.metadata import version
import json
import os
from pathlib import Path
import platform
from tempfile import NamedTemporaryFile

from local_model import SPEC, generate_response, load_model
from output_checks import assess_output
from prompt_input import load_example

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample-id", help="training example ID (default from settings.json)")
    parser.add_argument("--max-new-tokens", type=int, help="override the full output budget")
    parser.add_argument("--output", type=Path, default=HERE / "results" / "inference.json",
                        help="where to save this experiment report")
    args = parser.parse_args()
    settings_bytes = (HERE / "settings.json").read_bytes()
    settings = json.loads(settings_bytes)
    sample = args.sample_id or settings["sample_id"]
    budget = args.max_new_tokens if args.max_new_tokens is not None else settings["max_new_tokens"]
    if type(budget) is not int or budget < 1:
        parser.error("max_new_tokens must be a positive integer")
    if settings["device"] != "cpu" or settings["dtype"] != "float32" or settings["do_sample"] is not False:
        parser.error("This lesson supports greedy CPU float32 generation")
    try:
        master, messages, hashes = load_example(sample)
        print("Loading the verified local model...", flush=True)
        tokenizer, model, loading = load_model(settings["threads"])
        print(f"Model loaded in {loading['load_seconds']} seconds.", flush=True)
        results = []
        for experiment in settings["experiments"]:
            limit = budget if experiment["budget"] == "full" else settings["short_max_new_tokens"]
            print(f"Starting {experiment['name']} with a {limit}-token budget...", flush=True)
            result = generate_response(tokenizer, model, messages, limit, experiment["use_cache"])
            result["name"] = experiment["name"]
            result["checks"] = assess_output(result["generated_text"], master)
            results.append(result)
            print(f"{result['name']}: {result['generated_tokens']} generated tokens | "
                  f"{result['generation_seconds']} seconds | {result['stop_reason']} | "
                  f"valid_email_object={result['checks']['valid_email_object']}", flush=True)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(1, f"{exc}\n")
    first, repeat, uncached, short = results
    report = {
        "sample_id": sample, "source_split": "train", "source_sha256": hashes,
        "settings_sha256": sha256(settings_bytes).hexdigest(),
        "effective_full_budget": budget,
        "model": SPEC["model_id"], "revision": SPEC["revision"],
        "runtime": {"python": platform.python_version(), "torch": version("torch"),
                    "transformers": version("transformers"), "device": "cpu", "dtype": "float32",
                    "cpu_logical_cores": os.cpu_count(), "processor": platform.processor(),
                    "threads": settings["threads"]},
        "loading": loading, "prompt_messages": messages,
        "review_status": master["review_status"],
        "comparisons": {
            "cached_repeat_token_ids_equal": first["generated_token_ids"] == repeat["generated_token_ids"],
            "short_cached_uncached_token_ids_equal": short["generated_token_ids"] == uncached["generated_token_ids"],
            "short_is_prefix_of_full": first["generated_token_ids"][:short["generated_tokens"]] == short["generated_token_ids"],
        },
        "runs": results,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=args.output.parent, delete=False) as staged:
        temporary = Path(staged.name)
        try:
            staged.write((json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
        except OSError:
            staged.close()
            temporary.unlink(missing_ok=True)
            raise
    try:
        temporary.replace(args.output)
    finally:
        temporary.unlink(missing_ok=True)
    print(f"Saved {args.output.name}", flush=True)


if __name__ == "__main__":
    main()
