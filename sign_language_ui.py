import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import cv2
import pyttsx3
import numpy as np

class SignLanguageApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sign Language to Text Converter")
        self.root.geometry("800x600")
        self.root.configure(bg="white")

        # Track camera state
        self.running = True  

        # Camera feed / placeholder
        self.video_label = tk.Label(root, bg="black", width=640, height=360)
        self.video_label.pack(pady=10)

        # Detected gesture
        self.detected_label = tk.Label(root, text="Detected Sign: None",
                                       font=("Arial", 20, "bold"),
                                       fg="blue", bg="white")
        self.detected_label.pack(pady=5)

        # Text output
        self.text_output = tk.Text(root, height=5, width=70, font=("Arial", 14))
        self.text_output.pack(pady=10)

        # Buttons
        btn_frame = tk.Frame(root, bg="white")
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="Start", width=12, command=self.start_recognition).grid(row=0, column=0, padx=5)
        tk.Button(btn_frame, text="Clear", width=12, command=self.clear_text).grid(row=0, column=1, padx=5)
        tk.Button(btn_frame, text="Save", width=12, command=self.save_text).grid(row=0, column=2, padx=5)
        tk.Button(btn_frame, text="Speak", width=12, command=self.speak_text).grid(row=0, column=3, padx=5)
        tk.Button(btn_frame, text="Stop", width=12, command=self.stop_app).grid(row=0, column=4, padx=5)  # NEW

        # Try to open webcam
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            self.cap = None
            self.show_placeholder()
        else:
            self.update_video()

        # TTS
        self.engine = pyttsx3.init()

        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self.stop_app)

    def show_placeholder(self):
        placeholder = np.zeros((360, 640, 3), dtype=np.uint8)
        cv2.putText(placeholder, "No Camera Found", (150, 180),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2, cv2.LINE_AA)
        img = Image.fromarray(placeholder)
        imgtk = ImageTk.PhotoImage(image=img)
        self.video_label.imgtk = imgtk
        self.video_label.configure(image=imgtk)

    def update_video(self):
        if self.cap and self.running:
            ret, frame = self.cap.read()
            if ret:
                frame = cv2.flip(frame, 1)
                img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(img)
                imgtk = ImageTk.PhotoImage(image=img)
                self.video_label.imgtk = imgtk
                self.video_label.configure(image=imgtk)
        if self.running:
            self.root.after(10, self.update_video)

    def start_recognition(self):
        detected = "A"  # placeholder
        self.detected_label.config(text=f"Detected Sign: {detected}")
        self.text_output.insert(tk.END, detected)

    def clear_text(self):
        self.text_output.delete("1.0", tk.END)

    def save_text(self):
        text = self.text_output.get("1.0", tk.END).strip()
        with open("output.txt", "w") as f:
            f.write(text)
        messagebox.showinfo("Saved", "Text saved to output.txt")

    def speak_text(self):
        text = self.text_output.get("1.0", tk.END).strip()
        if text:
            self.engine.say(text)
            self.engine.runAndWait()
        else:
            messagebox.showwarning("Empty", "No text to speak!")

    def stop_app(self):
        """Stop camera & exit cleanly"""
        self.running = False
        if self.cap:
            self.cap.release()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = SignLanguageApp(root)
    root.mainloop()
