import os
import asyncio
from dotenv import load_dotenv

from google.adk.agents import Agent
from google.adk.runners import InMemoryRunner

# ==========================================
# 1. LOAD CONFIGURATION
# ==========================================
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    # Fallback: If .env fails, try system variables or ask for manual input
    print("⚠️ API key not found via load_dotenv.")
    # Uncomment the line below to hardcode key for testing:
    # api_key = "PASTE_KEY_HERE" 

if not api_key:
    print("❌ ERROR: Key not found. Please check your .env file.")
    exit()

os.environ["GOOGLE_API_KEY"] = api_key

# ==========================================
# 2. DATA (MOCK CRM)
# ==========================================
PRODUCT_DB = {
    "techpro laptop": {"stock": 12, "price": 1200, "margin": 0.20},
    "superphone 15":  {"stock": 0,  "price": 999,  "margin": 0.15},
    "4k monitor":     {"stock": 50, "price": 450,  "margin": 0.30},
    "office chair":   {"stock": 5,  "price": 250,  "margin": 0.50},
}

# ==========================================
# 3. TOOLS (Both are now Python functions)
# ==========================================

def check_inventory_tool(product_name: str) -> str:
    """
    Searches for a product in the internal database.
    Returns stock status, price, and allowable discount.
    """
    print(f"\n[System] 🔍 CRM Query: '{product_name}'...")
    product_name = product_name.lower()
    
    found_item = None
    for key, data in PRODUCT_DB.items():
        if product_name in key:
            found_item = (key, data)
            break
    
    if found_item:
        name, data = found_item
        max_discount = int(data['margin'] * 100)
        availability = "✅ IN STOCK" if data['stock'] > 0 else "❌ OUT OF STOCK"
        return f"CRM: {name.title()} | {availability} ({data['stock']} units) | Price: ${data['price']} | Max Discount: {max_discount}%"
    else:
        return "CRM: Product not found."


def fake_google_search(query: str) -> str:
    """
    Simulates a Google Search for demo purposes.
    Returns competitor info and reviews.
    """
    print(f"\n[System] 🌐 Web Search (Simulated): '{query}'...")
    query = query.lower()
    
    # Simple mock responses for the demo scenario
    if "techpro" in query:
        return """
        Search results for TechPro Laptop:
        1. TechRadar: 'Best laptop of the year, excellent battery life (12 hours).'
        2. Comparison: TechPro is faster than MacBook Air, but slightly heavier.
        3. Competitor Price: Amazon sells a similar model for $1150.
        """
    elif "monitor" in query:
        return """
        Search results for 4K Monitor:
        1. Reviews: Excellent color accuracy, perfect for designers.
        2. Competitors: A similar model from Dell costs $50 more.
        """
    else:
        return "Search yielded no specific results, but reviews are generally positive."

print("✅ Tools are ready.")

# ==========================================
# 4. AGENT CREATION
# ==========================================
sales_agent = Agent(
    name="Enterprise_Sales_Bot",
    model="gemini-2.5-flash",
    description="Corporate sales assistant.",
    instruction="""
    You are a sales manager assistant. 
    1. If asked for price/availability -> use 'check_inventory_tool'.
    2. If asked for reviews/comparisons -> use 'fake_google_search'.
    3. If asked for a discount -> check the max discount in CRM and offer slightly less.
    Be concise and professional.
    """,
    # Using only standard python functions now
    tools=[check_inventory_tool, fake_google_search] 
)

print(f"✅ Agent '{sales_agent.name}' created.")

# ==========================================
# 5. EXECUTION
# ==========================================
async def main():
    runner = InMemoryRunner(agent=sales_agent)
    print("\n💼 SALES AGENT READY. (Type 'exit' to quit)")
    
    while True:
        try:
            user_input = input("\n👤 Manager: ")
            if user_input.lower() in ["exit", "quit"]:
                break
            
            # Run the agent
            response = await runner.run_debug(user_input)
            print(f"🤖 Agent: {response[-1].content.parts[0].text}")
            
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
