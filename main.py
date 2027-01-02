"""Interactive CLI for logging into Supabase and managing user-scoped notes."""

from __future__ import annotations

import getpass
from postgrest import APIError
from supabase_auth.errors import AuthApiError

from notes_client import NotesClient


def prompt_credentials() -> tuple[str, str]:
    email = input("Email: ").strip()
    password = getpass.getpass("Password: ")
    return email, password


def print_notes(notes: list[dict]) -> None:
    if not notes:
        print("No notes found.")
        return
    for note in notes:
        print(f"[{note['id']}] {note['title']}")
        if note.get("content"):
            print(f"    {note['content']}")
        print(f"    updated: {note['updated_at']}")


def main() -> None:
    app = NotesClient.from_env()
    print("Connected to Supabase.")

    while True:
        user = app.current_user()
        print("\n--- Menu ---")
        if user is None:
            print("1) Sign up")
            print("2) Log in")
            print("0) Exit")
            choice = input("Choose an option: ").strip()

            if choice == "1":
                email, password = prompt_credentials()
                try:
                    res = app.sign_up(email, password)
                    if res.session is None:
                        print(
                            "Sign-up succeeded. Check your email to confirm your account before logging in."
                        )
                    else:
                        print(f"Signed up and logged in as {res.user.email}")
                except AuthApiError as exc:
                    print(f"Sign-up error: {exc.message}")
            elif choice == "2":
                email, password = prompt_credentials()
                try:
                    res = app.sign_in(email, password)
                    print(f"Logged in as {res.user.email}")
                except AuthApiError as exc:
                    print(f"Login error: {exc.message}")
            elif choice == "0":
                break
            else:
                print("Invalid choice.")
        else:
            print(f"Signed in as: {user.email} ({user.id})")
            print("1) List my notes")
            print("2) Create a note")
            print("3) Update a note")
            print("4) Delete a note")
            print("5) Log out")
            print("0) Exit")
            choice = input("Choose an option: ").strip()

            try:
                if choice == "1":
                    print_notes(app.list_notes())
                elif choice == "2":
                    title = input("Title: ").strip()
                    content = input("Content: ").strip()
                    created = app.create_note(title, content)
                    print(f"Created note [{created['id']}]: {created['title']}")
                elif choice == "3":
                    note_id = int(input("Note ID to update: ").strip())
                    title = input("New title (leave blank to keep): ").strip()
                    content = input("New content (leave blank to keep): ").strip()
                    updated = app.update_note(
                        note_id,
                        title=title if title else None,
                        content=content if content else None,
                    )
                    if updated:
                        print(f"Updated note [{updated['id']}]: {updated['title']}")
                    else:
                        print("Note not found or not owned by you.")
                elif choice == "4":
                    note_id = int(input("Note ID to delete: ").strip())
                    deleted = app.delete_note(note_id)
                    if deleted:
                        print(f"Deleted note [{note_id}].")
                    else:
                        print("Note not found or not owned by you.")
                elif choice == "5":
                    app.sign_out()
                    print("Logged out.")
                elif choice == "0":
                    break
                else:
                    print("Invalid choice.")
            except (APIError, AuthApiError, ValueError) as exc:
                print(f"Error: {exc}")


if __name__ == "__main__":
    main()
