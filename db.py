"""
Database module for storing users and appeals
"""
import aiosqlite
import os
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from config import config

class Database:
    """Async database handler"""
    
    def __init__(self):
        self.db_path = os.path.join(config.BASE_DIR, config.DATABASE_PATH)
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
    
    async def init(self):
        """Initialize database tables"""
        async with aiosqlite.connect(self.db_path) as db:
            # Users table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    first_name TEXT,
                    last_name TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    last_activity TEXT DEFAULT CURRENT_TIMESTAMP,
                    is_banned INTEGER DEFAULT 0,
                    ban_reason TEXT,
                    ban_until TEXT,
                    total_appeals INTEGER DEFAULT 0,
                    language TEXT DEFAULT 'en'
                )
            """)
            
            # Appeals table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS appeals (
                    appeal_id TEXT PRIMARY KEY,
                    user_id INTEGER,
                    username TEXT,
                    tiktok_username TEXT,
                    email TEXT,
                    ban_type TEXT,
                    description TEXT,
                    method TEXT,
                    status TEXT DEFAULT 'pending',
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    response_text TEXT,
                    FOREIGN KEY (user_id) REFERENCES users(user_id)
                )
            """)
            
            # Statistics table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS statistics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT UNIQUE,
                    total_appeals INTEGER DEFAULT 0,
                    successful INTEGER DEFAULT 0,
                    failed INTEGER DEFAULT 0,
                    method_breakdown TEXT DEFAULT '{}'
                )
            """)
            
            # Logs table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    action TEXT,
                    details TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            await db.commit()
    
    async def add_user(self, user_id: int, username: str, first_name: str, last_name: str):
        """Add or update user"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT OR IGNORE INTO users (user_id, username, first_name, last_name)
                VALUES (?, ?, ?, ?)
            """, (user_id, username, first_name, last_name))
            await db.execute("""
                UPDATE users 
                SET username = ?, first_name = ?, last_name = ?, last_activity = ?
                WHERE user_id = ?
            """, (username, first_name, last_name, datetime.now().isoformat(), user_id))
            await db.commit()
    
    async def add_appeal(self, appeal_id: str, user_id: int, tiktok_username: str, 
                        email: str, ban_type: str, description: str, method: str):
        """Add new appeal"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT INTO appeals (appeal_id, user_id, tiktok_username, email, ban_type, description, method)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (appeal_id, user_id, tiktok_username, email, ban_type, description, method))
            
            await db.execute("""
                UPDATE users SET total_appeals = total_appeals + 1 WHERE user_id = ?
            """, (user_id,))
            
            await db.commit()
    
    async def get_user_appeals(self, user_id: int) -> List[Dict[str, Any]]:
        """Get all appeals for a user"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                "SELECT * FROM appeals WHERE user_id = ? ORDER BY created_at DESC",
                (user_id,)
            )
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]
    
    async def get_appeal(self, appeal_id: str) -> Optional[Dict[str, Any]]:
        """Get appeal by ID"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                "SELECT * FROM appeals WHERE appeal_id = ?",
                (appeal_id,)
            )
            row = await cursor.fetchone()
            return dict(row) if row else None
    
    async def get_daily_appeals_count(self, user_id: int) -> int:
        """Count today's appeals for a user"""
        today = datetime.now().strftime("%Y-%m-%d")
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("""
                SELECT COUNT(*) FROM appeals 
                WHERE user_id = ? AND DATE(created_at) = ?
            """, (user_id, today))
            row = await cursor.fetchone()
            return row[0] if row else 0
    
    async def update_appeal_status(self, appeal_id: str, status: str, response_text: str = ""):
        """Update appeal status"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                UPDATE appeals 
                SET status = ?, response_text = ?, updated_at = ?
                WHERE appeal_id = ?
            """, (status, response_text, datetime.now().isoformat(), appeal_id))
            await db.commit()
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get overall statistics"""
        async with aiosqlite.connect(self.db_path) as db:
            # Total users
            cursor = await db.execute("SELECT COUNT(*) FROM users")
            total_users = (await cursor.fetchone())[0]
            
            # Total appeals
            cursor = await db.execute("SELECT COUNT(*) FROM appeals")
            total_appeals = (await cursor.fetchone())[0]
            
            # Today's appeals
            today = datetime.now().strftime("%Y-%m-%d")
            cursor = await db.execute("""
                SELECT COUNT(*) FROM appeals WHERE DATE(created_at) = ?
            """, (today,))
            today_appeals = (await cursor.fetchone())[0]
            
            # Active (pending) appeals
            cursor = await db.execute(
                "SELECT COUNT(*) FROM appeals WHERE status = 'pending'"
            )
            active_appeals = (await cursor.fetchone())[0]
            
            # Successful appeals
            cursor = await db.execute(
                "SELECT COUNT(*) FROM appeals WHERE status = 'success'"
            )
            successful = (await cursor.fetchone())[0]
            
            success_rate = round((successful / total_appeals * 100), 1) if total_appeals > 0 else 0
            
            return {
                "total_users": total_users,
                "total_appeals": total_appeals,
                "today_appeals": today_appeals,
                "active_appeals": active_appeals,
                "successful": successful,
                "success_rate": success_rate,
            }
    
    async def log_action(self, user_id: int, action: str, details: str = ""):
        """Log user action"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT INTO logs (user_id, action, details)
                VALUES (?, ?, ?)
            """, (user_id, action, details))
            await db.commit()


# Initialize
db = Database()