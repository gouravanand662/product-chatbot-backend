import json
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel
import numpy as np

class Recommender:
    def __init__(self, catalog_path="product_catalog.json"):
        self.catalog_path = Path(catalog_path)
        self._load()

    def _load(self):
        with open(self.catalog_path, "r", encoding="utf-8") as f:
            self.products = json.load(f)
        # create a simple TF-IDF on combined text fields
        corpus = []
        for p in self.products:
            combined = " ".join([str(p.get("title","")), str(p.get("description","")), " ".join(p.get("tags",[]))])
            corpus.append(combined)
        self.vectorizer = TfidfVectorizer(stop_words='english')
        self.tfidf = self.vectorizer.fit_transform(corpus)

    def _filter(self, prefs):
        # basic filtering by category, budget, brand
        res = self.products
        cat = prefs.get("category")
        budget = prefs.get("budget")
        brand = prefs.get("brand")
        features = prefs.get("features")
        if cat and cat.lower() not in ["no","any","none"]:
            res = [p for p in res if cat.lower() in (p.get("category","").lower()) or cat.lower() in " ".join(p.get("tags",[])).lower()]
        if brand and brand.lower() not in ["any","no","none"]:
            res = [p for p in res if brand.lower() in p.get("brand","").lower()]
        if budget:
            try:
                if isinstance(budget, str) and budget.strip().lower() in ["no limit","none","any"]:
                    pass
                else:
                    b = float(budget)
                    res = [p for p in res if float(p.get("price", 0)) <= b]
            except:
                pass
        if features and features.lower() not in ["no","none","any"]:
            terms = [t.strip().lower() for t in features.split(",")]
            res = [p for p in res if any(t in (p.get("description","").lower() + " " + " ".join(p.get("tags",[])).lower()) for t in terms)]
        return res

    def recommend(self, prefs, top_k=5):
        filtered = self._filter(prefs)
        if not filtered:
            # return a few popular products as fallback
            return sorted(self.products, key=lambda p: p.get("rating",0), reverse=True)[:top_k]
        # Build corpus and compute similarity
        corpus = []
        for p in filtered:
            combined = " ".join([str(p.get("title","")), str(p.get("description","")), " ".join(p.get("tags",[]))])
            corpus.append(combined)
        # create vectors
        vecs = self.vectorizer.transform(corpus)
        # create a query vector from preferences text
        query_text = " ".join([str(v) for v in prefs.values() if v])
        if not query_text.strip():
            # return top by rating
            return sorted(filtered, key=lambda p: p.get("rating",0), reverse=True)[:top_k]
        qvec = self.vectorizer.transform([query_text])
        sims = linear_kernel(qvec, vecs).flatten()
        idx = np.argsort(-sims)[:top_k]
        return [filtered[i] for i in idx]