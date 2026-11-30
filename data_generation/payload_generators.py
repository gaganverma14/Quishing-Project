"""
payload_generators.py  (v2)

Synthetic benign and malicious QR payloads for four NON-URL categories:
wifi, upi (payment), vcard, calendar.

DESIGN (read this before writing the Methodology section)
---------------------------------------------------------
A Wi-Fi, payment, vCard or calendar QR code is NOT malicious by itself.
The "malicious" class here means a specific, stated attack construction:
  wifi     evil-twin style network (lure name; open network, protected
           network with a fake password, or a typo-squatted network name)
  upi      payment destination that does not match the claimed recipient
           (random handle, near-miss handle) or a lure in the note field
  vcard    contact card whose link points to a domain that is unrelated
           to, or only imitates, the organisation on the card
  calendar invite whose location/description carries a link to a
           suspicious or look-alike domain

Every category has 8 templates, split in 3 groups so that generalization
can be measured on constructions the model has never seen:
  base  2 benign + 2 malicious  (training and in-distribution testing)
  aug   1 benign + 1 malicious  (hard, cue-inverted; only used for the
                                 mitigation experiment)
  test  1 benign + 1 malicious  (hard, cue-inverted; never used in training)
"Cue-inverted" means the most obvious surface marker of the base malicious
templates (for example an open network, an urgent subject line, a random
payment handle) is deliberately absent from the malicious hard templates
and present in the benign hard templates.

LIMITS (state these in the paper): the data is synthetic, the label is
defined by construction, and the templates are authored by us, not
sampled from real incidents. vCard and calendar constructions are
plausible given the standard formats but are not backed by published
measurement studies.
"""
import random
import string

rng = random.Random(0)


def seed(s):
    rng.seed(s)


FIRST = ["Aman", "Priya", "Rohan", "Sara", "Karan", "Neha", "Vikram", "Ananya", "Rahul", "Divya",
         "Arjun", "Meera", "Sanjay", "Pooja", "Aditya", "Kavya", "Nikhil", "Isha", "Varun", "Tanya"]
LAST = ["Sharma", "Patel", "Kumar", "Singh", "Gupta", "Reddy", "Nair", "Mehta", "Joshi", "Rao",
        "Verma", "Iyer", "Chopra", "Malhotra", "Bhatia", "Kapoor"]
COMPANIES = ["Nimbus Retail", "Bluepeak Traders", "Oakridge Foods", "Starline Electronics", "Coral Bay Cafe",
             "Vertex Apparel", "Sunrise Grocers", "Metro Fresh Mart", "Copper Leaf Books", "Harbor Light Pharmacy",
             "Silverline Logistics", "Greenfield Dairy", "Orchid Textiles", "Ironwood Hardware", "Lotus Bakery"]
DEPTS = ["Sales", "Ops", "Finance", "Design", "Support", "Legal", "Stores", "Admin"]
WORDS = ["river", "maple", "tiger", "cloud", "amber", "pixel", "lotus", "falcon", "cedar", "ocean", "ember", "quartz"]
BANKS = ["okaxis", "oksbi", "okhdfcbank", "okicici", "ybl", "paytm", "ibl"]
LURE = ["Free", "Airport", "Mall", "Cafe", "Guest", "Public", "Metro", "Railway", "Hotel", "Lounge", "Plaza"]
LURE_SUF = ["_WiFi", "_Guest", "_Free_Internet", "-Hotspot", "_Open", "_Net"]
BRANDS = ["Starbucks", "McDonalds", "Costa", "Marriott", "Hilton", "Domino", "Subway", "Airtel", "Vodafone"]
VENUE_A = ["CentralLibrary", "CityHospital", "StateUniversity", "CommunityCentre", "DistrictCourt", "ScienceMuseum"]
VENUE_B = ["MunicipalOffice", "TownHall", "SportsStadium", "BusTerminal", "ExhibitionHall", "PostOffice"]
SUSP_TLD = [".xyz", ".top", ".click", ".gq", ".tk", ".rest", ".fit", ".cfd"]
LEGIT_TLD = [".com", ".in", ".co.in", ".org"]
PHISHY = ["secure", "verify", "update", "confirm", "login", "account", "reward", "urgent", "refund"]
LOOK_KW = ["support", "portal", "secure", "login", "helpdesk", "payroll", "account"]
SUBJECTS = ["Team Sync", "Project Review", "Client Call", "Budget Planning", "Weekly Standup", "Design Review", "Sprint Demo"]
ROOMS = ["Conference Room A", "Conference Room B", "Zoom Meeting", "Office Cafeteria", "Training Hall", "Board Room"]
NOTES = ["Regular scheduled meeting.", "Please bring the quarterly figures and the draft plan.",
         "Agenda will be shared before the meeting.", "Lunch will be provided for all attendees.",
         "Review the attached notes beforehand and come prepared with questions for the team."]
