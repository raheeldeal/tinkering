"""A scripted 'agent' loop: look, decide, act, repeat. The decide step is a plain
function here. In real life it is a language model reading the screenshot."""
from device import Session

def decide(obs, sms, goal_state):
    """Pick the next action from what the screen shows. Returns (verb, args) or None."""
    if obs["screen"] == "home":
        return ("tap", ("Signup App",))
    if obs["screen"] == "signup":
        if "Phone field" not in obs["fields"]:
            return ("type", ("Phone field", "+1 555 0100"))
        if not sms:
            return ("tap", ("Send code",))
        if "Code field" not in obs["fields"]:
            code = sms[-1].split()[-1]            # read the code out of the text message
            return ("type", ("Code field", code))
        return ("tap", ("Verify",))
    return None  # screen == "done"

def run(s, max_steps=12, human_at=None, human_fix=None):
    for step in range(1, max_steps + 1):
        if human_at == step:
            print(f"  [step {step}] HUMAN takes over the device")
            s.takeover()
            human_fix(s)
            s.release()
            print(f"  [step {step}] human hands control back")
        try:
            obs = s.screenshot()
            sms = s.read_sms()
            act = decide(obs, sms, None)
            if act is None:
                print(f"  [step {step}] screen is '{obs['screen']}', task finished")
                return True
            verb, args = act
            print(f"  [step {step}] agent sees '{obs['screen']}', does {verb} {args}")
            getattr(s, "tap" if verb == "tap" else "type_text")(*args)
        except PermissionError as e:
            print(f"  [step {step}] blocked: {e}")
    return False

if __name__ == "__main__":
    print("Run 1: agent alone")
    a = Session(); ok = run(a); print(f"  result: {'done' if ok else 'failed'} in session {a.id}\n")

    print("Run 2: human takes over at step 4 (agent hit a screen it can't handle)")
    b = Session()
    def fix(sess):
        # The human types the code themselves, as if looking at the live screen.
        sess.type_text("Phone field", "+1 555 0100", who="human")
    ok = run(b, human_at=4, human_fix=fix)
    print(f"  result: {'done' if ok else 'failed'} in session {b.id}\n")

    print("Run 3: agent tries to act while the human holds the wheel")
    c = Session(); c.takeover()
    try:
        c.tap("Signup App")
    except PermissionError as e:
        print(f"  blocked: {e}")
    print("\nAudit log of run 2 (who did what):")
    for who, action, res in b.log:
        print(f"  {who:6} {action:40} {res}")
