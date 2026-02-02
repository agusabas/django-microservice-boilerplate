"""Base service classes for Clean Architecture.

Services follow the pattern:
- Static methods for queries (read-only)
- Instance methods for mutations (state changes)
- Validation methods return tuple[bool, str]
"""
