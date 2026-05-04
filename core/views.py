from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.views.decorators.http import require_POST
from django.db.models import Sum, F
from django.db.models.functions import TruncMonth
from django.core.paginator import Paginator
from .models import Product, Order, OrderItem, UserProfile
from django.db import transaction
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

@staff_member_required
@require_POST
def approve_order(request, order_id):
    order = get_object_or_404(Order, id=order_id)

    if order.status != 'pending':
        messages.warning(request, 'Đơn hàng này đã được xử lý.')
        return redirect('admin_dashboard')
    if order.payment_method == 'cod':
        order.is_paid = True

    order.status = 'approved'
    order.save()

    messages.success(request, f'Đã duyệt đơn #{order.id}')
    return redirect('admin_dashboard')

@staff_member_required
def reject_order(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    order.status = 'rejected'
    order.save()
    messages.error(request, f'Đã từ chối đơn #{order.id}')
    return redirect('admin_dashboard')

def home(request):
    products = Product.objects.all()

    search = request.GET.get('search')
    sort = request.GET.get('sort')

    if search:
        products = products.filter(name__icontains=search)

    if sort == 'price_asc':
        products = products.order_by('price')

    if sort == 'price_desc':
        products = products.order_by('-price')

    paginator = Paginator(products, 6)
    page_number = request.GET.get('page')
    products = paginator.get_page(page_number)    

    return render(request, 'core/home.html', {'products': products})


def register(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        phone = request.POST['phone']
        address = request.POST['address']
        password1 = request.POST['password1']
        password2 = request.POST['password2']

        if password1 != password2:
            messages.error(request, 'Mật khẩu không khớp')
            return redirect('register')
        try:
            validate_password(password1)

        except ValidationError as e:
            for err in e.messages:
                if "too short" in err:
                    messages.error(request, "Mật khẩu phải có ít nhất 8 ký tự.")
                elif "too common" in err:
                    messages.error(request, "Mật khẩu quá phổ biến.")
                elif "entirely numeric" in err:
                    messages.error(request, "Mật khẩu không được chỉ chứa số.")
                else:
                    messages.error(request, err)

            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username đã tồn tại')
            return redirect('register')

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password1
        )

        user.save()

        UserProfile.objects.create(
            user=user,
            phone=phone,
            address=address
        )
        messages.success(request, 'Đăng ký thành công, hãy đăng nhập')
        return redirect('login')

    return render(request, 'core/register.html')


def user_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, 'Sai tài khoản hoặc mật khẩu')

    return render(request, 'core/login.html')


def user_logout(request):
    logout(request)
    return redirect('home')

@login_required
@require_POST
def place_order(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    payment_method = request.POST.get("payment_method")

    if payment_method not in ['cod', 'bank']:
        messages.error(request, 'Phương thức thanh toán không hợp lệ!')
        return redirect('home')

    if product.stock <= 0:
        messages.error(request, "Sản phẩm đã hết hàng")
        return redirect('home')

    with transaction.atomic():
        order = Order.objects.create(
            user=request.user,
            status='pending',
            payment_method=payment_method
        )

        order_item = OrderItem.objects.create(
            order=order,
            product=product,
            quantity=1,
            price=product.price
        )

        product.stock -= 1
        product.save()

        order.total_price = order_item.price * order_item.quantity
        order.save()

    messages.success(request, 'Đặt hàng thành công! Đơn hàng đang chờ duyệt.')

    if payment_method == "bank":
        return redirect('bank_payment', order_id=order.id)

    next_url = request.POST.get('next')
    return redirect(next_url or 'home')

@login_required
def order_detail(request, order_id):

    order = get_object_or_404(Order, id=order_id, user=request.user)

    return render(request, 'core/order_detail.html', {
        'order': order
    })

@login_required
def bank_payment(request, order_id):

    order = get_object_or_404(Order, id=order_id, user=request.user)

    return render(request, "core/bank_payment.html", {
        "order": order
    })

@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'core/my_orders.html', {
        'orders': orders
    })

@staff_member_required
def admin_dashboard(request):

    total_orders = Order.objects.count()

    total_revenue = Order.objects.filter(status='approved').aggregate(
    total=Sum('total_price')
)['total'] or 0

    pending_count = Order.objects.filter(status='pending').count()
    approved_count = Order.objects.filter(status='approved').count()
    rejected_count = Order.objects.filter(status='rejected').count()
    cancelled_orders = Order.objects.filter(status='cancelled').count()

    orders = Order.objects.order_by('-created_at')[:10]

    revenue_by_month = (
        Order.objects.filter(status='approved')
        .annotate(month=TruncMonth('created_at'))
        .values('month')
        .annotate(total=Sum('total_price'))
        .order_by('month')
    )

    months = []
    revenues = []

    for item in revenue_by_month:
        months.append(item['month'].strftime("%m-%Y"))
        revenues.append(float(item['total']))

    top_products = (
        OrderItem.objects
        .values('product__name')
        .annotate(total_sold=Sum('quantity'))
        .order_by('-total_sold')[:5]

)

    product_names = []
    product_sales = []

    for item in top_products:
        product_names.append(item['product__name'])
        product_sales.append(item['total_sold'])

    context = {
        "orders": orders,

        "total_orders": total_orders,
        "total_revenue": total_revenue,

        "pending_orders": pending_count,
        "approved_orders": approved_count,
        "rejected_orders": rejected_count,
        "cancelled_orders": cancelled_orders,

        "months": months,
        "revenues": revenues,

        "product_names": product_names,
        "product_sales": product_sales,
}

    return render(request, "core/admin_dashboard.html", context)

@login_required
@require_POST
def cancel_order(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)

    if order.status != 'pending':
        messages.error(request, 'Không thể hủy đơn này!')
        return redirect('my_orders')

    order.status = 'cancelled'
    order.save()

    messages.success(request, 'Đã hủy đơn hàng!')
    return redirect('my_orders')

@login_required
def confirm_payment(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)

    if order.payment_method == 'bank' and not order.is_paid:
        order.is_paid = True
        order.save()
        messages.success(request, "Đã xác nhận thanh toán!")

    return redirect('my_orders')