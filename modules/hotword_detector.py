"""
Модуль детектора ключевого слова для ассистента Джарвис
Детекция слова "Джарвис" для активации ассистента
"""

import os
import struct
import threading
from typing import Callable, Optional
from loguru import logger
import pyaudio


class HotwordDetector:
    def __init__(self, config: dict, callback: Callable):
        """
        Инициализация детектора ключевого слова
        
        Args:
            config: Конфигурация hotword detection
            callback: Функция обратного вызова при обнаружении слова
        """
        self.config = config
        self.callback = callback
        self.enabled = config.get('enabled', True)
        self.sensitivity = config.get('sensitivity', 0.5)
        self.hotword = config.get('hotword', 'джарвис')
        
        self.porcupine = None
        self.audio_stream = None
        self.is_listening = False
        self.listen_thread = None
        
        # Попытка инициализации Porcupine
        self._init_porcupine()
        
        logger.info(f"HotwordDetector инициализирован. Ключевое слово: '{self.hotword}'")
    
    def _init_porcupine(self):
        """Инициализация Porcupine для детекции ключевого слова"""
        try:
            import pvporcupine
            
            # Получение ключа доступа (необходимо зарегистрироваться на picovoice.ai)
            access_key = os.getenv('PICOVOICE_ACCESS_KEY', '')
            
            if not access_key:
                logger.warning("PICOVOICE_ACCESS_KEY не установлен. Используется fallback метод.")
                self.porcupine = None
                return
            
            # Использование встроенных ключевых слов или кастомной модели
            model_file = self.config.get('model_file', '')
            
            if model_file and os.path.exists(model_file):
                # Кастомная модель
                self.porcupine = pvporcupine.create(
                    access_key=access_key,
                    keyword_paths=[model_file],
                    sensitivities=[self.sensitivity]
                )
                logger.info(f"Загружена кастомная модель: {model_file}")
            else:
                # Использование встроенных ключевых слов
                # Для русского языка нужна кастомная модель
                logger.warning("Кастомная модель не найдена. Используется fallback.")
                self.porcupine = None
        
        except ImportError:
            logger.warning("pvporcupine не установлен. Используется fallback метод.")
            self.porcupine = None
        except Exception as e:
            logger.error(f"Ошибка инициализации Porcupine: {e}")
            self.porcupine = None
    
    def start(self):
        """Запуск детектора"""
        if not self.enabled:
            logger.info("HotwordDetector отключен")
            return
        
        if self.is_listening:
            logger.warning("HotwordDetector уже работает")
            return
        
        self.is_listening = True
        
        if self.porcupine:
            self.listen_thread = threading.Thread(target=self._listen_porcupine, daemon=True)
        else:
            self.listen_thread = threading.Thread(target=self._listen_fallback, daemon=True)
        
        self.listen_thread.start()
        logger.info("HotwordDetector запущен")
    
    def stop(self):
        """Остановка детектора"""
        self.is_listening = False
        
        if self.audio_stream:
            try:
                self.audio_stream.stop_stream()
                self.audio_stream.close()
            except:
                pass
        
        if self.porcupine:
            try:
                self.porcupine.delete()
            except:
                pass
        
        logger.info("HotwordDetector остановлен")
    
    def _listen_porcupine(self):
        """Прослушивание с использованием Porcupine"""
        try:
            pa = pyaudio.PyAudio()
            
            self.audio_stream = pa.open(
                rate=self.porcupine.sample_rate,
                channels=1,
                format=pyaudio.paInt16,
                input=True,
                frames_per_buffer=self.porcupine.frame_length
            )
            
            logger.info("Прослушивание через Porcupine...")
            
            while self.is_listening:
                try:
                    pcm = self.audio_stream.read(self.porcupine.frame_length, exception_on_overflow=False)
                    pcm = struct.unpack_from("h" * self.porcupine.frame_length, pcm)
                    
                    keyword_index = self.porcupine.process(pcm)
                    
                    if keyword_index >= 0:
                        logger.info("Ключевое слово обнаружено!")
                        self.callback()
                
                except Exception as e:
                    logger.error(f"Ошибка в цикле Porcupine: {e}")
                    break
        
        except Exception as e:
            logger.error(f"Ошибка в Porcupine listener: {e}")
        finally:
            if self.audio_stream:
                self.audio_stream.close()
            pa.terminate()
    
    def _listen_fallback(self):
        """
        Fallback метод детекции через распознавание речи
        Менее эффективен, но работает без Porcupine
        """
        import speech_recognition as sr
        
        recognizer = sr.Recognizer()
        microphone = sr.Microphone()
        
        # Калибровка
        with microphone as source:
            recognizer.adjust_for_ambient_noise(source, duration=1)
        
        logger.info("Прослушивание через fallback метод...")
        
        def callback_wrapper(recognizer, audio):
            try:
                # Быстрое распознавание только для проверки ключевого слова
                text = recognizer.recognize_google(audio, language='ru-RU').lower()
                
                if self.hotword in text:
                    logger.info(f"Ключевое слово '{self.hotword}' обнаружено!")
                    self.callback()
            except sr.UnknownValueError:
                pass
            except sr.RequestError as e:
                logger.error(f"Ошибка сервиса распознавания: {e}")
            except Exception as e:
                logger.error(f"Ошибка в fallback callback: {e}")
        
        # Фоновое прослушивание
        stop_listening = recognizer.listen_in_background(
            microphone,
            callback_wrapper,
            phrase_time_limit=3
        )
        
        # Ожидание остановки
        while self.is_listening:
            import time
            time.sleep(0.1)
        
        stop_listening(wait_for_stop=False)
    
    def is_running(self) -> bool:
        """Проверка, работает ли детектор"""
        return self.is_listening
    
    def set_sensitivity(self, sensitivity: float):
        """
        Установка чувствительности детектора
        
        Args:
            sensitivity: Значение от 0.0 до 1.0
        """
        if 0.0 <= sensitivity <= 1.0:
            self.sensitivity = sensitivity
            logger.info(f"Чувствительность установлена: {sensitivity}")
            
            # Перезапуск с новыми настройками
            if self.is_listening:
                self.stop()
                self._init_porcupine()
                self.start()
        else:
            logger.warning(f"Недопустимое значение чувствительности: {sensitivity}")


