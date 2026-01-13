import os
from dotenv import load_dotenv
load_dotenv()
from groq import Groq
import warnings

warnings.filterwarnings('ignore')

class LLMHandler:
    """
    Handles interactions with Llama 3.2 via Groq API.
    Replaces local Flan-T5 for better reasoning and conversation.
    """
    
    # model_name defaults to Llama 3.2 3B, which is optimized for tool use and conversation
    def __init__(self, model_name="llama-3.3-70b-versatile", **kwargs):
        self.api_key = os.environ.get("GROQ_API_KEY")
        if not self.api_key:
            print("❌ ERROR: GROQ_API_KEY not found in environment variables.")
        
        self.client = Groq(api_key=self.api_key)
        self.model_name = model_name
        print(f"✅ LLM initialized with Groq ({self.model_name})")

    def generate_response(self, query, context, conversation_history=""):
        """
        Generate a professional e-commerce response using RAG.
        Includes conversation history for context-aware chatting.
        """
        print(f"\n🤖 Generating response with {self.model_name}...")
        
        # Enhanced System Prompt for Llama 3.2
        system_prompt = (
            "You are a professional and friendly e-commerce support assistant. "
            "Use the provided context to answer questions accurately. "
            "If the information is not in the context, politely inform the customer "
            "and offer to escalate to a human agent. "
            "Keep responses concise and use bullet points for lists."
        )

        # Structure the message with History, Context, and the new Query
        user_prompt = f"""
        CONVERSATION HISTORY:
        {conversation_history}

        PROVIDED POLICY CONTEXT:
        {context}

        CUSTOMER QUESTION: 
        {query}
        """

        try:
            chat_completion = self.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                model=self.model_name,
                temperature=0.3, # Lower for higher factual accuracy
                max_tokens=800,
                top_p=1.0
            )
            
            response = chat_completion.choices[0].message.content
            print(f"   Groq generated: {response[:100]}...")
            return response

        except Exception as e:
            print(f"❌ Groq Error: {e}")
            return "I apologize, but I'm having trouble connecting to my service. Please try again or contact support directly."

    def calculate_confidence(self, response, context):
        """
        Calculates a confidence score based on the model's certainty.
        Llama 3.2 is better at 'admitting' when it doesn't know.
        """
        confidence = 90  # Default high confidence for Llama 3.2
        
        low_confidence_phrases = [
            "don't know", "not mentioned", "don't have information", 
            "sorry", "unfortunately", "escalate"
        ]
        
        if any(phrase in response.lower() for phrase in low_confidence_phrases):
            confidence = 45
            
        return confidence

# --- Test Block ---
if __name__ == "__main__":
    # Ensure your .env file has GROQ_API_KEY
    llm = LLMHandler()
    
    sample_context = "Return Policy: You can return items within 30 days. Shipping: Standard takes 5 days."
    sample_query = "Can I return my shoes after 2 weeks?"
    sample_history = "Customer: Hi! Assistant: Hello, how can I help?"
    
    response = llm.generate_response(sample_query, sample_context, sample_history)
    print("\n--- FINAL TEST RESPONSE ---")
    print(response)
    print(f"\nConfidence: {llm.calculate_confidence(response, sample_context)}%")