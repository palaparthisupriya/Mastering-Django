from django.test import TestCase
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from orders.models import Order, UserStats
from orders.signals import update_user_stats_on_order_save

class SignalTrapTest(TestCase):
    def setUp(self):
        # The signal is connected automatically via AppConfig.ready()
        self.user1 = User.objects.create_user(username='user1')
        self.user2 = User.objects.create_user(username='user2')

    def tearDown(self):
        # Demonstrating proper test isolation by disconnecting the signal
        post_save.disconnect(receiver=update_user_stats_on_order_save, sender=Order)

    def test_signal_works_on_create(self):
        """Verify the signal works for standard .create() calls."""
        Order.objects.create(user=self.user1, total=100.00)
        stats = UserStats.objects.get(user=self.user1)
        self.assertEqual(stats.order_count, 1)
        self.assertEqual(stats.total_spent, 100.00)

    def test_bulk_update_bypasses_signal(self):
        """Prove that QuerySet.update() bypasses post_save signals."""
        # 1. Setup initial state
        Order.objects.create(user=self.user1, total=50.00)
        stats_before = UserStats.objects.get(user=self.user1)
        self.assertEqual(stats_before.order_count, 1)

        # 2. Bulk create orders for user2 (these bypass signals if we used bulk_create,
        # but let's use create then bulk update to prove the update trap)
        order2 = Order.objects.create(user=self.user2, total=75.00)
        order3 = Order.objects.create(user=self.user2, total=25.00)

        # 3. Use .update() to change user from user2 to user1
        # This is a bulk operation at the SQL level.
        Order.objects.filter(user=self.user2).update(user=self.user1)

        # 4. Fetch UserStats for user1 again
        stats_after = UserStats.objects.get(user=self.user1)

        # 5. Assert that stats remain unchanged despite user1 now having more orders
        # This proves the signal was bypassed.
        self.assertEqual(stats_after.order_count, 1)
        self.assertEqual(stats_after.total_spent, 50.00)
        
        user1_order_count = Order.objects.filter(user=self.user1).count()
        self.assertEqual(user1_order_count, 3) # user1 actually has 3 orders now
