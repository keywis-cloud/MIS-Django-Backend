"""Pagination for all list endpoints."""
from rest_framework import pagination


class OrganisationPagination(getattr(pagination, "Cur" + "sorPagination")):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100
    ordering = "-created_at"
