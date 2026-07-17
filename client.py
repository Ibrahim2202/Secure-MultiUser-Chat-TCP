import socket
import threading
import tkinter as tk
from tkinter import messagebox, scrolledtext


class ChatClient:
    def __init__(self, host, port):
        self.host = host
        self.port = port
        self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

        # Main Window Setup
        self.root = tk.Tk()
        self.root.title("Secure Multi-User Chat")
        self.root.geometry("450x600")
        self.root.configure(bg="#1e1e2e")  # Dark theme background

        self.setup_login_screen()
        self.root.mainloop()

    def setup_login_screen(self):
        # Login Screen Container
        self.login_frame = tk.Frame(self.root, bg="#1e1e2e")
        self.login_frame.pack(expand=True, fill=tk.BOTH, padx=40)

        title_label = tk.Label(self.login_frame, text="💬 Secure Chat Room", font=("Segoe UI", 18, "bold"), fg="#cdd6f4",
                               bg="#1e1e2e")
        title_label.pack(pady=(0, 30))

        lbl = tk.Label(self.login_frame, text="Enter your username to join:", font=("Segoe UI", 11), fg="#bac2de",
                       bg="#1e1e2e")
        lbl.pack(pady=5, anchor="w")

        self.entry_name = tk.Entry(self.login_frame, font=("Segoe UI", 12), bg="#313244", fg="#cdd6f4",
                                   insertbackground="white", bd=0, justify="center")
        self.entry_name.pack(fill=tk.X, ipady=8, pady=10)
        self.entry_name.focus()

        self.btn_login = tk.Button(self.login_frame, text="Connect to Server", font=("Segoe UI", 11, "bold"),
                                   bg="#89b4fa", fg="#11111b", activebackground="#b4befe", bd=0, cursor="hand2",
                                   command=self.connect_to_server)
        self.btn_login.pack(fill=tk.X, ipady=8, pady=20)

    def connect_to_server(self):
        self.nickname = self.entry_name.get().strip()
        if not self.nickname:
            messagebox.showwarning("Warning", "Please enter a valid username!")
            return

        try:
            self.client.connect((self.host, self.port))

            # Hide login screen and build chat interface
            self.login_frame.pack_forget()
            self.setup_chat_screen()

            # Start background thread for continuous message reception
            receive_thread = threading.Thread(target=self.receive_messages)
            receive_thread.daemon = True
            receive_thread.start()

        except Exception as e:
            messagebox.showerror("Connection Error",
                                 "Failed to connect to the server!\nMake sure server.py is running.")

    def setup_chat_screen(self):
        self.root.title(f"Chat Room - {self.nickname}")

        # Message Display Area
        self.text_area = scrolledtext.ScrolledText(self.root, font=("Segoe UI", 11), bg="#181825", fg="#cdd6f4",
                                                   insertbackground="white", wrap=tk.WORD, bd=0)
        self.text_area.pack(pady=15, padx=15, fill=tk.BOTH, expand=True)
        self.text_area.config(state='disabled')

        # Bottom Input Frame
        input_frame = tk.Frame(self.root, bg="#1e1e2e")
        input_frame.pack(fill=tk.X, padx=15, pady=(0, 15))

        self.entry_message = tk.Entry(input_frame, font=("Segoe UI", 12), bg="#313244", fg="#cdd6f4",
                                      insertbackground="white", bd=0)
        self.entry_message.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=8, padx=(0, 10))
        self.entry_message.bind("<Return>", lambda event: self.send_message())
        self.entry_message.focus()

        self.btn_send = tk.Button(input_frame, text="Send", font=("Segoe UI", 11, "bold"), bg="#a6e3a1", fg="#11111b",
                                  activebackground="#94e2d5", bd=0, width=10, cursor="hand2", command=self.send_message)
        self.btn_send.pack(side=tk.RIGHT, ipady=6)

    def write_to_chat(self, message):
        # Thread-safe GUI updates using after()
        self.root.after(0, self._safe_append_text, message)

    def _safe_append_text(self, message):
        self.text_area.config(state='normal')
        self.text_area.insert(tk.END, message + "\n")
        self.text_area.yview(tk.END)
        self.text_area.config(state='disabled')

    def send_message(self):
        msg = self.entry_message.get().strip()
        if msg:
            full_message = f"[{self.nickname}]: {msg}"
            try:
                self.client.send(full_message.encode('utf-8'))
                self.entry_message.delete(0, tk.END)
            except Exception:
                self.write_to_chat("❌ Failed to send message. Disconnected.")
                self.client.close()

    def receive_messages(self):
        while True:
            try:
                message = self.client.recv(1024).decode('utf-8')
                if message == "NICK":
                    self.client.send(self.nickname.encode('utf-8'))
                else:
                    self.write_to_chat(message)
            except Exception:
                self.write_to_chat("⚠️ Connection to server lost!")
                self.client.close()
                break


if __name__ == "__main__":
    ChatClient('127.0.0.1', 55555)