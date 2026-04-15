import streamlit as st
from supabase import create_client, Client
from datetime import datetime, timedelta
from utils.auth import ADMIN_EMAIL
from PIL import Image
import io

# ── SUPABASE ─────────────────────────────────────────────────────────────────
url           = st.secrets["connections"]["supabase"]["SUPABASE_URL"]
key           = st.secrets["connections"]["supabase"]["SUPABASE_KEY"]
service_key   = st.secrets["connections"]["supabase"]["SUPABASE_SERVICE_KEY"]
supabase:       Client = create_client(url, key)
supabase_admin: Client = create_client(url, service_key)

# ── IMAGE CONSTANTS ───────────────────────────────────────────────────────────
IMG_MAX = 900   # max width or height in pixels


def _normalizza_immagine(img_bytes: bytes, estensione: str) -> tuple[bytes, str]:
    """Resize image to fit within IMG_MAX x IMG_MAX keeping aspect ratio.
    Preserves transparency for PNG/WEBP, converts others to JPEG."""
    img = Image.open(io.BytesIO(img_bytes))

    has_alpha = img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info)

    # Resize keeping aspect ratio
    img.thumbnail((IMG_MAX, IMG_MAX), Image.LANCZOS)

    buf = io.BytesIO()
    if has_alpha or estensione in ("png", "webp"):
        img = img.convert("RGBA")
        img.save(buf, format="WEBP", quality=88, method=6)
        return buf.getvalue(), "webp"
    else:
        img = img.convert("RGB")
        img.save(buf, format="WEBP", quality=88, method=6)
        return buf.getvalue(), "webp"


def is_admin(email: str) -> bool:
    return email == ADMIN_EMAIL


# ══════════════════════════════════════════════════════════════════════════════
#  WAIFU MANAGEMENT
# ══════════════════════════════════════════════════════════════════════════════

def crea_waifu(nome: str, serie: str, altezza: str, peso: str, misure: str, 
               doppiatrice: str, personalita: str, curiosita: str, birthday: str,
               immagine_bytes: bytes, estensione: str) -> tuple[bool, str]:
    """Create a new waifu with image upload to Supabase Storage"""
    try:
        # Normalize image to standard size before upload
        img_bytes_norm, ext_norm = _normalizza_immagine(immagine_bytes, estensione)
        path = f"waifus/{nome.lower().replace(' ', '_')}.{ext_norm}"
        supabase_admin.storage.from_("waifus").upload(
            path, img_bytes_norm, {"content-type": f"image/{ext_norm}", "upsert": "true"}
        )
        url_immagine = supabase_admin.storage.from_("waifus").get_public_url(path)
        
        # Insert waifu data
        dati = {
            "nome": nome,
            "serie": serie,
            "altezza": altezza,
            "peso": peso,
            "misure": misure,
            "doppiatrice": doppiatrice,
            "personalita": personalita,
            "curiosita": curiosita,
            "birthday": birthday,
            "immagine_url": url_immagine,
        }
        supabase_admin.table("waifus").insert(dati).execute()
        return True, "Waifu creata con successo!"
    except Exception as e:
        return False, f"Errore: {str(e)}"


def aggiorna_waifu(waifu_id: int, dati: dict, immagine_bytes: bytes | None, estensione: str | None, nome_attuale: str) -> tuple[bool, str]:
    """Update waifu data and optionally replace the image"""
    try:
        if immagine_bytes and estensione:
            img_bytes_norm, ext_norm = _normalizza_immagine(immagine_bytes, estensione)
            path = f"waifus/{nome_attuale.lower().replace(' ', '_')}.{ext_norm}"
            supabase_admin.storage.from_("waifus").upload(
                path, img_bytes_norm, {"content-type": f"image/{ext_norm}", "upsert": "true"}
            )
            dati["immagine_url"] = supabase_admin.storage.from_("waifus").get_public_url(path)
        supabase_admin.table("waifus").update(dati).eq("id", waifu_id).execute()
        return True, "Waifu aggiornata con successo!"
    except Exception as e:
        return False, f"Errore: {str(e)}"


def elimina_waifu(waifu_id: int, immagine_url: str) -> tuple[bool, str]:
    """Delete a waifu and its image from storage"""
    try:
        # Extract storage path from URL and delete image
        if immagine_url:
            path = immagine_url.split("/object/public/waifus/")[-1].split("?")[0]
            supabase_admin.storage.from_("waifus").remove([path])
        supabase_admin.table("waifus").delete().eq("id", waifu_id).execute()
        return True, "Waifu eliminata con successo!"
    except Exception as e:
        return False, f"Errore: {str(e)}"


