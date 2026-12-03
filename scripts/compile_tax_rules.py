"""Generate an unapproved Gemini rules candidate from a local official-law text file."""
import argparse
from pathlib import Path
from project_a.tax_engine.compiler_llm import compile_with_gemini
from project_a.tax_engine.compiled import compile_rule_document

def main():
 p=argparse.ArgumentParser();p.add_argument("--fy",required=True,choices=["2024-25","2025-26"]);p.add_argument("--source",required=True);p.add_argument("--output",required=True);args=p.parse_args()
 text=Path(args.source).read_text(encoding="utf-8")
 urls=["https://www.indiabudget.gov.in/budget2024-25/doc/Finance_Bill.pdf","https://www.indiabudget.gov.in/budget2025-26/doc/Finance_Bill.pdf","https://www.incometax.gov.in/iec/foportal/help/individual/return-applicable-3"]
 payload=compile_rule_document(text,args.output,lambda law:compile_with_gemini(law,args.fy,urls))
 print(f"Created unapproved candidate: {args.output}. Review every parameter and source before approval.")
 print("Unresolved items:",payload.get("unresolved_items",[]))
if __name__=="__main__":main()
