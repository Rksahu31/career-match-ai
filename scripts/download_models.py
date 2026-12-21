"""Save the embedding model without importing PyTorch during download."""
from pathlib import Path
from huggingface_hub import snapshot_download


project = Path(__file__).resolve().parent.parent
target = project / ".models" / "all-MiniLM-L6-v2"
target.parent.mkdir(parents=True, exist_ok=True)
snapshot_download(repo_id="sentence-transformers/all-MiniLM-L6-v2", local_dir=target,
                  allow_patterns=["*.json", "*.txt", "*.safetensors", "1_Pooling/*"])
print(f"Saved embedding model to {target}")
