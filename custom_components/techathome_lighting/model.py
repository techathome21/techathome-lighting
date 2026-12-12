"""Pure aggregation model, independent of Home Assistant."""
def summarize(rows):
    rows = list(rows)
    result = {"total": len(rows), "on": 0, "off": 0, "unavailable": 0}
    for _, state in rows:
        result[state if state in ("on", "off") else "unavailable"] += 1
    return result

def status(data):
    n = data["on"]
    text = "Tudo Desligado" if not n else "1 Interruptor Ligado" if n == 1 else f"{n} Interruptores Ligados"
    if data["unavailable"]:
        return (text if n else "Sem iluminação ligada confirmada") + f" · {data['unavailable']} indisponível(is)"
    return text
