# wellmanifest/slm

Standard pracy z małym modelem językowym (SLM) przy zmianach kodu. Profil
`wellmanifest.slm/policy/v1` obejmuje jedną propozycję od wyboru fragmentu
do kontroli złożonej zmiany. Wersja 0.1.0 jest kandydatem do adopcji.

## Przykład

Przy zmianie parsera parametrów URL przekaż modelowi jedną funkcję, jej
sygnaturę, cel „zachowaj kolejność i wszystkie wartości klucza” oraz przykład
`a=1&a=2 → {"a":["1","2"]}`. Zachowaj osobny test dla `a=+&a=b%3Dc&blank=`.
Poprawna składnia i zgodność zakresu nie wykryją utraty pustej wartości.
Jeżeli ta próba zawiedzie, ponów tylko zadanie parsera z kategorią błędu
i granicą zachowania. Zachowaj ukryte testy poza kontekstem modelu.

## Reguły oceny

[Policy DSL](.governance/slm.policy) definiuje warunki odrzucenia. Kontroler
dostarcza jawne wartości logiczne z własnych pomiarów. Brak, nieznane pole,
zły typ, nierozwiązany symbol lub nieobsługiwana wersja blokują ocenę.
Każdy aktywny zakaz wyklucza przyjęcie. Nawet komplet dowodów pozwala
wyłącznie przedłożyć wynik do niezależnego przeglądu.

| Kod | Warunek wymagany do pozytywnej oceny |
| --- | --- |
| SLM-SCOPE-001 | Jeden cel i jeden domknięty zakres w ustalonej rewizji, z URI i URN. |
| SLM-DRIFT-002 | Kontroler ponownie porównał źródła, plan, testy, wzorce i wiadomości z zaufanym skrótem. |
| SLM-BUDGET-003 | Wejście wraz z szablonem, rezerwą na odpowiedź i marginesem mieści się w oknie modelu i limitach operatora. |
| SLM-DATA-004 | Osobna rozmowa zawiera tylko potrzebny kod i kontrakt. Dane są oddzielone od poleceń, bez sekretów i pełnych logów. |
| SLM-HINT-005 | Wskazówki pominięto albo pochodzą ze zgodnych, zweryfikowanych wzorców i nie ujawniają testów oceniających. |
| SLM-REPLY-006 | Odpowiedź jest kompletna i ma oczekiwany format. |
| SLM-PATCH-007 | Różnica dotyczy tylko zadanego zakresu, zachowuje interfejs i przechodzi kontrolę struktury. |
| SLM-ISOLATION-008 | Próby wykonano w odrębnych, ograniczonych środowiskach bez poświadczeń i uprawnień publikacji. |
| SLM-TEST-009 | Porównano te same testy zachowania przed i po zmianie. Niepewne pokrycie wymaga szerszej kontroli. |
| SLM-RETRY-010 | Próba mieści się w limicie. Po wyczerpaniu limitu kontroler zatrzymuje ponowienia i przekazuje sprawę do przeglądu. |
| SLM-LOG-011 | Zdarzenia i dowody są spójne, powiązane z próbą i pozbawione surowej treści. |
| SLM-JOIN-012 | Po złożeniu wszystkich zależnych zmian ponowiono wymagane testy integracyjne i E2E na dokładnej wersji wynikowej. |

## Kontrola i odpowiedzialność

```sh
python3 -B .governance/policy_dsl_check.py validate .governance/slm.policy
```

Polecenie sprawdza składnię i reprezentację reguł. Wynik zależy również od
jakości dowodów kontrolera. Powiązania wersji i skróty zawiera
[plik zależności](.governance/slm.lock.json). Standard korzysta z
[Policy DSL](https://github.com/wellmanifest/policy-dsl),
[Logs](https://github.com/wellmanifest/logs),
[Docs](https://github.com/wellmanifest/docs) i
[Report](https://github.com/wellmanifest/report).
Indeks dokumentacji pakietu ma ścieżkę `docs/README.md`.

HOME to `wellmanifest`, typ pakietu to `domain_pack`.
[LLM](https://github.com/wellmanifest/llm) określa integrację z hostem.
Dobór modelu, egzekwowanie izolacji, zgoda na zapis i publikacja należą
do niezależnych mechanizmów wykonawcy. Adopcja tego profilu pozostaje jawna.
