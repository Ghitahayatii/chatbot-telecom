"""Petite évaluation du chatbot : pose des questions dont on connaît la réponse
et vérifie que le bon document est retrouvé. Les résultats vont dans le rapport.

Usage :  python scripts/evaluate.py
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv  # noqa: E402

load_dotenv()
from app.llm import get_provider  # noqa: E402
from app.rag import RagEngine  # noqa: E402

QUESTIONS = [
    ("Combien coûte le forfait Confort ?", "01_offres_mobile.md"),
    ("Comment consulter mon solde ?", "01_offres_mobile.md"),
    ("Quel est le délai d'installation de la fibre ?", "02_internet_fibre_adsl.md"),
    ("Je déménage, comment transférer ma box ?", "02_internet_fibre_adsl.md"),
    ("Le voyant PON de ma box est rouge", "03_depannage_internet.md"),
    ("Mon wifi est très lent", "03_depannage_internet.md"),
    ("Quelle est la date limite pour payer ma facture ?", "04_facturation_paiement.md"),
    ("Ma ligne est suspendue car je n'ai pas payé", "04_facturation_paiement.md"),
    ("Combien coûte le pass Europe ?", "05_roaming_international.md"),
    ("Comment activer le roaming ?", "05_roaming_international.md"),
    ("J'ai perdu ma carte SIM", "06_sim_esim_portabilite.md"),
    ("Comment garder mon numéro en changeant d'opérateur ?", "06_sim_esim_portabilite.md"),
]

engine = RagEngine(get_provider())
ok, total_ms = 0, 0
print(f"Mode : {engine.provider.name}\n")
for question, expected in QUESTIONS:
    t = time.perf_counter()
    found = engine.search(question)
    total_ms += (time.perf_counter() - t) * 1000
    top = found[0]["source"] if found else "-"
    good = top == expected
    ok += good
    print(f"{'OK ' if good else 'NON'} | {question:<55} -> {top}")

print(f"\nBon document en 1re position : {ok}/{len(QUESTIONS)} ({100 * ok // len(QUESTIONS)} %)")
print(f"Temps moyen de recherche : {total_ms / len(QUESTIONS):.0f} ms")
