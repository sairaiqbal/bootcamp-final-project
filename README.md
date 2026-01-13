🤖 E-Commerce AI Support Chatbot
A RAG-powered customer support assistant using Llama 3.3, Groq, and FAISS.

📂 Project Structure
data/: Contains the knowledge base (.txt files) and the generated FAISS vector store.

src/: Core logic including the LLM handler, document retriever, and conversation memory.

ui/: Streamlit frontend for the chat interface.

.env: Configuration for API keys.

🚀 Setup & Installation
1. Configure Environment Variables (First Step)
Create a .env file in the Project Root and add your Groq API key:


2. Install Dependencies
Install the required Python packages:

pip install -r requirements.txt
Note: If proxy errors occur, run pip install httpx==0.27.2.

3. Initialize Vector Store
Generate the FAISS index from your knowledge base files:

python src/create_vectorstore.py


4. Run the Chatbot
Launch the Streamlit interface from the Project Root:

streamlit run ui/streamlit_app.py


🛠️ Tech Stack
LLM: Llama 3.3 (via Groq LPU)

Vector DB: FAISS

Embeddings: Sentence-Transformers (all-MiniLM-L6-v2)

UI: Streamlit