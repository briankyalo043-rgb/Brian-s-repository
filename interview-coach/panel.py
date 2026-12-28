"""Small floating practice panel. Uses tkinter, which ships with Python."""
import json
import time
import tkinter as tk
from urllib.request import urlopen

URL = "http://127.0.0.1:8765/state"
root = tk.Tk()
root.title("Interview Coach (practice)")
root.attributes("-topmost", True)
root.geometry("380x320")
clock = tk.Label(root, font=("Segoe UI", 18))
question = tk.Label(root, wraplength=360, justify="left", font=("Segoe UI", 11, "bold"))
feedback = tk.Text(root, wrap="word")
clock.pack()
question.pack(padx=8)
feedback.pack(fill="both", expand=True, padx=8, pady=8)
last = {"question": None, "feedback": None, "since": time.time()}


def refresh():
    try:
        with urlopen(URL, timeout=1) as r:
            data = json.load(r)
    except OSError:
        data = {"question": "Waiting for the app to start...", "feedback": ""}
    if data["question"] != last["question"]:
        last.update(question=data["question"], since=time.time())
        question.config(text=data["question"])
    if data["feedback"] != last["feedback"]:
        last["feedback"] = data["feedback"]
        feedback.delete("1.0", "end")
        feedback.insert("1.0", data["feedback"])
    if data["question"] and not data["feedback"]:
        clock.config(text="%d:%02d" % divmod(int(time.time() - last["since"]), 60))
    root.after(1000, refresh)


refresh()
root.mainloop()
