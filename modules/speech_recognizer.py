"""
Модуль распознавания речи для ассистента Джарвис
Поддерживает: Vosk (офлайн), Google Speech Recognition (онлайн)
"""

import speech_recognition as sr
import json
import os
from loguru import logger
from typing import Optional, Dict
import queue
import threading


class SpeechRecognizer:
    def __init__(self, config: Dict):
        """
        Инициализация модуля распознавания речи
        
        Args:
            config: Конфигурация из config.json
        """
        self.config = config
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Настройка параметров распознавания
        self.recognizer.energy_threshold = config.get('energy_threshold', 4000)
        self.recognizer.pause_threshold = config.get('pause_threshold', 0.8)
        self.recognizer.dynamic_energy_threshold = True
        
        self.engine = config.get('engine', 'google')
        self.language = config.get('language', 'ru-RU')
        
        # Vosk модель
        self.vosk_model = None
        if self.engine == 'vosk':
            self._init_vosk()
        
        # Калибровка микрофона
        self._calibrate_microphone()
        
        logger.info(f"SpeechRecognizer инициализирован. Движок: {self.engine}")
    
    def _init_vosk(self):
        """Инициализация Vosk модели для офлайн распознавания"""
        try:
            from vosk import Model, KaldiRecognizer
            model_path = self.config.get('model_path', 'models/vosk-model-small-ru-0.22')
            
            if not os.path.exists(model_path):
                logger.warning(f"Vosk модель не найдена по пути: {model_path}")
                logger.info("Переключение на Google Speech Recognition")
                self.engine = 'google'
                return
            
            self.vosk_model = Model(model_path)
            logger.info(f"Vosk модель загружена из: {model_path}")
        except Exception as e:
            logger.error(f"Ошибка загрузки Vosk модели: {e}")
            logger.info("Переключение на Google Speech Recognition")
            self.engine = 'google'
    
    def _calibrate_microphone(self):
        """Калибровка микрофона под окружающий шум"""
        try:
            logger.info("Калибровка микрофона...")
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
            logger.info(f"Калибровка завершена. Energy threshold: {self.recognizer.energy_threshold}")
        except Exception as e:
            logger.error(f"Ошибка калибровки микрофона: {e}")
    
    def listen(self, timeout: Optional[int] = None, phrase_time_limit: Optional[int] = None) -> Optional[str]:
        """
        Прослушивание и распознавание речи
        
        Args:
            timeout: Максимальное время ожидания начала речи (секунды)
            phrase_time_limit: Максимальная длительность фразы (секунды)
        
        Returns:
            Распознанный текст или None
        """
        try:
            with self.microphone as source:
                logger.debug("Слушаю...")
                audio = self.recognizer.listen(
                    source,
                    timeout=timeout or self.config.get('timeout', 5),
                    phrase_time_limit=phrase_time_limit or self.config.get('phrase_time_limit', 10)
                )
            
            # Распознавание
            text = self._recognize_audio(audio)
            return text
        
        except sr.WaitTimeoutError:
            logger.debug("Тайм-аут ожидания речи")
            return None
        except Exception as e:
            logger.error(f"Ошибка при прослушивании: {e}")
            return None
    
    def _recognize_audio(self, audio: sr.AudioData) -> Optional[str]:
        """
        Распознавание аудио данных
        
        Args:
            audio: Аудио данные от микрофона
        
        Returns:
            Распознанный текст или None
        """
        try:
            if self.engine == 'vosk' and self.vosk_model:
                text = self._recognize_vosk(audio)
            else:
                text = self._recognize_google(audio)
            
            if text:
                logger.info(f"Распознано: '{text}'")
                return text.lower()
            return None
        
        except Exception as e:
            logger.error(f"Ошибка распознавания: {e}")
            return None
    
    def _recognize_vosk(self, audio: sr.AudioData) -> Optional[str]:
        """Распознавание через Vosk (офлайн)"""
        try:
            from vosk import KaldiRecognizer
            import json
            
            # Преобразование аудио в нужный формат
            raw_data = audio.get_raw_data(convert_rate=16000, convert_width=2)
            
            recognizer = KaldiRecognizer(self.vosk_model, 16000)
            recognizer.AcceptWaveform(raw_data)
            result = json.loads(recognizer.FinalResult())
            
            return result.get('text', '')
        except Exception as e:
            logger.error(f"Ошибка Vosk распознавания: {e}")
            return None
    
    def _recognize_google(self, audio: sr.AudioData) -> Optional[str]:
        """Распознавание через Google Speech Recognition (онлайн)"""
        try:
            text = self.recognizer.recognize_google(audio, language=self.language)
            return text
        except sr.UnknownValueError:
            logger.debug("Google Speech Recognition не смог распознать речь")
            return None
        except sr.RequestError as e:
            logger.error(f"Ошибка сервиса Google Speech Recognition: {e}")
            return None
    
    def listen_in_background(self, callback, stop_event: threading.Event):
        """
        Фоновое прослушивание
        
        Args:
            callback: Функция обратного вызова для обработки распознанного текста
            stop_event: Event для остановки прослушивания
        """
        def audio_callback(recognizer, audio):
            try:
                text = self._recognize_audio(audio)
                if text:
                    callback(text)
            except Exception as e:
                logger.error(f"Ошибка в фоновом прослушивании: {e}")
        
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
        
        self.stop_listening = self.recognizer.listen_in_background(
            self.microphone,
            audio_callback,
            phrase_time_limit=self.config.get('phrase_time_limit', 10)
        )
        
        # Ожидание сигнала остановки
        stop_event.wait()
        self.stop_listening(wait_for_stop=False)
        logger.info("Фоновое прослушивание остановлено")


if __name__ == "__main__":
    # Тестирование модуля
    from loguru import logger
    
    config = {
        'engine': 'google',
        'language': 'ru-RU',
        'energy_threshold': 4000,
        'pause_threshold': 0.8,
        'timeout': 5,
        'phrase_time_limit': 10
    }
    
    recognizer = SpeechRecognizer(config)
    
    print("Говорите что-нибудь...")
    text = recognizer.listen()
    
    if text:
        print(f"Вы сказали: {text}")
    else:
        print("Ничего не распознано")
