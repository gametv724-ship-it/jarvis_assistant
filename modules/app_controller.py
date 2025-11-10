"""
Модуль управления приложениями для ассистента Джарвис
Управление: Steam, Discord, Яндекс.Музыка и другие приложения
"""

import os
import subprocess
import psutil
import time
import webbrowser
from typing import Dict, Optional, List
from loguru import logger
import pyautogui
import platform


class ApplicationController:
    def __init__(self, config: Dict):
        """
        Инициализация контроллера приложений
        
        Args:
            config: Конфигурация приложений из config.json
        """
        self.config = config
        self.running_apps = {}
        
        logger.info("ApplicationController инициализирован")
    
    def launch_application(self, app_name: str) -> bool:
        """
        Запуск приложения
        
        Args:
            app_name: Название приложения из конфигурации
        
        Returns:
            True если успешно запущено
        """
        app_config = self.config.get(app_name)
        
        if not app_config:
            logger.warning(f"Приложение '{app_name}' не найдено в конфигурации")
            return False
        
        if not app_config.get('enabled', True):
            logger.warning(f"Приложение '{app_name}' отключено")
            return False
        
        # Проверка, запущено ли уже
        if self.is_running(app_name):
            logger.info(f"Приложение '{app_name}' уже запущено")
            return True
        
        try:
            exe_path = app_config.get('exe_path', '')
            web_url = app_config.get('web_url', '')
            
            # Развернуть переменные среды
            exe_path = os.path.expandvars(exe_path)
            
            if exe_path and os.path.exists(exe_path):
                # Запуск exe
                subprocess.Popen([exe_path], shell=True)
                logger.info(f"Запущено приложение: {app_name} ({exe_path})")
                time.sleep(2)  # Даем время на запуск
                return True
            
            elif web_url:
                # Открытие в браузере
                webbrowser.open(web_url)
                logger.info(f"Открыт веб-интерфейс: {app_name} ({web_url})")
                return True
            
            else:
                logger.error(f"Не указан путь к приложению или URL для '{app_name}'")
                return False
        
        except Exception as e:
            logger.error(f"Ошибка запуска приложения '{app_name}': {e}")
            return False
    
    def close_application(self, app_name: str) -> bool:
        """
        Закрытие приложения
        
        Args:
            app_name: Название приложения
        
        Returns:
            True если успешно закрыто
        """
        app_config = self.config.get(app_name)
        
        if not app_config:
            logger.warning(f"Приложение '{app_name}' не найдено в конфигурации")
            return False
        
        try:
            process_name = app_config.get('process_name', '')
            
            if not process_name:
                logger.error(f"Не указано имя процесса для '{app_name}'")
                return False
            
            # Поиск и завершение процесса
            killed = False
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    if proc.info['name'].lower() == process_name.lower():
                        proc.terminate()
                        logger.info(f"Закрыт процесс: {process_name} (PID: {proc.info['pid']})")
                        killed = True
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            if not killed:
                logger.warning(f"Процесс '{process_name}' не найден")
            
            return killed
        
        except Exception as e:
            logger.error(f"Ошибка закрытия приложения '{app_name}': {e}")
            return False
    
    def is_running(self, app_name: str) -> bool:
        """
        Проверка, запущено ли приложение
        
        Args:
            app_name: Название приложения
        
        Returns:
            True если приложение запущено
        """
        app_config = self.config.get(app_name)
        
        if not app_config:
            return False
        
        process_name = app_config.get('process_name', '')
        
        if not process_name:
            return False
        
        for proc in psutil.process_iter(['name']):
            try:
                if proc.info['name'].lower() == process_name.lower():
                    return True
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        
        return False
    
    def get_running_apps(self) -> List[str]:
        """
        Получение списка запущенных приложений из конфигурации
        
        Returns:
            Список названий запущенных приложений
        """
        running = []
        
        for app_name in self.config.keys():
            if self.is_running(app_name):
                running.append(app_name)
        
        return running
    
    # Специализированные методы для конкретных приложений
    
    def yandex_music_play(self, track_name: Optional[str] = None):
        """Управление Яндекс.Музыкой"""
        if not self.is_running('yandex_music'):
            self.launch_application('yandex_music')
            time.sleep(3)
        
        # TODO: Интеграция с API Яндекс.Музыки для поиска треков
        if track_name:
            logger.info(f"Поиск трека: {track_name}")
            # Здесь можно добавить автоматизацию через pyautogui
        
        # Нажатие пробела для воспроизведения/паузы
        try:
            pyautogui.press('space')
            logger.info("Яндекс.Музыка: воспроизведение/пауза")
        except Exception as e:
            logger.error(f"Ошибка управления Яндекс.Музыкой: {e}")
    
    def yandex_music_next(self):
        """Следующий трек в Яндекс.Музыке"""
        if self.is_running('yandex_music'):
            try:
                pyautogui.hotkey('ctrl', 'right')
                logger.info("Яндекс.Музыка: следующий трек")
            except Exception as e:
                logger.error(f"Ошибка: {e}")
    
    def yandex_music_previous(self):
        """Предыдущий трек в Яндекс.Музыке"""
        if self.is_running('yandex_music'):
            try:
                pyautogui.hotkey('ctrl', 'left')
                logger.info("Яндекс.Музыка: предыдущий трек")
            except Exception as e:
                logger.error(f"Ошибка: {e}")
    
    def steam_launch_game(self, game_name: str):
        """Запуск игры в Steam"""
        if not self.is_running('steam'):
            self.launch_application('steam')
            time.sleep(5)
        
        # TODO: Интеграция с Steam API для запуска игр по названию
        logger.info(f"Попытка запуска игры: {game_name}")
        # Для полной реализации нужен Steam API или автоматизация через UI
    
    def discord_mute_toggle(self):
        """Включение/выключение микрофона в Discord"""
        if self.is_running('discord'):
            try:
                # Стандартное сочетание клавиш Discord для mute
                pyautogui.hotkey('ctrl', 'shift', 'm')
                logger.info("Discord: переключение микрофона")
            except Exception as e:
                logger.error(f"Ошибка: {e}")
    
    def discord_deafen_toggle(self):
        """Включение/выключение звука в Discord"""
        if self.is_running('discord'):
            try:
                pyautogui.hotkey('ctrl', 'shift', 'd')
                logger.info("Discord: переключение звука")
            except Exception as e:
                logger.error(f"Ошибка: {e}")
    
    def open_website(self, url: str):
        """Открытие веб-сайта в браузере"""
        try:
            webbrowser.open(url)
            logger.info(f"Открыт сайт: {url}")
            return True
        except Exception as e:
            logger.error(f"Ошибка открытия сайта: {e}")
            return False
    
    def run_command(self, command: str) -> bool:
        """
        Выполнение системной команды
        
        Args:
            command: Команда для выполнения
        
        Returns:
            True если команда выполнена успешно
        """
        try:
            if platform.system() == 'Windows':
                subprocess.Popen(command, shell=True)
            else:
                subprocess.Popen(command.split())
            
            logger.info(f"Выполнена команда: {command}")
            return True
        except Exception as e:
            logger.error(f"Ошибка выполнения команды '{command}': {e}")
            return False
    
    def minimize_all_windows(self):
        """Минимизация всех окон (Windows)"""
        try:
            if platform.system() == 'Windows':
                pyautogui.hotkey('win', 'd')
                logger.info("Минимизированы все окна")
            else:
                logger.warning("Функция доступна только на Windows")
        except Exception as e:
            logger.error(f"Ошибка: {e}")
    
    def lock_computer(self):
        """Блокировка компьютера"""
        try:
            if platform.system() == 'Windows':
                subprocess.run(['rundll32.exe', 'user32.dll,LockWorkStation'])
                logger.info("Компьютер заблокирован")
            else:
                logger.warning("Функция доступна только на Windows")
        except Exception as e:
            logger.error(f"Ошибка блокировки: {e}")


if __name__ == "__main__":
    # Тестирование модуля
    config = {
        'yandex_music': {
            'enabled': True,
            'exe_path': 'C:\\Users\\%USERNAME%\\AppData\\Local\\Programs\\YandexMusic\\Яндекс Музыка.exe',
            'web_url': 'https://music.yandex.ru',
            'process_name': 'Яндекс Музыка.exe'
        },
        'steam': {
            'enabled': True,
            'exe_path': 'C:\\Program Files (x86)\\Steam\\steam.exe',
            'process_name': 'steam.exe'
        }
    }
    
    controller = ApplicationController(config)
    
    print("Проверка запущенных приложений:")
    print(controller.get_running_apps())
