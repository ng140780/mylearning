from django.db import transaction
from django.db.models import F

from .models import ProgrammeNode


@transaction.atomic
def move_node(node, new_parent, requested_order):
    """Move a node while keeping sibling ordering constraints valid."""
    old_parent_id = node.parent_id
    old_programme_id = node.programme_id
    new_parent_id = new_parent.pk if new_parent else None
    if new_parent and new_parent.programme_id != old_programme_id:
        raise ValueError("A node cannot be moved to another programme.")

    old_siblings = ProgrammeNode.objects.filter(
        programme_id=old_programme_id, parent_id=old_parent_id
    ).exclude(pk=node.pk)
    target_siblings = ProgrammeNode.objects.filter(
        programme_id=old_programme_id, parent_id=new_parent_id
    ).exclude(pk=node.pk)

    if old_parent_id == new_parent_id:
        target_siblings = old_siblings

    max_order = max(
        max(old_siblings.values_list("display_order", flat=True), default=0),
        max(target_siblings.values_list("display_order", flat=True), default=0),
    )
    offset = max_order + old_siblings.count() + target_siblings.count() + 2
    old_siblings.update(display_order=F("display_order") + offset)
    if old_parent_id != new_parent_id:
        target_siblings.update(display_order=F("display_order") + offset)

    node.parent = new_parent
    node.display_order = offset * 2
    node.save()

    old_rows = list(old_siblings.order_by("display_order"))
    for position, sibling in enumerate(old_rows):
        sibling.display_order = position
        sibling.save(update_fields=["display_order"])

    if old_parent_id == new_parent_id:
        target_rows = old_rows + [node]
        target_rows.sort(
            key=lambda item: (
                requested_order if item.pk == node.pk else item.display_order,
                item.pk,
            )
        )
    else:
        target_rows = list(target_siblings.order_by("display_order")) + [node]
        target_rows.sort(
            key=lambda item: (
                requested_order if item.pk == node.pk else item.display_order,
                item.pk,
            )
        )
    for position, sibling in enumerate(target_rows):
        if sibling.pk == node.pk:
            node.display_order = position
            node.save(update_fields=["display_order"])
        else:
            sibling.display_order = position
            sibling.save(update_fields=["display_order"])
    return node
