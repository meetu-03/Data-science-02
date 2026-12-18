"""Consistent JSON envelope helpers."""
from typing import Any


def success_response(data: Any = None, message: str = "Request completed successfully") -> dict[str, Any]:
    return {
        "success": True,
        "data": {} if data is None else data,
        "message": message,
    }


def error_response(code: str, message: str) -> dict[str, Any]:
    return {
        "success": False,
        "error": {
            "code": code,
            "message": message,
        },
    }
