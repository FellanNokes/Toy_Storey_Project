import pandas as pd

STORE = {
    "store_id": "STO-001",
    "store_name": "Toy Storey",
    "store_city": "Stockholm",
    "store_address": "Götgatan 12, 118 46 Stockholm",
}

# One list per category. Shelf location letter is shown next to each list.
# popularity_weight: relative chance of being picked for a receipt (higher = sells more)
# Stock values are scaled to each product's share of total sales.

# Byggklossar (shelf A)
# fmt: off
BUILDING_BLOCKS = [
    {"product_id": "PRD-10001", "product_name": "Brandstation", "category": "Byggklossar", "brand": "LEGO", "age_group": "5-12", "price_sek": 649.0, "unit_cost": 390.0, "start_stock": 155, "reorder_point": 65, "reorder_quantity": 90, "location": "A-01", "popularity_weight": 10},
    {"product_id": "PRD-10002", "product_name": "Polisstation", "category": "Byggklossar", "brand": "LEGO", "age_group": "5-12", "price_sek": 549.0, "unit_cost": 330.0, "start_stock": 140, "reorder_point": 60, "reorder_quantity": 80, "location": "A-02", "popularity_weight": 9},
    {"product_id": "PRD-10003", "product_name": "Duplo Tåg", "category": "Byggklossar", "brand": "LEGO", "age_group": "2-5", "price_sek": 399.0, "unit_cost": 240.0, "start_stock": 110, "reorder_point": 45, "reorder_quantity": 65, "location": "A-03", "popularity_weight": 7},
    {"product_id": "PRD-10016", "product_name": "Brandbil med stege", "category": "Byggklossar", "brand": "LEGO", "age_group": "5-12", "price_sek": 299.0, "unit_cost": 173.0, "start_stock": 95, "reorder_point": 40, "reorder_quantity": 55, "location": "A-04", "popularity_weight": 6},
    {"product_id": "PRD-10017", "product_name": "Rymdstation", "category": "Byggklossar", "brand": "LEGO", "age_group": "8-14", "price_sek": 999.0, "unit_cost": 599.0, "start_stock": 45, "reorder_point": 20, "reorder_quantity": 25, "location": "A-05", "popularity_weight": 3},
    {"product_id": "PRD-10018", "product_name": "Bondgård", "category": "Byggklossar", "brand": "LEGO", "age_group": "2-5", "price_sek": 549.0, "unit_cost": 318.0, "start_stock": 60, "reorder_point": 25, "reorder_quantity": 35, "location": "A-06", "popularity_weight": 4},
    {"product_id": "PRD-10019", "product_name": "Kreativ låda 900 bitar", "category": "Byggklossar", "brand": "LEGO", "age_group": "4-99", "price_sek": 399.0, "unit_cost": 231.0, "start_stock": 80, "reorder_point": 35, "reorder_quantity": 45, "location": "A-07", "popularity_weight": 5},
    {"product_id": "PRD-10020", "product_name": "Piratskepp", "category": "Byggklossar", "brand": "LEGO", "age_group": "9-14", "price_sek": 1299.0, "unit_cost": 779.0, "start_stock": 35, "reorder_point": 15, "reorder_quantity": 20, "location": "A-08", "popularity_weight": 2},
    {"product_id": "PRD-10021", "product_name": "Formel 1 bil", "category": "Byggklossar", "brand": "LEGO", "age_group": "10+", "price_sek": 1799.0, "unit_cost": 1079.0, "start_stock": 15, "reorder_point": 5, "reorder_quantity": 10, "location": "A-09", "popularity_weight": 1},
    {"product_id": "PRD-10022", "product_name": "Byggplattor 4-pack", "category": "Byggklossar", "brand": "LEGO", "age_group": "4+", "price_sek": 199.0, "unit_cost": 100.0, "start_stock": 45, "reorder_point": 20, "reorder_quantity": 25, "location": "A-10", "popularity_weight": 3},
    {"product_id": "PRD-10023", "product_name": "Plus-Plus 600 bitar", "category": "Byggklossar", "brand": "Plus-Plus", "age_group": "5+", "price_sek": 249.0, "unit_cost": 144.0, "start_stock": 45, "reorder_point": 20, "reorder_quantity": 25, "location": "A-11", "popularity_weight": 3},
    {"product_id": "PRD-10024", "product_name": "Magnetbyggsats 62 delar", "category": "Byggklossar", "brand": "Magformers", "age_group": "3+", "price_sek": 699.0, "unit_cost": 405.0, "start_stock": 35, "reorder_point": 15, "reorder_quantity": 20, "location": "A-12", "popularity_weight": 2},
    {"product_id": "PRD-10025", "product_name": "Träklossar 100 st", "category": "Byggklossar", "brand": "BRIO", "age_group": "1-5", "price_sek": 349.0, "unit_cost": 202.0, "start_stock": 45, "reorder_point": 20, "reorder_quantity": 25, "location": "A-13", "popularity_weight": 3},
]

