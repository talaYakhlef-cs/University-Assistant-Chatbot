"""
University Assistant Chatbot - Phase 4: Core Implementation
Implements:
  1. DFA Controller: States (q0, q1, q2, q3, q4, qd) and Alphabet (S, A, R, E)
  2. PDA Stack: Tracks conversation context/topics using LIFO stack operations
"""


class DFAController:
    def __init__(self):
        self.state = "q0"
        self.accept_state = "q4"
        self.dead_state = "qd"
        self.transitions = {
            ("q0", "S"): "q1",
            ("q1", "A"): "q2",
            ("q2", "R"): "q3",
            ("q3", "A"): "q2",
            ("q3", "E"): "q4",
        }

    def step(self, symbol: str) -> str:
        next_state = self.transitions.get((self.state, symbol), self.dead_state)
        print(f"  [DFA] {self.state} --({symbol})--> {next_state}")
        self.state = next_state
        return self.state


class PDAStack:
    def __init__(self):
        self.stack = ["Z0"]  # Bottom-of-stack marker

    def push(self, item: str):
        self.stack.append(item)
        print(f"  [PDA] PUSH '{item}' | Stack: {self.stack}")

    def pop(self):
        if len(self.stack) > 1:
            removed = self.stack.pop()
            print(f"  [PDA] POP  '{removed}' | Stack: {self.stack}")
            return removed
        return None

    def is_empty_of_topics(self) -> bool:
        return self.stack == ["Z0"]


RESPONSES = {
    "Courses": (
        "You can view available courses for the semester in the university "
        "student portal under 'Course Catalog'."
    ),
    "Registration": (
        "Course registration allows you to select courses according to your "
        "academic study plan and available sections during the registration period."
    ),
    "Exams": (
        "You can check the university examination schedule on the portal to "
        "find the dates, times, and rooms of your exams."
    ),
    "University Services": (
        "The university provides library access, academic advising, IT support, "
        "student affairs, and financial services."
    ),
    "Exit": (
        "Thank you for using the University Assistant Chatbot. Goodbye!"
    ),
}


def classify_message(message: str) -> str:
    text = message.strip().lower()
    if not text:
        return "Invalid"

    if any(w in text for w in ["bye", "goodbye", "exit", "quit", "end"]):
        return "Exit"
    if any(w in text for w in ["register", "registration", "enroll", "add/drop"]):
        return "Registration"
    if any(w in text for w in ["exam", "exams", "final", "midterm", "schedule", "test"]):
        return "Exams"
    if any(w in text for w in ["course", "courses", "subject", "subjects", "class", "plan"]):
        return "Courses"
    if any(w in text for w in ["service", "services", "library", "advising", "support", "portal", "help"]):
        return "University Services"

    return "Unknown"


def run_chatbot():
    dfa = DFAController()
    pda = PDAStack()

    print("=" * 55)
    print("  University Assistant Chatbot (DFA + PDA Prototype)")
    print("=" * 55)

    # S: Start Conversation
    dfa.step("S")
    print(f"  [PDA] Initialized Stack: {pda.stack}")
    print("\nChatbot: Welcome to the University Assistant! How can I help you today?")
    print("(Ask about Courses, Registration, Exams, University Services, or type 'Exit')\n")

    while True:
        user_input = input("Student: ")
        category = classify_message(user_input)

        if category == "Exit":
            # A -> R -> E (or direct E from q3 after a question)
            if dfa.state == "q1":
                print("Chatbot: You haven't asked a question yet. Ending conversation.")
                dfa.step("E")  # Leads to qd (invalid sequence without at least one A->R)
                print(f"[STATUS] Conversation ended in state '{dfa.state}' (Rejected by DFA: needs at least one A->R).")
                break

            # Clear any remaining topics from stack before closing
            while not pda.is_empty_of_topics():
                pda.pop()

            dfa.step("E")
            print(f"Chatbot: {RESPONSES['Exit']}")
            accepted = (dfa.state == dfa.accept_state and pda.is_empty_of_topics())
            print(f"[STATUS] Accepted by DFA & PDA? {accepted} (Final state: {dfa.state}, Stack: {pda.stack})")
            break

        # Analyze step (A)
        dfa.step("A")

        if category in ("Invalid", "Unknown"):
            pda.push("TOPIC_UNKNOWN")
            dfa.step("R")
            print("Chatbot: Sorry, I didn't understand that. Please ask about Courses, Registration, Exams, University Services, or type 'Exit'.")
            pda.pop()
            print()
            continue

        # Valid category: push onto PDA stack, generate response (R), then pop topic
        topic_symbol = f"TOPIC_{category.upper().replace(' ', '_')}"
        pda.push(topic_symbol)
        dfa.step("R")
        print(f"Chatbot: {RESPONSES[category]}")
        pda.pop()
        print()


if __name__ == "__main__":
    run_chatbot()