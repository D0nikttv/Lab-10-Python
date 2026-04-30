import json
import os
import requests
import pyaudio
import vosk
from PIL import Image
from gtts import gTTS
import pygame
import time


API_URL = "https://rickandmortyapi.com/api/character/108"
IMAGE_FILE = "character_image.jpg"


class Speech:
    def speak(self, text):
        print(f"Ассистент: {text}")

        filename = "voice.mp3"

        tts = gTTS(text=text, lang="ru")
        tts.save(filename)

        pygame.mixer.init()
        pygame.mixer.music.load(filename)
        pygame.mixer.music.play()

        while pygame.mixer.music.get_busy():
            time.sleep(0.1)

        pygame.mixer.music.unload()
        os.remove(filename)

    def get_json(self):
        try:
            response = requests.get(API_URL)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as err:
            self.speak("Ошибка при получении данных.")
            print(f"Ошибка: {err}")
            return None

    def get_character(self):
        data = self.get_json()

        if data:
            name = data.get("name")
            self.speak(f"Имя персонажа: {name}")

    def save_image(self, filename=IMAGE_FILE):
        data = self.get_json()

        if not data:
            return

        image_url = data.get("image")

        if not image_url:
            self.speak("Ссылка на изображение не найдена.")
            return

        try:
            image_response = requests.get(image_url)
            image_response.raise_for_status()

            with open(filename, "wb") as file:
                file.write(image_response.content)

            self.speak("Изображение сохранено.")

        except requests.RequestException as err:
            self.speak("Ошибка при сохранении изображения.")
            print(f"Ошибка: {err}")

    def get_first_episode(self):
        data = self.get_json()

        if not data:
            return

        try:
            episode_url = data.get("episode")[0]

            episode_response = requests.get(episode_url)
            episode_response.raise_for_status()

            episode_name = episode_response.json().get("name")
            self.speak(f"Первый эпизод: {episode_name}")

        except Exception as err:
            self.speak("Ошибка при получении первого эпизода.")
            print(f"Ошибка: {err}")

    def get_image_resolution(self, filename=IMAGE_FILE):
        try:
            with Image.open(filename) as img:
                width, height = img.size
                self.speak(f"Разрешение изображения: {width} на {height} пикселей.")

        except Exception as err:
            self.speak("Сначала сохраните изображение.")
            print(f"Ошибка: {err}")

    def show_image(self, filename=IMAGE_FILE):
        try:
            with Image.open(filename) as img:
                img.show()

            self.speak("Изображение открыто.")

        except Exception as err:
            self.speak("Сначала сохраните изображение.")
            print(f"Ошибка: {err}")

    def handle_command(self, command):
        print(f"Вы сказали: {command}")

        if "имя" in command or "персонаж" in command:
            self.get_character()

        elif "сохранить" in command or "сохрани" in command:
            self.save_image()

        elif "показать" in command or "покажи" in command or "открыть" in command:
            self.show_image()

        elif "разрешение" in command or "размер" in command:
            self.get_image_resolution()

        elif "эпизод" in command:
            self.get_first_episode()

        elif "выход" in command or "стоп" in command or "завершить" in command:
            self.speak("Завершаю работу.")
            exit()

        else:
            self.speak("Команда не распознана. Попробуйте снова.")


class Recognize:
    def __init__(self):

        self.model = vosk.Model('.')
        self.recognizer = vosk.KaldiRecognizer(self.model, 16000)

        self.mic = pyaudio.PyAudio()
        self.stream = self.mic.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=16000,
            input=True,
            frames_per_buffer=8000
        )

        self.stream.start_stream()

    def listen(self):
        while True:
            data = self.stream.read(4000, exception_on_overflow=False)

            if self.recognizer.AcceptWaveform(data):
                result = json.loads(self.recognizer.Result())
                command = result.get("text", "")

                if command:
                    return command


speech = Speech()
recognizer = Recognize()

speech.speak("Голосовой ассистент запущен.")
speech.speak("Скажите команду: имя, сохранить, эпизод, показать, разрешение или выход.")

while True:
    command = recognizer.listen()
    speech.handle_command(command)