# Sällskapsspel (shelf B)
# fmt: off
BOARD_GAMES = [
    {"product_id": "PRD-10006", "product_name": "Monopol Sverige", "category": "Sällskapsspel", "brand": "Hasbro", "age_group": "8+", "price_sek": 349.0, "unit_cost": 190.0, "start_stock": 60, "reorder_point": 25, "reorder_quantity": 35, "location": "B-01", "popularity_weight": 4},
    {"product_id": "PRD-10007", "product_name": "Alfapet", "category": "Sällskapsspel", "brand": "Alga", "age_group": "8+", "price_sek": 299.0, "unit_cost": 160.0, "start_stock": 45, "reorder_point": 20, "reorder_quantity": 25, "location": "B-02", "popularity_weight": 3},
    {"product_id": "PRD-10008", "product_name": "Uno", "category": "Sällskapsspel", "brand": "Mattel", "age_group": "6+", "price_sek": 99.0, "unit_cost": 45.0, "start_stock": 140, "reorder_point": 60, "reorder_quantity": 80, "location": "B-03", "popularity_weight": 9},
    {"product_id": "PRD-10026", "product_name": "Fia med knuff", "category": "Sällskapsspel", "brand": "Alga", "age_group": "4+", "price_sek": 149.0, "unit_cost": 74.0, "start_stock": 60, "reorder_point": 25, "reorder_quantity": 35, "location": "B-04", "popularity_weight": 4},
    {"product_id": "PRD-10027", "product_name": "Yatzy", "category": "Sällskapsspel", "brand": "Alga", "age_group": "8+", "price_sek": 89.0, "unit_cost": 44.0, "start_stock": 80, "reorder_point": 35, "reorder_quantity": 45, "location": "B-05", "popularity_weight": 5},
    {"product_id": "PRD-10028", "product_name": "Kortspel Skitgubbe", "category": "Sällskapsspel", "brand": "Kärnan", "age_group": "6+", "price_sek": 49.0, "unit_cost": 24.0, "start_stock": 45, "reorder_point": 20, "reorder_quantity": 25, "location": "B-06", "popularity_weight": 3},
    {"product_id": "PRD-10029", "product_name": "Cluedo", "category": "Sällskapsspel", "brand": "Hasbro", "age_group": "8+", "price_sek": 349.0, "unit_cost": 202.0, "start_stock": 45, "reorder_point": 20, "reorder_quantity": 25, "location": "B-07", "popularity_weight": 3},
    {"product_id": "PRD-10030", "product_name": "Ticket to Ride Europa", "category": "Sällskapsspel", "brand": "Days of Wonder", "age_group": "8+", "price_sek": 499.0, "unit_cost": 289.0, "start_stock": 35, "reorder_point": 15, "reorder_quantity": 20, "location": "B-08", "popularity_weight": 2},
    {"product_id": "PRD-10031", "product_name": "Catan", "category": "Sällskapsspel", "brand": "Kosmos", "age_group": "10+", "price_sek": 449.0, "unit_cost": 260.0, "start_stock": 35, "reorder_point": 15, "reorder_quantity": 20, "location": "B-09", "popularity_weight": 2},
    {"product_id": "PRD-10032", "product_name": "Memory Djur", "category": "Sällskapsspel", "brand": "Ravensburger", "age_group": "3+", "price_sek": 129.0, "unit_cost": 64.0, "start_stock": 60, "reorder_point": 25, "reorder_quantity": 35, "location": "B-10", "popularity_weight": 4},
    {"product_id": "PRD-10033", "product_name": "Twister", "category": "Sällskapsspel", "brand": "Hasbro", "age_group": "6+", "price_sek": 249.0, "unit_cost": 144.0, "start_stock": 35, "reorder_point": 15, "reorder_quantity": 20, "location": "B-11", "popularity_weight": 2},
    {"product_id": "PRD-10034", "product_name": "Sänka skepp", "category": "Sällskapsspel", "brand": "Hasbro", "age_group": "7+", "price_sek": 299.0, "unit_cost": 173.0, "start_stock": 35, "reorder_point": 15, "reorder_quantity": 20, "location": "B-12", "popularity_weight": 2},
    {"product_id": "PRD-10035", "product_name": "Labyrinten", "category": "Sällskapsspel", "brand": "Ravensburger", "age_group": "7+", "price_sek": 299.0, "unit_cost": 173.0, "start_stock": 35, "reorder_point": 15, "reorder_quantity": 20, "location": "B-13", "popularity_weight": 2},
    {"product_id": "PRD-10036", "product_name": "Jenga", "category": "Sällskapsspel", "brand": "Hasbro", "age_group": "6+", "price_sek": 199.0, "unit_cost": 100.0, "start_stock": 60, "reorder_point": 25, "reorder_quantity": 35, "location": "B-14", "popularity_weight": 4},
    {"product_id": "PRD-10037", "product_name": "Skip-Bo", "category": "Sällskapsspel", "brand": "Mattel", "age_group": "7+", "price_sek": 149.0, "unit_cost": 74.0, "start_stock": 35, "reorder_point": 15, "reorder_quantity": 20, "location": "B-15", "popularity_weight": 2},
]

