"""Memory that keeps changing facts straight."""
import time
from plot import record
# region memory
class Memory:
    """Facts have a subject, a time, a source, and can be replaced but never silently lost."""
    def __init__(self): self.facts = []

    def save(self, user, subject, value, source, now):
        for f in self.facts:
            if f["user"] == user and f["subject"] == subject and f["ended"] is None: f["ended"] = now
        self.facts.append(dict(user=user, subject=subject, value=value, source=source, began=now, ended=None))

    def recall(self, user, subject, at=None):
        """The current value, or what we believed at some earlier moment."""
        for f in reversed(self.facts):
            if f["user"] == user and f["subject"] == subject:
                if (f["ended"] is None) if at is None else (f["began"] <= at and (f["ended"] is None or at < f["ended"])): return f
        return None

    def forget(self, user):
        self.facts = [f for f in self.facts if f["user"] != user]     # a real delete, for privacy requests
# endregion
if __name__ == "__main__":
    m = Memory(); m.save("u1", "city", "Pune", "chat 1", 1); m.save("u1", "city", "Delhi", "chat 9", 5); m.save("u2", "city", "Goa", "chat 3", 2)
    assert m.recall("u1", "city")["value"] == "Delhi" and m.recall("u1", "city", at=3)["value"] == "Pune" and m.recall("u2", "city")["value"] == "Goa" and m.recall("u1", "diet") is None; m.forget("u1"); assert m.recall("u1", "city") is None and m.recall("u2", "city"); record("memory", ok=True)
