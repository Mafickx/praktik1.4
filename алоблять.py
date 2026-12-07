class Book:
    def __init__(self, title, author, year, isbn, status="доступна"):
        self.title = title
        self.author = author
        self.year = year
        self.isbn = isbn
        self.status = status


class Reader:
    def __init__(self, name):
        self.name = name
        self.history = []


class Library:
    def __init__(self):
        self.books = []
        self.readers = []

    def add_reader(self, reader):
        if reader not in self.readers:
            self.readers.append(reader)

    def add_book(self, book):
        for b in self.books:
            if b.isbn == book.isbn:
                return False
        self.books.append(book)
        return True

    def remove_book(self, isbn):
        for b in self.books:
            if b.isbn == isbn:
                self.books.remove(b)
                return True
        return False

    def search(self, author=None, title=None, year=None):
        result = []
        for b in self.books:
            if author is not None and b.author != author:
                continue
            if title is not None and b.title != title:
                continue
            if year is not None and b.year != year:
                continue
            result.append(b)
        return result

    def borrow_book(self, isbn, reader):
        for b in self.books:
            if b.isbn == isbn and b.status == "доступна":
                b.status = "выдана"
                self.add_reader(reader)
                reader.history.append(f"Взята: {b.title} ({b.isbn})")
                return True
        return False

    def return_book(self, isbn, reader):
        for b in self.books:
            if b.isbn == isbn and b.status == "выдана":
                b.status = "доступна"
                reader.history.append(f"Возвращена: {b.title} ({b.isbn})")
                return True
        return False

    def show_available_books(self):
        return [b for b in self.books if b.status == "доступна"]


lib = Library()
reader1 = Reader("Алексей")

b1 = Book("Преступление и наказание", "Ф. М. Достоевский", 1866, "978-5-17-090643-7")
b2 = Book("Мастер и Маргарита", "М. А. Булгаков", 1967, "978-5-389-06256-6")
b3 = Book("Дубликат", "Автор", 2000, "978-5-17-090643-7")

lib.add_book(b1)
lib.add_book(b2)
lib.add_book(b3)

lib.borrow_book("978-5-17-090643-7", reader1)
print([b.title for b in lib.show_available_books()])

lib.return_book("978-5-17-090643-7", reader1)
print(reader1.history)
