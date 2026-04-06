import time
import pytest
from bot.services.conversation import ConversationStore

def test_conversation_store_add_and_get():
    store = ConversationStore()
    user_id = 1
    
    store.add(user_id, "user", "Hello")
    store.add(user_id, "assistant", "Hi there")
    
    history = store.get(user_id)
    assert len(history) == 2
    assert history[0] == {"role": "user", "content": "Hello"}
    assert history[1] == {"role": "assistant", "content": "Hi there"}

def test_conversation_store_max_messages():
    store = ConversationStore(max_messages=2)
    user_id = 2
    
    store.add(user_id, "user", "1")
    store.add(user_id, "assistant", "2")
    store.add(user_id, "user", "3")
    
    history = store.get(user_id)
    assert len(history) == 2
    assert history[0]["content"] == "2" # The oldest message '1' is dropped
    assert history[1]["content"] == "3"

def test_conversation_store_clear():
    store = ConversationStore()
    user_id = 3
    
    store.add(user_id, "user", "Delete me")
    assert len(store.get(user_id)) == 1
    
    store.clear(user_id)
    assert len(store.get(user_id)) == 0

def test_conversation_model_selection():
    store = ConversationStore()
    user_id = 4
    
    assert store.get_model(user_id) == ""
    store.set_model(user_id, "gpt-4")
    assert store.get_model(user_id) == "gpt-4"
