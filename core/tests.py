from rest_framework.test import APITestCase
from rest_framework import status
from accounts.models import CustomUser
from .models import Category, Course, Payments


class CoreTests(APITestCase):

    def setUp(self):
        self.user = CustomUser.objects.create_user(
            email="student@example.com",
            username="student_one",
            password="Blue-Sky!8492-Window",
            is_active=True,
            role="student"
        )

        self.other_user = CustomUser.objects.create_user(
            email="other@example.com",
            username="student_two",
            password="Blue-Sky!8492-Window",
            is_active=True,
            role="student"
        )

        self.admin = CustomUser.objects.create_superuser(
            email="admin@example.com",
            username="admin",
            password="Blue-Sky!8492-Window"
        )

        self.category = Category.objects.create(
            name="Programming",
            desc="Programming courses"
        )

        self.course = Course.objects.create(
            name="Python Basics",
            desc="Learn Python",
            author=self.user,
            author_desc="Python instructor",
            price=50,
            category=self.category,
            status="approved"
        )

        self.client.force_authenticate(user=self.user)

    def test_course_list(self):
        response = self.client.get("/course/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(response.data["count"], 1)

    def test_course_create(self):
        data = {
            "name": "Django Basics",
            "desc": "Learn Django",
            "author_desc": "Django instructor",
            "price": 100,
            "category": self.category.id
        }

        response = self.client.post("/course/create/", data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            Course.objects.filter(name="Django Basics", author=self.user).exists()
        )

    def test_course_update_by_owner(self):
        response = self.client.patch(
            f"/course/update/{self.course.id}/",
            {"name": "Updated Python"}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.course.refresh_from_db()
        self.assertEqual(self.course.name, "Updated Python")

    def test_course_update_by_other_user(self):
        self.client.force_authenticate(user=self.other_user)

        response = self.client.patch(
            f"/course/update/{self.course.id}/",
            {"name": "Changed by another user"}
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_course_search(self):
        response = self.client.get("/course/?search=Python")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(response.data["count"], 1)

    def test_course_filter_by_min_price(self):
        Course.objects.create(
            name="Expensive Course",
            desc="Expensive course description",
            author=self.user,
            author_desc="Instructor",
            price=200,
            category=self.category,
            status="approved"
        )

        response = self.client.get("/course/?min_price=150")

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        for course in response.data["results"]:
            self.assertGreaterEqual(course["price"], 150)

    def test_course_ordering(self):
        Course.objects.create(
            name="Expensive Course",
            desc="Expensive course description",
            author=self.user,
            author_desc="Instructor",
            price=200,
            category=self.category,
            status="approved"
        )

        response = self.client.get("/course/?ordering=-price")

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        prices = [course["price"] for course in response.data["results"]]
        self.assertEqual(prices, sorted(prices, reverse=True))

    def test_course_pagination(self):
        for i in range(12):
            Course.objects.create(
                name=f"Course {i}",
                desc="Course description",
                author=self.user,
                author_desc="Instructor",
                price=50,
                category=self.category,
                status="approved"
            )

        response = self.client.get("/course/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("results", response.data)
        self.assertIn("count", response.data)

    def test_only_approved_courses_are_listed(self):
        Course.objects.create(
            name="Pending Course",
            desc="Not approved",
            author=self.user,
            author_desc="Instructor",
            price=50,
            category=self.category,
            status="pending"
        )

        response = self.client.get("/course/")

        course_names = [course["name"] for course in response.data["results"]]

        self.assertNotIn("Pending Course", course_names)

    def test_category_create_by_admin(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.post("/category/", {
            "name": "Databases",
            "desc": "Database courses"
        })

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Category.objects.filter(name="Databases").exists())

    def test_category_create_by_student(self):
        response = self.client.post("/category/", {
            "name": "Databases",
            "desc": "Database courses"
        })

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_course_approval_by_admin(self):
        pending_course = Course.objects.create(
            name="Pending Course",
            desc="Needs approval",
            author=self.user,
            author_desc="Instructor",
            price=50,
            category=self.category,
            status="pending"
        )

        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            f"/course/{pending_course.id}/approve/"
        )

        pending_course.refresh_from_db()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(pending_course.status, "approved")

    def test_course_approval_by_student(self):
        response = self.client.post(
            f"/course/{self.course.id}/approve/"
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_payment_create(self):
        response = self.client.post("/payment/create/", {
            "course": self.course.id,
            "type": "balance"
        })

        self.user.refresh_from_db()

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(self.user.balance, 50)
        self.assertTrue(
            Payments.objects.filter(user=self.user, course=self.course).exists()
        )

    def test_duplicate_payment(self):
        Payments.objects.create(
            user=self.user,
            course=self.course,
            type="balance"
        )

        response = self.client.post("/payment/create/", {
            "course": self.course.id,
            "type": "balance"
        })

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_payment_with_insufficient_balance(self):
        self.user.balance = 10
        self.user.save()

        response = self.client.post("/payment/create/", {
            "course": self.course.id,
            "type": "balance"
        })

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(
            Payments.objects.filter(user=self.user, course=self.course).exists()
        )

    def test_user_sees_only_own_payments(self):
        Payments.objects.create(
            user=self.user,
            course=self.course,
            type="balance"
        )

        Payments.objects.create(
            user=self.other_user,
            course=self.course,
            type="balance"
        )

        response = self.client.get("/payments/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_payment_detail_by_owner(self):
        payment = Payments.objects.create(
            user=self.user,
            course=self.course,
            type="balance"
        )

        response = self.client.get(f"/payment/detail/{payment.id}/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_payment_detail_by_other_user(self):
        payment = Payments.objects.create(
            user=self.user,
            course=self.course,
            type="balance"
        )

        self.client.force_authenticate(user=self.other_user)

        response = self.client.get(f"/payment/detail/{payment.id}/")

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