class SimpleHotwordDetector:
    """
    Упрощенная версия детектора без зависимости от Porcupine
    Использует только speech_recognition
    """
    def __init__(self, hotword: str, callback: Callable):
        """
        Args:
            hotword: Ключевое слово для детекции
            callback: Функция обратного вызова
        """
        self.hotword = hotword.lower()
        self.callback = callback
        self.is_listening = False
        self.stop_listening = None
        
        import speech_recognition as sr
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        logger.info(f"SimpleHotwordDetector создан для слова: '{self.hotword}'")
    
    def start(self):
        """Запуск детектора"""
        if self.is_listening:
            return
        
        self.is_listening = True
        
        # Калибровка
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
        
        def audio_callback(recognizer, audio):
            try:
                text = recognizer.recognize_google(audio, language='ru-RU').lower()
                
                if self.hotword in text:
                    logger.info(f"Обнаружено: '{self.hotword}'")
                    self.callback()
            except:
                pass
        
        self.stop_listening = self.recognizer.listen_in_background(
            self.microphone,
            audio_callback,
            phrase_time_limit=3
        )
        
        logger.info("SimpleHotwordDetector запущен")
    
    def stop(self):
        """Остановка детектора"""
        if self.stop_listening:
            self.stop_listening(wait_for_stop=False)
        self.is_listening = False
        logger.info("SimpleHotwordDetector остановлен")


if __name__ == "__main__":
    # Тестирование
    def on_hotword_detected():
        print("КЛЮЧЕВОЕ СЛОВО ОБНАРУЖЕНО!")
    
    config = {
        'enabled': True,
        'sensitivity': 0.5,
        'hotword': 'джарвис',
        'model_file': ''
    }
    
    detector = HotwordDetector(config, on_hotword_detected)
    detector.start()
    
    try:
        print("Детектор запущен. Скажите 'Джарвис'. Нажмите Ctrl+C для выхода.")
        import time
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nОстановка...")
        detector.stop()