# Gosedjur (shelf C)
# fmt: off
PLUSH = [
    {"product_id": "PRD-10004", "product_name": "Gosenalle 30 cm", "category": "Gosedjur", "brand": "Teddykompaniet", "age_group": "0-3", "price_sek": 199.0, "unit_cost": 90.0, "start_stock": 95, "reorder_point": 40, "reorder_quantity": 55, "location": "C-01", "popularity_weight": 6},
    {"product_id": "PRD-10005", "product_name": "Kanin Mjukis", "category": "Gosedjur", "brand": "Teddykompaniet", "age_group": "0-3", "price_sek": 149.0, "unit_cost": 65.0, "start_stock": 80, "reorder_point": 35, "reorder_quantity": 45, "location": "C-02", "popularity_weight": 5},
    {"product_id": "PRD-10038", "product_name": "Nalle Klassisk 45 cm", "category": "Gosedjur", "brand": "Teddykompaniet", "age_group": "0-3", "price_sek": 299.0, "unit_cost": 173.0, "start_stock": 45, "reorder_point": 20, "reorder_quantity": 25, "location": "C-03", "popularity_weight": 3},
    {"product_id": "PRD-10039", "product_name": "Enhörning Glitter", "category": "Gosedjur", "brand": "Teddykompaniet", "age_group": "3+", "price_sek": 229.0, "unit_cost": 133.0, "start_stock": 80, "reorder_point": 35, "reorder_quantity": 45, "location": "C-04", "popularity_weight": 5},
    {"product_id": "PRD-10040", "product_name": "Hund Labrador", "category": "Gosedjur", "brand": "Teddykompaniet", "age_group": "0+", "price_sek": 179.0, "unit_cost": 90.0, "start_stock": 60, "reorder_point": 25, "reorder_quantity": 35, "location": "C-05", "popularity_weight": 4},
    {"product_id": "PRD-10041", "product_name": "Katt Mjukis", "category": "Gosedjur", "brand": "Teddykompaniet", "age_group": "0+", "price_sek": 159.0, "unit_cost": 80.0, "start_stock": 45, "reorder_point": 20, "reorder_quantity": 25, "location": "C-06", "popularity_weight": 3},
    {"product_id": "PRD-10042", "product_name": "Snuttefilt Kanin", "category": "Gosedjur", "brand": "Teddykompaniet", "age_group": "0+", "price_sek": 129.0, "unit_cost": 64.0, "start_stock": 60, "reorder_point": 25, "reorder_quantity": 35, "location": "C-07", "popularity_weight": 4},
    {"product_id": "PRD-10043", "product_name": "Dinosaurie Mjukis", "category": "Gosedjur", "brand": "Teddykompaniet", "age_group": "3+", "price_sek": 199.0, "unit_cost": 100.0, "start_stock": 45, "reorder_point": 20, "reorder_quantity": 25, "location": "C-08", "popularity_weight": 3},
    {"product_id": "PRD-10044", "product_name": "Panda 25 cm", "category": "Gosedjur", "brand": "Teddykompaniet", "age_group": "0+", "price_sek": 169.0, "unit_cost": 84.0, "start_stock": 35, "reorder_point": 15, "reorder_quantity": 20, "location": "C-09", "popularity_weight": 2},
    {"product_id": "PRD-10045", "product_name": "Isbjörn Stor", "category": "Gosedjur", "brand": "Teddykompaniet", "age_group": "3+", "price_sek": 399.0, "unit_cost": 231.0, "start_stock": 15, "reorder_point": 5, "reorder_quantity": 10, "location": "C-10", "popularity_weight": 1},
]

