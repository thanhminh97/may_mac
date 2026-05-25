from django.contrib import admin
from .models import (
    Customer, Material, WorkOrder, FabricCode, WorkOrderMaterial,
    DesignTask, SewingTask, FoldingTask, ReturnTask, StatusHistory, UserActionLog, WorkerProfile
)


class FabricCodeInline(admin.TabularInline):
    model = FabricCode
    extra = 1


class WorkOrderMaterialInline(admin.TabularInline):
    model = WorkOrderMaterial
    extra = 1


@admin.register(WorkOrder)
class WorkOrderAdmin(admin.ModelAdmin):
    list_display = ('order_code', 'customer', 'product_code', 'quantity', 'status', 'updated_at')
    list_filter = ('status', 'customer')
    search_fields = ('order_code', 'customer__name', 'product_code')
    inlines = [FabricCodeInline, WorkOrderMaterialInline]


admin.site.register([Customer, Material, DesignTask, SewingTask, FoldingTask, ReturnTask, StatusHistory, UserActionLog, WorkerProfile])
