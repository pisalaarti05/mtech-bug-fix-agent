"""CPU smoke check: public tokenizers/configs only. Never fetch model weights."""
from hashlib import sha256
import json
from pathlib import Path
from transformers import AutoConfig
from bugfix_agent.model import pinned_tokenizer, chat_ids

cfg = json.loads(Path("configs/v2.yaml").read_text())
print("Validating both native templates")
for key, spec in cfg["models"].items():
    tok = pinned_tokenizer(spec)
    model = AutoConfig.from_pretrained(spec["id"], revision=spec["revision"], trust_remote_code=False)
    prompt = "Return only Python.\ndef add(a, b):\n    return a - b"
    ids = chat_ids(tok, prompt)
    native = tok.apply_chat_template([{"role":"user", "content":prompt}],
                                     tokenize=True, add_generation_prompt=True, return_dict=False)
    if ids != list(native) or model.max_position_embeddings < cfg["context_window"]:
        raise ValueError("Template mismatch or insufficient context")
    print("TOKENIZER", key, spec["revision"], sha256(tok.chat_template.encode()).hexdigest(),
          len(ids), tok.eos_token_id, tok.convert_tokens_to_ids(spec["eot"]), model.max_position_embeddings)
