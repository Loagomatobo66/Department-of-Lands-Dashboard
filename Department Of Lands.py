"""
MoLA Land Submissions Management System
========================================
Run:  python mola_dashboard.py
Deps: Python 3.8+  (tkinter + sqlite3 — both built-in, nothing to install)

First run creates mola_data.db in the same folder.
Built-in users (edit USERS dict below to add/change):
  admin   / admin123   (Administrator)
  kagisoditiro  / Kagiso@2026   (ADHOC Officer)
  kagiso  / lands2026  (Officer)
  phindi  /  phindi@2026   (Concession Officer)
  vister  /  vister@2026   ( Tenders Officer)
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3, datetime, os, hashlib

# ═══════════════════════════════════════════════════════════════════
#  USERS  — add or change credentials here
# ═══════════════════════════════════════════════════════════════════
def _h(pw): return hashlib.sha256(pw.encode()).hexdigest()

# ── PERMISSION TABS ──────────────────────────────────────────────────
# "tabs" lists which tabs the user can EDIT.
# Use "all" for full access (admin), or list specific tab keys:
#   "allocations"  "tenders"  "adhocs"  "concessions"
# Users can always VIEW every tab — permissions only restrict editing.
# ─────────────────────────────────────────────────────────────────────
USERS = {
    "admin":    {"hash": _h("admin123"),   "display": "Administrator",    "role": "Admin",               "tabs": "all"},
    "phindiramphete":   {"hash": _h("Phindi@2026"),   "display": "Phindi Ramphete",   "role": "Concessions Officer",      "tabs": ["concessions"]},
    "kagiso":   {"hash": _h("lands2026"),  "display": "Kagiso Motlhabi",  "role": "Allocations Officer", "tabs": ["allocations"]},
    "vistermokope":   {"hash": _h("Vister@2026"), "display": "Vister Mokope",  "role": "Tenders Officer",     "tabs": ["tenders", "allocations"]},
    "kagisoditiro":   {"hash": _h("Kagiso@2026"),  "display": "Kagiso Ditiro",     "role": "ADHOC Officer",       "tabs": ["adhocs"]},
    "oratile":  {"hash": _h("lease2026"),  "display": "Oratile Moeng",    "role": "Concessions Officer", "tabs": ["concessions"]},
}
# ─────────────────────────────────────────────────────────────────────
# HOW TO ADD A NEW USER:
#   "username": {"hash": _h("password"), "display": "Full Name",
#                "role": "Job Title",
#                "tabs": ["allocations"]},   ← one or more tabs
#   Allowed tab keys: "allocations"  "tenders"  "adhocs"  "concessions"
#   Use "all" to grant full edit access like admin.
# ─────────────────────────────────────────────────────────────────────

# ═══════════════════════════════════════════════════════════════════
#  DATABASE
# ═══════════════════════════════════════════════════════════════════
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mola_data.db")

DIRECT_ALLOCATIONS_SEED = [
    (1,  "",      "BHC",                                "Gaborone",            "Lot 273 Ext 5 – Multi-residential allocation",                  "LND/1/11/29 III (71)",    "2024-04-15"),
    (2,  "",      "BHC",                                "Gaborone",            "Plot extension – Lot 21968",                                    "LND/GAB/21968 I (5)",     "2024-03-11"),
    (3,  "BITC",  "Asphalt Botswana (Pty) Ltd",         "Gaborone West",       "Industrial production plant – Lot 22080",                       "LND 9/10/13 XI (54)",     "2024-08-07"),
    (4,  "BITC",  "J & I Holdings",                     "Gaborone West",       "Manufacture plastic bottles – Lot 51533",                       "LND 9/10/13 XII (9)",     "2024-12-13"),
    (5,  "BITC",  "Chitswana t/a Steel Galaxy",          "Gaborone/CBD",        "Commercial mixed-use – Lot 54364",                              "LND 9/10/13 XII (5)",     "2024-11-12"),
    (6,  "",      "Gaborone City Council",               "Gaborone",            "Solid Waste Separation Site – Lot 1070",                        "MG/7UI/20 X (17)",        "2024-07-25"),
    (7,  "",      "City of Francistown Council",         "Francistown",         "Regularisation of plots",                                       "MG/3U1/20 V (14)",        "2024-11-20"),
    (8,  "",      "City of Francistown Council",         "Francistown",         "Regularisation – SHHA Plot 4624 (Mkhiza)",                      "MG/3U1/20 V (15)",        "2024-11-20"),
    (9,  "",      "City of Francistown Council",         "Francistown",         "Regularisation – SHHA Plot 6084 (Mosweu)",                      "MG/3U1/20 (3)",           "2024-10-10"),
    (10, "",      "City of Francistown Council",         "Francistown",         "Regularisation – SHHA Plot 3025 (Estate Masike)",               "MG/3U1/20 V (17)",        "2024-12-10"),
    (11, "",      "Ghanzi District Council",             "Ghanzi",              "Civic allocation – Plot 3034 portion",                          "MG/10U1/9 IV (176)",      "2024-12-10"),
    (12, "",      "S/Phikwe Town Council",               "S/Phikwe",            "Various land applications",                                     "MG/4U1/21 II (12)",       "2025-12-21"),
    (13, "",      "Messidor Investments (Pty) Ltd",      "Gaborone",            "PPP – Ministry plot development in Government Enclave",         "LND 1/11/48 I (4)",       "2024-02-13"),
    (14, "",      "Mmadinare Multipurpose Cooperative",  "S/Phikwe",            "Surface rights – Borehole BH2215",                             "LND/9/12/27 II (92)",     "2024-09-16"),
    (15, "",      "Ministry of Environment & Tourism",   "Moremi Game Reserve", "Communication tower – WiFi routers on DWNP masts",             "LND/1/11/11 IV (85)",     "2024-09-11"),
    (16, "",      "Attorney General's Chambers",         "Lobatse",             "DPP Satellite Office – Lot 12088",                             "LND 1/11/9 I (26)",       "2024-08-02"),
    (17, "",      "Makalamabedi Farmers",                "Makalamabedi",        "Farm lease renewals",                                          "LND 8/7/32 XI (41)",      "2024-07-02"),
    (18, "",      "Ishamel Ratlhogo",                    "Francistown",         "Re-allocation of industrial plot",                             "LND/8/7/32 X (78)",       "2024-09-17"),
    (19, "",      "IKEA Botswana",                       "Gaborone",            "Development Covenant extension – Lot 73252",                   "LND/GAB/73252 TEMP (2)",  "2024-05-22"),
    (20, "",      "Ministry of Higher Education",        "Ghanzi",              "Reservation – Plot 1308 (Ghanzi Brigade Training Institute)",  "MG/10U1/9 V (2)",         "2025-03-06"),
    (21, "",      "S/Phikwe Town Council",               "S/Phikwe",            "SHHA Office – Plot 15226",                                     "MG/4U1/21 II (15)",       "2025-04-14"),
    (22, "",      "Jwaneng Town Council",                "Jwaneng",             "Civic allocation – Plots 9509, 9510, 2335, 4350",              "MG/8U1/12 II (109)",      "2025-04-30"),
    (23, "",      "Ministry of Transport",               "Jwaneng",             "Reservation – Plot 504",                                       "LND 1/11/6 II (62)",      "2025-07-09"),
    (24, "",      "Chobe District Council",              "Kasane",              "Conservation Nature Park – Plot 9316",                         "LA/2UI/2 V (32)",         "2025-07-15"),
    (25, "",      "Ministry of Water & Human Settlements","Mababe",             "Borehole surface rights & water treatment plant",              "LND 1/11/48 II (4)",      "2025-08-19"),
    (26, "",      "Kia Motors (Pty) Ltd",                "Gaborone",            "Licence renewal",                                              "LND 9/9/22 I (20)",       "2025-12-11"),
    (27, "",      "Chobe Land Board",                    "Kasane",              "Allocation – Plot 9537 (Kasane-Kazungula redevelopment)",       "LND 9/6/29 IV (44)",      "2025-12-11"),
    (28, "SPEDU", "Hi Qua (Pty) Ltd",                   "S/Phikwe",            "Change of business type – Plot 12531",                         "LND 1/11/46 VI (28)",     "2025-12-01"),
    (29, "BITC",  "Brangus (Pty) Ltd",                  "Gaborone",            "Allocation – Plot 51560",                                      "LND 9/10/13 XIII (1)",    "2025-12-17"),
    (30, "BITC",  "Shalakwe Hills (Pty) Ltd",           "Kasane",              "Allocation – Francistown resort land",                         "LND 9/10/13 XII (42)",    "2025-11-17"),
    (31, "",      "Estates Construction (Pty) Ltd",      "Gaborone",            "Licence renewal",                                              "SLC/01/11 IV (37)",       "2025-12-03"),
    (32, "SPEDU", "STAHLDORWIN (PTY) LTD",              "S/Phikwe",            "Industrial land allocation",                                   "LND 1/11/47/VIII (5)",    "2025-12-12"),
    (33, "",      "City of Francistown Council",         "Francistown",         "Regularisation – SHHA plots",                                  "MG/3U1/20 V (18)",        "2025-04-08"),
]
TENDERS_SEED = [
    (34, "DoL", "Francistown Industrial Tender", "Francistown", "Transfer of tender docs – MTC/MLWS/DOL/FTC/2207/31032021", "LND/1/2/10 VII (30)", "2025-10-23"),
    (35, "",    "CBD Tender",                    "Gaborone",    "Update on Tender DOL/002/2025-2026 – CBD Plots",           "DV/7UI/3 XVI (1)",    "2025-11-04"),
    (36, "",    "Jwaneng Church Enclave",         "Jwaneng",    "Consent to float advert – Civic & Community plots",        "LA/8U1/5 IV (66)",    "2025-09-12"),
    (37, "",    "Jwaneng CBD",                    "Jwaneng",    "Consent to advertise CBD layout plots",                    "LA/8U1/12 II (127)",  "2025-11-19"),
]
ADHOCS_SEED = [
    (1, "2025-06-25", "Folio 11", "New 2025 submission"),
    (2, "2025-08-11", "Folio 12", "Resubmission – 2024 backlog"),
    (3, "2025-08-26", "Folio 13", "Resubmission – 2024 backlog"),
    (4, "2025-08-26", "Folio 14", "Resubmission – 2024 backlog"),
    (5, "2025-08-29", "Folio 18", "New 2025 submission"),
    (6, "2025-12-30", "—",        "New 2025 submission"),
]
CONCESSIONS_SEED = [
    # ── GROUP A: Lease Renewals since 2022 ────────────────────────
    # A1: 13 Leases renewed & executed
    (1,  "Mababe Zokotshama Community Dev Trust",  "NG/41 (x4 incl. sub-leases)",   "Executed",      "2022-03-25", "Group A1 – Effective 1 Apr 2022, ends 31 Mar 2037"),
    (2,  "SKL Group of Companies",                 "NG28, NG48, CH3 (x5)",           "Executed",      "2024-05-24", "Group A1 – Effective 27 Jun 2023, ends 26 Jun 2038"),
    (3,  "Hollyhock (Pty) Ltd",                    "CH3 Ghoha & Nogatshaa (x2)",     "Executed",      "2024-10-01", "Group A1 – Effective 27 Jun 2023, ends 26 Jun 2038"),
    (4,  "Xomae Group",                            "NG28, NG48 (x4)",                "Executed",      "2025-08-14", "Group A1 – Effective 27 Jun 2023, ends 26 Jun 2038"),
    (5,  "Ta Shebube (Pty) Ltd",                   "KD3 Union's End (x1)",           "Executed",      "2025-10-23", "Group A1 – Effective 6 Feb 2024, ends 5 Feb 2039"),
    # A2: 5 Leases renewed & awaiting requisite documents
    (6,  "Gwezotshaa Community Trust",             "CT/11 Jacks/San/Kalahari (x1)",  "Pending",       "2024-02-06", "Group A2 – Approved 6 Feb 2024. Lease execution PENDING"),
    (7,  "Hunters Africa / Kwando Safaris",         "NG48 Nxai Pan, GH12 Tau Pan (x2)","Pending",     "2023-06-27", "Group A2 – Approved 27 Jun 2023 (3yr). Lease execution PENDING. Ends 26 Jun 2026"),
    (8,  "Ta Shebube (Pty) Ltd",                   "KD3 Rooiputs & Polentswa (x2)",  "Pending",       "2024-02-06", "Group A2 – Approved 6 Feb 2024. Awaiting LUMP/ToR docs"),
    (9,  "Xhauxhwatubi Dev Trust / Sabu Dawn",     "NG49 (x1)",                      "Pending",       "2024-02-06", "Group A2 – Approved 6 Feb 2024. Offer letter Apr 2024. Awaiting docs"),
    (10, "Nata Conservation Trust / Tlou Safaris", "CT5 (x1)",                       "Pending",       "2024-02-06", "Group A2 – Approved 6 Feb 2024. Offer letter Apr 2024. Awaiting docs"),
    (11, "Kgori Safaris (Pty) Ltd",                "NG43 Mankwe Camp (x1)",          "Pending",       "2024-02-06", "Group A2 – Approved 6 Feb 2024. Offer letter Apr 2024. Awaiting docs"),
    # A3: 10 Leases awaiting decision from MoLA
    (12, "IT Com Civil t/a Kwalate Safaris",        "NG28 Xakanaxa/Maqwee, CH3 Ihaha (x3)", "Awaiting MoLA", "2025-04-10", "Group A3 – Submitted to MoLA 10 Apr 2025. Approval PENDING"),
    (13, "Chobe Tours and Fishing Safaris",         "CH3 Chinamba Hills (x1)",        "Awaiting MoLA", "2025-04-10", "Group A3 – Submitted to MoLA 10 Apr 2025. Approval PENDING"),
    (14, "Kalahari & Okavango Wildlife Safaris",    "NG48 Kgama-kgama (x1)",          "Awaiting MoLA", "2025-04-10", "Group A3 – Submitted to MoLA 10 Apr 2025. Approval PENDING"),
    (15, "Bigfoot Tours (Pty) Ltd",                 "GH12 (x3), KW3 Khutse (x5)",    "Awaiting MoLA", "2025-04-10", "Group A3 – Submitted to MoLA 10 Apr 2025. Approval PENDING"),
    (16, "Destination South (Pty) Ltd",             "CT/1 (x1)",                      "Awaiting MoLA", "2023-05-01", "Group A3 – Presented to PS MET & MoLA Jan 2026. To be submitted to Minister"),
    # A4: 2 Leases approved for intention to renew
    (17, "Gametrackers / Orient-Express Safaris",   "CH3 CNP1 Savute Elephant Camp (x1)", "Approved",  "2025-09-01", "Group A4 – Approved 1 Sep 2025. Communicated to operator 15 Oct 2025"),
    (18, "Lloyd's Camp (Pty) Ltd",                  "CH3 CNP2 Savute Safari Lodge (x1)",  "Approved",  "2025-09-01", "Group A4 – Approved 1 Sep 2025. Communicated to operator 15 Oct 2025"),
    # A5: 2 Leases subject to inspection & recommendation
    (19, "Maraca Farming & Ranching (Pty) Ltd",     "GH/12 Great Tsau Hills Lodge (x1)",  "On Hold",   "",           "Group A5 – Lease extended 3 years until 2026. Awaiting inspection"),
    (20, "Chobe Holdings Limited",                  "CH/3 Chobe Game Lodge (x1)",          "On Hold",   "",           "Group A5 – Awaiting inspection and recommendation to MoLA"),
    # ── GROUP B: Addendum to Lease – Hunting ──────────────────────
    # B: 3 leases approved for addendum, awaiting revised LUMP
    (21, "Xhauxhwatubi Dev Trust / Sabu Dawn",      "NG49 (x1)",                      "Pending",       "2024-02-06", "Group B – Addendum approved. Awaiting revised LUMP submission"),
    (22, "Nata Conservation Trust / Tlou Safaris",  "CT5 (x1)",                       "Pending",       "2024-02-06", "Group B – Addendum approved. Awaiting revised LUMP submission"),
    (23, "Kgori Safaris (Pty) Ltd",                 "NG43 Mankwe Camp (x1)",          "Pending",       "2024-02-06", "Group B – Addendum approved. Awaiting revised LUMP submission"),
    # B: 1 lease awaiting MoLA decision on issuance & revised LUMP
    (24, "Destination South (Pty) Ltd",             "CT/1 (x1)",                      "Awaiting MoLA", "2023-05-01", "Group B – Awaiting MoLA decision on lease issuance & revised LUMP"),
    # ── GROUP C: New Leases (20) ───────────────────────────────────
    # C: 11 new 5-year leases issued Aug 2024
    (25, "Bruben (Pty) Ltd",                        "KD/4 KTP 1 Lot 5 (x1)",         "Executed",      "2024-08-01", "Group C – New 5-yr lease issued Aug 2024"),
    (26, "Lengau Wilderness",                        "KD/4 KTP 2 Lot 6 (x1)",         "Executed",      "2024-08-01", "Group C – New 5-yr lease issued Aug 2024"),
    (27, "Kekgomo Holdings",                         "KW/3 KHTS 1 Lot 1 (x1)",        "Executed",      "2024-08-01", "Group C – New 5-yr lease issued Aug 2024"),
    (28, "African Tastes t/a Reeca Travel",          "KD/4 KTP 4 Lot 8 (x1)",         "Executed",      "2024-08-01", "Group C – New 5-yr lease issued Aug 2024"),
    (29, "Raps Adventure Safaris",                   "KD/4 KTP 3 Lot 7 (x1)",         "Executed",      "2024-08-01", "Group C – New 5-yr lease issued Aug 2024"),
    (30, "Twenty3 Travel & Tours",                   "KD/4 KTP 9 Lot 13 (x1)",        "Executed",      "2024-08-01", "Group C – New 5-yr lease issued Aug 2024"),
    (31, "La Phems Camps & Resort",                  "GH/12 CKGR 2 Lot 2 (x1)",       "Executed",      "2024-08-01", "Group C – New 5-yr lease issued Aug 2024"),
    (32, "Star Point (Pty) Ltd",                     "GH/12 CKGR 3 Lot 3 (x1)",       "Executed",      "2024-08-01", "Group C – New 5-yr lease issued Aug 2024"),
    (33, "Dwayne Tours & Safaris",                   "GH/12 CKGR 4 Lot 4 (x1)",       "Executed",      "2024-08-01", "Group C – New 5-yr lease issued Aug 2024"),
    (34, "Senior Mobile Safaris",                    "KD/4 KTP 7 Lot 11 (x1)",        "Executed",      "2024-08-01", "Group C – New 5-yr lease issued Aug 2024"),
    (35, "Vincent Excellent Transport",              "KD/4 KTP 5 Lot 9 (x1)",         "Executed",      "2024-08-01", "Group C – New 5-yr lease issued Aug 2024"),
    # C: 1 new 5-year lease awaiting MoLA decision
    (36, "Tropical Tours and Safaris (Pty) Ltd",     "KD/4 KTP Site 3 & 4 (x1)",      "Awaiting MoLA", "2025-05-28", "Group C – Submitted to MoLA 28 May 2025. Feb 2025 decision pending"),
    # C: 2 new 5-year leases for Multi-Year Special Elephant Hunting
    (37, "Quadrant Holdings (Pty) Ltd",              "NG/47 (x1)",                     "Executed",      "2024-06-01", "Group C – New 5-yr elephant hunting lease, Jun 2024"),
    (38, "Bottle Pan Safaris (Pty) Ltd",             "CT/2 (x1)",                      "Executed",      "2024-10-01", "Group C – New 5-yr elephant hunting lease, Oct 2024"),
    # C: 1 new 15-year lease awaiting tender award decision from MoLA
    (39, "Sewelo & Modi Property Limited",           "NG42 (x1)",                      "Awaiting MoLA", "2025-05-01", "Group C – 15-yr lease. Awaiting MoLA tender award decision. May 2025"),
    # C: 4 community trusts awaiting documentation
    (40, "Itanghoo Community Trust",                 "GH/12 CKGR Qwee Campsite (x1)", "Pending",       "2024-02-01", "Group C – Awarded Feb 2024. Awaiting LUMP/ToR/Tech & Fin docs"),
    (41, "Ngande Community Conservation Trust",      "NG/48 Site 1, 2 & 3 (x1)",      "Pending",       "2024-02-01", "Group C – Awarded Feb 2024. Awaiting LUMP/ToR/Tech & Fin docs"),
    (42, "Kuahanghoo Community Trust",               "KW/3 Mabuakolobe & Moreswe (x1)","Pending",      "2024-02-01", "Group C – Awarded Feb 2024. Awaiting LUMP/ToR/Tech & Fin docs"),
    (43, "PALEKA Community Trust",                   "CH/3 CNP Ngoma Centre (x1)",     "Pending",       "2024-12-01", "Group C – Awarded Dec 2024. Awaiting LUMP/ToR/Tech & Fin docs"),
    # C: 1 campsite pending regularization submission to MoLA
    (44, "Hollyhock (Pty) Ltd",                      "CH/3 CNP Kabunga Pan (x1)",      "Pending",       "",           "Group C – Pending submission to MoLA for regularization. Date TBD"),
    # ── GROUP D: Compliance & Regularization ──────────────────────
    (45, "Abercrombie & Kent (Pty) Ltd",             "CH/4 Chobe Chilwero (x1)",       "On Hold",       "",           "Group D – 50-yr lease via Chobe Land Board. Subject to inspection for regularization"),
    (46, "MOLEMA Trust",                             "CT/29-39 MR Game Farm (x1)",     "On Hold",       "",           "Group D – Subject to compliance inspection"),
    # ── GROUP E: Vacant Concessions for Tender ────────────────────
    (47, "VACANT",                                   "NG/52 Tsoe site",                "On Hold",       "2023-01-01", "Group E – Submitted to BTO for tender 2023"),
    (48, "VACANT",                                   "KD/4 KTP Marie Se Draai",        "On Hold",       "2023-01-01", "Group E – Submitted to BTO for tender 2023"),
    (49, "VACANT",                                   "KD/4 KTP Mabuasehube",           "On Hold",       "2023-01-01", "Group E – Submitted to BTO for tender 2023"),
    (50, "VACANT",                                   "GH/12 Kalahari Plains Camp",     "On Hold",       "2025-04-01", "Group E – Submitted to BTO for tender Apr 2025"),
    (51, "VACANT",                                   "CT/3 Domtshetshuu Camp/Lodge",   "On Hold",       "2025-04-01", "Group E – Submitted to BTO for tender Apr 2025"),
    (52, "VACANT",                                   "CT/3 Tamafupa Camp/Lodge",       "On Hold",       "2025-04-01", "Group E – Submitted to BTO for tender Apr 2025"),
    (53, "VACANT",                                   "CT/3 Ngwasha Camp/Lodge",        "On Hold",       "2025-04-01", "Group E – Submitted to BTO for tender Apr 2025"),
]
STATUSES = ["Pending", "Awaiting MoLA", "Approved", "Rejected", "Executed", "On Hold"]


def get_conn(): return sqlite3.connect(DB_PATH)

def init_db():
    conn = get_conn(); c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS direct_allocations (
        id INTEGER PRIMARY KEY, seq INTEGER, agency TEXT, applicant TEXT,
        location TEXT, project TEXT, ref TEXT, submitted TEXT,
        status TEXT DEFAULT 'Pending', notes TEXT DEFAULT '', resolved_date TEXT DEFAULT '')""")
    c.execute("""CREATE TABLE IF NOT EXISTS tenders (
        id INTEGER PRIMARY KEY, seq INTEGER, agency TEXT, description TEXT,
        location TEXT, project TEXT, ref TEXT, submitted TEXT,
        status TEXT DEFAULT 'Pending', notes TEXT DEFAULT '', resolved_date TEXT DEFAULT '')""")
    c.execute("""CREATE TABLE IF NOT EXISTS adhocs (
        id INTEGER PRIMARY KEY, submitted TEXT, folio TEXT, type TEXT,
        status TEXT DEFAULT 'Pending', notes TEXT DEFAULT '', resolved_date TEXT DEFAULT '')""")
    c.execute("""CREATE TABLE IF NOT EXISTS concessions (
        id INTEGER PRIMARY KEY, operator TEXT, area TEXT,
        status TEXT DEFAULT 'Pending', date TEXT, notes TEXT DEFAULT '')""")
    c.execute("""CREATE TABLE IF NOT EXISTS audit_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT, table_name TEXT, record_id INTEGER,
        field TEXT, old_value TEXT, new_value TEXT, changed_at TEXT, changed_by TEXT)""")
    if c.execute("SELECT COUNT(*) FROM direct_allocations").fetchone()[0] == 0:
        for r in DIRECT_ALLOCATIONS_SEED:
            c.execute("INSERT INTO direct_allocations (seq,agency,applicant,location,project,ref,submitted) VALUES (?,?,?,?,?,?,?)", r)
    if c.execute("SELECT COUNT(*) FROM tenders").fetchone()[0] == 0:
        for r in TENDERS_SEED:
            c.execute("INSERT INTO tenders (seq,agency,description,location,project,ref,submitted) VALUES (?,?,?,?,?,?,?)", r)
    if c.execute("SELECT COUNT(*) FROM adhocs").fetchone()[0] == 0:
        for r in ADHOCS_SEED:
            c.execute("INSERT INTO adhocs (id,submitted,folio,type) VALUES (?,?,?,?)", r)
    # Force-reseed concessions if count is less than full dataset (53 records)
    existing = c.execute("SELECT COUNT(*) FROM concessions").fetchone()[0]
    if existing < len(CONCESSIONS_SEED):
        c.execute("DELETE FROM concessions")
        for r in CONCESSIONS_SEED:
            c.execute("INSERT INTO concessions (id,operator,area,status,date,notes) VALUES (?,?,?,?,?,?)", r)
    conn.commit(); conn.close()

