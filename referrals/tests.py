from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User
from .models import ReferralNode


class ReferralTests(APITestCase):

    def setUp(self):
        self.vendor = User.objects.create_user(
            username="vendor",
            email="vendor@test.com",
            password="Password123",
            is_vendor=True,
        )

        self.customer = User.objects.create_user(
            username="customer",
            email="customer@test.com",
            password="Password123",
            referred_by=self.vendor,
        )

        self.vendor_node = ReferralNode.objects.create(
            user=self.vendor
        )

        ReferralNode.objects.create(
            user=self.customer,
            parent=self.vendor_node,
        )

    def test_referral_node_created(self):
        node = ReferralNode.objects.get(
            user=self.customer
        )

        self.assertEqual(
            node.parent,
            self.vendor_node,
        )

    def test_referral_tree_requires_authentication(self):
        response = self.client.get(
            "/api/referrals/tree/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )