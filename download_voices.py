"""Download Piper voice weights and configs from the public voice repository."""
import argparse
import shutil
import urllib.request

from assistant.config import BASE, VOICE_FILES

PATHS = {
    "fr": "fr/fr_FR/siwis/medium",
    "en": "en/en_US/lessac/medium",
    "tn": "ar/ar_JO/kareem/medium",
}


def main():
    parser = argparse.ArgumentParser(description="Télécharger les voix Piper")
    parser.add_argument("languages", nargs="*", metavar="LANG", help="fr, en ou tn")
    args = parser.parse_args()
    if any(language not in PATHS for language in args.languages):
        parser.error("Les langues valides sont fr, en et tn.")
    directory = BASE / "models"
    directory.mkdir(exist_ok=True)
    for language in args.languages or ["fr", "en", "tn"]:
        stem = VOICE_FILES[language]
        for suffix in [".onnx", ".onnx.json"]:
            name = stem + suffix
            target = directory / name
            if target.exists():
                print(f"Déjà présent : {name}")
                continue
            url = f"https://huggingface.co/rhasspy/piper-voices/resolve/main/{PATHS[language]}/{name}"
            temporary = target.with_suffix(target.suffix + ".part")
            try:
                print(f"Téléchargement : {name}")
                with urllib.request.urlopen(url, timeout=120) as response, temporary.open("wb") as output:
                    shutil.copyfileobj(response, output)
                temporary.replace(target)
            finally:
                temporary.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
