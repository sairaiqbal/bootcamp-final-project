import streamlit as st
import sys
from pathlib import Path

# Add src directory to path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from chatbot import CustomerSupportChatbot
import time

# Page configuration
st.set_page_config(
    page_title="AI Customer Support",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enhanced Custom CSS
st.markdown("""
    <style>
    /* Main background */
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    
    /* Chat container */
    .stChatMessage {
        background-color: white;
        border-radius: 15px;
        padding: 15px;
        margin: 10px 0;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
    }
    
    /* Headers */
    h1 {
        color: white;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }
    
    h3 {
        color: white;
    }
    
    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%);
    }
    
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] .stMarkdown {
        color: white !important;
    }
    
    /* Sidebar buttons - dark with white text */
    section[data-testid="stSidebar"] .stButton button {
        background-color: #0f3460 !important;
        color: white !important;
        border: 1px solid #16a085 !important;
    }
    
    section[data-testid="stSidebar"] .stButton button:hover {
        background-color: #16a085 !important;
    }
    
    /* Sidebar X button white */
    section[data-testid="stSidebar"] button[kind="header"] {
        color: white !important;
    }
    
    /* Metrics - better visibility */
    div[data-testid="stMetricValue"] {
        font-size: 20px !important;
        font-weight: bold;
        color: white !important;
    }
    
    div[data-testid="stMetricLabel"] {
        color: white !important;
        font-size: 14px !important;
    }
    
    /* Sidebar metric values */
    section[data-testid="stSidebar"] div[data-testid="stMetricValue"] {
        color: #16a085 !important;
    }
    
    section[data-testid="stSidebar"] div[data-testid="stMetricDelta"] {
        color: white !important;
    }
    
    /* Buttons */
    .stButton button {
        border-radius: 10px;
        font-weight: bold;
        transition: all 0.3s;
    }
    
    .stButton button:hover {
        transform: scale(1.05);
        box-shadow: 0 5px 15px rgba(0,0,0,0.3);
    }
    
    /* Chat input - fixed to bottom with proper sidebar offset */
    .stChatInputContainer {
        position: fixed !important;
        bottom: 0 !important;
        background-color: white;
        border-radius: 0 !important;
        padding: 20px;
        box-shadow: 0 -2px 10px rgba(0,0,0,0.1);
        z-index: 999;
        transition: all 0.3s ease !important;
    }
    
    /* Default: sidebar open */
    section[data-testid="stSidebar"][aria-expanded="true"] ~ div .stChatInputContainer {
        left: 21rem !important;
        width: calc(100% - 21rem) !important;
    }
    
    /* Sidebar closed */
    section[data-testid="stSidebar"][aria-expanded="false"] ~ div .stChatInputContainer {
        left: 0 !important;
        width: 100% !important;
    }
    
    /* Fallback for different screen states */
    @media (min-width: 769px) {
        .stChatInputContainer {
            left: 21rem;
            width: calc(100% - 21rem);
        }
        
        body:has(section[data-testid="stSidebar"][aria-expanded="false"]) .stChatInputContainer {
            left: 0 !important;
            width: 100% !important;
        }
    }
    
    /* Add padding to main content to prevent overlap with fixed input */
    .main .block-container {
        padding-bottom: 120px !important;
    }
    
    /* Responsive chat input for mobile */
    @media (max-width: 768px) {
        .stChatInputContainer {
            left: 0 !important;
            width: 100% !important;
        }
    }
    
    /* Status badges */
    .status-badge {
        display: inline-block;
        padding: 5px 15px;
        border-radius: 20px;
        font-weight: bold;
        margin: 5px;
    }
    
    .badge-success {
        background-color: #4caf50;
        color: white;
    }
    
    .badge-warning {
        background-color: #ff9800;
        color: white;
    }
    
    .badge-info {
        background-color: #2196f3;
        color: white;
    }
    
    /* Responsive layout */
    @media (max-width: 1024px) {
        h1 {
            font-size: 1.5rem !important;
        }
        
        .stChatMessage {
            padding: 10px !important;
        }
    }
    
    @media (max-width: 768px) {
        .main {
            padding: 10px !important;
        }
        
        h1 {
            font-size: 1.2rem !important;
        }
    }
    </style>
    
    <script>
    // Dynamically adjust chat input based on sidebar state
    function adjustChatInput() {
        const sidebar = document.querySelector('section[data-testid="stSidebar"]');
        const chatInput = document.querySelector('.stChatInputContainer');
        
        if (sidebar && chatInput) {
            const sidebarWidth = sidebar.offsetWidth;
            
            if (sidebarWidth > 50) {
                // Sidebar is open
                chatInput.style.left = sidebarWidth + 'px';
                chatInput.style.width = 'calc(100% - ' + sidebarWidth + 'px)';
            } else {
                // Sidebar is closed
                chatInput.style.left = '0px';
                chatInput.style.width = '100%';
            }
        }
    }
    
    // Run on load and when sidebar changes
    window.addEventListener('load', adjustChatInput);
    
    // Observer for sidebar changes
    const observer = new MutationObserver(adjustChatInput);
    const targetNode = document.body;
    observer.observe(targetNode, { attributes: true, childList: true, subtree: true });
    
    // Also check periodically
    setInterval(adjustChatInput, 500);
    </script>
""", unsafe_allow_html=True)

# Initialize session state
if 'chatbot' not in st.session_state:
    st.session_state.chatbot = None
    st.session_state.chat_history = []
    st.session_state.initialized = False
    st.session_state.show_welcome = True

def initialize_chatbot():
    """Initialize the chatbot (only once)"""
    if not st.session_state.initialized:
        with st.spinner("🚀 Connecting to Llama 3.2 via Groq..."):
            # Ensure your .env is loaded in chatbot.py or here
            st.session_state.chatbot = CustomerSupportChatbot(
                confidence_threshold=70
            )
            st.session_state.initialized = True
        st.success("✅ Chatbot initialized and ready!")
        time.sleep(1)
        st.rerun()

def reset_conversation():
    """Reset the conversation"""
    if st.session_state.chatbot:
        st.session_state.chatbot.reset_conversation()
    st.session_state.chat_history = []
    st.session_state.show_welcome = True
    st.success("🔄 Conversation reset! Starting fresh.")
    time.sleep(1)
    st.rerun()

def display_message(role, content, confidence=None, escalated=False, sources=None, response_time=None):
    """Display a chat message with enhanced styling"""
    if role == "user":
        with st.chat_message("user", avatar="👤"):
            st.markdown(f"**You:** {content}")
    else:
        with st.chat_message("assistant", avatar="🤖"):
            st.markdown(content)
            
            # Show metadata in expandable section
            if confidence is not None:
                with st.expander("📊 Response Details", expanded=False):
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        if confidence >= 90:
                            st.metric("Confidence", f"{confidence}%", delta="Excellent", delta_color="normal")
                        elif confidence >= 70:
                            st.metric("Confidence", f"{confidence}%", delta="Good", delta_color="normal")
                        else:
                            st.metric("Confidence", f"{confidence}%", delta="Low", delta_color="inverse")
                    
                    with col2:
                        if escalated:
                            st.metric("Status", "⚠️ Escalated", delta="Human needed")
                        else:
                            st.metric("Status", "✅ Handled", delta="Bot resolved")
                    
                    with col3:
                        if sources:
                            unique_sources = list(set(sources))
                            st.metric("Sources", len(unique_sources), delta=f"{', '.join(unique_sources[:2])}")
                    
                    # Change this part in the col4 section of display_message:
                    with col4:
                        if response_time:
                            # Llama 3.2 on Groq is lightning fast, so we lower the 'Fast' threshold
                            is_fast = response_time < 0.8 
                            st.metric("Speed", f"{response_time}s", delta="🚀 Super Fast" if is_fast else "Normal")

def send_sample_question(question):
    """Send a sample question"""
    st.session_state.sample_question = question

# Sidebar
with st.sidebar:
    st.title("⚙️ Control Panel")
    
    # Initialize button
    if not st.session_state.initialized:
        st.warning("⚡ Chatbot not initialized")
        if st.button("🚀 Start Chatbot", type="primary", use_container_width=True):
            initialize_chatbot()
    else:
        st.success("✅ Chatbot Online")
    
    st.divider()
    
    # Session info
    if st.session_state.initialized and st.session_state.chatbot:
        st.subheader("📊 Session Statistics")
        summary = st.session_state.chatbot.get_session_summary()
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("💬 Messages", summary['messages_count'])
            st.metric("⚠️ Escalated", summary['escalated_count'])
        with col2:
            st.metric("📈 Avg Confidence", f"{summary['average_confidence']}%")
            st.metric("⏱️ Duration", f"{summary['duration_minutes']:.1f} min")
        
        # Progress bar for confidence
        st.progress(summary['average_confidence'] / 100)
    
    st.divider()
    

    
    # Quick questions
    st.subheader("💡 Quick Questions")
    quick_questions = {
        "📦 Shipping": "How long does shipping take?",
        "🔄 Returns": "What is your return policy?",
        "📍 Tracking": "How can I track my order?",
        "💳 Payment": "What payment methods do you accept?",
        "⏰ Delivery": "When will my order arrive?"
    }
    
    for emoji_label, question in quick_questions.items():
        if st.button(emoji_label, use_container_width=True, key=f"quick_{question}"):
            st.session_state.sample_question = question
            st.rerun()
    
    st.divider()
    
    # About section
    # Update the Tech Stack list for a more professional look
    with st.expander("ℹ️ About This Bot", expanded=False):
        st.markdown("""
        **Enterprise AI Support**
        
        🧠 **Core Engine:**
        - **Llama 3.2 3B** (Meta AI)
        - **Groq LPU™** Inference Engine
        
        🛠️ **Architecture:**
        - **RAG:** Retrieval Augmented Generation
        - **FAISS:** High-speed Vector Search
        - **S-BERT:** Neural Embeddings
        
        🎯 **Capabilities:**
        - Contextual Memory (5+ turns)
        - Automated Escalation Logic
        - Multi-document Source Attribution
        """)

# Main content
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    st.title("🤖 AI Customer Support")
    st.caption("💬 Intelligent assistance powered by AI • 24/7 Support")

# Check if chatbot is initialized
if not st.session_state.initialized:
    st.markdown("""
        <div style='background-color: rgba(255, 255, 255, 0.15); 
                    border: 2px solid rgba(255, 255, 255, 0.4); 
                    border-radius: 15px; 
                    padding: 25px; 
                    text-align: center;
                    box-shadow: 0 4px 15px rgba(0,0,0,0.2);'>
            <h3 style='color: white; margin: 0;'>👈 Click 'Start Chatbot' in the sidebar to begin!</h3>
        </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Show features while waiting
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown("<p style='color: white; text-align: center;'><strong>🚀 Fast:</strong> &lt; 1s</p>", unsafe_allow_html=True)
    with col2:
        st.markdown("<p style='color: white; text-align: center;'><strong>🎯 Accurate:</strong> 95%+</p>", unsafe_allow_html=True)
    with col3:
        st.markdown("<p style='color: white; text-align: center;'><strong>📚 Smart:</strong> RAG</p>", unsafe_allow_html=True)
    with col4:
        st.markdown("<p style='color: white; text-align: center;'><strong>🔒 Safe:</strong> 100%</p>", unsafe_allow_html=True)
    
    st.stop()

# Welcome message
if st.session_state.show_welcome and len(st.session_state.chat_history) == 0:
    with st.chat_message("assistant", avatar="🤖"):
        st.markdown("""
        ### Welcome! 👋
        
        I'm your AI customer support assistant. I can help you with:
        
        - 📦 **Shipping** - Delivery times, costs, and tracking
        - 🔄 **Returns** - Return policies and procedures  
        - 💳 **Payments** - Accepted methods and billing
        - 📍 **Orders** - Tracking and status updates
        
        **Try asking:** *"How long does shipping take?"* or click a quick question in the sidebar!
        """)
    st.session_state.show_welcome = False

# Display chat history
for message in st.session_state.chat_history:
    display_message(
        role=message['role'],
        content=message['content'],
        confidence=message.get('confidence'),
        escalated=message.get('escalated'),
        sources=message.get('sources'),
        response_time=message.get('response_time')
    )

# Handle sample questions
if 'sample_question' in st.session_state:
    user_input = st.session_state.sample_question
    del st.session_state.sample_question
else:
    user_input = st.chat_input("💬 Type your question here...", key="user_input")

if user_input:
    # Add user message to history
    st.session_state.chat_history.append({
        'role': 'user',
        'content': user_input
    })
    
    # Display user message
    display_message("user", user_input)
    
    # Generate bot response
    with st.spinner("🤖 Thinking..."):
        result = st.session_state.chatbot.chat(user_input)
    
    # Add bot message to history
    st.session_state.chat_history.append({
        'role': 'assistant',
        'content': result['response'],
        'confidence': result['confidence'],
        'escalated': result['escalated'],
        'sources': result['retrieved_sources'],
        'response_time': result['response_time']
    })
    
    # Display bot message
    display_message(
        role="assistant",
        content=result['response'],
        confidence=result['confidence'],
        escalated=result['escalated'],
        sources=result['retrieved_sources'],
        response_time=result['response_time']
    )
    
    # Rerun to update the chat
    st.rerun()

# Footer
st.divider()
col1, col2, col3 = st.columns(3)
with col1:
    st.caption("🔒 Secure & Private", unsafe_allow_html=False)
with col2:
    st.caption("⚡ Powered by AI", unsafe_allow_html=False)
with col3:
    st.caption("📊 RAG Architecture", unsafe_allow_html=False)