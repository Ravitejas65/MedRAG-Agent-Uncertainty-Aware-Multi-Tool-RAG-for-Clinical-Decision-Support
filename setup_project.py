"""
setup_project.py — First-time setup script for MedRAG-Agent.
Run once after: pip install -r requirements.txt
"""
import os, sys
from pathlib import Path

def check_python():
    if sys.version_info < (3,10): print("❌  Python 3.10+ required"); sys.exit(1)
    print(f"✅  Python {sys.version_info.major}.{sys.version_info.minor}")

def check_deps():
    pkgs = [("anthropic","anthropic"),("langgraph","langgraph"),("langchain","langchain"),
            ("chromadb","chromadb"),("sentence_transformers","sentence-transformers"),
            ("rank_bm25","rank-bm25"),("Bio","biopython"),("pypdf","pypdf"),("rich","rich")]
    all_ok = True
    for mod, pkg in pkgs:
        try: __import__(mod); print(f"✅  {pkg}")
        except ImportError: print(f"❌  {pkg} — pip install {pkg}"); all_ok = False
    return all_ok

def check_keys():
    ok = True
    for key, desc, req in [("ANTHROPIC_API_KEY","Required",True),("NCBI_API_KEY","Recommended",False),("OPENFDA_API_KEY","Optional",False)]:
        v = os.getenv(key)
        if v: print(f"✅  {key}: {v[:8]}...{v[-4:]} ({desc})")
        else:
            print(f"{'❌' if req else '⚠️ '}  {key}: Not set ({desc})")
            if req: ok = False
    return ok

def create_dirs():
    for d in ["data/guidelines","data/vectorstore","results"]:
        Path(d).mkdir(parents=True, exist_ok=True); print(f"✅  {d}/")

def build_index():
    pdfs = list(Path("data/guidelines").glob("**/*.pdf"))
    if not pdfs:
        print("\n⚠️   No PDFs in data/guidelines/ — guidelines tool will use placeholders")
        print("    Download PDFs from NICE/ADA/AHA and re-run to enable guidelines RAG")
        return
    sys.path.insert(0,"."); from tools.guidelines_tool import GuidelinesTool
    n = GuidelinesTool().build_index("data/guidelines/")
    print(f"✅  Indexed {n} chunks from {len(pdfs)} PDFs")

def smoke_test():
    sys.path.insert(0,".")
    try:
        from agent.state import EvidenceChunk, UncertaintyReport
        from evaluation.metrics import compute_f1, compute_ece
        assert compute_f1("metformin","metformin") == 1.0
        assert compute_ece([0.9]*10,[1.0]*10) < 0.15
        print("✅  Smoke test passed")
        return True
    except Exception as e:
        print(f"❌  Smoke test failed: {e}"); return False

if __name__ == "__main__":
    print("\nMedRAG-Agent — First-time Setup"); print("="*55)
    print("\n[1/5] Python version"); check_python()
    print("\n[2/5] Dependencies"); deps_ok = check_deps()
    print("\n[3/5] API keys"); keys_ok = check_keys()
    print("\n[4/5] Directories + index"); create_dirs(); build_index()
    print("\n[5/5] Smoke test"); smoke_ok = smoke_test()
    print("\n"+"="*55)
    status = "✅  Ready" if (deps_ok and keys_ok and smoke_ok) else "⚠️   Partial setup"
    print(f"  Status: {status}")
    print("  Quick start: python main.py --query 'First-line treatment for T2DM?'")
    print("  Batch mode:  python main.py --input data/sample_queries.json --mode batch")
    print("  Benchmarks:  python -m evaluation.benchmark --dataset sample")
    print("="*55)
