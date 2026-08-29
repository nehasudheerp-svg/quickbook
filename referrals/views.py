from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import ReferralNode


class MyReferralView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        node = ReferralNode.objects.get(user=request.user)

        return Response({
            "username": request.user.username,
            "referral_code": request.user.referral_code,
            "parent": (
                node.parent.user.username
                if node.parent else None
            ),
            "left": (
                node.left.user.username
                if node.left else None
            ),
            "right": (
                node.right.user.username
                if node.right else None
            ),
        })


class ReferralTreeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        node = ReferralNode.objects.get(user=request.user)

        def build_tree(current):
            if current is None:
                return None

            return {
                "username": current.user.username,
                "referral_code": current.user.referral_code,
                "left": build_tree(current.left),
                "right": build_tree(current.right),
            }

        return Response(build_tree(node))


class ReferralStatsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        node = ReferralNode.objects.get(user=request.user)

        def count_nodes(current):
            if current is None:
                return 0

            return (
                1
                + count_nodes(current.left)
                + count_nodes(current.right)
            )

        direct_referrals = request.user.referrals.count()

        total_tree_members = count_nodes(node) - 1

        return Response({
            "username": request.user.username,
            "referral_code": request.user.referral_code,
            "direct_referrals": direct_referrals,
            "total_tree_members": total_tree_members,
            "left": (
                node.left.user.username
                if node.left else None
            ),
            "right": (
                node.right.user.username
                if node.right else None
            ),
        })