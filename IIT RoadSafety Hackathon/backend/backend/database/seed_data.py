import psycopg2
from psycopg2.extras import execute_values
from geopy.distance import geodesic

# Sample data for Chennai, India (BIMSTEC)
CHENNAI_TRAUMA_CENTERS = [
    ("Apollo Hospital", "Greams Road, Chennai", "044-28290200", 500, "I", 13.0711, 80.2489),
    ("MIOT Hospital", "Mount Poonamallee Rd", "044-42002288", 400, "I", 13.0312, 80.1775),
    ("Government General Hospital", "Park Town", "044-25305000", 1000, "II", 13.0827, 80.2850),
]

CHENNAI_AMBULANCES = [
    ("LifeLine Ambulance", "RoundTable", "9884012345", 13.0450, 80.2300),
    ("108 Emergency", "Govt Service", "108", 13.0820, 80.2820),
    ("Stanley Ambulance", "Stanley Hospital", "044-25281350", 13.0900, 80.2750),
]

def seed_database():
    conn = psycopg2.connect("postgresql://user:pass@localhost/acciaid")
    cur = conn.cursor()
    
    # Seed trauma centers
    for center in CHENNAI_TRAUMA_CENTERS:
        cur.execute("""
            INSERT INTO trauma_centers (name, address, phone, capacity, level, geom)
            VALUES (%s, %s, %s, %s, %s, ST_SetSRID(ST_MakePoint(%s, %s), 4326))
        """, center)
    
    # Seed ambulances
    for amb in CHENNAI_AMBULANCES:
        cur.execute("""
            INSERT INTO ambulances (name, provider, phone, available, current_lat, current_lon, geom)
            VALUES (%s, %s, %s, TRUE, %s, %s, ST_SetSRID(ST_MakePoint(%s, %s), 4326))
        """, (amb[0], amb[1], amb[2], amb[3], amb[4], amb[3], amb[4]))
    
    conn.commit()
    cur.close()
    conn.close()
    print("Database seeded successfully!")

if __name__ == "__main__":
    seed_database()