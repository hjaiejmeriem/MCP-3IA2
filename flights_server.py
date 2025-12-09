from mcp.server.fastmcp import FastMCP
import os
import json

# Déclaration de l'application MCP
app = FastMCP(name="FlightInfo")

FLIGHTS_PATH = os.path.join(os.path.dirname(__file__), "flights.json")

def _load_flights():
    """Charge la liste des vols depuis le fichier flights.json."""
    with open(FLIGHTS_PATH, "r", encoding="utf-8") as f:
        return json.load(f).get("flights", [])

# -----------------------------
# RESOURCE : flights://today
# -----------------------------
@app.resource("flights://today")
def flights_resource():
    """Expose le contenu de flights.json via l’URL MCP flights://today."""
    with open(FLIGHTS_PATH, "r", encoding="utf-8") as f:
        return f.read()

# -----------------------------
# TOOL 1 : find_flight
# -----------------------------
@app.tool()
def find_flight(flight_number: str) -> str:
    """Trouve un vol par son numéro (ex: AF1234)."""
    flights = _load_flights()

    for flight in flights:
        if flight.get("flight_number", "").upper() == flight_number.upper():
            return (
                f"✈️ Vol {flight['flight_number']} ({flight['airline']})\n"
                f"{flight['departure_city']} → {flight['arrival_city']}\n"
                f"Départ : {flight['departure_time']} | "
                f"Arrivée : {flight['arrival_time']}\n"
                f"Statut : {flight['status']}"
            )

    return f"Vol {flight_number} non trouvé aujourd'hui."

# -----------------------------
# TOOL 2 : flights_to
# -----------------------------
@app.tool()
def flights_to(destination: str) -> str:
    """Liste tous les vols vers une ville donnée."""
    flights = _load_flights()
    matches = [
        f for f in flights
        if destination.lower() in f["arrival_city"].lower()
    ]

    if not matches:
        return f"Aucun vol trouvé vers {destination.title()} aujourd'hui."

    result = f"Vols vers {destination.title()} ({len(matches)} trouvé(s)) :\n\n"
    for f in matches:
        result += (
            f"• {f['flight_number']} ({f['airline']}) → "
            f"{f['arrival_city']} à {f['arrival_time']} – {f['status']}\n"
        )

    return result.strip()


@app.tool()
def flights_by_status(status: str) -> str:
    """Liste tous les vols ayant un statut particulier (retardé, disponible, réservé...)."""
    flights = _load_flights()
    matches = [f for f in flights if status.lower() in f.get("status", "").lower()]
    if not matches:
        return f"Aucun vol avec le statut '{status}' trouvé aujourd'hui."
    
    result = f"Vols avec le statut '{status}' ({len(matches)} trouvé(s)) :\n\n"
    for f in matches:
        result += f"• {f['flight_number']} ({f['airline']}) → {f['arrival_city']} à {f['arrival_time']} – {f['status']}\n"
    return result.strip()

@app.tool()
def flights_before_time(time: str) -> str:
    """
    Liste tous les vols partant avant une heure donnée (format HH:MM, ex: 15:30).
    """
    flights = _load_flights()
    matches = [f for f in flights if f.get("departure_time") < time]
    if not matches:
        return f"Aucun vol ne décolle avant {time} aujourd'hui."
    
    result = f"Vols partant avant {time} ({len(matches)} trouvé(s)) :\n\n"
    for f in matches:
        result += f"• {f['flight_number']} ({f['airline']}) {f['departure_city']} → {f['arrival_city']} à {f['departure_time']} – {f['status']}\n"
    return result.strip()



# -----------------------------
# Lancement du serveur MCP
# -----------------------------
if __name__ == "__main__":
    app.run(transport="stdio")