def carica_tutte_waifus() -> list:
    """Load all waifus from database"""
    try:
        res = supabase_admin.table("waifus").select("*").execute()
        return res.data
    except Exception:
        return []


def carica_waifu_by_id(waifu_id: int) -> dict | None:
    """Load a single waifu by ID"""
    try:
        res = supabase_admin.table("waifus").select("*").eq("id", waifu_id).execute()
        return res.data[0] if res.data else None
    except Exception:
        return None


# ══════════════════════════════════════════════════════════════════════════════
#  TOURNAMENT MANAGEMENT
# ══════════════════════════════════════════════════════════════════════════════

def elimina_torneo(torneo_id: int) -> tuple[bool, str]:
    """Delete a tournament and all its battles and votes."""
    try:
        # Votes are cascade-deleted via battles FK
        supabase_admin.table("battles").delete().eq("torneo_id", torneo_id).execute()
        supabase_admin.table("tournaments").delete().eq("id", torneo_id).execute()
        return True, "Torneo eliminato."
    except Exception as e:
        return False, f"Errore: {str(e)}"


def crea_torneo(nome: str, waifu_ids: list[int]) -> tuple[bool, str]:
    """Create a new tournament with selected waifus"""
    try:
        dati = {
            "nome": nome,
            "waifu_ids": waifu_ids,
            "stato": "setup",  # setup, active, completed
            "round_corrente": 0,
        }
        res = supabase_admin.table("tournaments").insert(dati).execute()
        return True, f"Torneo creato! ID: {res.data[0]['id']}"
    except Exception as e:
        return False, f"Errore: {str(e)}"


def carica_torneo_attivo() -> dict | None:
    """Load the currently active tournament"""
    try:
        res = supabase_admin.table("tournaments").select("*").eq("stato", "active").execute()
        return res.data[0] if res.data else None
    except Exception:
        return None


def carica_tutti_tornei() -> list:
    """Load all tournaments"""
    try:
        res = supabase_admin.table("tournaments").select("*").order("created_at", desc=True).execute()
        return res.data
    except Exception:
        return []


def carica_battaglie_torneo(torneo_id: int) -> list:
    """Load all battles for a tournament ordered by round"""
    try:
        res = supabase_admin.table("battles").select("*").eq("torneo_id", torneo_id).order("round").execute()
        return res.data
    except Exception:
        return []


def carica_torneo_by_id(torneo_id: int) -> dict | None:
    """Load a tournament by ID"""
    try:
        res = supabase_admin.table("tournaments").select("*").eq("id", torneo_id).execute()
        return res.data[0] if res.data else None
    except Exception:
        return None


def _make_pairs(ids: list) -> tuple[list[tuple], int | None]:
    """
    Pair up ids. If odd, the last one is a 'bye' (waits for next round).
    Returns (pairs, bye_id or None).
    """
    pairs  = [(ids[i], ids[i+1]) for i in range(0, len(ids)-1, 2)]
    bye_id = ids[-1] if len(ids) % 2 == 1 else None
    return pairs, bye_id


def _insert_round_matches(torneo_id: int, round_num: int, pairs: list[tuple]) -> None:
    """Insert all matches for a round: first active, rest pending."""
    ora_inizio = datetime.utcnow()
    ora_fine   = ora_inizio + timedelta(hours=24)
    for i, (wa, wb) in enumerate(pairs):
        supabase_admin.table("battles").insert({
            "torneo_id":  torneo_id,
            "round":      round_num,
            "waifu1_id":  wa,
            "waifu2_id":  wb,
            "stato":      "active" if i == 0 else "pending",
            "ora_inizio": ora_inizio.isoformat(),
            "ora_fine":   ora_fine.isoformat(),
        }).execute()


from utils.tournament_engine import create_round, resolve_round, is_tournament_over


def avvia_torneo(torneo_id: int) -> tuple[bool, str]:
    """Start tournament: insert all round-1 matches using engine."""
    try:
        torneo = carica_torneo_by_id(torneo_id)
        if not torneo:
            return False, "Torneo non trovato"

        ids = list(torneo["waifu_ids"])
        if len(ids) < 2:
            return False, "Servono almeno 2 waifus"

        result = create_round(ids)
        pairs, bye_id = result["matches"], result["bye"]

        _insert_round_matches(torneo_id, 1, pairs)

        supabase_admin.table("tournaments").update({
            "stato":          "active",
            "round_corrente": 1,
            "bye_corrente":   bye_id,
        }).eq("id", torneo_id).execute()

        msg = f"Torneo avviato! {len(pairs)} scontri nel round 1."
        if bye_id:
            w = carica_waifu_by_id(bye_id)
            msg += f" Bye: {w['nome'] if w else bye_id}"
        return True, msg
    except Exception as e:
        return False, f"Errore: {str(e)}"


