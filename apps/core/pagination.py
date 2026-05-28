"""
Cursor-based pagination for all list endpoints.
Prevents duplicate/skip issues under concurrent inserts.
"""
from rest_framework.pagination import CursorPagination


class OrganisationCursorPagination(CursorPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100
    ordering = "-created_at"
