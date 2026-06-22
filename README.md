# Django Signals vs. Service Layer - Order Management System

This project demonstrates the transition from implicit Django signals to an explicit, maintainable, and performant **Service Layer** architecture. It is designed to showcase how to handle business logic in a scalable way while avoiding common pitfalls of signals.

## Core Features
- **Order Tracking**: Manage user orders and total amounts.
- **User Statistics**: Maintain denormalized statistics (`total_spent`, `order_count`) for improved read performance.
- **Signal Pitfall Demonstration**: Evidence of how bulk operations (like `QuerySet.update()`) bypass Django signals.
- **Service Layer Pattern**: Robust, explicit logic for order creation and data integrity using `transaction.atomic()`.
- **Performance Benchmarking**: A management command to compare the overhead of per-object updates vs. bulk operations.

---

## 🛠 Tech Stack
- **Framework**: Django 4.2+
- **Database**: PostgreSQL 15
- **Containerization**: Docker & Docker Compose
- **Language**: Python 3.11

---

## 🚀 Getting Started

### Prerequisites
- Docker and Docker Compose installed on your machine.

### Installation
1. **Clone the repository** (or ensure the files are in your desired directory).
2. **Setup environment variables**:
   ```bash
   cp .env.example .env
   ```
3. **Build and start the containers**:
   ```bash
   docker-compose up -d --build
   ```

The application will automatically run migrations and start the development server at `http://localhost:8000`.

---

## 🧪 Verification & Testing

### 1. Run Automated Tests
Verify both signal pitfalls (in isolation) and the service layer functionality:
```bash
docker-compose exec app python manage.py test orders
```

### 2. Run Performance Benchmark
Execute the benchmarking command to see the massive performance gain from the service layer:
```bash
docker-compose exec app python manage.py benchmark_updates
```

**Expected Output Format:**
```text
Signal approach time: [float]s
Optimized service time: [float]s
Speedup factor: [float]x
```

---

## 📖 Key Takeaways
1. **Explicitness over Magic**: Service functions make business logic clear and predictable, unlike signals which can create "spooky action at a distance."
2. **Bulk Operation Support**: The Service Layer correctly handles bulk changes that signals typically miss.
3. **Data Integrity**: Using `transaction.atomic()` ensures that both the Order and UserStats are updated together or not at all.
4. **Performance**: Optimized bulk updates significantly reduce database round-trips compared to per-object signal triggers.

---

## Project Structure
- `orders/services.py`: Contains the `create_order` service.
- `orders/signals.py`: Historical signal logic (now removed/deactivated).
- `orders/management/commands/benchmark_updates.py`: Performance comparison tool.
- `orders/tests/`: Unit tests for signals and service layer logic.
