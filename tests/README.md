Testy uruchom z katalogu projektu:

```bash
uv run pytest -v
```

Możesz też uruchomić jeden plik:

```bash
uv run pytest tests/test_local_storage.py -v
```

- `test_local_storage.py`: poprawna zawartość plików, osobne drużyny i składy,
  aktualizacja danych, bezpieczne nazwy i błędy zapisu.
- `test_competition_service.py`: pobieranie drużyn i tabel, parametry żądań,
  brak klucza API i kontynuowanie po błędzie jednej ligi.
- `test_competition_router.py`: walidacja danych, przekazanie ich do serwisu
  i limit jednego żądania na pięć minut dla każdego IP i endpointu.

Testy używają katalogów tymczasowych i symulowanych odpowiedzi API.
Próba prawdziwego połączenia z API powoduje niepowodzenie testu.
Nie potrzebujesz klucza w `.env`, działającego Uvicorna ani czekania pięciu minut.
