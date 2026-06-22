from django.test import TestCase
from django.contrib.auth.models import User
from orders.models import Order, UserStats
from orders.services import create_order

class ServiceLayerTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='service_user')

    def test_create_order_service(self):
        """Verify the service layer correctly creates an order and updates stats."""
        order = create_order(user=self.user, total=150.00)
        
        # Check Order creation
        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(order.total, 150.00)
        
        # Check UserStats update
        stats = UserStats.objects.get(user=self.user)
        self.assertEqual(stats.order_count, 1)
        self.assertEqual(stats.total_spent, 150.00)

    def test_multiple_orders_service(self):
        """Verify multiple service calls aggregate stats correctly."""
        create_order(user=self.user, total=50.00)
        create_order(user=self.user, total=75.50)
        
        stats = UserStats.objects.get(user=self.user)
        self.assertEqual(stats.order_count, 2)
        self.assertEqual(stats.total_spent, 125.50)
