from __future__ import annotations
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import random

import torch
from tokenizers import Tokenizer, models, pre_tokenizers, trainers
from transformers import LlamaConfig, LlamaForCausalLM, PreTrainedTokenizerFast

from thesis_ml.cli import GENERATORS
from thesis_ml.ml.tinycyber import LABELS, load_events, sha256_file
from thesis_ml.processing.merging import merge
from thesis_ml.reporting.export import export
from thesis_ml.validation.quality import validate


def build_corpus(events: list[dict]) -> list[str]:
    corpus = []
    for event in events:
        payload = json.dumps(event["features"], ensure_ascii=True, sort_keys=True)
        corpus.append(
            "### Task: assess a synthetic cyber event.\n"
            f"Source: {event['source']}\nType: {event['event_type']}\n"
            f"Severity: {event['severity']}\nFeatures: {payload}\n"
            f"Assessment: {event['label']}\n"
            "This example is synthetic and is not evidence about a real system.\n"
        )
        corpus.append(
            f"A {event['event_type']} event from {event['source']} has label {event['label']}. "
            f"Its scenario is {event['scenario_id']}. Features: {payload}\n"
        )
    corpus.extend([
        "Cybersecurity triage should preserve provenance, timestamps, and uncertainty. "
        "A synthetic label is a scenario annotation, not a confirmed incident finding.",
        "A model trained only on synthetic data can learn generator artifacts and must not be used for operational security decisions.",
        "Separate scenarios before fitting preprocessing parameters to avoid train-test leakage.",
    ])
    return corpus


def load_or_generate_dataset(config: dict, dataset_path: Path) -> list[dict]:
    if dataset_path.exists():
        return load_events(dataset_path)
    rng = random.Random(config["seed"])
    start = datetime(2025, 1, 1, tzinfo=timezone.utc)
    sources = config["sources"]
    base, remainder = divmod(config["source_rows"], len(sources))
    collections = []
    for index, name in enumerate(sources):
        count = base + (index < remainder)
        if count:
            collections.append(GENERATORS[name](count, rng, start))
    events = merge(*collections)
    quality = validate(events)
    if not quality["valid"]:
        raise RuntimeError("Generated dataset failed validation: " + "; ".join(quality["issues"]))
    export(events, dataset_path.parent, ("json",), config["seed"])
    return load_events(dataset_path)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/tinycyber_model.json")
    parser.add_argument("--output", default="artifacts/tinycyber-hf")
    parser.add_argument("--dataset", default="datasets/synthetic/events.json",
                        help="Existing canonical events.json dataset; generated through the project pipeline if absent")
    parser.add_argument("--max-steps", type=int, help="Override training steps for a short GPU smoke run")
    args = parser.parse_args()
    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    random.seed(cfg["seed"])
    torch.manual_seed(cfg["seed"])
    torch.set_num_threads(cfg.get("threads", 2))
    dataset_path = Path(args.dataset)
    events = load_or_generate_dataset(cfg, dataset_path)
    training_events = [event for event in events if event.get("label") in LABELS]
    if not training_events:
        raise RuntimeError("The selected dataset contains no labelled events for supervised language-model training")
    corpus = build_corpus(training_events)

    tokenizer = Tokenizer(models.BPE(unk_token="<unk>"))
    tokenizer.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False)
    tokenizer.train_from_iterator(corpus, trainers.BpeTrainer(
        vocab_size=cfg["vocab_size"], min_frequency=2,
        special_tokens=["<unk>", "<s>", "</s>", "<pad>"]))
    hf_tokenizer = PreTrainedTokenizerFast(tokenizer_object=tokenizer, unk_token="<unk>",
                                           bos_token="<s>", eos_token="</s>", pad_token="<pad>")
    vocab_size = len(hf_tokenizer)
    token_stream = []
    for text in corpus:
        token_stream.extend(hf_tokenizer.encode(text, add_special_tokens=True))
    length = cfg["max_length"]
    blocks = [token_stream[i:i + length] for i in range(0, len(token_stream) - length, length)]
    if len(blocks) < 2:
        raise RuntimeError("Corpus is too small to create training blocks")

    model_config = LlamaConfig(
        vocab_size=vocab_size, hidden_size=cfg["hidden_size"],
        intermediate_size=cfg["intermediate_size"], num_hidden_layers=cfg["num_hidden_layers"],
        num_attention_heads=cfg["num_attention_heads"], num_key_value_heads=cfg["num_attention_heads"],
        max_position_embeddings=length, bos_token_id=hf_tokenizer.bos_token_id,
        eos_token_id=hf_tokenizer.eos_token_id, pad_token_id=hf_tokenizer.pad_token_id,
        tie_word_embeddings=False, use_cache=False)
    model = LlamaForCausalLM(model_config)
    if cfg.get("gradient_checkpointing", False):
        model.gradient_checkpointing_enable()
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model.to(device).train()
    optimizer = torch.optim.AdamW(model.parameters(), lr=cfg["learning_rate"],
                                  weight_decay=cfg.get("weight_decay", 0.01))
    sampler = random.Random(cfg["seed"])
    accumulation = cfg.get("gradient_accumulation_steps", 1)
    max_steps = getattr(args, "max_steps", None) or cfg["training_steps"]
    for step in range(max_steps):
        optimizer.zero_grad(set_to_none=True)
        aggregate_loss = 0.0
        for _ in range(accumulation):
            batch = [blocks[sampler.randrange(len(blocks))] for _ in range(cfg["batch_size"])]
            ids = torch.tensor(batch, dtype=torch.long, device=device)
            loss = model(input_ids=ids, labels=ids).loss
            (loss / accumulation).backward()
            aggregate_loss += loss.item() / accumulation
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()
        if (step + 1) % 100 == 0:
            print(f"step={step + 1} loss={aggregate_loss:.4f}", flush=True)

    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    model.eval().save_pretrained(out, safe_serialization=True)
    hf_tokenizer.save_pretrained(out)
    metadata = {"name": cfg["model_name"], "trained_from_scratch": True,
                "parameter_count": sum(parameter.numel() for parameter in model.parameters()),
                "seed": cfg["seed"], "training_rows": len(training_events),
                "dataset_path": str(dataset_path), "dataset_sha256": sha256_file(dataset_path),
                "dataset_sources": sorted({event["source"] for event in events}),
                "dataset_label_counts": {label: sum(event["label"] == label for event in training_events)
                                         for label in sorted({event["label"] for event in training_events})},
                "tokenizer_vocab_size": vocab_size, "device": device,
                "warning": "Synthetic-only toy model. Not suitable for operational triage."}
    (out / "training_metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(metadata))


if __name__ == "__main__":
    main()
