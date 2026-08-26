class HandoffManager:
    """Manage cases that require human support."""

    def __init__(self):
        self.handoffs = []

    def create_handoff(self, reason, user_message):
        handoff = {
            "required": True,
            "reason": reason,
            "user_message": user_message,
        }

        self.handoffs.append(handoff)

        return handoff

    def get_handoffs(self):
        return self.handoffs

    def clear(self):
        self.handoffs = []