# Fordon (shelf D)
# fmt: off
VEHICLES = [
    {"product_id": "PRD-10009", "product_name": "Radiostyrd bil Turbo", "category": "Fordon", "brand": "Carson", "age_group": "6+", "price_sek": 499.0, "unit_cost": 270.0, "start_stock": 45, "reorder_point": 20, "reorder_quantity": 25, "location": "D-01", "popularity_weight": 3},
    {"product_id": "PRD-10010", "product_name": "Hot Wheels 5-pack", "category": "Fordon", "brand": "Mattel", "age_group": "3+", "price_sek": 129.0, "unit_cost": 60.0, "start_stock": 130, "reorder_point": 55, "reorder_quantity": 75, "location": "D-02", "popularity_weight": 8},
    {"product_id": "PRD-10046", "product_name": "Hot Wheels Bana Loop", "category": "Fordon", "brand": "Mattel", "age_group": "5+", "price_sek": 399.0, "unit_cost": 231.0, "start_stock": 45, "reorder_point": 20, "reorder_quantity": 25, "location": "D-03", "popularity_weight": 3},
    {"product_id": "PRD-10047", "product_name": "Matchbox 10-pack", "category": "Fordon", "brand": "Mattel", "age_group": "3+", "price_sek": 199.0, "unit_cost": 100.0, "start_stock": 60, "reorder_point": 25, "reorder_quantity": 35, "location": "D-04", "popularity_weight": 4},
    {"product_id": "PRD-10048", "product_name": "Grävmaskin", "category": "Fordon", "brand": "Bruder", "age_group": "4+", "price_sek": 499.0, "unit_cost": 289.0, "start_stock": 35, "reorder_point": 15, "reorder_quantity": 20, "location": "D-05", "popularity_weight": 2},
    {"product_id": "PRD-10049", "product_name": "Traktor med vagn", "category": "Fordon", "brand": "Bruder", "age_group": "4+", "price_sek": 649.0, "unit_cost": 376.0, "start_stock": 35, "reorder_point": 15, "reorder_quantity": 20, "location": "D-06", "popularity_weight": 2},
    {"product_id": "PRD-10050", "product_name": "Brandbil Metall", "category": "Fordon", "brand": "Siku", "age_group": "3+", "price_sek": 149.0, "unit_cost": 74.0, "start_stock": 45, "reorder_point": 20, "reorder_quantity": 25, "location": "D-07", "popularity_weight": 3},
    {"product_id": "PRD-10051", "product_name": "Radiostyrd drönare", "category": "Fordon", "brand": "Carson", "age_group": "10+", "price_sek": 799.0, "unit_cost": 463.0, "start_stock": 15, "reorder_point": 5, "reorder_quantity": 10, "location": "D-08", "popularity_weight": 1},
    {"product_id": "PRD-10052", "product_name": "Tågbana Startset", "category": "Fordon", "brand": "BRIO", "age_group": "3+", "price_sek": 699.0, "unit_cost": 405.0, "start_stock": 45, "reorder_point": 20, "reorder_quantity": 25, "location": "D-09", "popularity_weight": 3},
    {"product_id": "PRD-10053", "product_name": "Tåg med batteri", "category": "Fordon", "brand": "BRIO", "age_group": "3+", "price_sek": 249.0, "unit_cost": 144.0, "start_stock": 35, "reorder_point": 15, "reorder_quantity": 20, "location": "D-10", "popularity_weight": 2},
    {"product_id": "PRD-10054", "product_name": "Leksaksbil Polis", "category": "Fordon", "brand": "Siku", "age_group": "3+", "price_sek": 99.0, "unit_cost": 50.0, "start_stock": 45, "reorder_point": 20, "reorder_quantity": 25, "location": "D-11", "popularity_weight": 3},
]

