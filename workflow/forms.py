from django import forms
from .models import WorkOrder


class WorkOrderForm(forms.ModelForm):
    class Meta:
        model = WorkOrder
        fields = [
            'order_code', 'customer', 'product_code', 'size_info', 'quantity',
            'status', 'image', 'notes'
        ]
