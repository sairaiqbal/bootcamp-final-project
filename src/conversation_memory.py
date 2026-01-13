import json
from datetime import datetime
from pathlib import Path
import uuid

class ConversationMemory:
    def __init__(self, log_dir="logs", max_history=10):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        self.max_history = max_history
        self.conversation_history = []
        self.session_id = str(uuid.uuid4())[:8]
        self.session_start = datetime.now()
        
        print(f"✅ Conversation Memory initialized (Session: {self.session_id})")
    
    def add_exchange(self, user_query, bot_response, confidence=None, escalated=False):
        exchange = {
            'timestamp': datetime.now().isoformat(),
            'user': user_query,
            'bot': bot_response,
            'confidence': confidence,
            'escalated': escalated
        }
        self.conversation_history.append(exchange)
        if len(self.conversation_history) > self.max_history:
            self.conversation_history = self.conversation_history[-self.max_history:]
        self._log_exchange(exchange)

    def get_context_string(self, last_n=5):
        recent_history = self.conversation_history[-last_n:]
        if not recent_history:
            return ""
        
        formatted_history = []
        for ex in recent_history:
            formatted_history.append(f"Customer: {ex['user']}")
            formatted_history.append(f"Support Assistant: {ex['bot']}")
        return "\n".join(formatted_history)

    def clear_history(self):
        self.conversation_history = []
        self.session_id = str(uuid.uuid4())[:8]
        self.session_start = datetime.now()

    def _log_exchange(self, exchange):
        log_file = self.log_dir / f"session_{self.session_id}.json"
        log_data = {
            'session_id': self.session_id,
            'session_start': self.session_start.isoformat(),
            'exchanges': self.conversation_history
        }
        with open(log_file, 'w', encoding='utf-8') as f:
            json.dump(log_data, f, indent=2)

    def get_session_summary(self):
        """Calculates metrics with specific keys for Streamlit UI"""
        total = len(self.conversation_history)
        escalations = sum(1 for ex in self.conversation_history if ex.get('escalated'))
        
        confidences = [ex['confidence'] for ex in self.conversation_history if ex.get('confidence')]
        avg_conf = sum(confidences) / len(confidences) if confidences else 0
        
        duration = datetime.now() - self.session_start
        
        return {
            'session_id': self.session_id,
            'messages_count': total,
            'escalated_count': escalations,
            'average_confidence': round(avg_conf, 1),
            'duration_minutes': round(duration.total_seconds() / 60, 2)
        }