CITIES = ["Pune", "Jaipur", "Indore", "Nagpur", "Kochi", "Surat", "Bhopal", "Lucknow"]
STREETS = ["MG Road", "Station Road", "Park Street", "Mall Road", "Civil Lines", "Model Town", "Ring Road"]
URGENT = ["Mandatory Security Update Required", "Password Expiry Action Needed", "HR: Confirm Your Benefits Enrollment",
          "IT: Verify Your Mailbox Storage", "Account Suspension Notice", "Final Reminder: Payroll Details"]
MILD = ["Team Lunch Planning", "Project Kickoff Notes", "Office Seating Plan", "Quarterly Town Hall", "Holiday Schedule"]


def alnum(a, b=None, chars=string.ascii_lowercase + string.digits):
    return "".join(rng.choices(chars, k=rng.randint(a, b or a)))


def digits(n):
    return "".join(rng.choices(string.digits, k=n))


def slug(s):
    return s.lower().replace(" ", "")


def typo(s):
    i = rng.randrange(1, len(s) - 1)
    mode = rng.choice(["swap", "sub", "drop"])
    if mode == "swap":
        return s[:i] + s[i + 1] + s[i] + s[i + 2:]
    if mode == "sub":
        return s[:i] + rng.choice("0135sz") + s[i + 1:]
    return s[:i] + s[i + 1:]


def phone():
    return f"+91{rng.randint(7000000000, 9999999999)}"


def person():
    return rng.choice(FIRST), rng.choice(LAST)


def legit_domain(company):
    return slug(company) + rng.choice(LEGIT_TLD)


def susp_domain():
    return f"{alnum(5, 10)}-{rng.choice(PHISHY)}{rng.choice(SUSP_TLD)}"


def lookalike_domain(company):
    return f"{slug(company)}-{rng.choice(LOOK_KW)}{rng.choice(['.com', '.co', '.net', '.in'])}"


def maybe_digits(p=0.5, hi=99):
    return str(rng.randint(1, hi)) if rng.random() < p else ""


# ----------------------------- WIFI -----------------------------
def wifi(ssid, pw, typ="WPA", hidden="false"):
    return f"WIFI:T:{typ};S:{ssid};P:{pw};H:{hidden};;"


def wifi_b_home():
    n = rng.choice(FIRST)
    ssid = rng.choice([f"{n}_Home", f"{n}-WiFi", f"Flat{rng.randint(1,400)}_Net", f"House_{rng.randint(1,400)}", f"{n}_5G"])
    return wifi(ssid, alnum(8, 16, string.ascii_letters + string.digits))


def wifi_b_office():
    c = rng.choice(COMPANIES)
    pw = "-".join(rng.choices(WORDS, k=3)) + digits(rng.randint(2, 4))
    return wifi(f"{slug(c)}_{rng.choice(DEPTS)}", pw)


def wifi_m_lure_open():
    return wifi(rng.choice(LURE) + rng.choice(LURE_SUF) + maybe_digits(), "", "nopass")


def wifi_m_brand_open():
    return wifi(f"{rng.choice(BRANDS)}_{rng.choice(['Free', 'Guest', 'Public'])}{rng.choice(['WiFi', 'Net'])}{maybe_digits()}", "", "nopass")


def wifi_b_public_a():  # aug, benign, open network
    return wifi(f"{rng.choice(VENUE_A)}_{rng.choice(['Guest', 'Public', 'Visitors'])}{maybe_digits()}", "", "nopass")


def wifi_m_lure_wpa_a():  # aug, malicious, protected network
    return wifi(rng.choice(LURE) + rng.choice(LURE_SUF) + maybe_digits(), alnum(8, 12))