# Pyssel (shelf E)
# fmt: off
CRAFTS = [
    {"product_id": "PRD-10011", "product_name": "Pärlplattor 3000 st", "category": "Pyssel", "brand": "Hama", "age_group": "5+", "price_sek": 129.0, "unit_cost": 55.0, "start_stock": 110, "reorder_point": 45, "reorder_quantity": 65, "location": "E-01", "popularity_weight": 7},
    {"product_id": "PRD-10012", "product_name": "Modellera 10 färger", "category": "Pyssel", "brand": "Play-Doh", "age_group": "3+", "price_sek": 179.0, "unit_cost": 80.0, "start_stock": 95, "reorder_point": 40, "reorder_quantity": 55, "location": "E-02", "popularity_weight": 6},
    {"product_id": "PRD-10055", "product_name": "Pärlor 6000 st", "category": "Pyssel", "brand": "Hama", "age_group": "5+", "price_sek": 199.0, "unit_cost": 100.0, "start_stock": 45, "reorder_point": 20, "reorder_quantity": 25, "location": "E-04", "popularity_weight": 3},
    {"product_id": "PRD-10056", "product_name": "Pärlplattor 4-pack", "category": "Pyssel", "brand": "Hama", "age_group": "5+", "price_sek": 79.0, "unit_cost": 40.0, "start_stock": 60, "reorder_point": 25, "reorder_quantity": 35, "location": "E-05", "popularity_weight": 4},
    {"product_id": "PRD-10057", "product_name": "Kritor 24 färger", "category": "Pyssel", "brand": "Djeco", "age_group": "3+", "price_sek": 89.0, "unit_cost": 44.0, "start_stock": 60, "reorder_point": 25, "reorder_quantity": 35, "location": "E-06", "popularity_weight": 4},
    {"product_id": "PRD-10058", "product_name": "Fingerfärg 6 färger", "category": "Pyssel", "brand": "Djeco", "age_group": "2+", "price_sek": 129.0, "unit_cost": 64.0, "start_stock": 45, "reorder_point": 20, "reorder_quantity": 25, "location": "E-07", "popularity_weight": 3},
    {"product_id": "PRD-10059", "product_name": "Smyckesset", "category": "Pyssel", "brand": "Djeco", "age_group": "6+", "price_sek": 199.0, "unit_cost": 100.0, "start_stock": 35, "reorder_point": 15, "reorder_quantity": 20, "location": "E-08", "popularity_weight": 2},
    {"product_id": "PRD-10060", "product_name": "Slime Kit", "category": "Pyssel", "brand": "Play-Doh", "age_group": "6+", "price_sek": 149.0, "unit_cost": 74.0, "start_stock": 60, "reorder_point": 25, "reorder_quantity": 35, "location": "E-09", "popularity_weight": 4},
    {"product_id": "PRD-10061", "product_name": "Modellera Glass Kiosk", "category": "Pyssel", "brand": "Play-Doh", "age_group": "3+", "price_sek": 249.0, "unit_cost": 144.0, "start_stock": 35, "reorder_point": 15, "reorder_quantity": 20, "location": "E-10", "popularity_weight": 2},
    {"product_id": "PRD-10062", "product_name": "Klistermärkesbok", "category": "Pyssel", "brand": "Djeco", "age_group": "4+", "price_sek": 79.0, "unit_cost": 40.0, "start_stock": 45, "reorder_point": 20, "reorder_quantity": 25, "location": "E-11", "popularity_weight": 3},
    {"product_id": "PRD-10063", "product_name": "Målarbok Djur", "category": "Pyssel", "brand": "Kärnan", "age_group": "3+", "price_sek": 49.0, "unit_cost": 24.0, "start_stock": 60, "reorder_point": 25, "reorder_quantity": 35, "location": "E-12", "popularity_weight": 4},
]

# Pussel (shelf E)
# fmt: off
PUZZLES = [
    {"product_id": "PRD-10015", "product_name": "Pussel 1000 bitar", "category": "Pussel", "brand": "Ravensburger", "age_group": "12+", "price_sek": 189.0, "unit_cost": 85.0, "start_stock": 60, "reorder_point": 25, "reorder_quantity": 35, "location": "E-03", "popularity_weight": 4},
    {"product_id": "PRD-10071", "product_name": "Pussel 500 bitar", "category": "Pussel", "brand": "Ravensburger", "age_group": "10+", "price_sek": 149.0, "unit_cost": 74.0, "start_stock": 60, "reorder_point": 25, "reorder_quantity": 35, "location": "E-13", "popularity_weight": 4},
    {"product_id": "PRD-10072", "product_name": "Pussel 100 bitar Djur", "category": "Pussel", "brand": "Ravensburger", "age_group": "6+", "price_sek": 99.0, "unit_cost": 50.0, "start_stock": 45, "reorder_point": 20, "reorder_quantity": 25, "location": "E-14", "popularity_weight": 3},
    {"product_id": "PRD-10073", "product_name": "Golvpussel 24 bitar", "category": "Pussel", "brand": "Ravensburger", "age_group": "3+", "price_sek": 129.0, "unit_cost": 64.0, "start_stock": 45, "reorder_point": 20, "reorder_quantity": 25, "location": "E-15", "popularity_weight": 3},
    {"product_id": "PRD-10074", "product_name": "3D-pussel Eiffeltornet", "category": "Pussel", "brand": "Ravensburger", "age_group": "10+", "price_sek": 299.0, "unit_cost": 173.0, "start_stock": 15, "reorder_point": 5, "reorder_quantity": 10, "location": "E-16", "popularity_weight": 1},
    {"product_id": "PRD-10075", "product_name": "Pussel 2000 bitar", "category": "Pussel", "brand": "Clementoni", "age_group": "14+", "price_sek": 229.0, "unit_cost": 133.0, "start_stock": 35, "reorder_point": 15, "reorder_quantity": 20, "location": "E-17", "popularity_weight": 2},
    {"product_id": "PRD-10076", "product_name": "Knoppussel Trä", "category": "Pussel", "brand": "Micki", "age_group": "1+", "price_sek": 99.0, "unit_cost": 50.0, "start_stock": 45, "reorder_point": 20, "reorder_quantity": 25, "location": "E-18", "popularity_weight": 3},
]

