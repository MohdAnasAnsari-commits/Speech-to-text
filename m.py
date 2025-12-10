import tkinter as tk
from tkinter import scrolledtext, messagebox, filedialog
import speech_recognition as sr
import threading
import pyttsx3
from gtts import gTTS  
from playsound import playsound  
import os
  
# ✅ Correct translator import (compatible with Python 3.13)
from deep_translator import GoogleTranslator


# Initialize Text-to-Speech engine (for English)
engine = pyttsx3.init()
engine.setProperty('rate', 160)
engine.setProperty('volume', 1.0)

# 🔥 NEW ADDITION: Default voice setup
voices = engine.getProperty('voices')
current_voice_index = 0  # 0 for Male, 1 for Female (depends on system voices)
engine.setProperty('voice', voices[current_voice_index].id)

def listen_and_transcribe():
    r = sr.Recognizer()
    try:
        with sr.Microphone() as mic:
            show("Listening...\n")
            r.adjust_for_ambient_noise(mic, duration=0.3)
            audio = r.listen(mic, timeout=5, phrase_time_limit=5)
            text = r.recognize_google(audio)
            show(f"> {text}\n")
    except sr.WaitTimeoutError:
        show("No speech detected.\n")
    except sr.UnknownValueError:
        show("Didn't catch that.\n")
    except sr.RequestError as e:
        show(f"Network error: {e}\n")
    except Exception as e:
        show(f"Error: {e}\n")

def show(message):
    output.config(state='normal')
    output.insert(tk.END, message)
    output.see(tk.END)
    output.config(state='disabled')

def start():
    threading.Thread(target=listen_and_transcribe).start()

def save():
    text = output.get("1.0", tk.END).strip()
    if text:
        try:
            with open("transcript.txt", "w", encoding="utf-8") as f:
                f.write(text)
            messagebox.showinfo("Saved", "Transcript saved.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save: {e}")
    else:
        messagebox.showwarning("Empty", "Nothing to save.")

# ✅ English or Multilingual TTS
def speak_text():
    text = output.get("1.0", tk.END).strip()
    if text:
        lang = lang_var.get()
        if lang == "English":
            threading.Thread(target=lambda: engine.say(text) or engine.runAndWait()).start()
        else:
            threading.Thread(target=lambda: speak_in_language(text, lang)).start()
    else:
        messagebox.showwarning("Empty", "No text to speak.")

# ✅ Multilingual TTS with translation
def speak_in_language(text, lang_name):
    try:
        lang_codes = {
            "Hindi": "hi",
            "Spanish": "es",
            "French": "fr",
            "German": "de",
            "Italian": "it",
            "Japanese": "ja"
        }
        lang_code = lang_codes.get(lang_name, "en")

        # ✅ Translate text before speaking using deep_translator
        translated_text = GoogleTranslator(source='auto', target=lang_code).translate(text)
        show(f"\n[{lang_name} Translation]: {translated_text}\n")

        # ✅ Use translated text for speech
        tts = gTTS(text=translated_text, lang=lang_code)
        temp_file = "temp_speech.mp3"
        tts.save(temp_file)
        playsound(temp_file)
        os.remove(temp_file)
    except Exception as e:
        messagebox.showerror("Error", f"Failed to play in {lang_name}: {e}")

# ✅ Load a text file
def load_file():
    filepath = filedialog.askopenfilename(title="Open Text File", filetypes=[("Text Files", "*.txt")])
    if filepath:
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            output.config(state='normal')
            output.delete("1.0", tk.END)
            output.insert(tk.END, content)
            output.config(state='disabled')
            messagebox.showinfo("Loaded", "File loaded successfully. You can now use 🔊 Speak to listen.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load file: {e}")

# 🔥 NEW ADDITION: Voice Toggle Function (Male/Female)
def toggle_voice():
    global current_voice_index
    voices = engine.getProperty('voices')
    if len(voices) > 1:
        current_voice_index = 1 - current_voice_index
        engine.setProperty('voice', voices[current_voice_index].id)
        voice_name = "Female" if current_voice_index == 1 else "Male"
        messagebox.showinfo("Voice Changed", f"Switched to {voice_name} voice.")
    else:
        messagebox.showwarning("Not Available", "Only one voice found on this system.")

