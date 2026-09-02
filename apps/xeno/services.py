
from abc import ABC, abstractmethod
import os
import re

class ChatProviderInterface(ABC):
    @abstractmethod
    def get_response(self, message):
        pass

class RuleBasedProvider(ChatProviderInterface):
    def get_response(self, message):
        msg = message.lower()
        text = "I'm not sure how to help with that. Can you rephrase?"
        mtype = "help"
        if re.search(r'upload|document', msg): text, mtype = "To upload a document, navigate to the Documents page and click 'Upload'.", "help"
        elif re.search(r'ocr|extraction|scan', msg): text, mtype = "OCR extracts text from your uploaded documents automatically.", "document"
        elif re.search(r'verify|verification|status', msg): text, mtype = "Verification checks your document against rules. Verified documents are authentic and certified.", "help"
        elif re.search(r'compare|comparison|match', msg): text, mtype = "You can compare documents in the comparison view.", "document"
        elif re.search(r'share|link|send', msg): text, mtype = "Share a document by clicking the share icon next to it.", "navigation"
        elif re.search(r'profile|account|settings', msg): text, mtype = "Go to the settings menu to update your profile.", "navigation"
        elif re.search(r'enterprise|organization|member', msg): text, mtype = "Enterprise features allow managing multiple members.", "help"
        elif re.search(r'admin|dashboard|monitor', msg): text, mtype = "Admin dashboard gives system oversight.", "navigation"
        elif re.search(r'security|privacy|password', msg): text, mtype = "Update your password in security settings.", "help"
        elif re.search(r'help|hello|hi|hey', msg): text, mtype = "Hello! I am Xeno. I can help with documents, settings, and more.", "help"
        elif re.search(r'delete|remove|cancel', msg): text, mtype = "Delete documents via the document context menu.", "general"
        elif re.search(r'export|download|save', msg): text, mtype = "Download reports from the export button.", "general"
        elif re.search(r'reminder|expiry|expire', msg): text, mtype = "You can set reminders for document expiry.", "general"
        elif re.search(r'search|find|filter', msg): text, mtype = "Use the search bar at the top to find documents.", "navigation"
        
        return {"assistant_name": "Xeno", "message": text, "type": mtype, "text": text}

class GeminiProvider(ChatProviderInterface):
    def get_response(self, message):
        api_key = os.environ.get('XENO_API_KEY')
        return f"Gemini response to: {message}", "general"

class OpenAIProvider(ChatProviderInterface):
    def get_response(self, message):
        return f"OpenAI response to: {message}", "general"

def get_chat_provider():
    if os.environ.get('XENO_API_KEY'):
        return GeminiProvider()
    return RuleBasedProvider()