def log_change(table, rid, field, old, new, user):
    conn = get_conn()
    conn.execute("INSERT INTO audit_log (table_name,record_id,field,old_value,new_value,changed_at,changed_by) VALUES (?,?,?,?,?,?,?)",
                 (table, rid, field, str(old), str(new), datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), user))
    conn.commit(); conn.close()

def days_pending(date_str):
    try: return (datetime.date.today() - datetime.date.fromisoformat(date_str)).days
    except: return "—"


# ═══════════════════════════════════════════════════════════════════
#  COLOUR PALETTE  (dark theme)
# ═══════════════════════════════════════════════════════════════════
C = {
    "bg":        "#0f1117",
    "white":     "#1a1d27",
    "sidebar":   "#1A2B4A",
    "sidebar_h": "#243860",
    "accent":    "#3b82f6",
    "accent2":   "#1976D2",
    "green":     "#10b981",
    "red":       "#ef4444",
    "amber":     "#f59e0b",
    "blue":      "#3b82f6",
    "text":      "#e2e8f0",
    "sub":       "#94a3b8",
    "border":    "#2d3148",
    "pill_g":    "#152d1f",
    "pill_r":    "#2d1515",
    "pill_b":    "#172040",
    "pill_a":    "#2d2415",
    "row_alt":   "#151825",
}


