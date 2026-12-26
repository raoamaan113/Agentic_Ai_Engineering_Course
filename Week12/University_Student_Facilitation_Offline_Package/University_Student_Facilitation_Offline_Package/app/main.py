import sys
from pathlib import Path

# Ensure the project root is available for imports.
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.assistant import FacilitationAssistant
from app.kb import retrieve


def print_help():
    print("""
Available Commands:
  :help       Show available commands
  :baseline   Switch to Baseline RAG
  :agentic    Switch to Agentic RAG
  :remember   Save a preference with consent
  :memory     View saved preferences
  :forget     Delete saved response preference
  :quit       Exit the application

You can also ask normal university facilitation questions.
""")


def show_memory(assistant):
    memory = assistant.memory
    preferences = memory.preferences(memory.session_id)

    print("\n--- MEMORY INFORMATION ---")
    print("Saved preferences:", preferences or "No saved preferences")
    print("Short-term conversation turns:", len(memory.short_term))
    print("Recorded episodes:", len(memory.episodic))
    print("--------------------------\n")


def remember_preference(assistant):
    print("\nThis feature saves a response preference.")
    consent = input("Do you give permission to save it? (yes/no): ").strip().lower()

    if consent not in ("yes", "y"):
        print("Consent not provided. Nothing was saved.\n")
        return

    print("Choose your response style:")
    print("1. Concise")
    print("2. Detailed")

    choice = input("Enter 1 or 2: ").strip()

    if choice == "1":
        value = "concise"
    elif choice == "2":
        value = "detailed"
    else:
        print("Invalid choice. Nothing was saved.\n")
        return

    saved = assistant.memory.set_user_preference(
        "response_style", value, consent=True
    )

    if saved:
        print("Preference saved successfully.\n")
    else:
        print("Preference could not be saved.\n")


def forget_preference(assistant):
    confirmation = input(
        "Are you sure you want to delete your saved response preference? (yes/no): "
    ).strip().lower()

    if confirmation in ("yes", "y"):
        deleted = assistant.memory.forget_user_preference("response_style")
        print(
            "Preference deleted.\n" if deleted
            else "No saved preference was found.\n"
        )
    else:
        print("Deletion cancelled.\n")


def baseline_answer(assistant, question):
    results = retrieve(
        question,
        chunks=assistant.chunks,
        top_k=3
    )

    if not results:
        print("\nNo relevant evidence found in the knowledge base.")
        print("Please contact the relevant university office.\n")
        return

    print("\n--- BASELINE RAG RESPONSE ---")

    citations = []

    for index, chunk in enumerate(results, start=1):
        document_id = chunk.get("document_id", "Unknown")
        if document_id not in citations:
            citations.append(document_id)

        text = chunk.get("text", "").strip()

        print(f"\nResult {index}:")
        print(text[:700])

    print("\nSources:", ", ".join(citations))
    print("-----------------------------\n")


def agentic_answer(assistant, question):
    response = assistant.handle_message(question)

    print("\n--- AGENTIC RAG RESPONSE ---")
    print("Answer:", response.get("answer", "No answer available."))
    print("Workflow state:", response.get("workflow_state"))
    print("Evidence status:", response.get("evidence_status"))
    print("Citations:", response.get("citations", []))

    route = response.get("office_route")
    if route:
        print("Recommended office:", route.get("office"))
        print("Contact channel:", route.get("channel"))

    ticket = response.get("ticket")
    if ticket:
        print("Simulated ticket:", ticket.get("ticket_id"))
        print("Ticket status:", ticket.get("status"))

    print("Escalation required:", response.get("escalation_required"))
    print("----------------------------\n")


def main():
    data_dir = ROOT / "data"
    data_dir.mkdir(exist_ok=True)

    assistant = FacilitationAssistant(
        kb_dir=data_dir / "knowledge_base",
        db_path=data_dir / "assistant_memory.sqlite3",
        directory_path=data_dir / "office_directory.json"
    )

    mode = "agentic"

    print("=" * 55)
    print(" UNIVERSITY STUDENT FACILITATION CENTER BOT")
    print(" Offline Agentic AI Systems Engineering - Lab 12")
    print("=" * 55)

    print("\nKnowledge-base documents loaded:", len(assistant.chunks))
    print("Current mode: Agentic RAG")
    print("Type :help to see available commands.")
    print("Type :quit to exit.\n")

    while True:
        try:
            message = input("You: ").strip()

            if not message:
                continue

            command = message.lower()

            if command in (":quit", ":exit"):
                print("\nThank you for using the Facilitation Bot.")
                break

            elif command == ":help":
                print_help()

            elif command == ":baseline":
                mode = "baseline"
                print("Switched to Baseline RAG mode.\n")

            elif command == ":agentic":
                mode = "agentic"
                print("Switched to Agentic RAG mode.\n")

            elif command == ":remember":
                remember_preference(assistant)

            elif command == ":memory":
                show_memory(assistant)

            elif command == ":forget":
                forget_preference(assistant)

            elif message.startswith(":"):
                print("Unknown command. Type :help for available commands.\n")

            elif mode == "baseline":
                baseline_answer(assistant, message)

            else:
                agentic_answer(assistant, message)

        except (KeyboardInterrupt, EOFError):
            print("\nApplication closed.")
            break

        except Exception as error:
            print("\nAn unexpected error occurred:", error)
            print("Please try again.\n")


if __name__ == "__main__":
    main()
