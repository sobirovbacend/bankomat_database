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

    def add_bankomat(self, location, status="active"):
        query = """
        INSERT INTO bankomat(location, status)
        VALUES (%s, %s)
        RETURNING id;
        """
        self.cursor.execute(query, (location, status))
        bankomat_id = self.cursor.fetchone()[0]
        self.connection.commit()
        return bankomat_id

    def get_balance(self, card_number, pin_code):
        query = """
        SELECT balance FROM cards
        WHERE card_number=%s AND pin_code=%s
        """
        self.cursor.execute(query, (card_number, pin_code))
        result = self.cursor.fetchone()
        if result:
            return result[0]
        return None

    def withdraw(self, card_number, pin_code, amount, bankomat_id):
        query = "SELECT id, balance FROM cards WHERE card_number=%s AND pin_code=%s"
        self.cursor.execute(query, (card_number, pin_code))
        card = self.cursor.fetchone()

        if not card:
            return " Noto‘g‘ri karta yoki pin!"

        card_id, balance = card
        if balance < amount:
            return " Balans yetarli emas!"

        update_query = "UPDATE cards SET balance = balance - %s WHERE id=%s"
        self.cursor.execute(update_query, (amount, card_id))

        tranz_query = """
        INSERT INTO tranzaksiya(card_id, bankomat_id, type, amount)
        VALUES (%s, %s, 'yechildi', %s)
        """
        self.cursor.execute(tranz_query, (card_id, bankomat_id, amount))
        self.connection.commit()
        return " Pul yechildi!"

    def deposit(self, card_number, pin_code, amount, bankomat_id):
        query = "SELECT id FROM cards WHERE card_number=%s AND pin_code=%s"
        self.cursor.execute(query, (card_number, pin_code))
        card = self.cursor.fetchone()

        if not card:
            return " Noto‘g‘ri karta yoki pin!"

        card_id = card[0]

        update_query = "UPDATE cards SET balance = balance + %s WHERE id=%s"
        self.cursor.execute(update_query, (amount, card_id))

        tranz_query = """
        INSERT INTO tranzaksiya(card_id, bankomat_id, type, amount)
        VALUES (%s, %s, 'depozitqilindi', %s)
        """
        self.cursor.execute(tranz_query, (card_id, bankomat_id, amount))
        self.connection.commit()
        return " Pul qo‘yildi!"


def atm_menu():
    db = DataConnect(dbname="bankomat", user="postgres", password="123")

    # Kartani tiqish
    card_number = input(" Kartani kiriting (raqam): ")
    pin_code = input(" PIN-kodni kiriting: ")

    # PIN tekshirish
    balance = db.get_balance(card_number, pin_code)
    if balance is None:
        print(" Noto‘g‘ri karta yoki PIN!")
        return

    print(" Karta tasdiqlandi!")

    bankomat_id = db.add_bankomat("Toshkent Chilonzor")


    while True:
        print("\n--- BANKOMAT MENU ---")
        print("1. Balansni ko‘rish")
        print("2. Pul yechish")
        print("3. Pul qo‘yish (depozit)")
        print("0. Chiqish")

        choice = input("Tanlang: ")

        if choice == "1":
            balance = db.get_balance(card_number, pin_code)
            print(f"💰 Balans: {balance}")

        elif choice == "2":
            amount = float(input("Summani kiriting: "))
            print(db.withdraw(card_number, pin_code, amount, bankomat_id))

        elif choice == "3":
            amount = float(input("Summani kiriting: "))
            print(db.deposit(card_number, pin_code, amount, bankomat_id))

        elif choice == "0":
            print("Dastur tugadi! Kartani oling.")
            break

        else:
            print(" Noto‘g‘ri tanlov!")


if __name__ == "__main__":
    atm_menu()
