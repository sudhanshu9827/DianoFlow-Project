# Just need to show the qna by giving the catalog id
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from core.models import TestCatalog
from .serializers import TestCatalogWebSerializer



class TestCatalogDetailsWebView(generics.RetrieveAPIView):
    queryset = TestCatalog.objects.all()
    serializer_class = TestCatalogWebSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = "code"
