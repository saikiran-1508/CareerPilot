"""Inspect the pinned tokenizer and decode each tokenization back to its input."""
import json
import os

os.environ.setdefault("USE_TF", "0")
from transformers import AutoTokenizer

from download_model import HERE, MODEL_DIR, SPEC


def run():
    tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR, local_files_only=True)
    examples = []
    for text in ("I built a FastAPI service in Python.", "FastAPI", "fastapi", "résumé C++"):
        ids = tokenizer.encode(text, add_special_tokens=False)
        decoded = tokenizer.decode(ids, clean_up_tokenization_spaces=False)
        assert decoded == text
        row = {
            "text": text, "word_count": len(text.split()), "token_count": len(ids),
            "tokens": [{"id": token, "piece": tokenizer.convert_ids_to_tokens(token)} for token in ids],
            "decoded": decoded,
        }
        examples.append(row)
        print(repr(text), row["word_count"], "words", len(ids), "tokens")
        for token in row["tokens"]:
            print(" ", token["id"], ascii(token["piece"]))
    folder = HERE / "results"
    folder.mkdir(exist_ok=True)
    report = {"model": SPEC["model_id"], "revision": SPEC["revision"], "examples": examples}
    (folder / "tokens.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                                       encoding="utf-8", newline="\n")


if __name__ == "__main__":
    run()
