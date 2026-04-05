import os
import tkinter as tk
from tkinter import scrolledtext
import threading
from dotenv import load_dotenv

load_dotenv()

AGENT_ID = os.getenv("AGENT_ID")
API_KEY = os.getenv("API_KEY")

# ── Color palette ──────────────────────────────────────────────────────────────
BG        = "#0d0d0d"
SURFACE   = "#1a1a1a"
BORDER    = "#2a2a2a"
ACCENT    = "#00e5a0"        # teal-green glow
ACCENT_DIM= "#009966"
USER_CLR  = "#a0cfff"
AGENT_CLR = "#00e5a0"
MUTED     = "#555555"
TEXT      = "#e8e8e8"
DANGER    = "#ff4d4d"

FONT_MONO = ("Courier New", 10)
FONT_UI   = ("Segoe UI", 10)
FONT_TITLE= ("Segoe UI", 13, "bold")


class ConversationApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ElevenLabs Voice Assistant")
        self.geometry("620x700")
        self.resizable(True, True)
        self.configure(bg=BG)

        self.conversation = None
        self.conversation_ref = [None]
        self.running = False

        self._build_ui()

    # ── UI Construction ────────────────────────────────────────────────────────

    def _build_ui(self):
        # ── Header ──
        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=20, pady=(18, 4))

        dot = tk.Canvas(header, width=10, height=10, bg=BG, highlightthickness=0)
        dot.create_oval(1, 1, 9, 9, fill=MUTED, outline="")
        dot.pack(side="left", padx=(0, 8), pady=4)
        self._status_dot = dot

        tk.Label(header, text="Voice Assistant", font=FONT_TITLE,
                 fg=TEXT, bg=BG).pack(side="left")

        self._status_label = tk.Label(header, text="idle",
                                      font=("Segoe UI", 9), fg=MUTED, bg=BG)
        self._status_label.pack(side="right", padx=4)

        # ── Divider ──
        tk.Frame(self, bg=BORDER, height=1).pack(fill="x", padx=20, pady=4)

        # ── Config panel ──
        cfg = tk.Frame(self, bg=SURFACE, bd=0)
        cfg.pack(fill="x", padx=20, pady=6)
        cfg.configure(highlightbackground=BORDER, highlightthickness=1)

        self._add_field(cfg, "Name",     "Aamy",  0, "_name_var")
        self._add_field(cfg, "Schedule", "Sales Meeting with Taipy at 10:00; Gym with Sophie at 17:00", 1, "_sched_var")

        # ── Chat log ──
        log_frame = tk.Frame(self, bg=SURFACE,
                             highlightbackground=BORDER, highlightthickness=1)
        log_frame.pack(fill="both", expand=True, padx=20, pady=6)

        self._log = scrolledtext.ScrolledText(
            log_frame,
            bg=SURFACE, fg=TEXT,
            font=FONT_MONO,
            bd=0, relief="flat",
            wrap="word",
            state="disabled",
            insertbackground=ACCENT,
            selectbackground=ACCENT_DIM,
        )
        self._log.pack(fill="both", expand=True, padx=4, pady=4)

        # Tag colors
        self._log.tag_config("agent",   foreground=AGENT_CLR)
        self._log.tag_config("user",    foreground=USER_CLR)
        self._log.tag_config("system",  foreground=MUTED)
        self._log.tag_config("error",   foreground=DANGER)

        # ── Button row ──
        btn_row = tk.Frame(self, bg=BG)
        btn_row.pack(fill="x", padx=20, pady=(4, 18))

        self._start_btn = self._make_btn(
            btn_row, "▶  Start", ACCENT, BG, self._start_conversation)
        self._start_btn.pack(side="left", padx=(0, 8))

        self._stop_btn = self._make_btn(
            btn_row, "■  Stop", DANGER, "#1a0000", self._stop_conversation,
            state="disabled")
        self._stop_btn.pack(side="left")

        clear_btn = self._make_btn(
            btn_row, "Clear log", BORDER, MUTED, self._clear_log, flat=True)
        clear_btn.pack(side="right")

    def _add_field(self, parent, label, default, row, attr):
        tk.Label(parent, text=label + ":", font=("Segoe UI", 9),
                 fg=MUTED, bg=SURFACE, width=10, anchor="w"
                 ).grid(row=row, column=0, sticky="w", padx=10, pady=6)
        var = tk.StringVar(value=default)
        setattr(self, attr, var)
        entry = tk.Entry(parent, textvariable=var,
                         bg=BG, fg=TEXT,
                         font=FONT_UI,
                         relief="flat", bd=0,
                         insertbackground=ACCENT,
                         highlightthickness=1,
                         highlightbackground=BORDER,
                         highlightcolor=ACCENT)
        entry.grid(row=row, column=1, sticky="ew", padx=10, pady=6)
        parent.columnconfigure(1, weight=1)

    @staticmethod
    def _make_btn(parent, text, bg, fg, cmd, state="normal", flat=False):
        relief = "flat"
        b = tk.Button(
            parent, text=text,
            bg=bg, fg=fg,
            font=("Segoe UI", 10, "bold"),
            relief=relief, bd=0,
            padx=18, pady=8,
            cursor="hand2",
            activebackground=bg,
            activeforeground=fg,
            state=state,
            command=cmd,
        )
        if flat:
            b.configure(bg=BG, fg=MUTED, font=("Segoe UI", 9))
        return b

    # ── Logging helpers ────────────────────────────────────────────────────────

    def _log_msg(self, prefix, text, tag):
        self._log.configure(state="normal")
        self._log.insert("end", f"{prefix}  {text}\n", tag)
        self._log.see("end")
        self._log.configure(state="disabled")

    def _log_agent(self, text):
        self.after(0, self._log_msg, "🤖 Agent ›", text, "agent")

    def _log_user(self, text):
        self.after(0, self._log_msg, "🎙 You   ›", text, "user")

    def _log_system(self, text):
        self.after(0, self._log_msg, "··", text, "system")

    def _log_error(self, text):
        self.after(0, self._log_msg, "✖ Error ›", text, "error")

    def _clear_log(self):
        self._log.configure(state="normal")
        self._log.delete("1.0", "end")
        self._log.configure(state="disabled")

    # ── Status dot ────────────────────────────────────────────────────────────

    def _set_status(self, label, color):
        self.after(0, lambda: (
            self._status_label.configure(text=label, fg=color),
            self._status_dot.itemconfig(1, fill=color)
        ))

    # ── Conversation logic ─────────────────────────────────────────────────────

    def _start_conversation(self):
        if self.running:
            return

        user_name = self._name_var.get().strip() or "User"
        schedule  = self._sched_var.get().strip() or "No schedule provided"

        self._start_btn.configure(state="disabled")
        self._stop_btn.configure(state="normal")
        self.running = True
        self._set_status("connecting…", ACCENT)
        self._log_system(f"Starting session for {user_name} …")

        thread = threading.Thread(
            target=self._run_conversation,
            args=(user_name, schedule),
            daemon=True,
        )
        thread.start()

    def _run_conversation(self, user_name, schedule):
        try:
            from elevenlabs.client import ElevenLabs
            from elevenlabs.conversational_ai.conversation import (
                Conversation, ConversationInitiationData
            )
            from elevenlabs.conversational_ai.default_audio_interface import (
                DefaultAudioInterface
            )

            prompt = (
                f"You are a helpful assistant. "
                f"Your interlocutor has the following schedule: {schedule}. "
                "When the user says bye or goodbye, wish them well and end the conversation."
            )
            first_message = f"Hello {user_name}, how can I help you today?"

            config = ConversationInitiationData(
                conversation_config_override={
                    "agent": {
                        "prompt": {"prompt": prompt},
                        "first_message": first_message,
                    }
                },
                dynamic_variables={},
            )

            client = ElevenLabs(api_key=API_KEY)

            def on_agent_response(response):
                self._log_agent(response)

            def on_agent_correction(original, corrected):
                self._log_system(f"[interrupted → {corrected}]")

            def on_user_transcript(transcript):
                self._log_user(transcript)
                if any(w in transcript.lower()
                       for w in ["bye", "goodbye", "see you", "quit", "exit"]):
                    self._log_system("Goodbye detected — ending session…")
                    if self.conversation_ref[0]:
                        self.conversation_ref[0].end_session()

            self.conversation = Conversation(
                client=client,
                agent_id=AGENT_ID,
                config=config,
                requires_auth=True,
                audio_interface=DefaultAudioInterface(),
                callback_agent_response=on_agent_response,
                callback_agent_response_correction=on_agent_correction,
                callback_user_transcript=on_user_transcript,
            )
            self.conversation_ref[0] = self.conversation

            self._set_status("live", ACCENT)
            self._log_system("Session started — speak now.")

            self.conversation.start_session()
            self.conversation.wait_for_session_end()

        except Exception as exc:
            self._log_error(str(exc))
        finally:
            self._on_session_ended()

    def _stop_conversation(self):
        if self.conversation_ref[0]:
            self._log_system("Stopping session…")
            try:
                self.conversation_ref[0].end_session()
                self.conversation_ref[0].wait_for_session_end()
            except Exception:
                pass

    def _on_session_ended(self):
        self.running = False
        self.conversation_ref[0] = None
        self._set_status("idle", MUTED)
        self._log_system("Session ended.")
        self.after(0, lambda: (
            self._start_btn.configure(state="normal"),
            self._stop_btn.configure(state="disabled"),
        ))


if __name__ == "__main__":
    app = ConversationApp()
    app.mainloop()