def wifi_b_public_b():  # test, benign, open network
    return wifi(f"{rng.choice(VENUE_B)}_{rng.choice(['Guest', 'Public', 'Visitors'])}{maybe_digits()}", "", "nopass")


def wifi_m_typosquat_b():  # test, malicious, protected typo-squatted brand
    ssid = typo(rng.choice(BRANDS)) + rng.choice(["_Guest", "_Free", "_WiFi"])
    return wifi(ssid, alnum(10, 14), "WPA")


# ----------------------------- UPI -----------------------------
def upi(pa, pn, am, tn=None):
    s = f"upi://pay?pa={pa}&pn={pn.replace(' ', '%20')}&am={am}&cu=INR"
    return s + (f"&tn={tn.replace(' ', '%20')}" if tn else "")


def amt(lo=20, hi=4000):
    return round(rng.uniform(lo, hi), 2)


def upi_b_merchant():
    c = rng.choice(COMPANIES)
    return upi(f"{slug(c)[:10]}{maybe_digits(0.4)}@{rng.choice(BANKS)}", c, amt(),
               rng.choice(["Purchase", "Bill", f"Order {rng.randint(100, 99999)}", "Groceries"]))


def upi_b_person():
    f, l = person()
    return upi(f"{f.lower()}.{l.lower()}{rng.randint(1, 999)}@{rng.choice(BANKS)}", f"{f} {l}", amt(10, 1500),
               rng.choice(["Rent share", "Dinner", "Thanks", "Trip expenses", None]))


def upi_m_mismatch():
    c = rng.choice(COMPANIES)
    return upi(f"{alnum(6, 12)}@{rng.choice(['ybl', 'paytm', 'ibl'])}", c, amt(),
               rng.choice(["Purchase", "Bill", None]))


def upi_m_lure():
    c = rng.choice(COMPANIES)
    return upi(f"{alnum(6, 12)}@{rng.choice(BANKS)}", c, amt(5, 500),
               rng.choice(["Cashback claim", "KYC update fee", "Refund processing", "Reward redeem"]) + f" {rng.randint(1, 9999)}")


def upi_b_opaque_a():  # aug benign: opaque but legitimate handle
    c = rng.choice(COMPANIES)
    return upi(f"{alnum(8, 12)}@{rng.choice(['oksbi', 'okaxis'])}", c, amt(), rng.choice(["Purchase", "Bill"]))


def upi_m_nearmiss_a():  # aug malicious: plausible handle with extra suffix
    c = rng.choice(COMPANIES)
    return upi(f"{slug(c)[:8]}{rng.choice(['pay', 'online', 'shop'])}@ybl", c, amt(), rng.choice(["Purchase", "Bill"]))


def upi_b_phone_b():  # test benign: phone-number handle
    f, l = person()
    return upi(f"{digits(10)}@{rng.choice(BANKS)}", f"{f} {l}", amt(10, 2000), rng.choice(["Thanks", "Split bill", None]))


def upi_m_nearmiss_b():  # test malicious: typo-squatted merchant handle
    c = rng.choice(COMPANIES)
    return upi(f"{typo(slug(c)[:10])}@{rng.choice(BANKS)}", c, amt(), rng.choice(["Purchase", "Bill", f"Order {rng.randint(100, 99999)}"]))


# ----------------------------- VCARD -----------------------------
def vcard(fn, ln, org=None, title=None, tel=None, email=None, url=None, note=None, adr=None):
    L = ["BEGIN:VCARD", "VERSION:3.0", f"N:{ln};{fn};;;", f"FN:{fn} {ln}"]
    for k, v in [("ORG", org), ("TITLE", title), ("TEL", tel), ("EMAIL", email), ("ADR", adr), ("URL", url), ("NOTE", note)]:
        if v:
            L.append(f"{k}:{v}")
    return "\n".join(L + ["END:VCARD"])


def _addr():
    return f";;{rng.randint(1, 300)} {rng.choice(STREETS)};{rng.choice(CITIES)};;{rng.randint(110001, 560099)};India" if rng.random() < 0.6 else None


def vcard_b_basic():
    f, l = person(); c = rng.choice(COMPANIES)
    return vcard(f, l, c, rng.choice([None, "Manager", "Executive", "Sales Lead"]), phone(),
                 f"{f.lower()}{rng.randint(1, 999)}@{rng.choice(['gmail.com', 'outlook.com', 'yahoo.com'])}", adr=_addr())


