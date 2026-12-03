"""Small local RAG retriever over official-source text chunks supplied by the researcher.

The retriever does not fetch laws or invent missing clauses. Corpus entries must carry
source URL, document title, effective FY and the exact excerpt copied from the source.
"""
import json
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class TaxLawRetriever:
    def __init__(self,corpus_path:str):
        self.docs=json.loads(Path(corpus_path).read_text(encoding="utf-8"))
        if not self.docs: raise ValueError("Law corpus is empty")
        for d in self.docs:
            for field in ("id","fy","title","source_url","text"):
                if not d.get(field): raise ValueError(f"Corpus document missing {field}")
        self.vectorizer=TfidfVectorizer(ngram_range=(1,2),stop_words="english")
        self.matrix=self.vectorizer.fit_transform([d["text"] for d in self.docs])
    def retrieve(self,query:str,fy:str,k:int=5)->list[dict]:
        eligible=[i for i,d in enumerate(self.docs) if d["fy"] in (fy,"all")]
        if not eligible:return []
        q=self.vectorizer.transform([query]); scores=cosine_similarity(q,self.matrix[eligible]).ravel()
        ranked=sorted(zip(eligible,scores),key=lambda z:z[1],reverse=True)[:k]
        return [{**self.docs[i],"score":float(score)} for i,score in ranked if score>0]
    @staticmethod
    def format_context(chunks:list[dict])->str:
        return "\n\n".join(f"SOURCE: {d['title']}\nURL: {d['source_url']}\nFY: {d['fy']}\nEXCERPT: {d['text']}" for d in chunks)
