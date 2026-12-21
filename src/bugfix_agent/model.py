"""Optional Hugging Face adapter for a quantized causal language model."""
from __future__ import annotations
import time

class HuggingFaceModel:
    """Load a selected model in 4-bit NF4 mode for a CUDA Colab GPU."""
    def __init__(self, model_id: str, max_new_tokens: int = 700, max_input_tokens: int = 8192, revision: str | None = None):
        if not model_id:
            raise ValueError("Choose a model ID after the Colab feasibility pilot.")
        try:
            import torch
            from huggingface_hub import HfApi
            from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
        except ImportError as exc:
            raise RuntimeError("Model support is missing. Install with: pip install -e '.[model]'") from exc
        if not torch.cuda.is_available():
            raise RuntimeError("This model configuration needs a CUDA GPU. In Colab, select Runtime > Change runtime type > T4 GPU.")
        self.model_id = model_id
        # Resolve a moving branch such as "main" to an immutable Hub commit.
        # Use this same SHA for tokenizer and model so the run is reproducible.
        try:
            self.revision = revision or HfApi().model_info(model_id).sha
        except Exception as exc:
            raise RuntimeError(f"Could not resolve a Hugging Face revision for {model_id!r}: {exc}") from exc
        self.max_new_tokens = max_new_tokens
        self.max_input_tokens = max_input_tokens
        self._torch = torch
        self._tokenizer = AutoTokenizer.from_pretrained(model_id, revision=self.revision)
        quantization = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.float16,
            bnb_4bit_use_double_quant=True,
        )
        load_started = time.perf_counter()
        self._model = AutoModelForCausalLM.from_pretrained(
            model_id,
            revision=self.revision,
            quantization_config=quantization,
            torch_dtype=torch.float16,
            device_map="auto",
        )
        self._model.eval()
        self.load_seconds = round(time.perf_counter() - load_started, 3)
        self.last_usage: dict[str, int | float] = {}

    def generate(self, prompt: str) -> str:
        messages = [{"role": "user", "content": prompt}]
        formatted = self._tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        encoded = self._tokenizer(
            formatted,
            return_tensors="pt",
            truncation=True,
            max_length=self.max_input_tokens,
        ).to(self._model.device)
        input_tokens = int(encoded["input_ids"].shape[-1])
        started = time.perf_counter()
        with self._torch.inference_mode():
            output = self._model.generate(
                **encoded,
                max_new_tokens=self.max_new_tokens,
                do_sample=False,
                pad_token_id=self._tokenizer.eos_token_id,
            )
        elapsed = time.perf_counter() - started
        generated_tokens = output[0, input_tokens:]
        self.last_usage = {
            "input_tokens": input_tokens,
            "output_tokens": int(generated_tokens.shape[-1]),
            "generation_seconds": round(elapsed, 3),
        }
        return self._tokenizer.decode(generated_tokens, skip_special_tokens=True).strip()


def chat_ids(tokenizer, prompt):
    """Render once and check the exact token sequence without adding a second BOS."""
    messages = [{"role": "user", "content": prompt}]
    def render(marker):
        return tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=marker)

    text = render(True)
    plain = render(False)
    if not prompt or prompt not in text or not text.startswith(plain) or not text[len(plain):].strip():
        raise ValueError("Missing full user prompt or generation marker")
    if any(token and token in prompt for token in tokenizer.all_special_tokens):
        raise ValueError("Special token in untrusted prompt")
    ids = tokenizer.encode(text, add_special_tokens=False, truncation=False)
    if not ids:
        raise ValueError("Empty model input")
    return ids


def generation_stats(tokens, stops, cap):
    if not tokens or len(tokens) > cap:
        raise ValueError("Invalid generation length")
    end = tokens[-1] in stops
    return dict(output_tokens=len(tokens), stop_token=tokens[-1], cap_hit=len(tokens) == cap,
                stop_reason="eos" if end else "length" if len(tokens) == cap else "other")


def pinned_tokenizer(spec):
    import re
    from transformers import AutoTokenizer
    if not re.fullmatch("[0-9a-f]{40}", spec["revision"]):
        raise ValueError("Immutable model revision required")
    tok = AutoTokenizer.from_pretrained(spec["id"], revision=spec["revision"],
                                        trust_remote_code=False, use_fast=True)
    if not tok.chat_template or tok.eos_token_id is None or spec["eot"] not in tok.get_vocab():
        raise ValueError("Missing native template or end token")
    from hashlib import sha256
    if (sha256(tok.chat_template.encode()).hexdigest() != spec["template_sha256"]
            or tok.eos_token_id != spec["eos_id"]
            or tok.convert_tokens_to_ids(spec["eot"]) != spec["eos_id"]):
        raise ValueError("Chat template or end token changed")
    chat_ids(tok, "Return a Python integer.")
    return tok


class PilotModel:
    """One pinned CUDA model per session. Use the exact IDs measured in planning."""
    def __init__(self, spec, config):
        import torch
        from importlib.metadata import version
        from transformers import AutoModelForCausalLM, BitsAndBytesConfig
        self.versions = {k: version(k) for k in config["packages"]}
        if self.versions != config["packages"]:
            raise RuntimeError(f"Package mismatch: {self.versions}")
        if not torch.cuda.is_available():
            raise RuntimeError("CUDA required for v2 model execution")
        self.torch = torch
        self.config = config
        self.spec = spec
        self.tokenizer = pinned_tokenizer(spec)
        start = time.perf_counter()
        self.model = AutoModelForCausalLM.from_pretrained(
            spec["id"], revision=spec["revision"], trust_remote_code=False,
            use_safetensors=True, dtype=torch.float16, device_map={"": 0},
            quantization_config=BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                bnb_4bit_compute_dtype=torch.float16, bnb_4bit_use_double_quant=True))
        self.model.eval()
        self.load_seconds = time.perf_counter() - start
        eos = self.model.generation_config.eos_token_id
        stops = eos if isinstance(eos, list) else [eos]
        self.stops = sorted({i for i in [*stops, self.tokenizer.eos_token_id,
                              self.tokenizer.convert_tokens_to_ids(spec["eot"])] if i is not None})

    def generate_ids(self, ids, cap):
        t = self.torch
        window = min(self.config["context_window"], self.model.config.max_position_embeddings)
        if len(ids) > self.config["input_limit"] or len(ids)+cap > window:
            raise ValueError("Input or context overflow")
        x = t.tensor([ids], device="cuda:0")
        t.cuda.reset_peak_memory_stats()
        t.cuda.synchronize()
        started = time.perf_counter()
        with t.inference_mode():
            out = self.model.generate(input_ids=x, attention_mask=t.ones_like(x),
                                      max_new_tokens=cap, do_sample=False, num_beams=1,
                                      eos_token_id=self.stops, pad_token_id=self.tokenizer.eos_token_id)
        t.cuda.synchronize()
        elapsed = time.perf_counter()-started
        tokens = out[0, len(ids):].tolist()
        stats = generation_stats(tokens, self.stops, cap)
        stats.update(generation_seconds=elapsed, peak_bytes=t.cuda.max_memory_allocated(),
                     gpu=t.cuda.get_device_name(0), packages=self.versions, load_seconds=self.load_seconds,
                     stop_ids=self.stops, output_ids=tokens)
        body = tokens[:-1] if stats["stop_reason"] == "eos" else tokens
        return self.tokenizer.decode(body, skip_special_tokens=False,
                                     clean_up_tokenization_spaces=False), stats
