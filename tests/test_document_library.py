"""Tests de non-régression pour la bibliothèque documentaire locale."""
import tempfile
import unittest
from pathlib import Path
from services import database


class DocumentLibraryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.old_path = database.DATABASE_PATH
        database.DATABASE_PATH = Path(self.temp.name) / "test.db"
        database.initialize_database()

    def tearDown(self):
        database.DATABASE_PATH = self.old_path
        self.temp.cleanup()

    def test_category_and_passage_search(self):
        doc_id = database.add_document(
            "Rapport PND", str(Path(self.temp.name) / "pnd.txt"), ".txt",
            "indicateurs développement", category="PND ADEEG", year="2025-2030"
        )
        database.save_document_chunks(doc_id, [
            (1, "Le programme PND ADEEG définit des indicateurs de suivi du développement régional.")
        ])
        docs = database.search_documents("PND", "PND ADEEG")
        self.assertEqual(len(docs), 1)
        hits = database.search_document_chunks("indicateurs développement", document_id=doc_id)
        self.assertTrue(hits)
        self.assertEqual(hits[0]["page_number"], 1)

    def test_conversation_message_persistence(self):
        conversation_id = database.new_conversation("Test")
        database.save_message(conversation_id, "user", "Bonjour")
        messages = database.get_messages(conversation_id)
        self.assertEqual(messages[0]["content"], "Bonjour")


if __name__ == "__main__":
    unittest.main()