def _insert_round_matches(torneo_id: int, round_num: int, pairs: list[tuple]) -> None:
    """Insert all matches for a round: first active, rest pending."""
    ora_inizio = datetime.utcnow()
    ora_fine   = ora_inizio + timedelta(hours=24)
    for i, (wa, wb) in enumerate(pairs):
        supabase_admin.table("battles").insert({
            "torneo_id":  torneo_id,
            "round":      round_num,
            "waifu1_id":  wa,
            "waifu2_id":  wb,
            "stato":      "active" if i == 0 else "pending",
            "ora_inizio": ora_inizio.isoformat(),
            "ora_fine":   ora_fine.isoformat(),
        }).execute()


def chiudi_battaglia_e_avvia_prossima(battaglia_id: int) -> tuple[bool, str]:
    """Close battle by votes, activate next pending or advance round."""
    try:
        b    = supabase_admin.table("battles").select("*").eq("id", battaglia_id).execute().data[0]
        voti = carica_voti_battaglia(battaglia_id)
        v1   = voti.get(b["waifu1_id"], 0)
        v2   = voti.get(b["waifu2_id"], 0)
        vincitore_id = b["waifu1_id"] if v1 >= v2 else b["waifu2_id"]

        supabase_admin.table("battles").update({
            "stato": "completed", "vincitore_id": vincitore_id,
        }).eq("id", battaglia_id).execute()

        torneo = carica_torneo_by_id(b["torneo_id"])
        if not torneo:
            return False, "Torneo non trovato"

        # Activate next pending in same round
        pending = supabase_admin.table("battles").select("*") \
            .eq("torneo_id", torneo["id"]) \
            .eq("round", b["round"]) \
            .eq("stato", "pending") \
            .order("id").limit(1).execute().data
        if pending:
            ora_inizio = datetime.utcnow()
            ora_fine   = ora_inizio + timedelta(hours=24)
            supabase_admin.table("battles").update({
                "stato":      "active",
                "ora_inizio": ora_inizio.isoformat(),
                "ora_fine":   ora_fine.isoformat(),
            }).eq("id", pending[0]["id"]).execute()
            return True, "Prossimo scontro avviato!"

        # Round complete — advance using engine
        return _avanza_round(torneo, b["round"])
    except Exception as e:
        return False, f"Errore: {str(e)}"


def _avanza_round(torneo: dict, round_completato: int) -> tuple[bool, str]:
    """Build next round using tournament engine."""
    tutte = carica_battaglie_torneo(torneo["id"])

    # Collect winners of completed round in match order
    completed = sorted(
        [b for b in tutte if b["round"] == round_completato and b.get("vincitore_id")],
        key=lambda x: x["id"]
    )
    match_results = [{"p1": b["waifu1_id"], "p2": b["waifu2_id"], "winner": b["vincitore_id"]}
                     for b in completed]

    # bye from this round (stored in tournament)
    bye_corrente = torneo.get("bye_corrente")

    # Use engine to get next pool
    next_pool = resolve_round(match_results, bye_corrente)

    if is_tournament_over(next_pool):
        supabase_admin.table("tournaments").update({
            "stato": "completed", "round_corrente": round_completato, "bye_corrente": None,
        }).eq("id", torneo["id"]).execute()
        w = carica_waifu_by_id(next_pool[0]) if next_pool else None
        return True, f"Torneo completato! Vincitrice: {w['nome'] if w else '?'}"

    next_round  = round_completato + 1
    result      = create_round(next_pool)
    pairs       = result["matches"]
    new_bye     = result["bye"]

    _insert_round_matches(torneo["id"], next_round, pairs)
    supabase_admin.table("tournaments").update({
        "round_corrente": next_round,
        "bye_corrente":   new_bye,
    }).eq("id", torneo["id"]).execute()

    msg = f"Round {next_round} avviato con {len(pairs)} scontri."
    if new_bye:
        w = carica_waifu_by_id(new_bye)
        msg += f" In attesa: {w['nome'] if w else new_bye}"
    return True, msg


