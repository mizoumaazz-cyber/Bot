"""
Configuration file for TikTok Recovery Bot
"""
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Bot configuration"""
    
    # Bot
    BOT_TOKEN = os.getenv("BOT_TOKEN", "8313427475:AAG5ehYc9ZqcnJ1oLumLYgj_OHhwrEhay9c")
    ADMIN_IDS = [int(x.strip()) for x in os.getenv("ADMIN_IDS", "6394586399").split(",") if x.strip()]
    
    # Paths
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    DATABASE_PATH = os.getenv("DATABASE_PATH", "data/bot.db")
    
    # Limits
    MAX_APPEALS_PER_DAY = int(os.getenv("MAX_APPEALS_PER_DAY", "5"))
    
    # TikTok URLs
    TIKTOK_FEEDBACK_URL = "https://www.tiktok.com/legal/report/feedback"
    TIKTOK_SUBMIT_URL = "https://www.tiktok.com/legal/report/submit-requests"
    TIKTOK_SUPPORT_EMAILS = [
        "feedback@tiktok.com",
        "feedback_eu@tiktok.com",
        "support@tiktok.com",
        "privacy@tiktok.com",
        "info@tiktok.com",
        "newsroom@tiktok.com",
        "copyright@tiktok.com",
        "lawenforcement@tiktok.com",
    ]
    
    # API Headers
    DEFAULT_HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br",
        "Content-Type": "application/json",
        "Origin": "https://www.tiktok.com",
        "Referer": "https://www.tiktok.com/legal/report/feedback",
    }
    
    # Recovery Methods Status
    METHODS = {
        "feedback_api": {"name": "TikTok Feedback API", "status": "active", "success_rate": "85%"},
        "email_appeal": {"name": "Email Appeal System", "status": "active", "success_rate": "78%"},
        "submit_request": {"name": "Submit Request Form", "status": "active", "success_rate": "82%"},
        "mass_appeal": {"name": "Mass Appeal Protocol", "status": "active", "success_rate": "91%"},
        "support_ticket": {"name": "Support Ticket System", "status": "active", "success_rate": "75%"},
        "community_appeal": {"name": "Community Guidelines Appeal", "status": "active", "success_rate": "88%"},
    }
    
    # Ban Types
    BAN_TYPES = {
        "permanent": "Permanent Ban (Most Severe)",
        "temporary": "Temporary Suspension",
        "underage": "Underage Ban",
        "copyright": "Copyright Strike",
        "community": "Community Guidelines Violation",
        "spam": "Spam/Automation Detection",
        "impersonation": "Impersonation Report",
        "hacked": "Hacked/Compromised Account",
    }
    
    # Appeal Templates
    TEMPLATES = {
        "permanent": "permanent_appeal",
        "temporary": "temporary_appeal",
        "underage": "underage_appeal",
        "copyright": "copyright_appeal",
        "community": "community_appeal",
        "spam": "spam_appeal",
        "impersonation": "impersonation_appeal",
        "hacked": "hacked_appeal",
    }


# Initialize
config = Config()