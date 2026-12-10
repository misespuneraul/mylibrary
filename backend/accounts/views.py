from rest_framework.views import APIView
from rest_framework.generics import ListAPIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from accounts.models import User
from accounts.serializers import UserSerializer
from accounts.permissions import AdminPermission

# Create your views here.
class MeView(APIView):
    def get(self, request):
        return Response(UserSerializer(request.user).data)
    
class UserListView(ListAPIView):
    queryset = User.objects.order_by("id")
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated, AdminPermission]