# Dockor (shelf F)
# fmt: off
DOLLS = [
    {"product_id": "PRD-10013", "product_name": "Barbie Dreamhouse", "category": "Dockor", "brand": "Mattel", "age_group": "3+", "price_sek": 1999.0, "unit_cost": 1200.0, "start_stock": 15, "reorder_point": 5, "reorder_quantity": 10, "location": "F-01", "popularity_weight": 1},
    {"product_id": "PRD-10014", "product_name": "Barbie Docka", "category": "Dockor", "brand": "Mattel", "age_group": "3+", "price_sek": 249.0, "unit_cost": 120.0, "start_stock": 110, "reorder_point": 45, "reorder_quantity": 65, "location": "F-02", "popularity_weight": 7},
    {"product_id": "PRD-10064", "product_name": "Barbie Husbil", "category": "Dockor", "brand": "Mattel", "age_group": "3+", "price_sek": 899.0, "unit_cost": 539.0, "start_stock": 15, "reorder_point": 5, "reorder_quantity": 10, "location": "F-03", "popularity_weight": 1},
    {"product_id": "PRD-10065", "product_name": "Ken Docka", "category": "Dockor", "brand": "Mattel", "age_group": "3+", "price_sek": 229.0, "unit_cost": 133.0, "start_stock": 45, "reorder_point": 20, "reorder_quantity": 25, "location": "F-04", "popularity_weight": 3},
    {"product_id": "PRD-10066", "product_name": "Babydocka 40 cm", "category": "Dockor", "brand": "Baby Born", "age_group": "3+", "price_sek": 599.0, "unit_cost": 347.0, "start_stock": 45, "reorder_point": 20, "reorder_quantity": 25, "location": "F-05", "popularity_weight": 3},
    {"product_id": "PRD-10067", "product_name": "Dockvagn", "category": "Dockor", "brand": "Baby Born", "age_group": "3+", "price_sek": 449.0, "unit_cost": 260.0, "start_stock": 35, "reorder_point": 15, "reorder_quantity": 20, "location": "F-06", "popularity_weight": 2},
    {"product_id": "PRD-10068", "product_name": "Docka med kläder", "category": "Dockor", "brand": "Corolle", "age_group": "3+", "price_sek": 349.0, "unit_cost": 202.0, "start_stock": 35, "reorder_point": 15, "reorder_quantity": 20, "location": "F-07", "popularity_weight": 2},
    {"product_id": "PRD-10069", "product_name": "Dockhus Trä", "category": "Dockor", "brand": "Hape", "age_group": "3+", "price_sek": 1499.0, "unit_cost": 899.0, "start_stock": 15, "reorder_point": 5, "reorder_quantity": 10, "location": "F-08", "popularity_weight": 1},
    {"product_id": "PRD-10070", "product_name": "Polly Pocket", "category": "Dockor", "brand": "Mattel", "age_group": "4+", "price_sek": 199.0, "unit_cost": 100.0, "start_stock": 45, "reorder_point": 20, "reorder_quantity": 25, "location": "F-09", "popularity_weight": 3},
]

