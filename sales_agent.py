import os
import asyncio
from dotenv import load_dotenv

from google.adk.agents import Agent
from google.adk.runners import InMemoryRunner

# ==========================================
# 1. ЗАГРУЗКА НАСТРОЕК
# ==========================================
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    # Fallback: Если .env не сработал, попробуем найти в переменных системы или попросим вставить
    print("⚠️ API ключ не найден через load_dotenv.")
    # Если хотите, раскомментируйте строку ниже и вставьте ключ напрямую для теста:
    # api_key = "ВСТАВЬТЕ_КЛЮЧ_СЮДА" 

if not api_key:
    print("❌ ОШИБКА: Ключ не найден. Проверьте .env файл.")
    exit()

os.environ["GOOGLE_API_KEY"] = api_key

# ==========================================
# 2. ДАННЫЕ (CRM)
# ==========================================
PRODUCT_DB = {
    "techpro laptop": {"stock": 12, "price": 1200, "margin": 0.20},
    "superphone 15":  {"stock": 0,  "price": 999,  "margin": 0.15},
    "4k monitor":     {"stock": 50, "price": 450,  "margin": 0.30},
    "office chair":   {"stock": 5,  "price": 250,  "margin": 0.50},
}

# ==========================================
# 3. ИНСТРУМЕНТЫ (Оба теперь Python-функции)
# ==========================================

def check_inventory_tool(product_name: str) -> str:
    """
    Ищет товар во внутренней базе данных. 
    Возвращает остаток, цену и допустимую скидку.
    """
    print(f"\n[System] 🔍 CRM Запрос: '{product_name}'...")
    product_name = product_name.lower()
    
    found_item = None
    for key, data in PRODUCT_DB.items():
        if product_name in key:
            found_item = (key, data)
            break
    
    if found_item:
        name, data = found_item
        max_discount = int(data['margin'] * 100)
        availability = "✅ В НАЛИЧИИ" if data['stock'] > 0 else "❌ НЕТ НА СКЛАДЕ"
        return f"CRM: {name.title()} | {availability} ({data['stock']} шт.) | Цена: ${data['price']} | Макс. скидка: {max_discount}%"
    else:
        return "CRM: Товар не найден."


def fake_google_search(query: str) -> str:
    """
    Симулирует поиск в Google для демо-целей.
    Возвращает информацию о конкурентах и отзывы.
    """
    print(f"\n[System] 🌐 Web Search (Simulated): '{query}'...")
    query = query.lower()
    
    # Простые заготовки ответов для вашего демо-сценария
    if "techpro" in query:
        return """
        Результаты поиска для TechPro Laptop:
        1. TechRadar: 'Лучший ноутбук года, отличная батарея (12 часов).'
        2. Сравнение: TechPro быстрее, чем MacBook Air, но тяжелее.
        3. Цена конкурентов: Amazon продает похожую модель за $1150.
        """
    elif "monitor" in query:
        return """
        Результаты поиска для 4K Monitor:
        1. Отзывы: Отличная цветопередача, подходит для дизайнеров.
        2. Конкуренты: Модель от Dell стоит на $50 дороже.
        """
    else:
        return "Поиск не дал конкретных результатов, но в целом отзывы положительные."

print("✅ Инструменты готовы.")

# ==========================================
# 4. СОЗДАНИЕ АГЕНТА
# ==========================================
sales_agent = Agent(
    name="Enterprise_Sales_Bot",
    model="gemini-2.5-flash",
    description="Корпоративный помощник.",
    instruction="""
    Ты — ассистент менеджера по продажам. 
    1. Если спрашивают цену/наличие -> используй 'check_inventory_tool'.
    2. Если спрашивают отзывы/сравнение -> используй 'fake_google_search'.
    3. Если просят скидку -> посмотри макс. скидку в CRM и предложи чуть меньше.
    Будь краток.
    """,
    # Теперь тут только обычные функции, ошибки быть не должно
    tools=[check_inventory_tool, fake_google_search] 
)

print(f"✅ Агент '{sales_agent.name}' создан.")

# ==========================================
# 5. ЗАПУСК
# ==========================================
async def main():
    runner = InMemoryRunner(agent=sales_agent)
    print("\n💼 SALES AGENT ГОТОВ. (Введите 'exit' для выхода)")
    
    while True:
        try:
            user_input = input("\n👤 Менеджер: ")
            if user_input.lower() in ["exit", "quit"]:
                break
            
            # Агент работает
            response = await runner.run_debug(user_input)
            print(f"🤖 Агент: {response[-1].content.parts[0].text}")
            
        except Exception as e:
            print(f"Ошибка: {e}")

if __name__ == "__main__":
    asyncio.run(main())