# 🔥 NEW ADDITION: Save Audio to MP3
def save_audio():
    text = output.get("1.0", tk.END).strip()
    if not text:
        messagebox.showwarning("Empty", "No text to convert.")
        return
    lang = lang_var.get()
    try:
        file_path = filedialog.asksaveasfilename(defaultextension=".mp3",
                                                 filetypes=[("Audio files", "*.mp3")],
                                                 title="Save Speech As")
        if file_path:
            if lang == "English":
                # English using gTTS for saving
                tts = gTTS(text=text, lang="en")
            else:
                lang_codes = {
                    "Hindi": "hi",
                    "Spanish": "es",
                    "French": "fr",
                    "German": "de",
                    "Italian": "it",
                    "Japanese": "ja"
                }
                lang_code = lang_codes.get(lang, "en")
                translated_text = GoogleTranslator(source='auto', target=lang_code).translate(text)
                tts = gTTS(text=translated_text, lang=lang_code)
            tts.save(file_path)
            messagebox.showinfo("Saved", f"Audio saved successfully:\n{file_path}")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to save audio: {e}")

# ---------------- GUI SETUP -----------------
app = tk.Tk()
app.title("Speech ↔ Text Converter")
app.geometry("600x500")
app.configure(bg="#1e1e1e")

tk.Label(app, text="Speech ↔ Text Converter", font=("Segoe UI", 16), fg="white", bg="#1e1e1e").pack(pady=10)

output = scrolledtext.ScrolledText(app, font=("Consolas", 11), width=70, height=15,
                                   bg="#252526", fg="#00FFB3", insertbackground="white", borderwidth=0)
output.pack(padx=10, pady=5)
output.config(state='disabled')

# ✅ Language selection dropdown
lang_frame = tk.Frame(app, bg="#1e1e1e")
lang_frame.pack(pady=5)
tk.Label(lang_frame, text="Select Language for Speech Output:", font=("Segoe UI", 10), fg="white", bg="#1e1e1e").pack(side=tk.LEFT, padx=5)

lang_var = tk.StringVar(value="English")
lang_options = ["English", "Hindi", "Spanish", "French", "German", "Italian", "Japanese"]
tk.OptionMenu(lang_frame, lang_var, *lang_options).pack(side=tk.LEFT)

btns = tk.Frame(app, bg="#1e1e1e")
btns.pack(pady=10)

tk.Button(btns, text="🎙 Record", command=start, font=("Segoe UI", 11), bg="#4CAF50", fg="white", padx=15).pack(side=tk.LEFT, padx=6)
tk.Button(btns, text="💾 Save", command=save, font=("Segoe UI", 11), bg="#2196F3", fg="white", padx=15).pack(side=tk.LEFT, padx=6)
tk.Button(btns, text="🔊 Speak", command=speak_text, font=("Segoe UI", 11), bg="#FF9800", fg="white", padx=15).pack(side=tk.LEFT, padx=6)
tk.Button(btns, text="📂 Upload", command=load_file, font=("Segoe UI", 11), bg="#9C27B0", fg="white", padx=15).pack(side=tk.LEFT, padx=6)
tk.Button(btns, text="🧠 Change Voice", command=toggle_voice, font=("Segoe UI", 11), bg="#009688", fg="white", padx=15).pack(side=tk.LEFT, padx=6)  # 🔥 NEW ADDITION
tk.Button(btns, text="💽 Save Audio", command=save_audio, font=("Segoe UI", 11), bg="#795548", fg="white", padx=15).pack(side=tk.LEFT, padx=6)  # 🔥 NEW ADDITION
tk.Button(btns, text="❌ Exit", command=app.destroy, font=("Segoe UI", 11), bg="#E53935", fg="white", padx=15).pack(side=tk.LEFT, padx=6)

app.mainloop()
