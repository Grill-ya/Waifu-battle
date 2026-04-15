import re


def email_valida(email: str) -> bool:
    pattern = r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email.strip()))


def analizza_password(password: str) -> dict:
    requisiti = []
    if len(password) < 8:
        requisiti.append("almeno 8 caratteri")
    if not re.search(r"\d", password):
        requisiti.append("almeno un numero (0-9)")
    if not re.search(r"[!@#$%^&*()_+\-=\[\]{};':\"\\|,.<>\/?`~]", password):
        requisiti.append("almeno un simbolo (!@#$...)")

    punteggio = 0
    if len(password) >= 8:  punteggio += 1
    if len(password) >= 12: punteggio += 1
    if re.search(r"\d", password): punteggio += 1
    if re.search(r"[!@#$%^&*()_+\-=\[\]{};':\"\\|,.<>\/?`~]", password): punteggio += 1

    livelli = [
        (0, "Molto debole", "#ff4b4b"),
        (1, "Debole",       "#ff4b4b"),
        (2, "Media",        "#ffa500"),
        (3, "Forte",        "#2ecc71"),
        (4, "Molto forte",  "#00b894"),
    ]
    etichetta, colore = livelli[punteggio][1], livelli[punteggio][2]
    return {
        "punteggio": punteggio, "etichetta": etichetta,
        "colore": colore, "requisiti_mancanti": requisiti,
        "valida": len(requisiti) == 0,
    }
