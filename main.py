"""
main.py — CLI entry point for MedRAG-Agent.

Usage:
    python main.py --query "First-line treatment for T2DM with CKD?"
    python main.py --input data/sample_queries.json --mode batch
    python main.py --mode demo
"""
import json, logging, os, sys
from pathlib import Path
from typing import Optional

def setup_logging(debug=False):
    logging.basicConfig(level=logging.DEBUG if debug else logging.INFO,
        format="%(asctime)s | %(name)s | %(levelname)s | %(message)s", datefmt="%H:%M:%S")

def check_api_key():
    if not os.getenv("ANTHROPIC_API_KEY"):
        print("Error: ANTHROPIC_API_KEY not set.")
        print("Set it with: export ANTHROPIC_API_KEY=your-key")
        sys.exit(1)

def display_result(result, query):
    print(f"\n{'='*65}")
    print(f"Query: {query}")
    print(f"{'='*65}")
    u = result.get("uncertainty")
    print(f"Query type:    {result.get('query_type','unknown')}")
    print(f"Tools invoked: {', '.join(result.get('tool_plan',[]))}")
    print(f"Evidence:      {len(result.get('all_chunks',[]))} chunks")
    print(f"Conflicts:     {len(result.get('conflicts',[]))}")
    print(f"Confidence:    {f'{u.confidence_score:.0%}' if u else 'N/A'}")
    print(f"Loops:         {result.get('reflection_count',0)}")
    print(f"\n{result.get('final_response','No response generated.')}")
    citations = result.get("citations",[])
    if citations:
        print(f"\nCitations:")
        for c in citations[:6]:
            pmid = c.get("pmid","")
            title = c.get("title","")[:60]
            line = f"  [{c['index']}] [{c['source'].upper()}]"
            if title: line += f" {title}"
            if pmid: line += f" (PMID {pmid})"
            print(line)

def run_single(query, patient_context=None, save_output=None):
    from agent.graph import run_query
    print(f"Running MedRAG-Agent...")
    result = run_query(query, patient_context=patient_context)
    display_result(result, query)
    if save_output:
        Path(save_output).parent.mkdir(parents=True, exist_ok=True)
        with open(save_output,"w") as f: json.dump(result, f, indent=2, default=str)
        print(f"\nSaved to {save_output}")
    return result

def run_batch(input_file, save_output=None):
    from agent.graph import run_query
    with open(input_file) as f: queries = json.load(f)
    print(f"Running batch of {len(queries)} queries...")
    results = []
    for i, item in enumerate(queries):
        q = item.get("query", item.get("question",""))
        print(f"\n[{i+1}/{len(queries)}] {q[:70]}...")
        result = run_query(q, patient_context=item.get("patient_context"))
        display_result(result, q)
        results.append({"query": q, "result": {"query_type": result.get("query_type"),
            "final_response": result.get("final_response"),
            "confidence": result.get("uncertainty").confidence_score if result.get("uncertainty") else None,
            "reflection_count": result.get("reflection_count")}})
    if save_output:
        with open(save_output,"w") as f: json.dump(results, f, indent=2, default=str)

def run_demo():
    from agent.graph import run_query
    examples = [
        "What is the first-line treatment for type 2 diabetes with CKD stage 3?",
        "Are there interactions between warfarin and amoxicillin?",
        "Summarize evidence on SGLT2 inhibitors for heart failure",
    ]
    print("\nMedRAG-Agent Interactive Demo")
    print("Example queries:")
    for i, q in enumerate(examples, 1): print(f"  {i}. {q}")
    while True:
        try:
            query = input("\nClinical query (Ctrl+C to exit): ").strip()
            if not query: continue
            run_single(query)
        except KeyboardInterrupt:
            print("\nExiting."); break

if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description="MedRAG-Agent CLI")
    p.add_argument("--query", "-q", help="Clinical query string")
    p.add_argument("--input", "-i", help="JSON file with queries (batch mode)")
    p.add_argument("--mode", "-m", default="single", choices=["single","batch","demo"])
    p.add_argument("--age", type=int, help="Patient age")
    p.add_argument("--conditions", help="Comma-separated patient conditions")
    p.add_argument("--medications", help="Comma-separated current medications")
    p.add_argument("--save", "-s", help="Save results to JSON")
    p.add_argument("--debug", action="store_true")
    args = p.parse_args()

    setup_logging(args.debug)
    check_api_key()

    patient_ctx = None
    if args.age or args.conditions or args.medications:
        patient_ctx = {}
        if args.age: patient_ctx["age"] = args.age
        if args.conditions: patient_ctx["conditions"] = [c.strip() for c in args.conditions.split(",")]
        if args.medications: patient_ctx["current_medications"] = [m.strip() for m in args.medications.split(",")]

    if args.mode == "demo":
        run_demo()
    elif args.mode == "batch" and args.input:
        run_batch(args.input, args.save)
    elif args.query:
        run_single(args.query, patient_ctx, args.save)
    else:
        print("Provide --query or use --mode batch with --input"); sys.exit(1)
