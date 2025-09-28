"""
Конфигурационный модуль для Bybit крипто-трейдера
"""
import os
from dotenv import load_dotenv

# Загружаем переменные окружения из .env файла
load_dotenv()

class BybitConfig:
    """Конфигурация для подключения к Bybit API"""
    
    # API ключи (должны быть настроены в .env файле или здесь)
    API_KEY = os.getenv('BYBIT_API_KEY', 'YOUR_API_KEY_HERE')
    API_SECRET = os.getenv('BYBIT_API_SECRET', 'YOUR_API_SECRET_HERE')
    
    # Настройки торговли
    TESTNET = os.getenv('BYBIT_TESTNET', 'True').lower() == 'true'  # По умолчанию тестовая сеть
    
    # Настройки мониторинга
    MONITOR_INTERVAL = int(os.getenv('MONITOR_INTERVAL', '60'))  # Интервал мониторинга в секундах
    
    # Пользовательские настройки торговли
    USER_SETTINGS = {
        # Список криптовалют для мониторинга
        'watchlist': [
            'BTCUSDT',
            'ETHUSDT', 
            'ADAUSDT',
            'SOLUSDT',
            'DOTUSDT'
        ],
        
        # Настройки покупки
        'auto_buy_enabled': False,  # Автоматическая покупка отключена по умолчанию
        'buy_amount_usdt': 10.0,    # Сумма покупки в USDT
        'max_daily_trades': 5,      # Максимум сделок в день
        
        # Настройки продажи
        'auto_sell_enabled': False,  # Автоматическая продажа отключена по умолчанию
        'sell_percentage': 50.0,     # Процент от позиции для продажи (50% = половина)
        'sell_all_positions': False, # Продавать всю позицию сразу
        
        # Пороговые значения для покупки (процентное падение цены)
        'buy_thresholds': {
            'BTCUSDT': -5.0,   # Покупать при падении на 5%
            'ETHUSDT': -4.0,   # Покупать при падении на 4%
            'ADAUSDT': -6.0,   # Покупать при падении на 6%
            'SOLUSDT': -5.5,   # Покупать при падении на 5.5%
            'DOTUSDT': -5.0    # Покупать при падении на 5%
        },
        
        # Пороговые значения для продажи (процентный рост цены)
        'sell_thresholds': {
            'BTCUSDT': 10.0,   # Продавать при росте на 10%
            'ETHUSDT': 8.0,    # Продавать при росте на 8%
            'ADAUSDT': 12.0,   # Продавать при росте на 12%
            'SOLUSDT': 11.0,   # Продавать при росте на 11%
            'DOTUSDT': 10.0    # Продавать при росте на 10%
        },
        
        # Целевые криптовалюты для покупки (пользователь может выбрать)
        'target_symbols': ['BTCUSDT'],  # По умолчанию только Bitcoin
        
        # Уведомления
        'notifications': {
            'price_alerts': True,
            'trade_confirmations': True,
            'error_notifications': True
        }
    }
    
    @classmethod
    def validate_config(cls):
        """Проверка корректности конфигурации"""
        if cls.API_KEY == 'YOUR_API_KEY_HERE' or cls.API_SECRET == 'YOUR_API_SECRET_HERE':
            return False, "Не настроены API ключи. Пожалуйста, настройте BYBIT_API_KEY и BYBIT_API_SECRET"
        return True, "Конфигурация валидна"
    
    @classmethod
    def get_user_targets(cls):
        """Получить список целевых криптовалют для покупки"""
        return cls.USER_SETTINGS['target_symbols']
    
    @classmethod
    def set_user_targets(cls, symbols):
        """Установить список целевых криптовалют для покупки"""
        cls.USER_SETTINGS['target_symbols'] = symbols
        print(f"Установлены целевые криптовалюты: {', '.join(symbols)}")