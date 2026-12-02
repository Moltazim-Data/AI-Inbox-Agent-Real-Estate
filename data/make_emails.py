"""Creates data/sample_emails.jsonl – 40 fictional inbound e-mails with labels for evaluation."""
import json, pathlib
E = [
# (intent, subject, body, object_id, phone)
("viewing","Besichtigung W-1042","Guten Tag, ich interessiere mich für die Wohnung W-1042 und würde sie gerne am Donnerstag besichtigen. Meine Nummer: 0660 1234567. LG Anna Berger","W-1042","0660 1234567"),
("viewing","Termin","Hallo, kann ich die 3-Zimmer-Wohnung W-2210 diese Woche anschauen? Ich bin unter +43 676 5554433 erreichbar. Danke, Markus Huber","W-2210","+43 676 5554433"),
("viewing","Wohnung in 1070","Sehr geehrte Damen und Herren, gibt es noch einen Besichtigungstermin für W-1187 am Samstag? Mit freundlichen Grüßen, Lena Wolf, Tel. 0699 11122233","W-1187","0699 11122233"),
("viewing","viewing request","Hello, I would like to view apartment W-3305 next week. You can call me at +43 664 9876543. Best, John Miller","W-3305","+43 664 9876543"),
("viewing","Besichtigung möglich?","Hallo! Ist die Wohnung W-1042 noch frei? Ich würde gerne einen Termin zur Besichtigung vereinbaren. Sophie Klein","W-1042",None),
("viewing","Anfrage W-4120","Guten Morgen, ich möchte die Dachgeschosswohnung W-4120 besichtigen, am besten nach 17 Uhr. Telefon 0650 7778889. Thomas Gruber","W-4120","0650 7778889"),
("rental_application","Unterlagen Mietbewerbung","Hallo, welche Unterlagen brauchen Sie für die Bewerbung um W-2210? Und wie hoch ist die Kaution? Danke, Julia Steiner","W-2210",None),
("rental_application","Provision?","Guten Tag, fällt bei der Wohnung W-1187 eine Provision an? Und sind Haustiere erlaubt, ich habe eine Katze. Grüße Daniel Fischer","W-1187",None),
("rental_application","Bewerbung","Sehr geehrte Damen und Herren, ich möchte mich für die Wohnung W-3305 bewerben. Was muss ich einreichen? Mfg Petra Lang","W-3305",None),
("rental_application","Betriebskosten","Hallo, sind in der Miete für W-4120 die Betriebskosten enthalten? Wie hoch ist die Kaution? LG Kevin Bauer","W-4120",None),
("rental_application","documents for application","Hi, which documents do I need to apply for W-1042? Is a deposit required? Thanks, Maria Lopez","W-1042",None),
("rental_application","Haustier","Darf ich in der Wohnung W-2210 einen kleinen Hund halten? Ich würde mich gerne bewerben. Viele Grüße, Stefan Moser","W-2210",None),
("repair","Wasserhahn tropft","Guten Tag, in meiner Wohnung Kirchengasse 12, Top 5 tropft seit Tagen der Wasserhahn in der Küche. Können Sie jemanden schicken? Eva Hofer, 0664 2223334",None,"0664 2223334"),
("repair","Heizung kalt","Hallo, bei mir in der Neubaugasse 8, Top 14 bleibt die Heizung seit gestern kalt. Bitte um Hilfe. Michael Weber",None,None),
("repair","Gegensprechanlage defekt","Sehr geehrte Hausverwaltung, die Gegensprechanlage in der Zollergasse 3 funktioniert nicht mehr. Lg Andrea Pichler, Top 2",None,None),
("repair","Fenster schließt nicht","Hallo, das Schlafzimmerfenster in Top 7, Lindengasse 20 lässt sich nicht mehr richtig schließen. Foto im Anhang. Robert Koller",None,None),
("repair","broken light","Hello, the light in the staircase of Kirchengasse 12 is broken since Monday. Regards, Tom Evans",None,None),
("emergency","DRINGEND Wasser","Hilfe!! In der Neubaugasse 8 Top 3 ist ein Rohr gebrochen, das Wasser läuft in die Wohnung darunter! Bitte sofort melden 0676 1112223. Karin Brunner",None,"0676 1112223"),
("emergency","Gasgeruch im Stiegenhaus","Im Stiegenhaus Zollergasse 3 riecht es stark nach Gas. Was soll ich tun? Martin Leitner",None,None),
("emergency","Stromausfall ganzes Haus","Seit einer Stunde hat das ganze Haus in der Lindengasse 20 keinen Strom. Dringend! Sabine Haas 0699 4445556",None,"0699 4445556"),
("valuation","Wohnung bewerten","Guten Tag, ich möchte meine Eigentumswohnung in 1080 Wien (72 m², Baujahr 1910) verkaufen. Können Sie den Wert schätzen? Gerhard Mayr, 0664 3334445",None,"0664 3334445"),
("valuation","Verkauf Haus","Hallo, wir überlegen, unser Haus in Mödling zu verkaufen. Bieten Sie eine Bewertung an? Familie Schuster",None,None),
("valuation","Kaufinteresse W-9001","Ich interessiere mich für den Kauf der Wohnung W-9001. Wie hoch ist die Käuferprovision? Und helfen Sie bei der Finanzierung? Christian Wimmer","W-9001",None),
("valuation","valuation","Hello, I own a flat in 1040 Vienna, 55 sqm, 3rd floor, and would like to know its market value. Kind regards, Laura Smith",None,None),
("valuation","Marktwert","Was ist meine Wohnung in 1120 wert? 65 m², Baujahr 1975, guter Zustand. LG Ali Yilmaz",None,None),
("termination","Kündigung Mietvertrag","Sehr geehrte Damen und Herren, hiermit kündige ich meinen Mietvertrag für die Wohnung Kirchengasse 12, Top 5 zum nächstmöglichen Termin. Mit freundlichen Grüßen, Eva Hofer",None,None),
("termination","Kündigungsfrist","Hallo, wie lange ist die Kündigungsfrist und wann bekomme ich die Kaution zurück? Neubaugasse 8, Top 14, Michael Weber",None,None),
("termination","Auszug","Ich ziehe Ende März aus. Wie läuft die Wohnungsübergabe ab? Andrea Pichler, Zollergasse 3 Top 2",None,None),
("termination","moving out","Hi, I want to terminate my lease for Lindengasse 20, Top 7. What is the notice period? Robert Koller",None,None),
("complaint","Lärm Nachbarn","Seit Wochen gibt es jede Nacht Lärm aus der Wohnung über mir (Top 9, Neubaugasse 8). Ich bin sehr unzufrieden, dass nichts passiert! Karin Brunner",None,None),
("complaint","Keine Rückmeldung","Ich habe vor zwei Wochen einen Schaden gemeldet und bis heute keine Antwort bekommen. Das ist inakzeptabel. Michael Weber",None,None),
("complaint","Beschwerde Reinigung","Das Stiegenhaus in der Zollergasse 3 wird seit einem Monat nicht mehr gereinigt. Ich möchte mich beschweren. Andrea Pichler",None,None),
("complaint","unhappy","I am very unhappy with the service, my repair request was ignored for weeks. Tom Evans",None,None),
("spam","You won!!!","Congratulations! You have won a free iPhone. Click here to claim your prize now!!!",None,None),
("spam","SEO Angebot","Wir bringen Ihre Website auf Platz 1 bei Google! Jetzt Angebot sichern, nur 99 € pro Monat.",None,None),
("spam","Crypto investment","Earn 300% with our new crypto investment plan. Limited offer, reply now.",None,None),
("viewing","Besichtigung für meine Tochter","Guten Tag, meine Tochter sucht eine Wohnung. Wäre eine Besichtigung von W-1187 am Freitag Nachmittag möglich? 0664 5556667, Brigitte Moser","W-1187","0664 5556667"),
("rental_application","Kaution und Provision W-3305","Hallo, wie hoch sind Kaution und Provision bei W-3305? Ich würde die Wohnung gerne nehmen. Felix Wagner","W-3305",None),
("repair","Schimmel im Bad","Guten Tag, im Badezimmer meiner Wohnung Lindengasse 20, Top 3 bildet sich Schimmel. Bitte um Prüfung. Nina Berger, 0650 1231231",None,"0650 1231231"),
("valuation","Verkaufen","Wir möchten unsere Wohnung im 2. Bezirk verkaufen und suchen einen Makler. Was kostet eine Bewertung? Hans Egger",None,None),
]
out = pathlib.Path(__file__).with_name("sample_emails.jsonl")
with out.open("w", encoding="utf-8") as f:
    for i, (intent, subj, body, obj, phone) in enumerate(E, 1):
        f.write(json.dumps({"id": f"M{i:03d}", "subject": subj, "body": body, "sender": f"kunde{i}@mail.example",
                            "label_intent": intent, "label_object_id": obj, "label_phone": phone}, ensure_ascii=False) + "\n")
print(len(E), "e-mails ->", out)
