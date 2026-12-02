# Example results (offline mode, reference date 2026-12-02)

## M001 – Besichtigung W-1042

> Guten Tag, ich interessiere mich für die Wohnung W-1042 und würde sie gerne am Donnerstag besichtigen. Meine Nummer: 0660 1234567. LG Anna Berger

| Intent | Confidence | Fields | Actions | Human review |
|---|---|---|---|---|
| viewing | 0.7 | language=de, object_id=W-1042, phone=0660 1234567 | create_crm_lead, propose_viewing_slots | no |

**Sources:** 01_besichtigungen.md (0.26), 01_besichtigungen.md (0.295)

```
Guten Tag,

vielen Dank für Ihr Interesse an der Wohnung W-1042. Folgende Termine sind möglich: Do 03.12. 10:00, Fr 04.12. 14:00, Mo 07.12. 16:30.

Freundliche Grüße
Ihr Team von Wohnwerk Immobilien

Diese Antwort wurde mit Unterstützung eines KI-Systems vorbereitet und von unserem Team geprüft.
```

## M008 – Provision?

> Guten Tag, fällt bei der Wohnung W-1187 eine Provision an? Und sind Haustiere erlaubt, ich habe eine Katze. Grüße Daniel Fischer

| Intent | Confidence | Fields | Actions | Human review |
|---|---|---|---|---|
| rental_application | 0.9 | language=de, object_id=W-1187 | create_crm_lead | no |

**Sources:** 02_mietanfragen.md (0.355), 02_mietanfragen.md (0.347), 02_mietanfragen.md (0.54)

```
Guten Tag,

vielen Dank für Ihre Anfrage. Bei Abschluss eines Mietvertrags fällt eine Provision von maximal zwei Bruttomonatsmieten an, sofern nicht anders angegeben. Für Wohnungen mit dem Hinweis "provisionsfrei" zahlen Mieter:innen keine Provision. Haustiere sind nach Rücksprache mit der Eigentümerin oder dem Eigentümer erlaubt; Kleintiere sind immer erlaubt.

Freundliche Grüße
Ihr Team von Wohnwerk Immobilien

Diese Antwort wurde mit Unterstützung eines KI-Systems vorbereitet und von unserem Team geprüft.
```

## M018 – DRINGEND Wasser

> Hilfe!! In der Neubaugasse 8 Top 3 ist ein Rohr gebrochen, das Wasser läuft in die Wohnung darunter! Bitte sofort melden 0676 1112223. Karin Brunner

| Intent | Confidence | Fields | Actions | Human review |
|---|---|---|---|---|
| emergency | 0.95 | language=de, phone=0676 1112223, address=Neubaugasse 8, top=3 | escalate | yes – intent 'emergency' always needs a person |

**Sources:** 03_schaeden_reparaturen.md (0.134), 03_schaeden_reparaturen.md (0.131)

```
Guten Tag,

bei Notfällen rufen Sie bitte sofort unseren 24/7-Notdienst unter 01 234 5678 an; bei Gasgeruch zuerst die Feuerwehr (122). Wir haben Ihre Meldung als dringend weitergeleitet.

Freundliche Grüße
Ihr Team von Wohnwerk Immobilien

Diese Antwort wurde mit Unterstützung eines KI-Systems vorbereitet und von unserem Team geprüft.
```

## M027 – Kündigungsfrist

> Hallo, wie lange ist die Kündigungsfrist und wann bekomme ich die Kaution zurück? Neubaugasse 8, Top 14, Michael Weber

| Intent | Confidence | Fields | Actions | Human review |
|---|---|---|---|---|
| termination | 0.7 | language=de, address=Neubaugasse 8, top=14 | escalate | yes – intent 'termination' always needs a person |

**Sources:** 06_kuendigung.md (0.274), 06_kuendigung.md (0.323)

```
Guten Tag,

vielen Dank für Ihre Nachricht. Mietverträge können von Mieter:innen unter Einhaltung einer Kündigungsfrist von drei Monaten zum Monatsletzten gekündigt werden, sofern im Vertrag nichts anderes steht. Die Kaution wird nach der Übergabe und Prüfung der Wohnung innerhalb von vier Wochen zurückgezahlt. Eine Kollegin meldet sich zur Bestätigung.

Freundliche Grüße
Ihr Team von Wohnwerk Immobilien

Diese Antwort wurde mit Unterstützung eines KI-Systems vorbereitet und von unserem Team geprüft.
```

## M026 – Kündigung Mietvertrag

> Sehr geehrte Damen und Herren, hiermit kündige ich meinen Mietvertrag für die Wohnung Kirchengasse 12, Top 5 zum nächstmöglichen Termin. Mit freundlichen Grüßen, Eva Hofer

| Intent | Confidence | Fields | Actions | Human review |
|---|---|---|---|---|
| viewing | 0.55 | language=de, address=Kirchengasse 12, top=5 | create_crm_lead, propose_viewing_slots | yes – low confidence 0.55; missing info: object_id, phone |

**Sources:** 01_besichtigungen.md (0.21), 01_besichtigungen.md (0.2)

```
Guten Tag,

vielen Dank für Ihr Interesse. Folgende Termine sind möglich: Do 03.12. 10:00, Fr 04.12. 14:00, Mo 07.12. 16:30. Bitte senden Sie uns noch: Objektnummer (z. B. W-1042), Telefonnummer.

Freundliche Grüße
Ihr Team von Wohnwerk Immobilien

Diese Antwort wurde mit Unterstützung eines KI-Systems vorbereitet und von unserem Team geprüft.
```

**M026 is the known error:** the word *Termin* ("zum nächstmöglichen Termin") made the rules choose *viewing* instead of *termination*. It still went to a person, because the object number was missing – that is exactly why the review step exists. An LLM reads the whole sentence and would classify it correctly.
