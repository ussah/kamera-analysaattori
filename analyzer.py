import os
import sys
import glob
import json
from google import genai
from google.genai import types

# Lue parametrit ympäristömuuttujista (tai käytä oletusarvoja)
IMAGE_DIR = os.environ.get("IMAGE_DIR", "/app/images")
API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL_NAME = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")

if not API_KEY:
    print("VIRHE: GEMINI_API_KEY -ympäristömuuttujaa ei ole asetettu!")
    sys.exit(1)

client = genai.Client(api_key=API_KEY)

def analyze_pair(ref_path, current_path, output_json_path):
    print(f"--- Analysoidaan pari: {os.path.basename(current_path)} ---")
    
    with open(ref_path, "rb") as f:
        ref_bytes = f.read()
    with open(current_path, "rb") as f:
        current_bytes = f.read()

    prompt = """
    Saat kaksi kuvaa valvontakamerasta ulkotiloissa:
    1. REFERENSSIKUVA (normaalitilanne, kun kaikki on kunnossa).
    2. NYKYHETKEN KUVA (tuorein kuva).

    Vertaa NYKYHETKEN KUAVAA REFERENSSIKUVAAN.
    Etsi oleellisia poikkeamia, kuten - mutta ei rajoittuen:
    - Ylimääräiset henkilöt, ajoneuvot tai eläimet alueella
    - Auki olevat ovet, portit tai ikkunat
    - Kaatuneet esineet, poikkeavat esteet tai muut turvallisuusriskit

    Huomioi: Pienet valaistus- ja varjomuutokset tai säävaihtelut eivät ole hälytyksen aiheita. Olemme suomessa jossa myös lumisade on normaalia. 

    Palauta tulos JSON-muodossa kentillä:
    - "status": "OK" tai "ALERT"
    - "havainnot": Lyhyt otsikko havainnosta
    - "selitys": Tarkempi kuvaus miksi tila on OK tai ALERT
    """

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=[
                types.Part.from_bytes(data=ref_bytes, mime_type="image/jpeg"),
                types.Part.from_bytes(data=current_bytes, mime_type="image/jpeg"),
                prompt
            ],
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            )
        )
        
        # Porsitaan vastaus ja lisätään metadataa
        result_data = json.loads(response.text)
        result_data["ref_image"] = os.path.basename(ref_path)
        result_data["current_image"] = os.path.basename(current_path)

        # Tallennetaan JSON samaan hakemistoon
        with open(output_json_path, "w", encoding="utf-8") as f:
            json.dump(result_data, f, ensure_ascii=False, indent=2)
            
        print(f"-> Status tallennettu: {output_json_path}")

    except Exception as e:
        print(f"VIRHE kuvan {current_path} analyysissä: {e}")

def main():
    if not os.path.exists(IMAGE_DIR):
        print(f"VIRHE: Hakemistoa {IMAGE_DIR} ei ole olemassa.")
        sys.exit(1)

    # Etsitään kaikki *_ref.jpg ja *_ref.png -tiedostot
    ref_files = glob.glob(os.path.join(IMAGE_DIR, "*_ref.jpg")) + glob.glob(os.path.join(IMAGE_DIR, "*_ref.png"))
    
    if not ref_files:
        print(f"Ei löytynyt pohjakuvia (*_ref.jpg / *_ref.png) hakemistosta: {IMAGE_DIR}")
        return

    print(f"Löytyi {len(ref_files)} pohjakuvaa. Aloitetaan käsittely...")

    for ref_path in ref_files:
        # Tunnetut päätteet ja parin etsintä
        if ref_path.endswith("_ref.jpg"):
            base_prefix = ref_path[:-8]
            ext = ".jpg"
        elif ref_path.endswith("_ref.png"):
            base_prefix = ref_path[:-8]
            ext = ".png"
        else:
            continue

        current_path = f"{base_prefix}{ext}"
        output_json_path = f"{base_prefix}_status.json"

        if os.path.exists(current_path):
            analyze_pair(ref_path, current_path, output_json_path)
        else:
            print(f"VAROITUS: Pohjakuvalle {os.path.basename(ref_path)} ei löytynyt paria {os.path.basename(current_path)}")

if __name__ == "__main__":
    main()

