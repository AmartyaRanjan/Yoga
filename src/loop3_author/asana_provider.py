import sqlite3
import json
from typing import Optional
from ..core.schemas import AsanaDef, AngleRange
from .interfaces import IAsanaProvider
from .llm_client import LLMClient

class LocalAsanaProvider(IAsanaProvider):
    def __init__(self, db_path: str = "data/asanas.db"):
        self.db_path = db_path
        self.llm = LLMClient()
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS asanas
                     (name TEXT PRIMARY KEY, definition_json TEXT)''')
        
        # Seed basic Warrior II if not exists
        c.execute("SELECT name FROM asanas WHERE name='Warrior II'")
        if not c.fetchone():
            warrior2 = AsanaDef(
                name="Warrior II",
                key_joints=["right_knee", "left_hip"], # etc
                ideal_angles={
                    "right_knee": AngleRange(min_deg=80, max_deg=110),
                    "left_knee": AngleRange(min_deg=160, max_deg=180),
                    "right_shoulder": AngleRange(min_deg=80, max_deg=100)
                },
                alignment_rules={}
            )
            c.execute("INSERT INTO asanas VALUES (?, ?)", 
                      ("Warrior II", warrior2.model_dump_json()))
            conn.commit()

        conn.close()

    def get_asana(self, name: str) -> Optional[AsanaDef]:
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("SELECT definition_json FROM asanas WHERE name=?", (name,))
        row = c.fetchone()
        conn.close()
        
        if row:
            return AsanaDef.model_validate_json(row[0])
        else:
            print(f"[Loop 3] Asana '{name}' not found locally. Triggering LLM...")
            # Trigger LLM here
            return self.fetch_from_llm(name)

    def fetch_from_llm(self, name: str) -> Optional[AsanaDef]:
        print(f"[Loop 3] Fetching '{name}' from LLM...")
        asana = self.llm.generate_asana_definition(name)
        if asana:
            # In a real app, we would ask USER for confirmation here before saving.
            # For this pipeline, we save it.
            print(f"[Loop 3] LLM found definition for '{name}'. Saving to DB.")
            self.save_asana(asana)
            return asana
        return None
    
    def save_asana(self, asana: AsanaDef):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("INSERT OR REPLACE INTO asanas VALUES (?, ?)", 
                  (asana.name, asana.model_dump_json()))
        conn.commit()
        conn.close()
