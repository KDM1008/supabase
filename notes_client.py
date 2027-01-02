"""Supabase client wrapper for authenticated access to the `public.notes` table."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

from dotenv import load_dotenv
from supabase import Client, create_client


def create_supabase_client() -> Client:
    """Create a Supabase client from environment variables."""
    load_dotenv()
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_PUBLISHABLE_KEY") or os.getenv("SUPABASE_KEY")
    if not url or not key:
        raise RuntimeError(
            "Missing SUPABASE_URL or SUPABASE_PUBLISHABLE_KEY in environment / .env"
        )
    return create_client(url, key)


@dataclass
class NotesClient:
    """Authenticated client for user-scoped CRUD operations on `public.notes`."""

    client: Client

    @classmethod
    def from_env(cls) -> NotesClient:
        return cls(client=create_supabase_client())

    def sign_up(self, email: str, password: str) -> Any:
        """Register a new user with email and password."""
        return self.client.auth.sign_up({"email": email, "password": password})

    def sign_in(self, email: str, password: str) -> Any:
        """Sign in an existing user with email and password."""
        return self.client.auth.sign_in_with_password(
            {"email": email, "password": password}
        )

    def sign_out(self) -> None:
        """Sign out the current user and clear the session."""
        self.client.auth.sign_out()

    def current_user(self) -> Any | None:
        """Return the currently authenticated user, or None if not signed in."""
        session = self.client.auth.get_session()
        if session is None:
            return None
        response = self.client.auth.get_user()
        return response.user if response else None

    def list_notes(self) -> list[dict[str, Any]]:
        """List all notes visible to the authenticated user (enforced by RLS)."""
        response = (
            self.client.table("notes")
            .select("id, user_id, title, content, created_at, updated_at")
            .order("created_at", desc=True)
            .execute()
        )
        return response.data

    def create_note(self, title: str, content: str = "") -> dict[str, Any]:
        """Insert a note for the current user (`user_id` defaults to `auth.uid()`)."""
        response = (
            self.client.table("notes")
            .insert({"title": title, "content": content})
            .execute()
        )
        return response.data[0]

    def update_note(
        self,
        note_id: int,
        title: str | None = None,
        content: str | None = None,
    ) -> dict[str, Any] | None:
        """Update a note owned by the current user."""
        payload: dict[str, Any] = {}
        if title is not None:
            payload["title"] = title
        if content is not None:
            payload["content"] = content
        if not payload:
            raise ValueError("Provide at least one of title or content to update.")

        response = (
            self.client.table("notes")
            .update(payload)
            .eq("id", note_id)
            .execute()
        )
        return response.data[0] if response.data else None

    def delete_note(self, note_id: int) -> list[dict[str, Any]]:
        """Delete a note owned by the current user."""
        response = self.client.table("notes").delete().eq("id", note_id).execute()
        return response.data
