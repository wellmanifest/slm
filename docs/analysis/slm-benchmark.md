---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "slm-benchmark",
  "kind": "analysis",
  "version": 1,
  "title": "Co można wywnioskować z pilota SLM",
  "status": "draft",
  "owner": "wellmanifest/slm",
  "scope": "repository",
  "created": "2026-12-16",
  "updated": "2026-12-16",
  "review_after": "2027-01-16",
  "source_revision": "f8fb4b0f6e1d374f4683ab9cbbb403e0e018fcb8",
  "affected_repositories": [
    "wellmanifest/slm"
  ],
  "evidence": [
    "https://github.com/wellmanifest/slm/blob/f8fb4b0f6e1d374f4683ab9cbbb403e0e018fcb8/.governance/slm.policy",
    "https://github.com/semcod/gitev/blob/f15a510c10038740b3811468c7a1701ecba50399/semcod/gitev/docs/slm-hints.report.json"
  ]
}
---

# Co można wywnioskować z pilota SLM

<!-- docs:section question -->
## Pytanie

Czy dołączenie krótkiej wskazówki do przykładów pomagających małemu modelowi
naprawić jedną funkcję uzasadnia taką opcję w profilu SLM?

<!-- docs:section scope -->
## Zakres

Analiza dotyczy przesłanek dla reguł `SLM-HINT-005` i `SLM-TEST-009`
w [profilu](../../.governance/slm.policy). Obejmuje 40 zapisanych odpowiedzi
dla dziesięciu różnych funkcji Pythona. Zbiór obejmuje osiem grup po pięć
prób. Kilka grup powtarza te same problemy. Nie oceniamy innych modeli,
bezpieczeństwa produkcji ani wdrożenia w całej flocie.

<!-- docs:section method -->
## Metoda

Pierwsze pięć funkcji służyło do strojenia wskazówek. Następnie zamrożono
reguły i zastosowano je do pięciu nowych funkcji (`holdout`). Wariant
`examples` zawiera przykłady, `auto` dodaje automatyczne wskazówki, a
`manual` zawiera wskazówki ręczne. Wszystkie grupy wykorzystują
`qwen3.5:4b` Q4_K_M przez lokalny OQLLM z temperaturą 0, ziarnem 42,
kontekstem 4096 i limitem 320 tokenów odpowiedzi. Dla każdej funkcji
wynik pozytywny wymagał kompletnej odpowiedzi, kontroli zakresu i przejścia
oddzielnych testów zachowania w Willbench.

Przeliczenie grupuje istniejące rekordy po `phase` i `arm`. Liczymy tylko
`result = passed`, sumujemy `input` oraz `ms`. Do mianownika wchodzą także
odrzucenia strukturalne, błędy i odpowiedzi przerwane limitem. Czas obejmuje
generację. Przygotowanie planu i wykonanie testów są poza pomiarem.

<!-- docs:section evidence -->
## Dowody

[Źródło danych GitEv](https://github.com/semcod/gitev/blob/f15a510c10038740b3811468c7a1701ecba50399/semcod/gitev/docs/slm-hints.report.json)
i [opis doświadczenia](https://github.com/semcod/gitev/blob/f15a510c10038740b3811468c7a1701ecba50399/semcod/gitev/docs/slm-slices.md)
są przypięte do rewizji `f15a510c10038740b3811468c7a1701ecba50399`.
[Manifest Report](slm-benchmark.report.json) zawiera SHA-256 źródła i dokumentu.
[Weryfikator](../../operations/verify.py) odtwarza tabelę z pliku lokalnego
bez wysyłania danych i bez ponownego uruchamiania modelu.

<!-- docs:section facts -->
## Obserwacje

| Faza | Wariant | Zaliczono | Tokeny wejścia | Czas łączny w ms |
| --- | --- | ---: | ---: | ---: |
| compare | examples | 1/5 | 800 | 7409 |
| compare | auto | 2/5 | 868 | 7766 |
| compare | manual | 4/5 | 1063 | 5710 |
| second | auto | 2/5 | 978 | 10955 |
| third | auto | 3/5 | 978 | 8616 |
| fourth | auto | 3/5 | 972 | 8703 |
| holdout | examples | 1/5 | 736 | 9793 |
| holdout | auto | 4/5 | 885 | 3897 |

Na pięciu nowych funkcjach wskazówki zwiększyły wejście o 149 tokenów
łącznie. Przybyły trzy poprawne rozwiązania. CSV, histogram Unicode,
kodowanie segmentu URL i JSON przeszły ocenę. Parser parametrów URL
nadal tracił dane przy powtarzanych kluczach i pustych wartościach.
W wariancie bazowym odpowiedź CSV została ucięta po 5693 ms. Sama ta próba
stanowi ponad połowę czasu generacji tej grupy. W pierwszej serii ostateczne
wskazówki automatyczne nadal nie rozwiązały zadania z identyfikatorem
i porcjowaniem iteratora.

<!-- docs:section hypotheses -->
## Hipotezy do sprawdzenia

1. Trafne podpowiedzi o operacji i warunkach brzegowych mogą ograniczyć liczbę
   błędów wyboru algorytmu. Porównaj je z tak samo długim opisem neutralnym.
2. Krótsza rozmowa z jednym celem może ograniczyć zmiany poza zakresem.
   Porównaj ten sam zestaw napraw w trybie pełnego pliku i wycinka.
3. Dobór testów według pokrycia może skrócić czas do wykrycia błędu.
   Mierz też regresje wykryte dopiero przez pełny zestaw.

<!-- docs:section limitations -->
## Ograniczenia

Wzorce syntetyczne były celowo podobne do zadań. Mała próba, jedno wykonanie
na kombinację i zmiany w sposobie przygotowania prefiksu utrudniają
przypisanie efektu pojedynczej technice. Porównanie czasów jest wrażliwe
na przerwanie jednej odpowiedzi. Nie ma podstaw do obietnicy stałej
skuteczności 80% ani przyspieszenia. Pilot nie porównywał wielu hostów,
całych repozytoriów ani refaktoryzacji wieloplikowych.

<!-- docs:section recommendations -->
## Zalecenia

Włącz wskazówki jako opcję. Za główną miarę przyjmij odsetek zmian
zaakceptowanych po pełnej weryfikacji. Dobierz pary tych samych rzeczywistych
ticketów, odseparuj projekty treningowe od oceny, losuj kolejność wariantów
i powtórz każdy pomiar. Rejestruj zużycie tokenów, odrzucenia, liczbę prób,
czas do pierwszego błędu i pełnej decyzji. Rozdziel modele, wersje, urządzenia,
zimne starty i rozgrzane przebiegi. Odróżniaj przypadek nieuruchomiony od
porażki. Dopiero wtedy oceniaj opłacalność dla danego środowiska.
