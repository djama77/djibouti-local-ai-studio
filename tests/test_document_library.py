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

    def test_accent_insensitive_search_and_relevance(self):
        first = database.add_document(
            "Rapport démographique", str(Path(self.temp.name) / "demographie.txt"),
            ".txt", category="RGPH-3"
        )
        second = database.add_document(
            "Note générale", str(Path(self.temp.name) / "note.txt"),
            ".txt", category="Autres documents"
        )
        database.save_document_chunks(first, [
            (4, "La démographie régionale décrit la population et les ménages."),
            (5, "Ce passage évoque seulement la population.")
        ])
        database.save_document_chunks(second, [
            (1, "La météo et les transports sont abordés dans cette note.")
        ])
        hits = database.search_document_chunks(
            "démographie population ménages", category="RGPH-3"
        )
        self.assertTrue(hits)
        self.assertEqual(hits[0]["page_number"], 4)
        self.assertEqual(hits[0]["coverage"], 1.0)
        self.assertEqual(hits[0]["document_id"], first)

    def test_search_terms_include_short_numbers(self):
        doc_id = database.add_document(
            "Tableau indicateurs", str(Path(self.temp.name) / "indicateurs.txt"),
            ".txt", category="PND ADEEG"
        )
        database.save_document_chunks(doc_id, [(2, "Objectif 17 : réduire les écarts territoriaux.")])
        hits = database.search_document_chunks("objectif 17", document_id=doc_id)
        self.assertTrue(hits)
        self.assertIn("17", hits[0]["matched_terms"])

    def test_conversation_message_persistence(self):
        conversation_id = database.new_conversation("Test")
        database.save_message(conversation_id, "user", "Bonjour")
        messages = database.get_messages(conversation_id)
        self.assertEqual(messages[0]["content"], "Bonjour")


if __name__ == "__main__":
    unittest.main()
