import psycopg2
import json
import csv
from connect import connect  # connect.py файлынан функцияны шақыру

def get_connection():
    """connect.py модулі арқылы базаға қосылу"""
    return connect()

# 1. ПАГИНАЦИЯ ФУНКЦИЯСЫ (Pagination)
def view_contacts_paginated():
    page_size = 5  
    current_page = 0
    
    while True:
        conn = get_connection()
        if not conn: break
        cur = conn.cursor()
        offset = current_page * page_size
        
        # Сұрыптауды (ORDER BY name) қоса отырып шығару
        cur.execute("SELECT name, email FROM contacts ORDER BY name LIMIT %s OFFSET %s", (page_size, offset))
        rows = cur.fetchall()
        
        print(f"\n--- Бет {current_page + 1} ---")
        if not rows:
            print("Бұл бетте ештеңе жоқ.")
        for row in rows:
            print(f"Аты: {row[0]}, Email: {row[1]}")
            
        print("\n[n] Келесі бет, [p] Алдыңғы бет, [q] Шығу")
        choice = input("Таңдауыңыз: ").lower()
        
        cur.close()
        conn.close()
        
        if choice == 'n':
            current_page += 1
        elif choice == 'p':
            if current_page > 0: current_page -= 1
        elif choice == 'q':
            break

# 2. JSON ЭКСПОРТ (Export to JSON)
def export_json():
    conn = get_connection()
    if not conn: return
    cur = conn.cursor()
    query = """
    SELECT c.name, c.email, c.birthday, g.name as group_name, 
           ARRAY_AGG(p.phone || ' (' || p.type || ')') as phone_list
    FROM contacts c
    LEFT JOIN groups g ON c.group_id = g.id
    LEFT JOIN phones p ON c.id = p.contact_id
    GROUP BY c.id, g.name;
    """
    cur.execute(query)
    rows = cur.fetchall()
    
    data = []
    for row in rows:
        data.append({
            "name": row[0],
            "email": row[1],
            "birthday": str(row[2]) if row[2] else None,
            "group": row[3],
            "phones": row[4] if row[4] != [None] else []
        })
    
    with open("contacts_export.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
        
    print("\n✅ Мәліметтер 'contacts_export.json' файлына сақталды!")
    cur.close()
    conn.close()

# 3. ІЗДЕУ ФУНКЦИЯСЫ (Advanced Search)
def search_contacts_ui():
    query = input("\nІздеу (аты, email немесе телефон): ")
    conn = get_connection()
    if not conn: return
    cur = conn.cursor()
    # Базадағы search_contacts(text) функциясын шақыру
    cur.execute("SELECT * FROM search_contacts(%s)", (query,))
    results = cur.fetchall()
    
    if not results:
        print("❌ Ештеңе табылмады.")
    else:
        print("\n--- Табылған контактілер ---")
        for res in results:
            print(f"ID: {res[0]} | Аты: {res[1]} | Email: {res[2]} | Телефон: {res[3]}")
            
    cur.close()
    conn.close()

# 4. ТЕЛЕФОН ҚОСУ (Stored Procedure: add_phone)
def add_phone_ui():
    name = input("Контакт аты: ")
    phone = input("Жаңа телефон нөмірі: ")
    p_type = input("Түрі (home, work, mobile): ")
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("CALL add_phone(%s, %s, %s)", (name, phone, p_type))
        conn.commit()
        print("✅ Телефон нөмірі сәтті қосылды!")
        cur.close()
        conn.close()
    except Exception as e:
        print(f"❌ Қате: {e}")

# 5. CSV-ДАН ИМПОРТТАУ (CSV Import)
def import_csv_ui():
    try:
        conn = get_connection()
        cur = conn.cursor()
        with open('contacts.csv', mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Қарапайым логика: тек контактіні қосу
                cur.execute(
                    "INSERT INTO contacts (name, email, birthday) VALUES (%s, %s, %s) ON CONFLICT DO NOTHING",
                    (row['name'], row['email'], row['birthday'])
                )
        conn.commit()
        print("✅ CSV-дан мәліметтер жүктелді!")
        cur.close()
        conn.close()
    except FileNotFoundError:
        print("❌ contacts.csv файлы табылмады!")

# НЕГІЗГІ МЕНЮ
def main_menu():
    while True:
        print("\n===== TSIS 1: PHONEBOOK MENU =====")
        print("1. Контактілерді көру (Pagination)")
        print("2. Жаңа телефон қосу (Procedure: add_phone)")
        print("3. Іздеу (Search by name/email/phone)")
        print("4. Экспорт JSON (Export)")
        print("5. Импорт CSV (Import)")
        print("6. Шығу")
        
        cmd = input("\nӘрекетті таңдаңыз: ")
        
        if cmd == '1':
            view_contacts_paginated()
        elif cmd == '2':
            add_phone_ui()
        elif cmd == '3':
            search_contacts_ui()
        elif cmd == '4':
            export_json()
        elif cmd == '5':
            import_csv_ui()
        elif cmd == '6':
            print("Сау болыңыз!")
            break
        else:
            print("❌ Қате таңдау, қайта көріңіз.")

if __name__ == "__main__":
    main_menu()