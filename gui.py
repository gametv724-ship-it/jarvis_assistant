"""
Графический интерфейс для голосового ассистента "Джарвис"
Простая версия без PyQt6 (для начального запуска)
"""

import tkinter as tk
from tkinter import scrolledtext, ttk
import threading
import sys
from pathlib import Path

# Импорт main модуля
sys.path.insert(0, str(Path(__file__).parent))
from main import JarvisAssistant


class JarvisGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Джарвис - Голосовой Ассистент")
        self.root.geometry("800x600")
        
        self.assistant = None
        self.assistant_thread = None
        self.is_running = False
        
        self.create_widgets()
    
    def create_widgets(self):
        # Заголовок
        title = tk.Label(
            self.root, 
            text="🤖 ДЖАРВИС",
            font=("Arial", 24, "bold")
        )
        title.pack(pady=20)
        
        subtitle = tk.Label(
            self.root,
            text="Голосовой ассистент для Windows",
            font=("Arial", 12)
        )
        subtitle.pack()
        
        # Статус
        self.status_label = tk.Label(
            self.root,
            text="Статус: ⚪ Остановлен",
            font=("Arial", 14),
            fg="gray"
        )
        self.status_label.pack(pady=10)
        
        # Кнопки управления
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=10)
        
        self.start_btn = tk.Button(
            button_frame,
            text="▶️ Запустить",
            command=self.start_assistant,
            width=15,
            height=2,
            font=("Arial", 12),
            bg="#4CAF50",
            fg="white"
        )
        self.start_btn.pack(side=tk.LEFT, padx=5)
        
        self.stop_btn = tk.Button(
            button_frame,
            text="⏹️ Остановить",
            command=self.stop_assistant,
            width=15,
            height=2,
            font=("Arial", 12),
            bg="#f44336",
            fg="white",
            state=tk.DISABLED
        )
        self.stop_btn.pack(side=tk.LEFT, padx=5)
        
        # Лог
        log_label = tk.Label(self.root, text="Журнал событий:", font=("Arial", 10))
        log_label.pack(pady=(20, 5))
        
        self.log_text = scrolledtext.ScrolledText(
            self.root,
            height=20,
            font=("Courier", 10),
            bg="#1e1e1e",
            fg="#00ff00"
        )
        self.log_text.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)
        
        # Инструкция
        instruction = tk.Label(
            self.root,
            text='Скажите "Джарвис" для активации, затем произнесите команду',
            font=("Arial", 10),
            fg="blue"
        )
        instruction.pack(pady=10)
    
    def log(self, message):
        """Добавить сообщение в лог"""
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.root.update()
    
    def start_assistant(self):
        """Запуск ассистента"""
        if self.is_running:
            return
        
        self.log("=" * 60)
        self.log("Запуск ассистента...")
        
        try:
            self.assistant = JarvisAssistant()
            
            # Запуск в отдельном потоке
            self.assistant_thread = threading.Thread(target=self.assistant.start, daemon=True)
            self.assistant_thread.start()
            
            self.is_running = True
            self.start_btn.config(state=tk.DISABLED)
            self.stop_btn.config(state=tk.NORMAL)
            self.status_label.config(text="Статус: 🟢 Работает", fg="green")
            
            self.log("✅ Ассистент запущен!")
            self.log("Говорите 'Джарвис' для активации")
            self.log("=" * 60)
            
        except Exception as e:
            self.log(f"❌ Ошибка запуска: {e}")
            self.status_label.config(text="Статус: ⚪ Ошибка", fg="red")
    
    def stop_assistant(self):
        """Остановка ассистента"""
        if not self.is_running:
            return
        
        self.log("=" * 60)
        self.log("Остановка ассистента...")
        
        try:
            if self.assistant:
                self.assistant.stop()
            
            self.is_running = False
            self.start_btn.config(state=tk.NORMAL)
            self.stop_btn.config(state=tk.DISABLED)
            self.status_label.config(text="Статус: ⚪ Остановлен", fg="gray")
            
            self.log("✅ Ассистент остановлен")
            self.log("=" * 60)
            
        except Exception as e:
            self.log(f"❌ Ошибка остановки: {e}")
    
    def run(self):
        """Запуск GUI"""
        self.log("🤖 Добро пожаловать в Джарвис!")
        self.log("Нажмите '▶️ Запустить' для начала работы")
        self.log("")
        self.root.mainloop()


def main():
    app = JarvisGUI()
    app.run()


if __name__ == "__main__":
    main()
