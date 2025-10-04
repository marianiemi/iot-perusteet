# IoT perusteet

Tämä repositorio sisältää yksinkertaisen IoT-putken:
Laite mittaa lämpötilan ja kosteuden, backend vastaanottaa ja tallentaa ne, frontend näyttää mittaukset listana ja kuvaajana, ja WebSocket tuo reaaliaikapäivitykset.

- **[lesson1/](lesson1/)** – Laite MicroPython, DHT22, WiFi
- **[lesson2/](lesson2/)** – Backend REST + SQLite, WS oletuksena OFF
- **[lesson3/](lesson3/)** – Frontend dashboard, html, JS, Chart, WS OFF
- **[lesson4/](lesson4/)** – Reaaliaikaisuus WebSocket ja webhook-pohja.

## Mitä pipeline tekee?

1. **Laite** mittaa lämpötilan ja kosteuden ja **POST**aa ne palvelimeen.
2. **Backend** tallentaa rivit SQLite-tietokantaan ja tarjoaa **REST-API**n sekä palvelee staattisen frontin.
3. **Frontend** hakee mittaukset ja piirtää **kuvaajan**.
4. **WebSocket** mahdollistaa **live-päivitykset**, jolloin uudet mittaukset ilmestyvät sivulle ilman uudelleenlatausta.
