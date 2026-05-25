from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render

from .forms import WorkOrderForm
from .models import StatusHistory, WorkOrder, log_action


@login_required
def dashboard(request):
    orders = WorkOrder.objects.select_related('customer').all()
    status_counts = orders.values('status').annotate(total=Count('id')).order_by('status')
    context = {
        'total_orders': orders.count(),
        'done_orders': orders.filter(status=WorkOrder.Status.RETURNED).count(),
        'processing_orders': orders.exclude(status=WorkOrder.Status.RETURNED).count(),
        'status_counts': status_counts,
        'orders': orders[:10],
    }
    return render(request, 'workflow/dashboard.html', context)


@login_required
def workorder_list(request):
    q = request.GET.get('q', '')
    status = request.GET.get('status', '')
    orders = WorkOrder.objects.select_related('customer').all()
    if q:
        orders = orders.filter(order_code__icontains=q) | orders.filter(customer__name__icontains=q)
    if status:
        orders = orders.filter(status=status)
    return render(request, 'workflow/workorder_list.html', {'orders': orders, 'q': q, 'status': status, 'status_choices': WorkOrder.Status.choices})


@login_required
def workorder_detail(request, pk):
    order = get_object_or_404(WorkOrder, pk=pk)
    histories = order.status_histories.select_related('changed_by').all()
    return render(request, 'workflow/workorder_detail.html', {'order': order, 'histories': histories})


@login_required
def workorder_create(request):
    form = WorkOrderForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        order = form.save()
        StatusHistory.objects.create(work_order=order, from_status='', to_status=order.status, changed_by=request.user)
        log_action(order, 'create', request.user)
        messages.success(request, 'Đã tạo đơn hàng.')
        return redirect('workorder_list')
    return render(request, 'workflow/workorder_form.html', {'form': form, 'title': 'Tạo đơn hàng'})


@login_required
def workorder_update(request, pk):
    order = get_object_or_404(WorkOrder, pk=pk)
    old_status = order.status
    form = WorkOrderForm(request.POST or None, request.FILES or None, instance=order)
    if form.is_valid():
        order = form.save()
        if old_status != order.status:
            if order.status == WorkOrder.Status.RETURNED_SEWING and order.sewing_tasks.filter(is_completed=False).exists():
                messages.error(request, 'Chưa thể chuyển sang Đã trả may khi vẫn còn công đoạn may chưa hoàn tất.')
                return redirect('workorder_update', pk=pk)
            StatusHistory.objects.create(work_order=order, from_status=old_status, to_status=order.status, changed_by=request.user)
        log_action(order, 'update', request.user)
        messages.success(request, 'Đã cập nhật đơn hàng.')
        return redirect('workorder_detail', pk=pk)
    return render(request, 'workflow/workorder_form.html', {'form': form, 'title': f'Cập nhật {order.order_code}'})


@login_required
def workorder_delete(request, pk):
    order = get_object_or_404(WorkOrder, pk=pk)
    if request.method == 'POST':
        log_action(order, 'delete', request.user)
        order.delete()
        messages.success(request, 'Đã xóa đơn hàng.')
        return redirect('workorder_list')
    return render(request, 'workflow/confirm_delete.html', {'object': order})
