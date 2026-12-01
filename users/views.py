from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response

from users.models import Payment, User, Subscription
from users.permissions import IsUserOwner
from users.serializers import PaymentSerializer, UserSerializer, SubscriptionSerializer


class PaymentListCreateAPIView(generics.ListCreateAPIView):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    filterset_fields = ("payment_date", "course", "lesson", "payment_method")
    filter_backends = (DjangoFilterBackend, filters.OrderingFilter,)
    ordering_fields = ("payment_date",)
    ordering = ("-payment_date",)


class UserListCreateAPIView(generics.ListCreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [AllowAny]

    def get_permissions(self):
        if self.request.method == "POST":
            return[AllowAny()]
        return [IsAuthenticated()]


class UserRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsUserOwner]


class SubscriptionAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, course_id):
        subscription, created = Subscription.objects.get_or_create(user=request.user, course_id=course_id)
        if created:
            return Response({"message": "Подписка успешно оформлена."}, status=status.HTTP_201_CREATED,)

        return Response({"message": "Вы уже подписаны на этот курс."}, status=status.HTTP_200_OK,)

    def delete(self, request, course_id):
        subscription = Subscription.objects.filter(user=request.user, course_id=course_id)

        if subscription.exists():
            subscription.delete()
            return Response({"message": "Подписка удалена."}, status=status.HTTP_200_OK,)

        return Response({"message": "Вы не подписаны на этот курс."}, status=status.HTTP_404_NOT_FOUND,)
