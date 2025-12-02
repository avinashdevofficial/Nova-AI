#!/usr/bin/env python
"""
Personal AI - Terminal Chat
============================
A simple terminal interface for your Personal AI.
Great for quick interactions without starting the web server.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import config
from ai_engine import get_ai
from knowledge_base import create_knowledge_base


def print_header():
    """Print the welcome header."""
    print("\n" + "="*60)
    print(f"  🤖 {config.AI_NAME} - Personal AI Terminal")
    print("="*60)
    print(f"\n  Commands:")
    print(f"    /quit or /exit  - Exit the chat")
    print(f"    /clear          - Clear conversation history")
    print(f"    /add <text>     - Add text to knowledge base")
    print(f"    /help           - Show this help message")
    print("\n" + "-"*60 + "\n")


def main():
    print_header()
    
    # Initialize
    ai = get_ai()
    
    # Load knowledge base
    if config.ENABLE_KNOWLEDGE_BASE:
        kb = create_knowledge_base()
        ai.set_knowledge_base(kb)
    else:
        kb = None
    
    # Load model
    if not ai.load_model():
        print("\n❌ Failed to load model. Run: python download_model.py")
        sys.exit(1)
    
    print(f"\n✨ {config.AI_NAME} is ready! Start chatting:\n")
    
    conversation_history = []
    
    while True:
        try:
            # Get user input
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
            
            # Handle commands
            if user_input.startswith("/"):
                cmd = user_input.lower().split()[0]
                
                if cmd in ["/quit", "/exit", "/q"]:
                    print(f"\n👋 Goodbye! See you next time.\n")
                    break
                
                elif cmd == "/clear":
                    conversation_history = []
                    print("🧹 Conversation cleared!\n")
                    continue
                
                elif cmd == "/help":
                    print_header()
                    continue
                
                elif cmd == "/add" and kb:
                    text = user_input[4:].strip()
                    if text:
                        kb.add(text)
                        print(f"📚 Added to knowledge base!\n")
                    else:
                        print("Usage: /add <text to add>\n")
                    continue
                
                else:
                    print(f"Unknown command: {cmd}\n")
                    continue
            
            # Generate response
            print(f"\n{config.AI_NAME}: ", end="", flush=True)
            
            full_response = ""
            for token in ai.generate_stream(
                user_message=user_input,
                conversation_history=conversation_history,
            ):
                print(token, end="", flush=True)
                full_response += token
            
            print("\n")
            
            # Update history
            conversation_history.append({"role": "user", "content": user_input})
            conversation_history.append({"role": "assistant", "content": full_response})
            
            # Keep history manageable
            if len(conversation_history) > 20:
                conversation_history = conversation_history[-10:]
                
        except KeyboardInterrupt:
            print(f"\n\n👋 Goodbye!\n")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}\n")


if __name__ == "__main__":
    main()

