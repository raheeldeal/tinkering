"""A fake Glasshand-style device session. No network, no key.
The method names (tap, type_text, screenshot, read_sms, takeover) are MY GUESS
at the API shape. Glasshand's real docs were not reachable, so none of this is official."""
import itertools

class Session:
    """One rented 'iPhone'. The 'screen' is just a dict of named buttons and fields."""
    _ids = itertools.count(1)

    def __init__(self):
        self.id = f"sess_{next(self._ids):04d}"
        self.screen = "home"
        self.fields = {}
        self.sms_inbox = []
        self.controller = "agent"      # who holds the wheel: "agent" or "human"
        self.log = []                  # every action, like an audit trail

    def _guard(self, who, action):
        # The key idea: only one driver at a time. A human takeover locks the agent out.
        if who != self.controller:
            self.log.append((who, action, "REFUSED"))
            raise PermissionError(f"{who} cannot {action}: {self.controller} is driving")
        self.log.append((who, action, "ok"))

    def screenshot(self, who="agent"):
        self._guard(who, "screenshot")
        # Real service would return image bytes. We return text a model could read.
        buttons = {"home": ["Signup App"], "signup": ["Phone field", "Send code", "Code field", "Verify"],
                   "done": []}[self.screen]
        return {"screen": self.screen, "buttons": buttons, "fields": dict(self.fields)}

    def tap(self, target, who="agent"):
        self._guard(who, f"tap {target}")
        if self.screen == "home" and target == "Signup App":
            self.screen = "signup"
        elif self.screen == "signup" and target == "Send code":
            # The app texts a code to the device's eSIM number.
            self.sms_inbox.append("Signup App: your code is 482913")
        elif self.screen == "signup" and target == "Verify":
            if self.fields.get("Code field") == "482913":
                self.screen = "done"
            else:
                self.screen = "signup"
        return "ok"

    def type_text(self, target, text, who="agent"):
        self._guard(who, f"type {text!r} into {target}")
        self.fields[target] = text
        return "ok"

    def read_sms(self, who="agent"):
        self._guard(who, "read_sms")
        return list(self.sms_inbox)

    def takeover(self, who="human"):
        self.controller = who
        self.log.append((who, "takeover", "ok"))

    def release(self):
        self.controller = "agent"
        self.log.append(("human", "release", "ok"))
