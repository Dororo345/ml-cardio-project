"""Compare keyword rules, local MiniLM, and optional Qwen prompts on the same FAQ set."""
import argparse
import json
from pathlib import Path
import re
from statistics import median
import sys
from time import perf_counter
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from help_search import ARTICLES, keyword_answer, load_search
from sklearn.metrics import f1_score


def article_key(article):
    return article.key if article else "NONE"


def qwen_answer(url, question, with_examples):
    options = {chr(65 + index): article for index, article in enumerate(ARTICLES)}
    labels = "\n".join(f"{code} — {article.title}" for code, article in options.items())
    labels += "\nU — справка не содержит ответа"
    examples = "\n".join(f"{article.examples[0]} => {code}" for code, article in options.items())
    system = f"Подбери инструкцию для сайта. Ответь только одной буквой.\n{labels}"
    if with_examples:
        system += "\nПримеры:\n" + examples
    text = question.replace("<|im_", "< |im_")
    prompt = (f"<|im_start|>system\n{system}<|im_end|>\n"
              f"<|im_start|>user\n{text}<|im_end|>\n<|im_start|>assistant\n")
    payload = dict(prompt=prompt, seed=42, temperature=0, n_predict=12, cache_prompt=False,
                   stop=["<|im_end|>", "<|im_start|>"])
    request = Request(url.rstrip("/") + "/completion", json.dumps(payload).encode(),
                      {"Content-Type": "application/json"})
    with urlopen(request, timeout=60) as response:
        raw = json.load(response)
    code = raw["content"].strip()
    valid = re.fullmatch("[A-HU]", code)
    return (article_key(options.get(code)) if valid else "INVALID"), raw["content"], raw["tokens_evaluated"], raw["tokens_predicted"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-dir", type=Path)
    parser.add_argument("--cases", type=Path, default=HERE / "eval_cases.tsv")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--qwen-url")
    args = parser.parse_args()
    search = load_search(args.model_dir.resolve()) if args.model_dir else load_search()
    cases = [line.split("\t", 1) for line in args.cases.read_text(encoding="utf-8").splitlines()]
    approaches = {
        "keywords": lambda q: (article_key(keyword_answer(q)),),
        "semantic": lambda q: (article_key(search.answer(q, hybrid=False)),),
        "hybrid": lambda q: (article_key(search.answer(q)),),
    }
    if args.qwen_url:
        approaches["qwen_zero_shot"] = lambda q: qwen_answer(args.qwen_url, q, False)
        approaches["qwen_few_shot"] = lambda q: qwen_answer(args.qwen_url, q, True)
    args.output.mkdir(parents=True, exist_ok=True)
    results = {}
    for name, predict in approaches.items():
        rows = []
        for expected, question in cases:
            start = perf_counter()
            answer, *extra = predict(question)
            row = dict(question=question, expected=expected, answer=answer, seconds=perf_counter()-start,
                       question_tokens=len(search.tokenizer.encode(question).ids))
            if extra:
                row.update(zip(("raw_model_answer", "input_tokens", "output_tokens"), extra))
            rows.append(row)
        (args.output / f"{name}.jsonl").write_text(
            "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8",
        )
        labels = [article.key for article in ARTICLES] + ["NONE"]
        correct = sum(row["answer"] == row["expected"] for row in rows)
        results[name] = {
            "correct": correct, "total": len(rows),
            "macro_f1": float(f1_score([r["expected"] for r in rows], [r["answer"] for r in rows],
                                       labels=labels, average="macro", zero_division=0)),
            "ood_correct": sum(row["answer"] == row["expected"] == "NONE" for row in rows),
            "ood_total": sum(row["expected"] == "NONE" for row in rows),
            "median_ms": round(median(row["seconds"] for row in rows)*1000, 2),
            "mean_question_tokens": sum(row["question_tokens"] for row in rows) / len(rows),
        }
        print(name, results[name], flush=True)
    (args.output / "metrics.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
