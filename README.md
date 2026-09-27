# Valvontakameran AI-analysaattori 📷🤖

Kevyt ja automaattinen Docker-pohjainen työkalu valvontakameroiden kuvien analysointiin. Ohjelma vertaa valvontakameran tuoretta kuvaa järjestelmälle annettuun referenssikuvaan (normaalitila) hyödyntäen Google Gemini Vision API -tekoälymallia.

## 🚀 Ominaisuudet

- **Referenssikuvavertailu:** Tekoäly vertaa tuoretta kuvaa pohjakuvaan (esim. ovi kiinni / piha tyhjä) ja tunnistaa poikkeamat (henkilöt, ajoneuvot, auki jääneet ovet, kaatuneet esineet).
- **JSON-raportointi:** Luodaan automaattisesti jokaiselle kuvaparille oma `.json`-statustiedosto helppoa jatkokäsittelyä ja hälytyksiä varten.
- **Dockerized:** Ei vaadi erillisiä Python-riippuvuuksien asennuksia isäntäkoneelle.
- **Kevyt isäntäkoneelle:** Suorituskykyvaatimus isäntäkoneelle (esim. Raspberry Pi) on minimaalinen, koska visuaalinen laskenta tapahtuu pilvessä. Ilmainen Gemini API -kiintiö kattaa helposti päivittäisen analyysitarpeen.

---

## 📁 Kuvatiedostojen nimeämiskäytäntö

Analysaattori lukee isäntäkoneen hakemistosta kuvaparit nimeämiskaavan perusteella:

- `nimi_ref.jpg` (tai `.png`) $\rightarrow$ **Referenssikuva** (normaalitila)
- `nimi.jpg` (tai `.png`) $\rightarrow$ **Nykyhetken valvontakuva**
- `nimi_status.json` $\rightarrow$ **Analysaattorin luoma tulos**

### Esimerkki hakemistorakenteesta:
```text
/home/xxx/yyy/
├── etupiha_ref.jpg
├── etupiha.jpg
├── etupiha_status.json      <-- Luodaan automaattisesti
├── autotalli_ref.jpg
├── autotalli.jpg
└── autotalli_status.json   <-- Luodaan automaattisesti
