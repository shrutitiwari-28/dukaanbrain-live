import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")


class Settings:
    gemini_api_key = os.getenv("GEMINI_API_KEY", "")
    gemini_model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    gemini_qa_model = os.getenv("GEMINI_QA_MODEL", "gemini-2.5-flash-lite")
    firebase_credentials = os.getenv("FIREBASE_CREDENTIALS", "")
    shop_id = os.getenv("SHOP_ID", "demo-shop")
    data_path = os.getenv("DUKAAN_DATA_PATH", str(ROOT / "data" / "store.json"))
    cors_origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")]


settings = Settings()

# One complete demo (kirana); the others change vocabulary/units so the architecture is adaptable.
BUSINESS_PROFILES = {
    "kirana": {"label": "Kirana Store", "customer_term": "Khata customer", "item_term": "Product",
               "units": ["kg", "litre", "packet", "piece"], "demo": True},
    "medical": {"label": "Medical Store", "customer_term": "Patient", "item_term": "Medicine",
                "units": ["strip", "bottle", "piece"], "demo": False},
    "bakery": {"label": "Bakery", "customer_term": "Customer", "item_term": "Item",
               "units": ["piece", "kg", "box"], "demo": False},
    "clothing": {"label": "Clothing Shop", "customer_term": "Customer", "item_term": "Garment",
                 "units": ["piece", "set"], "demo": False},
    "hardware": {"label": "Hardware Shop", "customer_term": "Customer", "item_term": "Material",
                 "units": ["piece", "kg", "metre"], "demo": False},
    "salon": {"label": "Salon", "customer_term": "Client", "item_term": "Service/Product",
              "units": ["service", "piece"], "demo": False},
    "vendor": {"label": "Local Vendor", "customer_term": "Customer", "item_term": "Item",
               "units": ["kg", "dozen", "piece"], "demo": False},
}