# Utomhus (shelf G)
# fmt: off
OUTDOOR = [
    {"product_id": "PRD-10077", "product_name": "Hinkset Sandlåda", "category": "Utomhus", "brand": "Plasto", "age_group": "1+", "price_sek": 79.0, "unit_cost": 40.0, "start_stock": 60, "reorder_point": 25, "reorder_quantity": 35, "location": "G-01", "popularity_weight": 4},
    {"product_id": "PRD-10078", "product_name": "Vattenpistol", "category": "Utomhus", "brand": "Nerf", "age_group": "6+", "price_sek": 149.0, "unit_cost": 74.0, "start_stock": 45, "reorder_point": 20, "reorder_quantity": 25, "location": "G-02", "popularity_weight": 3},
    {"product_id": "PRD-10079", "product_name": "Såpbubblor Maskin", "category": "Utomhus", "brand": "Spirit of Air", "age_group": "3+", "price_sek": 199.0, "unit_cost": 100.0, "start_stock": 45, "reorder_point": 20, "reorder_quantity": 25, "location": "G-03", "popularity_weight": 3},
    {"product_id": "PRD-10080", "product_name": "Hoppboll", "category": "Utomhus", "brand": "Plasto", "age_group": "3+", "price_sek": 129.0, "unit_cost": 64.0, "start_stock": 35, "reorder_point": 15, "reorder_quantity": 20, "location": "G-04", "popularity_weight": 2},
    {"product_id": "PRD-10081", "product_name": "Kickboard", "category": "Utomhus", "brand": "Stiga", "age_group": "5+", "price_sek": 699.0, "unit_cost": 405.0, "start_stock": 35, "reorder_point": 15, "reorder_quantity": 20, "location": "G-05", "popularity_weight": 2},
    {"product_id": "PRD-10082", "product_name": "Fotboll Strl 4", "category": "Utomhus", "brand": "Select", "age_group": "6+", "price_sek": 249.0, "unit_cost": 144.0, "start_stock": 45, "reorder_point": 20, "reorder_quantity": 25, "location": "G-06", "popularity_weight": 3},
    {"product_id": "PRD-10083", "product_name": "Pulka", "category": "Utomhus", "brand": "Stiga", "age_group": "3+", "price_sek": 199.0, "unit_cost": 100.0, "start_stock": 35, "reorder_point": 15, "reorder_quantity": 20, "location": "G-07", "popularity_weight": 2},
    {"product_id": "PRD-10084", "product_name": "Badring", "category": "Utomhus", "brand": "Intex", "age_group": "3+", "price_sek": 59.0, "unit_cost": 30.0, "start_stock": 35, "reorder_point": 15, "reorder_quantity": 20, "location": "G-08", "popularity_weight": 2},
    {"product_id": "PRD-10085", "product_name": "Nerf Blaster", "category": "Utomhus", "brand": "Nerf", "age_group": "8+", "price_sek": 349.0, "unit_cost": 202.0, "start_stock": 60, "reorder_point": 25, "reorder_quantity": 35, "location": "G-09", "popularity_weight": 4},
    {"product_id": "PRD-10086", "product_name": "Kubb Spel", "category": "Utomhus", "brand": "Alga", "age_group": "6+", "price_sek": 299.0, "unit_cost": 173.0, "start_stock": 35, "reorder_point": 15, "reorder_quantity": 20, "location": "G-10", "popularity_weight": 2},
]

# Bebis (shelf H)
# fmt: off
BABY = [
    {"product_id": "PRD-10087", "product_name": "Skallra Trä", "category": "Bebis", "brand": "BRIO", "age_group": "0+", "price_sek": 99.0, "unit_cost": 50.0, "start_stock": 60, "reorder_point": 25, "reorder_quantity": 35, "location": "H-01", "popularity_weight": 4},
    {"product_id": "PRD-10088", "product_name": "Aktivitetsgym", "category": "Bebis", "brand": "Fisher-Price", "age_group": "0+", "price_sek": 599.0, "unit_cost": 347.0, "start_stock": 35, "reorder_point": 15, "reorder_quantity": 20, "location": "H-02", "popularity_weight": 2},
    {"product_id": "PRD-10089", "product_name": "Stapelringar", "category": "Bebis", "brand": "Fisher-Price", "age_group": "0+", "price_sek": 129.0, "unit_cost": 64.0, "start_stock": 45, "reorder_point": 20, "reorder_quantity": 25, "location": "H-03", "popularity_weight": 3},
    {"product_id": "PRD-10090", "product_name": "Badleksaker 5-pack", "category": "Bebis", "brand": "Plasto", "age_group": "0+", "price_sek": 89.0, "unit_cost": 44.0, "start_stock": 45, "reorder_point": 20, "reorder_quantity": 25, "location": "H-04", "popularity_weight": 3},
    {"product_id": "PRD-10091", "product_name": "Gåvagn", "category": "Bebis", "brand": "BRIO", "age_group": "1+", "price_sek": 699.0, "unit_cost": 405.0, "start_stock": 35, "reorder_point": 15, "reorder_quantity": 20, "location": "H-05", "popularity_weight": 2},
    {"product_id": "PRD-10092", "product_name": "Plockbox Former", "category": "Bebis", "brand": "Hape", "age_group": "1+", "price_sek": 199.0, "unit_cost": 100.0, "start_stock": 45, "reorder_point": 20, "reorder_quantity": 25, "location": "H-06", "popularity_weight": 3},
    {"product_id": "PRD-10093", "product_name": "Bitring", "category": "Bebis", "brand": "Teddykompaniet", "age_group": "0+", "price_sek": 69.0, "unit_cost": 34.0, "start_stock": 45, "reorder_point": 20, "reorder_quantity": 25, "location": "H-07", "popularity_weight": 3},
]

