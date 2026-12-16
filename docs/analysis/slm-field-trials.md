---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "slm-field-trials",
  "kind": "analysis",
  "version": 1,
  "title": "Które błędy SLM wykrywa dopiero kontrola kodu?",
  "status": "draft",
  "owner": "wellmanifest/slm",
  "scope": "repository",
  "created": "2026-12-16",
  "updated": "2026-12-16",
  "review_after": "2027-01-16",
  "source_revision": "7f993da4695930b2d26849ab6ee3582da89693b0",
  "affected_repositories": [
    "wellmanifest/slm"
  ],
  "evidence": [
    "https://github.com/subactor/docs/blob/f7ce611ba6586746c6efb71a87440b8d8b0e3ed7/architecture/analysis/oqllm-polyglot.md",
    "https://github.com/subactor/docs/blob/d08464e7a8290b95db671b6027a0312728715269/architecture/analysis/oqllm-refactor-ab.md",
    "https://github.com/semcod/gitev/pull/50",
    "repo://wellmanifest/slm/docs/analysis/slm-field-trials.json"
  ]
}
---

# Które błędy SLM wykrywa dopiero kontrola kodu?

<!-- docs:section question -->
## Pytanie

Czy wystarczy dołączyć kryteria do polecenia i zaakceptować kod po zaliczeniu testów?

<!-- docs:section scope -->
## Zakres

Porównujemy dwie serie zmian w ArchPat, CQL i Redup z naprawami GitEv.
Jednostką pokrycia manifestu jest sześć zadań w rzeczywistych repozytoriach.
Próby syntetyczne, ponowienia i pomiary dostępności mają osobne mianowniki.

<!-- docs:section method -->
## Metoda

Sprawdziliśmy skróty obu opublikowanych analiz względem ich manifestów.
Dla GitEv porównaliśmy pliki binarnie i przeliczyliśmy skróty dziesięciu
odpowiedzi. Kod dopuszczony do testów sprawdziliśmy ponownie w izolacji
Willbench. Dla dwóch znanych błędów przygotowaliśmy po jednej dodatkowej
próbie z typami i opisem operacji. Zachowaliśmy model, parametry i testy.
GitEv sprawdzał zakres przed wykonaniem. Model nie dostał testów oceniających.

<!-- docs:section evidence -->
## Materiał

[Seria pierwsza](https://github.com/subactor/docs/blob/f7ce611ba6586746c6efb71a87440b8d8b0e3ed7/architecture/analysis/oqllm-polyglot.md), [seria A/B](https://github.com/subactor/docs/blob/d08464e7a8290b95db671b6027a0312728715269/architecture/analysis/oqllm-refactor-ab.md), [GitEv #50](https://github.com/semcod/gitev/pull/50),
[skróty odpowiedzi i wskazówki](slm-field-trials.json) oraz [manifest](slm-field-trials.report.json).
Z serii A/B pochodzi informacja o 37 zdarzeniach Logs. Nie odtwarzaliśmy
tego łańcucha z danych prywatnych. Test Logs pakietu używa zdarzeń syntetycznych.

<!-- docs:section facts -->
## Wyniki

| Zbiór | Obserwacja |
| --- | --- |
| Pierwsze trzy zmiany | 0/3 poprawnych pierwszych propozycji. Po przeglądzie 153/153 testów. |
| Kolejne trzy zmiany | Cel i cel z kryteriami po 0/3 bez korekty, po 1/3 po poprawie wcięcia Pythona. Po przeglądzie 160/160 testów. |
| CLI GitEv | Dwie z trzech literówek naprawione od razu po przygotowaniu środowiska. Timeout zostawił trzeci plik bez zmiany. Ponowienie odtworzyło oryginał. |
| Pięć nowych funkcji GitEv | Przykłady 0/5, opcja automatycznych wskazówek 3/5. Dla tag_map nie dobrano wskazówki. |
| Dwa znane błędy | Ponowienie z kategorią błędu 0/2. Osobna próba z typami i konkretnymi operacjami 2/2. |

W CQL 39 testów nie wykryło dwóch nowych błędów TS2345. Po pokazaniu
sygnatury i typu zwrotnego wynik kompilatora wrócił do sześciu błędów bazowych.
W Redup 16 testów przeszło mimo dwóch wywołań `entry`. D1 trafił 4/9
przy rotacji odpowiedzi. Publiczny Qwen dał 0/15 użytecznych wyników.

W GitEv `page_rows` kończyło pracę po jednej stronie. Pomogła jawna
reguła zatrzymania po pustej porcji. Dla `tag_map` import poza funkcją
naruszał zakres. Po ponowieniu dekoder pomijał zamianę plusa na spację.
Wskazanie `parse_qs` z zachowaniem pustych pól rozwiązało przypadek.

<!-- docs:section hypotheses -->
## Hipoteza

Opis warunku zakończenia i znana sygnatura biblioteki mogą pomóc bardziej
niż sama kategoria błędu. Trzeba zmierzyć osobno wpływ każdego składnika.

<!-- docs:section limitations -->
## Ograniczenia

Wskazówki diagnostyczne dobraliśmy po poznaniu wyników. Zawierają część
rozwiązania. Dwie udane poprawki nie zmieniają wyniku 3/5 ani wcześniejszej
[serii](slm-benchmark.md). Nie mierzyliśmy samodzielności na nowych projektach.
Niepełna odpowiedź i niedostępna usługa nie dowodzą błędu algorytmu.

<!-- docs:section recommendations -->
## Jak sprawdzić kolejną zmianę

1. Przed generacją zapisz wersję, sygnatury zależności z AST i kryterium
   strukturalne. Przykładem jest jedno pobranie kolekcji na iterację.
2. Odrzuć urwaną odpowiedź i import poza zakresem. Porównaj diagnostykę
   kompilatora po kodzie błędu i miejscu w funkcji, obok testów zachowania.
3. Dopuść jedno ponowienie z ograniczoną wskazówką. Potem eskaluj.
   Zapisz pierwszą próbę oddzielnie. Powtórz integrację po połączeniu zmian.

To przykłady stosowania reguł SLM-HINT-005, SLM-REPLY-006, SLM-PATCH-007
i SLM-TEST-009 do SLM-JOIN-012 z [Policy DSL](../../.governance/slm.policy).
