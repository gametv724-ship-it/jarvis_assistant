"""
Модуль синтеза речи (Text-to-Speech) для ассистента Джарвис
Поддерживает: Edge-TTS, pyttsx3, gTTS
"""

import asyncio
import os
import tempfile
import threading
from typing import Dict, Optional
from loguru import logger
import platform


class TextToSpeech:
    def __init__(self, config: Dict):
        """
        Инициализация модуля синтеза речи
        
        Args:
            config: Конфигурация из config.json
        """
        self.config = config
        self.engine_name = config.get('engine', 'edge-tts')
        self.voice = config.get('voice', 'ru-RU-DmitryNeural')
        self.rate = config.get('rate', '+0%')
        self.volume = config.get('volume', '+0%')
        self.pitch = config.get('pitch', '+0Hz')
        
        self.pyttsx_engine = None
        self.is_speaking = False
        
        if self.engine_name == 'pyttsx3':
            self._init_pyttsx3()
        
        logger.info(f"TextToSpeech инициализирован. Движок: {self.engine_name}")
    
    def _init_pyttsx3(self):
        """Инициализация pyttsx3 движка"""
        try:
            import pyttsx3
            self.pyttsx_engine = pyttsx3.init()
            
            # Настройка голоса
            voices = self.pyttsx_engine.getProperty('voices')
            
            # Попытка найти русский голос
            russian_voice = None
            for voice in voices:
                if 'russian' in voice.name.lower() or 'ru' in voice.languages:
                    russian_voice = voice.id
                    break
            
            if russian_voice:
                self.pyttsx_engine.setProperty('voice', russian_voice)
                logger.info(f"Установлен русский голос: {russian_voice}")
            
            # Настройка скорости и громкости
            rate = self.pyttsx_engine.getProperty('rate')
            self.pyttsx_engine.setProperty('rate', rate - 20)  # Немного медленнее
            self.pyttsx_engine.setProperty('volume', 1.0)
            
        except Exception as e:
            logger.error(f"Ошибка инициализации pyttsx3: {e}")
            self.engine_name = 'edge-tts'
    
    def speak(self, text: str, wait: bool = True):
        """
        Произнести текст
        
        Args:
            text: Текст для произношения
            wait: Ждать завершения произношения
        """
        if not text:
            return
        
        logger.info(f"Произношу: '{text}'")
        self.is_speaking = True
        
        try:
            if self.engine_name == 'edge-tts':
                self._speak_edge_tts(text, wait)
            elif self.engine_name == 'pyttsx3':
                self._speak_pyttsx3(text, wait)
            elif self.engine_name == 'gtts':
                self._speak_gtts(text, wait)
            else:
                logger.error(f"Неизвестный TTS движок: {self.engine_name}")
        except Exception as e:
            logger.error(f"Ошибка произношения: {e}")
        finally:
            self.is_speaking = False
    
    def _speak_edge_tts(self, text: str, wait: bool = True):
        """Произношение через Edge-TTS"""
        try:
            import edge_tts
            
            async def _async_speak():
                temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp3')
                temp_filename = temp_file.name
                temp_file.close()
                
                try:
                    # Создание коммуникатора Edge-TTS
                    communicate = edge_tts.Communicate(
                        text,
                        self.voice,
                        rate=self.rate,
                        volume=self.volume,
                        pitch=self.pitch
                    )
                    
                    # Сохранение в файл
                    await communicate.save(temp_filename)
                    
                    # Воспроизведение
                    self._play_audio_file(temp_filename)
                
                finally:
                    # Удаление временного файла
                    try:
                        os.unlink(temp_filename)
                    except:
                        pass
            
            # Запуск асинхронной функции
            if wait:
                asyncio.run(_async_speak())
            else:
                threading.Thread(target=lambda: asyncio.run(_async_speak()), daemon=True).start()
        
        except Exception as e:
            logger.error(f"Ошибка Edge-TTS: {e}")
            # Fallback на pyttsx3
            if self.pyttsx_engine:
                self._speak_pyttsx3(text, wait)
    
    def _speak_pyttsx3(self, text: str, wait: bool = True):
        """Произношение через pyttsx3"""
        if not self.pyttsx_engine:
            self._init_pyttsx3()
        
        try:
            if wait:
                self.pyttsx_engine.say(text)
                self.pyttsx_engine.runAndWait()
            else:
                def speak_async():
                    self.pyttsx_engine.say(text)
                    self.pyttsx_engine.runAndWait()
                
                threading.Thread(target=speak_async, daemon=True).start()
        
        except Exception as e:
            logger.error(f"Ошибка pyttsx3: {e}")
    
    def _speak_gtts(self, text: str, wait: bool = True):
        """Произношение через gTTS"""
        try:
            from gtts import gTTS
            
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp3')
            temp_filename = temp_file.name
            temp_file.close()
            
            try:
                # Создание аудио
                tts = gTTS(text=text, lang='ru', slow=False)
                tts.save(temp_filename)
                
                # Воспроизведение
                self._play_audio_file(temp_filename)
            
            finally:
                # Удаление временного файла
                try:
                    os.unlink(temp_filename)
                except:
                    pass
        
        except Exception as e:
            logger.error(f"Ошибка gTTS: {e}")
    
    def _play_audio_file(self, filename: str):
        """Воспроизведение аудио файла"""
        try:
            system = platform.system()
            
            if system == 'Windows':
                # Использование Windows Media Player
                os.system(f'start /min wmplayer "{filename}" /close')
                
                # Альтернатива: использование pygame или playsound
                # from playsound import playsound
                # playsound(filename)
            
            elif system == 'Linux':
                os.system(f'mpg123 -q "{filename}"')
            
            elif system == 'Darwin':  # macOS
                os.system(f'afplay "{filename}"')
            
            else:
                logger.warning(f"Неизвестная ОС: {system}")
        
        except Exception as e:
            logger.error(f"Ошибка воспроизведения аудио: {e}")
    
    def stop(self):
        """Остановка текущего произношения"""
        if self.engine_name == 'pyttsx3' and self.pyttsx_engine:
            try:
                self.pyttsx_engine.stop()
            except:
                pass
        
        self.is_speaking = False
        logger.info("TTS остановлен")
    
    def is_busy(self) -> bool:
        """Проверка, говорит ли сейчас ассистент"""
        return self.is_speaking
    
    def get_available_voices(self):
        """Получение списка доступных голосов"""
        voices = []
        
        try:
            if self.engine_name == 'edge-tts':
                import edge_tts
                
                async def get_voices():
                    return await edge_tts.list_voices()
                
                all_voices = asyncio.run(get_voices())
                voices = [v for v in all_voices if v['Locale'].startswith('ru')]
            
            elif self.engine_name == 'pyttsx3' and self.pyttsx_engine:
                voices = self.pyttsx_engine.getProperty('voices')
        
        except Exception as e:
            logger.error(f"Ошибка получения списка голосов: {e}")
        
        return voices


if __name__ == "__main__":
    # Тестирование модуля
    from loguru import logger
    
    config = {
        'engine': 'edge-tts',
        'voice': 'ru-RU-DmitryNeural',
        'rate': '+0%',
        'volume': '+0%',
        'pitch': '-5Hz'
    }
    
    tts = TextToSpeech(config)
    
    print("Тестирование TTS...")
    tts.speak("На связи, сэр. Все системы работают нормально.")
    
    print("Готово!")
