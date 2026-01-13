from retriever import DocumentRetriever
from llm_handler import LLMHandler
from conversation_memory import ConversationMemory
import time

class CustomerSupportChatbot:
    def __init__(self,
                 vectorstore_path="data/vectorstore",
                 confidence_threshold=75,  # Adjusted for Llama 3.2
                 top_k=5): # Increased for better Llama context

        print("=" * 70)
        print("INITIALIZING LLAMA 3.2 CUSTOMER SUPPORT CHATBOT")
        print("=" * 70)

        self.confidence_threshold = confidence_threshold

        print("\n[1/3] Loading Document Retriever...")
        self.retriever = DocumentRetriever(
            vectorstore_path=vectorstore_path,
            top_k=top_k
        )

        print("\n[2/3] Connecting to Groq (Llama 3.2)...")
        # Removed use_small_model as Llama 3.2 handles all logic
        self.llm = LLMHandler()

        print("\n[3/3] Initializing Conversation Memory...")
        self.memory = ConversationMemory()

        print("\n" + "=" * 70)
        print("✅ CHATBOT ONLINE!")
        print(f"Session ID: {self.memory.session_id}")
        print("=" * 70 + "\n")

    def chat(self, user_query):
        print(f"\n💬 User: {user_query}")
        print("-" * 70)

        start_time = time.time()

        # 1️⃣ Handle greetings / small talk first
        basic_response = self._handle_basic_queries(user_query)
        if basic_response:
            elapsed = time.time() - start_time
            self.memory.add_exchange(user_query, basic_response, 100, False)
            return {
                "response": basic_response,
                "confidence": 100,
                "escalated": False,
                "retrieved_sources": ["system_greeting"],
                "response_time": round(elapsed, 2)
            }

        # 2️⃣ RAG Retrieval
        print("🔍 Searching knowledge base...")
        retrieved_docs = self.retriever.retrieve(user_query)
        
        # Check if the query is relevant to the business
        if not self._is_relevant_query(user_query, retrieved_docs):
            elapsed = time.time() - start_time
            response = ("I'm specialized in our store's policies. "
                        "I can help with shipping, returns, payments, or order tracking. "
                        "How can I help with one of those?")
            
            self.memory.add_exchange(user_query, response, 100, False)
            return {
                "response": response,
                "confidence": 100,
                "escalated": False,
                "retrieved_sources": ["out_of_scope"],
                "response_time": round(elapsed, 2)
            }

        # 3️⃣ Build Context and History
        context = self.retriever.format_context(retrieved_docs)
        history_string = self.memory.get_context_string(last_n=5) # More history for Llama

        # 4️⃣ Generate Professional Response with Llama 3.2
        response = self.llm.generate_response(
            query=user_query, 
            context=context, 
            conversation_history=history_string
        )

        # 5️⃣ Calculate Confidence and Escalation
        confidence = self.llm.calculate_confidence(response, context)
        escalated = confidence < self.confidence_threshold

        if escalated:
            response += "\n\n⚠️ *I've escalated this to a human agent to ensure you get the right help.*"

        # Log to memory
        self.memory.add_exchange(user_query, response, confidence, escalated)

        elapsed = time.time() - start_time
        print(f"⏱️ Response time: {elapsed:.2f}s")

        return {
            "response": response,
            "confidence": confidence,
            "escalated": escalated,
            "retrieved_sources": list(set([doc["metadata"]["source"] for doc in retrieved_docs])),
            "response_time": round(elapsed, 2)
        }

    def _is_relevant_query(self, query, retrieved_docs):
        """Filters out non-e-commerce chatter and low-similarity results."""
        query_lower = query.lower()
        
        # Blacklist for completely unrelated topics
        forbidden = ['weather', 'politics', 'joke', 'recipe', 'math', 'sports']
        if any(word in query_lower for word in forbidden):
            return False
            
        # If no documents are found with at least 45% similarity
        if not retrieved_docs:
            return False
            
        return True

    def _handle_basic_queries(self, query):
        """Standard greetings and helpful bot intro."""
        query_lower = query.lower().strip()
        
        if any(g in query_lower for g in ['hi', 'hello', 'hey', 'start']):
            return "Hello! I'm your AI Support Assistant. I can answer questions about shipping, returns, and tracking. What's on your mind?"
        
        if any(g in query_lower for g in ['bye', 'goodbye', 'thanks', 'thank you']):
            return "You're very welcome! Have a great day. Feel free to come back if you need more help."
            
        return None

    def reset_conversation(self):
        self.memory.clear_history()

    def get_session_summary(self):
        return self.memory.get_session_summary()