def avanza_torneo_se_necessario() -> str:
    """Called on every page load to keep tournament moving."""
    # 1. Close expired active battle
    battaglia = carica_battaglia_attiva()
    if battaglia:
        ora_fine = datetime.fromisoformat(battaglia["ora_fine"].replace("Z", "+00:00")).replace(tzinfo=None)
        if (datetime.utcnow() - ora_fine).total_seconds() > 0:
            ok, msg = chiudi_battaglia_e_avvia_prossima(battaglia["id"])
            return f"timer scaduto: {msg}"
        return "battaglia attiva in corso"

    # 2. Activate next pending
    torneo = carica_torneo_attivo()
    if not torneo:
        return "nessun torneo attivo"

    tutte = carica_battaglie_torneo(torneo["id"])
    if not tutte:
        return "nessuna battaglia trovata"

    pending = sorted([b for b in tutte if b["stato"] == "pending"], key=lambda x: x["id"])
    if pending:
        ora_inizio = datetime.utcnow()
        ora_fine   = ora_inizio + timedelta(hours=24)
        supabase_admin.table("battles").update({
            "stato":      "active",
            "ora_inizio": ora_inizio.isoformat(),
            "ora_fine":   ora_fine.isoformat(),
        }).eq("id", pending[0]["id"]).execute()
        return f"attivata battaglia pending id={pending[0]['id']}"

    # 3. Advance round if complete
    completed = [b for b in tutte if b["stato"] == "completed"]
    if not completed:
        return "nessuna battaglia completata"

    round_corrente = max(b["round"] for b in completed)
    if any(b["stato"] in ("active", "pending") for b in tutte if b["round"] == round_corrente):
        return "round in corso"
    if any(b["round"] == round_corrente + 1 for b in tutte):
        return f"round {round_corrente+1} gia inserito"

    ok, msg = _avanza_round(torneo, round_corrente)
    return msg


def carica_battaglia_attiva() -> dict | None:
    """Load the currently active battle"""
    try:
        res = supabase_admin.table("battles").select("*").eq("stato", "active").execute()
        return res.data[0] if res.data else None
    except Exception:
        return None


def vota_battaglia(battaglia_id: int, user_email: str, waifu_id: int) -> tuple[bool, str]:
    """Vote for a waifu in a battle (upsert to allow vote changes)"""
    try:
        dati = {
            "battaglia_id": battaglia_id,
            "user_email": user_email,
            "waifu_id": waifu_id,
        }
        supabase_admin.table("votes").upsert(dati, on_conflict="battaglia_id,user_email").execute()
        return True, "Voto registrato!"
    except Exception as e:
        return False, f"Errore: {str(e)}"


def carica_voti_battaglia(battaglia_id: int) -> dict:
    """Load vote counts for a battle"""
    try:
        res = supabase_admin.table("votes").select("waifu_id").eq("battaglia_id", battaglia_id).execute()
        voti = res.data
        
        conteggio = {}
        for voto in voti:
            wid = voto["waifu_id"]
            conteggio[wid] = conteggio.get(wid, 0) + 1
        
        return conteggio
    except Exception:
        return {}


def carica_voto_utente(battaglia_id: int, user_email: str) -> int | None:
    """Load user's current vote for a battle"""
    try:
        res = supabase_admin.table("votes").select("waifu_id").eq("battaglia_id", battaglia_id).eq("user_email", user_email).execute()
        return res.data[0]["waifu_id"] if res.data else None
    except Exception:
        return None


def chiudi_battaglia_e_avvia_prossima(battaglia_id: int) -> tuple[bool, str]:
    """Close current battle, set winner, and start next battle in bracket."""
    import math

    try:
        battaglia = supabase_admin.table("battles").select("*").eq("id", battaglia_id).execute().data[0]

        # Determine winner by votes
        voti         = carica_voti_battaglia(battaglia_id)
        w1_votes     = voti.get(battaglia["waifu1_id"], 0)
        w2_votes     = voti.get(battaglia["waifu2_id"], 0)
        vincitore_id = battaglia["waifu1_id"] if w1_votes >= w2_votes else battaglia["waifu2_id"]

        # Close this battle
        supabase_admin.table("battles").update({
            "stato": "completed",
            "vincitore_id": vincitore_id,
        }).eq("id", battaglia_id).execute()

        # Activate next pending battle in same round if exists
        torneo = carica_torneo_by_id(battaglia["torneo_id"])
        if not torneo:
            return False, "Torneo non trovato"

        pending = supabase_admin.table("battles").select("*") \
            .eq("torneo_id", torneo["id"]) \
            .eq("round", battaglia["round"]) \
            .eq("stato", "pending") \
            .order("id") \
            .limit(1) \
            .execute().data

        if pending:
            ora_inizio = datetime.utcnow()
            ora_fine   = ora_inizio + timedelta(hours=24)
            supabase_admin.table("battles").update({
                "stato": "active",
                "ora_inizio": ora_inizio.isoformat(),
                "ora_fine": ora_fine.isoformat(),
            }).eq("id", pending[0]["id"]).execute()
            return True, "Battaglia chiusa! Prossimo scontro avviato."

        # No pending in same round — avanza_torneo_se_necessario will handle next round
        return True, "Battaglia chiusa!"
    except Exception as e:
        return False, f"Errore: {str(e)}"
