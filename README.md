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
```

---

## 🐳 Valmiin ohjelman ajaminen Dockerilla

Ohjelma käynnistetään Docker-konttina. Kontti käsittelee kuvahakemistosta löytyvät kuvaparit kerran, tallentaa JSON-tulokset samaan hakemistoon ja poistuu.

### 1. Tarvikkeet

- Docker
- Google Gemini API -avain
- Referenssi- ja nykykuvat sisältävä hakemisto

### 2. Valmistele hakemistot ja kuvat

Tässä esimerkissä kuvat ja prompt-tiedosto ovat palvelimella hakemistossa `/home/user/AI-valvonta`:

```bash
mkdir -p /home/user/AI-valvonta/images
```

Laita `images`-hakemistoon samannimiset referenssi- ja nykykuvat. Esimerkiksi:

```text
/home/user/AI-valvonta/
├── images/
│   ├── etupiha_ref.jpg
│   ├── etupiha.jpg
│   ├── autotalli_ref.jpg
│   └── autotalli.jpg
└── prompt.txt
```

Kuva muodostaa parin, jos sen nimi on `nimi_ref.jpg` ja nykykuvan nimi `nimi.jpg`. PNG-kuvat toimivat vastaavasti päätteellä `.png`. Tulokset tallennetaan automaattisesti kuvien viereen, esimerkiksi `etupiha_status.json`.

### 3. Rakenna Docker-kuva

Suorita komento projektin juurihakemistossa:

```bash
docker build -t kamera-analyysi .
```

Rakenna kuva uudelleen, kun ohjelman lähdekoodia on päivitetty.

### 4. Käynnistä kontti

```bash
docker run --rm \
  -e GEMINI_API_KEY="OMA_GEMINI_API_AVAIN" \
  -v /home/user/AI-valvonta/images:/app/images \
  -v /home/user/AI-valvonta/prompt.txt:/app/prompt.txt \
  kamera-analyysi
```

Vaihda `OMA_GEMINI_API_AVAIN` omaan Gemini API -avaimeesi. `-v`-valinnat liittävät palvelimen kuvat ja prompt-tiedoston kontin sisään. `--rm` poistaa kontin automaattisesti, kun ajo päättyy; kuvat ja tulokset säilyvät palvelimen `images`-hakemistossa.

> **Huom:** Tämän projektin nykyinen `analyzer.py` sisältää analyysipromptin koodissa eikä lue `/app/prompt.txt`-tiedostoa. Prompt-tiedoston liittäminen yllä olevalla komennolla ei siis muuta nykyisen version analyysiohjeita. Tiedostoliitännän voi jättää pois, jos käytössä on tämän projektin nykyinen versio.

### 5. Tarkista tulokset ja lokit

Analyysin viestit tulostuvat terminaaliin. Tulos tallentuu kullekin kuvaparille palvelimen `images`-hakemistoon:

```text
/home/user/AI-valvonta/images/
├── etupiha_ref.jpg
├── etupiha.jpg
├── etupiha_status.json
└── ...
```

Status löytyy JSON-tiedoston `status`-kentästä (`OK` tai `ALERT`). Ohjelma suorittaa analyysin vain kerran käynnistystä kohden. Toistuvaa analyysiä varten aja sama `docker run` -komento ajastimella, esimerkiksi cronilla.
