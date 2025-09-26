import psycopg2

class DataConnect:
    def __init__(self, dbname, user, password="123", host="localhost", port=5432):
        self.connection = psycopg2.connect(
            dbname=dbname,
            user=user,
            password=password,
            host=host,
            port=port
        )
        self.cursor = self.connection.cursor()

    # --- User qo‘shish ---
    def add_user(self, fullname, phone):
        query = """
        INSERT INTO users(fullname, phone)
        VALUES (%s, %s)
        RETURNING id;
        """
        self.cursor.execute(query, (fullname, phone))
        user_id = self.cursor.fetchone()[0]
        self.connection.commit()
        return user_id

    # --- Card qo‘shish ---
    def add_card(self, user_id, card_number, pin_code, balance=0):
        query = """
        INSERT INTO cards(user_id, card_number, pin_code, balance)
        VALUES (%s, %s, %s, %s)
        RETURNING id;
        """
        self.cursor.execute(query, (user_id, card_number, pin_code, balance))
        card_id = self.cursor.fetchone()[0]
        self.connection.commit()
        return card_id


def admin_menu():
    db = DataConnect(dbname="bankomat", user="postgres", password="123")

    while True:
        print("\n--- ADMIN PANEL ---")
        print("1. User qo‘shish")
        print("2. Card qo‘shish")
        print("0. Chiqish")

        choice = input("Tanlang: ")

        if choice == "1":
            fullname = input("Ism Familiya: ")
            phone = input("Telefon: ")
            user_id = db.add_user(fullname, phone)
            print(f" User qo‘shildi, id = {user_id}")

        elif choice == "2":
            user_id = int(input("User ID: "))
            card_number = input("Karta raqam (16xona): ")
            pin_code = input("PIN (4xona): ")
            balance = float(input("Boshlang‘ich balans: "))
            card_id = db.add_card(user_id, card_number, pin_code, balance)
            print(f" Card qo‘shildi, id = {card_id}")

        elif choice == "0":
            print("Admin panel tugadi!")
            break

        else:
            print(" Noto‘g‘ri tanlov!")


if __name__ == "__main__":
    admin_menu()
