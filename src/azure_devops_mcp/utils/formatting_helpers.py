"""Helper utilities for response formatting."""

from datetime import datetime, timezone


def format_list_header(resource_name: str, count: int, empty_message: str) -> str | None:
    """Format the header for a list response.

    Args:
        resource_name: Display name (e.g., "Pull Requests", "Pipelines")
        count: Number of items in the list
        empty_message: Message to return if count is 0

    Returns:
        Markdown header string, or empty message if count is 0, or None if count is 0
    """
    if count == 0:
        return empty_message

    return f"## {resource_name} ({count})\n\n"


def get_relative_time(iso_timestamp: str) -> str:
    """Convert ISO timestamp to relative time string.

    Args:
        iso_timestamp: ISO format timestamp string (e.g., "2025-11-08T10:30:00Z")

    Returns:
        Human-readable relative time (e.g., "2 days ago", "3 hours ago")
    """
    try:
        # Parse timestamp (handle both with and without timezone)
        if iso_timestamp.endswith("Z"):
            timestamp = datetime.fromisoformat(iso_timestamp.replace("Z", "+00:00"))
        else:
            timestamp = datetime.fromisoformat(iso_timestamp)

        # Ensure timezone-aware comparison
        if timestamp.tzinfo is None:
            timestamp = timestamp.replace(tzinfo=timezone.utc)

        now = datetime.now(timezone.utc)
        delta = now - timestamp

        # Calculate relative time
        seconds = delta.total_seconds()

        if seconds < 60:
            return "just now"
        elif seconds < 3600:
            minutes = int(seconds / 60)
            return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
        elif seconds < 86400:
            hours = int(seconds / 3600)
            return f"{hours} hour{'s' if hours != 1 else ''} ago"
        else:
            days = int(seconds / 86400)
            return f"{days} day{'s' if days != 1 else ''} ago"
    except (ValueError, AttributeError):
        # Fallback to original string if parsing fails
        return iso_timestamp
