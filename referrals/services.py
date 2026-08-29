from referrals.models import ReferralNode


def create_referral_node(user, parent=None):
    # Create a root node
    if parent is None:
        return ReferralNode.objects.create(
            user=user
        )

    # If left is empty, place the user on the left
    if parent.left is None:
        node = ReferralNode.objects.create(
            user=user,
            parent=parent
        )

        parent.left = node
        parent.save(update_fields=["left"])

        return node

    # If right is empty, place the user on the right
    if parent.right is None:
        node = ReferralNode.objects.create(
            user=user,
            parent=parent
        )

        parent.right = node
        parent.save(update_fields=["right"])

        return node

    # Both positions are occupied.
    # Continue searching down the tree.
    queue = [parent.left, parent.right]

    while queue:
        current = queue.pop(0)

        if current.left is None:
            node = ReferralNode.objects.create(
                user=user,
                parent=current
            )

            current.left = node
            current.save(update_fields=["left"])

            return node

        if current.right is None:
            node = ReferralNode.objects.create(
                user=user,
                parent=current
            )

            current.right = node
            current.save(update_fields=["right"])

            return node

        queue.append(current.left)
        queue.append(current.right)

    raise ValueError("Unable to place referral node.")