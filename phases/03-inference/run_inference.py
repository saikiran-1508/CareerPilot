"""Measure cached, repeated and uncached generation, saving each completed call."""
import argparse
from hashlib import sha256
from importlib.metadata import version
import json
import os
from pathlib import Path
import platform

from local_model import SPEC, generate_response, load_model
from output_checks import assess_output
from prompt_input import load_example
from save_run import save_report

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
    report = None
    try:
        master, messages, hashes = load_example(sample)
        report = {
            "completed": False, "active_run": "loading",
            "sample_id": sample, "source_split": "train", "source_sha256": hashes,
            "settings_sha256": sha256(settings_bytes).hexdigest(), "effective_full_budget": budget,
            "model": SPEC["model_id"], "revision": SPEC["revision"],
            "runtime": {"python": platform.python_version(), "torch": version("torch"),
                        "transformers": version("transformers"), "device": "cpu", "dtype": "float32",
                        "cpu_logical_cores": os.cpu_count(),
                        "processor": os.environ.get("PROCESSOR_IDENTIFIER", platform.machine()),
                        "threads": settings["threads"]},
            "loading": None, "prompt_messages": messages,
            "review_status": master["review_status"], "comparisons": {}, "runs": [],
        }
        save_report(args.output, report)
        print("Loading the verified local model...", flush=True)
        tokenizer, model, report["loading"] = load_model(settings["threads"])
        save_report(args.output, report)
        print(f"Model loaded in {report['loading']['load_seconds']} seconds.", flush=True)
        for experiment in settings["experiments"]:
            report["active_run"] = experiment["name"]
            save_report(args.output, report)
            limit = budget if experiment["budget"] == "full" else settings["short_max_new_tokens"]
            print(f"Starting {experiment['name']} with a {limit}-token budget...", flush=True)
            result = generate_response(tokenizer, model, messages, limit, experiment["use_cache"])
            result["name"] = experiment["name"]
            result["checks"] = assess_output(result["generated_text"], master)
            report["runs"].append(result)
            save_report(args.output, report)
            print(f"{result['name']}: {result['generated_tokens']} generated tokens | "
                  f"{result['generation_seconds']} seconds | {result['stop_reason']} | "
                  f"valid_email_object={result['checks']['valid_email_object']}", flush=True)
        first, repeat, uncached, short = report["runs"]
        report["comparisons"] = {
            "cached_repeat_token_ids_equal": first["generated_token_ids"] == repeat["generated_token_ids"],
            "short_cached_uncached_token_ids_equal": short["generated_token_ids"] == uncached["generated_token_ids"],
            "short_is_prefix_of_full": first["generated_token_ids"][:short["generated_tokens"]] == short["generated_token_ids"],
        }
        report["completed"], report["active_run"] = True, None
        save_report(args.output, report)
    except (OSError, ValueError, KeyError, RuntimeError) as exc:
        if report is not None:
            report["error"] = str(exc)
            save_report(args.output, report)
        parser.exit(1, f"{exc}\n")
    print(f"Saved {args.output.name}", flush=True)


if __name__ == "__main__":
    main()
