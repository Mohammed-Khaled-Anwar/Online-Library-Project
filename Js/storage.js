(function () {
  "use strict";

  var keys = {
    users: "ol_users",
    books: "ol_books",
    userId: "ol_user_id_counter",
    bookId: "ol_book_id_counter",
  };

  function keyFor(type) {
    if (type === "users") return keys.users;
    if (type === "books") return keys.books;
    throw new Error("Unknown record type.");
  }

  function counterKeyFor(type) {
    if (type === "users") return keys.userId;
    if (type === "books") return keys.bookId;
    throw new Error("Unknown record type.");
  }

  function read(type) {
    var stored = localStorage.getItem(keyFor(type));
    if (!stored) return [];

    try {
      var records = JSON.parse(stored);
      return Array.isArray(records) ? records : [];
    } catch (error) {
      return [];
    }
  }

  function write(type, records) {
    localStorage.setItem(keyFor(type), JSON.stringify(records));
  }

  function getAll(type) {
    return read(type);
  }

  function getById(type, id) {
    var numericId = Number(id);
    return read(type).find(function (record) {
      return Number(record.id) === numericId;
    }) || null;
  }

  function insert(type, record) {
    var records = read(type);
    var counterKey = counterKeyFor(type);
    var largestId = 0;
    var i;

    for (i = 0; i < records.length; i += 1) {
      if (Number(records[i].id) > largestId) largestId = Number(records[i].id);
    }

    var nextId = Number(localStorage.getItem(counterKey)) || 1;
    if (nextId <= largestId) nextId = largestId + 1;

    var savedRecord = Object.assign({}, record, { id: nextId });
    records.push(savedRecord);
    write(type, records);
    localStorage.setItem(counterKey, String(nextId + 1));
    return savedRecord;
  }

  function update(type, id, changes) {
    var records = read(type);
    var numericId = Number(id);
    var i;

    for (i = 0; i < records.length; i += 1) {
      if (Number(records[i].id) === numericId) {
        var updated = Object.assign({}, records[i], changes, { id: records[i].id });
        if (type === "books" && records[i].createdBy !== undefined) {
          updated.createdBy = records[i].createdBy;
        }
        records[i] = updated;
        write(type, records);
        return updated;
      }
    }
    return null;
  }

  function remove(type, id) {
    var records = read(type);
    var numericId = Number(id);
    var remaining = records.filter(function (record) {
      return Number(record.id) !== numericId;
    });

    if (remaining.length === records.length) return false;
    write(type, remaining);
    return true;
  }

  function find(type, testFunction) {
    return read(type).find(testFunction) || null;
  }

  function borrowBook(id, userId) {
    var book = getById("books", id);
    if (!book) return { success: false, reason: "missing" };
    if (book.status !== "Available") return { success: false, reason: "unavailable" };
    var updated = update("books", book.id, {
      status: "Borrowed",
      borrowedBy: Number(userId),
      borrowDate: new Date().toISOString(),
    });
    return { success: Boolean(updated), book: updated };
  }

  function returnBook(id, userId) {
    var book = getById("books", id);
    if (!book) return { success: false, reason: "missing" };
    if (book.status !== "Borrowed" || Number(book.borrowedBy) !== Number(userId)) {
      return { success: false, reason: "not-owner" };
    }
    var updated = update("books", book.id, {
      status: "Available",
      borrowedBy: null,
      borrowDate: null,
    });
    return { success: Boolean(updated), book: updated };
  }

  window.LibraryStorage = {
    keys: keys,
    getAll: getAll,
    getById: getById,
    insert: insert,
    update: update,
    remove: remove,
    find: find,
    borrowBook: borrowBook,
    returnBook: returnBook,
  };
})();