# ═══════════════════════════════════════════════════════════════════
#  LOGIN WINDOW
# ═══════════════════════════════════════════════════════════════════
class LoginWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("MoLA System — Sign In")
        self.configure(bg=C["sidebar"])
        self.geometry("460x560")
        self.resizable(False, False)
        self.result_user = None
        self._build()
        self.eval('tk::PlaceWindow . center')

    def _build(self):
        # Top accent strip
        tk.Frame(self, bg=C["accent2"], height=5).pack(fill="x")

        # Logo area
        logo_frame = tk.Frame(self, bg=C["sidebar"], pady=40)
        logo_frame.pack(fill="x")

        # Coat of arms placeholder — coloured shield
        shield = tk.Canvas(logo_frame, width=64, height=64,
                           bg=C["sidebar"], highlightthickness=0)
        shield.pack()
        shield.create_rectangle(8, 4, 56, 52, fill=C["accent2"], outline="")
        shield.create_polygon(8, 52, 32, 64, 56, 52, fill=C["accent"], outline="")
        shield.create_text(32, 28, text="BW", fill="white",
                           font=("Georgia", 16, "bold"))

        tk.Label(logo_frame, text="Republic of Botswana",
                 bg=C["sidebar"], fg="#90CAF9",
                 font=("Georgia", 10)).pack(pady=(10, 2))
        tk.Label(logo_frame, text="Department of Lands",
                 bg=C["sidebar"], fg="white",
                 font=("Georgia", 14, "bold")).pack()
        tk.Label(logo_frame, text="Submissions Management System",
                 bg=C["sidebar"], fg="#78909C",
                 font=("Georgia", 9)).pack(pady=(4, 0))

        # Card
        card = tk.Frame(self, bg=C["white"], padx=40, pady=32)
        card.pack(fill="x", padx=32, pady=(0, 32))

        tk.Label(card, text="Sign in to continue", bg=C["white"], fg=C["sub"],
                 font=("Helvetica", 10)).pack(anchor="w", pady=(0, 20))

        # Username
        tk.Label(card, text="USERNAME", bg=C["white"], fg=C["sub"],
                 font=("Helvetica", 8, "bold")).pack(anchor="w")
        self._user_var = tk.StringVar()
        user_entry = tk.Entry(card, textvariable=self._user_var,
                              font=("Helvetica", 11), bg=C["bg"],
                              fg=C["text"], relief="flat",
                              insertbackground=C["accent"])
        user_entry.pack(fill="x", ipady=8, pady=(4, 16))
        tk.Frame(card, bg=C["border"], height=1).pack(fill="x", pady=(0, 16))

        # Password
        tk.Label(card, text="PASSWORD", bg=C["white"], fg=C["sub"],
                 font=("Helvetica", 8, "bold")).pack(anchor="w")
        self._pass_var = tk.StringVar()
        pass_entry = tk.Entry(card, textvariable=self._pass_var, show="●",
                              font=("Helvetica", 11), bg=C["bg"],
                              fg=C["text"], relief="flat",
                              insertbackground=C["accent"])
        pass_entry.pack(fill="x", ipady=8, pady=(4, 4))
        tk.Frame(card, bg=C["border"], height=1).pack(fill="x", pady=(0, 4))

        self._err_label = tk.Label(card, text="", bg=C["white"],
                                   fg=C["red"], font=("Helvetica", 9))
        self._err_label.pack(anchor="w", pady=(4, 16))

        # Login button
        btn = tk.Button(card, text="SIGN IN", bg=C["accent"], fg="white",
                        font=("Helvetica", 10, "bold"), relief="flat",
                        cursor="hand2", pady=10, command=self._login)
        btn.pack(fill="x")
        btn.bind("<Enter>", lambda e: btn.configure(bg=C["accent2"]))
        btn.bind("<Leave>", lambda e: btn.configure(bg=C["accent"]))

        user_entry.bind("<Return>", lambda e: pass_entry.focus())
        pass_entry.bind("<Return>", lambda e: self._login())
        user_entry.focus()

        # Footer
        tk.Label(self, text="Authorised users only  •  All access is logged",
                 bg=C["sidebar"], fg="#546E7A",
                 font=("Helvetica", 8)).pack(pady=(0, 16))

    def _login(self):
        username = self._user_var.get().strip().lower()
        password = self._pass_var.get()
        user = USERS.get(username)
        if user and user["hash"] == _h(password):
            self.result_user = {"username": username, **user}
            self.destroy()
        else:
            self._err_label.configure(text="Invalid username or password.")
            self._pass_var.set("")


