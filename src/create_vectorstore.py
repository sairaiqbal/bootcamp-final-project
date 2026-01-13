import os
from pathlib import Path
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
import pickle

class VectorStoreCreator:
    def __init__(self, knowledge_base_path, vectorstore_path, model_name='all-MiniLM-L6-v2'):
        self.knowledge_base_path = Path(knowledge_base_path)
        self.vectorstore_path = Path(vectorstore_path)
        self.model_name = model_name
        
        self.vectorstore_path.mkdir(parents=True, exist_ok=True)
        
        print(f"Loading embedding model: {model_name}")
        self.embedding_model = SentenceTransformer(model_name)
        print(f"✅ Model loaded! Dimension: {self.embedding_model.get_sentence_embedding_dimension()}")
        
    def load_documents(self):
        """Load and chunk documents with overlap for better Llama 3.2 context."""
        documents = []
        metadata = []
        
        txt_files = list(self.knowledge_base_path.glob("*.txt"))
        if not txt_files:
            raise ValueError(f"No .txt files found in {self.knowledge_base_path}")
        
        for file_path in txt_files:
            print(f"Processing: {file_path.name}")
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                
                # Optimized for Llama 3.2: Small chunks with overlap
                chunks = self._split_with_overlap(content, chunk_size=600, overlap=100)
                
                for i, chunk in enumerate(chunks):
                    documents.append(chunk)
                    metadata.append({
                        'source': file_path.name,
                        'chunk_id': i,
                        'category': file_path.stem
                    })
        
        return documents, metadata
    
    def _split_with_overlap(self, text, chunk_size=600, overlap=100):
        """
        Prevents losing context at the boundaries. 
        If a sentence is cut off, the next chunk starts with the end of the previous one.
        """
        chunks = []
        start = 0
        while start < len(text):
            end = start + chunk_size
            chunk = text[start:end]
            chunks.append(chunk.strip())
            # Move the start pointer back by the overlap amount
            start += (chunk_size - overlap)
        return chunks

    def create_embeddings(self, documents):
        print(f"\nCreating embeddings for {len(documents)} chunks...")
        embeddings = self.embedding_model.encode(
            documents,
            show_progress_bar=True,
            convert_to_numpy=True
        )
        return embeddings
    
    def create_faiss_index(self, embeddings):
        print("\nBuilding FAISS index...")
        dimension = embeddings.shape[1]
        index = faiss.IndexFlatL2(dimension)
        index.add(embeddings.astype('float32'))
        return index
    
    def save_vectorstore(self, index, documents, metadata):
        print("\nSaving files to disk...")
        faiss.write_index(index, str(self.vectorstore_path / "faiss_index.bin"))
        with open(self.vectorstore_path / "documents_metadata.pkl", 'wb') as f:
            pickle.dump({'documents': documents, 'metadata': metadata}, f)
        print("✅ Vector store saved successfully!")
    
    def run(self):
        documents, metadata = self.load_documents()
        embeddings = self.create_embeddings(documents)
        index = self.create_faiss_index(embeddings)
        self.save_vectorstore(index, documents, metadata)

if __name__ == "__main__":
    KNOWLEDGE_BASE_PATH = "data/knowledge_base"
    VECTORSTORE_PATH = "data/vectorstore"
    
    creator = VectorStoreCreator(KNOWLEDGE_BASE_PATH, VECTORSTORE_PATH)
    creator.run()