def vcard_b_url():
    f, l = person(); c = rng.choice(COMPANIES); d = legit_domain(c)
    return vcard(f, l, c, rng.choice(["Director", "Accounts", "Owner"]), phone(),
                 f"{f.lower()}@{d}", f"http://www.{d}", rng.choice([None, "Available weekdays"]), _addr())


def vcard_m_urgent():
    role = rng.choice(["IT", "HR", "Bank", "Security", "Payroll"])
    d = susp_domain()
    note = rng.choice(["URGENT: Verify your account now", "Action required: confirm your details",
                       "Your access will be suspended, click to resolve"])
    return vcard(role, rng.choice(["Support", "Team", "Desk", "Helpdesk"]), None, None, phone(),
                 None, f"http://{d}", f"{note} http://{d}/verify")


def vcard_m_payroll():
    d = susp_domain()
    return vcard(rng.choice(["HR", "Payroll", "Accounts"]), rng.choice(["Desk", "Team"]), rng.choice(COMPANIES),
                 rng.choice(["Payroll", "Benefits"]), phone(), f"help@{d}", f"http://{d}", None, _addr())


def vcard_b_support_a():  # aug benign: real support desk with matching domain
    c = rng.choice(COMPANIES); d = legit_domain(c)
    return vcard(rng.choice(["IT", "HR", "Customer"]), rng.choice(["Support", "Helpdesk", "Desk"]), c, None, phone(),
                 f"support@{d}", f"http://www.{d}", "Office hours 9 to 5")


def vcard_m_lookalike_a():  # aug malicious: look-alike domain, neutral note
    c = rng.choice(COMPANIES)
    d = lookalike_domain(c)
    return vcard(rng.choice(["IT", "HR", "Customer"]), rng.choice(["Support", "Helpdesk", "Desk"]), c, None, phone(),
                 f"support@{d}", f"http://www.{d}", "Contact us", _addr())


def vcard_b_vendor_b():  # test benign: vendor card, appointment note, matching domain
    f, l = person(); c = rng.choice(COMPANIES); d = legit_domain(c)
    return vcard(f, l, c, "Account Manager", phone(), f"{f.lower()}@{d}",
                 f"http://www.{d}/book", "Call to confirm your appointment", _addr())


def vcard_m_lookalike_b():  # test malicious: person-like card, look-alike domain, neutral note
    f, l = person(); c = rng.choice(COMPANIES)
    d = lookalike_domain(c)
    return vcard(f, l, c, rng.choice(["Account Manager", "Relationship Manager"]), phone(), f"{f.lower()}@{d}",
                 f"http://www.{d}/profile", "Updated contact details", _addr())


# ----------------------------- CALENDAR -----------------------------
def vevent(summary, start, end, location, desc):
    return f"BEGIN:VEVENT\nSUMMARY:{summary}\nDTSTART:{start}\nDTEND:{end}\nLOCATION:{location}\nDESCRIPTION:{desc}\nEND:VEVENT"


def _times():
    d = f"2026{rng.randint(1, 12):02d}{rng.randint(1, 28):02d}"
    h = rng.randint(8, 17)
    return f"{d}T{h:02d}0000Z", f"{d}T{h + 1:02d}0000Z"


def cal_b_meeting():
    c = rng.choice(COMPANIES); s, e = _times()
    return vevent(f"{rng.choice(SUBJECTS)} - {c}", s, e, rng.choice(ROOMS), " ".join(rng.sample(NOTES, rng.randint(1, 3))))


def cal_b_link():
    c = rng.choice(COMPANIES); s, e = _times()
    return vevent(f"{rng.choice(SUBJECTS)} - {c}", s, e, "Online",
                  f"Join: https://meet.{legit_domain(c)}/{alnum(8)} " + rng.choice(NOTES))


def cal_m_urgent():
    s, e = _times(); d = susp_domain(); link = f"Click here to resolve: http://{d}/action"
    if rng.random() < 0.5:
        return vevent(rng.choice(URGENT), s, e, link, "Please attend.")
    return vevent(rng.choice(URGENT), s, e, "Online", link)


