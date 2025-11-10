"""
Голосовой ассистент "Джарвис"
Главный файл приложения
"""

import os
import sys
import json
import threading
import time
from pathlib import Path
from loguru import logger

# Добавление директории модулей в путь
sys.path.insert(0, str(Path(__file__).parent))

from modules.speech_recognizer import SpeechRecognizer
from modules.text_to_speech import TextToSpeech
from modules.app_controller import ApplicationController
from modules.command_processor import CommandProcessor
from modules.hotword_detector import HotwordDetector, SimpleHotwordDetector


class JarvisAssistant:
    def __init__(self, config_path: str = 'config/config.json'):
        """
        Инициализация ассистента Джарвис
        
        Args:
            config_path: Путь к файлу конфигурации
        """
        # Загрузка конфигурации
        self.config = self._load_config(config_path)
        
        # Настройка логирования
        self._setup_logging()
        
        logger.info("=" * 60)
        logger.info("Инициализация голосового ассистента 'Джарвис'")
        logger.info("=" * 60)
        
        # Инициализация компонентов
        self.tts = TextToSpeech(self.config['text_to_speech'])
        self.app_controller = ApplicationController(self.config['applications'])
        self.speech_recognizer = SpeechRecognizer(self.config['speech_recognition'])
        self.command_processor = CommandProcessor(
            self.config,
            self.app_controller,
            self.tts
        )
        
        # Детектор ключевого слова
        self.hotword_detector = None
        if self.config['hotword_detection']['enabled']:
            self._init_hotword_detector()
        
        # Флаги состояния
        self.is_running = False
        self.is_listening = False
        self.lock = threading.Lock()
        
        logger.info("Джарвис успешно инициализирован!")
    
    def _load_config(self, config_path: str) -> dict:
        """Загрузка конфигурации из JSON файла"""
        try:
            config_file = Path(__file__).parent / config_path
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            logger.info(f"Конфигурация загружена из: {config_file}")
            return config
        except Exception as e:
            logger.error(f"Ошибка загрузки конфигурации: {e}")
            logger.info("Использование конфигурации по умолчанию")
            return self._default_config()
    
    def _default_config(self) -> dict:
        """Конфигурация по умолчанию"""
        return {
            'general': {
                'language': 'ru-RU',
                'assistant_name': 'Джарвис',
                'hotword': 'джарвис',
                'log_level': 'INFO'
            },
            'speech_recognition': {
                'engine': 'google',
                'language': 'ru-RU',
                'energy_threshold': 4000,
                'pause_threshold': 0.8,
                'timeout': 5,
                'phrase_time_limit': 10
            },
            'text_to_speech': {
                'engine': 'edge-tts',
                'voice': 'ru-RU-DmitryNeural',
                'rate': '+0%',
                'volume': '+0%'
            },
            'hotword_detection': {
                'enabled': True,
                'sensitivity': 0.5,
                'hotword': 'джарвис'
            },
            'applications': {},
            'responses': {
                'greeting': ['На связи, сэр.'],
                'error': ['Простите, не расслышал команду.'],
                'success': ['Выполнено.']
            }
        }
    
    def _setup_logging(self):
        """Настройка системы логирования"""
        log_level = self.config['general'].get('log_level', 'INFO')
        
        # Создание директории для логов
        log_dir = Path(__file__).parent / 'logs'
        log_dir.mkdir(exist_ok=True)
        
        # Конфигурация loguru
        logger.remove()  # Удаление стандартного обработчика
        
        # Консольный вывод
        logger.add(
            sys.stderr,
            format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>",
            level=log_level,
            colorize=True
        )
        
        # Файловый вывод
        logger.add(
            log_dir / "jarvis_{time:YYYY-MM-DD}.log",
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} | {message}",
            level=log_level,
            rotation="00:00",
            retention="7 days",
            compression="zip"
        )
    
    def _init_hotword_detector(self):
        """Инициализация детектора ключевого слова"""
        try:
            # Попытка использовать полноценный HotwordDetector
            self.hotword_detector = HotwordDetector(
                self.config['hotword_detection'],
                self._on_hotword_detected
            )
        except Exception as e:
            logger.warning(f"Не удалось инициализировать HotwordDetector: {e}")
            logger.info("Использование SimpleHotwordDetector")
            
            # Fallback на простой детектор
            self.hotword_detector = SimpleHotwordDetector(
                self.config['general']['hotword'],
                self._on_hotword_detected
            )
    
    def _on_hotword_detected(self):
        """Обработчик обнаружения ключевого слова"""
        with self.lock:
            if self.is_listening:
                logger.debug("Уже слушаю команду, пропускаем активацию")
                return
            
            self.is_listening = True
        
        try:
            logger.info("🎙️ Ключевое слово обнаружено! Слушаю команду...")
            
            # Приветствие
            self._greet()
            
            # Прослушивание команды
            command_text = self.speech_recognizer.listen(timeout=5, phrase_time_limit=10)
            
            if command_text:
                # Обработка команды
                self.command_processor.process_command(command_text)
            else:
                logger.debug("Команда не распознана")
        
        except Exception as e:
            logger.error(f"Ошибка обработки команды: {e}")
        
        finally:
            self.is_listening = False
    
    def _greet(self):
        """Произнести приветствие"""
        import random
        greetings = self.config['responses'].get('greeting', ['На связи, сэр.'])
        greeting = random.choice(greetings)
        self.tts.speak(greeting, wait=False)
    
    def start(self):
        """Запуск ассистента"""
        if self.is_running:
            logger.warning("Ассистент уже запущен")
            return
        
        self.is_running = True
        
        logger.info("=" * 60)
        logger.info("🚀 ДЖАРВИС АКТИВИРОВАН")
        logger.info("=" * 60)
        logger.info(f"Ключевое слово активации: '{self.config['general']['hotword']}'")
        logger.info("Говорите команды после активации")
        logger.info("Для остановки нажмите Ctrl+C")
        logger.info("=" * 60)
        
        # Приветственное сообщение
        self.tts.speak("Система активирована. На связи, сэр.")
        
        # Запуск детектора ключевого слова
        if self.hotword_detector:
            self.hotword_detector.start()
        
        try:
            # Основной цикл
            while self.is_running:
                time.sleep(0.1)
        
        except KeyboardInterrupt:
            logger.info("\n⏹️ Получен сигнал остановки...")
        
        finally:
            self.stop()
    
    def stop(self):
        """Остановка ассистента"""
        if not self.is_running:
            return
        
        logger.info("Остановка ассистента...")
        self.is_running = False
        
        # Остановка детектора
        if self.hotword_detector:
            self.hotword_detector.stop()
        
        # Прощание
        self.tts.speak("До свидания, сэр.", wait=True)
        
        logger.info("=" * 60)
        logger.info("👋 Джарвис деактивирован")
        logger.info("=" * 60)
    
    def process_text_command(self, text: str):
        """
        Обработка текстовой команды (для тестирования или GUI)
        
        Args:
            text: Текст команды
        """
        logger.info(f"Обработка текстовой команды: '{text}'")
        self.command_processor.process_command(text)


def main():
    """Точка входа в приложение"""
    # ASCII арт логотип
    logo = """
    ╔═══════════════════════════════════════════════════════════╗
    ║                                                           ║
    ║          ██╗ █████╗ ██████╗ ██╗   ██╗██╗███████╗         ║
    ║          ██║██╔══██╗██╔══██╗██║   ██║██║██╔════╝         ║
    ║          ██║███████║██████╔╝██║   ██║██║███████╗         ║
    ║     ██   ██║██╔══██║██╔══██╗╚██╗ ██╔╝██║╚════██║         ║
    ║     ╚█████╔╝██║  ██║██║  ██║ ╚████╔╝ ██║███████║         ║
    ║      ╚════╝ ╚═╝  ╚═╝╚═╝  ╚═╝  ╚═══╝  ╚═╝╚══════╝         ║
    ║                                                           ║
    ║           Голосовой ассистент для Windows                ║
    ║                  Версия 1.0.0                            ║
    ║                                                           ║
    ╚═══════════════════════════════════════════════════════════╝
    """
    print(logo)
    
    try:
        # Создание и запуск ассистента
        jarvis = JarvisAssistant()
        jarvis.start()
    
    except Exception as e:
        logger.exception(f"Критическая ошибка: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
