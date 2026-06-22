import time
import decimal
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import F, Sum
from orders.models import Order, UserStats

class Command(BaseCommand):
    help = 'Benchmarks signal-like sequential updates vs optimized bulk updates.'

    def handle(self, *args, **options):
        user, _ = User.objects.get_or_create(username='benchmark_user')
        UserStats.objects.get_or_create(user=user)
        
        num_orders = 1000
        
        # 1. Signal Simulation (N+1 queries)
        # We simulate what the signal would do if it were active.
        start_time = time.time()
        with transaction.atomic():
            for i in range(num_orders):
                order = Order.objects.create(user=user, total=decimal.Decimal('10.00'))
                # Simulate signal receiver behavior
                stats = UserStats.objects.get(user=user)
                stats.order_count += 1
                stats.total_spent += order.total
                stats.save()
        signal_time = time.time() - start_time
        
        # Clear for second run
        Order.objects.filter(user=user).delete()
        UserStats.objects.filter(user=user).update(order_count=0, total_spent=0)
        
        # 2. Optimized Service (Bulk operations)
        start_time = time.time()
        with transaction.atomic():
            # Bulk create orders
            orders = [
                Order(user=user, total=decimal.Decimal('10.00'))
                for _ in range(num_orders)
            ]
            Order.objects.bulk_create(orders)
            
            # Single update for stats
            total_added = decimal.Decimal('10.00') * num_orders
            UserStats.objects.filter(user=user).update(
                order_count=F('order_count') + num_orders,
                total_spent=F('total_spent') + total_added
            )
        service_time = time.time() - start_time
        
        speedup = signal_time / service_time if service_time > 0 else 0
        
        # Required format for output
        self.stdout.write(f"Signal approach time: {signal_time:.4f}s")
        self.stdout.write(f"Optimized service time: {service_time:.4f}s")
        self.stdout.write(f"Speedup factor: {speedup:.2f}x")