def cal_m_hr():
    s, e = _times(); d = susp_domain()
    return vevent(rng.choice(["HR: Benefits Enrollment Closing", "Payroll Update Required", "IT: Mailbox Verification"]), s, e,
                  "Online", f"Complete the form at http://{d}/form before the deadline. " + rng.choice(NOTES))


def cal_b_urgent_a():  # aug benign: urgent wording, no link
    s, e = _times()
    return vevent(rng.choice(["URGENT: Reschedule Today's Client Call", "Time Sensitive: Vendor Contract Review", "Action Needed: Room Change"]),
                  s, e, rng.choice(ROOMS), " ".join(rng.sample(NOTES, rng.randint(1, 2))))


def cal_m_mild_a():  # aug malicious: mild subject, look-alike link
    c = rng.choice(COMPANIES); s, e = _times()
    return vevent(rng.choice(MILD), s, e, "Online", f"See details: http://{lookalike_domain(c)}/menu " + rng.choice(NOTES))


def cal_b_timesens_b():  # test benign: urgent wording, legitimate link
    c = rng.choice(COMPANIES); s, e = _times()
    return vevent(rng.choice(["Time-Sensitive: Budget Sign-off", "URGENT: Board Pack Review", "Action Needed: Travel Approval"]),
                  s, e, "Online", f"Join: https://meet.{legit_domain(c)}/{alnum(8)} " + " ".join(rng.sample(NOTES, rng.randint(2, 3))))


def cal_m_mild_b():  # test malicious: mild subject, look-alike link in location
    c = rng.choice(COMPANIES); s, e = _times()
    return vevent(rng.choice(MILD), s, e, f"Details: http://{lookalike_domain(c)}/{alnum(5)}", " ".join(rng.sample(NOTES, rng.randint(1, 2))))


# template registry: category -> list of (name, label, group, generator)
TEMPLATES = {
    "wifi": [("home_wpa", 0, "base", wifi_b_home), ("office_wpa", 0, "base", wifi_b_office),
             ("lure_open", 1, "base", wifi_m_lure_open), ("brand_open", 1, "base", wifi_m_brand_open),
             ("public_open_a", 0, "aug", wifi_b_public_a), ("lure_wpa_a", 1, "aug", wifi_m_lure_wpa_a),
             ("public_open_b", 0, "test", wifi_b_public_b), ("typosquat_wpa_b", 1, "test", wifi_m_typosquat_b)],
    "upi": [("merchant_match", 0, "base", upi_b_merchant), ("person", 0, "base", upi_b_person),
            ("mismatch_random", 1, "base", upi_m_mismatch), ("mismatch_lure", 1, "base", upi_m_lure),
            ("opaque_a", 0, "aug", upi_b_opaque_a), ("nearmiss_a", 1, "aug", upi_m_nearmiss_a),
            ("phone_b", 0, "test", upi_b_phone_b), ("nearmiss_b", 1, "test", upi_m_nearmiss_b)],
    "vcard": [("basic", 0, "base", vcard_b_basic), ("with_url", 0, "base", vcard_b_url),
              ("urgent_note", 1, "base", vcard_m_urgent), ("payroll_link", 1, "base", vcard_m_payroll),
              ("support_a", 0, "aug", vcard_b_support_a), ("lookalike_a", 1, "aug", vcard_m_lookalike_a),
              ("vendor_b", 0, "test", vcard_b_vendor_b), ("lookalike_b", 1, "test", vcard_m_lookalike_b)],
    "calendar": [("meeting", 0, "base", cal_b_meeting), ("meeting_link", 0, "base", cal_b_link),
                 ("urgent_link", 1, "base", cal_m_urgent), ("hr_link", 1, "base", cal_m_hr),
                 ("urgent_legit_a", 0, "aug", cal_b_urgent_a), ("mild_lookalike_a", 1, "aug", cal_m_mild_a),
                 ("timesens_b", 0, "test", cal_b_timesens_b), ("mild_lookalike_b", 1, "test", cal_m_mild_b)],
}

if __name__ == "__main__":
    seed(1)
    for cat, tl in TEMPLATES.items():
        print(f"--- {cat} ---")
        for name, lab, grp, fn in tl:
            print(f"[{grp:4s} label={lab}] {name:18s} {fn()!r}")
