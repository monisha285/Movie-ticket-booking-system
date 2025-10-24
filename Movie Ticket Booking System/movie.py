import sqlite3
from datetime import datetime

# -----------------------------
# Database Setup
# -----------------------------
conn = sqlite3.connect("movie_booking.db")
cursor = conn.cursor()

# Users table
cursor.execute('''CREATE TABLE IF NOT EXISTS Users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE,
    phone TEXT
)''')

# Movies table
cursor.execute('''CREATE TABLE IF NOT EXISTS Movies (
    movie_id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    genre TEXT,
    duration INTEGER  -- in minutes
)''')

# Shows table
cursor.execute('''CREATE TABLE IF NOT EXISTS Shows (
    show_id INTEGER PRIMARY KEY AUTOINCREMENT,
    movie_id INTEGER,
    show_time TEXT,
    total_seats INTEGER,
    available_seats INTEGER,
    FOREIGN KEY(movie_id) REFERENCES Movies(movie_id)
)''')

# Bookings table
cursor.execute('''CREATE TABLE IF NOT EXISTS Bookings (
    booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    show_id INTEGER,
    seats_booked INTEGER,
    booking_time TEXT,
    FOREIGN KEY(user_id) REFERENCES Users(user_id),
    FOREIGN KEY(show_id) REFERENCES Shows(show_id)
)''')

conn.commit()

# -----------------------------
# CRUD FUNCTIONS
# -----------------------------

# Users
def add_user():
    name = input("Enter Name: ")
    email = input("Enter Email: ")
    phone = input("Enter Phone: ")
    cursor.execute("INSERT INTO Users (name, email, phone) VALUES (?, ?, ?)", (name, email, phone))
    conn.commit()
    print("✅ User added")

def view_users():
    cursor.execute("SELECT * FROM Users")
    for u in cursor.fetchall():
        print(u)

# Movies
def add_movie():
    title = input("Enter Movie Title: ")
    genre = input("Enter Genre: ")
    duration = int(input("Enter Duration (in minutes): "))
    cursor.execute("INSERT INTO Movies (title, genre, duration) VALUES (?, ?, ?)", (title, genre, duration))
    conn.commit()
    print("✅ Movie added")

def view_movies():
    cursor.execute("SELECT * FROM Movies")
    for m in cursor.fetchall():
        print(m)

def update_movie():
    view_movies()
    movie_id = int(input("Enter Movie ID to update: "))
    title = input("New Title: ")
    genre = input("New Genre: ")
    duration = int(input("New Duration: "))
    cursor.execute("UPDATE Movies SET title=?, genre=?, duration=? WHERE movie_id=?", (title, genre, duration, movie_id))
    conn.commit()
    print("✅ Movie updated")

def delete_movie():
    view_movies()
    movie_id = int(input("Enter Movie ID to delete: "))
    cursor.execute("DELETE FROM Movies WHERE movie_id=?", (movie_id,))
    cursor.execute("DELETE FROM Shows WHERE movie_id=?", (movie_id,))
    conn.commit()
    print("✅ Movie deleted")

# Shows
def add_show():
    view_movies()
    movie_id = int(input("Enter Movie ID: "))
    show_time = input("Enter Show Time (YYYY-MM-DD HH:MM): ")
    total_seats = int(input("Enter Total Seats: "))
    cursor.execute("INSERT INTO Shows (movie_id, show_time, total_seats, available_seats) VALUES (?, ?, ?, ?)",
                   (movie_id, show_time, total_seats, total_seats))
    conn.commit()
    print("✅ Show added")

def view_shows():
    cursor.execute('''SELECT s.show_id, m.title, s.show_time, s.total_seats, s.available_seats 
                      FROM Shows s JOIN Movies m ON s.movie_id = m.movie_id''')
    for s in cursor.fetchall():
        print(s)

