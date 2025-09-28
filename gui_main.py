"""
Главное GUI окно для Bybit Crypto Trader
"""
import tkinter as tk
from tkinter import ttk, messagebox
import ttkbootstrap as tb
from ttkbootstrap.constants import *
import threading
import time
import json
from datetime import datetime
from typing import Dict, List, Optional
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd

from bybit_crypto_trader import BybitCryptoTrader
from config import BybitConfig
from gui_dialogs import show_setup_wizard

class CryptoTradingGUI:
    """Главное GUI окно для торговли"""
    
    def __init__(self):
        self.window = tb.Window(themename="darkly")
        self.window.title("🚀 Bybit Crypto Trader - Главная панель")
        self.window.geometry("1200x800")
        self.window.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        self.trader = None
        self.monitoring_active = False
        self.monitoring_thread = None
        self.price_history = {}
        
        self.setup_ui()
        self.setup_config()
        
    def setup_config(self):
        """Настройка конфигурации при запуске"""
        # Показываем мастер настройки при первом запуске
        if not self.load_saved_config():
            self.show_setup_wizard()
    
    def load_saved_config(self):
        """Загрузка сохраненной конфигурации"""
        try:
            if hasattr(BybitConfig, 'API_KEY') and BybitConfig.API_KEY != 'YOUR_API_KEY_HERE':
                return True
            return False
        except:
            return False
    
    def show_setup_wizard(self):
        """Показать мастер настройки"""
        config = show_setup_wizard()
        if config:
            self.apply_config(config)
            messagebox.showinfo("✅ Готово!", "Настройки сохранены! Можно начинать торговлю.")
        else:
            # Если настройка отменена, закрываем приложение
            if messagebox.askquestion(
                "Выход", 
                "Настройка отменена. Закрыть приложение?",
                icon='question'
            ) == 'yes':
                self.window.destroy()
                return
    
    def apply_config(self, config):
        """Применение конфигурации"""
        try:
            # Обновляем класс конфигурации
            BybitConfig.API_KEY = config['api_key']
            BybitConfig.API_SECRET = config['api_secret']  
            BybitConfig.TESTNET = config['testnet']
            BybitConfig.MONITOR_INTERVAL = config['monitor_interval']
            
            # Обновляем пользовательские настройки
            BybitConfig.USER_SETTINGS.update({
                'watchlist': config['watchlist'],
                'target_symbols': config['target_symbols'], 
                'auto_buy_enabled': config['auto_buy_enabled'],
                'buy_amount_usdt': config['buy_amount_usdt'],
                'max_daily_trades': config['max_daily_trades'],
                'buy_thresholds': config['buy_thresholds']
            })
            
            # Создаем трейдера
            self.trader = BybitCryptoTrader()
            
            # Обновляем интерфейс
            self.update_status_display()
            
            return True
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось применить конфигурацию: {str(e)}")
            return False
    
    def setup_ui(self):
        """Настройка интерфейса"""
        # Главное меню
        self.setup_menu()
        
        # Статусная панель
        self.setup_status_panel()
        
        # Основное содержимое
        self.setup_main_content()
        
        # Панель управления
        self.setup_control_panel()
        
    def setup_menu(self):
        """Настройка меню"""
        menubar = tk.Menu(self.window)
        self.window.config(menu=menubar)
        
        # Файл
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="📁 Файл", menu=file_menu)
        file_menu.add_command(label="⚙️ Настройки...", command=self.show_setup_wizard)
        file_menu.add_separator()
        file_menu.add_command(label="❌ Выход", command=self.on_closing)
        
        # Торговля
        trade_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="📈 Торговля", menu=trade_menu)
        trade_menu.add_command(label="▶️ Запустить мониторинг", command=self.start_monitoring)
        trade_menu.add_command(label="⏹️ Остановить мониторинг", command=self.stop_monitoring)
        trade_menu.add_separator()
        trade_menu.add_command(label="💰 Проверить баланс", command=self.check_balance)
        
        # Справка
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="❓ Справка", menu=help_menu)
        help_menu.add_command(label="📚 О программе", command=self.show_about)
    
    def setup_status_panel(self):
        """Статусная панель"""
        status_frame = tb.Frame(self.window)
        status_frame.pack(fill=X, padx=10, pady=5)
        
        # Статус подключения
        self.connection_status = tb.Label(
            status_frame, 
            text="🔴 Не подключен",
            font=("Arial", 10, "bold")
        )
        self.connection_status.pack(side=LEFT)
        
        # Режим работы
        self.mode_status = tb.Label(
            status_frame, 
            text="🧪 TESTNET",
            foreground="orange"
        )
        self.mode_status.pack(side=LEFT, padx=(20, 0))
        
        # Статус торговли
        self.trading_status = tb.Label(
            status_frame, 
            text="🤖 Автоторговля: ВЫКЛ",
            foreground="red"
        )
        self.trading_status.pack(side=LEFT, padx=(20, 0))
        
        # Время обновления
        self.update_time = tb.Label(
            status_frame, 
            text="⏰ Последнее обновление: ---"
        )
        self.update_time.pack(side=RIGHT)
    
    def setup_main_content(self):
        """Основное содержимое"""
        # Notebook для вкладок
        self.notebook = ttk.Notebook(self.window)
        self.notebook.pack(fill=BOTH, expand=True, padx=10, pady=5)
        
        # Вкладка мониторинга
        self.setup_monitoring_tab()
        
        # Вкладка графиков
        self.setup_charts_tab()
        
        # Вкладка истории сделок
        self.setup_history_tab()
        
        # Вкладка настроек
        self.setup_settings_tab()
    
    def setup_monitoring_tab(self):
        """Вкладка мониторинга"""
        monitor_frame = tb.Frame(self.notebook)
        self.notebook.add(monitor_frame, text="📊 Мониторинг")
        
        # Заголовок
        title_frame = tb.Frame(monitor_frame)
        title_frame.pack(fill=X, padx=10, pady=5)