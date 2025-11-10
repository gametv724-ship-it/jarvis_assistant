"""
Модуль обработки команд для ассистента Джарвис
Интерпретация голосовых команд и выполнение действий
"""

import re
import random
from typing import Dict, Optional, Tuple, Callable
from loguru import logger


class CommandProcessor:
    def __init__(self, config: Dict, app_controller, tts):
        """
        Инициализация процессора команд
        
        Args:
            config: Конфигурация из config.json
            app_controller: Экземпляр ApplicationController
            tts: Экземпляр TextToSpeech
        """
        self.config = config
        self.app_controller = app_controller
        self.tts = tts
        self.responses = config.get('responses', {})
        self.custom_commands = config.get('custom_commands', [])
        
        # Словарь команд
        self.commands = self._build_command_dict()
        
        logger.info("CommandProcessor инициализирован")
    
    def _build_command_dict(self) -> Dict:
        """Построение словаря команд и их обработчиков"""
        return {
            # Яндекс.Музыка
            'music': {
                'patterns': [
                    r'включи музыку',
                    r'запусти музыку',
                    r'открой музыку',
                    r'включи яндекс музык',
                    r'запусти яндекс',
                ],
                'handler': self._handle_music_play
            },
            'music_pause': {
                'patterns': [
                    r'останови музыку',
                    r'пауза',
                    r'остановись',
                    r'стоп музыка',
                ],
                'handler': self._handle_music_pause
            },
            'music_next': {
                'patterns': [
                    r'следующ(?:ая|ий) трек',
                    r'следующ(?:ая|ая) песня',
                    r'дальше',
                    r'переключи',
                ],
                'handler': self._handle_music_next
            },
            'music_previous': {
                'patterns': [
                    r'предыдущ(?:ая|ий) трек',
                    r'предыдущ(?:ая|ая) песня',
                    r'назад',
                ],
                'handler': self._handle_music_previous
            },
            'music_search': {
                'patterns': [
                    r'включи (.*?) песню',
                    r'найди (.*?)$',
                    r'включи трек (.+)',
                    r'поставь (.+)',
                ],
                'handler': self._handle_music_search
            },
            
            # Steam
            'steam_open': {
                'patterns': [
                    r'открой steam',
                    r'запусти steam',
                    r'включи стим',
                ],
                'handler': self._handle_steam_open
            },
            'steam_close': {
                'patterns': [
                    r'закрой steam',
                    r'выключи стим',
                ],
                'handler': self._handle_steam_close
            },
            'steam_game': {
                'patterns': [
                    r'запусти игру (.+)',
                    r'открой игру (.+)',
                    r'включи (.+) игру',
                ],
                'handler': self._handle_steam_game
            },
            
            # Discord
            'discord_open': {
                'patterns': [
                    r'открой discord',
                    r'запусти дискорд',
                    r'включи discord',
                ],
                'handler': self._handle_discord_open
            },
            'discord_close': {
                'patterns': [
                    r'закрой discord',
                    r'выключи дискорд',
                ],
                'handler': self._handle_discord_close
            },
            'discord_mute': {
                'patterns': [
                    r'выключи микрофон',
                    r'включи микрофон',
                    r'мут',
                    r'замути',
                ],
                'handler': self._handle_discord_mute
            },
            'discord_deafen': {
                'patterns': [
                    r'выключи звук',
                    r'включи звук',
                    r'оглуши',
                ],
                'handler': self._handle_discord_deafen
            },
            
            # Системные команды
            'minimize': {
                'patterns': [
                    r'сверни все окна',
                    r'минимизируй все',
                    r'спрячь все окна',
                    r'покажи рабочий стол',
                ],
                'handler': self._handle_minimize
            },
            'lock': {
                'patterns': [
                    r'заблокируй компьютер',
                    r'заблокируй систему',
                    r'заблокируй экран',
                ],
                'handler': self._handle_lock
            },
            
            # Браузер и веб
            'open_browser': {
                'patterns': [
                    r'открой браузер',
                    r'запусти браузер',
                ],
                'handler': self._handle_browser_open
            },
            'open_website': {
                'patterns': [
                    r'открой сайт (.+)',
                    r'перейди на (.+)',
                    r'открой (.+\.(?:ru|com|org|net))',
                ],
                'handler': self._handle_website_open
            },
            'search_web': {
                'patterns': [
                    r'найди в интернете (.+)',
                    r'поищи (.+)',
                    r'гугл (.+)',
                ],
                'handler': self._handle_web_search
            },
            
            # Информационные команды
            'time': {
                'patterns': [
                    r'который час',
                    r'сколько времени',
                    r'какое время',
                ],
                'handler': self._handle_time
            },
            'date': {
                'patterns': [
                    r'какая дата',
                    r'какое число',
                    r'какой сегодня день',
                ],
                'handler': self._handle_date
            },
            
            # Управление ассистентом
            'help': {
                'patterns': [
                    r'помощь',
                    r'что ты умеешь',
                    r'команды',
                    r'справка',
                ],
                'handler': self._handle_help
            },
            'goodbye': {
                'patterns': [
                    r'спокойной ночи',
                    r'пока',
                    r'до свидания',
                    r'выключись',
                ],
                'handler': self._handle_goodbye
            },
        }
    
    def process_command(self, text: str) -> bool:
        """
        Обработка команды
        
        Args:
            text: Распознанный текст команды
        
        Returns:
            True если команда обработана
        """
        if not text:
            return False
        
        text = text.lower().strip()
        logger.info(f"Обработка команды: '{text}'")
        
        # Поиск соответствующей команды
        for command_name, command_data in self.commands.items():
            patterns = command_data['patterns']
            handler = command_data['handler']
            
            for pattern in patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    logger.info(f"Команда распознана: {command_name}")
                    try:
                        # Извлечение параметров из regex групп
                        params = match.groups() if match.groups() else ()
                        handler(*params)
                        return True
                    except Exception as e:
                        logger.error(f"Ошибка выполнения команды '{command_name}': {e}")
                        self._speak_random('error')
                        return False
        
        # Проверка пользовательских команд
        if self._process_custom_command(text):
            return True
        
        # Команда не распознана
        logger.warning(f"Команда не распознана: '{text}'")
        self._speak_random('error')
        return False
    
    def _process_custom_command(self, text: str) -> bool:
        """Обработка пользовательских команд"""
        for custom_cmd in self.custom_commands:
            trigger = custom_cmd.get('trigger', '').lower()
            action = custom_cmd.get('action', '')
            
            if trigger and trigger in text:
                logger.info(f"Пользовательская команда: {trigger}")
                self.app_controller.run_command(action)
                self._speak_random('success')
                return True
        
        return False
    
    def _speak_random(self, response_type: str, **kwargs):
        """Произнести случайную фразу из категории"""
        responses = self.responses.get(response_type, [])
        if responses:
            response = random.choice(responses)
            # Форматирование с параметрами
            response = response.format(**kwargs)
            self.tts.speak(response)
    
    # Обработчики команд
    
    def _handle_music_play(self):
        """Включение музыки"""
        self._speak_random('app_launch', app='Яндекс.Музыку')
        self.app_controller.launch_application('yandex_music')
        self.app_controller.yandex_music_play()
    
    def _handle_music_pause(self):
        """Пауза музыки"""
        self.app_controller.yandex_music_play()
        self._speak_random('success')
    
    def _handle_music_next(self):
        """Следующий трек"""
        self.app_controller.yandex_music_next()
        self._speak_random('success')
    
    def _handle_music_previous(self):
        """Предыдущий трек"""
        self.app_controller.yandex_music_previous()
        self._speak_random('success')
    
    def _handle_music_search(self, track_name: str):
        """Поиск и воспроизведение трека"""
        self.tts.speak(f"Ищу {track_name}")
        self.app_controller.yandex_music_play(track_name)
    
    def _handle_steam_open(self):
        """Открытие Steam"""
        self._speak_random('app_launch', app='Steam')
        self.app_controller.launch_application('steam')
    
    def _handle_steam_close(self):
        """Закрытие Steam"""
        self._speak_random('app_close', app='Steam')
        self.app_controller.close_application('steam')
    
    def _handle_steam_game(self, game_name: str):
        """Запуск игры в Steam"""
        self.tts.speak(f"Запускаю {game_name}")
        self.app_controller.steam_launch_game(game_name)
    
    def _handle_discord_open(self):
        """Открытие Discord"""
        self._speak_random('app_launch', app='Discord')
        self.app_controller.launch_application('discord')
    
    def _handle_discord_close(self):
        """Закрытие Discord"""
        self._speak_random('app_close', app='Discord')
        self.app_controller.close_application('discord')
    
    def _handle_discord_mute(self):
        """Переключение микрофона в Discord"""
        self.app_controller.discord_mute_toggle()
        self._speak_random('success')
    
    def _handle_discord_deafen(self):
        """Переключение звука в Discord"""
        self.app_controller.discord_deafen_toggle()
        self._speak_random('success')
    
    def _handle_minimize(self):
        """Минимизация всех окон"""
        self.app_controller.minimize_all_windows()
        self._speak_random('success')
    
    def _handle_lock(self):
        """Блокировка компьютера"""
        self.tts.speak("Блокирую систему, сэр.")
        self.app_controller.lock_computer()
    
    def _handle_browser_open(self):
        """Открытие браузера"""
        self.app_controller.open_website('about:blank')
        self._speak_random('success')
    
    def _handle_website_open(self, url: str):
        """Открытие веб-сайта"""
        if not url.startswith('http'):
            url = 'https://' + url
        self.tts.speak(f"Открываю {url}")
        self.app_controller.open_website(url)
    
    def _handle_web_search(self, query: str):
        """Поиск в интернете"""
        self.tts.speak(f"Ищу {query}")
        search_url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
        self.app_controller.open_website(search_url)
    
    def _handle_time(self):
        """Сообщить текущее время"""
        from datetime import datetime
        now = datetime.now()
        time_str = now.strftime("%H:%M")
        self.tts.speak(f"Сейчас {time_str}")
    
    def _handle_date(self):
        """Сообщить текущую дату"""
        from datetime import datetime
        now = datetime.now()
        months = ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня',
                  'июля', 'августа', 'сентября', 'октября', 'ноября', 'декабря']
        date_str = f"{now.day} {months[now.month - 1]} {now.year} года"
        self.tts.speak(f"Сегодня {date_str}")
    
    def _handle_help(self):
        """Справка по командам"""
        help_text = ("Я умею управлять приложениями, такими как Яндекс.Музыка, Steam и Discord. "
                     "Могу открывать сайты, искать информацию в интернете, "
                     "сообщать время и дату. Для получения полного списка команд "
                     "обратитесь к документации.")
        self.tts.speak(help_text)
    
    def _handle_goodbye(self):
        """Прощание"""
        responses = [
            "До свидания, сэр.",
            "Всегда к вашим услугам.",
            "Спокойной ночи, сэр.",
        ]
        self.tts.speak(random.choice(responses))
    
    def add_custom_command(self, trigger: str, action: str):
        """
        Добавление пользовательской команды
        
        Args:
            trigger: Ключевая фраза для активации
            action: Команда для выполнения
        """
        self.custom_commands.append({
            'trigger': trigger,
            'action': action
        })
        logger.info(f"Добавлена команда: '{trigger}' -> '{action}'")


if __name__ == "__main__":
    # Тестирование
    print("CommandProcessor test stub")
