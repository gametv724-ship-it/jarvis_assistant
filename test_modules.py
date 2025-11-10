"""
Тестовый скрипт для проверки модулей ассистента Джарвис
Запустите этот скрипт для проверки работоспособности всех компонентов
"""

import sys
import json
from pathlib import Path
import logging

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# Добавляем путь к модулям
sys.path.append(str(Path(__file__).parent))


def test_config():
    """Тест загрузки конфигурации"""
    print("\n" + "="*60)
    print("ТЕСТ 1: Загрузка конфигурации")
    print("="*60)
    
    try:
        with open('config/config.json', 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        print("✅ Конфигурация загружена успешно")
        print(f"   - Имя ассистента: {config.get('assistant_name')}")
        print(f"   - Активационное слово: {config.get('activation_word')}")
        print(f"   - Язык: {config.get('language')}")
        return True, config
    except Exception as e:
        print(f"❌ Ошибка загрузки конфигурации: {e}")
        return False, None


def test_tts():
    """Тест модуля синтеза речи"""
    print("\n" + "="*60)
    print("ТЕСТ 2: Модуль синтеза речи (TTS)")
    print("="*60)
    
    try:
        from modules.tts_module import TTSModule
        
        print("Инициализация TTS модуля...")
        tts = TTSModule(voice="ru-RU-DmitryNeural")
        
        print("✅ TTS модуль инициализирован")
        
        print("\nПроизношение тестовой фразы...")
        print("(Вы должны услышать: 'Система тестирования запущена')")
        
        tts.speak("Система тестирования запущена")
        
        print("✅ TTS работает корректно")
        
        tts.cleanup()
        return True
        
    except Exception as e:
        print(f"❌ Ошибка TTS модуля: {e}")
        logger.error("TTS test failed", exc_info=True)
        return False


def test_stt():
    """Тест модуля распознавания речи"""
    print("\n" + "="*60)
    print("ТЕСТ 3: Модуль распознавания речи (STT)")
    print("="*60)
    
    try:
        from modules.speech_recognition_module import STTModule
        
        print("Инициализация STT модуля...")
        stt = STTModule(language="ru-RU")
        
        print("✅ STT модуль инициализирован")
        print(f"   - Energy threshold: {stt.recognizer.energy_threshold}")
        print(f"   - Pause threshold: {stt.recognizer.pause_threshold}")
        
        # Не тестируем реальное распознавание автоматически
        print("\n⚠️  Для тестирования распознавания речи запустите основное приложение")
        
        return True
        
    except Exception as e:
        print(f"❌ Ошибка STT модуля: {e}")
        logger.error("STT test failed", exc_info=True)
        return False


def test_app_controller():
    """Тест контроллера приложений"""
    print("\n" + "="*60)
    print("ТЕСТ 4: Контроллер приложений")
    print("="*60)
    
    try:
        from modules.app_controller import AppController, MusicController
        
        # Загружаем конфиг
        with open('config/config.json', 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        print("Инициализация контроллера приложений...")
        app_controller = AppController(config.get('applications', {}))
        
        print("✅ AppController инициализирован")
        print(f"   - Платформа: {app_controller.system}")
        print(f"   - Зарегистрированных приложений: {len(app_controller.applications)}")
        
        print("\nИнициализация контроллера музыки...")
        music_controller = MusicController()
        
        print("✅ MusicController инициализирован")
        
        return True
        
    except Exception as e:
        print(f"❌ Ошибка контроллера приложений: {e}")
        logger.error("AppController test failed", exc_info=True)
        return False


def test_command_processor():
    """Тест процессора команд"""
    print("\n" + "="*60)
    print("ТЕСТ 5: Процессор команд")
    print("="*60)
    
    try:
        from modules.command_processor import CommandProcessor
        from modules.tts_module import TTSModule
        from modules.app_controller import AppController, MusicController
        
        # Загружаем конфиг
        with open('config/config.json', 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        print("Инициализация зависимостей...")
        tts = TTSModule(voice="ru-RU-DmitryNeural")
        app_controller = AppController(config.get('applications', {}))
        music_controller = MusicController()
        
        print("Инициализация процессора команд...")
        cmd_processor = CommandProcessor(
            config=config,
            app_controller=app_controller,
            tts_module=tts,
            music_controller=music_controller
        )
        
        print("✅ CommandProcessor инициализирован")
        print(f"   - Зарегистрированных команд: {len(cmd_processor.commands)}")
        
        # Тест обработки команды
        print("\nТест команды 'какое время'...")
        result = cmd_processor.process_command("какое время")
        
        if result:
            print("✅ Команда выполнена успешно")
        else:
            print("⚠️  Команда не выполнена (это нормально для некоторых команд)")
        
        tts.cleanup()
        return True
        
    except Exception as e:
        print(f"❌ Ошибка процессора команд: {e}")
        logger.error("CommandProcessor test failed", exc_info=True)
        return False


def test_dependencies():
    """Тест установленных зависимостей"""
    print("\n" + "="*60)
    print("ТЕСТ 6: Проверка зависимостей")
    print("="*60)
    
    required_packages = [
        ('PyQt6', 'PyQt6'),
        ('speech_recognition', 'SpeechRecognition'),
        ('edge_tts', 'edge-tts'),
        ('pyautogui', 'pyautogui'),
        ('psutil', 'psutil'),
        ('pygame', 'pygame'),
    ]
    
    missing = []
    
    for package_name, pip_name in required_packages:
        try:
            __import__(package_name)
            print(f"✅ {pip_name} установлен")
        except ImportError:
            print(f"❌ {pip_name} НЕ установлен")
            missing.append(pip_name)
    
    if missing:
        print(f"\n⚠️  Установите недостающие пакеты:")
        print(f"   pip install {' '.join(missing)}")
        return False
    else:
        print("\n✅ Все зависимости установлены")
        return True


def run_all_tests():
    """Запуск всех тестов"""
    print("\n" + "="*60)
    print("ТЕСТИРОВАНИЕ АССИСТЕНТА ДЖАРВИС")
    print("="*60)
    
    results = {
        'Конфигурация': test_config()[0],
        'Зависимости': test_dependencies(),
        'TTS модуль': test_tts(),
        'STT модуль': test_stt(),
        'App Controller': test_app_controller(),
        'Command Processor': test_command_processor(),
    }
    
    print("\n" + "="*60)
    print("РЕЗУЛЬТАТЫ ТЕСТИРОВАНИЯ")
    print("="*60)
    
    for test_name, result in results.items():
        status = "✅ ПРОЙДЕН" if result else "❌ НЕ ПРОЙДЕН"
        print(f"{test_name}: {status}")
    
    total = len(results)
    passed = sum(results.values())
    
    print("\n" + "="*60)
    print(f"Пройдено тестов: {passed}/{total}")
    
    if passed == total:
        print("✅ ВСЕ ТЕСТЫ ПРОЙДЕНЫ!")
        print("Ассистент готов к использованию.")
    else:
        print("⚠️  НЕКОТОРЫЕ ТЕСТЫ НЕ ПРОЙДЕНЫ")
        print("Проверьте ошибки выше и исправьте проблемы.")
    
    print("="*60)
    
    return passed == total


if __name__ == "__main__":
    try:
        success = run_all_tests()
        
        print("\n💡 Рекомендации:")
        print("   1. Если все тесты пройдены, запустите: python gui.py")
        print("   2. Для консольного режима: python main.py")
        print("   3. Для создания .exe: pyinstaller jarvis.spec")
        
        sys.exit(0 if success else 1)
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Тестирование прервано пользователем")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ КРИТИЧЕСКАЯ ОШИБКА: {e}")
        logger.error("Critical error in tests", exc_info=True)
        sys.exit(1)
