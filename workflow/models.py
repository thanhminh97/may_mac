from django.conf import settings
from django.db import models
from django.forms.models import model_to_dict
from django.utils import timezone


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Customer(TimeStampedModel):
    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=255)

    def __str__(self):
        return f"{self.code} - {self.name}"


class Material(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class WorkerProfile(models.Model):
    ROLE_CHOICES = [
        ('manager', 'Quản lý'),
        ('cutting', 'Nhân viên cắt'),
        ('design', 'Nhân viên thiết kế'),
        ('sewing', 'Thợ may'),
        ('folding', 'Nhân viên gập'),
    ]
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)


class WorkOrder(TimeStampedModel):
    class Status(models.TextChoices):
        UNCUT = 'uncut', 'Chưa cắt'
        CUTTING = 'cutting', 'Đang cắt hàng'
        DESIGNING = 'designing', 'Đang thiết kế họa tiết'
        SEWING = 'sewing', 'Đang may'
        RETURNED_SEWING = 'returned_sewing', 'Đã trả may'
        FOLDING = 'folding', 'Đang gập hàng'
        RETURNED = 'returned', 'Đã trả'

    order_code = models.CharField(max_length=50, unique=True)
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name='orders')
    product_code = models.CharField(max_length=100)
    size_info = models.CharField(max_length=100)
    quantity = models.PositiveIntegerField()
    status = models.CharField(max_length=30, choices=Status.choices, default=Status.UNCUT)
    image = models.ImageField(upload_to='orders/', blank=True, null=True)
    notes = models.TextField(blank=True)
    materials = models.ManyToManyField(Material, through='WorkOrderMaterial', blank=True)

    def __str__(self):
        return f"{self.order_code} - {self.product_code}"


class FabricCode(models.Model):
    work_order = models.ForeignKey(WorkOrder, on_delete=models.CASCADE, related_name='fabric_codes')
    code = models.CharField(max_length=100)

    def __str__(self):
        return self.code


class WorkOrderMaterial(models.Model):
    work_order = models.ForeignKey(WorkOrder, on_delete=models.CASCADE)
    material = models.ForeignKey(Material, on_delete=models.PROTECT)
    cut_quantity = models.PositiveIntegerField(default=0)
    cut_note = models.CharField(max_length=255, blank=True)


class DesignTask(TimeStampedModel):
    work_order = models.ForeignKey(WorkOrder, on_delete=models.CASCADE, related_name='design_tasks')
    assignee = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    material = models.ForeignKey(Material, on_delete=models.PROTECT)
    method = models.CharField(max_length=100)
    progress = models.CharField(max_length=100, blank=True)
    note = models.TextField(blank=True)


class SewingTask(TimeStampedModel):
    work_order = models.ForeignKey(WorkOrder, on_delete=models.CASCADE, related_name='sewing_tasks')
    tailor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    material = models.ForeignKey(Material, on_delete=models.PROTECT)
    size_info = models.CharField(max_length=100)
    quantity_done = models.PositiveIntegerField(default=0)
    is_completed = models.BooleanField(default=False)
    note = models.TextField(blank=True)


class FoldingTask(TimeStampedModel):
    work_order = models.OneToOneField(WorkOrder, on_delete=models.CASCADE, related_name='folding_task')
    assignee = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    quantity_folded = models.PositiveIntegerField(default=0)
    note = models.TextField(blank=True)


class ReturnTask(TimeStampedModel):
    work_order = models.OneToOneField(WorkOrder, on_delete=models.CASCADE, related_name='return_task')
    returned_date = models.DateField(default=timezone.now)
    confirmer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    note = models.TextField(blank=True)


class StatusHistory(models.Model):
    work_order = models.ForeignKey(WorkOrder, on_delete=models.CASCADE, related_name='status_histories')
    from_status = models.CharField(max_length=30, blank=True)
    to_status = models.CharField(max_length=30)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    changed_at = models.DateTimeField(auto_now_add=True)


class UserActionLog(models.Model):
    action = models.CharField(max_length=20)
    model_name = models.CharField(max_length=100)
    object_id = models.CharField(max_length=100)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    changed_at = models.DateTimeField(auto_now_add=True)
    payload = models.JSONField(default=dict, blank=True)


def log_action(instance, action, user=None):
    UserActionLog.objects.create(
        action=action,
        model_name=instance.__class__.__name__,
        object_id=str(instance.pk),
        changed_by=user,
        payload=model_to_dict(instance),
    )
