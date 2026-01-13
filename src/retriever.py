import faiss
import pickle
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer

class DocumentRetriever:
    def __init__(self, vectorstore_path, model_name='all-MiniLM-L6-v2', top_k=8, min_similarity=45):
        """
        Initialize the Document Retriever
        
        Args:
            vectorstore_path: Path to the vectorstore folder
            model_name: Same model used for creating embeddings
            top_k: Number of top documents to retrieve (Increased for Llama 3.2)
            min_similarity: Minimum similarity score to include a document
        """
        self.vectorstore_path = Path(vectorstore_path)
        self.model_name = model_name
        self.top_k = top_k
        self.min_similarity = min_similarity
        
        # Load the embedding model
        print(f"Loading embedding model: {model_name}")
        self.embedding_model = SentenceTransformer(model_name)
        
        # Load FAISS index
        index_path = self.vectorstore_path / "faiss_index.bin"
        print(f"Loading FAISS index from: {index_path}")
        self.index = faiss.read_index(str(index_path))
        
        # Load documents and metadata
        data_path = self.vectorstore_path / "documents_metadata.pkl"
        print(f"Loading documents and metadata from: {data_path}")
        with open(data_path, 'rb') as f:
            data = pickle.load(f)
            self.documents = data['documents']
            self.metadata = data['metadata']
        
        print(f"✅ Retriever initialized with {len(self.documents)} documents")
        print(f"   Configured Top K: {self.top_k} | Min Similarity: {self.min_similarity}%")
    
    def retrieve(self, query):
        """
        Retrieve most relevant documents for a query and filter by similarity
        """
        # Convert query to embedding
        query_embedding = self.embedding_model.encode([query], convert_to_numpy=True)
        
        # Search FAISS index
        distances, indices = self.index.search(query_embedding.astype('float32'), self.top_k)
        
        # Prepare results
        results = []
        for i, (distance, idx) in enumerate(zip(distances[0], indices[0])):
            similarity = self._distance_to_similarity(distance)
            
            # ONLY include if it meets the minimum similarity threshold
            if similarity >= self.min_similarity:
                results.append({
                    'rank': i + 1,
                    'document': self.documents[idx],
                    'metadata': self.metadata[idx],
                    'distance': float(distance),
                    'similarity_score': similarity
                })
        
        return results
    
    def _distance_to_similarity(self, distance):
        """
        Convert L2 distance to similarity score (0-100)
        """
        similarity = max(0, 100 - (distance * 10))
        return round(similarity, 2)
    
    def format_context(self, retrieved_docs):
        """
        Format retrieved documents into a clean context string for Llama 3.2.
        Includes clear headers to help the LLM distinguish between sources.
        """
        if not retrieved_docs:
            return "No relevant company policy found for this query."

        context_parts = []
        for doc in retrieved_docs:
            source_name = doc['metadata']['source'].upper()
            context_parts.append(
                f"--- SOURCE: {source_name} ---\n{doc['document']}\n"
            )
        
        return "\n".join(context_parts)
    
    def print_results(self, query, results):
        """Pretty print retrieval results"""
        print("\n" + "="*70)
        print(f"QUERY: {query}")
        print(f"FOUND: {len(results)} relevant chunks")
        print("="*70)
        
        for result in results:
            print(f"\n📄 Rank {result['rank']} | Similarity: {result['similarity_score']}%")
            print(f"   Source: {result['metadata']['source']}")
            print(f"   Content Preview: {result['document'][:150]}...")
            print("-" * 35)

# Test the retriever
if __name__ == "__main__":
    retriever = DocumentRetriever(vectorstore_path="data/vectorstore", top_k=5)
    test_query = "How long does shipping take?"
    results = retriever.retrieve(test_query)
    retriever.print_results(test_query, results)
    print("\n📋 FORMATTED CONTEXT FOR LLM:")
    print(retriever.format_context(results))