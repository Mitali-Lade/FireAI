from project_a.tax_engine.rag import TaxLawRetriever

def test_retriever_respects_financial_year():
 r=TaxLawRetriever("project_a/data/law_corpus.json")
 docs=r.retrieve("new regime slabs rebate section 87A", "2025-26", 5)
 assert docs and all(d["fy"] in ("2025-26","all") for d in docs)
 assert "Finance Bill 2025" in TaxLawRetriever.format_context(docs)
