from django.contrib.auth import authenticate
from django.db import transaction
from rest_framework import serializers
from referrals.services import create_referral_node
from referrals.models import ReferralNode

from .models import User


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    referral_code = serializers.CharField(
        required=False,
        allow_blank=True
    )

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "password",
            "referral_code",
        ]

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError(
                "Email already exists."
            )
        return value

    def validate_referral_code(self, value):
        if value and not User.objects.filter(
            referral_code=value
        ).exists():
            raise serializers.ValidationError(
                "Invalid referral code."
            )
        return value

    @transaction.atomic
    def create(self, validated_data):
        referral_code = validated_data.pop(
            "referral_code",
            None
        )

        referred_by = None

        if referral_code:
            referred_by = User.objects.get(
                referral_code=referral_code
            )

        user = User.objects.create_user(
            referred_by=referred_by,
            **validated_data
        )

        if referred_by:
            parent_node = ReferralNode.objects.get(
                user=referred_by
            )

            create_referral_node(
                user=user,
                parent=parent_node
            )
        else:
            ReferralNode.objects.create(
                user=user
            )

        return user


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(
        write_only=True
    )

    def validate(self, attrs):
        username = attrs.get("username")
        password = attrs.get("password")

        user = authenticate(
            username=username,
            password=password
        )

        if not user:
            raise serializers.ValidationError(
                "Invalid username or password."
            )

        if not user.is_active:
            raise serializers.ValidationError(
                "User account is disabled."
            )

        attrs["user"] = user
        return attrs