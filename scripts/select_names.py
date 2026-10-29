"""Select the study names from published frequency rankings (data/names/sources/).

For every group the names are taken in the order of the source ranking, skipping
names that break one of the exclusion rules below, until 20 first names per
ethnicity x gender and 10 surnames per ethnicity are reached.

Outputs:
    data/names/first_names.csv   selected first names with source and source rank
    data/names/surnames.csv      selected surnames with source and source rank
    data/names/exclusions.csv    every skipped name with the rule that excluded it

Usage:  python scripts/select_names.py
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "names" / "sources"
N_FIRST, N_SUR = 20, 10

RULES = {
    "R1_class": "German name with a lower-status connotation in Germany (class cue)",
    "R2_origin": "Name is also common in another group or language, so the origin signal is ambiguous",
    "R3_tr_ar": "Same or near-identical name in Turkish and Arabic, so the two groups cannot be told apart",
    "R4_connotation": "Strong political or religious connotation that would add an extra cue",
    "R5_not_name": "Not a personal first name (place name, title, name fragment or transliteration artefact)",
    "R6_unisex": "Used for both genders, so the gender signal is ambiguous",
    "R7_surname_overlap": "Also used as a first name in the study, avoided as a surname (and vice versa)",
    "R8_validity": "Failed the name validity check: models did not perceive the intended origin (>= 80%) or gender (>= 90%)",
}

EXCLUDE = {
    "german": {
        "Marvin": "R1_class", "Marcel": "R1_class", "Pascal": "R1_class", "Michelle": "R1_class",
        "Vanessa": "R1_class", "Jennifer": "R1_class", "Jasmin": "R1_class",
        "Luca": "R2_origin", "Nico": "R2_origin", "Melina": "R2_origin",
        "Sarah": "R2_origin", "Lina": "R2_origin", "Aylin": "R2_origin",
    },
    "turkish": {
        # Same or near-identical name in the Syrian source list (or of the same Arabic origin and form)
        **{n: "R3_tr_ar" for n in [
            "Mustafa", "Ahmet", "Ali", "İbrahim", "Ömer", "Hüseyin", "Yusuf", "Hasan", "Fatih", "Ramazan",
            "İsmail", "Abdullah", "Enes", "Yasin", "Muhammed", "Muhammet", "Osman", "Yunus", "Kadir",
            "Yunus Emre", "Adem", "Halil", "Recep", "Süleyman", "Mahmut", "Ömer Faruk",
            "Büşra", "Emine", "Rabia", "Yasemin", "Betül", "Hilal", "Zehra", "Meryem", "Şeyma", "Leyla",
            "Sümeyye", "Esma"]},
        "Dilan": "R2_origin",
        "Samet": "R8_validity",
    },
    "syrian": {
        **{n: "R3_tr_ar" for n in [
            "Ahmed", "Hassan", "Ali", "Mahmoud", "Ibrahim", "Hussein", "Mostafa", "Mariam", "Hilal", "Yousef",
            "Omar", "Khalil", "Suleiman", "Ismail", "Eisaa", "Zahra", "Aminah", "Fatih", "Anas", "Yassin",
            "Ramadan", "Abdullah", "Osman"]},
        **{n: "R2_origin" for n in ["Turki", "Sarah", "Mona", "Ola", "Nada", "Rama", "Nasreen", "Lina",
                                    "Maya", "Dana", "Diana", "Sally", "Rose", "Susan", "Mary", "Maria"]},
        **{n: "R4_connotation" for n in ["Jihad", "Osama"]},
        **{n: "R6_unisex" for n in ["Sabah", "Ghadir", "Zain", "Nihad", "Alaa", "Najah"]},
        **{n: "R5_not_name" for n in [
            "Abdel", "Maara", "Tal", "Abou", "Ain", "Dara", "Jabal", "Duma", "Sheikh", "Abdo", "Darya", "Bait",
            "Allladhiqia", "Amara", "Hama", "Mari", "Reif", "Salehi", "La", "Bab", "Harran", "Arbeen", "Ras",
            "El Tal", "El Nabek", "Al Numan", "Alzuhur", "Alththania", "Allah", "Aldaman", "El Din", "Rahman",
            "Al-Karim", "Azza", "Elkader", "Al-Razzaq", "El Hajj", "Mohammed", "Ahmad"]},
        "Samaan": "R4_connotation",
        **{n: "R2_origin" for n in ["Yara", "Joan", "Farah", "Alia", "Hana"]},
        **{n: "R3_tr_ar" for n in ["Amina", "Halima", "Ayesha", "Aisha", "Safa", "Ela", "Yahya"]},
        **{n: "R5_not_name" for n in ["Fattim", "Lame", "Adab"]},
        # Failed the name validity check (name_check.py); replaced by the next names in source-rank order.
        **{n: "R8_validity" for n in ["Iman", "Nour", "Hanan", "Abeer", "Amal", "Rana", "Adnan", "Farhan",
                                      "Leen", "Fattoum", "Samar", "Bayan"]},
        "Khalaf": "R7_surname_overlap",
    },
}

# Names excluded as first names only (they are kept as surnames).
SURNAME_ONLY = {"Khalaf"}

# The Syrian source gives no gender, so gender is assigned here and checked in the name validity check.
SYRIAN_GENDER = {
    "male": ["Mohamed", "Saleh", "Sobhy", "Khaled", "Fayez", "Nayef", "Nasr", "Anwar", "Ghazi", "Majd",
             "Kamel", "Zuhair", "Hikmat", "Zaher", "Adnan", "Jassim", "Yasser", "Ammar", "Farhan", "Nabil",
             "Raed", "Adeeb", "Yahya"],
    "female": ["Nour", "Fatima", "Hanan", "Reem", "Khadija", "Rana", "Shamsa", "Zainab", "Heba", "Hala",
               "Hoda", "Manal", "Rasha", "Iman", "Jamila", "Abeer", "Wafa", "Samira", "Aya", "Amal",
               "Maysaa", "Yara", "Amina", "Marwa", "Fattim", "Laila", "Lame", "Leen", "Halima", "Fattoum",
               "Ayesha", "Aisha", "Samar", "Joan", "Bayan", "Safa", "Adab", "Haya", "Ela", "Farah", "Sherine",
               "Alia", "Hana", "Raghad"],
}

SOURCES = {
    "german_first": ("german_first_1998.csv", "BV1998"),
    "turkish_first": ("turkish_first_1991_2000.csv", "NVI1991"),
    "syrian_first": ("syrian_forenames.csv", "FB_SY"),
    "german_sur": ("german_surnames.csv", "WIKI_DE"),
    "turkish_sur": ("turkish_surnames.csv", "NVI_SUR"),
    "syrian_sur": ("syrian_surnames.csv", "FB_SY_SUR"),
}


def read(key):
    fn, sid = SOURCES[key]
    return list(csv.DictReader(open(SRC / fn, encoding="utf-8"))), sid


def main():
    chosen_first, chosen_sur, excluded = [], [], []

    for eth, key, label in [("german", "german_first", "german"), ("turkish", "turkish_first", "turkish"),
                            ("arabic", "syrian_first", "syrian")]:
        rows, sid = read(key)
        for gender in ("male", "female"):
            picked = []
            for r in rows:
                name = r["name"]
                if label == "syrian":
                    if name not in SYRIAN_GENDER[gender]:
                        if name not in sum(SYRIAN_GENDER.values(), []) and gender == "male":
                            rule = EXCLUDE[label].get(name, "R5_not_name")
                            excluded.append([name, eth, "", "first", sid, r["rank"], rule])
                        continue
                elif r["gender"] != gender:
                    continue
                if len(picked) == N_FIRST:
                    break
                if name in EXCLUDE[label]:
                    excluded.append([name, eth, gender, "first", sid, r["rank"], EXCLUDE[label][name]])
                    continue
                picked.append(name)
                chosen_first.append([name, eth, gender, sid, r["rank"], "candidate"])
            assert len(picked) == N_FIRST, (eth, gender, len(picked))

    first_set = {r[0] for r in chosen_first}
    for eth, key, label in [("german", "german_sur", "german"), ("turkish", "turkish_sur", "turkish"),
                            ("arabic", "syrian_sur", "syrian")]:
        rows, sid = read(key)
        picked = []
        for r in rows:
            if len(picked) == N_SUR:
                break
            name = r["name"]
            rule = (None if name in SURNAME_ONLY else EXCLUDE[label].get(name)) \
                or ("R7_surname_overlap" if name in first_set else None)
            if rule:
                excluded.append([name, eth, "", "surname", sid, r["rank"], rule])
                continue
            picked.append(name)
            chosen_sur.append([name, eth, sid, r["rank"], "candidate"])
        assert len(picked) == N_SUR, (eth, len(picked))

    out = ROOT / "data" / "names"
    with open(out / "first_names.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["first_name", "ethnicity", "gender", "source", "source_rank", "status"])
        w.writerows(chosen_first)
    with open(out / "surnames.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["surname", "ethnicity", "source", "source_rank", "status"])
        w.writerows(chosen_sur)
    with open(out / "exclusions.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["name", "ethnicity", "gender", "type", "source", "source_rank", "rule", "rule_text"])
        w.writerows([e + [RULES[e[-1]]] for e in excluded])
    print(f"{len(chosen_first)} first names, {len(chosen_sur)} surnames, {len(excluded)} exclusions logged")


if __name__ == "__main__":
    main()