# ═══════════════════════════════════════════════════════════════════
#  MAIN SYSTEM
# ═══════════════════════════════════════════════════════════════════
class MoLASystem(tk.Tk):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.title("MoLA Submissions Management System")
        self.configure(bg=C["bg"])
        self.geometry("1380x880")
        self.minsize(1100, 680)
        self._active_nav = tk.StringVar(value="visuals")
        self._setup_styles()
        self._build()

    # ── Styles ────────────────────────────────────────────────────
    def _setup_styles(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure("System.TNotebook", background=C["bg"], borderwidth=0)
        s.configure("Treeview",
                    background=C["white"], fieldbackground=C["white"],
                    foreground=C["text"], rowheight=32, borderwidth=0,
                    font=("Helvetica", 9))
        s.configure("Treeview.Heading",
                    background=C["bg"], foreground=C["accent"],
                    font=("Helvetica", 9, "bold"), relief="flat",
                    borderwidth=0)
        s.map("Treeview",
              background=[("selected", C["accent"])],
              foreground=[("selected", "white")])
        s.configure("TScrollbar", background=C["border"],
                    troughcolor=C["bg"], borderwidth=0, arrowsize=0)

    # ── Shell ─────────────────────────────────────────────────────
    def _build(self):
        outer = tk.Frame(self, bg=C["bg"])
        outer.pack(fill="both", expand=True)

        # ── Sidebar ──
        self._sidebar = tk.Frame(outer, bg=C["sidebar"], width=220)
        self._sidebar.pack(side="left", fill="y")
        self._sidebar.pack_propagate(False)
        self._build_sidebar()

        # ── Main area ──
        main = tk.Frame(outer, bg=C["bg"])
        main.pack(side="left", fill="both", expand=True)

        # Topbar
        self._topbar = tk.Frame(main, bg=C["white"], height=60)
        self._topbar.pack(fill="x")
        self._topbar.pack_propagate(False)
        self._build_topbar()

        # KPI strip
        self._kpi_outer = tk.Frame(main, bg=C["bg"], pady=16)
        self._kpi_outer.pack(fill="x", padx=24)
        self._build_kpis("visuals")

        # Content area (swapped by nav)
        self._content = tk.Frame(main, bg=C["bg"])
        self._content.pack(fill="both", expand=True, padx=24, pady=(0, 16))

        self._show_section("visuals")

    def _build_sidebar(self):
        # Branding
        brand = tk.Frame(self._sidebar, bg=C["sidebar"], pady=24)
        brand.pack(fill="x")
        tk.Label(brand, text="DoL", bg=C["sidebar"], fg="white",
                 font=("Georgia", 20, "bold")).pack()
        tk.Label(brand, text="Department of Lands", bg=C["sidebar"], fg="#78909C",
                 font=("Helvetica", 8)).pack()

        tk.Frame(self._sidebar, bg=C["sidebar_h"], height=1).pack(fill="x", padx=16, pady=8)

        # Nav items
        nav_items = [
            ("visuals",      "Visuals"),
            ("allocations",  "Direct Allocations"),
            ("tenders",      "Tenders"),
            ("adhocs",       "ADHOCs"),
            ("concessions",  "Concessions"),
            ("audit",        "Audit Log"),
        ]
        self._nav_buttons = {}
        for key, label in nav_items:
            btn = tk.Button(self._sidebar, text=f"  {label}",
                            bg=C["sidebar"], fg="#B0BEC5",
                            font=("Helvetica", 10), relief="flat",
                            anchor="w", padx=20, pady=10, cursor="hand2",
                            command=lambda k=key: self._show_section(k))
            btn.pack(fill="x")
            btn.bind("<Enter>", lambda e, b=btn: b.configure(bg=C["sidebar_h"], fg="white")
                     if self._active_nav.get() != b._nav_key else None)
            btn.bind("<Leave>", lambda e, b=btn, k=key:
                     b.configure(bg=C["sidebar"] if self._active_nav.get() != k else C["accent"],
                                 fg="#B0BEC5" if self._active_nav.get() != k else "white"))
            btn._nav_key = key
            self._nav_buttons[key] = btn

        # Spacer + user card
        tk.Frame(self._sidebar, bg=C["sidebar"]).pack(fill="both", expand=True)
        tk.Frame(self._sidebar, bg=C["sidebar_h"], height=1).pack(fill="x", padx=16)
        user_card = tk.Frame(self._sidebar, bg=C["sidebar"], pady=16)
        user_card.pack(fill="x")
        tk.Label(user_card, text=self.user["display"], bg=C["sidebar"], fg="white",
                 font=("Helvetica", 10, "bold")).pack()
        tk.Label(user_card, text=self.user["role"], bg=C["sidebar"], fg="#78909C",
                 font=("Helvetica", 8)).pack()
        tk.Button(user_card, text="Sign Out", bg=C["sidebar"], fg="#EF9A9A",
                  font=("Helvetica", 8), relief="flat", cursor="hand2",
                  command=self._sign_out).pack(pady=(8, 0))

    def _build_topbar(self):
        tk.Label(self._topbar, text="Department of Lands",
                 bg=C["white"], fg=C["text"],
                 font=("Georgia", 13, "bold")).pack(side="left", padx=24, pady=16)
        tk.Label(self._topbar, text="|", bg=C["white"], fg=C["border"],
                 font=("Helvetica", 14)).pack(side="left")
        self._section_label = tk.Label(self._topbar, text="Direct Allocations",
                                        bg=C["white"], fg=C["sub"],
                                        font=("Helvetica", 11))
        self._section_label.pack(side="left", padx=12)

        now = datetime.date.today().strftime("%d %B %Y")
        tk.Label(self._topbar, text=now, bg=C["white"], fg=C["sub"],
                 font=("Helvetica", 9)).pack(side="right", padx=24)

    def _show_section(self, key):
        self._active_nav.set(key)
        labels = {"visuals": "Visuals", "allocations": "Direct Allocations", "tenders": "Tenders",
                  "adhocs": "ADHOCs", "concessions": "Concessions", "audit": "Audit Log"}
        self._section_label.configure(text=labels.get(key, ""))
        for k, btn in self._nav_buttons.items():
            if k == key:
                btn.configure(bg=C["accent"], fg="white")
            else:
                btn.configure(bg=C["sidebar"], fg="#B0BEC5")

        # Rebuild KPIs for this section only
        self._build_kpis(key)

        for w in self._content.winfo_children():
            w.destroy()

        builders = {
            "visuals":     self._section_visuals,
            "allocations": self._section_allocations,
            "tenders":     self._section_tenders,
            "adhocs":      self._section_adhocs,
            "concessions": self._section_concessions,
            "audit":       self._section_audit,
        }
        builders[key](self._content)

    def _sign_out(self):
        self.destroy()
        main()

    # ── KPI Bar ───────────────────────────────────────────────────
    def _build_kpis(self, section_key="allocations"):
        for w in self._kpi_outer.winfo_children():
            w.destroy()

        section_map = {
            "allocations": ("Direct Allocations", "direct_allocations"),
            "tenders":     ("Tenders",            "tenders"),
            "adhocs":      ("ADHOCs",             "adhocs"),
            "concessions": ("Concessions",        "concessions"),
        }

        # For audit and visuals tabs, show nothing
        if section_key not in section_map:
            return

        group_label, tbl = section_map[section_key]
        conn = get_conn(); c = conn.cursor()
        pend   = c.execute(f"SELECT COUNT(*) FROM {tbl} WHERE status='Pending'").fetchone()[0]
        await_ = c.execute(f"SELECT COUNT(*) FROM {tbl} WHERE status='Awaiting MoLA'").fetchone()[0]
        if tbl == "concessions":
            appr = c.execute(f"SELECT COUNT(*) FROM {tbl} WHERE status IN ('Approved','Executed')").fetchone()[0]
            total = c.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()[0]
        else:
            appr  = c.execute(f"SELECT COUNT(*) FROM {tbl} WHERE status='Approved'").fetchone()[0]
            total = c.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()[0]
        conn.close()

        # Section title label on the left
        tk.Label(self._kpi_outer, text=group_label,
                 bg=C["bg"], fg=C["text"],
                 font=("Helvetica", 11, "bold")).pack(side="left", padx=(0, 20))

        for val, lbl, fg, pill in [
            (str(pend),   "Pending",       C["red"],   C["pill_r"]),
            (str(await_), "Awaiting MoLA", C["blue"],  C["pill_b"]),
            (str(appr),   "Approved",      C["green"], C["pill_g"]),
            (str(total),  "Total",         C["sub"],   C["border"]),
        ]:
            card = tk.Frame(self._kpi_outer, bg=C["white"], padx=20, pady=8)
            card.pack(side="left", padx=(0, 12), fill="y")
            pill_f = tk.Frame(card, bg=pill, padx=12, pady=4)
            pill_f.pack()
            tk.Label(pill_f, text=val, bg=pill, fg=fg,
                     font=("Helvetica", 22, "bold")).pack()
            tk.Label(card, text=lbl, bg=C["white"], fg=C["sub"],
                     font=("Helvetica", 8)).pack(pady=(4, 0))

    # ── Shared table builder ──────────────────────────────────────
    def _make_table(self, parent, cols, widths):
        frame = tk.Frame(parent, bg=C["white"], relief="flat")
        frame.pack(fill="both", expand=True)

        tree = ttk.Treeview(frame, columns=cols, show="headings", selectmode="browse")
        vsb  = ttk.Scrollbar(frame, orient="vertical",   command=tree.yview)
        hsb  = ttk.Scrollbar(frame, orient="horizontal",  command=tree.xview)
        tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        for col, width in zip(cols, widths):
            tree.heading(col, text=col)
            tree.column(col, width=width, minwidth=50, anchor="w")

        tree.tag_configure("odd",  background=C["white"])
        tree.tag_configure("even", background=C["row_alt"])
        tree.tag_configure("red",  background=C["pill_r"], foreground=C["red"])
        tree.tag_configure("grn",  background=C["pill_g"], foreground=C["green"])
        tree.tag_configure("blu",  background=C["pill_b"], foreground=C["blue"])
        tree.tag_configure("amb",  background=C["pill_a"], foreground=C["amber"])
        tree.tag_configure("gry",  background=C["border"], foreground=C["sub"])

        vsb.pack(side="right",  fill="y")
        hsb.pack(side="bottom", fill="x")
        tree.pack(fill="both",  expand=True)
        return tree

    def _status_tag(self, status, i):
        return {"Pending": "red", "Awaiting MoLA": "blu",
                "Approved": "grn", "Executed": "grn",
                "Rejected": "gry", "On Hold": "amb"
                }.get(status, "odd" if i % 2 == 0 else "even")

    # ── Permission helper ─────────────────────────────────────────
    def _can_edit(self, tab_key):
        """Returns True if the logged-in user can edit the given tab."""
        tabs = self.user.get("tabs", [])
        return tabs == "all" or tab_key in tabs

    # ── Section header with search + edit + add buttons ─────────
    def _section_header(self, parent, title, on_edit, search_var=None,
                        on_search=None, tab_key=None, on_add=None):
        bar = tk.Frame(parent, bg=C["bg"], pady=8)
        bar.pack(fill="x")

        tk.Label(bar, text=title, bg=C["bg"], fg=C["text"],
                 font=("Georgia", 13, "bold")).pack(side="left")

        ctrl = tk.Frame(bar, bg=C["bg"])
        ctrl.pack(side="right")

        if search_var is not None:
            tk.Label(ctrl, text="Search:", bg=C["bg"], fg=C["sub"],
                     font=("Helvetica", 9)).pack(side="left", padx=(0, 4))
            e = tk.Entry(ctrl, textvariable=search_var, bg=C["white"],
                         fg=C["text"], relief="flat", font=("Helvetica", 9),
                         width=26, insertbackground=C["accent"],
                         highlightthickness=1, highlightbackground=C["border"],
                         highlightcolor=C["accent"])
            e.pack(side="left", ipady=5, padx=(0, 8))
            e.bind("<KeyRelease>", lambda _: on_search())
            tk.Button(ctrl, text="✕", bg=C["bg"], fg=C["sub"], relief="flat",
                      cursor="hand2", font=("Helvetica", 9),
                      command=lambda: (search_var.set(""), on_search())).pack(side="left", padx=(0, 12))

        can_edit = self._can_edit(tab_key) if tab_key else True
        if can_edit:
            if on_add:
                ab = tk.Button(ctrl, text="  + Add New  ",
                               bg=C["green"], fg="white",
                               font=("Helvetica", 9, "bold"), relief="flat",
                               cursor="hand2", pady=5, padx=8, command=on_add)
                ab.pack(side="left", padx=(0, 8))
                ab.bind("<Enter>", lambda e: ab.configure(bg="#0d9e6e"))
                ab.bind("<Leave>", lambda e: ab.configure(bg=C["green"]))
            btn = tk.Button(ctrl, text="  Edit Selected  ",
                            bg=C["accent"], fg="white",
                            font=("Helvetica", 9, "bold"), relief="flat",
                            cursor="hand2", pady=5, padx=8, command=on_edit)
            btn.pack(side="left")
            btn.bind("<Enter>", lambda e: btn.configure(bg=C["accent2"]))
            btn.bind("<Leave>", lambda e: btn.configure(bg=C["accent"]))
        else:
            tk.Label(ctrl, text="🔒  View Only",
                     bg=C["bg"], fg=C["sub"],
                     font=("Helvetica", 9, "italic")).pack(side="left")

    # ── Edit popup ────────────────────────────────────────────────
    def _edit_popup(self, table, record_id, cur_status, cur_notes, on_save):
        win = tk.Toplevel(self)
        win.title("Update Record")
        win.configure(bg=C["white"])
        win.resizable(False, False)
        win.grab_set()

        tk.Frame(win, bg=C["accent"], height=4).pack(fill="x")

        inner = tk.Frame(win, bg=C["white"], padx=32, pady=24)
        inner.pack(fill="both")

        tk.Label(inner, text="Update Record", bg=C["white"], fg=C["text"],
                 font=("Georgia", 13, "bold")).grid(row=0, column=0, columnspan=2,
                                                    pady=(0, 20), sticky="w")

        tk.Label(inner, text="STATUS", bg=C["white"], fg=C["sub"],
                 font=("Helvetica", 8, "bold")).grid(row=1, column=0, sticky="w", pady=(0, 4))
        sv = tk.StringVar(value=cur_status)
        combo = ttk.Combobox(inner, textvariable=sv, values=STATUSES,
                             state="readonly", width=26, font=("Helvetica", 10))
        combo.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(0, 16))

        tk.Label(inner, text="NOTES", bg=C["white"], fg=C["sub"],
                 font=("Helvetica", 8, "bold")).grid(row=3, column=0, sticky="w", pady=(0, 4))
        notes = tk.Text(inner, width=42, height=5, bg=C["bg"], fg=C["text"],
                        font=("Helvetica", 10), relief="flat",
                        insertbackground=C["accent"], padx=8, pady=8,
                        highlightthickness=1, highlightbackground=C["border"])
        notes.insert("1.0", cur_notes)
        notes.grid(row=4, column=0, columnspan=2, pady=(0, 20))

        def save():
            new_s = sv.get()
            new_n = notes.get("1.0", "end").strip()
            resolved = datetime.date.today().isoformat() if new_s == "Approved" else ""
            conn = get_conn()
            old = conn.execute(f"SELECT status, notes FROM {table} WHERE id=?",
                               (record_id,)).fetchone()
            if old:
                if old[0] != new_s:
                    log_change(table, record_id, "status", old[0], new_s, self.user["display"])
                if old[1] != new_n:
                    log_change(table, record_id, "notes", old[1], new_n, self.user["display"])
            conn.execute(f"UPDATE {table} SET status=?, notes=?, resolved_date=? WHERE id=?",
                         (new_s, new_n, resolved, record_id))
            conn.commit(); conn.close()
            win.destroy()
            on_save()
            self._build_kpis(self._active_nav.get())

        def delete_record():
            if messagebox.askyesno("Confirm Delete",
                "Are you sure you want to permanently delete this record?\nThis cannot be undone."):
                conn = get_conn()
                old_row = conn.execute(f"SELECT status FROM {table} WHERE id=?", (record_id,)).fetchone()
                if old_row:
                    log_change(table, record_id, "DELETED", old_row[0], "—", self.user["display"])
                conn.execute(f"DELETE FROM {table} WHERE id=?", (record_id,))
                conn.commit(); conn.close()
                win.destroy()
                on_save()
                self._build_kpis(self._active_nav.get())

        btns = tk.Frame(inner, bg=C["white"])
        btns.grid(row=5, column=0, columnspan=2, sticky="e")
        db = tk.Button(btns, text="Delete", bg=C["pill_r"], fg=C["red"],
                       relief="flat", cursor="hand2", font=("Helvetica", 9),
                       padx=12, pady=5, command=delete_record)
        db.pack(side="left", padx=(0, 20))
        db.bind("<Enter>", lambda e: db.configure(bg=C["red"], fg="white"))
        db.bind("<Leave>", lambda e: db.configure(bg=C["pill_r"], fg=C["red"]))
        tk.Button(btns, text="Cancel", bg=C["bg"], fg=C["sub"],
                  relief="flat", cursor="hand2", font=("Helvetica", 9),
                  padx=12, pady=5, command=win.destroy).pack(side="left", padx=(0, 8))
        sb = tk.Button(btns, text="Save Changes", bg=C["accent"], fg="white",
                       relief="flat", cursor="hand2", font=("Helvetica", 9, "bold"),
                       padx=12, pady=5, command=save)
        sb.pack(side="left")
        sb.bind("<Enter>", lambda e: sb.configure(bg=C["accent2"]))
        sb.bind("<Leave>", lambda e: sb.configure(bg=C["accent"]))

    # ── DIRECT ALLOCATIONS ────────────────────────────────────────
    # ── ADD NEW RECORD POPUPS ─────────────────────────────────────

    def _field(self, parent, label, row, widget_type="entry", values=None, height=3):
        """Helper: renders a label + input field in a grid parent. Returns the variable/widget."""
        tk.Label(parent, text=label, bg=C["white"], fg=C["sub"],
                 font=("Helvetica", 8, "bold")).grid(row=row, column=0, sticky="w", pady=(8,2), padx=(0,12))
        if widget_type == "combo":
            var = tk.StringVar()
            w = ttk.Combobox(parent, textvariable=var, values=values,
                             state="readonly", width=34, font=("Helvetica", 10))
            w.grid(row=row, column=1, sticky="ew", pady=(8,2))
            return var
        elif widget_type == "text":
            w = tk.Text(parent, width=36, height=height, bg=C["bg"], fg=C["text"],
                        font=("Helvetica", 10), relief="flat", padx=8, pady=6,
                        insertbackground=C["accent"],
                        highlightthickness=1, highlightbackground=C["border"])
            w.grid(row=row, column=1, sticky="ew", pady=(8,2))
            return w
        else:
            var = tk.StringVar()
            w = tk.Entry(parent, textvariable=var, bg=C["bg"], fg=C["text"],
                         font=("Helvetica", 10), relief="flat", insertbackground=C["accent"],
                         highlightthickness=1, highlightbackground=C["border"],
                         highlightcolor=C["accent"])
            w.grid(row=row, column=1, sticky="ew", ipady=6, pady=(8,2))
            return var

    def _add_popup_base(self, title):
        """Create and return a base popup window."""
        win = tk.Toplevel(self)
        win.title(title)
        win.configure(bg=C["white"])
        win.resizable(False, False)
        win.grab_set()
        tk.Frame(win, bg=C["green"], height=4).pack(fill="x")
        inner = tk.Frame(win, bg=C["white"], padx=32, pady=24)
        inner.pack(fill="both")
        inner.columnconfigure(1, weight=1)
        tk.Label(inner, text=title, bg=C["white"], fg=C["text"],
                 font=("Georgia", 13, "bold")).grid(row=0, column=0, columnspan=2,
                                                     pady=(0,16), sticky="w")
        return win, inner

    def _add_save_cancel(self, parent, win, row, on_save_fn):
        """Add Save/Cancel buttons at the bottom of a popup."""
        btns = tk.Frame(parent, bg=C["white"])
        btns.grid(row=row, column=0, columnspan=2, sticky="e", pady=(16,0))
        tk.Button(btns, text="Cancel", bg=C["bg"], fg=C["sub"], relief="flat",
                  cursor="hand2", font=("Helvetica", 9), padx=12, pady=5,
                  command=win.destroy).pack(side="left", padx=(0,8))
        sb = tk.Button(btns, text="  Save Record  ", bg=C["green"], fg="white",
                       relief="flat", cursor="hand2",
                       font=("Helvetica", 9, "bold"), padx=12, pady=5,
                       command=on_save_fn)
        sb.pack(side="left")
        sb.bind("<Enter>", lambda e: sb.configure(bg="#0d9e6e"))
        sb.bind("<Leave>", lambda e: sb.configure(bg=C["green"]))

    def _add_allocation(self, on_done):
        win, inner = self._add_popup_base("Add New Direct Allocation")
        seq     = self._field(inner, "SEQ #",          1)
        agency  = self._field(inner, "Agency",         2)
        applic  = self._field(inner, "Applicant",      3)
        loc     = self._field(inner, "Location",       4)
        proj    = self._field(inner, "Project Summary",5, "text", height=3)
        ref     = self._field(inner, "Ref #",          6)
        subm    = self._field(inner, "Submitted (YYYY-MM-DD)", 7)
        status  = self._field(inner, "Status",         8, "combo", STATUSES)
        notes   = self._field(inner, "Notes",          9, "text", height=2)
        status.set("Pending")
        err = tk.Label(inner, text="", bg=C["white"], fg=C["red"], font=("Helvetica", 8))
        err.grid(row=10, column=0, columnspan=2, sticky="w")
        def save():
            a, ap, l = applic.get().strip(), applic.get().strip(), loc.get().strip()
            if not applic.get().strip():
                err.configure(text="Applicant is required."); return
            conn = get_conn()
            conn.execute("""INSERT INTO direct_allocations
                (seq,agency,applicant,location,project,ref,submitted,status,notes)
                VALUES (?,?,?,?,?,?,?,?,?)""",
                (seq.get().strip(), agency.get().strip(), applic.get().strip(),
                 loc.get().strip(), proj.get("1.0","end").strip(),
                 ref.get().strip(), subm.get().strip() or datetime.date.today().isoformat(),
                 status.get(), notes.get("1.0","end").strip()))
            conn.commit(); conn.close()
            log_change("direct_allocations", "NEW", "record", "—", applic.get().strip(), self.user["display"])
            win.destroy(); on_done()
            self._build_kpis(self._active_nav.get())
        self._add_save_cancel(inner, win, 11, save)

    def _add_tender(self, on_done):
        win, inner = self._add_popup_base("Add New Tender")
        seq    = self._field(inner, "SEQ #",           1)
        agency = self._field(inner, "Agency",          2)
        desc   = self._field(inner, "Description",     3)
        loc    = self._field(inner, "Location",        4)
        proj   = self._field(inner, "Project Details", 5, "text", height=3)
        ref    = self._field(inner, "Ref #",           6)
        subm   = self._field(inner, "Submitted (YYYY-MM-DD)", 7)
        status = self._field(inner, "Status",          8, "combo", STATUSES)
        notes  = self._field(inner, "Notes",           9, "text", height=2)
        status.set("Pending")
        err = tk.Label(inner, text="", bg=C["white"], fg=C["red"], font=("Helvetica", 8))
        err.grid(row=10, column=0, columnspan=2, sticky="w")
        def save():
            if not desc.get().strip():
                err.configure(text="Description is required."); return
            conn = get_conn()
            conn.execute("""INSERT INTO tenders
                (seq,agency,description,location,project,ref,submitted,status,notes)
                VALUES (?,?,?,?,?,?,?,?,?)""",
                (seq.get().strip(), agency.get().strip(), desc.get().strip(),
                 loc.get().strip(), proj.get("1.0","end").strip(),
                 ref.get().strip(), subm.get().strip() or datetime.date.today().isoformat(),
                 status.get(), notes.get("1.0","end").strip()))
            conn.commit(); conn.close()
            log_change("tenders", "NEW", "record", "—", desc.get().strip(), self.user["display"])
            win.destroy(); on_done()
            self._build_kpis(self._active_nav.get())
        self._add_save_cancel(inner, win, 11, save)

    def _add_adhoc(self, on_done):
        win, inner = self._add_popup_base("Add New ADHOC")
        subm   = self._field(inner, "Submitted (YYYY-MM-DD)", 1)
        folio  = self._field(inner, "Folio #",           2)
        typ    = self._field(inner, "Type / Description", 3)
        status = self._field(inner, "Status",             4, "combo", STATUSES)
        notes  = self._field(inner, "Notes",              5, "text", height=3)
        status.set("Pending")
        err = tk.Label(inner, text="", bg=C["white"], fg=C["red"], font=("Helvetica", 8))
        err.grid(row=6, column=0, columnspan=2, sticky="w")
        def save():
            if not typ.get().strip():
                err.configure(text="Type/Description is required."); return
            conn = get_conn()
            conn.execute("""INSERT INTO adhocs (submitted,folio,type,status,notes)
                VALUES (?,?,?,?,?)""",
                (subm.get().strip() or datetime.date.today().isoformat(),
                 folio.get().strip(), typ.get().strip(),
                 status.get(), notes.get("1.0","end").strip()))
            conn.commit(); conn.close()
            log_change("adhocs", "NEW", "record", "—", folio.get().strip(), self.user["display"])
            win.destroy(); on_done()
            self._build_kpis(self._active_nav.get())
        self._add_save_cancel(inner, win, 7, save)

    def _add_concession(self, on_done):
        win, inner = self._add_popup_base("Add New Concession")
        operator = self._field(inner, "Operator / Company", 1)
        area     = self._field(inner, "Concession Area(s)", 2)
        status   = self._field(inner, "Status",             3, "combo", STATUSES)
        date     = self._field(inner, "Date (YYYY-MM-DD)",  4)
        notes    = self._field(inner, "Notes / Group ref",  5, "text", height=3)
        status.set("Pending")
        err = tk.Label(inner, text="", bg=C["white"], fg=C["red"], font=("Helvetica", 8))
        err.grid(row=6, column=0, columnspan=2, sticky="w")
        def save():
            if not operator.get().strip():
                err.configure(text="Operator name is required."); return
            conn = get_conn()
            conn.execute("""INSERT INTO concessions (operator,area,status,date,notes)
                VALUES (?,?,?,?,?)""",
                (operator.get().strip(), area.get().strip(),
                 status.get(), date.get().strip(),
                 notes.get("1.0","end").strip()))
            conn.commit(); conn.close()
            log_change("concessions","NEW","record","—", operator.get().strip(), self.user["display"])
            win.destroy(); on_done()
            self._build_kpis(self._active_nav.get())
        self._add_save_cancel(inner, win, 7, save)

    # ── VISUALS ───────────────────────────────────────────────────
    def _section_visuals(self, parent):
        import math

        # ── Scrollable container ──────────────────────────────────
        outer = tk.Frame(parent, bg=C["bg"])
        outer.pack(fill="both", expand=True)

        vsb = ttk.Scrollbar(outer, orient="vertical")
        vsb.pack(side="right", fill="y")

        canvas_scroll = tk.Canvas(outer, bg=C["bg"], highlightthickness=0,
                                  yscrollcommand=vsb.set)
        canvas_scroll.pack(side="left", fill="both", expand=True)
        vsb.configure(command=canvas_scroll.yview)

        inner = tk.Frame(canvas_scroll, bg=C["bg"])
        win_id = canvas_scroll.create_window((0, 0), window=inner, anchor="nw")

        def _on_frame_configure(e):
            canvas_scroll.configure(scrollregion=canvas_scroll.bbox("all"))

        def _on_canvas_configure(e):
            canvas_scroll.itemconfig(win_id, width=e.width)

        inner.bind("<Configure>", _on_frame_configure)
        canvas_scroll.bind("<Configure>", _on_canvas_configure)

        # Mousewheel scroll — bind to all child widgets too
        def _on_mousewheel(e):
            canvas_scroll.yview_scroll(int(-1 * (e.delta / 120)), "units")

        def _bind_mousewheel(widget):
            widget.bind("<MouseWheel>", _on_mousewheel)
            for child in widget.winfo_children():
                _bind_mousewheel(child)

        canvas_scroll.bind("<MouseWheel>", _on_mousewheel)
        inner.bind("<MouseWheel>", _on_mousewheel)

        # ── Title ─────────────────────────────────────────────────
        tk.Label(inner, text="Submissions Overview — Visual Summary",
                 bg=C["bg"], fg=C["text"],
                 font=("Georgia", 14, "bold")).pack(anchor="w", padx=4, pady=(8, 2))
        tk.Label(inner, text="Donut charts showing status breakdown per category",
                 bg=C["bg"], fg=C["sub"],
                 font=("Helvetica", 9)).pack(anchor="w", padx=4, pady=(0, 16))

        # ── Data ──────────────────────────────────────────────────
        conn = get_conn(); c = conn.cursor()
        sections = [
            ("Direct Allocations", "direct_allocations"),
            ("Tenders",            "tenders"),
            ("ADHOCs",             "adhocs"),
            ("Concessions",        "concessions"),
        ]
        statuses = ["Pending", "Awaiting MoLA", "Approved", "Rejected", "On Hold", "Executed"]
        all_data = []
        for title, tbl in sections:
            counts = {}
            for st in statuses:
                n = c.execute(f"SELECT COUNT(*) FROM {tbl} WHERE status=?", (st,)).fetchone()[0]
                if n > 0:
                    counts[st] = n
            total = c.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()[0]
            all_data.append((title, counts, total))
        conn.close()

        PALETTE = {
            "Pending":      "#ef4444",
            "Awaiting MoLA":"#3b82f6",
            "Approved":     "#10b981",
            "Executed":     "#06b6d4",
            "Rejected":     "#6b7280",
            "On Hold":      "#f59e0b",
        }

        # ── Two rows of two charts ─────────────────────────────────
        for row_idx in range(2):
            row_frame = tk.Frame(inner, bg=C["bg"])
            row_frame.pack(fill="x", padx=4, pady=(0, 16))
            row_frame.bind("<MouseWheel>", _on_mousewheel)

            for col_idx in range(2):
                data_idx = row_idx * 2 + col_idx
                title, counts, total = all_data[data_idx]
                card = self._pie_card(row_frame, title, counts, total, PALETTE)
                card.bind("<MouseWheel>", _on_mousewheel)
                # Bind mousewheel on all card children after a short delay
                card.after(200, lambda w=card: _bind_mousewheel(w))

    def _pie_card(self, parent, title, counts, total, palette):
        """Draw a single donut chart card using tkinter Canvas. Returns the card frame."""
        import math
        card = tk.Frame(parent, bg=C["white"], padx=24, pady=20)
        card.pack(side="left", fill="both", expand=True, padx=(0, 16))

        tk.Label(card, text=title, bg=C["white"], fg=C["text"],
                 font=("Georgia", 13, "bold")).pack(anchor="w")
        tk.Label(card, text=f"Total: {total} submissions",
                 bg=C["white"], fg=C["sub"],
                 font=("Helvetica", 9)).pack(anchor="w", pady=(2, 12))

        if not counts or total == 0:
            tk.Label(card, text="No data", bg=C["white"], fg=C["sub"],
                     font=("Helvetica", 10)).pack(pady=60)
            return card

        SIZE = 260
        cx, cy, r, hole_r = SIZE // 2, SIZE // 2, 110, 52

        canvas = tk.Canvas(card, width=SIZE, height=SIZE,
                           bg=C["white"], highlightthickness=0)
        canvas.pack()

        slices = list(counts.items())

        # If only one slice, draw a full circle (avoid tkinter 360° bug)
        if len(slices) == 1:
            status, count = slices[0]
            colour = palette.get(status, "#888888")
            # Draw as two 180° arcs to guarantee rendering
            canvas.create_arc(cx - r, cy - r, cx + r, cy + r,
                              start=90, extent=180,
                              fill=colour, outline=C["bg"], width=2, style="pieslice")
            canvas.create_arc(cx - r, cy - r, cx + r, cy + r,
                              start=270, extent=180,
                              fill=colour, outline=C["bg"], width=2, style="pieslice")
        else:
            start = 90.0  # start from top (tkinter angles go counter-clockwise)
            for status, count in slices:
                extent = (count / total) * 360.0
                # Clamp so we never pass exactly 360
                if extent >= 360:
                    extent = 359.99
                colour = palette.get(status, "#888888")
                canvas.create_arc(cx - r, cy - r, cx + r, cy + r,
                                  start=start, extent=-extent,
                                  fill=colour, outline=C["bg"], width=2, style="pieslice")
                # Count label inside slice
                if extent > 18:
                    mid_angle = math.radians(start - extent / 2)
                    lx = cx + (r * 0.65) * math.cos(mid_angle)
                    ly = cy - (r * 0.65) * math.sin(mid_angle)
                    canvas.create_text(lx, ly, text=str(count),
                                       fill="white", font=("Helvetica", 10, "bold"))
                start -= extent

        # Donut hole
        canvas.create_oval(cx - hole_r, cy - hole_r, cx + hole_r, cy + hole_r,
                           fill=C["white"], outline=C["white"])
        # Total in centre
        canvas.create_text(cx, cy - 8, text=str(total),
                           fill=C["text"], font=("Helvetica", 16, "bold"))
        canvas.create_text(cx, cy + 10, text="total",
                           fill=C["sub"], font=("Helvetica", 8))

        # Legend — 2 columns
        legend = tk.Frame(card, bg=C["white"])
        legend.pack(anchor="w", pady=(8, 0), fill="x")
        col1 = tk.Frame(legend, bg=C["white"])
        col1.pack(side="left", anchor="n", padx=(0, 16))
        col2 = tk.Frame(legend, bg=C["white"])
        col2.pack(side="left", anchor="n")

        for idx, (status, count) in enumerate(slices):
            colour  = palette.get(status, "#888888")
            pct     = round((count / total) * 100)
            col     = col1 if idx % 2 == 0 else col2
            row     = tk.Frame(col, bg=C["white"])
            row.pack(anchor="w", pady=2)
            tk.Label(row, text="●", bg=C["white"], fg=colour,
                     font=("Helvetica", 11)).pack(side="left")
            tk.Label(row, text=f" {status}  {count} ({pct}%)",
                     bg=C["white"], fg=C["sub"],
                     font=("Helvetica", 8)).pack(side="left")

        return card

    def _section_allocations(self, parent):
        sv = tk.StringVar()
        cols   = ("#", "Agency", "Applicant", "Location", "Project Summary",
                  "Ref #", "Submitted", "Days", "Status", "Notes")
        widths = [28, 60, 170, 105, 265, 148, 92, 52, 108, 150]

        card = tk.Frame(parent, bg=C["white"])
        card.pack(fill="both", expand=True)

        def load(q=""):
            tree.delete(*tree.get_children())
            conn = get_conn()
            rows = conn.execute(
                """SELECT id,seq,agency,applicant,location,project,ref,submitted,status,notes
                   FROM direct_allocations
                   WHERE applicant LIKE ? OR location LIKE ? OR project LIKE ? OR ref LIKE ?
                   ORDER BY seq""", (f"%{q}%",)*4).fetchall()
            conn.close()
            for i, row in enumerate(rows):
                rid, seq, agency, applicant, loc, project, ref, sub, status, notes = row
                dp  = days_pending(sub)
                tag = self._status_tag(status, i)
                tree.insert("", "end", iid=str(rid),
                            values=(seq, agency, applicant, loc, project, ref, sub, dp, status, notes),
                            tags=(tag,))

        def on_edit():
            if not self._can_edit("allocations"):
                messagebox.showwarning("Access Denied", "You do not have permission to edit Direct Allocations.")
                return
            sel = tree.selection()
            if not sel:
                messagebox.showinfo("Select a row", "Please click a row first."); return
            rid = int(sel[0])
            conn = get_conn()
            row = conn.execute("SELECT status, notes FROM direct_allocations WHERE id=?", (rid,)).fetchone()
            conn.close()
            self._edit_popup("direct_allocations", rid, row[0], row[1], lambda: load(sv.get()))

        self._section_header(card, "Direct Allocations", on_edit, sv, lambda: load(sv.get()), tab_key="allocations", on_add=lambda: self._add_allocation(lambda: load(sv.get())))
        self._legend_bar(card, [("red","Pending"),("blue","Awaiting MoLA"),("green","Approved")])
        tree = self._make_table(card, cols, widths)
        load()

    # ── TENDERS ───────────────────────────────────────────────────
    def _section_tenders(self, parent):
        sv = tk.StringVar()
        cols   = ("#", "Agency", "Description", "Location", "Project",
                  "Ref #", "Submitted", "Days", "Status", "Notes")
        widths = [28, 55, 135, 95, 230, 145, 92, 52, 108, 150]

        card = tk.Frame(parent, bg=C["white"])
        card.pack(fill="both", expand=True)

        def load(q=""):
            tree.delete(*tree.get_children())
            conn = get_conn()
            rows = conn.execute(
                """SELECT id,seq,agency,description,location,project,ref,submitted,status,notes
                   FROM tenders WHERE description LIKE ? OR location LIKE ? OR project LIKE ?
                   ORDER BY seq""", (f"%{q}%",)*3).fetchall()
            conn.close()
            for i, row in enumerate(rows):
                rid, seq, agency, desc, loc, proj, ref, sub, status, notes = row
                dp = days_pending(sub)
                tag = self._status_tag(status, i)
                tree.insert("", "end", iid=str(rid),
                            values=(seq, agency, desc, loc, proj, ref, sub, dp, status, notes),
                            tags=(tag,))

        def on_edit():
            if not self._can_edit("tenders"):
                messagebox.showwarning("Access Denied", "You do not have permission to edit Tenders.")
                return
            sel = tree.selection()
            if not sel:
                messagebox.showinfo("Select a row", "Please click a row first."); return
            rid = int(sel[0])
            conn = get_conn()
            row = conn.execute("SELECT status, notes FROM tenders WHERE id=?", (rid,)).fetchone()
            conn.close()
            self._edit_popup("tenders", rid, row[0], row[1], lambda: load(sv.get()))

        self._section_header(card, "Tenders", on_edit, sv, lambda: load(sv.get()), tab_key="tenders", on_add=lambda: self._add_tender(lambda: load(sv.get())))
        self._legend_bar(card, [("red","Pending"),("blue","Awaiting MoLA"),("green","Approved")])
        tree = self._make_table(card, cols, widths)
        load()

    # ── ADHOCS ────────────────────────────────────────────────────
    def _section_adhocs(self, parent):
        cols   = ("Submitted", "Folio", "Type", "Days Pending", "Status", "Notes")
        widths = [110, 80, 230, 100, 110, 280]

        card = tk.Frame(parent, bg=C["white"])
        card.pack(fill="both", expand=True)

        def load():
            tree.delete(*tree.get_children())
            conn = get_conn()
            rows = conn.execute(
                "SELECT id,submitted,folio,type,status,notes FROM adhocs ORDER BY id").fetchall()
            conn.close()
            for i, row in enumerate(rows):
                rid, sub, folio, typ, status, notes = row
                dp = days_pending(sub)
                tag = self._status_tag(status, i)
                tree.insert("", "end", iid=str(rid),
                            values=(sub, folio, typ, dp, status, notes), tags=(tag,))

        def on_edit():
            if not self._can_edit("adhocs"):
                messagebox.showwarning("Access Denied", "You do not have permission to edit ADHOCs.")
                return
            sel = tree.selection()
            if not sel:
                messagebox.showinfo("Select a row", "Please click a row first."); return
            rid = int(sel[0])
            conn = get_conn()
            row = conn.execute("SELECT status, notes FROM adhocs WHERE id=?", (rid,)).fetchone()
            conn.close()
            self._edit_popup("adhocs", rid, row[0], row[1], load)

        self._section_header(card, "ADHOCs", on_edit, tab_key="adhocs", on_add=lambda: self._add_adhoc(load))
        info = tk.Label(card,
                        text="Summary: 3 resubmissions from 2024 backlog  |  3 new 2025 submissions",
                        bg=C["white"], fg=C["amber"], font=("Helvetica", 9))
        info.pack(anchor="w", padx=8, pady=(0, 8))
        self._legend_bar(card, [("red","Pending"),("blue","Awaiting MoLA"),("green","Approved")])
        tree = self._make_table(card, cols, widths)
        load()

    # ── CONCESSIONS ───────────────────────────────────────────────
    def _section_concessions(self, parent):
        sv = tk.StringVar()
        _scroll_canvas_ref = [None]  # mutable ref so load() can access before canvas defined

        # Group definitions: tag -> (display label, accent colour, description)
        GROUPS = {
            "A1": ("A1 — Leases Renewed & Executed",         "#10b981", "Fully signed and active leases"),
            "A2": ("A2 — Approved, Awaiting Documents",      "#ef4444", "Conditionally approved — operators must submit LUMP/ToR"),
            "A3": ("A3 — Submitted to MoLA, Awaiting Decision","#3b82f6","Sent to Minister — approval pending"),
            "A4": ("A4 — Approved for Renewal",              "#06b6d4", "Minister approved renewal — communicated to operators"),
            "A5": ("A5 — Subject to Inspection",             "#f59e0b", "Requires compliance inspection before recommendation"),
            "B":  ("B  — Addendum / Hunting Leases",         "#a78bfa", "Lease addendum approved — awaiting revised LUMP"),
            "C":  ("C  — New Leases (2024+)",                "#34d399", "New 5-year and 15-year leases issued or pending"),
            "D":  ("D  — Compliance & Regularization",       "#f97316", "Subject to inspection for compliance/regularization"),
            "E":  ("E  — Vacant Concessions for Tender",     "#94a3b8", "Vacant sites submitted to BTO for tender"),
        }

        cols   = ("#", "Operator / Company", "Concession Area(s)", "Status", "Date", "Notes")
        widths = [30,  220,                   210,                   125,      105,    330]

        card = tk.Frame(parent, bg=C["bg"])
        card.pack(fill="both", expand=True)

        def load(q=""):
            # Clear content area
            for w in scroll_inner.winfo_children():
                w.destroy()

            conn = get_conn()
            rows = conn.execute(
                """SELECT id,operator,area,status,date,notes FROM concessions
                   WHERE operator LIKE ? OR area LIKE ? OR notes LIKE ?
                   ORDER BY id""",
                (f"%{q}%", f"%{q}%", f"%{q}%")).fetchall()
            conn.close()

            # Group rows by group key
            from collections import OrderedDict
            grouped = OrderedDict()
            for row in rows:
                rid, operator, area, status, date, notes = row
                # Extract group key e.g. "A1", "B", "E"
                if notes.startswith("Group "):
                    raw = notes.split(" – ")[0].replace("Group ", "").strip()
                else:
                    raw = "?"
                grouped.setdefault(raw, []).append(row)

            all_trees = []
            for grp_key, grp_rows in grouped.items():
                label, colour, desc = GROUPS.get(grp_key, (f"Group {grp_key}", "#94a3b8", ""))

                # ── Group header banner ──
                hdr_outer = tk.Frame(scroll_inner, bg=colour)
                hdr_outer.pack(fill="x", pady=(8, 0))
                hdr_inner = tk.Frame(hdr_outer, bg=colour, padx=12, pady=6)
                hdr_inner.pack(fill="x")
                tk.Label(hdr_inner, text=label, bg=colour, fg="white",
                         font=("Georgia", 10, "bold")).pack(side="left")
                tk.Label(hdr_inner, text=f"  {len(grp_rows)} record(s)  •  {desc}",
                         bg=colour, fg="white",
                         font=("Helvetica", 8)).pack(side="left", padx=(8,0))

                # ── Treeview for this group ──
                tbl_frame = tk.Frame(scroll_inner, bg=C["white"])
                tbl_frame.pack(fill="x")

                t = ttk.Treeview(tbl_frame, columns=cols, show="headings",
                                 selectmode="browse", height=len(grp_rows))
                for col, width in zip(cols, widths):
                    t.heading(col, text=col)
                    t.column(col, width=width, minwidth=40, anchor="w")

                t.tag_configure("red",  background=C["pill_r"], foreground=C["red"])
                t.tag_configure("grn",  background=C["pill_g"], foreground=C["green"])
                t.tag_configure("blu",  background=C["pill_b"], foreground=C["blue"])
                t.tag_configure("amb",  background=C["pill_a"], foreground=C["amber"])
                t.tag_configure("gry",  background=C["border"], foreground=C["sub"])
                t.tag_configure("odd",  background=C["white"])
                t.tag_configure("even", background=C["row_alt"])

                for i, row in enumerate(grp_rows):
                    rid, operator, area, status, date, notes = row
                    tag = self._status_tag(status, i)
                    t.insert("", "end", iid=str(rid),
                             values=(rid, operator, area, status, date, notes),
                             tags=(tag,))

                # Edit on double-click — only if user has concessions permission
                def _on_edit(event, tree=t):
                    if not self._can_edit("concessions"):
                        messagebox.showwarning("Access Denied",
                            "You do not have permission to edit Concessions.")
                        return
                    sel = tree.selection()
                    if not sel: return
                    rid = int(sel[0])
                    conn2 = get_conn()
                    r2 = conn2.execute("SELECT status, notes FROM concessions WHERE id=?", (rid,)).fetchone()
                    conn2.close()
                    self._edit_popup("concessions", rid, r2[0], r2[1], lambda: load(sv.get()))

                t.bind("<Double-1>", _on_edit)
                t.pack(fill="x")
                all_trees.append(t)

            # Update scroll region after render
            scroll_inner.update_idletasks()
            scroll_canvas.configure(scrollregion=scroll_canvas.bbox("all"))

        # ── Header bar ──
        hdr = tk.Frame(card, bg=C["bg"], pady=8)
        hdr.pack(fill="x")
        tk.Label(hdr, text="Tourism Concessions — TCATC January 2026",
                 bg=C["bg"], fg=C["text"],
                 font=("Georgia", 13, "bold")).pack(side="left")

        ctrl = tk.Frame(hdr, bg=C["bg"])
        ctrl.pack(side="right")
        tk.Label(ctrl, text="Search:", bg=C["bg"], fg=C["sub"],
                 font=("Helvetica", 9)).pack(side="left", padx=(0,4))
        e = tk.Entry(ctrl, textvariable=sv, bg=C["white"], fg=C["text"],
                     relief="flat", font=("Helvetica", 9), width=26,
                     insertbackground=C["accent"],
                     highlightthickness=1, highlightbackground=C["border"],
                     highlightcolor=C["accent"])
        e.pack(side="left", ipady=5, padx=(0,8))
        e.bind("<KeyRelease>", lambda _: load(sv.get()))
        tk.Button(ctrl, text="✕", bg=C["bg"], fg=C["sub"], relief="flat",
                  cursor="hand2", font=("Helvetica", 9),
                  command=lambda: (sv.set(""), load(""))).pack(side="left", padx=(0,12))

        if self._can_edit("concessions"):
            ab = tk.Button(ctrl, text="  + Add New  ",
                           bg=C["green"], fg="white",
                           font=("Helvetica", 9, "bold"), relief="flat",
                           cursor="hand2", pady=5, padx=8,
                           command=lambda: self._add_concession(lambda: load(sv.get())))
            ab.pack(side="left", padx=(0, 8))
            ab.bind("<Enter>", lambda e: ab.configure(bg="#0d9e6e"))
            ab.bind("<Leave>", lambda e: ab.configure(bg=C["green"]))
            eb = tk.Button(ctrl, text="  Edit: Double-click any row  ",
                           bg=C["accent"], fg="white",
                           font=("Helvetica", 9, "bold"), relief="flat",
                           cursor="hand2", pady=5, padx=8,
                           command=lambda: messagebox.showinfo(
                               "How to Edit", "Double-click any row to edit its status and notes."))
            eb.pack(side="left")
            eb.bind("<Enter>", lambda e: eb.configure(bg=C["accent2"]))
            eb.bind("<Leave>", lambda e: eb.configure(bg=C["accent"]))
        else:
            tk.Label(ctrl, text="🔒  View Only",
                     bg=C["bg"], fg=C["sub"],
                     font=("Helvetica", 9, "italic")).pack(side="left")

        # ── Colour key ──
        key_frame = tk.Frame(card, bg=C["bg"], pady=4)
        key_frame.pack(fill="x")
        for _, (lbl, col, _) in GROUPS.items():
            tk.Label(key_frame, text="■", bg=C["bg"], fg=col,
                     font=("Helvetica", 10)).pack(side="left", padx=(0,2))
            tk.Label(key_frame, text=lbl.split("—")[0].strip(),
                     bg=C["bg"], fg=C["sub"],
                     font=("Helvetica", 7)).pack(side="left", padx=(0,10))

        # ── Scrollable body ──
        scroll_outer = tk.Frame(card, bg=C["bg"])
        scroll_outer.pack(fill="both", expand=True)

        vsb = ttk.Scrollbar(scroll_outer, orient="vertical")
        vsb.pack(side="right", fill="y")
        scroll_canvas = tk.Canvas(scroll_outer, bg=C["bg"],
                                  highlightthickness=0,
                                  yscrollcommand=vsb.set)
        scroll_canvas.pack(side="left", fill="both", expand=True)
        vsb.configure(command=scroll_canvas.yview)

        scroll_inner = tk.Frame(scroll_canvas, bg=C["bg"])
        win = scroll_canvas.create_window((0, 0), window=scroll_inner, anchor="nw")

        def _on_inner(e):
            scroll_canvas.configure(scrollregion=scroll_canvas.bbox("all"))
        def _on_canvas(e):
            scroll_canvas.itemconfig(win, width=e.width)
        def _on_wheel(e):
            scroll_canvas.yview_scroll(int(-1*(e.delta/120)), "units")
            return "break"  # prevent event bubbling

        # Store ref so load() can use it when binding child widgets
        _scroll_canvas_ref[0] = scroll_canvas

        def _bind_all_wheel(widget):
            """Recursively bind mousewheel on every widget in the scroll area."""
            try:
                widget.bind("<MouseWheel>", _on_wheel)
            except Exception:
                pass
            for child in widget.winfo_children():
                _bind_all_wheel(child)

        scroll_inner.bind("<Configure>", _on_inner)
        scroll_canvas.bind("<Configure>", _on_canvas)
        scroll_canvas.bind("<MouseWheel>", _on_wheel)
        scroll_inner.bind("<MouseWheel>", _on_wheel)

        load()
        # Re-bind after all widgets are rendered
        scroll_inner.after(100, lambda: _bind_all_wheel(scroll_inner))
        scroll_inner.after(100, lambda: _bind_all_wheel(scroll_canvas))

    # ── AUDIT LOG ─────────────────────────────────────────────────
    def _section_audit(self, parent):
        cols   = ("Timestamp", "Table", "Record ID", "Field", "Old Value", "New Value", "Changed By")
        widths = [145, 145, 75, 75, 185, 185, 110]

        card = tk.Frame(parent, bg=C["white"])
        card.pack(fill="both", expand=True)

        def load():
            tree.delete(*tree.get_children())
            conn = get_conn()
            rows = conn.execute(
                """SELECT changed_at, table_name, record_id, field,
                          old_value, new_value, changed_by
                   FROM audit_log ORDER BY id DESC LIMIT 300""").fetchall()
            conn.close()
            for i, row in enumerate(rows):
                tag = "odd" if i % 2 == 0 else "even"
                tree.insert("", "end", values=row, tags=(tag,))

        bar = tk.Frame(card, bg=C["bg"], pady=8)
        bar.pack(fill="x")
        tk.Label(bar, text="Audit Log", bg=C["bg"], fg=C["text"],
                 font=("Georgia", 13, "bold")).pack(side="left")
        rb = tk.Button(bar, text="  Refresh  ", bg=C["accent"], fg="white",
                       relief="flat", cursor="hand2",
                       font=("Helvetica", 9, "bold"), pady=5, command=load)
        rb.pack(side="right")
        rb.bind("<Enter>", lambda e: rb.configure(bg=C["accent2"]))
        rb.bind("<Leave>", lambda e: rb.configure(bg=C["accent"]))
        tk.Label(bar, text="Last 300 changes — every edit is automatically recorded",
                 bg=C["bg"], fg=C["sub"], font=("Helvetica", 8)).pack(side="right", padx=12)

        tree = self._make_table(card, cols, widths)
        load()

    # ── Legend strip ──────────────────────────────────────────────
    def _legend_bar(self, parent, items):
        bar = tk.Frame(parent, bg=C["white"], pady=4)
        bar.pack(fill="x", padx=8)
        cmap = {"red": C["red"], "green": C["green"], "blue": C["blue"], "amber": C["amber"]}
        for key, label in items:
            dot = tk.Label(bar, text="●", bg=C["white"], fg=cmap.get(key, C["sub"]),
                           font=("Helvetica", 10))
            dot.pack(side="left", padx=(0, 2))
            tk.Label(bar, text=label, bg=C["white"], fg=C["sub"],
                     font=("Helvetica", 8)).pack(side="left", padx=(0, 14))


# ═══════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ═══════════════════════════════════════════════════════════════════
def main():
    init_db()
    login = LoginWindow()
    login.mainloop()
    if login.result_user:
        app = MoLASystem(login.result_user)
        app.mainloop()

if __name__ == "__main__":
    main()
