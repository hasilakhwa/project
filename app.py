"""Smart Library Management System - a DSA project built with Python and Streamlit."""
import streamlit as st

from data_structures import BST, LinkedList, Queue, Stack, contains

SAMPLE_BOOKS = [
    (50, "Data Structures in Python", "Goodrich"),
    (30, "Clean Code", "Robert Martin"),
    (70, "Introduction to Algorithms", "Cormen"),
    (20, "Python Crash Course", "Eric Matthes"),
    (40, "Operating System Concepts", "Silberschatz"),
    (60, "Computer Networks", "Tanenbaum"),
    (80, "Database System Concepts", "Korth"),
]

state = st.session_state


def build(records):
    """Create the linked list and BST from plain book records."""
    books, tree = LinkedList(), BST()
    for record in records:
        waiting = Queue()
        for name in record["waiting"]:
            waiting.enqueue(name)
        book = {**record, "waiting": waiting}
        books.append(book)
        tree.insert(book)  # both structures share the same book
    state.books, state.tree = books, tree


def snapshot(action):
    """Push the current library onto the undo stack."""
    records = [{**b, "waiting": b["waiting"].to_list()} for b in state.books.to_list()]
    state.history.push((action, records))


def done(message):
    state.message = message
    st.rerun()


def rows(books):
    return [
        {
            "ID": b["id"],
            "Title": b["title"],
            "Author": b["author"],
            "Status": f"Issued to {b['issued_to']}" if b["issued_to"] else "Available",
            "Waiting": len(b["waiting"].to_list()),
        }
        for b in books
    ]


def tree_dot(root):
    lines = ["digraph { node [shape=circle];"]

    def walk(node):
        key = node.book["id"]
        lines.append(f"n{key} [label={key}];")
        if not (node.left or node.right):
            return
        for side, child in (("L", node.left), ("R", node.right)):
            if child:
                lines.append(f"n{key} -> n{child.book['id']};")
                walk(child)
            else:  # invisible child keeps left/right positions correct
                lines.append(f"e{key}{side} [style=invis]; n{key} -> e{key}{side} [style=invis];")

    if root:
        walk(root)
    lines.append("}")
    return "\n".join(lines)


st.set_page_config(page_title="Smart Library", page_icon="📚", layout="wide")

if "books" not in state:
    build([
        {"id": i, "title": t, "author": a, "issued_to": None, "waiting": []}
        for i, t, a in SAMPLE_BOOKS
    ])
    state.history = Stack()
    state.message = ""

st.title("📚 Smart Library Management System")
st.caption("DSA Project: Linked List, Binary Search Tree, Queue, Stack and String Matching")

if state.message:
    st.success(state.message)
    state.message = ""

with st.sidebar:
    st.header("Undo (Stack)")
    history = state.history.to_list()
    st.write(f"Last action: {history[0][0]}" if history else "No actions yet")
    if st.button("Undo last action", disabled=not history):
        action, records = state.history.pop()
        build(records)
        done(f"Undone: {action}")

tab_books, tab_add, tab_issue, tab_search, tab_view = st.tabs(
    ["All Books", "Add / Delete", "Issue / Return", "Search", "Data Structures"]
)

with tab_books:
    sort = st.checkbox("Sort by ID (BST in-order traversal)")
    books = state.tree.inorder() if sort else state.books.to_list()
    st.dataframe(rows(books), hide_index=True)

with tab_add:
    with st.form("add", clear_on_submit=True):
        st.subheader("Add a book")
        book_id = st.number_input("Book ID", min_value=1, step=1)
        title = st.text_input("Title")
        author = st.text_input("Author")
        if st.form_submit_button("Add book"):
            title, author = title.strip(), author.strip()
            if not title or not author:
                st.error("Enter both title and author.")
            elif state.tree.search(book_id)[0]:
                st.error("This ID already exists.")
            else:
                snapshot(f"Add book {book_id}")
                book = {"id": book_id, "title": title, "author": author,
                        "issued_to": None, "waiting": Queue()}
                state.books.append(book)
                state.tree.insert(book)
                done(f"Added '{title}'.")

    with st.form("delete"):
        st.subheader("Delete a book")
        delete_id = st.number_input("Book ID to delete", min_value=1, step=1)
        if st.form_submit_button("Delete book"):
            book = state.tree.search(delete_id)[0]
            if not book:
                st.error("Book not found.")
            elif book["issued_to"]:
                st.error("Return the book before deleting it.")
            else:
                snapshot(f"Delete book {delete_id}")
                state.books.remove(delete_id)
                state.tree.delete(delete_id)
                done(f"Deleted book {delete_id}.")

with tab_issue:
    with st.form("issue", clear_on_submit=True):
        st.subheader("Issue a book")
        issue_id = st.number_input("Book ID", min_value=1, step=1)
        student = st.text_input("Student name")
        if st.form_submit_button("Issue"):
            book, student = state.tree.search(issue_id)[0], student.strip()
            if not book:
                st.error("Book not found.")
            elif not student:
                st.error("Enter the student name.")
            elif student == book["issued_to"] or student in book["waiting"].to_list():
                st.error("This student already has the book or is in the queue.")
            else:
                snapshot(f"Issue request for book {issue_id}")
                if book["issued_to"]:
                    book["waiting"].enqueue(student)
                    done(f"Book is busy. {student} added to the waiting queue.")
                book["issued_to"] = student
                done(f"Book issued to {student}.")

    with st.form("return"):
        st.subheader("Return a book")
        return_id = st.number_input("Book ID to return", min_value=1, step=1)
        if st.form_submit_button("Return"):
            book = state.tree.search(return_id)[0]
            if not book or not book["issued_to"]:
                st.error("This book is not issued.")
            else:
                snapshot(f"Return book {return_id}")
                book["issued_to"] = book["waiting"].dequeue()
                if book["issued_to"]:
                    done(f"Returned and issued to next in queue: {book['issued_to']}")
                done("Book returned.")

with tab_search:
    st.subheader("Search by ID (Binary Search Tree)")
    search_id = st.number_input("ID", min_value=1, step=1)
    if st.button("Search ID"):
        book, path = state.tree.search(search_id)
        st.info("Visited nodes: " + " → ".join(map(str, path)))
        if book:
            st.dataframe(rows([book]), hide_index=True)
        else:
            st.error("Book not found.")

    st.subheader("Search by title or author (String Matching)")
    text = st.text_input("Type part of a title or author").strip()
    if text:
        found = [b for b in state.books.to_list()
                 if contains(b["title"], text) or contains(b["author"], text)]
        if found:
            st.dataframe(rows(found), hide_index=True)
        else:
            st.warning("No matching book.")

with tab_view:
    st.subheader("Linked List")
    st.code(" → ".join(str(b["id"]) for b in state.books.to_list()) + " → None")
    st.subheader("Binary Search Tree")
    st.graphviz_chart(tree_dot(state.tree.root))
    st.subheader("Queues (front → rear)")
    queues = [(b["id"], b["waiting"].to_list()) for b in state.books.to_list()]
    if any(q for _, q in queues):
        for key, q in queues:
            if q:
                st.write(f"Book {key}: " + " → ".join(q))
    else:
        st.write("All queues are empty.")
    st.subheader("Stack (top first)")
    st.write([action for action, _ in state.history.to_list()] or "Stack is empty.")