# Rollek (shelf I)
# fmt: off
ROLE_PLAY = [
    {"product_id": "PRD-10094", "product_name": "Leksakskök Trä", "category": "Rollek", "brand": "Hape", "age_group": "3+", "price_sek": 1299.0, "unit_cost": 779.0, "start_stock": 15, "reorder_point": 5, "reorder_quantity": 10, "location": "I-01", "popularity_weight": 1},
    {"product_id": "PRD-10095", "product_name": "Läkarväska", "category": "Rollek", "brand": "Micki", "age_group": "3+", "price_sek": 249.0, "unit_cost": 144.0, "start_stock": 45, "reorder_point": 20, "reorder_quantity": 25, "location": "I-02", "popularity_weight": 3},
    {"product_id": "PRD-10096", "product_name": "Verktygslåda", "category": "Rollek", "brand": "Bigjigs", "age_group": "3+", "price_sek": 299.0, "unit_cost": 173.0, "start_stock": 35, "reorder_point": 15, "reorder_quantity": 20, "location": "I-03", "popularity_weight": 2},
    {"product_id": "PRD-10097", "product_name": "Kassaapparat", "category": "Rollek", "brand": "Hape", "age_group": "3+", "price_sek": 349.0, "unit_cost": 202.0, "start_stock": 35, "reorder_point": 15, "reorder_quantity": 20, "location": "I-04", "popularity_weight": 2},
    {"product_id": "PRD-10098", "product_name": "Utklädnad Riddare", "category": "Rollek", "brand": "Kärnan", "age_group": "3+", "price_sek": 249.0, "unit_cost": 144.0, "start_stock": 35, "reorder_point": 15, "reorder_quantity": 20, "location": "I-05", "popularity_weight": 2},
    {"product_id": "PRD-10099", "product_name": "Utklädnad Prinsessa", "category": "Rollek", "brand": "Kärnan", "age_group": "3+", "price_sek": 249.0, "unit_cost": 144.0, "start_stock": 35, "reorder_point": 15, "reorder_quantity": 20, "location": "I-06", "popularity_weight": 2},
    {"product_id": "PRD-10100", "product_name": "Matset Trä", "category": "Rollek", "brand": "Micki", "age_group": "2+", "price_sek": 199.0, "unit_cost": 100.0, "start_stock": 45, "reorder_point": 20, "reorder_quantity": 25, "location": "I-07", "popularity_weight": 3},
]

# Vetenskap (shelf J)
# fmt: off
SCIENCE = [
    {"product_id": "PRD-10101", "product_name": "Kristallodling", "category": "Vetenskap", "brand": "Kosmos", "age_group": "8+", "price_sek": 199.0, "unit_cost": 100.0, "start_stock": 35, "reorder_point": 15, "reorder_quantity": 20, "location": "J-01", "popularity_weight": 2},
    {"product_id": "PRD-10102", "product_name": "Mikroskop Junior", "category": "Vetenskap", "brand": "Kosmos", "age_group": "8+", "price_sek": 399.0, "unit_cost": 231.0, "start_stock": 15, "reorder_point": 5, "reorder_quantity": 10, "location": "J-02", "popularity_weight": 1},
    {"product_id": "PRD-10103", "product_name": "Kemilåda", "category": "Vetenskap", "brand": "Kosmos", "age_group": "10+", "price_sek": 349.0, "unit_cost": 202.0, "start_stock": 15, "reorder_point": 5, "reorder_quantity": 10, "location": "J-03", "popularity_weight": 1},
    {"product_id": "PRD-10104", "product_name": "Programmerbar Robot", "category": "Vetenskap", "brand": "Kosmos", "age_group": "8+", "price_sek": 899.0, "unit_cost": 539.0, "start_stock": 15, "reorder_point": 5, "reorder_quantity": 10, "location": "J-04", "popularity_weight": 1},
]

# fmt: off
PRODUCTS = [
    *BUILDING_BLOCKS,
    *BOARD_GAMES,
    *PLUSH,
    *VEHICLES,
    *CRAFTS,
    *PUZZLES,
    *DOLLS,
    *OUTDOOR,
    *BABY,
    *ROLE_PLAY,
    *SCIENCE,
]


def get_products() -> pd.DataFrame:
    """Return the store's product catalog as a DataFrame."""
    return pd.DataFrame(PRODUCTS)


def get_store() -> dict:
    """Return the store's details."""
    return STORE
