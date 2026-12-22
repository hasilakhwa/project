"""Hand-written data structures used by the Smart Library Management System."""


# ---------- Linked List: stores all books ----------
class ListNode:
    def __init__(self, data):
        self.data = data
        self.next = None


class LinkedList:
    def __init__(self):
        self.head = None

    def append(self, data):
        node = ListNode(data)
        if self.head is None:
            self.head = node
            return
        current = self.head
        while current.next:
            current = current.next
        current.next = node

    def remove(self, book_id):
        previous, current = None, self.head
        while current:
            if current.data["id"] == book_id:
                if previous:
                    previous.next = current.next
                else:
                    self.head = current.next
                return True
            previous, current = current, current.next
        return False

    def to_list(self):
        items, current = [], self.head
        while current:
            items.append(current.data)
            current = current.next
        return items


# ---------- Queue (FIFO): waiting list for an issued book ----------
class Queue:
    def __init__(self):
        self.front = None
        self.rear = None

    def enqueue(self, data):
        node = ListNode(data)
        if self.rear is None:
            self.front = self.rear = node
            return
        self.rear.next = node
        self.rear = node

    def dequeue(self):
        if self.front is None:
            return None
        data = self.front.data
        self.front = self.front.next
        if self.front is None:
            self.rear = None
        return data

    def to_list(self):
        items, current = [], self.front
        while current:
            items.append(current.data)
            current = current.next
        return items


# ---------- Stack (LIFO): undo history ----------
class Stack:
    def __init__(self):
        self.top = None

    def push(self, data):
        node = ListNode(data)
        node.next = self.top
        self.top = node

    def pop(self):
        if self.top is None:
            return None
        data = self.top.data
        self.top = self.top.next
        return data

    def to_list(self):
        items, current = [], self.top
        while current:
            items.append(current.data)
            current = current.next
        return items


# ---------- Binary Search Tree: fast search by book ID ----------
class TreeNode:
    def __init__(self, book):
        self.book = book
        self.left = None
        self.right = None


class BST:
    def __init__(self):
        self.root = None

    def insert(self, book):
        self.root = self._insert(self.root, book)

    def _insert(self, node, book):
        if node is None:
            return TreeNode(book)
        if book["id"] < node.book["id"]:
            node.left = self._insert(node.left, book)
        elif book["id"] > node.book["id"]:
            node.right = self._insert(node.right, book)
        return node

    def search(self, book_id):
        """Return (book or None, list of visited IDs)."""
        node, path = self.root, []
        while node:
            path.append(node.book["id"])
            if book_id == node.book["id"]:
                return node.book, path
            node = node.left if book_id < node.book["id"] else node.right
        return None, path

    def delete(self, book_id):
        self.root = self._delete(self.root, book_id)

    def _delete(self, node, book_id):
        if node is None:
            return None
        if book_id < node.book["id"]:
            node.left = self._delete(node.left, book_id)
        elif book_id > node.book["id"]:
            node.right = self._delete(node.right, book_id)
        else:
            if node.left is None:
                return node.right
            if node.right is None:
                return node.left
            successor = node.right
            while successor.left:
                successor = successor.left
            node.book = successor.book
            node.right = self._delete(node.right, successor.book["id"])
        return node

    def inorder(self):
        result = []

        def walk(node):
            if node:
                walk(node.left)
                result.append(node.book)
                walk(node.right)

        walk(self.root)
        return result


# ---------- String matching: search by title or author ----------
def contains(text, pattern):
    """Naive substring search, case-insensitive."""
    text, pattern = text.lower(), pattern.lower()
    n, m = len(text), len(pattern)
    for i in range(n - m + 1):
        j = 0
        while j < m and text[i + j] == pattern[j]:
            j += 1
        if j == m:
            return True
    return False