# Bookings
def book_ticket():
    view_users()
    user_id = int(input("Enter User ID: "))
    view_shows()
    show_id = int(input("Enter Show ID: "))
    seats = int(input("Number of Seats to Book: "))

    # Check availability
    cursor.execute("SELECT available_seats FROM Shows WHERE show_id=?", (show_id,))
    available = cursor.fetchone()[0]
    if seats > available:
        print("❌ Not enough seats available")
        return

    # Book
    cursor.execute("INSERT INTO Bookings (user_id, show_id, seats_booked, booking_time) VALUES (?, ?, ?, ?)",
                   (user_id, show_id, seats, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    cursor.execute("UPDATE Shows SET available_seats = available_seats - ? WHERE show_id=?", (seats, show_id))
    conn.commit()
    print("✅ Booking Confirmed")

def cancel_booking():
    cursor.execute('''SELECT b.booking_id, u.name, m.title, s.show_time, b.seats_booked
                      FROM Bookings b
                      JOIN Users u ON b.user_id = u.user_id
                      JOIN Shows s ON b.show_id = s.show_id
                      JOIN Movies m ON s.movie_id = m.movie_id''')
    bookings = cursor.fetchall()
    for b in bookings:
        print(b)
    booking_id = int(input("Enter Booking ID to Cancel: "))

    # Restore seats
    cursor.execute("SELECT show_id, seats_booked FROM Bookings WHERE booking_id=?", (booking_id,))
    show_id, seats_booked = cursor.fetchone()
    cursor.execute("UPDATE Shows SET available_seats = available_seats + ? WHERE show_id=?", (seats_booked, show_id))

    # Delete booking
    cursor.execute("DELETE FROM Bookings WHERE booking_id=?", (booking_id,))
    conn.commit()
    print("❌ Booking Cancelled")

def view_bookings():
    cursor.execute('''SELECT b.booking_id, u.name, m.title, s.show_time, b.seats_booked, b.booking_time
                      FROM Bookings b
                      JOIN Users u ON b.user_id = u.user_id
                      JOIN Shows s ON b.show_id = s.show_id
                      JOIN Movies m ON s.movie_id = m.movie_id''')
    for b in cursor.fetchall():
        print(b)

# -----------------------------
# REPORTS
# -----------------------------
def popular_movies():
    cursor.execute('''SELECT m.title, SUM(b.seats_booked) as total_booked
                      FROM Bookings b
                      JOIN Shows s ON b.show_id = s.show_id
                      JOIN Movies m ON s.movie_id = m.movie_id
                      GROUP BY m.title
                      ORDER BY total_booked DESC''')
    for r in cursor.fetchall():
        print(r)

def revenue_by_movie():
    price_per_seat = float(input("Enter Price per Seat: "))
    cursor.execute('''SELECT m.title, SUM(b.seats_booked * ?) as revenue
                      FROM Bookings b
                      JOIN Shows s ON b.show_id = s.show_id
                      JOIN Movies m ON s.movie_id = m.movie_id
                      GROUP BY m.title''', (price_per_seat,))
    for r in cursor.fetchall():
        print(r)

def show_occupancy():
    cursor.execute('''SELECT m.title, s.show_time, s.total_seats, s.available_seats
                      FROM Shows s
                      JOIN Movies m ON s.movie_id = m.movie_id''')
    for r in cursor.fetchall():
        print(r)

def search_movies():
    keyword = input("Enter Movie Title or Genre: ")
    cursor.execute("SELECT * FROM Movies WHERE title LIKE ? OR genre LIKE ?", ('%'+keyword+'%', '%'+keyword+'%'))
    for m in cursor.fetchall():
        print(m)

def booking_history():
    view_users()
    user_id = int(input("Enter User ID to see Booking History: "))
    cursor.execute('''SELECT b.booking_id, m.title, s.show_time, b.seats_booked, b.booking_time
                      FROM Bookings b
                      JOIN Shows s ON b.show_id = s.show_id
                      JOIN Movies m ON s.movie_id = m.movie_id
                      WHERE b.user_id=?''', (user_id,))
    for r in cursor.fetchall():
        print(r)

# -----------------------------
# MENU
# -----------------------------
def menu():
    while True:
        print("\n--- Movie Ticket Booking System ---")
        print("1. Manage Users")
        print("2. Manage Movies")
        print("3. Manage Shows")
        print("4. Bookings")
        print("5. Reports")
        print("6. Search Movies")
        print("7. Exit")
        choice = input("Enter Choice: ")

        if choice == "1":
            print("a. Add User\nb. View Users")
            sub = input("Choice: ")
            if sub == "a": add_user()
            elif sub == "b": view_users()
        elif choice == "2":
            print("a. Add Movie\nb. View Movies\nc. Update Movie\nd. Delete Movie")
            sub = input("Choice: ")
            if sub == "a": add_movie()
            elif sub == "b": view_movies()
            elif sub == "c": update_movie()
            elif sub == "d": delete_movie()
        elif choice == "3":
            print("a. Add Show\nb. View Shows")
            sub = input("Choice: ")
            if sub == "a": add_show()
            elif sub == "b": view_shows()
        elif choice == "4":
            print("a. Book Ticket\nb. Cancel Booking\nc. View Bookings")
            sub = input("Choice: ")
            if sub == "a": book_ticket()
            elif sub == "b": cancel_booking()
            elif sub == "c": view_bookings()
        elif choice == "5":
            print("a. Popular Movies\nb. Revenue by Movie\nc. Show Occupancy")
            sub = input("Choice: ")
            if sub == "a": popular_movies()
            elif sub == "b": revenue_by_movie()
            elif sub == "c": show_occupancy()
        elif choice == "6":
            search_movies()
        elif choice == "7":
            print("Exiting...")
            break
        else:
            print("❌ Invalid Choice")

# -----------------------------
# RUN SYSTEM
# -----------------------------
if __name__ == "__main__":
    menu()
