import sys
import time
import subprocess
import importlib.util

print("\n======================================")
print(" LET'S TRAVEL INDIA - RERANKER TEST")
print("======================================")

# Ensure model downloads go to E drive
import os

os.environ["HF_HOME"] = r"E:\AI_Models\HuggingFace"
os.environ["HF_HUB_CACHE"] = r"E:\AI_Models\HuggingFace\hub"
os.environ["SENTENCE_TRANSFORMERS_HOME"] = r"E:\AI_Models\HuggingFace"

os.makedirs(os.environ["HF_HOME"], exist_ok=True)

# 1. Dependencies
print("\n[1/5] Checking dependencies...")

packages = {
    "sentence_transformers": "sentence-transformers",
    "torch": "torch",
}

for module, package in packages.items():
    if importlib.util.find_spec(module) is None:
        print(f"Installing {package}...")
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", package
        ])

print("[PASS] Dependencies available")

# 2. Imports
print("\n[2/5] Import validation...")

import torch
from sentence_transformers import CrossEncoder

print("[PASS] PyTorch:", torch.__version__)
print("[INFO] CUDA available:", torch.cuda.is_available())

# 3. Model loading
print("\n[3/5] Loading Cross-Encoder...")

MODEL_NAME = "cross-encoder/ms-marco-MiniLM-L-6-v2"

start = time.time()

model = CrossEncoder(
    MODEL_NAME,
    device="cpu"
)

print(f"[PASS] Model loaded in {time.time()-start:.2f} seconds")

# 4. Inference
print("\n[4/5] Running relevance test...")

query = "Golden Temple tourism in Amritsar"

documents = [
    "Golden Temple is a famous Sikh religious site in Amritsar.",
    "Manali is a popular hill station in Himachal Pradesh.",
    "Amritsar has many historical and cultural attractions.",
    "The Taj Mahal is located in Agra, Uttar Pradesh."
]

pairs = [[query, document] for document in documents]

start = time.time()
scores = model.predict(pairs)
print(f"[PASS] Inference completed in {time.time()-start:.2f} seconds")

ranked = sorted(
    zip(documents, scores),
    key=lambda x: float(x[1]),
    reverse=True
)

for rank, (document, score) in enumerate(ranked, start=1):
    print(f"\nRank: {rank}")
    print(f"Score: {float(score):.4f}")
    print(f"Document: {document}")

# 5. Validation
print("\n[5/5] Final validation...")

if "Golden Temple" in ranked[0][0]:
    print("[PASS] Relevant document ranked first")
else:
    print("[WARNING] Ranking needs review")

print("\n======================================")
print(" RERANKER TEST COMPLETED")
print("======================================")
