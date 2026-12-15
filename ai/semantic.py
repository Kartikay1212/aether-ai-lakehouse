"""Optional local semantic retrieval using Sentence Transformers and Qdrant."""
import re
from pathlib import Path

class SemanticRetriever:
    def __init__(self, root=None):
        from sentence_transformers import SentenceTransformer
        from qdrant_client import QdrantClient, models
        self.encoder=SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
        self.client=QdrantClient(":memory:")
        docs=[]
        for p in sorted(Path(root or Path(__file__).parent/"knowledge").glob("*.md")):
            for i,chunk in enumerate(re.split(r"(?m)^# ",p.read_text())):
                if chunk.strip():
                    docs.append({"source":f"{p.name}#{i}","text":chunk.strip()})
        self.client.create_collection("docs",vectors_config=models.VectorParams(size=384,distance=models.Distance.COSINE))
        if docs:
            vectors=self.encoder.encode([d["text"] for d in docs],normalize_embeddings=True)
            self.client.upsert("docs",[models.PointStruct(id=i,vector=v.tolist(),payload=d) for i,(v,d) in enumerate(zip(vectors,docs))])
    def __call__(self, question):
        v=self.encoder.encode(question,normalize_embeddings=True).tolist()
        return [p.payload for p in self.client.query_points("docs",query=v,limit=2,score_threshold=0.3).points]
