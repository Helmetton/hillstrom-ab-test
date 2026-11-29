from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen


CSV_PATH = Path(__file__).resolve().parent / "data" / "hillstrom.csv"
SHA256 = "0e5893329d8b93cefecc571777672028290ab69865718020c78c7284f291aece"
MIRROR = (
    "https://raw.githubusercontent.com/W-Tran/uplift-modelling/"
    "0b9b1787a33a0f67bd66dda6910b08fa67c1564d/data/hillstrom/"
    "Kevin_Hillstrom_MineThatData_E-MailAnalytics_DataMiningChallenge_2008.03.20.csv"
)


def main():
    if CSV_PATH.exists():
        if sha256(CSV_PATH.read_bytes()).hexdigest() != SHA256:
            raise SystemExit("Existing data/hillstrom.csv has an unexpected SHA-256. Move it before retrying.")
        print("Verified existing data/hillstrom.csv.")
        return

    try:
        with urlopen(MIRROR, timeout=30) as response:
            payload = response.read()
    except OSError as error:
        raise SystemExit(f"Could not download the Hillstrom CSV. {error}") from error

    # Restore the original CSV's line endings before comparing byte hashes.
    payload = payload.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
    if sha256(payload).hexdigest() != SHA256:
        raise SystemExit("Downloaded CSV did not match the original SHA-256.")

    CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=CSV_PATH.parent) as temporary:
        verified = Path(temporary) / CSV_PATH.name
        verified.write_bytes(payload)
        verified.replace(CSV_PATH)
    print("Downloaded and verified data/hillstrom.csv.")


if __name__ == "__main__":
    main()
