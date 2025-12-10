from flask import Flask, render_template, request, jsonify
import os
import speech_recognition as sr
from gtts import gTTS
from deep_translator import GoogleTranslator
import time

app = Flask(__name__)

if not os.path.exists("static"):
    os.makedirs("static")


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/speech_to_text', methods=['POST'])
def speech_to_text():
    recognizer = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=7)
            text = recognizer.recognize_google(audio)
            return jsonify({"success": True, "text": text})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})


@app.route('/text_to_speech', methods=['POST'])
def text_to_speech():
    text = request.form['text']
    target_lang = request.form['language']
    try:
        translated_text = GoogleTranslator(source='auto', target=target_lang).translate(text)
        tts = gTTS(translated_text, lang=target_lang)
        file_path = os.path.join("static", "output.mp3")
        tts.save(file_path)
        return jsonify({"success": True, "audio_file": file_path})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})


@app.route('/upload_text', methods=['POST'])
def upload_text():
    file = request.files['file']
    if file.filename == '':
        return jsonify({"success": False, "error": "No file selected"})
    try:
        content = file.read().decode('utf-8')
        return jsonify({"success": True, "text": content})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})


@app.route('/save_text', methods=['POST'])
def save_text():
    text = request.form.get('text', '')
    if not text.strip():
        return jsonify({"success": False, "error": "No text to save"})

    timestamp = int(time.time())
    file_path = os.path.join("static", f"text_{timestamp}.txt")
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(text)
    return jsonify({"success": True, "file_path": file_path})


if __name__ == '__main__':
    app.run(debug=True)
