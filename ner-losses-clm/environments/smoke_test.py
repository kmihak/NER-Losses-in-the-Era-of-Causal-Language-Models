#!/usr/bin/env python3
"""Offline environment check using a tiny random causal model, not a study run."""

import argparse
from datetime import datetime, timezone
from importlib import metadata
import json
import os
from pathlib import Path
import platform


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def check(require_cuda, expected_gpus):
    # No model/tokenizer downloads, remote code, corpora, or pretrained weights.
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    import accelerate
    import bitsandbytes as bnb
    import peft
    import torch
    import transformers
    import yaml
    from peft import LoraConfig, TaskType, get_peft_model
    from seqeval.metrics.sequence_labeling import get_entities
    from transformers import LlamaConfig, LlamaForTokenClassification

    torch.manual_seed(0)
    available = torch.cuda.is_available()
    require(not require_cuda or available, "CUDA is required but unavailable")
    count = torch.cuda.device_count() if available else 0
    if expected_gpus is not None:
        require(count == expected_gpus, f"Expected {expected_gpus} visible GPUs, got {count}")
    # CPU during image build; CUDA only when explicitly requested on a GPU node.
    device = torch.device("cuda:0" if require_cuda else "cpu")
    config = LlamaConfig(
        vocab_size=32, hidden_size=32, intermediate_size=64,
        num_hidden_layers=2, num_attention_heads=4, num_key_value_heads=2,
        max_position_embeddings=32, num_labels=3, pad_token_id=0,
        classifier_dropout=0.0, attention_dropout=0.0, use_cache=False,
        attn_implementation="eager",
    )
    lora = LoraConfig(
        task_type=TaskType.TOKEN_CLS, r=2, lora_alpha=4, lora_dropout=0.0,
        target_modules=["q_proj", "v_proj"], modules_to_save=["score"], bias="none",
    )
    model = get_peft_model(LlamaForTokenClassification(config), lora).to(device)
    trainable = {name: param for name, param in model.named_parameters() if param.requires_grad}
    adapters = {name: param for name, param in trainable.items() if "lora_" in name}
    head = {name: param for name, param in trainable.items() if ".score.modules_to_save." in name}
    require(bool(adapters) and bool(head), "LoRA adapters and task head must both be trainable")
    require(set(trainable) == set(adapters) | set(head), "Unexpected trainable backbone parameters")
    ids = torch.tensor([[1, 3, 4, 5, 0, 0], [1, 6, 7, 8, 9, 0]], device=device)
    mask = ids.ne(0).long()
    labels = torch.tensor([[-100, 0, 1, 2, -100, -100], [-100, 0, 1, 2, 0, -100]], device=device)
    model.eval()
    with torch.no_grad():
        logits = model(input_ids=ids, attention_mask=mask).logits
        changed = ids.clone()
        changed[:, 3] = 10
        later = model(input_ids=changed, attention_mask=mask).logits
        require(torch.allclose(logits[:, :3], later[:, :3], atol=1e-6, rtol=1e-5),
                "A future token changed earlier predictions; expected causal attention")
    model.train()
    result = model(input_ids=ids, attention_mask=mask, labels=labels)
    require(bool(torch.isfinite(result.loss)), "Non-finite token-classification loss")
    expected_loss = torch.nn.functional.cross_entropy(
        result.logits.reshape(-1, 3), labels.reshape(-1), ignore_index=-100,
    )
    require(torch.allclose(result.loss, expected_loss), "Ignored-label CE behavior changed")
    result.loss.backward()
    for group_name, group in (("adapters", adapters), ("head", head)):
        require(all(param.grad is not None and bool(torch.isfinite(param.grad).all())
                    for param in group.values()), f"Missing/non-finite gradients in {group_name}")
        require(any(bool(param.grad.ne(0).any()) for param in group.values()),
                f"No nonzero gradient in {group_name}")
    require(all(param.grad is None for param in model.parameters() if not param.requires_grad),
            "A frozen parameter accumulated gradients")
    # seqeval has inclusive end indices; this only checks the installed API.
    require(get_entities(["B-X", "I-X", "O"]) == [("X", 0, 1)], "Unexpected seqeval span API")
    gpu_info = []
    if require_cuda:
        for index in range(count):
            value = torch.ones((8, 8), device=f"cuda:{index}")
            require(bool((value @ value).eq(8).all()), f"CUDA operation failed on GPU {index}")
            props = torch.cuda.get_device_properties(index)
            gpu_info.append({"index": index, "name": props.name, "memory_bytes": props.total_memory})
        quantized, state = bnb.functional.quantize_4bit(
            torch.randn(128, 128, device=device, dtype=torch.float16), quant_type="nf4",
        )
        restored = bnb.functional.dequantize_4bit(quantized, state)
        require(bool(torch.isfinite(restored).all()), "bitsandbytes CUDA NF4 check failed")
        torch.cuda.synchronize()
    return {
        "status": "passed", "kind": "synthetic_environment_smoke_not_experiment",
        "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
        "python": platform.python_version(), "torch": torch.__version__,
        "transformers": transformers.__version__, "peft": peft.__version__,
        "accelerate": accelerate.__version__, "bitsandbytes": bnb.__version__,
        "seqeval": metadata.version("seqeval"), "pyyaml": yaml.__version__,
        "torch_cuda_runtime": torch.version.cuda, "device": str(device),
        "cuda_available": available, "visible_gpus": count, "gpus_checked": gpu_info,
        "attention_backend": "eager", "seed": 0,
        "model_config": config.to_dict(), "lora_rank": 2, "lora_alpha": 4,
        "lora_dropout": 0.0, "lora_targets": ["q_proj", "v_proj"],
        "modules_to_save": ["score"],
        "trainable_parameters": {name: param.numel() for name, param in trainable.items()},
        "trainable_count": sum(param.numel() for param in trainable.values()),
        "total_count": sum(param.numel() for param in model.parameters()),
        "limitations": "No pretrained loading, duplication, partial unmasking, corpus alignment, or study evaluation tested.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-cuda", action="store_true")
    parser.add_argument("--expected-gpus", type=int)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.expected_gpus is not None and (args.expected_gpus < 1 or not args.require_cuda):
        parser.error("--expected-gpus must be positive and requires --require-cuda")
    # Fail before checking if the requested evidence path is already occupied.
    if args.output is not None and args.output.exists():
        parser.error(f"Output already exists: {args.output}")
    report = check(args.require_cuda, args.expected_gpus)
    if args.output is not None:
        with args.output.open("x", encoding="utf-8") as output:
            json.dump(report, output, indent=2, sort_keys=True)
            output.write("\n")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
