from datetime import datetime
from sqlite_utils import Database

class AgentMem:
    def __init__(self, db_path="agent_memory.db"):
        self.db = Database(db_path)
        self._init_tables()
        print(f"✅ AgentMem ready | DB: {db_path}")

    def _init_tables(self):
        if "chats" not in self.db.table_names():
            self.db["chats"].create({
                "id": int, "role": str, "content": str, "timestamp": str
            }, pk="id")
            try:
                self.db["chats"].enable_fts(["content"], create_triggers=True)
            except:
                pass

        if "facts" not in self.db.table_names():
            self.db["facts"].create({
                "key": str, "value": str, "timestamp": str, "importance": int
            }, pk="key")

    def save_chat(self, role, content):
        if not content or not content.strip():
            return
        self.db["chats"].insert({
            "role": role,
            "content": content.strip(),
            "timestamp": datetime.now().isoformat()
        })

    def get_context(self, query=None):
        context = "=== RECENT HISTORY ===\n"
        rows = list(self.db["chats"].rows_where(order_by="-timestamp", limit=10))
        for r in reversed(rows):
            context += f"{r['role']}: {r['content']}\n"

        if query:
            try:
                relevant = list(self.db["chats"].search(query, limit=5))
                if relevant:
                    context += "\n=== RELEVANT ===\n"
                    for r in relevant:
                        context += f"- {r['content']}\n"
            except:
                pass
        return context.strip()

    def save_fact(self, key, value, importance=5):
        if not value or not value.strip():
            return
        self.db["facts"].insert({
            "key": key,
            "value": value.strip(),
            "timestamp": datetime.now().isoformat(),
            "importance": importance
        }, replace=True)

    def close(self):
        self.db.close()

print("✅ Simple AgentMem file created. Ready for test.")
